#!/usr/bin/env python3
"""Build the approved dark title-card thumbnail as a 1080x1920 PNG."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


SKILL_DIR = Path(__file__).resolve().parent.parent
FONT_DIR = SKILL_DIR / "assets" / "remotion-template" / "fonts"
BLACK_FONT = FONT_DIR / "Pretendard-Black.woff2"
BOLD_FONT = FONT_DIR / "Pretendard-Bold.woff2"
SIZE = (1080, 1920)
WHITE = "#F5F6F8"
GREEN = "#38E889"


def fit_cover(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    image = image.convert("RGB")
    scale = max(size[0] / image.width, size[1] / image.height)
    resized = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
    left = (resized.width - size[0]) // 2
    top = (resized.height - size[1]) // 2
    return resized.crop((left, top, left + size[0], top + size[1]))


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> float:
    return draw.textlength(text, font=font)


def fit_font(draw: ImageDraw.ImageDraw, text: str, path: Path, max_width: int, start: int) -> ImageFont.FreeTypeFont:
    size = start
    while size >= 54:
        font = ImageFont.truetype(str(path), size)
        if text_width(draw, text, font) <= max_width:
            return font
        size -= 2
    raise SystemExit("Title is too long for the approved safe area")


def split_title(title: str, accent: str) -> tuple[str, str]:
    if accent not in title:
        raise SystemExit("--accent must be an exact substring of --title")
    if title.endswith(accent):
        premise = title[: -len(accent)].strip()
    elif title.startswith(accent):
        premise = title[len(accent) :].strip()
    else:
        raise SystemExit("--accent must be a complete phrase at the beginning or end of --title")
    if not premise:
        raise SystemExit("--title must contain text outside --accent")
    return premise, accent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--background", required=True, help="Frame-0 image or clean background")
    parser.add_argument("--output", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--accent", required=True)
    parser.add_argument("--eyebrow", required=True)
    args = parser.parse_args()

    background = Path(args.background).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    if not background.is_file():
        raise SystemExit(f"Background does not exist: {background}")
    for font in (BLACK_FONT, BOLD_FONT):
        if not font.is_file():
            raise SystemExit(f"Bundled font is missing: {font}")

    premise, accent = split_title(args.title.strip(), args.accent.strip())
    with Image.open(background) as source:
        canvas = fit_cover(source, SIZE).filter(ImageFilter.GaussianBlur(38))
    canvas = ImageEnhance.Color(canvas).enhance(0.55)
    canvas = ImageEnhance.Brightness(canvas).enhance(0.28).convert("RGBA")

    overlay = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    odraw.rectangle((0, 0, 1080, 1920), fill=(0, 5, 7, 135))
    odraw.ellipse((110, 430, 970, 1490), fill=(0, 90, 72, 28))
    overlay = overlay.filter(ImageFilter.GaussianBlur(95))
    canvas = Image.alpha_composite(canvas, overlay)

    draw = ImageDraw.Draw(canvas)
    eyebrow_font = fit_font(draw, args.eyebrow.strip(), BOLD_FONT, 650, 54)
    premise_font = fit_font(draw, premise, BLACK_FONT, 820, 96)
    accent_font = fit_font(draw, accent, BLACK_FONT, 760, 118)

    shadow = (0, 0, 0, 210)
    center_x = 540
    eyebrow_y = 760
    premise_y = 850
    accent_y = 985

    def centered(text: str, y: int, font: ImageFont.FreeTypeFont, fill: str) -> None:
        width = text_width(draw, text, font)
        x = center_x - width / 2
        draw.text((x + 3, y + 5), text, font=font, fill=shadow, stroke_width=2, stroke_fill=shadow)
        draw.text((x, y), text, font=font, fill=fill, stroke_width=1, stroke_fill=(0, 0, 0, 120))

    centered(args.eyebrow.strip(), eyebrow_y, eyebrow_font, GREEN)
    centered(premise, premise_y, premise_font, WHITE)
    centered(accent, accent_y, accent_font, GREEN)
    underline_width = min(210, int(text_width(draw, accent, accent_font) * 0.38))
    draw.rounded_rectangle((center_x - underline_width // 2, 1132, center_x + underline_width // 2, 1145), radius=7, fill=GREEN)

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(output, format="PNG", optimize=True)
    print(json.dumps({"output": str(output), "width": 1080, "height": 1920}, ensure_ascii=False))


if __name__ == "__main__":
    main()
