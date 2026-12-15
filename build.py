import json, html, pathlib, shutil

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
.lectures{list-style:none;padding:0;margin:0;display:grid;gap:18px}
.lecture{background:#131c2e;border:1px solid #1e2b45;border-radius:16px;padding:14px;overflow:hidden}
.head{display:flex;gap:12px;align-items:flex-start;margin-bottom:10px}
.num{flex:0 0 auto;width:34px;height:34px;border-radius:10px;background:#0f2a2a;color:#5ee0c0;display:grid;place-items:center;font-weight:700;font-size:.9rem}
.ltitle{margin:0;font-size:1rem;font-weight:600}
.meta{color:#8fa1c2;font-size:.82rem;margin-top:2px;line-height:1.9}
.desc{color:#a9b8d4;font-size:.88rem;margin:0 0 12px}
video{width:100%;max-width:420px;margin:0 auto;border-radius:12px;background:#000;display:block}
.tag{display:inline-block;margin-right:6px;background:#2a2413;border:1px solid #4d4220;color:#f0d98a;border-radius:999px;padding:1px 8px;font-size:.75rem}
.dl{display:inline-block;margin-top:10px;color:#8fd9cb;font-size:.85rem;text-decoration:none;border-bottom:1px solid #24544c;padding-bottom:1px}
footer{margin-top:40px;color:#6c7c9a;font-size:.8rem;text-align:center}
.note{background:#131c2e;border:1px dashed #24334f;border-radius:14px;padding:14px;color:#93a4c4;font-size:.88rem;margin-top:22px}
"""

def page(title, body):
    return ("<!doctype html>\n<html lang=\"ar\" dir=\"rtl\">\n<head>\n"
            "<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<meta name=\"theme-color\" content=\"#0b1220\">\n"
            f"<title>{html.escape(title)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n"
            f"<div class=\"wrap\">{body}</div>\n</body>\n</html>\n")

cards = []
for c in data["courses"]:
    n = len(c["lectures"])
    cards.append(
        f"<li><a class=\"course\" href=\"{c['slug']}.html\">"
        f"<span class=\"name\">{html.escape(c['name'])}</span>"
        f"<span class=\"ar\">{html.escape(c['ar'])}</span>"
        f"<span class=\"count\">{n} محاضرة</span></a></li>")

body = (f"<h1>{html.escape(data['title'])}</h1>\n<p class=\"sub\">{html.escape(data['subtitle'])}</p>\n"
        "<ul class=\"courses\">" + "\n".join(cards) + "</ul>\n"
        "<div class=\"note\">باقي المواد بتتضاف واحدة واحدة، وكل محاضرة جديدة بتظهر هنا على طول.</div>\n"
        "<footer>Designed by Omar Khaled · @aimo011</footer>")
(out / "index.html").write_text(page(data["title"], body), encoding="utf-8")

for c in data["courses"]:
    items = []
    for L in c["lectures"]:
        url = RAW % c.get("repo", "lectures") + L["file"]
        desc = f"<p class=\"desc\">{html.escape(L['desc'])}</p>" if L.get("desc") else ""
        items.append(
            "<li class=\"lecture\">"
            "<div class=\"head\">"
            f"<span class=\"num\">{L['n']:02d}</span>"
            f"<div><h2 class=\"ltitle\">{html.escape(L['title'])}</h2>"
            f"<div class=\"meta\">محاضرة {L['n']} · {html.escape(L.get('dur',''))}"
            + (f" · <span class=\"tag\">{html.escape(L['tag'])}</span>" if L.get("tag") else "")
            + "</div></div>"
            "</div>"
            f"{desc}"
            f"<video controls preload=\"none\" playsinline poster=\"{L['thumb']}\" src=\"{url}\"></video>"
            f"<a class=\"dl\" href=\"{url}\" download>تحميل المحاضرة</a>"
            "</li>")
    body = (f"<a class=\"back\" href=\"index.html\">← كل المواد</a>\n"
            f"<h1>{html.escape(c['name'])}</h1>\n"
            f"<p class=\"sub\">{html.escape(c['ar'])} · {len(c['lectures'])} محاضرة</p>\n"
            "<ol class=\"lectures\">" + "\n".join(items) + "</ol>\n"
            "<footer>Designed by Omar Khaled · @aimo011</footer>")
    (out / f"{c['slug']}.html").write_text(page(c["name"], body), encoding="utf-8")

(out / ".nojekyll").write_text("", encoding="utf-8")
print("built", [p.name for p in sorted(out.iterdir())])
