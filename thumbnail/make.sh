#!/bin/sh
# Writes the finished cover: work/out/Dr_Azren_2026_A_Year_of_Impact_Thumbnail.jpg
set -e; cd "$(dirname "$0")"; T=../work/thumb
python3 build.py a 168 938 397 3.5 856 922 467                                  # the photograph: crop, local enlargement, grade
node cover.cjs $T/a_bg.png $T/A.png rows=2 big=326 y=304 g2=121 gap=32 bare=1     # the title, and the letters alone for check.py
python3 -c "import cv2;cv2.imwrite('../work/out/Dr_Azren_2026_A_Year_of_Impact_Thumbnail.jpg',cv2.imread('$T/A.png'),[cv2.IMWRITE_JPEG_QUALITY,95,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])"
