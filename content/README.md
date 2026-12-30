# COP 4710 Database Systems: lecture decks

Fourteen weekly reveal.js decks written in Markdown, one per week of the course plan. Each deck opens with a title slide naming Dr. John Aedo, the University of Central Florida Department of Computer Science, and that week's readings.

Readings come from two free sources, plus the course handouts in `../handouts/`:

- Adrienne Watt and Nelson Eng, *Database Design – 2nd Edition* (BCcampus, CC BY 4.0), <https://opentextbc.ca/dbdesign01/>
- UC Berkeley CS 186 course notes, <https://cs186berkeley.net/notes/>

## Layout

```text
index.html                 loader: lists the decks, or opens one with ?deck=
theme/cop4710.css          styling layered on the reveal.js "white" theme
week01-introduction.md     ... week14-review.md
svg/                       40 diagrams referenced by the decks
tools/                     Python that generates every SVG in svg/
```

## Presenting

The Markdown files are fetched over HTTP, so serve the folder rather than opening `index.html` directly:

```bash
cd cop4710-slides
python -m http.server 8000
```

Then open <http://localhost:8000/> and pick a week, or go straight to `http://localhost:8000/?deck=week05-sql-basics.md`.

- **S** opens speaker view; speaker notes are the `Note:` lines
- **F** goes full screen; **Esc** shows the slide overview
- **PDF:** add `&print-pdf` to the URL, then print to PDF from Chrome

`index.html` loads reveal.js 5.1.0 from the jsDelivr CDN. For offline use, run `npm install reveal.js@5.1.0` and change the CDN paths to `node_modules/reveal.js/`.

## Markdown conventions

| Syntax | Meaning |
| --- | --- |
| a line containing only `---`, with blank lines around it | next slide |
| `Note:` | speaker notes until the end of the slide |
| `<!-- .slide: class="title-slide" -->` | title slide style |
| `<!-- .slide: class="divider" -->` | section divider style |
| `<!-- .element: class="short" -->` after an image | smaller diagram, leaving room for bullets |

The decks use no vertical slides, so they should also work with `reveal-md` and with reveal.js's own `data-markdown` loader.

## Diagrams

Every diagram is a standalone SVG drawn on a white card, so it reads on any theme. You can edit an SVG by hand, or change the Python source and regenerate all of them:

```bash
python tools/make_diagrams.py
```

## Sample database and verified examples

The running example lives in `../sample-db/university.sql`; `docker compose up -d` from the course folder loads it automatically.

Every SQL example and result table in the decks was run against PostgreSQL with that file. That includes the trigger, the recursive CTE, the window functions, and the `NOT IN` / `NULL` trap. The `EXPLAIN` output in weeks 9–11 is real PostgreSQL 18 output from million-row tables generated the same way as in the HW7 setup scripts. Exact costs and timings vary by machine and version.

## Related materials

Homework, autograders, handouts, and the Docker environment are in the course folder one level up; see `../README.md`. The CS 186 notes are free to read, but no explicit open license was found for them.
