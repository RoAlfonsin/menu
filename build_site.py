#!/usr/bin/env python3
"""Build the static menu site from menus/*.md into docs/."""
import html
import re
from pathlib import Path

ROOT = Path(__file__).parent
MENUS = ROOT / "menus"
DOCS = ROOT / "docs"

MEALS = ("Desayuno", "Comida", "Cena")


def parse(md: str):
    title = ""
    intro = []
    days = []          # [(title, [(meal, text)])
    groups = []        # [(group, [items])]
    mode = None
    cur_day = None
    cur_group = None
    for raw in md.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            mode = "list"
            continue
        if line.startswith("## "):
            h = line[3:].strip()
            if mode == "list":
                cur_group = [h, []]
                groups.append(cur_group)
            else:
                cur_day = [h, []]
                days.append(cur_day)
            continue
        if line == "---":
            continue
        if line.startswith("- "):
            body = line[2:].strip()
            m = re.match(r"\*\*(.+?):\*\*\s*(.+)", body)
            if m and m.group(1) in MEALS and cur_day is not None and mode != "list":
                cur_day[1].append((m.group(1), m.group(2)))
            elif cur_group is not None:
                cur_group[1].append(body)
            else:
                intro.append(body)
            continue
        # plain paragraph
        if not days and not groups:
            intro.append(line)
    return title, " ".join(intro), days, groups


def inline(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"_(.+?)_", r"<em>\1</em>", t)
    return t


CSS = """
*{box-sizing:border-box}
:root{--ink:#1b1d1f;--muted:#6b7280;--line:#e5e7eb;--bg:#f6f4ef;--card:#fff;--accent:#1f6f54;--accent-soft:#e8f2ed}
@media (prefers-color-scheme:dark){:root{--ink:#e8e6e1;--muted:#9aa0a6;--line:#2c3034;--bg:#141617;--card:#1c1f21;--accent:#5fc79c;--accent-soft:#1d2b25}}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:820px;margin:0 auto;padding:28px 18px 64px}
header h1{font-size:1.6rem;line-height:1.2;margin:0 0 6px}
header p{color:var(--muted);margin:0 0 22px;font-size:.95rem}
.day{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:0 0 14px;break-inside:avoid}
.day h2{font-size:1.05rem;margin:0 0 10px;display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.tag{font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;background:var(--accent-soft);color:var(--accent);padding:2px 8px;border-radius:99px;font-weight:600}
.meal{display:grid;grid-template-columns:104px 1fr;gap:10px;padding:8px 0;border-top:1px solid var(--line)}
.meal:first-of-type{border-top:none}
.meal .k{font-size:.75rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700;padding-top:3px}
.meal .v{font-size:1rem}
h2.super{font-size:1.25rem;margin:34px 0 4px}
.super-note{color:var(--muted);font-size:.85rem;margin:0 0 14px}
.group{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin:0 0 12px;break-inside:avoid}
.group h3{font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);margin:0 0 8px}
.group ul{list-style:none;margin:0;padding:0}
.group li{display:flex;gap:10px;padding:5px 0;font-size:.97rem}
.group input[type=checkbox]{appearance:none;width:18px;height:18px;flex:0 0 18px;margin-top:3px;border:1.5px solid var(--line);border-radius:5px;background:transparent;cursor:pointer}
.group input[type=checkbox]:checked{background:var(--accent);border-color:var(--accent)}
.group input[type=checkbox]:checked+span{color:var(--muted);text-decoration:line-through}
footer{margin-top:28px;color:var(--muted);font-size:.8rem;text-align:center}
@media print{body{background:#fff}.group input{display:none}.day,.group{break-inside:avoid;border-color:#ccc}}
@media (max-width:520px){.meal{grid-template-columns:1fr;gap:2px}.meal .k{padding-top:6px}}
"""

JS = """
document.querySelectorAll('.group input[type=checkbox]').forEach(cb=>{
  const k='menu-'+cb.dataset.id;
  cb.checked=localStorage.getItem(k)==='1';
  cb.addEventListener('change',()=>localStorage.setItem(k,cb.checked?'1':'0'));
});
"""


def render(title, intro, days, groups, slug):
    parts = []
    for dtitle, meals in days:
        m = re.match(r"(.+?)\s*—\s*(.+)", dtitle)
        head = html.escape(m.group(1)) if m else html.escape(dtitle)
        tag_html = f'<span class="tag">{html.escape(m.group(2))}</span>' if m else ""
        rows = "".join(
            f'<div class="meal"><div class="k">{html.escape(k)}</div><div class="v">{inline(v)}</div></div>'
            for k, v in meals
        )
        parts.append(f'<section class="day"><h2>{head}{tag_html}</h2>{rows}</section>')
    if groups:
        parts.append('<h2 class="super">Lista del súper</h2>')
        parts.append('<p class="super-note">Marca lo que ya compraste; se guarda en este navegador.</p>')
        for gi, (gname, items) in enumerate(groups):
            lis = []
            for ii, it in enumerate(items):
                uid = f"{slug}-{gi}-{ii}"
                lis.append(
                    f'<li><input type="checkbox" id="{uid}" data-id="{uid}"><span>{inline(it)}</span></li>'
                )
            parts.append(
                f'<section class="group"><h3>{html.escape(gname)}</h3><ul>{"".join(lis)}</ul></section>'
            )
    body = "\n".join(parts)
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
<main>
<header>
<h1>{html.escape(title)}</h1>
<p>{inline(intro)}</p>
</header>
{body}
<footer>L.N. María Isabel Rodríguez · menú casero</footer>
</main>
<script>{JS}</script>
</body>
</html>
"""


def main():
    DOCS.mkdir(exist_ok=True)
    menus = sorted(MENUS.glob("*.md"))
    if not menus:
        raise SystemExit("no menus/*.md found")
    pages = {}
    index_items = []
    for path in menus:
        slug = path.stem
        title, intro, days, groups = parse(path.read_text(encoding="utf-8"))
        html_doc = render(title, intro, days, groups, slug)
        pages[slug] = html_doc
        (DOCS / f"{slug}.html").write_text(html_doc, encoding="utf-8")
        index_items.append((slug, title))
    # newest menu becomes the landing page; older ones stay linked
    newest = max(index_items)[0]
    (DOCS / "index.html").write_text(pages[newest], encoding="utf-8")
    if len(index_items) > 1:
        links = "\n".join(
            f'<li><a href="{s}.html">{html.escape(t)}</a></li>' for s, t in sorted(index_items, reverse=True)
        )
        nav = f'<section class="group"><h3>Menús anteriores</h3><ul>{links}</ul></section>'
        for slug, doc in pages.items():
            doc = doc.replace("</footer>", nav + "</footer>")
            (DOCS / f"{slug}.html").write_text(doc, encoding="utf-8")
            if slug == newest:
                (DOCS / "index.html").write_text(doc, encoding="utf-8")
    print(f"built {len(menus)} menu(s) into {DOCS}")


if __name__ == "__main__":
    main()
