"""Diagrams for weeks 8-14 (internals, transactions, NoSQL)."""
import math
from svglib import (SVG, BLUE, GOLD, GREEN, RED, PURPLE, GRAY, WHITE, TEAL,
                    MUTED, INK, LINE)


# ------------------------------------------------------------------ W08
def w08_memory_hierarchy(out):
    s = SVG(960, 440, "Storage hierarchy",
            "From CPU cache to archival storage, each level is larger, "
            "cheaper per byte, and slower; the line between DRAM and SSD "
            "separates volatile from persistent storage.")
    levels = [("CPU cache", "~1 ns", "MBs", RED),
              ("DRAM (main memory)", "~100 ns", "GBs to TBs", GOLD),
              ("NVMe SSD", "~10–100 µs", "TBs", GREEN),
              ("Hard disk (HDD)", "~5–10 ms", "10s of TBs", BLUE),
              ("Archive: tape, cold cloud", "seconds to hours", "PBs",
               PURPLE)]
    cx = 360
    for i, (name, lat, cap, c) in enumerate(levels):
        y = 30 + i * 74
        w = 200 + i * 110
        s.box(cx - w / 2, y, w, 60, name, c, size=18, weight="bold")
        s.text(720, y + 22, lat, size=17, anchor="start", weight="bold")
        s.text(720, y + 44, cap, size=15, anchor="start", fill=MUTED)
    s.text(720, 14, "access latency / capacity", size=14, anchor="start",
           fill=MUTED)
    s.line(30, 172, 690, 172, color=RED[1], sw=2, dash="7 5")
    s.text(40, 160, "volatile", size=14, anchor="start", fill=RED[1],
           weight="bold")
    s.text(40, 186, "persistent", size=14, anchor="start", fill=RED[1],
           weight="bold")
    s.arrow(872, 40, 872, 380, color=MUTED)
    s.lines(882, 200, ["bigger,", "cheaper,", "slower"], size=14,
            anchor="start", fill=MUTED, gap=18)
    s.text(480, 418, "Figures are orders of magnitude. A DBMS is designed "
           "around the DRAM ↔ disk gap: about 10⁵× for HDD.", size=15,
           fill=INK)
    s.save(out)


def w08_disk(out):
    s = SVG(960, 400, "Hard disk geometry and access time",
            "A platter has concentric tracks divided into sectors; an arm "
            "moves the head. Access time is seek plus rotational delay "
            "plus transfer.")
    cx, cy = 190, 200
    for r, c in [(160, "#e5e7eb"), (130, "#f3f4f6"), (100, "#e5e7eb"),
                 (70, "#f3f4f6"), (40, "#e5e7eb")]:
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}" '
              f'stroke="#9ca3af" stroke-width="1.5"/>')
    a0, a1 = math.radians(-20), math.radians(20)
    r0, r1 = 100, 130

    def pt(r, a):
        return cx + r * math.cos(a), cy + r * math.sin(a)
    p = [pt(r1, a0), pt(r1, a1), pt(r0, a1), pt(r0, a0)]
    s.add(f'<path d="M {p[0][0]:.1f} {p[0][1]:.1f} A {r1} {r1} 0 0 1 '
          f'{p[1][0]:.1f} {p[1][1]:.1f} L {p[2][0]:.1f} {p[2][1]:.1f} '
          f'A {r0} {r0} 0 0 0 {p[3][0]:.1f} {p[3][1]:.1f} Z" '
          f'fill="{GOLD[0]}" stroke="{GOLD[1]}" stroke-width="2"/>')
    s.circle(cx, cy, 10, GRAY)
    # arm from pivot
    s.circle(400, 340, 14, GRAY)
    s.line(400, 340, 305, 215, color=LINE, sw=6)
    s.add('<rect x="296" y="200" width="18" height="12" fill="#374151" '
          'transform="rotate(-37 305 206)"/>')
    s.text(300, 382, "arm + head (seek)", size=14, fill=MUTED)
    s.text(cx, 18, "platter (top view)", size=15, fill=MUTED)
    s.text(cx + 152, 135, "sector", size=14, anchor="start",
           fill=GOLD[1], weight="bold")
    s.text(cx - 152, 60, "track", size=14, anchor="start", fill=MUTED)
    s.path(f"M {cx - 120} 66 Q {cx - 100} 90 {cx - 92} 108",
           color=MUTED, arrow=True, sw=1.5)
    # timing bar
    s.text(470, 60, "Random 8 KB page read, 7200 rpm disk",
           size=18, anchor="start", weight="bold")
    x0, scale = 470, 40
    parts = [("seek", 5.0, BLUE), ("rotation", 4.17, GREEN),
             ("xfer", 0.04, RED)]
    x = x0
    for name, ms, c in parts:
        w = max(ms * scale, 4)
        s.rect(x, 90, w, 44, c, rx=0)
        if w > 40:
            s.text(x + w / 2, 112, name, size=15, weight="bold")
        x += w
    s.text(x + 8, 112, "≈ 9.2 ms", size=17, anchor="start",
           weight="bold")
    rows = [("seek", "move the arm to the track", "avg ~4–9 ms"),
            ("rotational delay", "wait for the sector: ½ of 8.33 ms",
             "≈ 4.17 ms"),
            ("transfer", "read 8 KB at ~200 MB/s", "≈ 0.04 ms")]
    for i, (a, b, c) in enumerate(rows):
        y = 170 + i * 46
        s.text(470, y, a, size=16, anchor="start", weight="bold")
        s.text(470, y + 20, b, size=14, anchor="start", fill=MUTED)
        s.text(940, y + 10, c, size=16, anchor="end")
    s.rect(470, 316, 470, 62, GOLD, rx=8, sw=1.5)
    s.text(705, 336, "The next page on the same track costs only",
           size=15)
    s.text(705, 358, "transfer time: sequential I/O ≫ random I/O",
           size=15, weight="bold")
    s.save(out)


def _disk(s, x, y, w, h, label):
    s.rect(x, y + 8, w, h - 8, GRAY, rx=4)
    s.add(f'<ellipse cx="{x + w / 2}" cy="{y + 8}" rx="{w / 2}" ry="8" '
          f'fill="{GRAY[0]}" stroke="{GRAY[1]}" stroke-width="2"/>')
    s.text(x + w / 2, y + h + 16, label, size=13, fill=MUTED)


def _blocks(s, x, y, w, labels):
    for i, b in enumerate(labels):
        c = BLUE
        if b.startswith("P"):
            c = GOLD
        elif b.startswith("Q"):
            c = PURPLE
        elif b.endswith("'"):
            c = GREEN
        s.box(x + 8, y + 24 + i * 34, w - 16, 28, b, c, size=14, rx=3,
              sw=1.5)


def _raid(s, x, y, title, sub, disks, w=70, h=150):
    s.text(x, y, title, size=19, anchor="start", weight="bold")
    s.text(x, y + 22, sub, size=14, anchor="start", fill=MUTED)
    for i, blocks in enumerate(disks):
        dx = x + i * (w + 14)
        _disk(s, dx, y + 40, w, h, f"disk {i}")
        _blocks(s, dx, y + 40, w, blocks)


def w08_raid_a(out):
    s = SVG(980, 300, "RAID 0, RAID 1, and RAID 10",
            "RAID 0 stripes blocks across disks with no redundancy; RAID 1 "
            "mirrors; RAID 10 stripes across mirrored pairs.")
    _raid(s, 20, 28, "RAID 0", "striping · capacity N · survives 0",
          [["1", "4", "7"], ["2", "5", "8"], ["3", "6", "9"]])
    _raid(s, 300, 28, "RAID 1", "mirroring · capacity N/2",
          [["1", "2", "3"], ["1'", "2'", "3'"]])
    _raid(s, 520, 28, "RAID 10 (1+0)",
          "stripe over mirrored pairs · capacity N/2",
          [["1", "3", "5"], ["1'", "3'", "5'"], ["2", "4", "6"],
           ["2'", "4'", "6'"]])
    s.path("M 530 252 L 530 262 L 674 262 L 674 252", color=GREEN[1])
    s.path("M 698 252 L 698 262 L 842 262 L 842 252", color=GREEN[1])
    s.text(602, 280, "pair A", size=13, fill=GREEN[1])
    s.text(770, 280, "pair B", size=13, fill=GREEN[1])
    s.text(870, 140, "green = copy", size=13, anchor="start",
           fill=GREEN[1])
    s.save(out)


def w08_raid_b(out):
    s = SVG(980, 300, "RAID 5 and RAID 6",
            "RAID 5 stores one rotating parity block per stripe; RAID 6 "
            "stores two (P and Q) and survives two failed disks.")
    _raid(s, 20, 28, "RAID 5", "rotating parity · capacity N−1 · "
          "survives 1",
          [["1", "4", "7"], ["2", "5", "P₃"], ["3", "P₂", "8"],
           ["P₁", "6", "9"]])
    _raid(s, 430, 28, "RAID 6", "P + Q parity · capacity N−2 · "
          "survives 2",
          [["1", "4", "7"], ["2", "5", "P₃"], ["3", "P₂", "Q₃"],
           ["P₁", "Q₂", "8"], ["Q₁", "6", "9"]])
    s.text(20, 280, "P₁ = 1 ⊕ 2 ⊕ 3 (XOR). Lose any one disk: XOR the "
           "survivors to rebuild it. Small write = read old data + old "
           "parity, write both (4 I/Os).", size=14, anchor="start",
           fill=INK)
    s.save(out)


def w08_buffer_pool(out):
    s = SVG(980, 470, "Buffer pool",
            "Frames in RAM hold disk pages; a page table maps page ids to "
            "frames; each frame tracks a pin count and a dirty bit.")
    s.rect(250, 20, 710, 230, BLUE, rx=10)
    s.text(270, 42, "Buffer pool (RAM): 6 frames", size=18,
           anchor="start", weight="bold")
    frames = [("P3", "pin 1", ""), ("P5", "pin 0", "dirty"),
              ("P1", "pin 2", ""), ("P6", "pin 1", ""),
              ("P8", "pin 0", ""), ("P2", "pin 0", "dirty")]
    for i, (pg, pin, flag) in enumerate(frames):
        x = 270 + i * 112
        c = GOLD if flag == "dirty" else WHITE
        if i == 5:
            c = RED
        s.rect(x, 70, 100, 120, c, rx=6)
        s.text(x + 50, 88, f"frame {i}", size=13, fill=MUTED)
        s.text(x + 50, 120, pg, size=22, weight="bold", mono=True)
        s.text(x + 50, 150, pin, size=14)
        s.text(x + 50, 172, flag or "clean", size=14,
               fill=GOLD[1] if flag else MUTED)
    s.arrow(880, 30, 880, 66, color=RED[1])
    s.text(866, 40, "clock hand", size=13, fill=RED[1], anchor="end")
    # page table
    s.text(120, 42, "Page table", size=17, weight="bold")
    s.table(40, 60, ["page", "frame"],
            [("P1", "2"), ("P2", "5"), ("P3", "0"), ("P5", "1"),
             ("P6", "3"), ("P8", "4")], [80, 80], row_h=24, size=14)
    s.arrow(202, 120, 266, 120, color=MUTED, dash="4 3")
    # disk: pages are stored in no particular order
    s.rect(250, 300, 710, 70, GRAY, rx=10)
    s.text(270, 318, "Disk", size=16, anchor="start", weight="bold")
    order = ["P4", "P9", "P1", "P6", "P3", "P10", "P5", "P8", "P2", "P7"]
    for i, pg in enumerate(order):
        c = WHITE
        if pg == "P2":
            c = GOLD
        if pg == "P7":
            c = GREEN
        s.box(320 + i * 62, 326, 52, 34, pg, c, size=14, mono=True)
    s.arrow(840, 194, 840, 324, color=GOLD[1])
    s.arrow(904, 324, 904, 194, color=GREEN[1])
    s.text(828, 266, "① write P2 back", size=14, anchor="end",
           fill=GOLD[1], weight="bold")
    s.text(828, 286, "② read P7 in", size=14, anchor="end",
           fill=GREEN[1], weight="bold")
    s.lines(40, 250, ["get_page(P7):", "1. page table: miss",
                      "2. clock picks frame 5", "    (pin count 0)",
                      "3. P2 is dirty:", "    write it back",
                      "4. read P7 into frame 5", "5. update table, pin"],
            size=14, anchor="start", fill=INK, gap=20)
    s.text(600, 420, "Requestors pin while using a page and unpin when "
           "done; only unpinned frames may be evicted.", size=15,
           fill=INK)
    s.text(600, 446, "Replacement policy: LRU, clock, MRU (wins for "
           "repeated sequential scans).", size=15, fill=MUTED)
    s.save(out)


def w08_slotted_page(out):
    s = SVG(960, 330, "Slotted page layout",
            "Records grow from the start of the page, the slot directory "
            "grows from the end, and free space sits between them.")
    x0, y0, W, H = 40, 60, 880, 120
    s.rect(x0, y0, W, H, WHITE, rx=4)
    s.box(x0, y0, 120, H, "R1", GREEN, size=18, mono=True, rx=0)
    s.box(x0 + 120, y0, 90, H, "(free)", GRAY, size=14, rx=0, dash="5 4")
    s.box(x0 + 210, y0, 160, H, "R3", GREEN, size=18, mono=True, rx=0)
    s.box(x0 + 370, y0, 230, H, "free space", WHITE, size=16, rx=0,
          dash="5 4")
    slots = [("slot 3", "off 210"), ("slot 2", "empty"),
             ("slot 1", "off 0"), ("#slots 3", "free→370")]
    for i, (a, b) in enumerate(slots):
        x = x0 + 600 + i * 70
        c = GOLD if i < 3 else BLUE
        s.box(x, y0, 70, H, a, c, size=13, sub=b, sub_size=12, rx=0)
    s.path(f"M {x0 + 600 + 35} {y0 + H} Q {x0 + 450} {y0 + H + 70} "
           f"{x0 + 290} {y0 + H + 2}", color=GOLD[1], arrow=True)
    s.path(f"M {x0 + 740 + 35} {y0 + H} Q {x0 + 400} {y0 + H + 110} "
           f"{x0 + 60} {y0 + H + 2}", color=GOLD[1], arrow=True)
    s.text(x0 + 360, y0 - 20, "records grow →", size=15, fill=MUTED,
           anchor="end")
    s.text(x0 + 430, y0 - 20, "← slot directory grows", size=15,
           fill=MUTED, anchor="start")
    s.text(480, 300, "Record id = (page id, slot #). Records can move "
           "inside the page (compaction) without changing their rid.",
           size=15)
    s.save(out)


# ------------------------------------------------------------------ W09
def w09_clustered(out):
    s = SVG(980, 380, "Clustered versus unclustered index",
            "In a clustered index, data pages are stored in key order so a "
            "range scan touches few pages; in an unclustered index, "
            "matching entries point all over the file.")
    for side, (x0, title, order, c) in enumerate(
            [(30, "Clustered", [0, 0, 1, 1, 2, 2], GREEN),
             (520, "Unclustered", [2, 0, 3, 1, 3, 0], RED)]):
        s.text(x0 + 215, 20, title, size=20, weight="bold")
        s.text(x0 + 215, 44, "index leaf entries (sorted)", size=13,
               fill=MUTED)
        s.rect(x0, 56, 430, 46, BLUE, rx=6)
        keys = [12, 15, 21, 24, 30, 33]
        for i, k in enumerate(keys):
            s.box(x0 + 10 + i * 70, 62, 60, 34, f"{k}", WHITE, size=15,
                  mono=True, rx=3)
        npages = 3 if side == 0 else 4
        pw = 430 / npages - 12
        for p in range(npages):
            s.rect(x0 + p * (pw + 12), 230, pw, 90, GRAY, rx=6)
            s.text(x0 + p * (pw + 12) + pw / 2, 336, f"data page {p}",
                   size=13, fill=MUTED)
        for i, p in enumerate(order):
            sx = x0 + 40 + i * 70
            tx = x0 + p * (pw + 12) + 20 + (i % 2) * (pw - 40)
            s.arrow(sx, 98, tx, 244, color=c[1], sw=1.5)
            s.rect(tx - 14, 248, 28, 20, c, rx=3, sw=1)
    s.text(245, 366, "range 12–33 → 3 page reads", size=15,
           weight="bold", fill=GREEN[1])
    s.text(735, 366, "range 12–33 → up to 6 page reads", size=15,
           weight="bold", fill=RED[1])
    s.save(out)


def _bnode(s, x, y, keys, slots=3, cw=36, colors=WHITE, hl=None):
    w = slots * cw
    s.rect(x, y, w, 34, colors, rx=4)
    for i in range(slots):
        if i:
            s.line(x + i * cw, y, x + i * cw, y + 34, color="#9ca3af",
                   sw=1)
        if i < len(keys):
            fill = GOLD[1] if hl == keys[i] else INK
            s.text(x + i * cw + cw / 2, y + 17, keys[i], size=15,
                   mono=True, fill=fill,
                   weight="bold" if hl == keys[i] else "normal")
    return w


def w09_bplus_tree(out):
    s = SVG(980, 330, "B+ tree",
            "Root holds 30; internal nodes hold 10, 20 and 40, 50; six "
            "linked leaves hold all keys. The path to key 22 is "
            "highlighted.")
    G = GOLD[1]
    _bnode(s, 436, 20, ["30"], slots=3, colors=GOLD)
    _bnode(s, 196, 110, ["10", "20"], slots=3, colors=GOLD)
    _bnode(s, 676, 110, ["40", "50"], slots=3)
    leaves = [["3", "5", "8"], ["10", "14", "17"], ["20", "22", "27"],
              ["30", "33"], ["40", "44", "47"], ["50", "55", "60"]]
    xs = [20 + i * 160 for i in range(6)]
    for i, (x, k) in enumerate(zip(xs, leaves)):
        _bnode(s, x, 220, k, colors=GOLD if i == 2 else WHITE,
               hl="22" if i == 2 else None)
        if i < 5:
            s.arrow(x + 108, 237, xs[i + 1] - 2, 237, color=MUTED,
                    sw=1.5)
    s.line(454, 54, 250, 110, color=G, sw=3)
    s.line(490, 54, 730, 110)
    for j, (px, leaf) in enumerate([(200, 0), (232, 1), (268, 2)]):
        s.line(px, 144, xs[leaf] + 54, 220, color=G if leaf == 2 else LINE,
               sw=3 if leaf == 2 else 2)
    for j, (px, leaf) in enumerate([(680, 3), (712, 4), (748, 5)]):
        s.line(px, 144, xs[leaf] + 54, 220)
    s.text(20, 62, "search(22):", size=15, fill=G, anchor="start",
           weight="bold")
    s.text(20, 84, "30 > 22 → left; 20 ≤ 22 → 3rd child", size=15,
           fill=G, anchor="start")
    s.text(490, 290, "Leaves are linked, so a range scan finds the first "
           "key, then walks right.", size=15)
    s.text(490, 314, "Every root-to-leaf path has the same length "
           "(here 3 levels).", size=15, fill=MUTED)
    s.save(out)


def w09_bplus_split(out):
    s = SVG(980, 360, "B+ tree leaf split",
            "Inserting 25 into the full leaf 20, 22, 24, 27 splits it into "
            "20, 22 and 24, 25, 27, and copies 24 up into the parent.")
    s.text(230, 24, "Before: insert 25", size=19, weight="bold")
    _bnode(s, 140, 50, ["10", "20", "30"], slots=4, cw=44)
    _bnode(s, 80, 160, ["20", "22", "24", "27"], slots=4, cw=44,
           colors=RED)
    s.line(250, 84, 168, 160)
    s.text(168, 220, "leaf full (max 4 keys)", size=14, fill=RED[1])
    s.arrow(430, 150, 500, 150, sw=3)
    s.text(740, 24, "After", size=19, weight="bold")
    w = _bnode(s, 620, 50, ["10", "20", "24", "30"], slots=4, cw=44,
               hl="24")
    _bnode(s, 540, 160, ["20", "22"], slots=4, cw=44, colors=GREEN)
    _bnode(s, 760, 160, ["24", "25", "27"], slots=4, cw=44,
           colors=GREEN, hl="25")
    s.line(730, 84, 628, 160)
    s.line(772, 84, 848, 160)
    s.arrow(718, 196, 758, 196, color=MUTED, sw=1.5)
    s.path("M 782 160 Q 760 120 774 88", color=GOLD[1], arrow=True,
           dash="5 4")
    s.text(820, 122, "copy up 24", size=14, fill=GOLD[1], anchor="start",
           weight="bold")
    s.lines(40, 270, ["Leaf split: the middle key is copied up, so it "
                      "still appears in a leaf.",
                      "Internal split: the middle key is pushed up and "
                      "leaves the node.",
                      "If the root splits, the tree grows one level: "
                      "B+ trees grow at the root."],
            size=15, anchor="start", fill=INK, gap=26)
    s.save(out)


def w09_extendible(out):
    s = SVG(980, 440, "Extendible hashing",
            "A directory of four entries (global depth 2) points to three "
            "buckets; the bucket for low bit 0 has local depth 1 and is "
            "shared by entries 00 and 10.")
    s.text(110, 26, "directory", size=17, weight="bold")
    s.text(110, 48, "global depth 2", size=14, fill=MUTED)
    entries = ["00", "01", "10", "11"]
    for i, e in enumerate(entries):
        s.box(60, 70 + i * 50, 100, 44, e, BLUE, size=17, mono=True, rx=2)
    buckets = [("A", 1, ["4", "32", "10", "6"], 70),
               ("B", 2, ["1", "5", "21", "13"], 160),
               ("C", 2, ["7", "19", "15", ""], 250)]
    by = {}
    for name, ld, keys, y in buckets:
        s.text(420, y - 6, f"bucket {name}", size=15, anchor="start",
               weight="bold")
        s.text(500, y - 6, f"local depth {ld}", size=13, anchor="start",
               fill=MUTED)
        for j, k in enumerate(keys):
            s.box(420 + j * 56, y + 4, 56, 44, k, GREEN if k else WHITE,
                  size=16, mono=True, rx=0)
        by[name] = y + 26
    targets = {"00": "A", "01": "B", "10": "A", "11": "C"}
    for i, e in enumerate(entries):
        ey = 92 + i * 50
        s.arrow(162, ey, 416, by[targets[e]], color=LINE, sw=1.5)
    s.lines(670, 92, ["h(k) = k;", "use the last", "global-depth bits",
                      "", "6 = 110 → entry 10", "13 = 1101 → entry 01"],
            size=15, anchor="start", fill=INK, gap=21)
    s.rect(40, 330, 900, 84, GOLD, rx=8, sw=1.5)
    s.text(60, 352, "Insert 9 = 1001 → entry 01 → bucket B is full.",
           size=15, anchor="start", weight="bold")
    s.text(60, 376, "B's local depth equals the global depth, so the "
           "directory doubles to 8 entries and B splits on 3 bits.",
           size=15, anchor="start")
    s.text(60, 398, "Inserting into full bucket A would split A alone "
           "(local depth 1 < 2), with no doubling.", size=15,
           anchor="start", fill=MUTED)
    s.save(out)


# ------------------------------------------------------------------ W10
def w10_external_sort(out):
    s = SVG(1000, 430, "Two-way external merge sort with B = 3",
            "Pass 0 sorts groups of 3 pages into 3 runs; pass 1 merges two "
            "runs; pass 2 merges the rest into one sorted run.")
    rows = [
        ("input", [["44,10", "33,12", "55,31"], ["18,22", "27,24", "3,1"],
                   ["7,9", "60,2", "35,5"]], GRAY),
        ("pass 0", [["10,12", "31,33", "44,55"], ["1,3", "18,22", "24,27"],
                    ["2,5", "7,9", "35,60"]], BLUE),
        ("pass 1", [["1,3", "10,12", "18,22", "24,27", "31,33", "44,55"],
                    ["2,5", "7,9", "35,60"]], GREEN),
        ("pass 2", [["1,2", "3,5", "7,9", "10,12", "18,22", "24,27",
                     "31,33", "35,44", "55,60"]], GOLD)]
    for r, (label, runs, c) in enumerate(rows):
        y = 40 + r * 92
        s.text(20, y + 18, label, size=16, anchor="start", weight="bold")
        x = 110
        for run in runs:
            rw = len(run) * 96 - 6
            if label != "input":
                s.rect(x - 6, y - 6, rw + 12, 48, c, rx=8, sw=1.5,
                       opacity=0.6)
            for pg in run:
                s.box(x, y, 90, 36, pg, WHITE, size=14, mono=True, rx=3,
                      sw=1.5)
                x += 96
            x += 0
        if r < 3:
            s.arrow(560, y + 46, 560, y + 82, color=MUTED, sw=1.5)
    s.text(600, 112, "read 3 pages, sort in memory, write a run",
           size=13, anchor="start", fill=MUTED)
    s.text(600, 204, "merge 2 runs (B−1 inputs, 1 output buffer)",
           size=13, anchor="start", fill=MUTED)
    s.text(500, 410, "N = 9 pages: passes = 1 + ⌈log₂ ⌈9/3⌉⌉ = 3;  "
           "cost = 2N × passes = 54 page I/Os", size=16, weight="bold")
    s.save(out)


def w10_bnlj(out):
    s = SVG(980, 360, "Block nested loops join",
            "Memory holds B−2 pages of the outer relation, one input page "
            "of the inner relation, and one output page.")
    s.rect(290, 30, 400, 190, BLUE, rx=10)
    s.text(490, 52, "Memory: B buffer pages", size=17, weight="bold")
    for i in range(4):
        s.box(310 + i * 66, 74, 58, 60, f"R", GOLD, size=16, rx=3)
    s.text(442, 150, "block of B−2 outer pages", size=13, fill=MUTED)
    s.text(442, 168, "(hash table on join key)", size=13, fill=MUTED)
    s.box(590, 74, 76, 60, "S", GREEN, size=16, rx=3, sub="input",
          sub_size=12)
    s.box(590, 146, 76, 60, "out", PURPLE, size=16, rx=3)
    s.rect(20, 40, 160, 210, GRAY, rx=8)
    s.text(100, 60, "R (outer)", size=16, weight="bold")
    for i in range(5):
        s.rect(40, 76 + i * 32, 120, 26, GOLD if i < 2 else WHITE, rx=3,
               sw=1)
    s.arrow(182, 104, 306, 104, color=GOLD[1], label="load block",
            label_dy=-12)
    s.rect(800, 40, 160, 210, GRAY, rx=8)
    s.text(880, 60, "S (inner)", size=16, weight="bold")
    for i in range(5):
        s.rect(820, 76 + i * 32, 120, 26, GREEN if i == 1 else WHITE, rx=3,
               sw=1)
    s.arrow(798, 104, 668, 104, color=GREEN[1])
    s.text(745, 124, "scan S", size=15, fill=MUTED)
    s.text(745, 142, "per block", size=15, fill=MUTED)
    s.arrow(628, 208, 628, 268, color=PURPLE[1], label="results",
            label_dx=36, label_dy=0)
    s.text(490, 296, "Cost = M + ⌈M / (B−2)⌉ × N", size=19, weight="bold",
           mono=True)
    s.text(490, 326, "M = pages of R, N = pages of S. Put the smaller "
           "relation on the outside.", size=15, fill=MUTED)
    s.save(out)


def w10_hash_join(out):
    s = SVG(980, 400, "Grace hash join",
            "Phase 1 hashes R and S into matching partitions with h1. "
            "Phase 2 builds an in-memory table on each R partition with h2 "
            "and probes it with the matching S partition.")
    s.text(250, 24, "Phase 1: partition (h1)", size=18, weight="bold")
    s.text(760, 24, "Phase 2: build and probe (h2)", size=18,
           weight="bold")
    s.box(20, 60, 90, 120, "R", GOLD, size=20, weight="bold")
    s.box(20, 220, 90, 120, "S", GREEN, size=20, weight="bold")
    s.arrow(112, 120, 180, 120, label="h1", label_dy=-12)
    s.arrow(112, 280, 180, 280, label="h1", label_dy=-12)
    for i in range(3):
        s.box(190 + i * 100, 90, 84, 60, f"R{i + 1}", GOLD, size=16)
        s.box(190 + i * 100, 250, 84, 60, f"S{i + 1}", GREEN, size=16)
    s.text(335, 190, "same h1 ⇒ Rᵢ only joins Sᵢ", size=15,
           fill=BLUE[1], weight="bold")
    s.line(500, 40, 500, 360, color="#d1d5db", sw=1)
    s.rect(560, 60, 300, 140, BLUE, rx=10)
    s.text(710, 80, "memory", size=15, fill=MUTED)
    s.box(590, 100, 240, 80, "hash table on R2", GOLD, size=16,
          sub="built with h2 ≠ h1", sub_size=13)
    s.box(520, 250, 84, 60, "R2", GOLD, size=16)
    s.box(660, 250, 84, 60, "S2", GREEN, size=16)
    s.arrow(562, 248, 640, 184, color=GOLD[1])
    s.text(586, 212, "build", size=15, anchor="end", fill=MUTED)
    s.arrow(702, 248, 702, 184, color=GREEN[1], label="probe",
            label_dx=34, label_dy=0)
    s.arrow(862, 140, 940, 140, color=PURPLE[1], label="out",
            label_dy=-12)
    s.text(490, 382, "Cost ≈ 3(M + N): read and write both in phase 1, "
           "read both again in phase 2. Needs B > √M.", size=16,
           weight="bold")
    s.save(out)


def w10_iterator(out):
    s = SVG(820, 360, "Iterator model",
            "Each operator implements open, next, close; the root pulls "
            "tuples from its children one at a time.")
    def node(x, y, label, c=BLUE):
        s.box(x - 90, y - 24, 180, 48, label, c, size=17, mono=True)
    node(300, 40, "Project")
    node(300, 140, "HashJoin")
    node(160, 250, "SeqScan(R)", GOLD)
    node(440, 250, "IndexScan(S)", GREEN)
    s.line(300, 64, 300, 116)
    s.line(260, 164, 190, 226)
    s.line(340, 164, 410, 226)
    s.path("M 340 116 Q 370 90 340 64", color=RED[1], arrow=True,
           dash="4 3")
    s.text(385, 90, "next()", size=14, fill=RED[1], anchor="start")
    s.path("M 210 226 Q 200 190 250 164", color=RED[1], arrow=True,
           dash="4 3")
    s.text(150, 194, "next()", size=14, fill=RED[1], anchor="start")
    s.lines(580, 70, ["open()  set up state,", "        open children",
                      "next()  return one tuple", "        or EOF",
                      "close() release state"], size=15, anchor="start",
            mono=True, gap=24)
    s.text(410, 330, "Pipelining: tuples flow up without being written "
           "to disk. Sort and hash build are blocking.", size=15,
           fill=MUTED)
    s.save(out)


# ------------------------------------------------------------------ W11
def w11_optimizer(out):
    s = SVG(980, 300, "Query optimizer pipeline",
            "SQL is parsed, rewritten, and turned into candidate plans; a "
            "cost model using catalog statistics picks the cheapest plan "
            "for the executor.")
    stages = [("SQL text", GRAY), ("Parser", BLUE), ("Rewriter", BLUE),
              ("Plan enumerator", GOLD), ("Executor", GREEN)]
    xs = [20, 200, 380, 560, 820]
    ws = [140, 140, 140, 200, 140]
    subs = ["", "parse tree", "views, subqueries", "join orders, methods",
            "runs best plan"]
    for (lbl, c), x, w, sub in zip(stages, xs, ws, subs):
        s.box(x, 60, w, 70, lbl, c, size=17, weight="bold",
              sub=sub or None, sub_size=13)
    for a, b in [(160, 200), (340, 380), (520, 560), (760, 820)]:
        s.arrow(a + 2, 95, b - 2, 95)
    s.box(560, 190, 200, 70, "Cost model", PURPLE, size=17,
          weight="bold", sub="I/O + CPU estimates", sub_size=13)
    s.arrow(640, 132, 640, 188, both=True)
    s.box(820, 190, 140, 70, "Catalog", GRAY, size=17, weight="bold",
          sub="row counts, histograms", sub_size=12)
    s.arrow(818, 225, 762, 225)
    s.text(700, 28, "cheapest plan", size=14, fill=MUTED)
    s.text(270, 230, "Optimizer goal: avoid the worst plans, not find "
           "the perfect one.", size=15, fill=INK)
    s.save(out)


def w11_plan_shapes(out):
    s = SVG(900, 340, "Left-deep versus bushy join trees",
            "A left-deep tree joins one base table at a time; a bushy tree "
            "joins intermediate results to each other.")

    def j(x, y):
        s.circle(x, y, 20, BLUE, label="⋈", size=18)

    def t(x, y, lbl):
        s.box(x - 26, y - 18, 52, 36, lbl, GOLD, size=17, weight="bold")
    s.text(220, 24, "Left-deep", size=19, weight="bold")
    j(300, 70); j(240, 140); j(180, 210)
    t(120, 280, "A"); t(240, 280, "B"); t(300, 210, "C"); t(360, 140, "D")
    for a, b in [((300, 70), (240, 140)), ((300, 70), (360, 122)),
                 ((240, 140), (180, 210)), ((240, 140), (300, 192)),
                 ((180, 210), (120, 262)), ((180, 210), (240, 262))]:
        s.line(*a, *b)
    s.text(220, 324, "((A ⋈ B) ⋈ C) ⋈ D", size=16, mono=True)
    s.text(680, 24, "Bushy", size=19, weight="bold")
    j(680, 70); j(580, 160); j(780, 160)
    t(530, 250, "A"); t(630, 250, "B"); t(730, 250, "C"); t(830, 250, "D")
    for a, b in [((680, 70), (580, 160)), ((680, 70), (780, 160)),
                 ((580, 160), (530, 232)), ((580, 160), (630, 232)),
                 ((780, 160), (730, 232)), ((780, 160), (830, 232))]:
        s.line(*a, *b)
    s.text(680, 324, "(A ⋈ B) ⋈ (C ⋈ D)", size=16, mono=True)
    s.line(450, 40, 450, 300, color="#d1d5db", sw=1)
    s.save(out)


# ------------------------------------------------------------------ W12
def w12_precedence(out):
    s = SVG(980, 330, "A non-serializable schedule",
            "T1 writes A before T2 reads it, and T2 writes B before T1 "
            "reads it, so the precedence graph has a cycle.")
    ops = [("T1", "R(A)"), ("T1", "W(A)"), ("T2", "R(A)"), ("T2", "W(A)"),
           ("T2", "R(B)"), ("T2", "W(B)"), ("T1", "R(B)"), ("T1", "W(B)")]
    s.text(40, 70, "T1", size=18, weight="bold")
    s.text(40, 130, "T2", size=18, weight="bold")
    for i, (t, op) in enumerate(ops):
        x = 80 + i * 74
        s.text(x + 32, 30, f"t{i + 1}", size=13, fill=MUTED)
        y = 50 if t == "T1" else 110
        hot = (i == 1) or (i == 2) or (i == 5) or (i == 6)
        s.box(x, y, 64, 40, op, RED if hot else WHITE, size=15, mono=True,
              rx=4)
    s.arrow(80 + 74 + 32, 92, 80 + 148 + 32, 108, color=RED[1])
    s.arrow(80 + 5 * 74 + 32, 108, 80 + 6 * 74 + 32, 92, color=RED[1])
    s.text(360, 186, "conflicting pairs (same item, ≥ one write, "
           "different transactions)", size=14, fill=RED[1])
    s.circle(760, 120, 34, BLUE, label="T1", size=18)
    s.circle(900, 120, 34, BLUE, label="T2", size=18)
    s.path("M 790 102 Q 830 70 870 102", color=LINE, arrow=True)
    s.path("M 870 138 Q 830 170 790 138", color=LINE, arrow=True)
    s.text(830, 62, "A", size=16, weight="bold")
    s.text(830, 180, "B", size=16, weight="bold")
    s.lines(40, 240, ["Edge Ti → Tj when an action of Ti conflicts with "
                      "a later action of Tj.",
                      "Cycle T1 → T2 → T1: no serial order explains this "
                      "schedule, so it is not conflict serializable."],
            size=15, anchor="start", fill=INK, gap=26)
    s.save(out)


def w12_2pl(out):
    s = SVG(980, 330, "Two-phase locking",
            "Under 2PL a transaction acquires locks, reaches a lock point, "
            "then only releases; strict 2PL holds all locks until commit.")

    def axes(x, y, title):
        s.text(x + 190, y - 14, title, size=18, weight="bold")
        s.arrow(x, y + 200, x + 400, y + 200)
        s.arrow(x, y + 200, x, y)
        s.text(x - 10, y + 100, "# locks", size=13, anchor="end",
               fill=MUTED)
        s.text(x + 390, y + 220, "time", size=13, anchor="end",
               fill=MUTED)
    axes(60, 50, "2PL")
    s.path("M 60 250 L 100 250 L 100 210 L 150 210 L 150 160 L 200 160 "
           "L 200 110 L 240 110 L 240 160 L 290 160 L 290 210 L 340 210 "
           "L 340 250 L 400 250", color=BLUE[1], sw=3)
    s.line(240, 90, 240, 250, color=GOLD[1], dash="5 4")
    s.text(240, 80, "lock point", size=14, fill=GOLD[1])
    s.text(150, 274, "growing", size=14, fill=MUTED)
    s.text(300, 274, "shrinking", size=14, fill=MUTED)
    axes(540, 50, "Strict 2PL")
    s.path("M 540 250 L 580 250 L 580 210 L 630 210 L 630 160 L 680 160 "
           "L 680 110 L 840 110 L 840 250 L 900 250", color=GREEN[1], sw=3)
    s.line(840, 90, 840, 250, color=GOLD[1], dash="5 4")
    s.text(840, 80, "commit", size=14, fill=GOLD[1])
    s.text(490, 312, "Both guarantee conflict serializability. Strict 2PL "
           "also prevents cascading aborts.", size=15, fill=INK)
    s.save(out)


def w12_aries(out):
    s = SVG(980, 380, "ARIES recovery phases",
            "After a crash, analysis scans forward from the last "
            "checkpoint, redo repeats history from the oldest dirty page, "
            "and undo rolls back losers backward.")
    recs = [("10", "T1 upd P5", WHITE), ("20", "T2 upd P3", WHITE),
            ("30", "checkpoint", GOLD), ("40", "T1 commit", GREEN),
            ("50", "T3 upd P1", WHITE), ("60", "T2 upd P5", WHITE),
            ("70", "T3 upd P3", WHITE)]
    for i, (lsn, lbl, c) in enumerate(recs):
        x = 30 + i * 118
        s.box(x, 40, 108, 56, lbl, c, size=14, sub=f"LSN {lsn}",
              sub_size=12)
    s.text(30 + 7 * 118 + 30, 68, "CRASH", size=18, weight="bold",
           fill=RED[1])
    s.text(30, 20, "log (oldest → newest)", size=14, anchor="start",
           fill=MUTED)

    def phase(y, x1, x2, label, c, note):
        s.arrow(x1, y, x2, y, color=c, sw=3)
        s.text(min(x1, x2), y - 16, label, size=16, anchor="start",
               weight="bold", fill=c)
        s.text(min(x1, x2), y + 20, note, size=13, anchor="start",
               fill=MUTED)
    phase(150, 30 + 2 * 118 + 54, 880, "1. Analysis", BLUE[1],
          "from checkpoint: rebuild transaction table and dirty page table")
    phase(225, 30 + 54, 880, "2. Redo", GREEN[1],
          "from smallest recLSN (10): reapply updates, even for losers")
    phase(300, 880, 30 + 1 * 118 + 54, "3. Undo", RED[1],
          "backward: roll back losers T2 and T3, writing CLRs")
    s.text(490, 360, "Winners: T1 (committed). Losers: T2, T3 (active at "
           "the crash).", size=15, fill=INK)
    s.save(out)


# ------------------------------------------------------------------ W13
def w13_models(out):
    s = SVG(980, 470, "Four NoSQL data models",
            "Key-value maps keys to opaque values; document stores hold "
            "nested JSON; wide-column stores group sparse columns by row "
            "key; graph stores hold nodes and edges.")
    panels = [(10, 10, "Key-value", "Redis, DynamoDB", BLUE),
              (500, 10, "Document", "MongoDB, Couchbase", GREEN),
              (10, 240, "Wide-column", "Cassandra, HBase", GOLD),
              (500, 240, "Graph", "Neo4j, Neptune", PURPLE)]
    for x, y, t, ex, c in panels:
        s.rect(x, y, 470, 220, (c[0], c[1]), rx=10, opacity=0.5)
        s.text(x + 16, y + 24, t, size=19, anchor="start", weight="bold")
        s.text(x + 454, y + 24, ex, size=13, anchor="end", fill=MUTED)
    for i, (k, v) in enumerate([("session:8f2a", "<opaque blob>"),
                                ("cart:1042", "<opaque blob>"),
                                ("rate:10.0.0.7", "17")]):
        y = 60 + i * 50
        s.box(30, y, 170, 38, k, WHITE, size=14, mono=True, rx=3)
        s.arrow(202, y + 19, 248, y + 19)
        s.box(250, y, 200, 38, v, GRAY, size=14, mono=True, rx=3)
    s.text(245, 222, "get / put / delete by key only", size=13,
           fill=MUTED)
    doc = ['{ "_id": 1, "name": "Ana Lopez",',
           '  "major": "CS",',
           '  "enrolled": [',
           '    { "course": "COP4710", "term": "2026FA" },',
           '    { "course": "COP4600", "term": "2026FA" } ] }']
    s.rect(520, 50, 430, 140, WHITE, rx=4, sw=1.5)
    s.lines(534, 70, doc, size=13, anchor="start", mono=True, gap=24)
    s.text(735, 214, "query inside documents; schema per document",
           size=13, fill=MUTED)
    s.text(30, 290, "row key", size=13, anchor="start", fill=MUTED)
    rows = [("student#1", ["name:Ana", "major:CS", "gpa:3.6"]),
            ("student#8", ["name:Hana"]),
            ("student#3", ["name:Chen", "major:MATH", "minor:CS",
                           "gpa:3.9"])]
    for i, (rk, cols) in enumerate(rows):
        y = 300 + i * 44
        s.box(30, y, 110, 36, rk, WHITE, size=13, mono=True, rx=3)
        for j, cc in enumerate(cols):
            s.box(146 + j * 80, y, 76, 36, cc, GOLD, size=11, mono=True,
                  rx=3, sw=1)
    s.text(245, 448, "sparse columns; rows sorted by key", size=13,
           fill=MUTED)
    nodes = {"Ana": (580, 310), "COP4710": (800, 310),
             "Codd": (680, 400), "COP3503C": (900, 400)}
    hw, hh = 48, 20

    def clip(x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        t = min(hw / abs(dx) if dx else 9, hh / abs(dy) if dy else 9)
        return x1 + dx * t, y1 + dy * t
    for a, b, lbl, ldx, ldy in [("Ana", "COP4710", "ENROLLED", 0, -14),
                                ("Codd", "COP4710", "TEACHES", -50, -6),
                                ("COP4710", "COP3503C", "REQUIRES", 54,
                                 -6)]:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        sx, sy = clip(x1, y1, x2, y2)
        ex, ey = clip(x2, y2, x1, y1)
        s.arrow(round(sx, 1), round(sy, 1), round(ex, 1), round(ey, 1),
                color=PURPLE[1])
        s.text((x1 + x2) / 2 + ldx, (y1 + y2) / 2 + ldy, lbl, size=12,
               fill=PURPLE[1], weight="bold")
    for n, (x, y) in nodes.items():
        s.box(x - 46, y - 18, 92, 36, n, WHITE, size=13, rx=18)
    s.text(735, 448, "traversals: friends of friends, prerequisites",
           size=13, fill=MUTED)
    s.save(out)


def w13_rel_vs_doc(out):
    s = SVG(980, 380, "Normalized tables versus an embedded document",
            "The relational design spreads one student's schedule across "
            "three tables; the document design embeds it in one record.")
    s.text(230, 24, "Relational (normalized)", size=18, weight="bold")
    s.table(20, 60, ["student_id", "name"], [("1", "Ana Lopez")],
            [110, 120], row_h=28, size=13, title="student")
    s.table(20, 160, ["student_id", "section_id"],
            [("1", "1003"), ("1", "1004")], [110, 110], row_h=28, size=13,
            title="enrollment")
    s.table(270, 160, ["section_id", "course_id"],
            [("1003", "COP4710"), ("1004", "COP4600")], [100, 100],
            row_h=28, size=13, title="section")
    s.text(230, 290, "3 tables, 2 joins to show a schedule", size=14,
           fill=MUTED)
    s.text(230, 312, "one copy of each fact", size=14, fill=MUTED)
    s.line(480, 40, 480, 330, color="#d1d5db", sw=1)
    s.text(730, 24, "Document (embedded)", size=18, weight="bold")
    doc = ['{',
           '  "_id": 1,',
           '  "name": "Ana Lopez",',
           '  "schedule": [',
           '    { "section": 1003,',
           '      "course": "COP4710" },',
           '    { "section": 1004,',
           '      "course": "COP4600" }',
           '  ]',
           '}']
    s.rect(510, 50, 440, 250, WHITE, rx=4, sw=1.5)
    s.lines(530, 70, doc, size=14, anchor="start", mono=True, gap=23)
    s.text(730, 320, "1 read for a schedule; course data copied into "
           "each student", size=14, fill=MUTED)
    s.text(490, 362, "Design from the queries: embed what is read "
           "together, reference what is shared and updated.", size=15,
           weight="bold")
    s.save(out)


def w13_sharding(out):
    s = SVG(980, 400, "Sharding and replication",
            "A router sends each request to the shard that owns the key "
            "range; each shard is a replica set with one primary and two "
            "secondaries.")
    s.box(390, 20, 200, 56, "Router", GRAY, size=18, weight="bold",
          sub="routes by shard key", sub_size=13)
    shards = [("Shard 1", "student_id 1–999"),
              ("Shard 2", "1000–1999"), ("Shard 3", "2000+")]
    for i, (name, rng) in enumerate(shards):
        x = 30 + i * 320
        s.arrow(490, 78, x + 140, 128, color=MUTED)
        s.rect(x, 130, 290, 200, BLUE, rx=10)
        s.text(x + 16, 152, name, size=17, anchor="start", weight="bold")
        s.text(x + 274, 152, rng, size=13, anchor="end", fill=MUTED)
        s.box(x + 85, 172, 120, 46, "primary", GOLD, size=15,
              weight="bold")
        s.box(x + 15, 262, 120, 46, "secondary", WHITE, size=14)
        s.box(x + 155, 262, 120, 46, "secondary", WHITE, size=14)
        s.arrow(x + 125, 220, x + 85, 260, color=GOLD[1])
        s.arrow(x + 165, 220, x + 205, 260, color=GOLD[1])
    s.text(490, 352, "Sharding spreads data and load across machines. "
           "Replication keeps copies for failover and read scaling.",
           size=15)
    s.text(490, 376, "Writes go to the primary; secondaries apply its "
           "log, usually asynchronously.", size=15, fill=MUTED)
    s.save(out)


# ------------------------------------------------------------------ W14
def w14_course_map(out):
    s = SVG(980, 400, "COP 4710 course map",
            "The course moved from design and SQL, through DBMS internals, "
            "to transactions and NoSQL, with project milestones along "
            "the way.")
    lanes = [("Design and SQL", BLUE,
              [("1", "Why a DBMS"), ("2", "ER design"),
               ("3", "Relational model"), ("4", "Rel. algebra"),
               ("5–6", "SQL"), ("7", "Normalization")]),
             ("Internals", GREEN,
              [("8", "Storage, RAID"), ("9", "Indexes"),
               ("10", "Evaluation"), ("11", "Optimization"),
               ("12", "Transactions")]),
             ("Beyond relational", GOLD,
              [("13", "NoSQL"), ("14", "Projects, review")])]
    for r, (name, c, items) in enumerate(lanes):
        y = 40 + r * 112
        s.rect(20, y, 940, 92, c, rx=10, opacity=0.6)
        s.text(36, y + 18, name, size=16, anchor="start", weight="bold")
        for i, (wk, lbl) in enumerate(items):
            x = 40 + i * 152
            s.box(x, y + 32, 138, 48, lbl, WHITE, size=15,
                  sub=f"week {wk}", sub_size=12)
            if i:
                s.arrow(x - 13, y + 56, x - 1, y + 56, sw=1.5)
    for idx, lane, m in [(2, 0, "M1"), (5, 0, "M2"), (1, 1, "M3"),
                         (3, 1, "M4"), (1, 2, "M5")]:
        x = 40 + idx * 152 + 132
        y = 40 + lane * 112 + 22
        s.circle(x + 4, y, 14, RED, label=m, size=12)
    s.text(490, 386, "Red badges: term project milestones M1–M5",
           size=14, fill=MUTED)
    s.save(out)


ALL = {
    "w08-memory-hierarchy.svg": w08_memory_hierarchy,
    "w08-disk.svg": w08_disk,
    "w08-raid-0-1-10.svg": w08_raid_a,
    "w08-raid-5-6.svg": w08_raid_b,
    "w08-buffer-pool.svg": w08_buffer_pool,
    "w08-slotted-page.svg": w08_slotted_page,
    "w09-clustered.svg": w09_clustered,
    "w09-bplus-tree.svg": w09_bplus_tree,
    "w09-bplus-split.svg": w09_bplus_split,
    "w09-extendible-hashing.svg": w09_extendible,
    "w10-external-sort.svg": w10_external_sort,
    "w10-bnlj.svg": w10_bnlj,
    "w10-hash-join.svg": w10_hash_join,
    "w10-iterator.svg": w10_iterator,
    "w11-optimizer.svg": w11_optimizer,
    "w11-plan-shapes.svg": w11_plan_shapes,
    "w12-precedence-graph.svg": w12_precedence,
    "w12-2pl.svg": w12_2pl,
    "w12-aries.svg": w12_aries,
    "w13-data-models.svg": w13_models,
    "w13-relational-vs-document.svg": w13_rel_vs_doc,
    "w13-sharding.svg": w13_sharding,
    "w14-course-map.svg": w14_course_map,
}
