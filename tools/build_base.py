"""Cut, retime and grade the picture track for a vertical reel from a cut list.

Usage: python3 build_base.py CUTS.json SRC_DIR OUT.mp4 [--grade "<ffmpeg filter>"] [--stills DIR]

Each segment: {"src": "v36", "start": s, "dur": film_seconds,
               "src_dur": media_seconds (optional, default = dur -> speed 1),
               "reverse": bool}
Output: 1080x1920, 30 fps, silent H.264 (CRF 14), segments butt-joined on hard cuts.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

FPS = 30
DEFAULT_GRADE = (
    "colortemperature=temperature=5600:mix=0.5,"
    "eq=contrast=1.04:saturation=1.07:gamma=0.98,"
    "curves=master='0/0.02 0.5/0.5 1/0.98'"
)

args = sys.argv[1:]
grade = DEFAULT_GRADE
stills = None
if "--grade" in args:
    i = args.index("--grade"); grade = args[i + 1]; del args[i:i + 2]
if "--stills" in args:
    i = args.index("--stills"); stills = Path(args[i + 1]); del args[i:i + 2]
cuts_path, src_dir, out = Path(args[0]), Path(args[1]), Path(args[2])
cuts = json.loads(cuts_path.read_text())

tmp = Path(tempfile.mkdtemp(prefix="base_", dir=out.parent))
parts = []
for n, seg in enumerate(cuts["segments"]):
    src = src_dir / f"{seg['src']}.mp4"
    dur = seg["dur"]
    src_dur = seg.get("src_dur", dur)
    speed = src_dur / dur
    nframes = round(dur * FPS)
    chain = [f"trim=start={seg['start']}:duration={src_dur + 0.2}", "setpts=PTS-STARTPTS"]
    if seg.get("reverse"):
        chain += [f"trim=duration={src_dur}", "reverse", "setpts=PTS-STARTPTS"]
    if abs(speed - 1) > 1e-3:
        # frame-blend slow motion keeps it smooth without warping straight lines
        chain += [f"setpts=PTS/{speed}", f"minterpolate=fps={FPS}:mi_mode=blend"]
    chain += [f"fps={FPS}", "scale=1080:1920:flags=lanczos", "setsar=1", grade,
              f"trim=end_frame={nframes}", "format=yuv420p"]
    part = tmp / f"{n:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-an", "-vf", ",".join(chain),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-r", str(FPS), str(part)],
                   check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                              "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(part)],
                             capture_output=True, text=True).stdout.strip())
    if got != nframes:
        sys.exit(f"segment {n} ({seg['src']}): {got} frames, wanted {nframes}")
    parts.append(part)
    if stills:
        stills.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(dur / 2), "-i", str(part),
                        "-frames:v", "1", "-vf", "scale=270:480", str(stills / f"{n:02d}_{seg['src']}.png")])
    print(f"{n:02d} {seg['src']} {dur:.2f}s ok", flush=True)

lst = tmp / "list.txt"
lst.write_text("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                "-c", "copy", str(out)], check=True)
print("wrote", out)
