"""One page of random digits, typed badly. Both copies are this file."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
g = np.random.default_rng(1942); W, H = 1500, 2100
F = ImageFont.truetype('/System/Library/Fonts/Supplemental/Courier New Bold.ttf', 74); f2 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Courier New Bold.ttf', 50)
ink = Image.new('L', (W, H), 0)
rows = 15; first = ['53817', '40296', '71158', '92603', '38471']
def put(ch, x, y, f):
    t = Image.new('L', (80, 100), 0); ImageDraw.Draw(t).text((10, 6), ch, 255, font=f); t = t.rotate(float(g.normal(0, 1.0)), resample=Image.BICUBIC)
    ink.paste(Image.composite(Image.new('L', t.size, int(g.uniform(170, 250))), ink.crop((int(x), int(y), int(x) + 80, int(y) + 100)), t), (int(x), int(y)))
for i, c in enumerate('0417'): put(c, 1180 + i * 38, 90, f2)
for r in range(rows):
    for c in range(5):
        s = first[c] if r == 0 else ''.join(str(v) for v in g.integers(0, 10, 5))
        for k, ch in enumerate(s): put(ch, 105 + c * 268 + k * 46 + g.normal(0, 1.2), 230 + r * 116 + g.normal(0, 1.8), F)
a = np.asarray(ink, np.float32) / 255; n = cv2.GaussianBlur(g.random((H, W)).astype(np.float32), (0, 0), 2.2); n = (n - n.mean()) / n.std()
a = np.clip(a * (1.0 + .10 * n), 0, 1)
b = cv2.GaussianBlur(g.random((H // 30, W // 30)).astype(np.float32), (0, 0), 3); b = cv2.resize((b - b.mean()) / b.std(), (W, H), interpolation=cv2.INTER_CUBIC)
p = np.array([.80, .72, .56])[None, None] * (1 + .03 * b[..., None]); p = p * (1 - a[..., None]) + np.array([.035, .035, .05]) * a[..., None]
cv2.line(p, (90, 190), (1410, 190), (.25, .22, .18), 4)
cv2.imwrite('tex/page.png', (np.clip(p, 0, 1)[..., ::-1] * 255).astype(np.uint8))
