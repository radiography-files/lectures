# lectures

Narrated lecture and section videos for Omar's courses, one folder per course,
served from a single public link: https://radiography-files.github.io/lectures/

- `videos/<course>/` — the mp4 files. They are NOT served by Pages; the pages point
  at them through raw.githubusercontent.com (range requests + CORS, plays inline).
- `docs/` — the Pages site (index.html, one page per course, thumbs).
- `courses.json` — the single source of truth for what is listed.
- `build.py` — regenerates `docs/*.html` from `courses.json`.
- `add_lecture.py` — adds one video: copies it, makes the thumbnail, updates
  courses.json, rebuilds the pages.

Adding a video:

    python3 add_lecture.py pathology "Radiographic Pathology" "الباثولوجي" 2 \
        "Cellular Injury" /downloads/lecture-2.mp4 "وصف قصير للمحاضرة"
    git add -A && git commit -m "pathology lecture 2" && git push <remote> main

GitHub Pages rebuilds itself in under a minute.
