# GSG Meta ad videos: delivery

6 creatives (2 offers × 3 angles) × 3 formats = 18 MP4s. Not uploaded to Meta; upload manually.

| File | Format | Use |
|---|---|---|
| `*_9x16.mp4` | 1080×1920 | Master: Reels / Stories |
| `*_4x5.mp4` | 1080×1350 | Feed |
| `*_1x1.mp4` | 1080×1080 | Fallback / right column |
| `*.srt` | captions | Optional upload as captions (they are already burned in) |
| `*_ad-copy.txt` | text | Primary text ×3, headline, description, CTA, terms, targeting |
| `*_script.md` | text | Shot list + on-screen text timeline |

Specs: H.264 high, 30 fps, 25.0 s, AAC 48 kHz stereo (silent: no voiceover, no music by request).
Captions/badge/logo kept inside the Reels safe zone (14%–65% height, off the right edge) on 9×16.
Every video ends on: "On qualifying projects. Limited time. See details."

Re-render: `python3 tools/render_ads.py [A1 B2 ...]` (needs ffmpeg with libass, Pillow, Inter font).
