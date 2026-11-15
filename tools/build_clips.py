"""Cut each shot of a shot list into its own graded 1080x1920 clip for layer-based editing.

Usage: python3 build_clips.py SHOTS.json SRC_DIR OUT_DIR

Shot: {"id", "src", "at", "dur", "start", "reverse": bool, "rate": float,
       "zoom": float, "cx": 0..1, "cy": 0..1}   (zoom/cx/cy reframe away from empty wall)
Each clip is exactly round(dur*30) frames, silent H.264, GOP 15 (fast seeking).
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FPS = 30
GRADE = ("colortemperature=temperature=5600:mix=0.5,"
         "eq=contrast=1.05:saturation=1.1:gamma=0.98,"
         "curves=master='0/0.02 0.5/0.5 1/0.98'")

shots = json.loads(Path(sys.argv[1]).read_text())["shots"]
src_dir, out = Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)


def build(s):
    rate = s.get("rate", 1.0)
    n = round(s["dur"] * FPS)
    media = s["dur"] * rate
    if s.get("reverse"):
        chain = [f"trim=start={s['start'] - media - 0.1}:end={s['start'] + 0.05}", "setpts=PTS-STARTPTS", "reverse",
                 "setpts=PTS-STARTPTS"]
    else:
        chain = [f"trim=start={s['start']}:duration={media + 0.2}", "setpts=PTS-STARTPTS"]
    if abs(rate - 1) > 1e-3:
        chain += [f"setpts=PTS/{rate}", f"minterpolate=fps={FPS}:mi_mode=blend"]
    z = s.get("zoom", 1.0)
    if z > 1.001:   # reframe toward the subject: crop window of 1/z, positioned by cx/cy (0..1)
        cx, cy = s.get("cx", 0.5), s.get("cy", 0.5)
        chain += [f"crop=w=iw/{z}:h=ih/{z}:x=(iw-iw/{z})*{cx}:y=(ih-ih/{z})*{cy}"]
    chain += [f"fps={FPS}", "scale=1080:1920:flags=lanczos", "setsar=1"]
    if z > 1.001:
        chain += ["unsharp=5:5:0.35"]
    chain += [GRADE,
              f"trim=end_frame={n}", "format=yuv420p"]
    dst = out / f"{s['id']}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src_dir / f"{s['src']}.mp4"), "-an",
                    "-vf", ",".join(chain), "-c:v", "libx264", "-preset", "medium", "-crf", "15",
                    "-g", "15", "-keyint_min", "15", "-r", str(FPS), "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", str(dst)],
                   check=True)
    got = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                              "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(dst)],
                             capture_output=True, text=True).stdout.strip())
    return f"{s['id']}: {got}/{n} frames" + ("" if got == n else "  <-- MISMATCH")


with ThreadPoolExecutor(4) as ex:
    for line in ex.map(build, shots):
        print(line, flush=True)
