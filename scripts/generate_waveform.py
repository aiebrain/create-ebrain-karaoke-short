#!/usr/bin/env python3
"""Generate frame-level normalized RMS amplitudes for the Remotion waveform."""

from __future__ import annotations

import argparse
import array
import json
import math
import shutil
import subprocess
from pathlib import Path


def probe_duration(path: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe was not found on PATH")
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    return float(result.stdout.strip())


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round((len(ordered) - 1) * fraction))] if ordered else 0.0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--sample-rate", type=int, default=48000)
    parser.add_argument("--frame-count", type=int)
    args = parser.parse_args()

    source = Path(args.input).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    if not source.is_file():
        raise SystemExit(f"Input does not exist: {source}")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg was not found on PATH")
    if args.fps <= 0 or args.sample_rate <= 0:
        raise SystemExit("fps and sample rate must be positive")

    duration = probe_duration(source)
    frame_count = args.frame_count or round(duration * args.fps)
    decoded = subprocess.run(
        [ffmpeg, "-v", "error", "-i", str(source), "-vn", "-ac", "1", "-ar", str(args.sample_rate), "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    samples = array.array("f")
    samples.frombytes(decoded)
    rms_values: list[float] = []
    for frame in range(frame_count):
        start = round(frame * args.sample_rate / args.fps)
        end = min(len(samples), round((frame + 1) * args.sample_rate / args.fps))
        energy = sum(sample * sample for sample in samples[start:end]) / max(1, end - start)
        rms_values.append(math.sqrt(energy))
    floor = percentile(rms_values, 0.05)
    ceiling = max(floor + 1e-9, percentile(rms_values, 0.98))
    amplitudes = [round(min(1.0, max(0.0, (value - floor) / (ceiling - floor))) ** 0.65, 4) for value in rms_values]
    payload = {"fps": args.fps, "sampleRate": args.sample_rate, "frameCount": frame_count, "amplitudes": amplitudes}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "durationSeconds": round(duration, 3), "frameCount": frame_count, "maxAmplitude": max(amplitudes, default=0)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
