"""Download every photo and video of a shared Google Photos album and index it.

  python3 nissa/fetch_album.py https://photos.app.goo.gl/XXXXXXXX

Writes, under work/nissa/ (git-ignored):
  album/manifest.json   one record per item, numbered chronologically (n = 1..N)
  media/NNN.mp4|jpg     the original files
  proxy/NNN.mp4         360x640, 15 fps review copies of the videos (tone-mapped if HDR)

The shared-album page embeds its item list as JSON (AF_initDataCallback key ds:1); every item
carries a base URL that serves the original video with "=dv" and a full-size photo with "=wW-hH".
"""
import datetime
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent / "work/nissa"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
TONEMAP = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"


def curl(url, out):
    return subprocess.run(["curl", "-sS", "-L", "--fail", "--retry", "3", "-A", UA, "-o", str(out), url],
                          capture_output=True, text=True)


def index(url):
    page = WORK / "album/album.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    r = curl(url, page)
    if r.returncode:
        sys.exit(f"could not open the album: {r.stderr.strip()}")
    html = page.read_text(encoding="utf-8")
    m = re.search(r"AF_initDataCallback\(\{key: 'ds:1', hash: '[^']+', data:(.*?), sideChannel: \{\}\}\);</script>", html, re.S)
    if not m:
        sys.exit("album data not found - is the link a public shared album?")
    d = json.loads(m.group(1))
    if len(d) > 2 and d[2]:
        print("warning: the album has more items than the first page lists")
    items = []
    for it in d[1]:
        extra = it[-1] if isinstance(it[-1], dict) else {}
        v = extra.get("76647426")
        ts, tz = it[2], it[4] or 0
        local = datetime.datetime.fromtimestamp((ts + tz) / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        items.append(dict(id=it[0], url=it[1][0], w=it[1][1], h=it[1][2], ts=ts, local=local,
                          video=bool(v), dur=(v[0] / 1000 if v else None)))
    items.sort(key=lambda x: x["ts"])
    for n, it in enumerate(items, 1):
        it["n"] = n
    return items


def download(it):
    out = WORK / "media" / f"{it['n']:03d}.{'mp4' if it['video'] else 'jpg'}"
    if out.exists() and out.stat().st_size > 20000:
        return True
    for _ in range(4):
        r = curl(it["url"] + ("=dv" if it["video"] else "=w3000-h4000"), out)
        if r.returncode == 0 and out.stat().st_size > 20000:
            return True
    print("FAILED", out.name, r.stderr[-200:])
    return False


def probe(it):
    p = WORK / "media" / f"{it['n']:03d}.{'mp4' if it['video'] else 'jpg'}"
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(p)],
                       capture_output=True, text=True)
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    rot = next((int(sd["rotation"]) for sd in v.get("side_data_list", []) if "rotation" in sd), 0)
    w, h = v["width"], v["height"]
    if abs(rot) % 180 == 90:
        w, h = h, w
    it.update(path=f"media/{p.name}", pw=w, ph=h, rot=rot, codec=v["codec_name"], fps=v.get("avg_frame_rate"),
              pdur=float(j["format"].get("duration", 0)) if it["video"] else 0,
              audio=any(s["codec_type"] == "audio" for s in j["streams"]),
              pix=v.get("pix_fmt"), trc=v.get("color_transfer"))


def proxy(it):
    src, out = WORK / it["path"], WORK / "proxy" / f"{it['n']:03d}.mp4"
    if out.exists() and out.stat().st_size > 0:
        return
    tm = TONEMAP if it["trc"] == "arib-std-b67" else ""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"fps=15,scale=360:640,{tm}format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-c:a", "aac", "-b:a", "64k", "-ac", "1", str(out)])


def main():
    items = index(sys.argv[1])
    vids = [i for i in items if i["video"]]
    print(f"{len(items)} items: {len(vids)} videos ({sum(i['dur'] for i in vids) / 60:.1f} min), {len(items) - len(vids)} photos;",
          items[0]["local"], "->", items[-1]["local"])
    (WORK / "media").mkdir(exist_ok=True)
    (WORK / "proxy").mkdir(exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        ok = list(ex.map(download, items))
    if not all(ok):
        sys.exit(f"{ok.count(False)} downloads failed - run again")
    for it in items:
        probe(it)
    (WORK / "album/manifest.json").write_text(json.dumps(items, indent=1))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(proxy, vids))
    print("done")


if __name__ == "__main__":
    main()
