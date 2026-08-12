---
name: create-ebrain-karaoke-short
description: >-
  Create or revise vertical Shorts in a title-first karaoke format with fixed top cards, centered 16:9 footage, green-and-white word-synced Korean captions, an audio-reactive waveform, render QA, five validated YouTube titles, a dedicated portrait upload thumbnail, and a related-long-form publishing handoff. Use when the user asks to turn a long-form clip into this Shorts format, prepare its thumbnail or upload package, connect a Short to its source video, or adapt this Remotion workflow.
---

# Create title-first karaoke Short

Create a new version without overwriting prior outputs. Treat `references/design-spec.md` and the bundled Remotion template as the design authority.

## Workflow

1. Read `references/design-spec.md` completely.
2. Read `references/input-and-timing.md` before creating or changing timelines.
3. Read `references/youtube-title-package.md` before drafting any title.
4. Read `references/youtube-publishing-handoff.md` when creating a custom upload thumbnail, preparing Studio settings, or publishing is separately authorized.
5. Confirm the local source clip, intended segment, and exact 11-character source YouTube video ID when available. Preserve original audio and avoid publishing actions.
6. Derive the in-video opening title from the clip: main headline = hidden viewer or customer truth; accent = an exact phrase at the beginning or end; eyebrow = method; subtitle = viewing value.
7. Draft five factual YouTube upload-title candidates, choose one recommendation, and validate the package with `scripts/build_youtube_title_package.py`. Do not simply copy the opening title.
8. Create a new composition with `scripts/scaffold_short.py`. Always use a new slug.
9. Replace the copied sample `timeline.ts` and `karaoke-timeline.ts` with timings for the new source.
10. Generate the real waveform with `scripts/generate_waveform.py`.
11. Inspect frame 0, title end - 1, title end, title end + 3, every guide transition, and at least five karaoke word states.
12. Render to a raw MP4, then normalize and verify with `scripts/finalize_and_qa.ps1`.
13. Build a separate 1080×1920 upload thumbnail with `scripts/build_reference_thumbnail.py`; do not rely only on YouTube's automatic frame selection.
14. Build the manual Studio handoff with `scripts/build_youtube_publish_package.py`, including the thumbnail and exact related long-form video ID.
15. Deliver the final MP4, in-video cover, custom upload thumbnail, transition proof, contact sheet, SRT, QA report, title package, and publishing handoff. State that no upload or channel change occurred unless separately authorized.

## Scaffold

```powershell
python -X utf8 "$SKILL_DIR/scripts/scaffold_short.py" `
  --project "C:/path/to/remotion-project" `
  --slug "customer-insight-short-v1" `
  --source "C:/path/to/source-clip.mp4" `
  --title "고객이 말하지 않는 진짜 욕구" `
  --accent "진짜 욕구" `
  --eyebrow "GPT로 고객 욕구 찾기" `
  --subtitle "대화로 구매 이유를 찾는 법" `
  --related-video-id "ABCDEFGHIJK"
```

The script copies the layout, fonts, sample timelines, and source clip into isolated folders. It stores the related long-form ID in `production-config.json` when provided.

## YouTube title package

```powershell
python -X utf8 "$SKILL_DIR/scripts/build_youtube_title_package.py" `
  --input "C:/path/to/youtube-title-input.json" `
  --output-json "C:/path/to/output/youtube-title-package.json" `
  --output-markdown "C:/path/to/output/youtube-title-package.md"
```

The recommended title is a manual-upload recommendation, not authorization to publish. Keep the default editorial limit of 60 visible characters unless the user requests another rule. Do not add hashtags by default.

## Dedicated upload thumbnail

```powershell
python -X utf8 "$SKILL_DIR/scripts/build_reference_thumbnail.py" `
  --background "C:/path/to/frame-0-or-clean-background.png" `
  --output "C:/path/to/output/upload-thumbnail.png" `
  --title "고객이 말하지 않는 진짜 욕구" `
  --accent "진짜 욕구" `
  --eyebrow "GPT로 고객 욕구 찾기"
```

The script blurs and darkens the source, centers a large white headline, colors only the exact accent green, and creates a 1080×1920 PNG. Keep the text in the center safe area so it remains legible in a small Shorts grid card.

## YouTube publishing handoff

```powershell
python -X utf8 "$SKILL_DIR/scripts/build_youtube_publish_package.py" `
  --title-package "C:/path/to/youtube-title-package.json" `
  --thumbnail "C:/path/to/output/upload-thumbnail.png" `
  --related-video-id "ABCDEFGHIJK" `
  --output-json "C:/path/to/output/youtube-publish-package.json" `
  --output-markdown "C:/path/to/output/youtube-publish-package.md"
```

When the user separately authorizes Studio changes, select the exact related video, save, reload the edit page, and verify that the public Shorts page links to `/watch?v=<related-video-id>`. Similar titles are not sufficient evidence. Preserve the existing title, description, thumbnail, audience, length, and visibility unless the user explicitly requests those changes.

## Timings and waveform

```powershell
python -X utf8 "$SKILL_DIR/scripts/karaoke_json_to_ts.py" --input "C:/path/to/cues.json" --output "C:/project/src/customer-insight-short-v1/karaoke-timeline.ts"
python -X utf8 "$SKILL_DIR/scripts/generate_waveform.py" --input "C:/path/to/source-clip.mp4" --output "C:/project/src/customer-insight-short-v1/waveform-data.json" --fps 30 --frame-count 900
```

Do not show raw speech-recognition mistakes. Correct text from source audio and retain only aligned time values.

## Requirements

- Python 3.10+ with Pillow.
- FFmpeg and ffprobe available on PATH.
- Node.js and an existing Remotion project.
- PowerShell 7 for `finalize_and_qa.ps1` on Windows, macOS, or Linux.

## Render and QA

Render through the generated entry point and composition ID `EbrainKaraokeShort`. Keep raw and final files separate, then run:

```powershell
& "$SKILL_DIR/scripts/finalize_and_qa.ps1" -RawPath "C:/path/raw.mp4" -FinalPath "C:/path/final.mp4"
```

Accept only when:

- Output is 1080×1920, 30 fps, H.264 with AAC-LC 48 kHz stereo.
- Loudness is about -14 LUFS integrated and true peak is no higher than -1 dBFS.
- Full decode succeeds and no unintended 0.10-second-or-longer black segment is detected.
- First frame is the video title, not dialogue.
- Dedicated upload thumbnail is a readable 1080×1920 PNG.
- Dialogue captions use only green and white.
- Title exit does not overlap or duplicate the first visible karaoke cue.
- No full-screen flash appears.
- Title package contains exactly five unique, fact-supported candidates and one recommendation.
- Publishing handoff contains a valid exact source video ID and thumbnail SHA-256.
- If Studio changes were authorized, save completes, reload preserves the selection, and the public Shorts link targets the exact video ID.

## Preservation rules

- Never overwrite a prior approved version.
- Keep upload, custom-thumbnail selection, related-video assignment, visibility, and channel changes behind separate explicit authorization.
- Never store credentials, cookies, browser profiles, original private footage, or private account data in the skill.
