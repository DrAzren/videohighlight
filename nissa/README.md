# KLINIK NISSA — THE FINAL SHOWDOWN 2026

Source for the staff-retreat highlight film (9:16, 1080×1920, 30 fps, 2:48).
The film is built entirely in code from the original album footage; nothing here needs a paid
service or an account. See [PRODUCTION_REPORT.md](PRODUCTION_REPORT.md) for what is in the film and why.

## Build

```bash
pip install numpy scipy opencv-python-headless pillow
npm install --prefix work/nissa gsap @fontsource/anton @fontsource/bebas-neue \
    @fontsource/barlow-condensed @fontsource/playfair-display @fontsource/montserrat
nissa/build.sh https://photos.app.goo.gl/XXXXXXXX      # the shared album link
```

Needs `ffmpeg` (with zscale/tonemap), Node with Playwright + Chromium, and about 6 GB of disk.
Media, caches and the rendered MP4s live under `work/` and `output/`, which are not committed.

## Files

| File | Role |
| --- | --- |
| `fetch_album.py` | Downloads the shared Google Photos album, numbers the items chronologically (`001`…`164`) and makes review proxies. |
| `timeline.py` | The edit decision list: every shot, its source clip and in-point, speed, crop, grade and transition, on a 120 BPM grid. |
| `compose.py` | The compositor: tone-maps the iPhone HDR footage, crops to 9:16, grades, cuts/whips/flashes/dissolves, split screens, freeze frame, photo cards, title overlay, audio mix and loudness. |
| `music.py` | The original soundtrack and sound effects, synthesised from scratch (no samples). |
| `gfx/index.html` | All titles, lower thirds, countdowns and the end card as one GSAP timeline. |
| `gfx/render.js` | Renders that page to transparent PNG frames with Playwright. |
| `track.py` | Optical-flow tracking of the closed fist for the "Bean or no bean?" ring. |
| `render_parallel.sh` | Renders the picture in four parallel segments. |
| `qc_sheet.py`, `strip.py` | Contact sheets used for review and quality control. |

## Changing the film

- **Swap or retime a shot:** edit its line in `timeline.py` (`V(n)` = video *n* of the album, `P(n)` = photo *n*),
  then `python3 nissa/compose.py prep && nissa/render_parallel.sh && python3 nissa/compose.py mux`.
- **Change a title:** edit the text in `gfx/index.html`, then `node nissa/gfx/render.js` and render again.
- **Use the official logo:** place it in the `#end` scene of `gfx/index.html` in place of the typographic word-mark.
