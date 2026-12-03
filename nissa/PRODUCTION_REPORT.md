# Production report — KLINIK NISSA: THE FINAL SHOWDOWN 2026

*One Team. Countless Memories.*

## Delivered

| File | Use | Spec |
| --- | --- | --- |
| `klinik_nissa_final_showdown_2026.mp4` | TikTok / Instagram Reels upload | 1080×1920, 30 fps, H.264 High, AAC 48 kHz stereo, 2:32 |
| `klinik_nissa_final_showdown_2026_whatsapp.mp4` | WhatsApp sharing | 720×1280, same cut, small file |
| `klinik_nissa_final_showdown_2026_master.mp4` | Archive master | 1080×1920, ~19 Mbit/s |

**Credits used: none.** No paid or credit-based tool (ElevenLabs, Higgsfield, Canva, HeyGen…) was used.
Everything was made locally with open-source tools: ffmpeg, Python/OpenCV, GSAP + Chromium, and a
soundtrack synthesised in code.

## Media reviewed

The shared album was fully accessible and every item was downloaded and reviewed.

- **164 items in total: 58 photos and 106 videos (34 min 52 s of footage)**, shot 21–22 November 2026.
  The brief expected 200+; the album link currently holds 164.
- Every video was watched as frame strips and each one logged with its content and best moments;
  all photos were viewed at full frame.
- **Used in the film: 70 different videos and 9 photos, in 117 shots.** All footage is genuine;
  no AI-generated footage, faces, reactions or dialogue.

## Activities identified (from what is visible in the footage)

**Day 1 — 21 Nov (black outfits)**
- Arrival at the villa, sandwich and food preparation, football, carrom and pool with the children
- Team draw and game-master briefing at the laptop
- **Operation Blackout** — teams racing through puzzle worksheets at the red tables
- **The Recall Protocol** — the laptop memory-grid game (TEAM A vs TEAM B dashboard, countdown)
- **The Final Piece** — the coloured block puzzle on the floor
- Group dance, BBQ / potluck dinner
- **The Nightfall Protocol** — the night game on the lawn with eye masks
- Midnight pool session

**Day 2 — 22 Nov (blue and yellow Klinik Nissa jerseys)**
- Block puzzle round at the red table (The Final Piece)
- **Project Enigma** — guessing the jelly beans in the jar
- **Psychology Betrayal** — the closed-fist bluffing game
- Bean sorting and the "Memory Beans" relay (used under Project Nemesis / The Recall Protocol)
- Gift exchange and appreciation session indoors
- Full-team video and group photographs on the lawn

## Structure and selected highlights

| Time | Chapter | Highlights |
| --- | --- | --- |
| 0:00 | The Beginning | Black screen and heartbeat, "KLINIK NISSA PRESENTS", slow-motion glimpses of the villa, 3D gold title on the impact |
| 0:12 | The Team | Game-master briefing, team draw reactions, TEAM A / TEAM B identifiers, three-way split screen, 3-2-1 countdown |
| 0:26 | Game 01 — Operation Blackout | Heads-down puzzle solving, running clock, freeze-frame "BRAIN LOADING…", "TIME'S UP!", high-fives |
| 0:44 | Game 02 — Project Nemesis | Trial 01 The Recall Protocol · Trial 02 Project Enigma · Trial 03 The Final Piece |
| 1:16 | Game 02.5 — Psychology Betrayal | The read, the bluff, "WHO'S BLUFFING?" split screen with a tracked ring on the fist, music stops for the slow-motion reveal, then the laughter |
| 1:32 | Game 03 — The Nightfall Protocol | Dark, cinematic grade; eye masks on the night lawn |
| 1:44 | Beyond the Competition | Football with the kids, cooking, carrom, pool, BBQ, drinks, dinner |
| 2:06 | One Team, One Family | Applause, gift exchange, photo "prints", the full team on the lawn, group photograph |
| 2:26 | End card | KLINIK NISSA · THE FINAL SHOWDOWN 2026 · One Team. Countless Memories. → word-mark, fade to black |

## Music and sound

- **Original score, written for this film** and synthesised entirely in code (`music.py`), so it is free to
  publish on any platform with no licence or Content-ID risk. 120 BPM; every cut sits on the beat grid.
- Progression as briefed: heartbeat and dark build → energetic electro-pop → ticking-clock tension →
  three rising "trial" sections → sneaky suspense with a dead stop on the reveal → dark night drone and
  music box → funky feel-good groove → warm piano-and-strings ending.
- **Original sound kept** on 22 shots (cheering, laughter, applause), levelled and mixed under the music,
  which ducks slightly to make room.
- Sound design: impacts on titles, whooshes on whip transitions, clock ticks, countdown beeps, camera
  shutters on the photo prints. Final mix normalised to −14 LUFS, true peak −2.5 dBFS.

## Editing and graphics approach

- iPhone HDR (HLG) footage tone-mapped to standard range, then one consistent, natural grade with a
  variation per chapter (tense for Blackout, a cooler look for Betrayal, dark for Nightfall, warm for the ending).
- Motion graphics in black / crimson / electric blue / white / metallic gold: 3D extruded title, animated
  game and trial cards, chapter tags, lower third, team identifiers, countdowns, split screens, speed ramps,
  freeze frame, motion-tracked ring, light streaks and particles. All text sits inside the vertical safe zones.

## Limitations and decisions to flag

1. **"Unknown Substance" (Can You Trust Your Senses?) is not in the film.** No footage of a tasting game
   exists in the album, so it was left out rather than faked. Project Nemesis shows Trials 01–03.
2. **No logo file was supplied.** The film ends on a clean typographic "KLINIK NISSA" word-mark. The official
   logo can be dropped into the end card on request.
3. **No names, scores, winners or results appear anywhere.** Lower thirds are generic ("THE GAME MASTER").
   A phone screen showing scores in one clip was deliberately avoided. Names printed on the jerseys are visible as filmed.
4. Game labels were matched to footage by what is visibly happening. If any clip belongs to a different game
   than labelled, it is a one-line change in `timeline.py`.
5. The soundtrack was mixed and checked by measurement (loudness, peaks, spectral balance), not by ear —
   please give it one listen on a phone before posting.

## Quality control

- [x] All titles spelled as in the brief
- [x] Only genuine album footage; no altered faces or bodies; no patient or clinic-screen content
- [x] Stress moments shown light-heartedly, none humiliating
- [x] Music original; no third-party audio
- [x] 1080×1920, 30 fps, H.264, 2:32, picture and sound in sync (4,560 frames, checked at the splice points)
- [x] Titles readable on mobile, inside safe zones, no awkward face crops
- [x] Ends on the team photograph, the end card and a fade to black
