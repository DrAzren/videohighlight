# Cover picture for the 2026 recap (1080x1920)

One real photograph from the recap's own album, cropped, enlarged locally (`../recap/enhance.py`) and graded, with the film's title set in the empty screen above the speaker. Nothing is generated and nobody is added or moved. The recap itself is not touched.

`./make.sh` rebuilds it (the photo comes from `../work`, which is not in git). `build.py` prepares the picture, `cover.cjs` sets the title in the recap's typeface and colours.

The words stay inside the central 3:4 area, because profile grids crop covers to that shape.
