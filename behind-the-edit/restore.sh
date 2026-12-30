#!/bin/bash
# After unpacking the project package: puts back the two picture sets that come straight from the finished recap.
# Needs ../work/out/Dr_Azren_2026_A_Year_of_Impact_v13.mp4. Then ./master.sh renders the film.
cd "$(dirname "$0")"; python3 frames.py film 2318 2442 && python3 frames.py film 2442 2570 && python3 frames.py sweep && python3 -c "from engine import Reel; [Reel(n) for n in ('film', 'sweep')]" && echo ready
