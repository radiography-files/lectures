#!/usr/bin/env python3
"""Add one narrated lecture to the library and rebuild the site.

usage: add_lecture.py <course-slug> <course-name-en> <course-ar> <number> \
       "<lecture title>" <source-video-path> ["<description>"]

Then: git add -A && git commit -m "..." && git push <remote> main
"""
import json, os, subprocess, sys, pathlib, re

if len(sys.argv) < 7:
    sys.exit(__doc__)
slug, name, ar, num, title, src = sys.argv[1:7]
desc = sys.argv[7] if len(sys.argv) > 7 else ""
TAG = os.environ.get("TAG", "")
GROUP = os.environ.get("GROUP", "lectures")   # lectures | sections
num = int(num)
src = pathlib.Path(src)
data = json.load(open("courses.json", encoding="utf-8"))

YEAR = os.environ.get("YEAR", "current")   # current | first
REPO = os.environ.get("MEDIA_REPO", "lectures")      # repo that holds the mp4s
MEDIA_DIR = pathlib.Path(os.environ.get("MEDIA_DIR", "."))  # its working copy

course = next((c for c in data["courses"] if c["slug"] == slug), None)
if course is None:
    course = {"slug": slug, "name": name, "ar": ar, "repo": REPO, "year": YEAR, "lectures": []}
    data["courses"].append(course)
course.setdefault(GROUP, [])

prefix = {"sections": "section", "practice": "practice"}.get(GROUP, "lecture")
stem = f"{prefix}-{num:02d}-" + re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
stem = stem[:60].rstrip("-")
video_rel = f"videos/{slug}/{stem}.mp4"
thumb_rel = f"thumbs/{slug}-{prefix}-{num:02d}.jpg"
(MEDIA_DIR / video_rel).parent.mkdir(parents=True, exist_ok=True)
pathlib.Path("docs/thumbs").mkdir(parents=True, exist_ok=True)

subprocess.run(["cp", str(src), str(MEDIA_DIR / video_rel)], check=True)
dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", str(MEDIA_DIR / video_rel)],
                     capture_output=True, text=True, check=True).stdout.strip()
secs = int(round(float(dur)))
mmss = f"{secs//60}:{secs%60:02d}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "12", "-i", str(MEDIA_DIR / video_rel),
                "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "5",
                f"docs/{thumb_rel}"], check=True)

lecture = {"n": num, "title": title, "file": video_rel, "dur": mmss,
           "thumb": thumb_rel, "desc": desc}
if TAG:
    lecture["tag"] = TAG
course[GROUP] = [l for l in course[GROUP] if l["n"] != num] + [lecture]
if course.get("pending"):
    course["pending"] = [x for x in course["pending"] if x != num]
course[GROUP].sort(key=lambda l: l["n"])
json.dump(data, open("courses.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

subprocess.run([sys.executable, "build.py"], check=True)
print(f"added {slug} {GROUP} {num}: {video_rel} ({mmss})")
