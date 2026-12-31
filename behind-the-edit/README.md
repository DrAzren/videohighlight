# Behind the Edit: how the 2026 recap was created (vertical film, 1080x1920, 60 fps, 60 s)

A second film about the recap. A working editing desk, drawn in 3D by code, puts the finished recap together in time with its own soundtrack. The recap itself is only read, never changed.

What is on the desk is real data from the recap project in `../recap`: every shot with its length and order, every title, transition, speed change and zoom, the colour tables, the sound tracks with their waveforms and level lines, and the beat grid. The light that moves over the desk follows the same data: the level of each sound track, the beats, the speed curve and the colours of the pictures. The buttons and panels are an illustration; no real program is shown.

Eight abstract light clips (golden threads, ink, rays and so on) were generated with Higgsfield from text alone. They hold no people, no places and nothing of the recap, and only ever lie behind or around the real pictures.

Rebuild order (media goes in `../work`, which is not in git; needs the recap built first):

| Step | Command | Output |
|---|---|---|
| 1 | `python3 data.py` | project data in `../work/bte` |
| 2 | `python3 frames.py <set>` for each set named at the top of the file | small pictures of every shot, the raw and ungraded versions, the finished film |
| 3 | `python3 bands.py` | ten frequency bands of the soundtrack for the standing waveform |
| 4 | `python3 lights.py <name> [width]` for each clip in `../work/bte/hf` | the light clips at 60 pictures a second on true black |
| 5 | `python3 sound.py` | `../work/bte/mix_bte.wav` |
| 6 | `./master.sh` | final MP4 |

With the project package, steps 1 to 5 are already done or are done by one script: unpack both zip files into the same folder, put the recap MP4 (version 13) in `work/out`, run `./restore.sh`, then `./master.sh`.

- `film.py`: the choreography. Camera poses, what happens when, captions and the closing screen. Change the film here.
- `glow.py`: the light and particles of every scene. `fx.py`: the tools it uses (sheets of light, ribbons, dots, rings). `lights.py`: prepares the generated light clips.
- `stage.py`: the monitor, library and timeline. `parts.py`: standing waveform, blade, markers and the tool panels. `engine.py`: camera, planes, text, light.
- `sound.py`: the recap's soundtrack from 0:53.4 to its end, sample for sample, with light interface sounds under it.
- `python3 render.py still OUT.jpg 4 .5 1.5 8.4 12.0 32.3` previews single moments; `python3 render.py range OUT.mp4 0 600 .3 2 2` renders a small, quick preview of frames 0 to 600.
- `python3 flash.py FILM.mp4` checks that the film has no more than three large flashes in any second, which is the limit for light-sensitive viewers. Run it after every change to the light.
- Time in the film is `t`; time in the recap is `T0 + t` while the timeline plays, so what is seen is what is heard.
