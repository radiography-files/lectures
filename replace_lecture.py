#!/usr/bin/env python3
"""Swap the video of a lecture that is already in the library.

Keeps the lecture's number, its file path (so the public URL does not change),
its thumbnail path and its place in the course order.

usage: replace_lecture.py <course-slug> <number> <new-video-path>
                          [--title "..."] [--desc "..."] [--tag "..."]

Then: git add -A && git commit -m "..." && git push <remote> main
"""
import json, os, subprocess, sys, pathlib

args = sys.argv[1:]
if len(args) < 3:
    sys.exit(__doc__)
slug, num, src = args[0], int(args[1]), pathlib.Path(args[2])
opts = {}
i = 3
while i < len(args):
    if args[i].startswith("--") and i + 1 < len(args):
        opts[args[i][2:]] = args[i + 1]
        i += 2
    else:
        i += 1

MEDIA_DIR = pathlib.Path(os.environ.get("MEDIA_DIR", "."))
data = json.load(open("courses.json", encoding="utf-8"))
course = next((c for c in data["courses"] if c["slug"] == slug), None)
if course is None:
    sys.exit(f"no course {slug}")
GROUP = os.environ.get("GROUP", "lectures")      # lectures | sections | practice
lecture = next((l for l in (course.get(GROUP) or []) if l["n"] == num), None)
if lecture is None:
    sys.exit(f"no {GROUP} item {num} in {slug}; use add_lecture.py to add it")

video_path = MEDIA_DIR / lecture["file"]          # same path on purpose: URL stays put
thumb_path = pathlib.Path("docs") / lecture["thumb"]
video_path.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["cp", str(src), str(video_path)], check=True)

dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "default=nw=1:nk=1", str(video_path)],
                     capture_output=True, text=True, check=True).stdout.strip()
secs = int(float(dur))
lecture["dur"] = f"{secs//60}:{secs%60:02d}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "12", "-i", str(video_path),
                "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "5", str(thumb_path)],
               check=True)

if "title" in opts:
    lecture["title"] = opts["title"]
if "desc" in opts:
    lecture["desc"] = opts["desc"]
if "tag" in opts:
    lecture["tag"] = opts["tag"]

json.dump(data, open("courses.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
subprocess.run([sys.executable, "build.py"], check=True)
print(f"replaced {slug} {GROUP} {num} at {lecture['file']} ({lecture['dur']})")
