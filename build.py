import json, html, pathlib

RAW = "https://raw.githubusercontent.com/radiography-files/%s/main/"
data = json.load(open("courses.json", encoding="utf-8"))
out = pathlib.Path("docs")
out.mkdir(exist_ok=True)

CSS = """
:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:#0b1220;color:#e8eefc;font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;line-height:1.55}
.wrap{max-width:720px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:1.6rem;margin:0 0 6px}
.sub{color:#93a4c4;margin:0 0 24px;font-size:.95rem}
.courses{display:grid;gap:12px;padding:0;list-style:none;margin:0}
.course{display:block;background:#131c2e;border:1px solid #1e2b45;border-radius:16px;padding:16px 18px;text-decoration:none;color:inherit}
.course:active{background:#182339}
.course .name{display:block;font-weight:600;font-size:1.05rem;letter-spacing:.2px}
.course .ar{display:block;color:#9fb0cf;font-size:.9rem;margin-top:2px}
.course .count{display:inline-block;margin-top:10px;font-size:.8rem;color:#5ee0c0;background:#0f2a2a;border:1px solid #1b4a44;border-radius:999px;padding:2px 10px}
.back{display:inline-block;color:#7fd7c4;text-decoration:none;font-size:.9rem;margin-bottom:18px}
h2.group{font-size:1.15rem;margin:34px 0 4px;padding-top:18px;border-top:1px solid #1e2b45}
h2.group:first-of-type{border-top:0;padding-top:0}
.groupnote{color:#8fa1c2;font-size:.85rem;margin:0 0 16px}
.lectures{list-style:none;padding:0;margin:0;display:grid;gap:18px}
.lecture{background:#131c2e;border:1px solid #1e2b45;border-radius:16px;padding:14px;overflow:hidden}
.head{display:flex;gap:12px;align-items:flex-start;margin-bottom:10px}
.num{flex:0 0 auto;min-width:34px;height:34px;padding:0 6px;border-radius:10px;background:#0f2a2a;color:#5ee0c0;display:grid;place-items:center;font-weight:700;font-size:.9rem}
.ltitle{margin:0;font-size:1rem;font-weight:600}
.meta{color:#8fa1c2;font-size:.82rem;margin-top:2px;line-height:1.9}
.desc{color:#a9b8d4;font-size:.88rem;margin:0 0 12px}
video{width:100%;max-width:420px;margin:0 auto;border-radius:12px;background:#000;display:block}
video.land{max-width:100%}
.tag{display:inline-block;margin-right:6px;background:#2a2413;border:1px solid #4d4220;color:#f0d98a;border-radius:999px;padding:1px 8px;font-size:.75rem}
.dl{display:inline-block;margin-top:10px;color:#8fd9cb;font-size:.85rem;text-decoration:none;border-bottom:1px solid #24544c;padding-bottom:1px}
.gap{background:transparent;border:1px dashed #2a3a58;border-radius:14px;padding:14px;color:#7d8fb0;font-size:.88rem;text-align:center}
.lechead{list-style:none}
.lechead h2.group{display:flex;align-items:center;justify-content:space-between;gap:10px;border-top:1px solid #1e2b45}
footer{margin-top:40px;color:#6c7c9a;font-size:.8rem;text-align:center}
.inote{background:#0f1826;border:1px dashed #24334f;border-radius:10px;padding:8px 10px;color:#8fa1c2;font-size:.82rem;margin:0 0 10px}
.note{background:#131c2e;border:1px dashed #24334f;border-radius:14px;padding:14px;color:#93a4c4;font-size:.88rem;margin-top:22px}
"""

def page(title, body, refresh=None):
    return ("<!doctype html>\n<html lang=\"ar\" dir=\"rtl\">\n<head>\n"
            "<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<meta name=\"theme-color\" content=\"#0b1220\">\n"
            + (f"<meta http-equiv=\"refresh\" content=\"0;url={refresh}\">\n" if refresh else "")
            + f"<title>{html.escape(title)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n"
            f"<div class=\"wrap\">{body}</div>\n</body>\n</html>\n")

def item_html(course, item, kind, badge=None):
    url = RAW % course.get("repo", "lectures") + item["file"]
    land = " class=\"land\"" if item.get("land") else ""
    desc = f"<p class=\"desc\">{html.escape(item['desc'])}</p>" if item.get("desc") else ""
    tag = f" · <span class=\"tag\">{html.escape(item['tag'])}</span>" if item.get("tag") else ""
    note = f"<div class=\"inote\">{html.escape(item['note'])}</div>" if item.get("note") else ""
    label = item.get("label") or {"section": "سكشن", "practice": "جزء", "tutorial": "توتوريال", "revision": "كارت", "labs": "لاب"}.get(kind, "محاضرة")
    shown = item.get("lec", item["n"])
    return ("<li class=\"lecture\">"
            "<div class=\"head\">"
            f"<span class=\"num\">{(badge if badge is not None else item['n']):02d}</span>"
            f"<div><h2 class=\"ltitle\">{html.escape(item['title'])}</h2>"
            f"<div class=\"meta\">{label}{'' if (item.get('grp') or item.get('nonum')) else ' ' + str(shown)} · {html.escape(item.get('dur',''))}{tag}</div></div>"
            "</div>"
            f"{note}{desc}"
            f"<video{land} controls preload=\"none\" playsinline poster=\"{item['thumb']}\" src=\"{url}\"></video>"
            f"<a class=\"dl\" href=\"{url}\" download>تحميل</a>"
            "</li>")

def group_html(course, key, heading, note, kind):
    items = course.get(key) or []
    if not items:
        return ""
    if kind == "section" and any("grp" in i for i in items):
        # sections that carry a "grp" render as one heading per section, items inside it
        titles = course.get("section_titles") or {}
        by = {}
        for it in items:
            by.setdefault(it["grp"], []).append(it)
        out = []
        for g in sorted(by):
            t = titles.get(str(g))
            head = f"السكشن {g}" + (f" — {t}" if t else "")
            out.append(f"<h2 class=\"group\">{html.escape(head)}</h2>")
            rows = "".join(item_html(course, it, kind) for it in sorted(by[g], key=lambda i: i["n"]))
            out.append("<ol class=\"lectures\">" + rows + "</ol>")
        return "\n".join(out) + "\n"
    gaps = set(course.get(key + "_gaps") or [])
    by_n = {i["n"]: i for i in items}
    top = (max(by_n) + 1) if by_n else 0   # a gap right after the last item still shows
    lo = min(list(by_n) + list(gaps) + [1])  # a list can start at 0 (Section 0)
    rows = []
    order = (range(top, lo - 1, -1)
             if (kind == "section" and course.get("sections_order") == "desc")
             else range(lo, top + 1))
    for n in order:
        if n in by_n:
            rows.append(item_html(course, by_n[n], kind))
        elif n in gaps:
            gtext = course.get("gap_text") or "مفيش سكشن {n} في ملفات الدكتور، فالترقيم مكمّل زي ما هو"
            rows.append(f"<li class=\"gap\">{html.escape(gtext.format(n=n))}</li>")
    note_html = f"<p class=\"groupnote\">{html.escape(note)}</p>" if note else ""
    return f"<h2 class=\"group\">{html.escape(heading)}</h2>\n{note_html}\n<ol class=\"lectures\">" + "\n".join(rows) + "</ol>\n"

def sections_html(course):
    return group_html(course, "sections", "السكاشن",
                      course.get("sections_note",
                                  "مفيش سكشن ٣ في ملفات الدكتور، فالترقيم مكمّل زي ما هو (١، ٢، ٤، ٥…) ومش هنعيد ترقيم الباقي."),
                      "section")


YEARS = [("current", "مواد سنتك", "second-year.html"),
         ("first", "السنة الأولى", "first-year.html")]
EMPTY = ("لسه مفيش محاضرات هنا — أول ما أول محاضرة تتنزل هتظهر في المكان ده على طول.")


def lecture_count(items):
    """Cards can be parts of one lecture (they share a "lec" number)."""
    items = items or []
    if any("lec" in i for i in items):
        return len({i.get("lec", i["n"]) for i in items})
    return len(items)


def dur_secs(d):
    try:
        parts = [int(x) for x in str(d).split(":")]
    except Exception:
        return 0
    s = 0
    for v in parts:
        s = s * 60 + v
    return s


def card_chip(items):
    """A lecture that is a set of short cards gets a card count; a full lecture gets none."""
    if items and max(dur_secs(i.get("dur", "")) for i in items) >= 180:
        return ""
    return f"{len(items)} كارت"


def course_lec_count(c):
    """A course can declare lec_total when a lecture number is skipped on purpose."""
    return max(lecture_count(c.get("lectures")), int(c.get("lec_total") or 0))


def lec_text(c, n):
    """The lecture part of a count, honouring a course's own unit (e.g. ١١ فيديو)."""
    unit = c.get("unit", "محاضرة")
    text = f"{n} {unit}"
    if c.get("arabic_digits"):
        text = "".join("٠١٢٣٤٥٦٧٨٩"[int(ch)] if ch.isdigit() else ch for ch in text)
    return text


def counts(c):
    n_lec = course_lec_count(c)
    secs = c.get("sections") or []
    n_sec = len({i.get("grp") for i in secs}) if any("grp" in i for i in secs) else len(secs)
    n_pra = len(c.get("practice") or [])
    n_tut = len(c.get("tutorials") or [])
    n_pend = len(c.get("pending") or [])
    card_keys = {"revision", "part1", "qbank", "extras_cards"} | {e["key"] for e in (c.get("extras") or [])}
    n_cards = sum(len(c.get(k) or []) for k in card_keys)
    parts = []
    if n_pend:
        parts.append(f"{n_lec} من {lec_text(c, n_lec + n_pend)}")
    elif n_lec:
        parts.append(lec_text(c, n_lec))
    if n_sec:
        parts.append(f"{n_sec} سكشن")
    if n_pra:
        parts.append(f"{n_pra} براكتس")
    if n_tut:
        parts.append(f"{n_tut} توتوريال")
    if n_cards and (not n_lec or c.get("count_cards_with_lectures")):
        parts.append(f"{n_cards} كارت")
    return " · ".join(parts) or "قريب"


def course_card(c):
    return (
        f"<li><a class=\"course\" href=\"{c['slug']}.html\">"
        f"<span class=\"name\">{html.escape(c['name'])}</span>"
        f"<span class=\"ar\">{html.escape(c['ar'])}</span>"
        f"<span class=\"count\">{counts(c)}</span></a></li>")


def year_block(key, heading, door):
    items = [c for c in data["courses"] if c.get("year", "current") == key and not c.get("hidden")]
    out_html = f"<h2 class=\"group\">{html.escape(heading)}</h2>\n"
    if door:
        out_html += (f"<p class=\"groupnote\">لينك {html.escape(heading)} لوحده: "
                     f"<a class=\"back\" href=\"{door}\">افتح الصفحة</a></p>\n")
    if items:
        out_html += "<ul class=\"courses\">" + "\n".join(course_card(c) for c in items) + "</ul>\n"
    else:
        out_html += f"<ul class=\"courses\"><li class=\"gap\">{EMPTY}</li></ul>\n"
    return out_html


body = (f"<h1>{html.escape(data['title'])}</h1>\n<p class=\"sub\">{html.escape(data['subtitle'])}</p>\n"
        + "".join(year_block(k, h, d) for k, h, d in YEARS)
        + "<div class=\"note\">باقي المواد بتتضاف واحدة واحدة، وكل محاضرة أو سكشن جديد بيظهر هنا على طول.</div>\n"
        "<footer>Designed by Omar Khaled · @aimo011</footer>")
(out / "index.html").write_text(page(data["title"], body), encoding="utf-8")

def door_page(filename, heading, key, note):
    items = [c for c in data["courses"] if c.get("year", "current") == key and not c.get("hidden")]
    body = (f"<h1>{html.escape(heading)}</h1>\n"
            "<p class=\"sub\">مكتبة المحاضرات · شرح كل مادة بالصوت، مرتّب بالمادة</p>\n")
    if items:
        body += "<ul class=\"courses\">" + "\n".join(course_card(c) for c in items) + "</ul>\n"
    else:
        body += f"<ul class=\"courses\"><li class=\"gap\">{EMPTY}</li></ul>\n"
    body += (f"<div class=\"note\">{html.escape(note)}</div>\n"
             "<footer>Designed by Omar Khaled · @aimo011</footer>")
    (out / filename).write_text(page(heading, body), encoding="utf-8")


door_page("first-year.html", "السنة الأولى", "first",
          "كل مادة من مواد السنة الأولى بتظهر هنا في نفس اللينك، وكل محاضرة جديدة بتتضاف في آخر المادة بتاعتها.")
door_page("second-year.html", "مواد سنتك", "current",
          "مواد سنة تانية بس في اللينك ده، وكل محاضرة جديدة بتتضاف في آخر المادة بتاعتها.")

for c in data["courses"]:
    n_lec = course_lec_count(c)
    secs = c.get("sections") or []
    n_sec = len({i.get("grp") for i in secs}) if any("grp" in i for i in secs) else len(secs)
    n_pra = len(c.get("practice") or [])
    n_tut = len(c.get("tutorials") or [])
    bits = []
    if n_lec:
        bits.append(lec_text(c, n_lec))
    if n_sec:
        bits.append(f"{n_sec} سكشن")
    if n_pra:
        bits.append(f"{n_pra} براكتس")
    if n_tut:
        bits.append(f"{n_tut} توتوريال")
    back = "first-year.html" if c.get("year") == "first" else "second-year.html"
    back_label = "السنة الأولى" if c.get("year") == "first" else "مواد سنتك"
    if c.get("redirect_to"):
        target = c["redirect_to"]
        body = (f"<h1>{html.escape(c['name'])}</h1>\n"
                "<p class=\"sub\">الصفحة دي اتدمجت في صفحة المقرر، وكل المحاضرات بقت هناك.</p>\n"
                f"<a class=\"back\" href=\"{target}\">افتح صفحة المقرر ←</a>\n"
                "<footer>Designed by Omar Khaled · @aimo011</footer>")
        (out / f"{c['slug']}.html").write_text(page(c["name"], body, refresh=target), encoding="utf-8")
        continue
    sub_bits = " · ".join([x for x in [html.escape(c.get("ar") or "")] + bits if x])
    if c.get("count_cards"):
        total = sum(len(c.get(k) or []) for k in
                    ("revision", "part1", "qbank", "practice", "sections", "tutorials"))
        if total:
            sub_bits = " · ".join([x for x in [sub_bits, f"{total} كارت"] if x])
    body = (f"<a class=\"back\" href=\"{back}\">← {back_label}</a>\n"
            f"<h1>{html.escape(c['name'])}</h1>\n"
            f"<p class=\"sub\">{sub_bits}</p>\n")
    if c.get("sections_first"):
        body += sections_html(c)
        for extra in (c.get("extras_after_sections") or []):
            body += group_html(c, extra["key"], extra["heading"], extra.get("note", ""),
                               extra.get("kind", "section"))
    lec = {l["n"]: l for l in (c.get("lectures") or [])}
    pend = set(c.get("pending") or [])
    top = max(list(lec) + list(pend) + [0])
    rows = []
    if c.get("group_lectures"):
        # one heading per lecture, cards numbered inside their lecture
        by_lec = {}
        for it in (c.get("lectures") or []):
            by_lec.setdefault(it.get("lec", it["n"]), []).append(it)
        for lec_no in sorted(set(by_lec) | set(pend)):
            items = sorted(by_lec.get(lec_no, []), key=lambda i: i["n"])
            if not items:
                rows.append(f"<li class=\"gap\">محاضرة {lec_no} — قريباً</li>")
                continue
            chip = card_chip(items)
            rows.append(f"<li class=\"lechead\"><h2 class=\"group\">المحاضرة {lec_no}"
                        + (f"<span class=\"count\">{chip}</span>" if chip else "") + "</h2></li>")
            for k, it in enumerate(items, 1):
                rows.append(item_html(c, it, "lecture", badge=k))
    else:
        for n in range(1, top + 1):
            if n in lec:
                rows.append(item_html(c, lec[n], "lecture"))
            elif n in pend:
                rows.append(f"<li class=\"gap\">محاضرة {n} — قريباً</li>")
    if rows:
        body += "<h2 class=\"group\">المحاضرات</h2>\n<ol class=\"lectures\">" + "\n".join(rows) + "</ol>\n"
    elif not (c.get("tutorials") or c.get("sections") or c.get("practice") or c.get("revision") or c.get("extras")):
        body += ("<h2 class=\"group\">المحاضرات</h2>\n<ol class=\"lectures\">"
                 f"<li class=\"gap\">{EMPTY}</li></ol>\n")
    for extra in (c.get("extras_first") or []):
        body += group_html(c, extra["key"], extra["heading"], extra.get("note", ""),
                           extra.get("kind", "section"))
    body += group_html(c, "tutorials", "التوتوريالز", "", "tutorial")
    if not c.get("sections_first"):
        body += sections_html(c)
    body += group_html(c, "practice", "البراكتس — ٥٠ حالة",
                       "البراكتس مقسوم جزئين، كل جزء بياخد نص الحالات بالترتيب (١–٢٥ و٢٦–٥٠).",
                       "practice")
    body += group_html(c, "revision", c.get("revision_heading", "العملي / المراجعة"),
                       c.get("revision_note", ""), "revision")
    for extra in (c.get("extras") or []):
        if extra.get("key") in {e["key"] for e in (c.get("extras_first") or [])}:
            continue
        body += group_html(c, extra["key"], extra["heading"], extra.get("note", ""),
                           extra.get("kind", "revision"))
    body += "<footer>Designed by Omar Khaled · @aimo011</footer>"
    (out / f"{c['slug']}.html").write_text(page(c["name"], body), encoding="utf-8")

(out / ".nojekyll").write_text("", encoding="utf-8")
print("built", [p.name for p in sorted(out.iterdir())])
