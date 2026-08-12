# Title-first karaoke Shorts design system

## Canvas and fixed hierarchy

- Canvas: 1080×1920, 30 fps, usually 20–50 seconds.
- Keep this hierarchy fixed: top topic strap → guide card → centered 16:9 long-form window → dialogue caption → audio-reactive waveform → brand mark.
- Reference positions: topic strap x 48–1032/y 108–212; guide x 214–866/y 240–438; long-form x 0–1080/y 560–1168; karaoke x 70–1010/y 1278–1443; waveform x 135–945 centered near y 1662; brand centered at y 1832.
- Never fake YouTube player controls or its playback bar.

## In-video first-frame title

- The first frame is the video's title, never a spoken sentence.
- Keep it fixed for about 67 frames at 30 fps unless the source justifies another duration.
- Dim the existing composition instead of inserting extra footage or shifting source audio.
- Use one curiosity-led headline, one small method label, and one concrete subheadline.
- Highlight one exact phrase in the headline.
- Prefer clarity and honest curiosity. Never invent numbers, outcomes, or proof.

## Dedicated YouTube upload thumbnail

- Treat the uploaded thumbnail as a separate 1080×1920 PNG, not an automatic selection of frame 0.
- Remove the topic strap, guide card, karaoke line, waveform, and brand mark from the thumbnail.
- Keep the message centered: small green eyebrow, large white premise, large green conclusion, short green underline.
- Strongly blur and darken a source frame or clean background so underlying UI and old text cannot compete.
- Keep the main title within x 140–940 and approximately y 700–1180.
- Choose the green accent as a complete phrase at the beginning or end of the headline.

## Color and typography

- Dialogue and opening-title palette: green `#38E889` and off-white `#F5F6F8` only.
- Never use red, pink, orange, or yellow in dialogue captions or the first-frame title.
- Use Pretendard Black for titles/captions and Pretendard Bold for support copy.
- Maintain black strokes and shadows over footage.

## Karaoke behavior

- Pending word: off-white.
- Current word: green with stronger green glow and 1.045× scale.
- Completed word: green with softer glow.
- Use corrected transcript text; use alignment output only for time values.
- Hide the first spoken cue while the thumbnail title is visible. Start visible karaoke from the next active cue without duplication.

## Motion and effects

- Never use full-screen color flashes.
- Use four-frame RGB glitches only at guide-card boundaries; RGB never enters captions.
- Use hard scale cuts between 1.00× and 1.04× on the long-form window.
- Keep guide/caption transitions about three to five frames.
- The waveform must respond to actual source-audio RMS.

