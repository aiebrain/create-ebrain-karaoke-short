#!/usr/bin/env python3
"""Validate a custom thumbnail and create a manual YouTube Studio handoff."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from PIL import Image


VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title-package", required=True)
    parser.add_argument("--thumbnail", required=True)
    parser.add_argument("--related-video-id", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--output-markdown", required=True)
    args = parser.parse_args()

    title_path = Path(args.title_package).expanduser().resolve()
    thumbnail = Path(args.thumbnail).expanduser().resolve()
    output_json = Path(args.output_json).expanduser().resolve()
    output_markdown = Path(args.output_markdown).expanduser().resolve()
    if not title_path.is_file():
        raise SystemExit(f"Title package does not exist: {title_path}")
    if not thumbnail.is_file():
        raise SystemExit(f"Thumbnail does not exist: {thumbnail}")
    if not VIDEO_ID.fullmatch(args.related_video_id):
        raise SystemExit("--related-video-id must be an exact 11-character YouTube video ID")

    title_data = json.loads(title_path.read_text(encoding="utf-8"))
    title = title_data.get("recommendedTitle")
    if not isinstance(title, str) or not title.strip():
        raise SystemExit("Title package must contain recommendedTitle")
    if title_data.get("publishingPerformed") is not False:
        raise SystemExit("Title package must remain a manual-upload draft")

    with Image.open(thumbnail) as image:
        if image.size != (1080, 1920) or image.format != "PNG":
            raise SystemExit("Thumbnail must be a 1080x1920 PNG")
    digest = hashlib.sha256(thumbnail.read_bytes()).hexdigest().upper()
    related_url = f"https://www.youtube.com/watch?v={args.related_video_id}"

    package = {
        "status": "manual-studio-handoff",
        "publishingPerformed": False,
        "recommendedTitle": title.strip(),
        "thumbnail": {
            "path": str(thumbnail),
            "width": 1080,
            "height": 1920,
            "format": "PNG",
            "sha256": digest,
        },
        "relatedVideo": {
            "videoId": args.related_video_id,
            "url": related_url,
        },
        "requiredVerification": [
            "Studio reports the change saved and Save becomes disabled.",
            "Reload preserves the selected related-video title.",
            f"The public Short exposes a related-video link ending in /watch?v={args.related_video_id}.",
            "Title, description, thumbnail, audience, duration, and visibility remain unchanged unless separately authorized.",
        ],
    }
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_markdown.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# YouTube Studio 게시 인계",
        "",
        "- 상태: 수동 Studio 작업용 패키지 (게시·채널 변경 미수행)",
        f"- 추천 제목: `{title.strip()}`",
        f"- 썸네일: `{thumbnail}`",
        f"- 썸네일 SHA-256: `{digest}`",
        f"- 관련 동영상: [{args.related_video_id}]({related_url})",
        "",
        "## 저장 후 필수 검증",
        "",
    ]
    lines.extend(f"- {item}" for item in package["requiredVerification"])
    lines.extend(["", "> 이 패키지는 Studio 변경 권한이 아닙니다. 별도 승인을 받은 뒤에만 실행합니다.", ""])
    output_markdown.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"outputJson": str(output_json), "outputMarkdown": str(output_markdown), "thumbnailSha256": digest, "relatedVideoId": args.related_video_id}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
