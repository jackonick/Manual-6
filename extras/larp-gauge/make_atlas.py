"""Makes atlas.r8, the gauge's glyph atlas (1024 x 160, one byte a texel): 0-9 N R large (64 x 112 cells
from x 0), MPH and KM/H (128 x 56 at x 768), 0-9 small (28 x 40 cells at y 116). From Fira Sans Condensed
SemiBold Italic (SIL Open Font License 1.1, FONT-OFL.txt). python3 make_atlas.py <FiraSansCondensed-SemiBoldItalic.ttf>"""
import sys
from PIL import Image, ImageDraw, ImageFont

font = sys.argv[1]
img = Image.new("L", (1024, 160), 0)
d = ImageDraw.Draw(img)
big, small, label = ImageFont.truetype(font, 104), ImageFont.truetype(font, 40), ImageFont.truetype(font, 44)


def put(text, f, x, y, w, h):
    b = d.textbbox((0, 0), text, font=f)
    d.text((x + (w - (b[2] - b[0])) // 2 - b[0], y + (h - (b[3] - b[1])) // 2 - b[1]), text, font=f, fill=255)


for i, ch in enumerate("0123456789NR"):
    put(ch, big, i * 64, 0, 64, 112)
put("MPH", label, 768, 0, 128, 56)
put("KM/H", label, 768, 56, 128, 56)
for i, ch in enumerate("0123456789"):
    put(ch, small, i * 28, 116, 28, 40)
open("atlas.r8", "wb").write(img.tobytes())
