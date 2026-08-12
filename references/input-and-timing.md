# Input and timing contract

## Required input

- One local source clip with original audio.
- Final clip range or permission to select a 20–50 second segment.
- A factual topic/title derived from the clip.
- Corrected transcript.
- Exact source YouTube video ID when a related-video handoff is requested.

Do not upload, publish, or change a YouTube channel unless the user separately authorizes it.

## Timeline files

Edit `timeline.ts` so guide ranges cover the complete composition without gaps. Each guide requires `start`, `end`, `title`, and `description`.

Create corrected word timings as JSON, then convert them with `scripts/karaoke_json_to_ts.py`. Each cue needs `start`, `end`, optional `lineBreakAfter`, and non-empty `words`; each word needs `text`, `start`, and `end`.

- Extract word timestamps from actual speech with a forced aligner such as WhisperX.
- Listen to uncertain sections and correct transcript text manually.
- Preserve chronological, non-overlapping cue and word ranges.
- Play the first cue's audio normally but hide its karaoke behind the thumbnail title.

## Versioning

- Use a new lower-case slug for every iteration.
- Never overwrite a previously approved MP4, cover, report, or composition folder.
- Keep raw render and normalized final output separate.

