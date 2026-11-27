#!/usr/bin/env python3
"""Render the 6 GSG Meta ad videos (9:16 master + 4:5 + 1:1) with ffmpeg.

No voiceover (per client). On-screen captions carry the message; a silent AAC
track is included so every file has audio. Captions are burned in with libass
and also exported as .srt.

Usage:  python3 tools/render_ads.py [A1 B2 ...]   (default: all)
Needs:  ffmpeg with libass, ImageMagick not required, Pillow, Inter font.
Website photos/videos are fetched once into WEB_DIR (see fetch_web()).
"""
import os, subprocess, sys, json, shutil, urllib.request
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UP = os.path.join(REPO, "footage/uploads-2026-11-27")
WEB_DIR = os.path.join(REPO, "footage/website")
WORK = os.environ.get("RENDER_WORK", "/tmp/gsg_render")
OUT = os.path.join(REPO, "output")
LOGO = os.path.join(REPO, "brand/logo.png")
WEB_BASE = "https://gsgsolutionsconstruction.com/wp-content/uploads/2026/11/"

PHONE = "(972) 559-4624"
GOLD = "#C9A24A"; DARK = (28, 25, 21); CREAM = "#F4F1E8"
ASS_GOLD = "&H004AA2C9"  # ASS colours are &HAABBGGRR
TERMS = "On qualifying projects. Limited time. See details."
FPS = 30
ASPECTS = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080), "16x9": (1920, 1080)}
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_XB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F_MED = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"

OFFERS = {
    "A": dict(badge="$1,500 OFF", end1="$1,500 OFF", end2="your remodel"),
    "B": dict(badge="FREE SHOWER DOOR", end1="FREE glass shower door", end2="with your bathroom remodel"),
}

# shot: (source, in_point_s, duration_s, motion, label)
#   source  "U:file" uploaded footage, "W:file" website photo (jpg), "WV:file" website video
#   motion  for stills: push | pull | left | right | up | hook (fast push)
# caption: (start, end, text)  *word* = brand-gold highlight, | = line break
V = {
 # Each video follows ONE real project, start to finish (project numbers = client's grouping of
 # output/bathroom-photos-numbered.jpg).
 "A1": dict(slug="before-after", offer="A", project="Plano kitchen", shots=[
    ("W:plano-kitchen-before-cabinets.jpg", 0, 0.7, "hook", "BEFORE"),
    ("W:plano-kitchen-after-white-shaker-cabinets.jpg", 0, 1.8, "push", "AFTER"),
    ("W:plano-kitchen-before-range.jpg", 0, 2.0, "left", "BEFORE"),
    ("W:plano-kitchen-before-sink-wall.jpg", 0, 2.0, "right", "BEFORE"),
    ("W:plano-kitchen-demo-damaged-wall.jpg", 0, 2.5, "push", "DEMO"),
    ("W:plano-kitchen-demo-damaged-wall.jpg", 0, 2.0, "up", "DEMO"),
    ("W:plano-kitchen-after-white-shaker-cabinets.jpg", 0, 2.5, "up", "AFTER"),
    ("W:plano-kitchen-after-island.jpg", 0, 2.5, "push", "AFTER"),
    ("W:plano-kitchen-before-cabinets.jpg", 0, 2.0, "pull", "BEFORE"),
    ("W:plano-kitchen-after-island.jpg", 0, 2.0, "pull", "AFTER")],
  caps=[(0.15, 2.5, "Same kitchen.|*Plano, TX.*"),
        (2.5, 4.5, "Here's how|we did it."),
        (4.5, 6.5, "Dark cabinets|and worn counters."),
        (6.5, 9.0, "Demo uncovered|*leak damage.*"),
        (9.0, 11.0, "We fixed it *right*|instead of covering it up."),
        (11.0, 13.5, "New *shaker cabinets*|and countertops."),
        (13.5, 16.0, "Plus a brand-new *island.*"),
        (16.0, 18.0, "From *this*…"),
        (18.0, 20.0, "…to *this.*")]),
 "A2": dict(slug="problem-solution", offer="A", project="Project 1 (bathroom)", shots=[
    ("U:bathroom-before-tub-curtain.jpg", 0, 1.5, "hook", "BEFORE"),
    ("U:bathroom-before-tub-curtain.jpg", 0, 1.5, "up", "BEFORE"),
    ("U:clip6_4E417110.mov", 1.8, 2.0, None, "DEMO"),
    ("U:clip6_4E417110.mov", 6.5, 2.0, None, "DEMO"),
    ("U:p1-new-plumbing-new-tub.jpg", 0, 2.5, "up", "ROUGH-IN"),
    ("U:tub-surround-tile-in-progress.jpg", 0, 2.5, "push", "TILE"),
    ("U:p1-clip_IMG_1761.mov", 0.0, 2.0, None, "AFTER"),
    ("U:p1-clip_IMG_1761.mov", 3.2, 2.5, None, "AFTER"),
    ("U:p1-clip_IMG_1761.mov", 5.5, 2.0, None, "AFTER"),
    ("W:p1-bath-after.jpg", 0, 1.5, "push", "AFTER")],
  caps=[(0.15, 3.0, "Tired of your|*outdated bathroom?*"),
        (3.0, 5.0, "Demo day:|out with the *old tile.*"),
        (5.0, 7.0, "Stripped down|to the *studs.*"),
        (7.0, 9.5, "A new tub and|*new plumbing.*"),
        (9.5, 12.0, "*Large-format tile*|with a built-in niche."),
        (12.0, 14.0, "The same bathroom,|*finished.*"),
        (14.0, 16.5, "From demo day|to *done.*"),
        (16.5, 20.0, "One *project manager*|from start to finish.")]),
 "A3": dict(slug="trust-local", offer="A", project="Rowlett full-house remodel", shots=[
    ("W:rowlett-full-house-before-gable-window.jpg", 0, 1.5, "hook", "BEFORE"),
    ("W:rowlett-full-house-gable-window.jpg", 0, 1.5, "push", "AFTER"),
    ("W:rowlett-full-house-before-dormer.jpg", 0, 2.0, "up", "BEFORE"),
    ("W:rowlett-full-house-dormer-new-windows.jpg", 0, 2.0, "push", "AFTER"),
    ("W:rowlett-full-house-exterior-painting-crew.jpg", 0, 2.0, "left", None),
    ("W:rowlett-full-house-kitchen-cabinets.jpg", 0, 2.5, "push", None),
    ("W:rowlett-full-house-remodel-final-walkthrough.mp4", 49.0, 2.5, None, None),
    ("W:rowlett-full-house-remodel-final-walkthrough.mp4", 39.0, 2.5, None, None),
    ("W:rowlett-full-house-shower-lit-niche.jpg", 0, 2.0, "up", None),
    ("W:rowlett-full-house-exterior-chimney-trim.jpg", 0, 1.5, "pull", "AFTER")],
  caps=[(0.15, 3.0, "This *Rowlett* home,|before and after."),
        (3.0, 7.0, "New trim, siding,|and *windows.*"),
        (7.0, 9.5, "Our team has *15 years*|of construction experience."),
        (9.5, 12.0, "We're *insured* and use|licensed subcontractors."),
        (12.0, 14.5, "And we're|*Google Guaranteed.*"),
        (14.5, 17.0, "*50+ projects* completed|since 2024."),
        (17.0, 20.0, "Inside and out,|*start to finish.*")]),
 "B1": dict(slug="before-after", offer="B", project="Project 2 (tub to walk-in)", shots=[
    ("W:p2-bath-before.jpg", 0, 0.7, "hook", "BEFORE"),
    ("W:p2-bath-after.jpg", 0, 1.8, "push", "AFTER"),
    ("W:p2-bath-before.jpg", 0, 2.0, "up", "BEFORE"),
    ("U:clip5_278a3b0d.mp4", 0.0, 2.5, None, "IN PROGRESS"),
    ("U:clip5_278a3b0d.mp4", 3.5, 2.5, None, "IN PROGRESS"),
    ("U:clip5_278a3b0d.mp4", 7.5, 2.5, None, "IN PROGRESS"),
    ("W:p2-bath-after.jpg", 0, 2.5, "up", "AFTER"),
    ("W:p2-bath-after.jpg", 0, 2.5, "pull", "AFTER"),
    ("W:p2-bath-before.jpg", 0, 1.5, "pull", "BEFORE"),
    ("W:p2-bath-after.jpg", 0, 1.5, "push", "AFTER")],
  caps=[(0.15, 2.5, "The same bathroom,|*before and after.*"),
        (2.5, 4.5, "It started with|an *old tub.*"),
        (4.5, 7.0, "We took out the tub|and built a *walk-in shower.*"),
        (7.0, 9.5, "*Floor-to-ceiling* tile."),
        (9.5, 12.0, "A mosaic floor|and *accent band.*"),
        (12.0, 14.5, "Then the|*glass door* goes in."),
        (14.5, 17.0, "Remodel with us,|and the door is *free.*"),
        (17.0, 18.5, "From *this*…"),
        (18.5, 20.0, "…to *this.*")]),
 "B2": dict(slug="problem-solution", offer="B", project="Project 6 (Rockwall)", shots=[
    ("W:p6-rockwall-reel.mp4", 3.0, 1.5, "band", "BEFORE"),
    ("W:p6-rockwall-reel.mp4", 4.5, 1.5, "band", "BEFORE"),
    ("W:p6-rockwall-reel.mp4", 5.5, 2.5, "band", "DEMO"),
    ("W:p6-rockwall-reel.mp4", 8.5, 2.5, "band", "DEMO"),
    ("W:p6-rockwall-reel.mp4", 12.0, 2.5, "band", "REBUILD"),
    ("W:p6-rockwall-waterproofing.jpg", 0, 2.5, "push", "WATERPROOFING"),
    ("W:p6-rockwall-reel.mp4", 17.0, 2.5, "band", "WATERPROOFING"),
    ("W:p6-rockwall-after.jpg", 0, 2.5, "up", "AFTER"),
    ("W:p6-rockwall-after-2.png", 0, 2.0, "pull", "AFTER")],
  caps=[(0.15, 3.0, "Tired of your|*outdated bathroom?*"),
        (3.0, 5.5, "Demo uncovered|*termite damage.*"),
        (5.5, 8.0, "Rotted studs|can't support tile."),
        (8.0, 10.5, "So we *rebuilt*|the framing."),
        (10.5, 13.0, "Then we *waterproofed*|and leveled the walls."),
        (13.0, 15.5, "All before|the first tile went up."),
        (15.5, 18.0, "Finished with a|*glass shower door.*"),
        (18.0, 20.0, "The same bathroom|in *Rockwall, TX.*")]),
 "B3": dict(slug="trust-local", offer="B", project="Project 9 (glass door install)", shots=[
    ("U:clip3_IMG_3255.mov", 0.0, 1.5, None, None),
    ("U:shower-glass-door-install-handle.jpg", 0, 2.5, "push", "INSTALL"),
    ("U:shower-glass-door-install-caulk.jpg", 0, 2.5, "up", "INSTALL"),
    ("U:clip3_IMG_3255.mov", 1.5, 2.0, None, "FINISHED"),
    ("U:clip3_IMG_3255.mov", 3.5, 2.5, None, "FINISHED"),
    ("U:clip3_IMG_3255.mov", 6.0, 2.5, None, "FINISHED"),
    ("U:clip3_IMG_3255.mov", 8.5, 2.5, None, "FINISHED"),
    ("U:clip3_IMG_3255.mov", 11.0, 2.0, None, "FINISHED"),
    ("U:clip3_IMG_3255.mov", 13.0, 2.0, None, "FINISHED")],
  caps=[(0.15, 3.0, "*DFW homeowners,*|meet your local team."),
        (3.0, 5.5, "Our crew installed|this *glass door.*"),
        (5.5, 8.0, "Our team has *15 years*|of construction experience."),
        (8.0, 10.5, "We're *insured* and|*Google Guaranteed.*"),
        (10.5, 13.0, "Every job has a *1-year*|workmanship warranty."),
        (13.0, 15.5, "Plus a dedicated|*project manager.*"),
        (15.5, 18.0, "Choose your door|from *our selection.*"),
        (18.0, 20.0, "It's *free* with your|bathroom remodel.")]),
}
END_DUR = 5.0
BADGE_T = (1.0, 4.5)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED: {' '.join(cmd)}\n{r.stderr[-3000:]}")


def fetch_web(name):
    os.makedirs(WEB_DIR, exist_ok=True)
    p = os.path.join(WEB_DIR, name)
    if not os.path.exists(p):
        run(["curl", "-sfL", "-o", p, WEB_BASE + name])
    return p


def src_path(src):
    kind, name = src.split(":", 1)
    if kind == "U":
        p = os.path.join(UP, name)
        if name == "clip1_IMG_2556.jpg" and not os.path.exists(p):  # 0.1s live-photo clip -> still
            run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(UP, "clip1_IMG_2556.mov"), "-frames:v", "1", "-q:v", "2", p])
        return p
    return fetch_web(name)


def render_shot(i, shot, W, H, d):
    src, t_in, dur, motion, _ = shot
    p = src_path(src)
    out = os.path.join(d, f"s{i:02d}.mp4")
    n = round(dur * FPS)
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-an", "-r", str(FPS)]
    if p.lower().endswith((".jpg", ".jpeg", ".png")):
        S = 3  # supersample so zoompan's integer steps stay smooth
        cover = f"scale={W*S}:{H*S}:force_original_aspect_ratio=increase,crop={W*S}:{H*S}"
        Z = {"push": ("1+0.10*on/{n}", "c", "c"), "pull": ("1.10-0.10*on/{n}", "c", "c"),
             "hook": ("1+0.18*on/{n}", "c", "c"),
             "left": ("1.12", "(iw-iw/zoom)*(1-on/{n})", "c"), "right": ("1.12", "(iw-iw/zoom)*on/{n}", "c"),
             "up": ("1.12", "c", "(ih-ih/zoom)*(1-on/{n})")}[motion or "push"]
        z, x, y = (s.format(n=n) for s in Z)
        x = "iw/2-(iw/zoom/2)" if x == "c" else x
        y = "ih/2-(ih/zoom/2)" if y == "c" else y
        vf = f"{cover},zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS},setsar=1"
        run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", vf, "-frames:v", str(n)] + enc + [out])
    elif motion == "band":
        # Finished reel with burned-in text: keep only the clean middle band (20.5%-68.5% of height),
        # shown full-width over a blurred, darkened copy of itself.
        fc = (f"[0:v]crop=iw:ih*0.48:0:ih*0.205,split[a][b];"
              f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.18[bg];"
              f"[b]scale={W}:-2:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS},setsar=1[v]")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t_in), "-i", p, "-filter_complex", fc, "-map", "[v]",
             "-frames:v", str(n)] + enc + [out])
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},setsar=1"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(t_in), "-i", p, "-vf", vf, "-frames:v", str(n)] + enc + [out])
    return out


def fit_font(path, text, size, max_w):
    while True:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= max_w or size < 20:
            return f
        size -= 2


def end_card_png(offer, W, H, path):
    o = OFFERS[offer]
    img = Image.new("RGB", (W, H), DARK)
    dr = ImageDraw.Draw(img)
    # Content box: 9:16 keeps everything between 14% and 65% height, shifted off the right edge.
    if H > W * 1.5:
        top, bot, cx, maxw = int(H * 0.15), int(H * 0.64), W // 2 - 40, 820
    else:
        top, bot, cx, maxw = int(H * 0.07), int(H * 0.93), W // 2, 900
    logo = Image.open(LOGO).convert("RGB")
    bbox = Image.eval(logo, lambda v: 255 if v > 45 else 0).convert("L").getbbox()
    logo = logo.crop(bbox)
    avail = bot - top
    lw = min(int(maxw * 0.70), int(avail * 0.24 * logo.width / logo.height))
    logo = logo.resize((lw, int(lw * logo.height / logo.width)), Image.LANCZOS)
    # vertical rhythm
    f1 = fit_font(F_BLACK, o["end1"], int(avail * 0.13), maxw)
    f2 = fit_font(F_SB, o["end2"], int(avail * 0.062), maxw)
    fpill = ImageFont.truetype(F_XB, int(avail * 0.058))
    fphone = fit_font(F_BLACK, PHONE, int(avail * 0.115), maxw)
    farea = ImageFont.truetype(F_SB, int(avail * 0.055))
    fterms = fit_font(F_MED, TERMS, int(avail * 0.036), maxw)
    gap = int(avail * 0.022)
    blocks = [("logo", logo.height + gap), ("t1", f1.size * 1.15), ("t2", f2.size * 1.2), ("pill", fpill.size * 1.9),
              ("phone", fphone.size * 1.15), ("area", farea.size * 1.2), ("terms", fterms.size * 1.3)]
    total = sum(h for _, h in blocks) + gap * (len(blocks) - 1)
    y = top + max(0, (avail - total) // 2)
    for k, h in blocks:
        if k == "logo":
            img.paste(logo, (cx - logo.width // 2, int(y)))
        elif k == "t1":
            dr.text((cx, y), o["end1"], font=f1, fill=GOLD, anchor="mt")
        elif k == "t2":
            dr.text((cx, y), o["end2"], font=f2, fill=CREAM, anchor="mt")
        elif k == "pill":
            txt = "FREE ESTIMATE"; tw = fpill.getlength(txt); ph = h * 0.92
            dr.rounded_rectangle([cx - tw / 2 - ph * 0.6, y, cx + tw / 2 + ph * 0.6, y + ph], radius=ph / 2, fill=GOLD)
            dr.text((cx, y + ph / 2), txt, font=fpill, fill=DARK, anchor="mm")
        elif k == "phone":
            dr.text((cx, y), PHONE, font=fphone, fill="white", anchor="mt")
        elif k == "area":
            dr.text((cx, y), "Rowlett & DFW", font=farea, fill=CREAM, anchor="mt")
        elif k == "terms":
            dr.text((cx, y), TERMS, font=fterms, fill="#B9B5A8", anchor="mt")
        y += h + gap
    img.save(path)


def render_end(offer, W, H, d):
    png = os.path.join(d, "end.png"); end_card_png(offer, W, H, png)
    out = os.path.join(d, "end.mp4"); n = round(END_DUR * FPS)
    # gentle settle-in: 1.04 -> 1.0 over the first second, then hold (last frame static & readable)
    vf = (f"scale={W*2}:{H*2},zoompan=z='if(lt(on,30),1.04-0.04*on/30,1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={n}:s={W}x{H}:fps={FPS},setsar=1")
    run(["ffmpeg", "-v", "error", "-y", "-i", png, "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium",
         "-crf", "16", "-pix_fmt", "yuv420p", "-an", "-r", str(FPS), out])
    return out, png


def ts_ass(t):
    cs = int(round(t * 100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"


def ts_srt(t):
    ms = int(round(t * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def ass_text(t):
    out, gold = "", False
    for ch in t:
        if ch == "*":
            gold = not gold; out += "{\\c" + (ASS_GOLD if gold else "&H00FFFFFF") + "&}"
        elif ch == "|":
            out += "\\N"
        else:
            out += ch
    return out


def make_ass(v, W, H, path):
    tall = H > W * 1.5
    cap_fs = {1920: 84, 1350: 72, 1080: 66}[H]
    # 9:16 Reels safe zone: text between 14% and 65% of height, clear of the right-side buttons.
    cap_bottom = int(H * 0.64) if tall else int(H * 0.90)
    badge_top = int(H * 0.15) if tall else int(H * 0.05)
    label_top = badge_top + (150 if tall else 120)
    mL, mR = (70, 190) if tall else (60, 60)
    styles = [
        f"Style: Cap,Inter ExtraBold,{cap_fs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,7,3,2,{mL},{mR},{H-cap_bottom},1",
        f"Style: Badge,Inter Black,{cap_fs+22},&H00151916,&H00151916,{ASS_GOLD},{ASS_GOLD},0,0,0,0,100,100,1,0,3,18,0,8,{mL},{mR},{badge_top},1",
        f"Style: Label,Inter ExtraBold,{int(cap_fs*0.62)},&H00FFFFFF,&H00FFFFFF,&H50151916,&H50151916,0,0,0,0,100,100,3,0,3,12,0,8,{mL},{mR},{label_top},1",
    ]
    ev = []
    pop = "{\\fscx86\\fscy86\\t(0,140,\\fscx100\\fscy100)}"
    for a, b, t in v["caps"]:
        ev.append(f"Dialogue: 2,{ts_ass(a)},{ts_ass(b)},Cap,,0,0,0,,{pop}{ass_text(t)}")
    ev.append(f"Dialogue: 1,{ts_ass(BADGE_T[0])},{ts_ass(BADGE_T[1])},Badge,,0,0,0,,{{\\fad(120,200)}}{pop}{OFFERS[v['offer']]['badge']}")
    t = 0.0
    for s in v["shots"]:
        if s[4]:
            ev.append(f"Dialogue: 0,{ts_ass(t)},{ts_ass(t+s[2])},Label,,0,0,0,,{s[4]}")
        t += s[2]
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           *styles, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", *ev]
    open(path, "w").write("\n".join(hdr) + "\n")


def make_srt(v, total, path):
    rows = [(a, b, t.replace("*", "").replace("|", "\n")) for a, b, t in v["caps"]]
    o = OFFERS[v["offer"]]
    rows.append((total - END_DUR, total, f"{o['end1']} {o['end2']}\nFree Estimate · {PHONE} · Rowlett & DFW\n{TERMS}"))
    with open(path, "w") as f:
        for i, (a, b, t) in enumerate(rows, 1):
            f.write(f"{i}\n{ts_srt(a)} --> {ts_srt(b)}\n{t}\n\n")


def landscape(seg, W, H):
    out = seg.replace(".mp4", "_land.mp4")
    fc = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"boxblur=40:3,eq=brightness=-0.22[bg];[b]scale=-2:{H}:flags=lanczos[fg];"
          f"[bg][fg]overlay=(W-w)/2:0,setsar=1[v]")
    run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264",
         "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-an", "-r", str(FPS), out])
    return out


def render(vid):
    v = V[vid]
    name = f"{vid}_{v['slug']}"
    outdir = os.path.join(OUT, f"offer-{v['offer']}"); os.makedirs(outdir, exist_ok=True)
    total = sum(s[2] for s in v["shots"]) + END_DUR
    assert 20 <= total < 30, (vid, total)
    assert all(1.5 <= s[2] <= 3.0 or i == 0 for i, s in enumerate(v["shots"])), vid
    for asp, (W, H) in ASPECTS.items():
        d = os.path.join(WORK, name, asp); os.makedirs(d, exist_ok=True)
        if W > H:  # landscape: render the shot at 4:5, then centre it over a blurred copy of itself
            segs = [landscape(render_shot(i, s, 1080, 1350, d), W, H) for i, s in enumerate(v["shots"])]
        else:
            segs = [render_shot(i, s, W, H, d) for i, s in enumerate(v["shots"])]
        end, png = render_end(v["offer"], W, H, d)
        lst = os.path.join(d, "list.txt")
        open(lst, "w").write("".join(f"file '{s}'\n" for s in segs + [end]))
        ass = os.path.join(d, "caps.ass"); make_ass(v, W, H, ass)
        out = os.path.join(outdir, f"{name}_{asp}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
             "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
             "-vf", f"ass={ass}", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-profile:v", "high",
             "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.3f}",
             "-movflags", "+faststart", out])
        if asp == "9x16":
            make_srt(v, total, os.path.join(outdir, f"{name}.srt"))
        print(f"  {os.path.relpath(out, REPO)}  ({total:.1f}s)", flush=True)


if __name__ == "__main__":
    for vid in (sys.argv[1:] or list(V)):
        print(vid, flush=True); render(vid)
