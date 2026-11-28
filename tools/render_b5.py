#!/usr/bin/env python3
"""B5 'Handyman vs. pro' ad: licensed handyman-fail clip (creator permission obtained by client) as the hook,
then ONE real GSG project (Rockwall) start to finish, glass-door offer, Brian voiceover lines from B4, upbeat music.
Usage: python3 tools/render_b5.py [9x16,4x5,1x1,16x9]
"""
import os, sys
from PIL import Image, ImageFont, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_ads as R
import render_v2 as V
import render_b4 as B4

N = B4.N
IG = os.path.join(R.REPO, "footage/licensed/handyman-fail_ig-screenrecording.mov")
SHOTS = [  # (source, in, dur, motion, darkness, label)
    ("IG", 0.0, 4.2, None, .25, None),
    (N+"85271EE7-88F4-41E2-980F-E81324F3DF96.mov", 0.2, 2.4, None, .5, "BEFORE"),
    (N+"3F165B96-664C-45EA-A431-B582DFA0FC3A.mov", 9.5, 2.2, None, .55, "DEMO"),
    (N+"3F165B96-664C-45EA-A431-B582DFA0FC3A.mov", 13.0, 2.0, None, .55, "DEMO"),
    (N+"1D54EFCB-D9F5-43E5-8ED5-B5B68598CE6D.mov", 1.5, 2.0, None, .55, "REBUILD"),
    (N+"fd49d74e-5c57-48ec-bdd8-993813877d57.mp4", 0.3, 2.0, None, .55, "NEW FRAMING"),
    (N+"IMG_5715.mov", 5.0, 2.2, None, .55, "WATERPROOFING"),
    (N+"IMG_5716.mov", 3.0, 2.0, None, .55, "WATERPROOFING"),
    (N+"rockwall-after-gold-sliding-door.jpg", 0, 2.6, "push", .3, "FINISHED"),
    ("W:p6-rockwall-after-2.png", 0, 2.4, "pull", .3, "FINISHED"),
]
END_DUR = 5.2
VO = [(4.35, "vo2.mp3"), (8.95, "vo3.mp3"), (19.25, "vo4.mp3"), (24.15, "vo5.mp3")]   # B4 lines: offer / trust / choose+date / call
MDIR = os.path.join(R.REPO, "output/offer-B/motion")
GOLD = V.ASS_GOLD; WHITE = "&H00FFFFFF"; MUTED = "&H00A8B5B9"


def emoji_png(path, px):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), "😂", font=f, embedded_color=True)
    im = im.crop(im.getbbox()).resize((px, px), Image.LANCZOS); im.save(path)


def ass(W, H, path):
    tall = H > W * 1.5
    s = min(W, H) / 1080 * (1.0 if tall else 0.92); cx = W // 2
    mid = int(H * (.40 if tall else .46)); fs = lambda v: int(v * s)
    ev = []
    def ln(a, b, text, y, size, color=WHITE, font="Inter", bold=True, extra="", an=5, x=None):
        x = cx if x is None else x
        ev.append(f"Dialogue: 1,{R.ts_ass(a)},{R.ts_ass(b)},Base,,0,0,0,,{{\\an{an}\\fn{font}\\b{1 if bold else 0}\\fs{size}\\c{color}"
                  f"\\bord0\\shad2\\4c&H000000&\\4a&H50&\\blur0.6\\fad(240,200)\\move({x},{y+int(24*s)},{x},{y},0,350){extra}}}{text}")
    # hook over the handyman clip
    ln(0.15, 4.15, "Hired the cheapest", mid - fs(70), fs(96))
    ln(0.45, 4.15, "handyman?", mid + fs(40), fs(96), GOLD)
    ln(1.9, 4.15, "Think again.", mid + fs(170), fs(80))
    # small offer badge already during the hook (1.0-4.1 s)
    ev.append(f"Dialogue: 2,{R.ts_ass(1.0)},{R.ts_ass(4.1)},Pill,,0,0,0,,{{\\an5\\pos({cx},{int(H*(.17 if tall else .08))})\\fad(200,150)\\fscx90\\fscy90\\t(0,250,\\fscx100\\fscy100)}}  FREE GLASS SHOWER DOOR  ")
    # full offer right after the hook, with the voiceover (4.3-8.85 s)
    ln(4.3, 8.85, "FREE", mid - fs(110), fs(300), GOLD, "Inter Black", False, "\\fscx95\\fscy95\\t(0,300,\\fscx100\\fscy100)")
    ln(4.6, 8.85, "GLASS SHOWER DOOR", mid + fs(110), fs(80), WHITE, "Inter", True, "\\fsp2")
    ln(4.9, 8.85, "with your full bathroom remodel", mid + fs(205), fs(46), MUTED, "Inter SemiBold", False)
    # trust list while VO line 3 plays
    items = ["15 years of experience", "Licensed subcontractors", "Insured", "Google Guaranteed", "1-year workmanship warranty"]
    x0 = cx - fs(400)
    for i, it in enumerate(items):
        y = mid - fs(140) + i * fs(92); t0 = 9.0 + i * 1.3
        ev.append(f"Dialogue: 1,{R.ts_ass(t0)},{R.ts_ass(18.9)},Base,,0,0,0,,{{\\an4\\fnDejaVu Sans\\b1\\fs{fs(54)}\\c{GOLD}\\bord0\\shad2\\4a&H50&\\fad(200,200)\\pos({x0},{y})}}✓")
        ln(t0, 18.9, it, y, fs(56), WHITE, "Inter", True, "", an=4, x=x0 + fs(80))
    # stage labels (top, small)
    t = 0.0; ty = int(H * (.17 if tall else .07))
    for sh in SHOTS:
        if sh[5]:
            ln(t + .1, t + sh[2], sh[5], ty, fs(36), GOLD, "Inter SemiBold", False, "\\fsp6")
        t += sh[2]
    # finished result: choose the door + deadline (19.1-23.95 s)
    low = int(H * (.58 if tall else .80))
    ln(19.1, 23.95, "You choose the door.", low - fs(70), fs(84))
    ln(19.5, 23.95, "From our selection of glass shower doors.", low + fs(20), fs(42), "&H00F0F0F0", "Inter SemiBold", False)
    ev.append(f"Dialogue: 2,{R.ts_ass(20.0)},{R.ts_ass(23.95)},Pill,,0,0,0,,{{\\an5\\pos({cx},{low + fs(115)})\\fad(220,200)}}  SIGN BY JANUARY 1, 2027  ")
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Base,Inter,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H60000000,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1",
           f"Style: Pill,Inter Black,{fs(42)},&H00151916,&H00151916,{GOLD},{GOLD},0,0,0,0,100,100,1,0,3,{fs(16)},0,5,0,0,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", *ev]
    open(path, "w").write("\n".join(hdr) + "\n")
    return mid + fs(285), fs(110)   # emoji centre y, size


def render(asp):
    W, H = V.ASPECTS[asp]
    d = os.path.join(V.WORK, "B5", asp); os.makedirs(d, exist_ok=True)
    segs = []
    for i, (sname, tin, dur, mo, dk, _) in enumerate(SHOTS):
        p = IG if sname == "IG" else B4.src(sname)
        orig = R.src_path; R.src_path = lambda _x, p=p: p
        try:
            shot = (sname, tin, dur + V.PAD, mo, None)
            seg = R.render_shot(i, shot, 1080, 1350, d) if W > H else R.render_shot(i, shot, W, H, d)
        finally:
            R.src_path = orig
        if W > H: seg = R.landscape(seg, W, H)
        out = seg.replace(".mp4", "_dk.mp4")
        R.run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-vf", f"eq=brightness={-0.18*dk}:contrast=1.05:saturation=1.05,"
               f"colorchannelmixer=rr={1-dk*.35}:gg={1-dk*.35}:bb={1-dk*.35}", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-an", out])
        segs.append(out)
    ec = os.path.join(d, "end.png"); V.END["B"] = ("FREE glass shower door", "with your bathroom remodel"); V.end_card("B", W, H, ec)
    endv = os.path.join(d, "end.mp4")
    R.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(END_DUR + V.PAD), "-i", ec, "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "16", endv])
    a = os.path.join(d, "t.ass"); ey, esz = ass(W, H, a)
    em = os.path.join(d, "emoji.png"); emoji_png(em, esz)
    body = sum(s[2] for s in SHOTS); total = body + END_DUR
    inp = []; [inp.extend(["-i", p]) for p in segs + [endv]]
    n = len(segs) + 1
    fc = []; prev = "[0:v]"; off = 0.0
    for k in range(1, n):
        off += SHOTS[k-1][2]
        fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={0.5 if k == n-1 else V.T}:offset={off:.3f}[x{k}]"); prev = f"[x{k}]"
    ei = n; mi = n + 1
    fc.append(f"{prev}vignette=PI/7,ass={a}[t]")
    fc.append(f"[{ei}:v]format=rgba,fade=t=in:st=2.2:d=0.25:alpha=1,fade=t=out:st=3.95:d=0.2:alpha=1[e]")
    fc.append(f"[t][e]overlay=x=(W-w)/2:y={ey}-h/2:enable='between(t,2.2,4.15)',trim=duration={total},setpts=PTS-STARTPTS,format=yuv420p[v]")
    vin = []; vl = []
    for j, (t0, f) in enumerate(VO):
        vin += ["-i", os.path.join(MDIR, f)]
        vl.append(f"[{mi+1+j}:a]adelay={int(t0*1000)}|{int(t0*1000)},aresample=48000[v{j}]")
    fc += vl
    fc.append("".join(f"[v{j}]" for j in range(len(VO))) + f"amix=inputs={len(VO)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[vo]")
    tempo = 26.0 / (total + 0.3)
    fc.append(f"[{mi}:a]atempo={tempo:.4f},atrim=0:{total},volume=-15dB,afade=t=in:d=0.2,afade=t=out:st={total-1.5}:d=1.5,aresample=48000[mu]")
    fc.append("[vo][mu]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89[a]")
    out = os.path.join(R.REPO, "output/offer-B", f"B5_handyman-vs-pro_{asp}.mp4")
    R.run(["ffmpeg", "-v", "error", "-y", *inp, "-loop", "1", "-i", em, "-i", os.path.join(MDIR, "music_upbeat.mp3"), *vin,
           "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
           "-profile:v", "high", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart", out])
    print(" ", os.path.relpath(out, R.REPO), f"({total:.1f}s)", flush=True)


if __name__ == "__main__":
    for asp in (sys.argv[1] if len(sys.argv) > 1 else "9x16,4x5,1x1,16x9").split(","):
        render(asp)
