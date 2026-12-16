#!/usr/bin/env python3
"""publish one final-revision part of pathology: pub_part.py <n> <src.mp4> "<title>" "<desc>" """
import json, subprocess, sys, pathlib, shutil
n, src, title, desc = int(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4]
probe = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration:stream=width,height,codec_name",
                        "-of","default=nw=1", str(src)], capture_output=True, text=True, check=True).stdout
print(probe.strip())
secs = int(round(float([l for l in probe.splitlines() if l.startswith("duration=")][0].split("=")[1])))
mmss = f"{secs//60}:{secs%60:02d}"
slug = ("pages-" + desc.split("صفحات ")[1].split(")")[0].replace("–","-")).strip(".-")
slug = "".join("0123456789"[int(ch)] if ch in "٠١٢٣٤٥٦٧٨٩" else ch for ch in slug)
rel = f"videos/pathology/final-revision-{n:02d}-{slug}.mp4"
pathlib.Path(rel).parent.mkdir(parents=True, exist_ok=True)
shutil.copy(src, rel)
thumb = f"thumbs/pathology-final-revision-{n:02d}.jpg"
subprocess.run(["ffmpeg","-v","error","-y","-ss","12","-i",rel,"-frames:v","1","-vf","scale=640:-2","-q:v","5",f"docs/{thumb}"], check=True)
p="courses.json"; d=json.load(open(p,encoding="utf-8"))
c=next(x for x in d["courses"] if x["slug"]=="pathology")
cards=[x for x in (c.get("final_revision") or []) if x["n"]!=n]
cards.append({"n":n,"title":title,"file":rel,"dur":mmss,"thumb":thumb,"desc":desc})
cards.sort(key=lambda x:x["n"]); c["final_revision"]=cards
json.dump(d,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("card", n, rel, mmss, "cards:", [x["n"] for x in cards])
