# CIS 3755 Final Project Showcase

A static website (plain HTML/CSS/JS, no build tools needed to host) presenting every
team's final project: slides and live demo, with all team members listed.

## Folder layout

```
index.html              landing page (grid of all projects, filter by topic)
projects.json           the single source of truth: titles, questions, members, links
build.py                regenerates index.html and every projects/<slug>/index.html
assets/style.css, app.js
projects/<slug>/
    index.html          project page (slide viewer, demo)
    slides.pdf          slides as PDF (what the viewer renders)
    slides.pptx         original PowerPoint, if the team submitted one
    slides/NN.jpg       one image per slide (rendered from slides.pdf)
    thumb.jpg           title slide, used on the landing page
    demo/               local demo files, only for teams that submitted an HTML file
```

## Updating slides

1. If a team sends new slides, replace `projects/<slug>/slides.pdf` and delete the `slides/` folder so the images are re-rendered.
2. Run `python3 build.py` from this folder. It needs the PyMuPDF package (`pip3 install --user pymupdf`) only when slide images have to be rendered.

To change a title, question, blurb, member list, tags, or demo URL, edit `projects.json` and run `python3 build.py` again.

## Publishing

Live site: https://kokofan16.github.io/cis3755-final-projects-fall2026/
Repository: https://github.com/KokoFan16/cis3755-final-projects-fall2026 (GitHub Pages serves the main branch root).

After any change, run `python3 build.py`, then commit and push to main; Pages redeploys in a minute or two. The 25 MB PowerPoint files are under the GitHub
file limit, but you can delete the `slides.pptx` files if you want a lighter repository; the
site only needs the PDFs and the rendered images.

To preview locally:

```
cd final-projects-site
python3 -m http.server 8000
```

then open http://localhost:8000.
