# SPDX-License-Identifier: AGPL-3.0-or-later
# Raster favicons for Safari, which ignores SVG favicons.
# Reads assets/favicon.svg (light colours) and writes assets/favicon.ico (16, 32, 48 px)
# and assets/apple-touch-icon.png (180 px, square, iOS rounds the corners itself).
# Rerun after `node scripts/palette.mjs <id>`. Needs PyMuPDF + Pillow.
import io
import re
from pathlib import Path

import pymupdf
from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / 'assets'


def render(svg: str, px: int) -> Image.Image:
    doc = pymupdf.open(stream=svg.encode(), filetype='svg')
    page = doc[0]
    pix = page.get_pixmap(matrix=pymupdf.Matrix(px / page.rect.width, px / page.rect.height), alpha=True)
    return Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGBA')


def main() -> None:
    svg = (ASSETS / 'favicon.svg').read_text(encoding='utf-8')
    # MuPDF ignores <style>: inline the light colours (the first .bg / .fg rule).
    bg = re.search(r'\.bg\{fill:(#[0-9a-fA-F]{6})', svg).group(1)
    fg = re.search(r'\.fg\{stroke:(#[0-9a-fA-F]{6})', svg).group(1)
    light = re.sub(r'<style>.*?</style>', '', svg)
    light = light.replace('class="bg"', f'fill="{bg}"').replace('class="fg"', f'stroke="{fg}"')
    big = render(light, 256)
    big.save(ASSETS / 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
    square = re.sub(r'(<rect fill="[^"]*"[^>]*?) rx="[^"]*"', r'\1', light)
    render(square, 180).convert('RGB').save(ASSETS / 'apple-touch-icon.png', optimize=True)
    print('favicon.ico and apple-touch-icon.png written')


if __name__ == '__main__':
    main()
