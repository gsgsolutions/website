#!/usr/bin/env python3
"""B4 'Free glass shower door' ad: motion-graphics typography over ONE real project
(Rockwall tub-to-walk-in shower: before -> termite damage -> new framing -> waterproofing -> finished
gold sliding glass door), with original music. Usage: python3 tools/render_b4.py [9x16,4x5,1x1,16x9]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_ads as R
import render_v2 as V

N = "U2:"   # footage/uploads-2026-11-28
SHOTS = [  # (source, in, dur, motion, darkness 0..1)
    (N+"85271EE7-88F4-41E2-980F-E81324F3DF96.mov", 5.5, 2.8, None, .62),
    (N+"3F165B96-664C-45EA-A431-B582DFA0FC3A.mov", 9.5, 2.4, None, .55),
    (N+"3F165B96-664C-45EA-A431-B582DFA0FC3A.mov", 13.0, 2.3, None, .55),
    (N+"1D54EFCB-D9F5-43E5-8ED5-B5B68598CE6D.mov", 1.5, 2.2, None, .55),
    (N+"fd49d74e-5c57-48ec-bdd8-993813877d57.mp4", 0.3, 2.0, None, .55),
    (N+"IMG_5715.mov", 5.0, 2.3, None, .55),
    (N+"IMG_5716.mov", 3.0, 2.3, None, .55),
    (N+"rockwall-after-gold-sliding-door.jpg", 0, 2.3, "push", .25),
    ("W:p6-rockwall-after-2.png", 0, 2.2, "pull", .25),
]
END_DUR = 5.2
VO = [(0.25, "vo1.mp3"), (3.1, "vo2.mp3"), (7.7, "vo3.mp3"), (16.5, "vo4.mp3"), (20.95, "vo5.mp3")]
MUSIC = os.path.join(R.REPO, "output/offer-B/motion/music_upbeat.mp3")
GOLD = V.ASS_GOLD; WHITE = "&H00FFFFFF"; MUTED = "&H00A8B5B9"


def src(s):
    if s.startswith(N):
        return os.path.join(R.REPO, "footage/uploads-2026-11-28", s[len(N):])
    return R.src_path(s)


def ass(W, H, path):
    s = min(W, H) / 1080 * (1.0 if H > W * 1.5 else 0.92)
    cx = W // 2
    tall = H > W * 1.5
    mid = int(H * (.40 if tall else .46))           # visual centre of the text block (inside Reels safe zone)
    def fs(v): return int(v * s)
    ev = []
    def ln(a, b, text, y, size, color=WHITE, font="Inter", bold=True, extra="", an=5, x=None):
        x = cx if x is None else x
        ev.append(f"Dialogue: 1,{R.ts_ass(a)},{R.ts_ass(b)},Base,,0,0,0,,{{\\an{an}\\fn{font}\\b{1 if bold else 0}\\fs{size}\\c{color}"
                  f"\\bord0\\shad2\\4c&H000000&\\4a&H60&\\blur0.6\\fad(260,220)\\move({x},{y+int(26*s)},{x},{y},0,380){extra}}}{text}")
    # 1) hook 0.0-3.0
    ln(0.10, 2.95, "GSG SOLUTIONS  ·  ROWLETT, TX", mid - fs(150), fs(38), GOLD, "Inter SemiBold", False, "\\fsp6")
    ln(0.30, 2.95, "Tired of your", mid - fs(40), fs(104))
    ln(0.60, 2.95, "outdated bathroom?", mid + fs(80), fs(104), GOLD)
    # 2) offer 3.0-7.6
    ln(3.05, 7.55, "FREE", mid - fs(110), fs(300), GOLD, "Inter Black", False, "\\fscx95\\fscy95\\t(0,300,\\fscx100\\fscy100)")
    ln(3.45, 7.55, "GLASS SHOWER DOOR", mid + fs(110), fs(80), WHITE, "Inter", True, "\\fsp2")
    ln(3.80, 7.55, "with your full bathroom remodel", mid + fs(205), fs(46), MUTED, "Inter SemiBold", False)
    # 3) trust list 7.6-14.3
    items = ["15 years of experience", "Licensed subcontractors", "Insured", "Google Guaranteed", "1-year workmanship warranty"]
    ln(7.65, 16.25, "WHY DFW HOMEOWNERS CHOOSE GSG", mid - fs(250), fs(40), GOLD, "Inter SemiBold", False, "\\fsp4")
    x0 = cx - fs(400)
    for i, it in enumerate(items):
        y = mid - fs(140) + i * fs(92)
        ev.append(f"Dialogue: 1,{R.ts_ass(7.95+i*.35)},{R.ts_ass(16.25)},Base,,0,0,0,,{{\\an4\\fnDejaVu Sans\\b1\\fs{fs(54)}\\c{GOLD}\\bord0\\shad2\\4a&H60&\\fad(220,200)\\pos({x0},{y})}}✓")
        ln(7.95+i*.35, 16.25, it, y, fs(56), WHITE, "Inter", True, "", an=4, x=x0 + fs(80))
    # 4) result + choose door 14.3-19.0 (text low so the finished shower shows)
    low = int(H * (.58 if tall else .80))
    ln(16.40, 20.75, "You choose the door.", low - fs(70), fs(84))
    ln(16.80, 20.75, "From our selection of glass shower doors.", low + fs(20), fs(42), "&H00F0F0F0", "Inter SemiBold", False)
    ev.append(f"Dialogue: 2,{R.ts_ass(17.20)},{R.ts_ass(20.75)},Pill,,0,0,0,,{{\\an5\\pos({cx},{low + fs(115)})\\fad(220,200)\\fscx90\\fscy90\\t(0,250,\\fscx100\\fscy100)}}  SIGN BY JANUARY 1, 2027  ")
    ln(16.40, 20.75, "ROCKWALL, TX  ·  FINISHED", int(H * (.17 if tall else .07)), fs(38), GOLD, "Inter SemiBold", False, "\\fsp5")
    hdr = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Base,Inter,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H60000000,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1",
           f"Style: Pill,Inter Black,{fs(44)},&H00151916,&H00151916,{GOLD},{GOLD},0,0,0,0,100,100,1,0,3,{fs(16)},0,5,0,0,0,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", *ev]
    open(path, "w").write("\n".join(hdr) + "\n")


def render(asp):
    W, H = V.ASPECTS[asp]
    d = os.path.join(V.WORK, "B4", asp); os.makedirs(d, exist_ok=True)
    segs = []
    for i, (s, tin, dur, mo, dk) in enumerate(SHOTS):
        shot = (s, tin, dur + V.PAD, mo, None)
        p = src(s)
        orig = R.src_path
        R.src_path = lambda _x, p=p: p
        try:
            seg = R.render_shot(i, shot, 1080, 1350, d) if W > H else R.render_shot(i, shot, W, H, d)
        finally:
            R.src_path = orig
        if W > H:
            seg = R.landscape(seg, W, H)
        out = seg.replace(".mp4", "_dk.mp4")       # darken for legibility (less on the finished result)
        R.run(["ffmpeg", "-v", "error", "-y", "-i", seg, "-vf", f"eq=brightness={-0.18*dk}:contrast=1.05:saturation=1.05,"
               f"colorchannelmixer=rr={1-dk*.35}:gg={1-dk*.35}:bb={1-dk*.35}", "-c:v", "libx264", "-crf", "16",
               "-pix_fmt", "yuv420p", "-an", out])
        segs.append(out)
    ec = os.path.join(d, "end.png"); V.END["B"] = ("FREE glass shower door", "with your bathroom remodel"); V.end_card("B", W, H, ec)
    endv = os.path.join(d, "end.mp4")
    R.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(END_DUR + V.PAD), "-i", ec, "-vf", "fps=30,format=yuv420p",
           "-c:v", "libx264", "-crf", "16", endv])
    a = os.path.join(d, "t.ass"); ass(W, H, a)
    body = sum(s[2] for s in SHOTS); total = body + END_DUR
    inp = []; [inp.extend(["-i", p]) for p in segs + [endv]]
    fc = []; prev = "[0:v]"; off = 0.0
    for k in range(1, len(segs) + 1):
        off += SHOTS[k-1][2]
        fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={0.5 if k == len(segs) else V.T}:offset={off:.3f}[x{k}]"); prev = f"[x{k}]"
    fc.append(f"{prev}vignette=PI/7,ass={a},trim=duration={total},setpts=PTS-STARTPTS,format=yuv420p[v]")
    mi = len(segs) + 1
    mdir = os.path.dirname(MUSIC); vin = []; vl = []
    for j, (t0, f) in enumerate(VO):
        vin += ["-i", os.path.join(mdir, f)]
        vl.append(f"[{mi+1+j}:a]adelay={int(t0*1000)}|{int(t0*1000)},aresample=48000[v{j}]")
    fc += vl
    fc.append("".join(f"[v{j}]" for j in range(len(VO))) + f"amix=inputs={len(VO)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[vo]")
    fc.append(f"[{mi}:a]atrim=0:{total},volume=-17dB,afade=t=in:d=0.3,afade=t=out:st={total-1.5}:d=1.5,aresample=48000[mu]")
    fc.append("[vo][mu]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89[a]")
    out = os.path.join(R.REPO, "output/offer-B", f"B4_glass-door-offer_{asp}.mp4")
    R.run(["ffmpeg", "-v", "error", "-y", *inp, "-stream_loop", "-1", "-i", MUSIC, *vin, "-filter_complex", ";".join(fc),
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-r", "30",
           "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart", out])
    print(" ", os.path.relpath(out, R.REPO), f"({total:.1f}s)", flush=True)


if __name__ == "__main__":
    for asp in (sys.argv[1] if len(sys.argv) > 1 else "9x16,4x5,1x1,16x9").split(","):
        render(asp)
