#!/usr/bin/env python3
"""Validate corrected karaoke cue JSON and convert it to a typed TS module."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    source = Path(args.input).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    cues = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(cues, list) or not cues:
        raise SystemExit("Input must be a non-empty JSON array")
    previous_end = 0.0
    word_count = 0
    for cue_index, cue in enumerate(cues):
        if not isinstance(cue, dict) or not isinstance(cue.get("words"), list) or not cue["words"]:
            raise SystemExit(f"Cue {cue_index} must contain a non-empty words array")
        start, end = float(cue["start"]), float(cue["end"])
        if start < previous_end - 0.03 or end <= start:
            raise SystemExit(f"Cue {cue_index} has invalid or overlapping bounds")
        last_word_end = start
        for word_index, word in enumerate(cue["words"]):
            word_start, word_end = float(word["start"]), float(word["end"])
            valid = str(word.get("text", "")).strip() and word_start >= start - 0.03 and word_end <= end + 0.03 and word_end > word_start and word_start >= last_word_end - 0.03
            if not valid:
                raise SystemExit(f"Cue {cue_index}, word {word_index} has invalid text or timing")
            last_word_end = word_end
            word_count += 1
        previous_end = end
    literal = json.dumps(cues, ensure_ascii=False, indent=2)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("import type {KaraokeCue} from './ReferenceShortLayout';\n\nexport const karaokeCues: KaraokeCue[] = " + literal + ";\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "cueCount": len(cues), "wordCount": word_count}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
