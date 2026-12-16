"""Draw the Erick logo and write every logo file the project ships.

The mark is an "E" whose three arms have different lengths, like voice
levels, with a dot after the middle arm (the "listening" light). All the
geometry lives in MARK below, on a 100 x 100 grid; change it here and run:

    .venv/bin/python scripts/make_logo.py
    .venv/bin/python scripts/make_logo.py --wordmark-font /path/to/Inter-Bold.otf

The first form writes the app icon (app/Resources/AppIcon.icns), the SVG
mark, the website favicon and the Linux icon. With --wordmark-font it also
writes the README/website wordmarks and the social preview image (docs/og.png).
Only Pillow is needed (already pinned in pyproject.toml). The Swift app draws
the same geometry in app/Sources/ErickApp/Components.swift (BrandMark) and
main.swift (StatusIcon); keep them in step when the shape changes.
"""

from __future__ import annotations

import argparse
import io
import struct
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]

# 100 x 100 grid. Rects are (x, y, width, height); every bar has round ends.
MARK = {
    "bar": 14,
    "spine": (22, 18, 14, 64),
    "arms": [(22, 18, 56, 14), (22, 43, 38, 14), (22, 68, 50, 14)],
    "dot": (72, 50, 7),  # centre x, centre y, radius
}
TEAL = (45, 212, 191)  # #2DD4BF
VIOLET = (139, 92, 246)  # #8B5CF6
AMBER = (251, 191, 36)  # #FBBF24, the listening dot
NIGHT_TOP = (30, 34, 80)  # #1E2250
NIGHT_BOTTOM = (11, 15, 36)  # #0B0F24
INK = (20, 22, 31)
SS = 4  # supersampling for smooth edges


def _hex(c: tuple[int, int, int]) -> str:
    return "#%02X%02X%02X" % c


def diagonal_gradient(size: tuple[int, int], c0, c1) -> Image.Image:
    """Top-left c0 to bottom-right c1."""
    w, h = size
    v = Image.linear_gradient("L").resize((w, h))
    hz = Image.linear_gradient("L").rotate(90).resize((w, h))
    t = ImageChops.add(v.point(lambda x: x // 2), hz.point(lambda x: x // 2))
    bands = [t.point(lambda x, a=a, b=b: round(a + (b - a) * x / 255)) for a, b in zip(c0, c1)]
    return Image.merge("RGB", bands)


def vertical_gradient(size: tuple[int, int], c0, c1) -> Image.Image:
    w, h = size
    t = Image.linear_gradient("L").resize((w, h))
    bands = [t.point(lambda x, a=a, b=b: round(a + (b - a) * x / 255)) for a, b in zip(c0, c1)]
    return Image.merge("RGB", bands)


def mark_masks(px: int, scale: float, origin: tuple[float, float]) -> tuple[Image.Image, Image.Image]:
    """Masks (E, dot) on a px x px canvas; one grid unit = scale px; grid (0, 0) at origin."""
    big = px * SS
    e = Image.new("L", (big, big), 0)
    d = Image.new("L", (big, big), 0)
    de, dd = ImageDraw.Draw(e), ImageDraw.Draw(d)
    ox, oy = origin
    k = scale * SS
    r = MARK["bar"] / 2 * k
    for x, y, w, h in [MARK["spine"], *MARK["arms"]]:
        box = (ox * SS + x * k, oy * SS + y * k, ox * SS + (x + w) * k, oy * SS + (y + h) * k)
        de.rounded_rectangle(box, radius=r, fill=255)
    cx, cy, rad = MARK["dot"]
    dd.ellipse(
        (ox * SS + (cx - rad) * k, oy * SS + (cy - rad) * k, ox * SS + (cx + rad) * k, oy * SS + (cy + rad) * k),
        fill=255,
    )
    return e.resize((px, px), Image.Resampling.LANCZOS), d.resize((px, px), Image.Resampling.LANCZOS)


def mark_fill(px: int, scale: float, origin: tuple[float, float]) -> Image.Image:
    """Canvas-sized RGB fill whose teal-to-violet ramp spans the mark's bounding box (22..79, 18..82)."""
    ox, oy = origin
    x0, y0 = round(ox + 22 * scale), round(oy + 18 * scale)
    x1, y1 = round(ox + 79 * scale), round(oy + 82 * scale)
    fill = Image.new("RGB", (px, px), TEAL)
    fill.paste(diagonal_gradient((max(1, x1 - x0), max(1, y1 - y0)), TEAL, VIOLET), (x0, y0))
    return fill


def mark_image(px: int, pad: float = 0.0, scale: float | None = None) -> Image.Image:
    """The bare mark (gradient E + amber dot) on transparency, centred."""
    scale = scale or px * (1 - 2 * pad) / 64  # the E is 64 units tall
    cx, cy = 50.5, 50  # centre of the mark's bounding box (22..79, 18..82)
    origin = (px / 2 - cx * scale, px / 2 - cy * scale)
    e, d = mark_masks(px, scale, origin)
    out = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    out.paste(mark_fill(px, scale, origin), (0, 0), e)
    out.paste(Image.new("RGB", (px, px), AMBER), (0, 0), d)
    return out


def app_icon(px: int = 1024) -> Image.Image:
    """macOS icon: night-blue rounded square with the glowing mark."""
    s = px / 1024
    canvas = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    box = (round(100 * s), round(100 * s), round(924 * s), round(924 * s))
    radius = round(185 * s)

    plate = Image.new("L", (px * SS, px * SS), 0)
    ImageDraw.Draw(plate).rounded_rectangle([v * SS for v in box], radius=radius * SS, fill=255)
    plate = plate.resize((px, px), Image.Resampling.LANCZOS)

    shadow = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    shadow.putalpha(plate.point(lambda a: a * 0.35))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14 * s))
    canvas.alpha_composite(shadow, (0, round(10 * s)))

    bg = vertical_gradient((px, px), NIGHT_TOP, NIGHT_BOTTOM).convert("RGBA")
    scale = 6.3 * s
    origin = (px / 2 - 50.5 * scale, px / 2 - 50 * scale)
    e, d = mark_masks(px, scale, origin)

    glow = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    fill = mark_fill(px, scale, origin)
    glow.paste(fill, (0, 0), e.point(lambda a: a * 0.7))
    glow = glow.filter(ImageFilter.GaussianBlur(48 * s))
    bg.alpha_composite(glow)
    dot_glow = Image.new("RGBA", (px, px), AMBER + (0,))
    dot_glow.putalpha(d.point(lambda a: a * 0.8).filter(ImageFilter.GaussianBlur(26 * s)))
    bg.alpha_composite(dot_glow)

    bg.paste(fill, (0, 0), e)
    bg.paste(Image.new("RGB", (px, px), AMBER), (0, 0), d)

    rim = Image.new("L", (px * SS, px * SS), 0)
    ImageDraw.Draw(rim).rounded_rectangle(
        [v * SS for v in box], radius=radius * SS, outline=255, width=round(3 * s * SS)
    )
    rim = rim.resize((px, px), Image.Resampling.LANCZOS).point(lambda a: a * 0.12)
    bg.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (px, px), (255, 255, 255)).split(), rim)))

    bg.putalpha(ImageChops.multiply(bg.getchannel("A"), plate))
    canvas.alpha_composite(bg)
    return canvas


def write_icns(path: Path, master: Image.Image) -> None:
    """Write an .icns from PNG chunks (the format modern macOS reads)."""
    kinds = [("icp4", 16), ("icp5", 32), ("ic07", 128), ("ic08", 256), ("ic09", 512),
             ("ic10", 1024), ("ic11", 32), ("ic12", 64), ("ic13", 256), ("ic14", 512)]  # fmt: skip
    body = b""
    for kind, size in kinds:
        buf = io.BytesIO()
        master.resize((size, size), Image.Resampling.LANCZOS).save(buf, "PNG")
        data = buf.getvalue()
        body += kind.encode() + struct.pack(">I", len(data) + 8) + data
    path.write_bytes(b"icns" + struct.pack(">I", len(body) + 8) + body)


def mark_svg(background: bool) -> str:
    """The mark as SVG; with background=True, on the night-blue rounded square."""
    r = MARK["bar"] / 2
    rects = "".join(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>' for x, y, w, h in [MARK["spine"], *MARK["arms"]]
    )
    cx, cy, rad = MARK["dot"]
    defs = (
        f'<linearGradient id="e" gradientUnits="userSpaceOnUse" x1="22" y1="18" x2="79" y2="82">'
        f'<stop offset="0" stop-color="{_hex(TEAL)}"/>'
        f'<stop offset="1" stop-color="{_hex(VIOLET)}"/></linearGradient>'
    )
    bg = ""
    if background:
        defs += (
            f'<linearGradient id="n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{_hex(NIGHT_TOP)}"/>'
            f'<stop offset="1" stop-color="{_hex(NIGHT_BOTTOM)}"/></linearGradient>'
        )
        bg = '<rect x="0" y="0" width="100" height="100" rx="22" fill="url(#n)"/>'
        group = '<g transform="translate(50 50) scale(0.78) translate(-50.5 -50)">'
    else:
        group = "<g>"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs>{defs}</defs>{bg}{group}'
        f'<g fill="url(#e)">{rects}</g><circle cx="{cx}" cy="{cy}" r="{rad}" fill="{_hex(AMBER)}"/></g></svg>\n'
    )


def wordmark(font_path: str, dark: bool, size: tuple[int, int] = (1836, 412)) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    mark = mark_image(h, pad=0.06)
    img.alpha_composite(mark, (-round(h * 0.09), 0))  # the E's left edge sits 0.11 h in; keep a small margin
    ink = (243, 244, 248) if dark else INK
    sub = (160, 166, 184) if dark else (96, 102, 120)
    draw = ImageDraw.Draw(img)
    big = ImageFont.truetype(font_path, 236)
    small = ImageFont.truetype(font_path, 74)
    x = round(h * 0.95)
    draw.text((x, 28), "Erick", font=big, fill=ink)
    draw.text((x + 8, 300), "Raghava's AI Assistant", font=small, fill=sub)
    return img


def social_card(font_path: str) -> Image.Image:
    w, h = 1200, 630
    img = vertical_gradient((w, h), (247, 246, 251), (236, 240, 250)).convert("RGBA")
    img.alpha_composite(mark_image(150, pad=0.04), (84, 140))
    d = ImageDraw.Draw(img)
    d.text((250, 158), "Erick", font=ImageFont.truetype(font_path, 92), fill=INK)
    d.text((96, 330), "Raghava's AI Assistant", font=ImageFont.truetype(font_path, 70), fill=INK)
    d.text(
        (98, 432),
        "Talk to your Mac. Erick sees the screen and clicks for you.",
        font=ImageFont.truetype(font_path, 34),
        fill=(96, 102, 120),
    )
    return img.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "--wordmark-font", help="a bold .ttf/.otf for the wordmarks and social card (e.g. Inter Display Bold)"
    )
    args = ap.parse_args()

    master = app_icon(1024)
    write_icns(ROOT / "app/Resources/AppIcon.icns", master)
    (ROOT / "assets/logo").mkdir(parents=True, exist_ok=True)
    master.save(ROOT / "assets/logo/erick-app-icon.png")
    (ROOT / "assets/logo/erick-mark.svg").write_text(mark_svg(background=False))
    (ROOT / "docs/favicon.svg").write_text(mark_svg(background=True))
    (ROOT / "clients/linux/packaging/erick.svg").write_text(mark_svg(background=True))
    written = ["app/Resources/AppIcon.icns", "assets/logo/erick-app-icon.png", "assets/logo/erick-mark.svg",
               "docs/favicon.svg", "clients/linux/packaging/erick.svg"]  # fmt: skip

    if args.wordmark_font:
        for dark in (False, True):
            name = f"erick-logo-{'dark' if dark else 'light'}.png"
            img = wordmark(args.wordmark_font, dark)
            for folder in ("assets", "docs/assets"):
                img.save(ROOT / folder / name)
                written.append(f"{folder}/{name}")
        social_card(args.wordmark_font).save(ROOT / "docs/og.png")
        written.append("docs/og.png")

    for p in written:
        print("wrote", p)


if __name__ == "__main__":
    main()
