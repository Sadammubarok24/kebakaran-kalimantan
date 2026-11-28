"""Compose the 8-shot editorial storyboard sheet (preview/storyboard.png) from rendered stills.
Reads timeline.json and out/storyboard/t_<sec>.jpg produced by core/render/still.mjs.
Usage: python tools/make_storyboard.py
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(HERE, 'timeline.json')))
SHOTS = TL['storyboard']
STILLS = os.path.join(HERE, 'out', 'storyboard')
OUT = os.path.join(HERE, 'preview', 'storyboard.png')
os.makedirs(os.path.dirname(OUT), exist_ok=True)


def load_font(rel, size):
    p = os.path.join(HERE, rel)
    if os.path.exists(p):
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


f_title = load_font('fonts/Kalam-Bold.ttf', 40)
f_sub = load_font('fonts/PatrickHand-Regular.ttf', 24)
f_shot = load_font('fonts/Kalam-Bold.ttf', 24)
f_meta = load_font('fonts/PatrickHand-Regular.ttf', 21)

COLS = 2
ROWS = (len(SHOTS) + COLS - 1) // COLS
TW, TH = 860, 484
PAD_X, PAD_Y = 34, 28
CAP_H = 92
HDR_H = 128

W = PAD_X + COLS * (TW + PAD_X)
H = HDR_H + ROWS * (TH + CAP_H + PAD_Y) + PAD_Y

sheet = Image.new('RGB', (W, H), (251, 250, 246))
draw = ImageDraw.Draw(sheet)

# Subtle dot-grid background on the storyboard sheet itself
for y in range(16, H, 26):
    for x in range(16, W, 26):
        draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(216, 212, 202))

# Editorial header banner
draw.rectangle((PAD_X, 24, W - PAD_X, 108), fill=(255, 244, 186), outline=(30, 30, 34), width=3)
draw.text((PAD_X + 24, 32), 'STORYBOARD — BARA DI BAWAH GAMBUT (KEBAKARAN HUTAN KALIMANTAN)', font=f_title, fill=(30, 30, 34))
draw.text((PAD_X + 24, 78), 'Gaya: Sketchnote  |  15,0 dtk @ 24 fps (1920x1080)  |  Tanpa narasi suara (foley pena + musik akustik)', font=f_sub, fill=(75, 72, 66))

for idx, s in enumerate(SHOTS):
    col = idx % COLS
    row = idx // COLS
    x0 = PAD_X + col * (TW + PAD_X)
    y0 = HDR_H + row * (TH + CAP_H + PAD_Y)

    # Find matching rendered still file (still.mjs names files t_<sec>.jpg)
    t_str = f"{s['t']:g}"
    cand = [
        os.path.join(STILLS, f"t_{t_str}.jpg"),
        os.path.join(STILLS, f"t_{s['t']:.2f}.jpg"),
        os.path.join(STILLS, f"t_{s['t']:.1f}.jpg"),
    ]
    img_path = next((p for p in cand if os.path.exists(p)), None)
    if not img_path:
        raise FileNotFoundError(f"Still not found for t={s['t']} in {STILLS}: tried {cand}")

    # Drop shadow + frame border
    draw.rectangle((x0 + 6, y0 + 6, x0 + TW + 6, y0 + TH + CAP_H + 6), fill=(214, 212, 206))
    draw.rectangle((x0, y0, x0 + TW, y0 + TH + CAP_H), fill=(255, 255, 255), outline=(30, 30, 34), width=3)

    im = Image.open(img_path).convert('RGB').resize((TW - 4, TH - 4), Image.Resampling.LANCZOS)
    sheet.paste(im, (x0 + 2, y0 + 2))
    draw.line((x0, y0 + TH, x0 + TW, y0 + TH), fill=(30, 30, 34), width=2)

    # Yellow shot badge + metadata + caption
    badge = f"{s['shot']}  ({s['dur']})"
    draw.rectangle((x0 + 12, y0 + TH + 10, x0 + 246, y0 + TH + 44), fill=(255, 215, 70), outline=(30, 30, 34), width=2)
    draw.text((x0 + 22, y0 + TH + 13), badge, font=f_shot, fill=(30, 30, 34))
    draw.text((x0 + 262, y0 + TH + 16), f"t={s['t']:.2f}s  |  {s['framing']}", font=f_meta, fill=(90, 86, 80))
    draw.text((x0 + 14, y0 + TH + 52), s['caption'], font=f_meta, fill=(30, 30, 34))

sheet.save(OUT, optimize=True)
print('saved storyboard:', OUT, sheet.size)
