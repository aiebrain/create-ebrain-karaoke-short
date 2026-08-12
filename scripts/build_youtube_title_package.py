#!/usr/bin/env python3
"""Validate and render a five-option YouTube upload-title package."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


REQUIRED_CANDIDATE_FIELDS = ("title", "angle", "reason", "support")


def require_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SystemExit(f"{label} must be a non-empty string")
    clean = value.strip()
    if "\n" in clean or "\r" in clean:
        raise SystemExit(f"{label} must not contain a line break")
    return clean


def markdown_cell(value: str) -> str:
    return value.replace("|", "\\|")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="UTF-8 JSON candidate package")
    parser.add_argument("--output-json", required=True, help="Validated JSON output")
    parser.add_argument("--output-markdown", required=True, help="Human-readable Markdown output")
    parser.add_argument("--max-length", type=int, default=60, help="Editorial character ceiling")
    parser.add_argument("--allow-opening-title", action="store_true", help="Allow an upload title to equal the frame-0 title")
    parser.add_argument("--allow-hashtags", action="store_true", help="Allow hashtags in upload titles")
    args = parser.parse_args()

    if args.max_length <= 0:
        raise SystemExit("--max-length must be positive")

    input_path = Path(args.input).expanduser().resolve()
    output_json = Path(args.output_json).expanduser().resolve()
    output_markdown = Path(args.output_markdown).expanduser().resolve()
    if not input_path.is_file():
        raise SystemExit(f"Input does not exist: {input_path}")

    data = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise SystemExit("Input root must be a JSON object")

    opening_title = require_text(data.get("openingTitle"), "openingTitle")
    source_summary = require_text(data.get("sourceSummary"), "sourceSummary")
    candidates = data.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 5:
        raise SystemExit("candidates must contain exactly five objects")

    recommended_index = data.get("recommendedIndex")
    if not isinstance(recommended_index, int) or isinstance(recommended_index, bool) or not 1 <= recommended_index <= 5:
        raise SystemExit("recommendedIndex must be an integer from 1 to 5")

    cleaned_candidates: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for index, candidate in enumerate(candidates, start=1):
        if not isinstance(candidate, dict):
            raise SystemExit(f"candidate {index} must be an object")
        cleaned = {
            field: require_text(candidate.get(field), f"candidate {index}.{field}")
            for field in REQUIRED_CANDIDATE_FIELDS
        }
        title = cleaned["title"]
        normalized = " ".join(title.split()).casefold()
        if normalized in seen_titles:
            raise SystemExit(f"candidate {index}.title duplicates another candidate")
        seen_titles.add(normalized)
        if len(title) > args.max_length:
            raise SystemExit(
                f"candidate {index}.title has {len(title)} characters; editorial limit is {args.max_length}"
            )
        if not args.allow_opening_title and normalized == " ".join(opening_title.split()).casefold():
            raise SystemExit(f"candidate {index}.title duplicates openingTitle")
        if not args.allow_hashtags and "#" in title:
            raise SystemExit(f"candidate {index}.title contains a hashtag")
        cleaned_candidates.append({
            "rank": index,
            **cleaned,
            "characterCount": len(title),
            "recommended": index == recommended_index,
        })

    recommended = cleaned_candidates[recommended_index - 1]
    package = {
        "status": "draft-for-manual-upload",
        "openingTitle": opening_title,
        "sourceSummary": source_summary,
        "editorialCharacterLimit": args.max_length,
        "recommendedTitle": recommended["title"],
        "recommendedIndex": recommended_index,
        "recommendedReason": recommended["reason"],
        "candidates": cleaned_candidates,
        "publishingPerformed": False,
    }

    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_markdown.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# YouTube 업로드 제목 패키지",
        "",
        f"- 영상 속 첫 화면 제목: `{opening_title}`",
        f"- 상태: 수동 업로드용 초안 (업로드 미수행)",
        f"- 편집상 글자 수 상한: {args.max_length}자",
        "",
        "## 추천 제목",
        "",
        f"**{recommended['title']}**",
        "",
        f"- 글자 수: {recommended['characterCount']}자",
        f"- 각도: {recommended['angle']}",
        f"- 추천 이유: {recommended['reason']}",
        f"- 영상 근거: {recommended['support']}",
        "",
        "## 전체 후보",
        "",
        "| 순위 | 추천 | 제목 | 글자 수 | 각도 | 선정 근거 | 영상 근거 |",
        "|---:|:---:|---|---:|---|---|---|",
    ]
    for candidate in cleaned_candidates:
        lines.append(
            "| {rank} | {recommended} | {title} | {count} | {angle} | {reason} | {support} |".format(
                rank=candidate["rank"],
                recommended="✓" if candidate["recommended"] else "",
                title=markdown_cell(candidate["title"]),
                count=candidate["characterCount"],
                angle=markdown_cell(candidate["angle"]),
                reason=markdown_cell(candidate["reason"]),
                support=markdown_cell(candidate["support"]),
            )
        )
    lines.extend([
        "",
        "## 영상 핵심 근거",
        "",
        source_summary,
        "",
        "> 이 문서는 제목 추천안입니다. 유튜브 업로드·공개·채널 변경은 수행하지 않았습니다.",
        "",
    ])
    output_markdown.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({
        "recommendedTitle": recommended["title"],
        "characterCount": recommended["characterCount"],
        "outputJson": str(output_json),
        "outputMarkdown": str(output_markdown),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
