#!/usr/bin/env python3
"""GSG Meta ads, v2 "premium" look.

Differences from v1 (render_ads.py):
  * Text perfectly centred, no thick outlines: soft shadow + a subtle dark gradient behind the text zone.
  * Fewer, calmer captions (one idea per 3-4 s) that fade/rise in; small letter-spaced gold stage labels.
  * Cross-dissolves between shots and a wipe "slider" reveal for before -> after.
  * Light colour grade + vignette; refined offer lockup (gold type, no yellow box); premium end card.
Reuses the shot renderer and helpers from render_ads.py.
Usage: python3 tools/render_v2.py A2 [--aspects 9x16,4x5,1x1,16x9]
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_ads as R

OUT = os.path.join(R.REPO, "output")
WORK = "/tmp/gsg_render_v2"
FPS = 30
T = 0.35            # cross-dissolve length
PAD = 0.6           # every segment is rendered this much longer so any transition fits
END_DUR = 5.0
ASPECTS = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080), "16x9": (1920, 1080)}
GOLD = (201, 162, 74); DARK = (22, 20, 17)
ASS_GOLD = "&H004AA2C9"

# shot: (source, in_s, dur_s, motion, stage_label, transition_into_this_shot)
V2 = {
 "A2": dict(slug="problem-solution", offer="A", project="Project 1 (bathroom)", shots=[
    ("U:bathroom-before-tub-curtain.jpg", 0, 0.8, "hook", "BEFORE", None),
    ("W:p1-bath-after.jpg", 0, 2.2, "push", "AFTER", "wipeleft"),
    ("U:clip6_4E417110.mov", 1.8, 2.0, None, "DEMO", "fade"),
    ("U:clip6_4E417110.mov", 6.5, 2.0, None, "DEMO", "fade"),
    ("U:p1-new-plumbing-new-tub.jpg", 0, 2.5, "up", "ROUGH-IN", "fade"),
    ("U:tub-surround-tile-in-progress.jpg", 0, 2.5, "push", "TILE", "fade"),
    ("U:p1-clip_IMG_1761.mov", 0.0, 2.0, None, "FINISHED", "fade"),
    ("U:p1-clip_IMG_1761.mov", 4.8, 2.5, None, "FINISHED", "fade"),
    ("W:p1-bath-after.jpg", 0, 3.5, "pull", "FINISHED", "fade")],
  caps=[(0.25, 3.0, "Tired of your|*outdated bathroom?*"),
        (3.1, 7.0, "We took it down|to the *studs.*"),
        (7.1, 12.0, "New tub, new plumbing,|*new tile.*"),
        (12.1, 16.5, "The same bathroom,|*finished.*"),
        (16.6, 20.0, "One *project manager*|from start to finish.")]),
}

OFFER = {"A": ("$1,500 OFF", "YOUR REMODEL"), "B": ("FREE GLASS DOOR", "WITH YOUR BATHROOM REMODEL")}
END = {"A": ("$1,500 OFF", "your remodel"), "B": ("FREE glass shower door", "with your bathroom remodel")}


def layout(W, H):
    """Vertical positions (px) for each format. Text is always horizontally centred."""
    if H > W * 1.5:   # 9:16 - keep inside 14%..65% (Reels UI), centred, clear of right-side buttons
        return dict(offer_y=int(H*.165), cap_bottom=int(H*.625), label_y=int(H*.505), cap_fs=78, side=150)
    if W > H:         # 16:9
        return dict(offer_y=int(H*.07), cap_bottom=int(H*.86), label_y=int(H*.66), cap_fs=60, side=420)
    return dict(offer_y=int(H*.07), cap_bottom=int(H*.88), label_y=int(H*.70), cap_fs=68, side=100)


def gradient_png(W, H, L, path):
    """Soft darkening behind the caption zone + top edge, so white text reads without outlines."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = img.load()
    c_top, c_bot = L["label_y"] - int(H*.10), L["cap_bottom"] + int(H*.06)
    for y in range(H):
        a = 0.0
        if c_top <= y <= c_bot:
            m = (y - c_top) / max(1, c_bot - c_top)
            a = 0.42 * math.sin(math.pi * min(1, max(0, m)))
        a = max(a, 0.40 * max(0, 1 - y / (H * .28)))      # top fade for the offer lockup
        for x in range(W):
            px[x, y] = (0, 0, 0, int(255 * a))
    img.save(path)


def end_card(offer, W, H, path):
    img = Image.new("RGB", (W, H), DARK)
    glow = Image.new("L", (W, H), 0); g = ImageDraw.Draw(glow)
    r = int(max(W, H) * .55); g.ellipse([W//2-r, H//2-r, W//2+r, H//2+r], fill=60)
    glow = glow.filter(ImageFilter.GaussianBlur(r // 3))
    img = Image.composite(Image.new("RGB", (W, H), (48, 40, 28)), img, glow)
    d = ImageDraw.Draw(img)
    tall = H > W * 1.5
    top, bot = (int(H*.15), int(H*.64)) if tall else (int(H*.08), int(H*.92))
    cx = W // 2; maxw = min(W - 2*(170 if tall else 120), 900)
    logo = Image.open(R.LOGO).convert("RGB")
    logo = logo.crop(Image.eval(logo, lambda v: 255 if v > 45 else 0).convert("L").getbbox())
    avail = bot - top
    lw = min(int(maxw*.62), int(avail*.22*logo.width/logo.height))
    logo = logo.resize((lw, int(lw*logo.height/logo.width)), Image.LANCZOS)
    big, small = END[offer]
    f1 = R.fit_font(R.F_BLACK, big, int(avail*.12), maxw)
    f2 = ImageFont.truetype(R.F_MED, int(avail*.05))
    fp = ImageFont.truetype(R.F_SB, int(avail*.045))
    fph = R.fit_font(R.F_XB, R.PHONE, int(avail*.10), maxw)
    fa = ImageFont.truetype(R.F_SB, int(avail*.036))
    ft = R.fit_font(R.F_MED, R.TERMS, int(avail*.032), maxw)
    gap = int(avail*.03)
    blocks = [("logo", logo.height), ("rule", 6), ("t1", f1.size*1.1), ("t2", f2.size*1.3), ("pill", fp.size*2.1),
              ("phone", fph.size*1.15), ("area", fa.size*1.4), ("terms", ft.size*1.3)]
    y = top + max(0, (avail - sum(h for _, h in blocks) - gap*(len(blocks)-1)) // 2)
    for k, h in blocks:
        if k == "logo": img.paste(logo, (cx - logo.width//2, int(y)))
        elif k == "rule": d.line([cx-int(maxw*.18), y+3, cx+int(maxw*.18), y+3], fill=GOLD, width=2)
        elif k == "t1": d.text((cx, y), big, font=f1, fill=GOLD, anchor="mt")
        elif k == "t2": d.text((cx, y), small, font=f2, fill=(240, 236, 226), anchor="mt")
        elif k == "pill":
            txt = "FREE ESTIMATE"; tw = fp.getlength(txt); ph = h*.9
            d.rounded_rectangle([cx-tw/2-ph*.7, y, cx+tw/2+ph*.7, y+ph], radius=ph/2, outline=GOLD, width=3)
            d.text((cx, y+ph/2), txt, font=fp, fill=GOLD, anchor="mm")
        elif k == "phone": d.text((cx, y), R.PHONE, font=fph, fill="white", anchor="mt")
        elif k == "area":
            t = "R O W L E T T   &   D F W"; d.text((cx, y), t, font=fa, fill=(200, 194, 180), anchor="mt")
        elif k == "terms": d.text((cx, y), R.TERMS, font=ft, fill=(150, 145, 135), anchor="mt")
        y += h + gap
    img.save(path)


def ass_file(v, W, H, L, path):
    cx = W // 2
    st = [
      f"Style: Cap,Inter,{L['cap_fs']},&H00FFFFFF,&H00FFFFFF,&H70000000,&H50000000,-1,0,0,0,100,100,0.5,0,1,1.5,3,2,{L['side']},{L['side']},0,1",
      f"Style: Label,Inter SemiBold,{int(L['cap_fs']*.48)},{ASS_GOLD},{ASS_GOLD},&H70000000,&H50000000,0,0,0,0,100,100,8,0,1,1,2,5,0,0,0,1",
      f"Style: Offer,Inter Black,{int(L['cap_fs']*1.45)},{ASS_GOLD},{ASS_GOLD},&H80000000,&H40000000,0,0,0,0,100,100,1,0,1,1.5,4,8,0,0,0,1",
      f"Style: OfferSub,Inter SemiBold,{int(L['cap_fs']*.50)},&H00FFFFFF,&H00FFFFFF,&H70000000,&H50000000,0,0,0,0,100,100,7,0,1,1,2,8,0,0,0,1",
    ]
    ev = []
    yb = L["cap_bottom"]
    for a, b, t in v["caps"]:
        txt = R.ass_text(t)
        ev.append(f"Dialogue: 3,{R.ts_ass(a)},{R.ts_ass(b)},Cap,,0,0,0,,{{\\an2\\blur3\\fad(220,180)\\move({cx},{yb+24},{cx},{yb},0,320)}}{txt}")
    # stage labels (centred, letter-spaced, with thin gold rules either side)
    t = 0.0; ly = L["label_y"]; rw = int(L["cap_fs"]*1.2)
    for s in v["shots"]:
        if s[4]:
            ev.append(f"Dialogue: 2,{R.ts_ass(t+0.1)},{R.ts_ass(t+s[2])},Label,,0,0,0,,{{\\an5\\pos({cx},{ly})\\fad(200,150)}}{s[4]}")
        t += s[2]
    # offer lockup 0.9-4.6 s
    o1, o2 = OFFER[v["offer"]]; oy = L["offer_y"]
    ev.append(f"Dialogue: 4,{R.ts_ass(0.9)},{R.ts_ass(4.6)},Offer,,0,0,0,,{{\\an8\\pos({cx},{oy})\\blur1\\fad(250,250)\\fscx92\\fscy92\\t(0,300,\\fscx100\\fscy100)}}{o1}")
    sub_y = oy + int(L["cap_fs"]*1.45*1.18)
    ev.append(f"Dialogue: 4,{R.ts_ass(1.1)},{R.ts_ass(4.6)},OfferSub,,0,0,0,,{{\\an8\\pos({cx},{sub_y})\\fad(250,250)}}{o2}")
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           *st, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", *ev]
    open(path, "w").write("\n".join(hdr) + "\n")


def render(vid, aspects):
    v = V2[vid]; name = f"{vid}_{v['slug']}"
    outdir = os.path.join(OUT, f"offer-{v['offer']}")
    body = sum(s[2] for s in v["shots"]); total = body + END_DUR
    for asp in aspects:
        W, H = ASPECTS[asp]; L = layout(W, H)
        d = os.path.join(WORK, name, asp); os.makedirs(d, exist_ok=True)
        segs = []
        for i, s in enumerate(v["shots"]):
            shot = (s[0], s[1], s[2] + PAD, s[3], s[4])
            if W > H:
                segs.append(R.landscape(R.render_shot(i, shot, 1080, 1350, d), W, H))
            else:
                segs.append(R.render_shot(i, shot, W, H, d))
        ec = os.path.join(d, "end.png"); end_card(v["offer"], W, H, ec)
        endv = os.path.join(d, "end.mp4")
        R.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(END_DUR + PAD), "-i", ec, "-vf", f"fps={FPS},format=yuv420p",
               "-c:v", "libx264", "-crf", "16", "-r", str(FPS), endv])
        grad = os.path.join(d, "grad.png"); gradient_png(W, H, L, grad)
        ass = os.path.join(d, "caps.ass"); ass_file(v, W, H, L, ass)
        inputs = []; [inputs.extend(["-i", p]) for p in segs + [endv]]
        n = len(segs) + 1
        fc = []; prev = "[0:v]"; off = 0.0
        trans = [s[5] for s in v["shots"]] + ["fade"]
        for k in range(1, n):
            off += (v["shots"][k-1][2])
            tr = trans[k] or "fade"; dur = 0.6 if tr == "wipeleft" else (0.5 if k == n-1 else T)
            fc.append(f"{prev}[{k}:v]xfade=transition={tr}:duration={dur}:offset={off:.3f}[x{k}]"); prev = f"[x{k}]"
        gi = n
        fc.append(f"{prev}eq=contrast=1.06:saturation=1.08:brightness=0.005,vignette=PI/8[g]")
        fc.append(f"[g][{gi}:v]overlay=0:0:enable='lt(t,{body})'[o]")
        fc.append(f"[o]ass={ass},trim=duration={total},setpts=PTS-STARTPTS,format=yuv420p[v]")
        out = os.path.join(outdir, f"{name}_{asp}.mp4")
        R.run(["ffmpeg", "-v", "error", "-y", *inputs, "-loop", "1", "-i", grad, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
               "-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{gi+1}:a", "-c:v", "libx264", "-preset", "slow",
               "-crf", "18", "-profile:v", "high", "-r", str(FPS), "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}",
               "-movflags", "+faststart", out])
        if asp == "9x16":
            R.make_srt(dict(caps=v["caps"], offer=v["offer"]), total, os.path.join(outdir, f"{name}.srt"))
        print(f"  {os.path.relpath(out, R.REPO)}  ({total:.1f}s)", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    asp = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--aspects=")), "9x16,4x5,1x1,16x9").split(",")
    for vid in args or list(V2):
        print(vid, flush=True); render(vid, asp)
