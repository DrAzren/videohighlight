# Dr Azren: 2026 Year Recap (vertical film, 1080x1920, 30 fps, 113.6 s)

Rebuild order (source media goes in `../work/src`, which is not in git):

| Step | Command | Output |
|---|---|---|
| 1 | `python3 luts.py` | colour tables in `grade/` |
| 2 | `python3 extras.py` | prepared stills in `../work/src/ex`: real backdrop, sharpened photos, poster, the clinic team photo, turned upright and centred, and the photo in kurta as a slow camera move |
| 3 | `python3 prep.py [shot ids]` | cut, reframed and graded shots in `../work/shots` |
| 4 | `python3 clean.py` | opening shot without its old caption, date line softened |
| 5 | `python3 titles.py && ./rt.sh` | HyperFrames titles, transparent `../work/titles.mov` |
| 6 | `python3 mix.py` | sound mix `../work/mix.wav` |
| 7 | `python3 render.py --all && ./master.sh` | final MP4 |

- `edl.py`: every shot, its in-point, speed, framing, transition and label. Change the edit here.
- `titles.py`: all wording and title timing. Writes `hyperframes/index.html`. After changing words, run `node hyperframes/fit.js` and then `titles.py` again.
- `mix.py`: music, his voice, applause and effects. The music and effect files are in the project zip, not in git.
- `enhance.py`: local upscaler for soft sources (Real-ESRGAN general x4v3). Put its two `.pth` weight files, from the Real-ESRGAN v0.2.5.0 release, in `../work/sr`. Add `sr=<input width>` to a shot in `edl.py` to use it.
- To re-render a few seconds only: render that part of the titles (`--start 6.5 --end 14.8`), then `TITLES=<file> TITLES_FROM=6.5 python3 render.py --range 200 440 --out part.mp4`.
- `python3 render.py --stills 12.5 40` previews single frames; `qc.py` makes contact sheets of a finished film.
- `SHORTLIST.md`: source media chosen for each act.
