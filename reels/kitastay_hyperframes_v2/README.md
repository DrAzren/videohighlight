# Kitastay Forest Heights reel v2 (HyperFrames, 120 BPM)

45 s, 1080x1920, 30 fps. Layer-based edit: every shot is its own <video> layer so the
transitions are animated (circle iris, whip + blur, push-through, page slide-up, 3D card
deal, card bloom to full frame, cube turn, through-the-round-mirror iris, light sweep).

Rebuild (album clips downloaded to SRC as v01..v44.mp4, album order):

    python3 tools/build_clips.py reels/kitastay_v2_shots.json SRC reels/kitastay_hyperframes_v2/assets/shots
    python3 tools/make_sfx.py reels/kitastay_v2_sfx.json reels/kitastay_hyperframes_v2/assets/sfx_v2.wav
    # music: Higgsfield job d5bdffff-feb4-497f-a8dc-db9b63699cbe (ElevenLabs Music v2.5, instrumental)
    ffmpeg -i take1.mp3 -filter_complex "[0]atrim=start=2.535,asetpts=PTS-STARTPTS[a];[0]atrim=start=16.035:end=17.6,asetpts=PTS-STARTPTS,afade=t=out:st=0.15:d=1.35:curve=exp[b];[a][b]concat=n=2:v=0:a=1,atrim=end=45,loudnorm=I=-14.5:TP=-1.5:LRA=9,aresample=48000" reels/kitastay_hyperframes_v2/assets/music_v2.wav
    cd reels/kitastay_hyperframes_v2 && npx hyperframes@0.9.49 render -q delivery -o out.mp4

The music offset (2.535 s) puts the track's breakdown on 12.47-13.47 and its drop on the
13.5 s sofa cut; every downbeat lands on the 1.5 + 2k cut grid.
