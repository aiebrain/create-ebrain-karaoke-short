#!/usr/bin/env python3
"""Create a new Remotion composition using the approved eBrain Shorts layout."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = SKILL_DIR / "assets" / "remotion-template"
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def video_metadata(path: Path, fps: int) -> tuple[float, int]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        raise RuntimeError("ffprobe is required and was not found on PATH")
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_read_frames,duration:format=duration",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    metadata = json.loads(result.stdout)
    stream = metadata.get("streams", [{}])[0]
    duration = float(stream.get("duration") or metadata.get("format", {}).get("duration"))
    frame_text = stream.get("nb_read_frames")
    frame_count = int(frame_text) if frame_text and frame_text != "N/A" else round(duration * fps)
    return duration, frame_count


def ts_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, help="Existing Remotion project root")
    parser.add_argument("--slug", required=True, help="New folder name: lowercase letters, digits, hyphens")
    parser.add_argument("--source", required=True, help="Local source clip")
    parser.add_argument("--title", required=True)
    parser.add_argument("--accent", required=True, help="Exact title substring to color green")
    parser.add_argument("--eyebrow", required=True)
    parser.add_argument("--subtitle", required=True)
    parser.add_argument("--related-video-id", help="Exact source YouTube video ID for the publishing handoff")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--title-frames", type=int, default=67)
    parser.add_argument("--duration-frames", type=int)
    args = parser.parse_args()

    project = Path(args.project).expanduser().resolve()
    source = Path(args.source).expanduser().resolve()
    if not (project / "package.json").is_file():
        raise SystemExit(f"Not a Remotion project: {project}")
    if not source.is_file():
        raise SystemExit(f"Source clip does not exist: {source}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", args.slug):
        raise SystemExit("--slug must contain lowercase letters, digits, and hyphens only")
    if args.accent not in args.title:
        raise SystemExit("--accent must be an exact substring of --title")
    if args.related_video_id and not VIDEO_ID.fullmatch(args.related_video_id):
        raise SystemExit("--related-video-id must be an exact 11-character YouTube video ID")
    if args.fps <= 0 or args.title_frames <= 0:
        raise SystemExit("--fps and --title-frames must be positive")

    source_duration, detected_frames = video_metadata(source, args.fps)
    duration_frames = args.duration_frames or detected_frames
    if duration_frames <= args.title_frames:
        raise SystemExit("The source clip must be longer than the title screen")

    composition_dir = project / "src" / args.slug
    public_dir = project / "public" / args.slug
    if composition_dir.exists() or public_dir.exists():
        raise SystemExit(f"Target already exists; choose a new slug: {args.slug}")

    composition_dir.mkdir(parents=True)
    public_dir.mkdir(parents=True)
    shutil.copytree(TEMPLATE_DIR / "fonts", composition_dir / "fonts")
    for name in ("timeline.ts", "karaoke-timeline.ts", "waveform-data.json", "styles.css"):
        shutil.copy2(TEMPLATE_DIR / name, composition_dir / name)

    layout = (TEMPLATE_DIR / "ReferenceShortLayout.tsx").read_text(encoding="utf-8")
    layout = layout.replace("__SOURCE_STATIC_PATH__", f"{args.slug}/source.mp4")
    (composition_dir / "ReferenceShortLayout.tsx").write_text(layout, encoding="utf-8")
    shutil.copy2(source, public_dir / "source.mp4")

    boundaries = [round(duration_frames * i / 7) for i in range(7)]
    glitches = boundaries[1:]
    cuts = [{"frame": frame, "scale": 1.04 if index % 2 else 1} for index, frame in enumerate(boundaries)]
    component = f"""import React from 'react';
import {{ReferenceShortLayout, type OpeningThumbnail, type ReferenceEffectOptions}} from './ReferenceShortLayout';
import {{karaokeCues}} from './karaoke-timeline';

const effects: ReferenceEffectOptions = {{
  glitchFrames: {json.dumps(glitches)},
  shotCuts: {json.dumps(cuts)},
}};

const openingThumbnail: OpeningThumbnail = {{
  eyebrow: {ts_string(args.eyebrow)},
  title: {ts_string(args.title)},
  accent: {ts_string(args.accent)},
  subtitle: {ts_string(args.subtitle)},
}};

export const EbrainKaraokeShort: React.FC = () => (
  <ReferenceShortLayout
    effects={{effects}}
    karaokeCues={{karaokeCues}}
    openingKaraokeDurationInFrames={{{args.title_frames}}}
    openingThumbnail={{openingThumbnail}}
  />
);
"""
    (composition_dir / "EbrainKaraokeShort.tsx").write_text(component, encoding="utf-8")
    root = f"""import React from 'react';
import {{Composition}} from 'remotion';
import {{EbrainKaraokeShort}} from './EbrainKaraokeShort';

export const EbrainKaraokeShortRoot: React.FC = () => (
  <Composition id="EbrainKaraokeShort" component={{EbrainKaraokeShort}} durationInFrames={{{duration_frames}}} fps={{{args.fps}}} width={{1080}} height={{1920}} />
);
"""
    index = """import {registerRoot} from 'remotion';
import {EbrainKaraokeShortRoot} from './Root';
import './styles.css';

registerRoot(EbrainKaraokeShortRoot);
"""
    (composition_dir / "Root.tsx").write_text(root, encoding="utf-8")
    (composition_dir / "index.ts").write_text(index, encoding="utf-8")

    config = {
        "slug": args.slug,
        "source": str(source),
        "sourceDurationSeconds": round(source_duration, 3),
        "fps": args.fps,
        "durationInFrames": duration_frames,
        "titleFrames": args.title_frames,
        "openingThumbnail": {"eyebrow": args.eyebrow, "title": args.title, "accent": args.accent, "subtitle": args.subtitle},
        "relatedVideoId": args.related_video_id,
        "nextSteps": [
            "Replace timeline.ts guide text and timings.",
            "Replace karaoke-timeline.ts with corrected word timings.",
            "Run generate_waveform.py for the new source clip.",
            "Render and inspect frame 0 plus title and cue boundaries.",
            "Build the dedicated upload thumbnail and manual Studio handoff.",
        ],
    }
    (composition_dir / "production-config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"compositionDir": str(composition_dir), "entryPoint": str(composition_dir / "index.ts"), **config}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
