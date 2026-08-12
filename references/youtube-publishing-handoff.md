# YouTube publishing handoff

Use this only after the final video, title package, and dedicated upload thumbnail pass QA.

## Required package

- Recommended upload title from the validated title package.
- Dedicated 1080×1920 PNG thumbnail and its SHA-256.
- Exact 11-character source long-form video ID.
- Expected related-video URL: `https://www.youtube.com/watch?v=<video-id>`.
- Explicit statement that the package does not authorize Studio changes.

## Studio execution, only when separately authorized

1. Open the target Short's Studio edit page and record the existing title, description, thumbnail, audience, visibility, and duration.
2. Upload the dedicated portrait thumbnail if thumbnail replacement is included in the approval.
3. Open Related video and select the source video matching the preverified title.
4. Save and wait until Studio reports completion and Save becomes disabled.
5. Reload the edit page and confirm the selected related-video title remains.
6. Open the public Short and confirm its related-video link has `href=/watch?v=<exact-video-id>`.
7. Confirm every non-target field from step 1 is unchanged.

Do not use a similar title as final proof. The public link's exact video ID is the acceptance criterion.

## Output states

- `manual-studio-handoff`: package generated; no live change performed.
- `studio-change-verified`: live change separately authorized, saved, reloaded, and public link ID verified.

