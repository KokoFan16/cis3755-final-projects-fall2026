#!/usr/bin/env python3
"""Build the CIS 3755 final-project showcase.

Usage:
    python3 build.py                      # regenerate HTML from projects.json
    python3 build.py --sources DIR --pdfs DIR   # also import slide files and render slide images

Per project the folder projects/<slug>/ holds:
    slides.pdf, slides.pptx (optional), slides/NN.jpg, thumb.jpg,
    demo/ (optional local demo)
"""
import json, os, sys, shutil, html, re, argparse, glob

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "projects.json")))
PROJ_DIR = os.path.join(HERE, "projects")

ap = argparse.ArgumentParser()
ap.add_argument("--sources"); ap.add_argument("--pdfs"); ap.add_argument("--rerender", action="store_true")
args = ap.parse_args()

def esc(s): return html.escape(s or "", quote=True)

def render_slides(pdf_path, out_dir, force=False):
    import fitz
    os.makedirs(out_dir, exist_ok=True)
    existing = sorted(glob.glob(os.path.join(out_dir, "*.jpg")))
    if existing and not force:
        return len(existing)
    for f in existing: os.remove(f)
    doc = fitz.open(pdf_path)
    for i, page in enumerate(doc):
        zoom = 1600 / page.rect.width
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        pix.save(os.path.join(out_dir, f"{i+1:02d}.jpg"), jpg_quality=82)
    # thumbnail
    p0 = doc[0]; zoom = 900 / p0.rect.width
    p0.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).save(os.path.join(os.path.dirname(out_dir), "thumb.jpg"), jpg_quality=80)
    return doc.page_count

# ---------- import step ----------
for p in DATA["projects"]:
    d = os.path.join(PROJ_DIR, p["slug"]); os.makedirs(d, exist_ok=True)
    if args.sources:
        if p.get("slides_src"):
            shutil.copy(os.path.join(args.sources, p["slides_src"]), os.path.join(d, "slides.pptx"))
        if p.get("slides_pdf_src"):
            shutil.copy(os.path.join(args.sources, p["slides_pdf_src"]), os.path.join(d, "slides.pdf"))
        elif p.get("slides_pdf") and args.pdfs and os.path.exists(os.path.join(args.pdfs, p["slides_pdf"])):
            shutil.copy(os.path.join(args.pdfs, p["slides_pdf"]), os.path.join(d, "slides.pdf"))
        if p.get("demo_src"):
            os.makedirs(os.path.join(d, "demo"), exist_ok=True)
            shutil.copy(os.path.join(args.sources, p["demo_src"]), os.path.join(d, "demo", "index.html"))
    pdf = os.path.join(d, "slides.pdf")
    p["_n_slides"] = render_slides(pdf, os.path.join(d, "slides"), force=args.rerender) if os.path.exists(pdf) else 0
    p["_has_pdf"] = os.path.exists(pdf)
    p["_has_pptx"] = os.path.exists(os.path.join(d, "slides.pptx"))
    p["_demo_local"] = bool(p.get("demo")) and not p["demo"].startswith("http")

# ---------- templates ----------
CSS = open(os.path.join(HERE, "assets", "style.css")).read() if os.path.exists(os.path.join(HERE, "assets", "style.css")) else ""

def head(title, depth=0, extra=""):
    root = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{root}assets/style.css">
{extra}
</head>
<body>"""

def members_html(p, cls="members"):
    return f'<ul class="{cls}">' + "".join(f"<li>{esc(m)}</li>" for m in p["members"]) + "</ul>"

def actions_html(p, depth):
    base = "" if depth else f"projects/{p['slug']}/"
    out = []
    if p["_n_slides"] or p["_has_pdf"]:
        href = (base + "index.html#slides") if depth == 0 else "#slides"
        out.append(f'<a class="btn" href="{href}"><span class="ico">▣</span>Slides</a>')
    else:
        out.append('<span class="btn is-off"><span class="ico">▣</span>Slides<span class="count">soon</span></span>')
    if p.get("demo"):
        href = p["demo"] if not p["_demo_local"] else (base + p["demo"])
        tgt = ' target="_blank" rel="noopener"'
        out.append(f'<a class="btn btn-accent" href="{esc(href)}"{tgt}><span class="ico">▶</span>Live demo</a>')
    else:
        out.append('<span class="btn is-off"><span class="ico">▶</span>Demo<span class="count">soon</span></span>')
    return '<div class="actions">' + "".join(out) + "</div>"

def tags_html(p):
    return '<div class="tags">' + "".join(f'<span class="tag" data-tag="{esc(t)}">{esc(t)}</span>' for t in p.get("tags", [])) + "</div>"

# ---------- index ----------
projects = DATA["projects"]
n_students = sum(len(p["members"]) for p in projects)
all_tags = sorted({t for p in projects for t in p.get("tags", [])})

cards = []
for p in projects:
    thumb = f'projects/{p["slug"]}/thumb.jpg'
    has_thumb = os.path.exists(os.path.join(PROJ_DIR, p["slug"], "thumb.jpg"))
    fig = (f'<a class="thumb" href="projects/{p["slug"]}/index.html"><img src="{thumb}" alt="Title slide of {esc(p["title"])}" loading="lazy"></a>'
           if has_thumb else f'<a class="thumb thumb-empty" href="projects/{p["slug"]}/index.html"><span>Slides coming soon</span></a>')
    cards.append(f"""
<article class="card" data-tags="{esc('|'.join(p.get('tags', [])))}">
  {fig}
  <div class="card-body">
    {tags_html(p)}
    <h2><a href="projects/{p["slug"]}/index.html">{esc(p["title"])}</a></h2>
    <p class="question">{esc(p["question"])}</p>
    <div class="team"><span class="label">Team</span>{members_html(p)}</div>
  </div>
  {actions_html(p, 0)}
</article>""")

filters = '<button class="chip is-on" data-filter="*">All projects</button>' + "".join(
    f'<button class="chip" data-filter="{esc(t)}">{esc(t)}</button>' for t in all_tags)

index = head("CIS 3755 Final Projects", 0) + f"""
<header class="hero">
  <div class="wrap">
    <p class="eyebrow">{esc(DATA["school"])} · {esc(DATA["course"])} · {esc(DATA["term"])}</p>
    <h1>Final Project Showcase</h1>
    <p class="lede">Twelve interactive visualizations built over the semester by {n_students} students. Each team picked a question about the world, found the data, and designed a view that lets you explore it. Open a project to page through the slides and try the live demo.</p>
    <dl class="stats">
      <div><dt>Teams</dt><dd>{len(projects)}</dd></div>
      <div><dt>Students</dt><dd>{n_students}</dd></div>
      <div><dt>Live demos</dt><dd>{sum(1 for p in projects if p.get("demo"))}</dd></div>
    </dl>
  </div>
</header>
<main class="wrap">
  <nav class="filters" aria-label="Filter projects by topic">{filters}</nav>
  <section class="grid" id="grid">{''.join(cards)}</section>
</main>
<footer class="wrap foot">
  <p>{esc(DATA["course"])}, {esc(DATA["term"])}. Student work is shown with permission of the teams; each project remains the work of its authors.</p>
</footer>
<script src="assets/app.js"></script>
</body></html>"""
open(os.path.join(HERE, "index.html"), "w").write(index)

# ---------- project pages ----------
for i, p in enumerate(projects):
    d = os.path.join(PROJ_DIR, p["slug"])
    prev_p = projects[i-1]; next_p = projects[(i+1) % len(projects)]
    slides = [f'<img src="slides/{k+1:02d}.jpg" alt="Slide {k+1}" loading="{"eager" if k==0 else "lazy"}" {"class=is-current" if k==0 else ""}>' for k in range(p["_n_slides"])]
    thumbs = [f'<button class="t{" is-current" if k==0 else ""}" data-i="{k}" aria-label="Go to slide {k+1}"><img src="slides/{k+1:02d}.jpg" alt="" loading="lazy"></button>' for k in range(p["_n_slides"])]
    downloads = []
    if p["_has_pdf"]: downloads.append('<a href="slides.pdf" download>PDF</a>')
    if p["_has_pptx"]: downloads.append('<a href="slides.pptx" download>PowerPoint</a>')
    viewer = f"""
<section class="viewer" id="slides" aria-roledescription="carousel">
  <div class="viewer-head">
    <h2>Slides</h2>
    <p class="muted"><span id="cur">1</span> / {p["_n_slides"]}{" · download as " + " or ".join(downloads) if downloads else ""}</p>
  </div>
  <div class="stage" tabindex="0">
    {''.join(slides)}
    <button class="nav prev" aria-label="Previous slide">‹</button>
    <button class="nav next" aria-label="Next slide">›</button>
  </div>
  <div class="strip">{''.join(thumbs)}</div>
</section>""" if p["_n_slides"] else """
<section class="viewer" id="slides"><div class="viewer-head"><h2>Slides</h2></div><p class="empty">Slides have not been submitted yet.</p></section>"""

    if p.get("demo") and p["_demo_local"]:
        demo = f"""
<section class="block" id="demo">
  <div class="viewer-head"><h2>Live demo</h2><p class="muted"><a href="{esc(p["demo"])}" target="_blank" rel="noopener">Open in a new tab ↗</a></p></div>
  <iframe class="demo-frame" src="{esc(p["demo"])}" title="Live demo of {esc(p["title"])}" loading="lazy"></iframe>
</section>"""
    elif p.get("demo"):
        demo = f"""
<section class="block" id="demo">
  <div class="viewer-head"><h2>Live demo</h2></div>
  <p>The interactive visualization is hosted by the team on GitHub Pages.</p>
  <p><a class="btn btn-accent" href="{esc(p["demo"])}" target="_blank" rel="noopener"><span class="ico">▶</span>Open the demo ↗</a> <code class="url">{esc(p["demo"])}</code></p>
</section>"""
    else:
        demo = """
<section class="block" id="demo"><div class="viewer-head"><h2>Live demo</h2></div><p class="empty">A demo link has not been submitted yet.</p></section>"""


    page = head(f'{p["title"]} · CIS 3755', 2) + f"""
<header class="topbar">
  <div class="wrap">
    <a class="back" href="../../index.html">← All projects</a>
    <span class="crumb">{esc(DATA["course"])} · {esc(DATA["term"])}</span>
  </div>
</header>
<main class="wrap project">
  <div class="project-head">
    {tags_html(p)}
    <h1>{esc(p["title"])}</h1>
    <p class="question big">{esc(p["question"])}</p>
    <p class="blurb">{esc(p["blurb"])}</p>
    <div class="team team-lg"><span class="label">Team</span>{members_html(p)}</div>
    {actions_html(p, 2)}
  </div>
  {viewer}
  {demo}
  <nav class="pager">
    <a href="../{prev_p["slug"]}/index.html">← {esc(prev_p["title"])}</a>
    <a href="../{next_p["slug"]}/index.html">{esc(next_p["title"])} →</a>
  </nav>
</main>
<footer class="wrap foot"><p>{esc(DATA["course"])}, {esc(DATA["term"])}. {esc(", ".join(p["members"]))}.</p></footer>
<script src="../../assets/app.js"></script>
</body></html>"""
    open(os.path.join(d, "index.html"), "w").write(page)

print(f"built index + {len(projects)} project pages; slides rendered:", {p["slug"]: p["_n_slides"] for p in projects})
