"""Remove the light halo a background-removal cutout leaves around a dark portrait.

Erodes the alpha channel by a few pixels, then feathers it, so the pale fringe the
remover kept is cut away and the edge stays soft.

python3 -I art/thumb-dehalo.py <in.png> <out.png> [erode_px]
"""
import sys

from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
erode = int(sys.argv[3]) if len(sys.argv) > 3 else 4

img = Image.open(src).convert("RGBA")
r, g, b, a = img.split()
size = erode * 2 + 1
a = a.filter(ImageFilter.MinFilter(size)).filter(ImageFilter.GaussianBlur(1.2))
Image.merge("RGBA", (r, g, b, a)).save(dst)
print(dst)
