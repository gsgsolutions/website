#!/usr/bin/env python3
"""Custom Meta thumbnails for B4: finished Rockwall shower + offer lockup."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_ads as R
SRC = os.path.join(R.REPO, "footage/uploads-2026-11-28/rockwall-after-gold-sliding-door.jpg")
OUT = os.path.join(R.REPO, "output/offer-B/thumbnails"); os.makedirs(OUT, exist_ok=True)
GOLD = (201, 162, 74)

def cover(img, W, H):
    s = max(W / img.width, H / img.height); im = img.resize((int(img.width*s)+1, int(img.height*s)+1), Image.LANCZOS)
    return im.crop(((im.width-W)//2, (im.height-H)//2, (im.width-W)//2+W, (im.height-H)//2+H))

def shadow_text(base, xy, text, font, fill, anchor="mt", blur=8, alpha=170):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((xy[0], xy[1]+4), text, font=font, fill=(0, 0, 0, alpha), anchor=anchor)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(base).text(xy, text, font=font, fill=fill, anchor=anchor)

def grad(W, H, top_a, bot_a, top_end=.45, bot_start=.55):
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        if y < H*top_end: a = top_a * (1 - y/(H*top_end))
        if y > H*bot_start: a = max(a, bot_a * (y - H*bot_start)/(H*(1-bot_start)))
        g.putpixel((0, y), int(a))
    return g.resize((W, H))

def logo(w):
    lg = Image.open(R.LOGO).convert("RGB"); lg = lg.crop(Image.eval(lg, lambda v: 255 if v > 45 else 0).convert("L").getbbox())
    lg = lg.resize((w, int(w*lg.height/lg.width)), Image.LANCZOS)
    mask = Image.eval(lg.convert("L"), lambda v: min(255, max(0, (v-30)*4)))
    rgba = lg.convert("RGBA"); rgba.putalpha(mask); return rgba

def make(W, H, name):
    src = Image.open(SRC).convert("RGB")
    land = W > H
    if land:
        bg = cover(src, W, H).filter(ImageFilter.GaussianBlur(30)); bg = ImageEnhance.Brightness(bg).enhance(.45)
        ph = cover(src, int(H*.78), H); bg.paste(ph, (W - ph.width - 60, 0))
        img = bg.convert("RGBA"); cx = int((W - ph.width - 60) / 2); top = int(H*.16)
    else:
        img = ImageEnhance.Contrast(cover(src, W, H)).enhance(1.05).convert("RGBA")
        img.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)]*3, grad(W, H, 215, 200))))
        cx = W // 2; top = int(H * (.15 if H > W*1.5 else .06))
    s = min(W, H) / 1080 * (0.85 if land else 1)
    F = lambda f, n: ImageFont.truetype(f, int(n*s))
    shadow_text(img, (cx, top), "FREE", F(R.F_BLACK, 250), GOLD)
    y = top + int(250*s*1.02)
    shadow_text(img, (cx, y), "GLASS SHOWER DOOR", F(R.F_XB, 84), "white"); y += int(100*s)
    shadow_text(img, (cx, y), "with your bathroom remodel", F(R.F_SB, 46), (240, 236, 226))
    lg = logo(int(300*s)); by = (H - lg.height - int(H*.06)) if land else int(H*(.62 if H > W*1.5 else .80))
    if land: by = int(H*.68)
    img.alpha_composite(lg, (cx - lg.width//2, by))
    shadow_text(img, (cx, by + lg.height + int(18*s)), "ROWLETT  &  DFW  ·  FREE ESTIMATES", F(R.F_SB, 32), GOLD)
    p = os.path.join(OUT, f"B4_thumbnail_{name}.jpg"); img.convert("RGB").save(p, quality=92); print(p)

for n, (W, H) in {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080), "16x9": (1920, 1080)}.items():
    make(W, H, n)
