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

## How a course page gets added

Everything is driven by `courses.json`; no HTML is written by hand.

1. Add an object to `courses` in `courses.json`:

       {"slug": "new-course", "name": "Course Name (CODE)", "ar": "الاسم بالعربي",
        "year": "current", "repo": "lectures", "lectures": []}

   `year` is `current` (listed under مواد سنتك / second-year.html) or `first`
   (السنة الأولى / first-year.html). Add `"hidden": true` to build the page but
   keep it out of the index and year pages until it is ready to link.

2. Add cards to `lectures`, one per video:

       {"n": 1, "title": "...", "file": "videos/new-course/lecture-01.mp4",
        "dur": "24:37", "thumb": "thumbs/new-course-lecture-01.jpg", "desc": "..."}

   - `lec` — parts of one lecture share a `lec` number, so the index counts
     lectures rather than cards.
   - `tutorials` / `practice` / `sections` — extra lists on the same page, each in
     its own group; `sections` can start at 0 and supports `sections_note` and
     `sections_gaps` (see pathology's missing section 3).
   - `unit` + `arabic_digits` — change the count wording, e.g. Scientific
     Research counts "١١ فيديو" instead of lectures.

3. Copy the mp4 to `videos/<slug>/`, make the poster with
   `ffmpeg -ss 10 -i file.mp4 -vf scale=640:-1 -frames:v 1 docs/thumbs/<name>.jpg`,
   then `python3 build.py` and commit `docs/` with `courses.json`.

4. Push: `GIT_SSH_COMMAND='ssh -o StrictHostKeyChecking=no' git push git@github.com:radiography-files/lectures.git main`
   (no git remote is configured; the URL is passed explicitly). Pages serves the
   new HTML 1-3 minutes after the push; raw.githubusercontent.com updates in
   seconds.

Page URLs are stable: `https://radiography-files.github.io/lectures/<slug>.html`.
Never rename a slug, and keep replacements under the same file name so the URL
and the card number stay the same.
