#!/bin/bash
# Renders the HyperFrames titles (transparent) to work/titles.mov, ProRes 4444 with alpha.
HF=${HF:-/tmp/claude-0/s/176948930061/scratchpad/hf}; R=$(cd "$(dirname "$0")" && pwd)
cd $HF && npx hyperframes render $R/hyperframes -o $R/../work/titles.mov --format mov --fps 30 --quiet -w ${W:-4}
