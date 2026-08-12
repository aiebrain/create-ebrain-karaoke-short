# YouTube upload-title package

Treat the in-video opening title and YouTube upload title as two different assets.

- The opening title is a short, image-led message visible in frame 0.
- The upload title is searchable and explanatory. It may add the method, result, audience, or practical payoff.
- Do not repeat the opening title verbatim unless the user explicitly requests it.
- Base every claim on spoken content or clearly visible source material. Never invent performance numbers, guarantees, urgency, or controversy.

## Candidate set

Create exactly five unique titles covering different supported angles:

1. Contrarian result.
2. Curiosity gap.
3. Demonstrated method.
4. Practical payoff.
5. Audience or use case.

Prefer specific nouns and verbs over abstract hype. Natural language takes priority over keyword stuffing.

## Editorial constraints

- Target roughly 25–45 visible characters; the validator's default ceiling is 60 characters.
- Use at most one structural divider such as `｜` when it improves scanning.
- Do not add hashtags, an episode number, or a channel name unless the user asks.
- Avoid unsupported superlatives or guaranteed outcomes.

## Recommendation rule

Choose one title using this order:

1. factual support from the clip;
2. clear audience payoff;
3. meaningful curiosity gap;
4. natural language;
5. concise length.

The recommendation reason must not claim predicted CTR or guaranteed reach.

## Input schema

```json
{
  "openingTitle": "영상 안 첫 화면 제목",
  "sourceSummary": "영상에서 실제로 말하거나 보여준 핵심 내용",
  "recommendedIndex": 1,
  "candidates": [
    {
      "title": "업로드 제목 후보",
      "angle": "반전 + 방법",
      "reason": "이 제목이 클릭 맥락을 만드는 방식",
      "support": "영상에서 이 제목을 뒷받침하는 내용"
    }
  ]
}
```

`recommendedIndex` is one-based. The candidate list must contain exactly five objects with non-empty `title`, `angle`, `reason`, and `support` values.

## Required outputs

- `youtube-title-package.json`
- `youtube-title-package.md`

Both outputs must identify the opening title separately and state that publishing was not performed. When a source long-form video exists, continue with `youtube-publishing-handoff.md`.

