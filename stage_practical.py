#!/usr/bin/env python3
"""stage one pathology practical part: stage_practical.py <n> <src.mp4> <pages> <expected_secs>
Verifies the file, copies it into the working tree and writes a thumb. Publishes nothing."""
import json, subprocess, sys, pathlib, shutil
n, src, pages, exp = int(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])
out = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size:stream=codec_name,width,height",
                      "-of","default=nw=1", str(src)], capture_output=True, text=True, check=True).stdout
d = dict(l.split("=",1) for l in out.strip().splitlines() if "=" in l)
secs = int(round(float(d["duration"])))
rel = f"videos/pathology/practical-part-{n:02d}-pages-{pages}.mp4"
pathlib.Path(rel).parent.mkdir(parents=True, exist_ok=True)
shutil.copy(src, rel)
thumb = f"thumbs/pathology-practical-{n:02d}.jpg"
subprocess.run(["ffmpeg","-v","error","-y","-ss","12","-i",rel,"-frames:v","1","-vf","scale=640:-2","-q:v","5",f"docs/{thumb}"], check=True)
st = pathlib.Path("/home/sandbox/practical_staged.json")
state = json.load(open(st)) if st.exists() else {}
state[str(n)] = {"file":rel,"thumb":thumb,"dur":f"{secs//60}:{secs%60:02d}","secs":secs,"pages":pages,
                 "bytes":int(d["size"]),"w":d["width"],"h":d["height"],"codec":d["codec_name"],
                 "dur_ok": secs==exp}
json.dump(state, open(st,"w"), indent=1)
print(f"part {n}: {secs}s (expected {exp}, match={secs==exp}) {d['width']}x{d['height']} {d['codec_name']} {int(d['size'])/1048576:.1f}MB -> {rel}")
print("staged:", sorted(int(k) for k in state))
