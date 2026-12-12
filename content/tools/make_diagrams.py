"""Regenerate every SVG in ../svg.  Run:  python tools/make_diagrams.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import diagrams_a  # noqa: E402

try:
    import diagrams_b  # noqa: E402
    PARTS = [diagrams_a, diagrams_b]
except ImportError:
    PARTS = [diagrams_a]

OUT = os.path.join(HERE, "..", "svg")
os.makedirs(OUT, exist_ok=True)
for mod in PARTS:
    for name, fn in mod.ALL.items():
        fn(os.path.join(OUT, name))
        print("wrote", name)
