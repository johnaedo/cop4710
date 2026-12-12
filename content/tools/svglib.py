"""Tiny helper library for the COP 4710 lecture diagrams.

Every diagram is drawn on a white card so it reads on any reveal.js
theme. Regenerate all figures with:  python tools/make_diagrams.py
"""
from xml.sax.saxutils import escape

FONT = "'Source Sans Pro', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'Source Code Pro', Menlo, Consolas, monospace"

INK = "#1f2937"
MUTED = "#6b7280"
LINE = "#374151"

# (fill, stroke) pairs
BLUE = ("#dbeafe", "#1d4ed8")
GOLD = ("#fef3c7", "#b45309")
GREEN = ("#dcfce7", "#15803d")
RED = ("#fee2e2", "#b91c1c")
PURPLE = ("#ede9fe", "#6d28d9")
GRAY = ("#f3f4f6", "#6b7280")
WHITE = ("#ffffff", "#374151")
TEAL = ("#ccfbf1", "#0f766e")


class SVG:
    def __init__(self, w, h, title, desc=""):
        self.w, self.h = w, h
        self.parts = []
        self.title = title
        self.desc = desc
        self._mk = set()

    # ---- primitives -------------------------------------------------
    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, colors=WHITE, rx=6, sw=2, dash=None,
             opacity=None):
        fill, stroke = colors
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' fill-opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
                 f'rx="{rx}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{d}{o}/>')

    def text(self, x, y, s, size=18, anchor="middle", weight="normal",
             fill=INK, mono=False, italic=False, underline=False,
             dashed_underline=False):
        fam = MONO if mono else FONT
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}" '
                 f'font-size="{size}" text-anchor="{anchor}" '
                 f'font-weight="{weight}" fill="{fill}"{st} xml:space="preserve" '
                 f'dominant-baseline="middle">{escape(str(s))}</text>')
        if underline or dashed_underline:
            # approximate text width for the underline
            cw = size * (0.6 if mono else 0.52)
            tw = len(str(s)) * cw
            if anchor == "middle":
                x0 = x - tw / 2
            elif anchor == "end":
                x0 = x - tw
            else:
                x0 = x
            dash = ' stroke-dasharray="4 3"' if dashed_underline else ""
            uy = y + size * 0.55
            self.add(f'<line x1="{x0:.1f}" y1="{uy:.1f}" '
                     f'x2="{x0 + tw:.1f}" y2="{uy:.1f}" stroke="{fill}" '
                     f'stroke-width="1.5"{dash}/>')

    def lines(self, x, y, rows, size=18, gap=None, **kw):
        gap = gap or size * 1.3
        for i, r in enumerate(rows):
            self.text(x, y + i * gap, r, size=size, **kw)

    def box(self, x, y, w, h, label, colors=WHITE, size=18,
            weight="normal", mono=False, sub=None, sub_size=None, rx=6,
            sw=2, dash=None):
        """Rectangle with centred label (and optional sub-label)."""
        self.rect(x, y, w, h, colors, rx=rx, sw=sw, dash=dash)
        cx = x + w / 2
        if sub:
            ss = sub_size or size * 0.75
            self.text(cx, y + h / 2 - ss * 0.65, label, size=size,
                      weight=weight, mono=mono)
            if isinstance(sub, (list, tuple)):
                for i, s in enumerate(sub):
                    self.text(cx, y + h / 2 + ss * 0.75 + i * ss * 1.25, s,
                              size=ss, fill=MUTED)
            else:
                self.text(cx, y + h / 2 + ss * 0.75, sub, size=ss,
                          fill=MUTED)
        else:
            self.text(cx, y + h / 2, label, size=size, weight=weight,
                      mono=mono)

    def line(self, x1, y1, x2, y2, color=LINE, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                 f'stroke="{color}" stroke-width="{sw}"{d}/>')

    def arrow(self, x1, y1, x2, y2, color=LINE, sw=2, dash=None,
              both=False, label=None, label_size=15, label_dy=-12,
              label_dx=0):
        mid = self._marker(color)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        start = f' marker-start="url(#{mid}s)"' if both else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                 f'stroke="{color}" stroke-width="{sw}"{d}'
                 f' marker-end="url(#{mid})"{start}/>')
        if label:
            self.text((x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + label_dy,
                      label, size=label_size, fill=MUTED)

    def path(self, d, color=LINE, sw=2, fill="none", arrow=False,
             dash=None):
        m = f' marker-end="url(#{self._marker(color)})"' if arrow else ""
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" stroke="{color}" stroke-width="{sw}" '
                 f'fill="{fill}"{m}{ds}/>')

    def ellipse(self, cx, cy, rx, ry, label, colors=WHITE, size=16,
                underline=False, dashed_underline=False, double=False,
                dash=None):
        fill, stroke = colors
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="2"{d}/>')
        if double:
            self.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx - 5}" '
                     f'ry="{ry - 5}" fill="none" stroke="{stroke}" '
                     f'stroke-width="1.5"/>')
        self.text(cx, cy, label, size=size, underline=underline,
                  dashed_underline=dashed_underline)

    def diamond(self, cx, cy, w, h, label, colors=WHITE, size=16,
                double=False):
        fill, stroke = colors
        pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} " \
              f"{cx - w / 2},{cy}"
        self.add(f'<polygon points="{pts}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="2"/>')
        if double:
            i = 8
            pts2 = f"{cx},{cy - h / 2 + i} {cx + w / 2 - i * 1.6},{cy} " \
                   f"{cx},{cy + h / 2 - i} {cx - w / 2 + i * 1.6},{cy}"
            self.add(f'<polygon points="{pts2}" fill="none" '
                     f'stroke="{stroke}" stroke-width="1.5"/>')
        self.text(cx, cy, label, size=size)

    def polygon(self, pts, colors=WHITE, sw=2):
        fill, stroke = colors
        p = " ".join(f"{x},{y}" for x, y in pts)
        self.add(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"/>')

    def circle(self, cx, cy, r, colors=WHITE, label=None, size=16, sw=2):
        fill, stroke = colors
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"/>')
        if label is not None:
            self.text(cx, cy, label, size=size)

    def table(self, x, y, headers, rows, col_w, row_h=30, size=15,
              head_colors=BLUE, highlight=None, title=None, mono=True,
              null_color="#9ca3af"):
        """Draw a small relation instance. highlight = {row_idx: colors}"""
        highlight = highlight or {}
        if title:
            self.text(x, y - 16, title, size=size + 2, anchor="start",
                      weight="bold")
        cx = x
        tw = sum(col_w)
        self.rect(x, y, tw, row_h, head_colors, rx=0, sw=1.5)
        for h, w in zip(headers, col_w):
            self.text(cx + w / 2, y + row_h / 2, h, size=size,
                      weight="bold", mono=mono)
            cx += w
        for r, row in enumerate(rows):
            ry = y + row_h * (r + 1)
            colors = highlight.get(r, WHITE)
            self.rect(x, ry, tw, row_h, colors, rx=0, sw=1)
            cx = x
            for v, w in zip(row, col_w):
                fill = null_color if v in ("NULL", "null") else INK
                self.text(cx + w / 2, ry + row_h / 2, v, size=size,
                          mono=mono, fill=fill,
                          italic=v in ("NULL", "null"))
                cx += w
        # column dividers
        cx = x
        for w in col_w[:-1]:
            cx += w
            self.line(cx, y, cx, y + row_h * (len(rows) + 1),
                      color="#9ca3af", sw=1)
        return tw, row_h * (len(rows) + 1)

    # ---- plumbing ---------------------------------------------------
    def _marker(self, color):
        mid = "m" + color.strip("#")
        if mid not in self._mk:
            self._mk.add(mid)
            self.parts.insert(0, (
                f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" '
                f'refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
                f'fill="{color}"/></marker>'
                f'<marker id="{mid}s" viewBox="0 0 10 10" refX="1" '
                f'refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
                f'fill="{color}"/></marker></defs>'))
        return mid

    def save(self, path, top=0):
        h = self.h - top
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'viewBox="0 {top} {self.w} {h}" width="{self.w}" '
                f'height="{h}" role="img" '
                f'aria-labelledby="t d">'
                f'<title id="t">{escape(self.title)}</title>'
                f'<desc id="d">{escape(self.desc or self.title)}</desc>'
                f'<rect x="0" y="{top}" width="{self.w}" height="{h}" '
                f'fill="#ffffff" rx="10"/>')
        body = "\n".join(self.parts)
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + "\n" + body + "\n</svg>\n")
