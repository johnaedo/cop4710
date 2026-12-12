"""Diagrams for weeks 1-7 (design and SQL arc)."""
from svglib import (SVG, BLUE, GOLD, GREEN, RED, PURPLE, GRAY, WHITE, TEAL,
                    MUTED, INK, LINE)


# ------------------------------------------------------------------ W01
def w01_architecture(out):
    s = SVG(900, 540, "DBMS architecture",
            "Applications send queries to the query processor, which uses "
            "the storage manager; the transaction manager coordinates "
            "locking and logging; everything persists on disk.")
    # users
    for i, (lbl, sub) in enumerate([("Web / mobile app", "via a driver"),
                                    ("Analyst", "ad-hoc SQL"),
                                    ("DBA", "DDL, tuning")]):
        s.box(60 + i * 200, 16, 180, 54, lbl, GRAY, size=17, sub=sub,
              sub_size=13)
    s.arrow(340, 74, 340, 104, label="SQL", label_dx=26, label_dy=0)

    # query processor
    s.rect(40, 108, 600, 128, BLUE, rx=10)
    s.text(60, 128, "Query processor", size=18, anchor="start",
           weight="bold")
    for i, (lbl, sub) in enumerate([("Parser", "syntax, names"),
                                    ("Optimizer", "picks a plan"),
                                    ("Executor", "runs operators")]):
        x = 64 + i * 192
        s.box(x, 150, 168, 66, lbl, WHITE, size=17, sub=sub, sub_size=13)
        if i:
            s.arrow(x - 24, 183, x - 2, 183)
    s.arrow(340, 238, 340, 268)

    # storage manager
    s.rect(40, 272, 600, 140, GREEN, rx=10)
    s.text(60, 292, "Storage manager", size=18, anchor="start",
           weight="bold")
    for i, (lbl, sub) in enumerate([("Access methods", "heap files, indexes"),
                                    ("Buffer manager", "pages in RAM"),
                                    ("Disk space mgr", "allocates pages")]):
        x = 64 + i * 192
        s.box(x, 316, 168, 72, lbl, WHITE, size=17, sub=sub, sub_size=13)
        if i:
            s.arrow(x - 24, 352, x - 2, 352)

    # transaction manager
    s.rect(670, 108, 200, 304, GOLD, rx=10)
    s.text(770, 130, "Transaction mgr", size=18, weight="bold")
    s.box(690, 156, 160, 80, "Lock manager", WHITE, size=17,
          sub="isolation", sub_size=13)
    s.box(690, 256, 160, 80, "Log / recovery", WHITE, size=17,
          sub="atomicity, durability", sub_size=13)
    s.text(770, 372, "talks to every layer", size=14, fill=MUTED)
    s.arrow(668, 352, 642, 352, both=True, dash="5 4")
    s.arrow(668, 183, 642, 183, both=True, dash="5 4")

    # disk
    s.arrow(340, 414, 340, 444)
    s.rect(40, 448, 830, 76, GRAY, rx=10)
    s.text(60, 468, "Disk / SSD", size=18, anchor="start", weight="bold")
    for i, lbl in enumerate(["Data files", "Index files", "System catalog",
                             "Write-ahead log"]):
        s.box(190 + i * 168, 462, 150, 48, lbl, WHITE, size=16)
    s.arrow(770, 414, 770, 460, dash="5 4")
    s.save(out)


def w01_three_schema(out):
    s = SVG(900, 470, "Three-schema architecture",
            "External views sit above one conceptual schema, which sits "
            "above one physical schema.")
    s.text(24, 52, "External", size=17, anchor="start", weight="bold")
    s.text(24, 72, "(views)", size=14, anchor="start", fill=MUTED)
    for i, (lbl, sub) in enumerate([("Student portal", "my schedule, grades"),
                                    ("Registrar", "rosters, waitlists"),
                                    ("Payroll", "salaries only")]):
        s.box(150 + i * 190, 28, 170, 64, lbl, PURPLE, size=17, sub=sub,
              sub_size=13)
        s.arrow(235 + i * 190, 94, 385 + (i - 1) * 60, 168)
    s.text(24, 200, "Conceptual", size=17, anchor="start", weight="bold")
    s.text(24, 220, "(logical)", size=14, anchor="start", fill=MUTED)
    s.box(150, 170, 550, 70, "Conceptual schema", BLUE, size=19,
          weight="bold", sub="tables, columns, keys, constraints",
          sub_size=15)
    s.arrow(425, 242, 425, 290)
    s.text(24, 322, "Internal", size=17, anchor="start", weight="bold")
    s.text(24, 342, "(physical)", size=14, anchor="start", fill=MUTED)
    s.box(150, 292, 550, 70, "Physical schema", GREEN, size=19,
          weight="bold", sub="files, page layout, indexes, sort order",
          sub_size=15)
    s.arrow(425, 364, 425, 396)
    s.box(250, 398, 350, 50, "Stored data", GRAY, size=17)
    # independence brackets
    s.path("M 720 60 L 740 60 L 740 205 L 720 205", color=GOLD[1])
    s.lines(752, 118, ["logical data", "independence"], size=15,
            anchor="start", fill=GOLD[1], weight="bold")
    s.lines(752, 158, ["change tables,", "views still work"], size=13,
            anchor="start", fill=MUTED)
    s.path("M 720 212 L 740 212 L 740 327 L 720 327", color=GREEN[1])
    s.lines(752, 252, ["physical data", "independence"], size=15,
            anchor="start", fill=GREEN[1], weight="bold")
    s.lines(752, 292, ["add an index,", "queries unchanged"], size=13,
            anchor="start", fill=MUTED)
    s.save(out)


# ------------------------------------------------------------------ W02
def _rel_line(s, x1, y1, x2, y2, total=False, label=None, lx=0, ly=0):
    if total:
        dx, dy = x2 - x1, y2 - y1
        n = (dx * dx + dy * dy) ** 0.5
        ox, oy = -dy / n * 3, dx / n * 3
        s.line(x1 + ox, y1 + oy, x2 + ox, y2 + oy)
        s.line(x1 - ox, y1 - oy, x2 - ox, y2 - oy)
    else:
        s.line(x1, y1, x2, y2)
    if label:
        s.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, size=17,
               weight="bold", fill=BLUE[1])


def w02_er_university(out):
    s = SVG(1000, 610, "University ER diagram (Chen notation)",
            "Student enrolls in Section (M:N, with grade); Section is a weak "
            "entity of Course; Instructor teaches Section and works in "
            "Department.")
    E = GOLD
    # entities
    s.box(60, 240, 140, 56, "Student", E, size=19, weight="bold")
    s.rect(455, 236, 160, 64, E)
    s.rect(461, 242, 148, 52, E, rx=4)
    s.text(535, 268, "Section", size=19, weight="bold")
    s.box(460, 452, 150, 56, "Course", E, size=19, weight="bold")
    s.box(800, 240, 140, 56, "Instructor", E, size=19, weight="bold")
    s.box(800, 452, 140, 56, "Department", E, size=19, weight="bold")
    # relationships
    s.diamond(330, 268, 150, 80, "Enrolls", BLUE)
    s.diamond(535, 376, 170, 76, "HasSection", BLUE, double=True)
    s.diamond(705, 268, 140, 76, "Teaches", BLUE)
    s.diamond(870, 376, 140, 72, "WorksIn", BLUE)
    _rel_line(s, 200, 268, 255, 268, label="M", ly=-14)
    _rel_line(s, 405, 268, 455, 268, label="N", ly=-14)
    _rel_line(s, 535, 300, 535, 338, total=True, label="N", lx=16)
    _rel_line(s, 535, 414, 535, 452, label="1", lx=16)
    _rel_line(s, 615, 268, 635, 268, label="N", ly=-14)
    _rel_line(s, 775, 268, 800, 268, label="1", ly=-14)
    _rel_line(s, 870, 296, 870, 340, label="N", lx=16)
    _rel_line(s, 870, 412, 870, 452, label="1", lx=16)
    # attributes
    A = WHITE

    def attr(cx, cy, rx, label, ax, ay, **kw):
        s.line(cx, cy, ax, ay)
        s.ellipse(cx, cy, rx, 22, label, A, **kw)

    attr(80, 160, 58, "student_id", 110, 240, underline=True)
    attr(190, 160, 42, "name", 160, 240)
    attr(130, 372, 38, "gpa", 130, 296)
    attr(330, 168, 44, "grade", 330, 228)
    attr(470, 160, 52, "sec_no", 510, 236, dashed_underline=True)
    attr(600, 160, 44, "term", 565, 236)
    attr(410, 572, 60, "course_id", 500, 508, underline=True)
    attr(560, 572, 40, "title", 540, 508)
    attr(690, 540, 50, "credits", 610, 490)
    attr(830, 160, 54, "instr_id", 850, 240, underline=True)
    attr(940, 160, 40, "name", 905, 240)
    attr(840, 572, 52, "dept_id", 850, 508, underline=True)
    attr(950, 572, 40, "name", 915, 508)
    # legend
    s.rect(20, 440, 330, 150, GRAY, rx=8, sw=1)  # legend
    s.text(36, 460, "Legend", size=15, anchor="start", weight="bold")
    s.text(36, 486, "key", size=14, anchor="start", underline=True)
    s.text(110, 486, "underlined = key attribute", size=14,
           anchor="start", fill=MUTED)
    s.text(36, 510, "sec_no", size=14, anchor="start",
           dashed_underline=True)
    s.text(110, 510, "dashed = partial key (weak entity)", size=14,
           anchor="start", fill=MUTED)
    s.text(36, 534, "double box / diamond = weak entity and its", size=14,
           anchor="start", fill=MUTED)
    s.text(36, 552, "identifying relationship", size=14, anchor="start",
           fill=MUTED)
    s.line(36, 574, 90, 574)
    s.line(36, 580, 90, 580)
    s.text(100, 577, "double line = total participation", size=14,
           anchor="start", fill=MUTED)
    s.save(out, top=118)


def _crow(s, x, y, side, many, mandatory=True):
    """Crow's foot end marker at (x, y); side=-1 marker opens left."""
    d = side
    if many:
        s.line(x + d * 18, y, x, y - 12)
        s.line(x + d * 18, y, x, y + 12)
    else:
        s.line(x + d * 10, y - 12, x + d * 10, y + 12)
    if mandatory:
        s.line(x + d * 26, y - 12, x + d * 26, y + 12)
    else:
        s.circle(x + d * 32, y, 7, WHITE, sw=2)


def w02_cardinality(out):
    s = SVG(1000, 470, "Cardinality in Chen and crow's-foot notation",
            "One-to-one, one-to-many, many-to-many and optional versus "
            "mandatory participation shown in both notations.")
    s.text(270, 26, "Chen", size=19, weight="bold")
    s.text(760, 26, "Crow's foot", size=19, weight="bold")
    rows = [("1:1", "Department", "Chair", "1", "1", False, False),
            ("1:N", "Department", "Instructor", "1", "N", False, True),
            ("M:N", "Student", "Section", "M", "N", True, True)]
    for i, (lab, a, b, ca, cb, ma, mb) in enumerate(rows):
        y = 90 + i * 92
        s.text(26, y, lab, size=18, anchor="start", weight="bold",
               fill=BLUE[1])
        # chen
        s.box(80, y - 22, 120, 44, a, GOLD, size=15)
        s.diamond(270, y, 90, 50, "R", BLUE, size=15)
        s.box(340, y - 22, 120, 44, b, GOLD, size=15)
        s.line(200, y, 225, y)
        s.line(315, y, 340, y)
        s.text(212, y - 14, ca, size=15, weight="bold", fill=BLUE[1])
        s.text(328, y - 14, cb, size=15, weight="bold", fill=BLUE[1])
        # crow
        s.box(560, y - 22, 120, 44, a, GOLD, size=15)
        s.box(840, y - 22, 120, 44, b, GOLD, size=15)
        s.line(680, y, 840, y)
        _crow(s, 680, y, 1, ma)
        _crow(s, 840, y, -1, mb)
    y = 380
    s.text(26, y - 6, "opt.", size=18, anchor="start", weight="bold",
           fill=BLUE[1])
    s.text(26, y + 14, "vs", size=14, anchor="start", fill=MUTED)
    s.text(26, y + 32, "mand.", size=18, anchor="start", weight="bold",
           fill=BLUE[1])
    s.box(80, y - 22, 120, 44, "Course", GOLD, size=15)
    s.diamond(270, y, 90, 50, "R", BLUE, size=15)
    s.box(340, y - 22, 120, 44, "Section", GOLD, size=15)
    s.line(200, y, 225, y)
    _rel_line(s, 315, y, 340, y, total=True)
    s.text(270, y + 50, "double line: every Section has a Course",
           size=13, fill=MUTED)
    s.box(560, y - 22, 120, 44, "Course", GOLD, size=15)
    s.box(840, y - 22, 120, 44, "Section", GOLD, size=15)
    s.line(680, y, 840, y)
    _crow(s, 680, y, 1, False, mandatory=True)
    _crow(s, 840, y, -1, True, mandatory=False)
    s.text(760, y + 50, "|| exactly one Course; o< zero or more Sections",
           size=13, fill=MUTED)
    s.line(500, 50, 500, 450, color="#d1d5db", sw=1)
    s.save(out)


def w02_isa(out):
    s = SVG(860, 420, "ISA hierarchy",
            "Person is specialized into Student and Instructor through an "
            "ISA triangle; subclasses inherit person_id and name.")
    s.box(355, 110, 150, 56, "Person", GOLD, size=19, weight="bold")
    s.line(330, 52, 390, 110)
    s.ellipse(310, 40, 60, 22, "person_id", WHITE, underline=True)
    s.line(530, 52, 470, 110)
    s.ellipse(540, 40, 42, 22, "name", WHITE)
    s.polygon([(430, 196), (480, 260), (380, 260)], BLUE)
    s.text(430, 238, "ISA", size=16, weight="bold")
    s.line(430, 166, 430, 196)
    s.line(400, 260, 250, 320)
    s.line(460, 260, 610, 320)
    s.box(170, 320, 160, 56, "Student", GOLD, size=19, weight="bold")
    s.box(530, 320, 160, 56, "Instructor", GOLD, size=19, weight="bold")
    s.line(150, 400, 190, 376)
    s.ellipse(110, 398, 36, 18, "gpa", WHITE, size=14)
    s.line(250, 400, 250, 376)
    s.ellipse(260, 398, 34, 18, "year", WHITE, size=14)
    s.line(600, 400, 590, 376)
    s.ellipse(590, 398, 44, 18, "salary", WHITE, size=14)
    s.line(700, 400, 670, 376)
    s.ellipse(720, 398, 36, 18, "rank", WHITE, size=14)
    s.rect(620, 150, 220, 110, GRAY, rx=8, sw=1)
    s.text(636, 172, "Two design questions", size=15, anchor="start",
           weight="bold")
    s.text(636, 198, "Overlap: can a TA be both?", size=14,
           anchor="start", fill=INK)
    s.text(636, 222, "Covering: must every Person", size=14,
           anchor="start", fill=INK)
    s.text(636, 242, "be one or the other?", size=14, anchor="start",
           fill=INK)
    s.save(out)


# ------------------------------------------------------------------ W03
def _schema_table(s, x, y, name, cols, w=240, colors=BLUE, size=15):
    """cols: list of (name, tag) where tag in {'PK','FK','PK FK',''}"""
    h = 34 + 26 * len(cols)
    s.rect(x, y, w, h, WHITE, rx=6)
    s.rect(x, y, w, 34, colors, rx=6)
    s.rect(x, y + 20, w, 14, colors, rx=0, sw=0)
    s.line(x, y + 34, x + w, y + 34, color=colors[1], sw=1.5)
    s.text(x + w / 2, y + 17, name, size=size + 2, weight="bold",
           mono=True)
    for i, (c, tag) in enumerate(cols):
        cy = y + 34 + 26 * i + 13
        s.text(x + 14, cy, c, size=size, anchor="start", mono=True,
               underline="PK" in tag)
        if tag:
            s.text(x + w - 12, cy, tag, size=12, anchor="end",
                   fill=GOLD[1] if "FK" in tag else BLUE[1],
                   weight="bold")
    return h


def _row_y(y, i):
    return y + 34 + 26 * i + 13


def w03_er_to_relational(out):
    s = SVG(1000, 430, "Mapping an M:N relationship to tables",
            "Student and Section become tables; the Enrolls relationship "
            "becomes enrollment, whose key combines both foreign keys.")
    s.text(200, 30, "ER", size=19, weight="bold")
    s.box(10, 110, 120, 50, "Student", GOLD, size=17, weight="bold")
    s.diamond(215, 135, 110, 70, "Enrolls", BLUE, size=16)
    s.box(300, 110, 120, 50, "Section", GOLD, size=17, weight="bold")
    s.line(130, 135, 160, 135)
    s.line(270, 135, 300, 135)
    s.text(145, 120, "M", size=15, weight="bold", fill=BLUE[1])
    s.text(285, 120, "N", size=15, weight="bold", fill=BLUE[1])
    s.line(215, 100, 215, 78)
    s.ellipse(215, 60, 44, 20, "grade", WHITE, size=15)
    s.lines(30, 240, ["Rule: an M:N relationship becomes its own",
                      "table. Its key is the union of the",
                      "participants' keys; its attributes",
                      "(grade) become columns."], size=15, anchor="start",
            fill=INK, gap=22)
    s.arrow(430, 135, 474, 135, sw=3)
    s.text(720, 30, "Relational", size=19, weight="bold")
    _schema_table(s, 490, 60, "student",
                  [("student_id", "PK"), ("name", ""), ("gpa", "")],
                  w=210)
    _schema_table(s, 770, 60, "section",
                  [("section_id", "PK"), ("course_id", "FK"),
                   ("term", "")], w=210)
    _schema_table(s, 610, 250, "enrollment",
                  [("student_id", "PK FK"), ("section_id", "PK FK"),
                   ("grade", "")], w=230, colors=GREEN)
    s.path(f"M 610 {_row_y(250, 0)} L 470 {_row_y(250, 0)} "
           f"L 470 {_row_y(60, 0)} L 488 {_row_y(60, 0)}",
           color=GOLD[1], arrow=True)
    s.path(f"M 840 {_row_y(250, 1)} L 880 {_row_y(250, 1)} L 880 172",
           color=GOLD[1], arrow=True)
    s.text(720, 410, "PRIMARY KEY (student_id, section_id)", size=15,
           mono=True, fill=GREEN[1])
    s.save(out)


def w03_schema_diagram(out):
    s = SVG(1000, 610, "University database schema",
            "Seven tables with foreign keys: student, enrollment, section, "
            "department, instructor, course, prereq.")
    T = {}
    T["student"] = (30, 30, [("student_id", "PK"), ("name", ""),
                             ("major", "FK"), ("year", ""), ("gpa", "")])
    T["enrollment"] = (380, 30, [("student_id", "PK FK"),
                                 ("section_id", "PK FK"), ("grade", "")])
    T["section"] = (730, 30, [("section_id", "PK"), ("course_id", "FK"),
                              ("term", ""), ("instr_id", "FK"),
                              ("room", ""), ("capacity", "")])
    T["department"] = (30, 340, [("dept_id", "PK"), ("name", ""),
                                 ("building", "")])
    T["instructor"] = (380, 340, [("instr_id", "PK"), ("name", ""),
                                  ("dept_id", "FK"), ("salary", "")])
    T["course"] = (730, 340, [("course_id", "PK"), ("title", ""),
                              ("dept_id", "FK"), ("credits", "")])
    T["prereq"] = (730, 505, [("course_id", "PK FK"),
                              ("prereq_id", "PK FK")])
    for name, (x, y, cols) in T.items():
        c = GREEN if name in ("enrollment", "prereq") else BLUE
        _schema_table(s, x, y, name, cols, colors=c)
    G = GOLD[1]
    # enrollment.student_id -> student.student_id
    s.arrow(380, _row_y(30, 0), 272, _row_y(30, 0), color=G)
    # enrollment.section_id -> section.section_id
    s.path(f"M 620 {_row_y(30, 1)} L 680 {_row_y(30, 1)} "
           f"L 680 {_row_y(30, 0)} L 728 {_row_y(30, 0)}", color=G,
           arrow=True)
    # student.major -> department (top)
    s.arrow(150, 30 + 34 + 26 * 5, 150, 338, color=G)
    # section.course_id -> course.course_id (right margin)
    s.path(f"M 970 {_row_y(30, 1)} L 990 {_row_y(30, 1)} "
           f"L 990 {_row_y(340, 0)} L 972 {_row_y(340, 0)}", color=G,
           arrow=True)
    # section.instr_id -> instructor.instr_id
    s.path(f"M 730 {_row_y(30, 3)} L 700 {_row_y(30, 3)} "
           f"L 700 {_row_y(340, 0)} L 622 {_row_y(340, 0)}", color=G,
           arrow=True)
    # instructor.dept_id -> department.dept_id
    s.path(f"M 380 {_row_y(340, 2)} L 325 {_row_y(340, 2)} "
           f"L 325 {_row_y(340, 0)} L 272 {_row_y(340, 0)}", color=G,
           arrow=True)
    # course.dept_id -> department (bottom)
    dep_bottom = 340 + 34 + 26 * 3
    s.path(f"M 730 {_row_y(340, 2)} L 712 {_row_y(340, 2)} L 712 588 "
           f"L 150 588 L 150 {dep_bottom + 2}", color=G, arrow=True)
    # prereq -> course (two FKs)
    cb = 340 + 34 + 26 * 4
    s.arrow(800, 505, 800, cb + 2, color=G)
    s.arrow(900, 505, 900, cb + 2, color=G)
    s.text(380, 520, "arrows: foreign key → referenced primary key",
           size=15, anchor="start", fill=MUTED)
    s.text(380, 544, "green tables: keys built from foreign keys",
           size=15, anchor="start", fill=MUTED)
    s.save(out)


# ------------------------------------------------------------------ W04
def _grid(s, x, y, rows, cols, cw, rh, hl_rows=(), hl_cols=(),
          hl=BLUE, dim=False):
    for r in range(rows):
        for c in range(cols):
            on = (r in hl_rows) or (c in hl_cols)
            colors = hl if on else (("#f9fafb", "#d1d5db") if dim
                                    else WHITE)
            s.rect(x + c * cw, y + r * rh, cw, rh, colors, rx=0, sw=1)


def w04_operators(out):
    s = SVG(960, 330, "Selection, projection, and join",
            "Selection keeps rows, projection keeps columns, join pairs "
            "rows whose values match.")
    s.text(150, 30, "σ  selection", size=21, weight="bold")
    _grid(s, 50, 60, 6, 4, 50, 30, hl_rows=(1, 3, 4), dim=True)
    s.text(150, 260, "keeps rows that satisfy", size=15, fill=MUTED)
    s.text(150, 280, "a condition", size=15, fill=MUTED)
    s.text(470, 30, "π  projection", size=21, weight="bold")
    _grid(s, 370, 60, 6, 4, 50, 30, hl_cols=(0, 2), hl=GREEN, dim=True)
    s.text(470, 260, "keeps listed columns", size=15, fill=MUTED)
    s.text(470, 280, "(set semantics: duplicates removed)", size=15,
           fill=MUTED)
    s.text(790, 30, "⋈  join", size=21, weight="bold")
    left = [("1", "a"), ("2", "b"), ("3", "c")]
    right = [("a", "x"), ("c", "y"), ("c", "z"), ("d", "w")]
    s.table(680, 70, ["A", "B"], left, [40, 40], row_h=28, size=14)
    s.table(840, 70, ["B", "C"], right, [40, 40], row_h=28, size=14)
    for li, rj in [(0, 0), (2, 1), (2, 2)]:
        y1 = 70 + 28 * (li + 1) + 14
        y2 = 70 + 28 * (rj + 1) + 14
        s.line(760, y1, 840, y2, color=GOLD[1], sw=2)
    s.text(790, 238, "R ⋈ S pairs rows with", size=15, fill=MUTED)
    s.text(790, 258, "equal B: 3 result rows", size=15, fill=MUTED)
    s.text(790, 280, "(R × S would give 12)", size=15, fill=MUTED)
    s.save(out)


def _tree_node(s, x, y, label, colors=BLUE, w=None, size=17):
    w = w or max(70, len(label) * size * 0.55 + 24)
    s.box(x - w / 2, y - 20, w, 40, label, colors, size=size)
    return w


def w04_query_tree(out):
    s = SVG(960, 440, "Pushing selections down a query tree",
            "Left: selection applied after the join. Right: each selection "
            "applied to its own input first, so the join sees fewer rows.")
    s.text(230, 26, "As written", size=19, weight="bold")
    s.text(720, 26, "Selections pushed down", size=19, weight="bold")
    # left tree
    _tree_node(s, 230, 70, "π name")
    s.line(230, 90, 230, 130)
    _tree_node(s, 230, 150, "σ major='CS' ∧ grade='A'", w=280)
    s.line(230, 170, 230, 210)
    _tree_node(s, 230, 230, "⋈ student_id")
    s.line(200, 250, 130, 320)
    s.line(260, 250, 330, 320)
    _tree_node(s, 130, 340, "student", GOLD)
    _tree_node(s, 330, 340, "enrollment", GOLD)
    s.text(130, 380, "8 rows", size=14, fill=MUTED)
    s.text(330, 380, "16 rows", size=14, fill=MUTED)
    s.text(300, 192, "join builds 16 rows first", size=14, fill=RED[1],
           anchor="start")
    # right tree
    _tree_node(s, 720, 70, "π name")
    s.line(720, 90, 720, 130)
    _tree_node(s, 720, 150, "⋈ student_id")
    s.line(690, 170, 610, 220)
    s.line(750, 170, 830, 220)
    _tree_node(s, 610, 240, "σ major='CS'", GREEN)
    _tree_node(s, 830, 240, "σ grade='A'", GREEN)
    s.line(610, 260, 610, 320)
    s.line(830, 260, 830, 320)
    _tree_node(s, 610, 340, "student", GOLD)
    _tree_node(s, 830, 340, "enrollment", GOLD)
    s.text(610, 380, "8 → 4 rows", size=14, fill=MUTED)
    s.text(830, 380, "16 → 5 rows", size=14, fill=MUTED)
    s.text(480, 420, "Same answer. The optimizer applies this rewrite "
           "automatically (week 11).", size=15, fill=MUTED)
    s.line(480, 50, 480, 395, color="#d1d5db", sw=1)
    s.save(out)


# ------------------------------------------------------------------ W05
def w05_logical_order(out):
    s = SVG(980, 300, "Logical evaluation order of a SELECT",
            "SQL is written SELECT first but evaluated FROM, WHERE, "
            "GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY, LIMIT.")
    stages = [("FROM / JOIN", "2", BLUE), ("WHERE", "3", BLUE),
              ("GROUP BY", "4", GREEN), ("HAVING", "5", GREEN),
              ("SELECT", "1", GOLD), ("DISTINCT", "1", GOLD),
              ("ORDER BY", "6", PURPLE), ("LIMIT", "7", PURPLE)]
    s.text(20, 46, "written", size=15, anchor="start", fill=MUTED)
    s.text(20, 130, "evaluated", size=15, anchor="start", fill=MUTED)
    for i, (lbl, w, c) in enumerate(stages):
        x = 100 + i * 108
        s.circle(x + 44, 46, 15, GRAY, label=w, size=15)
        s.box(x, 104, 88, 52, lbl, c, size=14, weight="bold")
        s.text(x + 44, 182, str(i + 1), size=16, weight="bold",
               fill=BLUE[1])
        if i:
            s.arrow(x - 18, 130, x - 2, 130)
    notes = [(100, "build the rows: tables, joins"),
             (316, "filter rows, then groups"),
             (532, "compute output columns"),
             (748, "sort, then cut")]
    for x, n in notes:
        s.text(x + 98, 214, n, size=14, fill=MUTED)
    s.text(490, 262, "So a SELECT alias works in ORDER BY but not in WHERE, "
           "and aggregates are illegal in WHERE.", size=15, fill=INK)
    s.save(out)


def w05_outer_joins(out):
    s = SVG(1000, 400, "Inner, left, and full outer joins",
            "Joining instructor to section on instr_id: inner keeps matches; "
            "left outer adds Beard with NULL; full outer also adds section "
            "1010 with no instructor.")
    s.table(20, 60, ["instr_id", "name"],
            [("102", "Codd"), ("103", "Hopper"), ("402", "Beard")],
            [90, 90], title="instructor")
    s.table(20, 230, ["section_id", "instr_id"],
            [("1001", "103"), ("1003", "102"), ("1010", "NULL")],
            [100, 90], title="section")
    pad = GOLD
    s.table(290, 60, ["name", "section_id"],
            [("Codd", "1003"), ("Hopper", "1001")], [100, 110],
            title="INNER JOIN")
    s.table(520, 60, ["name", "section_id"],
            [("Codd", "1003"), ("Hopper", "1001"), ("Beard", "NULL")],
            [100, 110], title="LEFT JOIN", highlight={2: pad})
    s.table(750, 60, ["name", "section_id"],
            [("Codd", "1003"), ("Hopper", "1001"), ("Beard", "NULL"),
             ("NULL", "1010")], [100, 110], title="FULL JOIN",
            highlight={2: pad, 3: pad})
    s.rect(290, 300, 22, 22, pad, rx=3, sw=1.5)
    s.text(322, 311, "padded row: no match on the other side, "
           "missing columns are NULL", size=15, anchor="start", fill=INK)
    s.text(290, 350, "ON s.instr_id = i.instr_id", size=16, anchor="start",
           mono=True, fill=MUTED)
    s.text(290, 376, "NULL never equals anything, so section 1010 can only "
           "appear through an outer join.", size=15, anchor="start",
           fill=MUTED)
    s.save(out)


def w05_group_by(out):
    s = SVG(980, 400, "GROUP BY and aggregation",
            "Students are partitioned by major; each group collapses to one "
            "output row with COUNT and AVG.")
    cs, ma, ph, hi, nu = BLUE, GREEN, PURPLE, GOLD, GRAY
    rows = [("Ana", "CS", "3.60"), ("Ben", "CS", "3.10"),
            ("Dana", "CS", "2.70"), ("Fatima", "CS", "3.80"),
            ("Gus", "HIST", "2.90"), ("Chen", "MATH", "3.90"),
            ("Eli", "PHYS", "3.30"), ("Hana", "NULL", "NULL")]
    hl = {0: cs, 1: cs, 2: cs, 3: cs, 4: hi, 5: ma, 6: ph, 7: nu}
    s.table(30, 60, ["name", "major", "gpa"], rows, [90, 80, 70],
            row_h=32, highlight=hl, head_colors=GRAY,
            title="student (8 rows)")
    s.arrow(290, 200, 400, 200, sw=3,
            label="GROUP BY major", label_dy=-16, label_size=16)
    out_rows = [("CS", "4", "3.30"), ("HIST", "1", "2.90"),
                ("MATH", "1", "3.90"), ("PHYS", "1", "3.30"),
                ("NULL", "1", "NULL")]
    s.table(420, 92, ["major", "COUNT(*)", "AVG(gpa)"], out_rows,
            [90, 100, 100], row_h=32,
            highlight={0: cs, 1: hi, 2: ma, 3: ph, 4: nu},
            head_colors=GRAY, title="result (5 rows)")
    s.lines(740, 110, ["One output row per group.",
                       "",
                       "NULL majors form their",
                       "own group.",
                       "",
                       "AVG skips NULLs; an all-NULL",
                       "group averages to NULL.",
                       "",
                       "COUNT(gpa) would give 0",
                       "for that group."],
            size=15, anchor="start", fill=INK, gap=21)
    s.save(out)


# ------------------------------------------------------------------ W06
def w06_correlated(out):
    s = SVG(980, 380, "Evaluating a correlated subquery",
            "For each outer student row, the inner query recomputes the "
            "average GPA of that student's major; the row is kept when its "
            "GPA is higher.")
    s.text(20, 28, "SELECT s.name FROM student s WHERE s.gpa > "
           "(SELECT AVG(t.gpa) FROM student t WHERE t.major = s.major);",
           size=15, anchor="start", mono=True)
    rows = [("Ana", "CS", "3.60", "3.30", "keep"),
            ("Ben", "CS", "3.10", "3.30", "drop"),
            ("Chen", "MATH", "3.90", "3.90", "drop"),
            ("Dana", "CS", "2.70", "3.30", "drop"),
            ("Eli", "PHYS", "3.30", "3.30", "drop"),
            ("Fatima", "CS", "3.80", "3.30", "keep")]
    hl = {i: (GREEN if r[4] == "keep" else WHITE) for i, r in
          enumerate(rows)}
    s.table(20, 80, ["s.name", "s.major", "s.gpa"],
            [r[:3] for r in rows], [100, 100, 80], row_h=34,
            highlight=hl, head_colors=GRAY, title="outer row")
    s.table(560, 80, ["inner AVG", "s.gpa > avg?"],
            [(r[3], r[4]) for r in rows], [120, 140], row_h=34,
            highlight=hl, head_colors=BLUE, title="inner result")
    for i in range(len(rows)):
        y = 80 + 34 * (i + 1) + 17
        s.arrow(304, y, 556, y, color=BLUE[1], sw=1.5)
    s.text(430, 70, "s.major bound per row", size=14, fill=BLUE[1])
    s.lines(840, 140, ["Ties are not", "\"greater\": Chen",
                       "and Eli equal", "their own average."],
            size=14, anchor="start", fill=MUTED, gap=20)
    s.text(490, 350, "Conceptually one inner evaluation per outer row; "
           "optimizers usually rewrite this as a join with a grouped "
           "subquery.", size=14, fill=MUTED)
    s.save(out)


def w06_window(out):
    s = SVG(980, 380, "GROUP BY versus window functions",
            "GROUP BY collapses each major to one row; a window function "
            "keeps every row and adds a per-partition value such as rank.")
    s.text(170, 28, "GROUP BY major", size=19, weight="bold")
    s.text(170, 50, "rows collapse", size=15, fill=MUTED)
    s.table(40, 90, ["major", "MAX(gpa)"],
            [("CS", "3.80"), ("MATH", "3.90")], [120, 140], row_h=34,
            highlight={0: BLUE, 1: GREEN}, head_colors=GRAY)
    s.text(650, 28, "RANK() OVER (PARTITION BY major ORDER BY gpa DESC)",
           size=15, weight="bold", mono=True)
    s.text(650, 50, "every row survives, gains a column", size=15,
           fill=MUTED)
    rows = [("Fatima", "CS", "3.80", "1"), ("Ana", "CS", "3.60", "2"),
            ("Ben", "CS", "3.10", "3"), ("Dana", "CS", "2.70", "4"),
            ("Chen", "MATH", "3.90", "1")]
    s.table(400, 90, ["name", "major", "gpa", "rnk"], rows,
            [110, 90, 80, 70], row_h=34,
            highlight={0: BLUE, 1: BLUE, 2: BLUE, 3: BLUE, 4: GREEN},
            head_colors=GRAY)
    s.path("M 760 128 L 780 128 L 780 260 L 760 260", color=BLUE[1])
    s.text(790, 194, "partition CS", size=15, anchor="start",
           fill=BLUE[1], weight="bold")
    s.path("M 760 266 L 780 266 L 780 292 L 760 292", color=GREEN[1])
    s.text(790, 279, "partition MATH", size=15, anchor="start",
           fill=GREEN[1], weight="bold")
    s.text(490, 350, "Window functions run after WHERE and GROUP BY, "
           "before ORDER BY, so they cannot be filtered in WHERE.",
           size=14, fill=MUTED)
    s.line(330, 70, 330, 320, color="#d1d5db", sw=1)
    s.save(out)


# ------------------------------------------------------------------ W07
def w07_fd_diagram(out):
    s = SVG(980, 330, "Dependency diagram for grade_report",
            "Key (sid, cid) fully determines grade; sid alone determines "
            "sname and major (partial); cid determines title (partial); "
            "major determines bldg (transitive).")
    attrs = [("sid", BLUE), ("cid", BLUE), ("sname", WHITE),
             ("major", WHITE), ("bldg", WHITE), ("title", WHITE),
             ("grade", WHITE)]
    xs = {}
    for i, (a, c) in enumerate(attrs):
        x = 40 + i * 132
        s.box(x, 140, 112, 48, a, c, size=18, mono=True,
              weight="bold" if c == BLUE else "normal")
        xs[a] = x + 56
    s.text(490, 30, "grade_report(sid, cid, sname, major, bldg, title, "
           "grade)", size=17, mono=True)
    # full dependency (above)
    s.line(xs["sid"], 140, xs["sid"], 82, color=GREEN[1])
    s.line(xs["cid"], 140, xs["cid"], 82, color=GREEN[1])
    s.line(xs["sid"], 82, xs["grade"], 82, color=GREEN[1])
    s.arrow(xs["grade"], 82, xs["grade"], 138, color=GREEN[1])
    s.text(560, 68, "full: (sid, cid) → grade", size=15, fill=GREEN[1],
           weight="bold")
    # partial (below)
    y = 228
    s.line(xs["sid"], 188, xs["sid"], y, color=RED[1])
    s.line(xs["sid"], y, xs["major"], y, color=RED[1])
    s.arrow(xs["sname"], y, xs["sname"], 190, color=RED[1])
    s.arrow(xs["major"], y, xs["major"], 190, color=RED[1])
    s.text(xs["sid"] + 10, y + 18, "partial: sid → sname, major",
           size=15, fill=RED[1], anchor="start", weight="bold")
    y2 = 290
    s.line(xs["cid"], 188, xs["cid"], y2, color=RED[1])
    s.line(xs["cid"], y2, xs["title"], y2, color=RED[1])
    s.arrow(xs["title"], y2, xs["title"], 190, color=RED[1])
    s.text(xs["title"] + 14, y2 + 0, "partial: cid → title", size=15,
           fill=RED[1], anchor="start", weight="bold")
    # transitive
    s.path(f"M {xs['major'] + 20} 188 Q {xs['major'] + 66} 250 "
           f"{xs['bldg'] - 20} 190", color=GOLD[1], arrow=True)
    s.text(xs["bldg"] + 10, 258, "transitive: major → bldg", size=15,
           fill=GOLD[1], anchor="start", weight="bold")
    s.save(out)


def w07_normal_forms(out):
    s = SVG(900, 470, "Normal forms nest",
            "Every BCNF relation is in 3NF, every 3NF relation is in 2NF, "
            "and so on; each level adds a stricter rule.")
    levels = [("1NF", "atomic values; no repeating groups", GRAY),
              ("2NF", "no non-prime attribute depends on part of a key",
               BLUE),
              ("3NF", "every X → A: X is a superkey or A is prime",
               GREEN),
              ("BCNF", "every nontrivial X → A: X is a superkey", GOLD),
              ("4NF", "no nontrivial MVD unless X is a superkey", PURPLE)]
    for i, (name, rule, c) in enumerate(levels):
        x, y = 20 + i * 34, 20 + i * 78
        w, h = 860 - i * 68, 430 - i * 78
        s.rect(x, y, w, h, c, rx=14, opacity=0.85)
        s.text(x + 18, y + 30, name, size=21, anchor="start",
               weight="bold")
        s.text(x + 100, y + 30, rule, size=16, anchor="start")
    s.text(450, 428, "Design target for this course: BCNF, or 3NF when "
           "BCNF would lose a dependency", size=15, fill=INK,
           weight="bold")
    s.save(out)


def w07_bcnf_tree(out):
    s = SVG(980, 430, "BCNF decomposition of grade_report",
            "Split on sid → sname, major, bldg, then on major → bldg and "
            "cid → title, giving four BCNF relations.")

    def node(cx, y, label, colors, w):
        s.box(cx - w / 2, y, w, 46, label, colors, size=16, mono=True)

    node(490, 20, "R(sid, cid, sname, major, bldg, title, grade)", RED,
         520)
    s.line(400, 66, 245, 130)
    s.line(580, 66, 735, 130)
    s.text(250, 92, "split on sid → sname, major, bldg", size=14,
           fill=RED[1], anchor="end")
    s.text(730, 92, "R − (sid⁺ − sid)", size=14, fill=MUTED,
           anchor="start")
    node(245, 130, "R1(sid, sname, major, bldg)", RED, 330)
    node(735, 130, "R2(sid, cid, title, grade)", RED, 320)
    for (px, cx) in [(190, 130), (300, 360), (680, 620), (790, 850)]:
        s.line(px, 176, cx, 250)
    s.text(150, 214, "major → bldg", size=14, fill=RED[1],
           anchor="end")
    s.text(895, 214, "cid → title", size=14, fill=RED[1],
           anchor="start")
    node(130, 250, "(major, bldg)", GREEN, 200)
    node(360, 250, "(sid, sname, major)", GREEN, 240)
    node(620, 250, "(cid, title)", GREEN, 190)
    node(850, 250, "(sid, cid, grade)", GREEN, 220)
    s.lines(40, 340, ["Each split uses a violating FD X → Y: one piece "
                      "is X⁺, the other keeps X plus everything else.",
                      "Splitting on X keeps the join lossless because X "
                      "is a key of the X⁺ piece.",
                      "sid = student_id, cid = course_id, bldg = the "
                      "department's building"],
            size=15, anchor="start", fill=INK, gap=26)
    s.save(out)


ALL = {
    "w01-architecture.svg": w01_architecture,
    "w01-three-schema.svg": w01_three_schema,
    "w02-er-university.svg": w02_er_university,
    "w02-cardinality.svg": w02_cardinality,
    "w02-isa.svg": w02_isa,
    "w03-er-to-relational.svg": w03_er_to_relational,
    "w03-schema-diagram.svg": w03_schema_diagram,
    "w04-operators.svg": w04_operators,
    "w04-query-tree.svg": w04_query_tree,
    "w05-logical-order.svg": w05_logical_order,
    "w05-outer-joins.svg": w05_outer_joins,
    "w05-group-by.svg": w05_group_by,
    "w06-correlated.svg": w06_correlated,
    "w06-window.svg": w06_window,
    "w07-fd-diagram.svg": w07_fd_diagram,
    "w07-normal-forms.svg": w07_normal_forms,
    "w07-bcnf-tree.svg": w07_bcnf_tree,
}
