"""Method diagrams of the thesis (the conceptual framework, the methodology overview, Figures 3.2-3.4;
the sequence-of-experiments timeline was deleted, rulebook D23) in the MU-IEEE-Paper print system.

    python3 figures/src/diagrams.py [preview_dir]   # writes figures/src/*.svg and figures/diag_*.pdf

Needs only the standard library and rsvg-convert (Homebrew librsvg). Units are points: the drawing
width 418 pt is the thesis text width (147.5 mm), so sizes print as drawn. The system
(docs/design/MU-IEEE-Paper.md in the workspace; Claude design system "MU-IEEE-Paper"):
Arial labels 8-9 pt, 1 pt borders, no shadows, palette below, and every role coded twice
(colour and line style) so the figures read in black and white:
  reference window  Mahidol Blue, dashed border, blue tint
  current window    ICT Green, solid fill, white text
  alarm             Amber, dotted border, amber tint
  neutral process   #595959 solid border, white
"""
import os
import random
import subprocess
import sys

SRC = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.dirname(SRC)
FONT = "Arial, Helvetica, sans-serif"
GREEN, BLUE, AMBER, NEUT, TEXT = "#006C6C", "#0035AD", "#D55E00", "#595959", "#1A1A1A"
GTINT, BTINT, ATINT, LIGHT = "#E6F0F0", "#E6EBF7", "#FBEADF", "#BFBFBF"
W = 418
B = 1.0  # border width, pt


def sub(base, s, fs, color=None, italic=True):
    c = f' fill="{color}"' if color else ""
    st = ' font-style="italic"' if italic else ""
    return (f'<tspan{st}{c}>{base}</tspan>'
            f'<tspan font-size="{fs * 0.72:.1f}" baseline-shift="-{fs * 0.22:.1f}" font-style="normal"{c}>{s}</tspan>')


def Wr(fs, color=None):
    return sub("W", "ref", fs, color)


def Wc(fs, color=None):
    return sub("W", "cur", fs, color)


class Drawing:
    def __init__(self, h, w=W):
        self.w, self.h, self.e = w, h, []

    def rect(self, x, y, w, h, fill="white", stroke=NEUT, r=2, sw=B, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.e.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}"{s}{d}/>')

    # the three roles
    def ref(self, x, y, w, h):
        self.rect(x, y, w, h, BTINT, BLUE, dash="3,1.6")

    def cur(self, x, y, w, h):
        self.rect(x, y, w, h, GREEN, None)

    def alarm(self, x, y, w, h):
        self.rect(x, y, w, h, ATINT, AMBER, sw=1.3, dash="0.1,2.2")
        self.e[-1] = self.e[-1].replace("/>", ' stroke-linecap="round"/>')

    def circle(self, x, y, r, fill, stroke=None, sw=B):
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.e.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}"{s}/>')

    def text(self, x, y, s, fs=8, anchor="start", weight="normal", fill=TEXT, style="normal"):
        self.e.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FONT}" font-size="{fs}" text-anchor="{anchor}" '
                      f'font-weight="{weight}" font-style="{style}" fill="{fill}">{s}</text>')

    def lines(self, x, y, rows, fs=8, lead=1.25, **kw):
        for i, s in enumerate(rows):
            self.text(x, y + i * fs * lead, s, fs, **kw)

    def line(self, pts, color=NEUT, sw=B, dash=None, head=True):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#h{color[1:]})"' if head else ""
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.e.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}"{d}{m} '
                      f'stroke-linejoin="miter"/>')

    def save(self, name):
        heads = "".join(
            f'<marker id="h{c[1:]}" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="5" markerHeight="5" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0.8 L10,5 L0,9.2 z" fill="{c}"/></marker>'
            for c in (TEXT, NEUT, BLUE, GREEN, AMBER))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}pt" height="{self.h}pt" '
               f'viewBox="0 0 {self.w} {self.h}"><defs>{heads}</defs>'
               f'<rect width="{self.w}" height="{self.h}" fill="white"/>' + "\n".join(self.e) + "</svg>\n")
        path = os.path.join(SRC, name + ".svg")
        with open(path, "w") as f:
            f.write(svg)
        raw_pdf = os.path.join(FIG, f"diag_{name}.raw.pdf")
        out_pdf = os.path.join(FIG, f"diag_{name}.pdf")
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", raw_pdf, path], check=True)
        subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-dNoOutputFonts",
                        f"-sOutputFile={out_pdf}", raw_pdf], check=True)
        os.remove(raw_pdf)
        if len(sys.argv) > 1:
            subprocess.run(["rsvg-convert", "-z", "3", "-o", os.path.join(sys.argv[1], f"diag_{name}.png"), path],
                           check=True)


# ---------------------------------------------------------------- Figure 3.1
def overview():
    # EADD only: the stream enters the two windows, then three steps run in order, each in a box of the same
    # size with its number on top (student, 29 Nov); the details of one check are in Figure 3.3
    d = Drawing(140)
    d.text(0, 82, "Stream", 9, weight="bold")
    for k in range(10):
        d.line([(2 + k * 3.4, 90), (2 + k * 3.4, 98)], NEUT, 0.8, head=False)
    d.text(0, 111, "Features " + sub("x", "t", 8), 8, fill=NEUT)
    d.line([(38, 94), (46, 94), (46, 63), (53.5, 63)], NEUT)
    d.line([(46, 94), (46, 109), (53.5, 109)], NEUT)
    d.ref(54, 46, 88, 34)
    d.text(60, 60, "Reference " + Wr(9, BLUE), 9, weight="bold", fill=BLUE)
    d.text(60, 72, "Reservoir, 500", 8)
    d.cur(54, 92, 88, 34)
    d.text(60, 106, "Current " + Wc(9, "white"), 9, weight="bold", fill="white")
    d.text(60, 118, "200 Newest", 8, fill="white")
    d.line([(142, 63), (148, 63), (148, 86), (155.5, 86)], BLUE)
    d.line([(142, 109), (148, 109), (148, 86)], GREEN, head=False)
    bw, by, bh = 66, 50, 72
    steps = [(156, "Step 1", ["C2ST", "LightGBM", "AUC"], "white", NEUT, TEXT),
             (252, "Step 2", ["ASPT", "History Null", "Test"], "white", NEUT, TEXT),
             (348, "Step 3", ["Alarm", "TreeSHAP Ranks", "Reset"], ATINT, AMBER, AMBER)]
    for x, title, rows, fill, stroke, tcol in steps:
        d.rect(x, by, bw, bh, fill, stroke, sw=1.2)
        d.rect(x, by, bw, 16, "#F2F2F2" if stroke == NEUT else "#F6D9C6", None, r=2)
        d.text(x + bw / 2, by + 11.5, title, 8.5, "middle", "bold", tcol if stroke == AMBER else TEXT)
        d.text(x + bw / 2, by + 32, rows[0], 9, "middle", "bold", tcol)
        d.text(x + bw / 2, by + 45, rows[1], 8, "middle")
        d.text(x + bw / 2, by + 57, rows[2], 8, "middle")
    d.line([(222, 94), (251.5, 94)], NEUT)
    d.text(237, 78, "AUC", 8, "middle"); d.text(237, 88, "≥ 0.7", 8, "middle")
    d.line([(318, 94), (347.5, 94)], NEUT)
    d.text(333, 78, "Test", 8, "middle"); d.text(333, 88, "Rejects", 8, "middle")
    # after an alarm the current window starts the new reference
    d.line([(381, 50), (381, 30), (98, 30), (98, 45.5)], AMBER, dash="3,2")
    d.text(240, 26, "New Reference", 8, "middle", fill=AMBER)
    d.save("overview")


def header(d, x, title, bw):
    """Column header shared by the overview and the conceptual framework."""
    d.rect(x + 0.5, 0.5, bw - 1, 21, "#F2F2F2", NEUT, r=3)
    d.text(x + bw / 2, 14.5, title, 9, "middle", "bold")


# ---------------------------------------------------------------- Figure 3.2
def diamond(d, cx, cy, hw, hh, label):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    # decisions stand out from the steps: grey fill, darker outline, bold question (student, 29 Nov)
    d.e.append(f'<polygon points="{pts}" fill="#EFEFEF" stroke="{TEXT}" stroke-width="1.3"/>')
    d.text(cx, cy + 3, label, 8.5, "middle", "bold")


# ---------------------------------------------------------------- Figure 3.3
def reference():
    d = Drawing(146)
    X = lambda s: 78 + s * 0.0552  # samples since the last alarm -> pt (5,800 samples)
    dr, t, end = 4000, 5000, 5800
    d.rect(X(dr), 4, X(t) - X(dr), 118, "#F2F2F2", None, r=0)
    top, bot = 10, 34
    d.e.append(f'<polygon points="{X(dr)},{bot} {X(t)},{top} {X(end)},{top} {X(end)},{bot}" fill="{LIGHT}"/>')
    d.line([(X(0), bot), (X(dr), bot), (X(t), top), (X(end), top)], TEXT, 1.2, head=False)
    d.text(X(0) - 3, bot + 3, "0", 8, "end", fill=NEUT)
    d.text(X(0) - 3, top + 3, "1", 8, "end", fill=NEUT)
    d.text(X(0) + 2, bot - 5, "New Concept Share", 8, fill=NEUT)
    for name, det, y in (("Sliding", "(D3)", 64), ("Reservoir", "(EADD)", 102)):
        d.text(70, y - 3, name, 9, "end", "bold")
        d.text(70, y + 8, det, 8, "end", fill=NEUT)
        d.line([(X(0), y + 6), (X(end), y + 6)], LIGHT, 0.8, head=False)
        d.cur(X(t - 200), y - 6, X(t) - X(t - 200), 12)
        d.text(X(t) + 3, y + 1, Wc(8.5, GREEN), 8.5)
    y = 64
    d.ref(X(t - 700), y - 6, X(t - 200) - X(t - 700), 12)
    d.text(X(t - 450), y - 10, Wr(8.5, BLUE), 8.5, "middle")
    y = 102
    r = random.Random(7)
    for k in range(64):
        s = r.random() * (t - 200)
        d.rect(X(s), y - 6 + r.random() * 8, 1.4, 3.6, BLUE, None, r=0)
    d.text(X(1800), y - 10, Wr(8.5, BLUE), 8.5, "middle")
    for s in (dr, t):
        d.line([(X(s), 4), (X(s), 128.5)], TEXT, 0.8, "2,1.6", head=False)
    d.line([(X(0), 132), (X(end) + 8, 132)], TEXT)
    for s, lab in ((0, "Last Alarm"), (dr, "p"), (t, "t")):
        d.line([(X(s), 129), (X(s), 135)], TEXT, head=False)
        d.text(X(s), 144, lab, 8, "middle", style="italic" if len(lab) == 1 else "normal", fill=NEUT)
    d.text(X(end) + 8, 144, "Time", 8, "end", fill=NEUT)
    d.save("reference")


# ---------------------------------------------------------------- Figure 3.4
def history_null():
    d = Drawing(214)
    hx0, hx1, cw = 14, 316, 44
    d.text(hx0, 11, "History since the Last Alarm", 8, fill=NEUT)
    d.rect(hx0, 16, hx1 - hx0, 14, "white", NEUT, r=0)
    d.cur(hx1, 16, cw, 14)
    d.text(hx1 + cw / 2, 25.5, Wc(9, "white"), 9, "middle")
    # one continuous staircase of overlapping earlier windows, all ending before W_cur
    n = 10
    for k in range(n):
        d.rect(hx0 + (hx1 - cw - hx0) * k / (n - 1), 35 + 4.2 * k, cw, 3.4, NEUT, None, r=0)
    d.line([(hx1, 14), (hx1, 80)], TEXT, 0.8, "2,1.6", head=False)
    V = '<tspan font-style="italic">V</tspan>'
    d.text(hx0, 86, "Earlier Windows " + V, 8, fill=NEUT)
    by, bh = 96, 34
    d.rect(hx0, by, 150, bh)
    d.text(hx0 + 75, by + 14, V + " vs " + Wr(9) + " without " + V, 9, "middle", "bold")
    d.text(hx0 + 75, by + 26, "Null AUC", 8, "middle")
    d.rect(258, by, 146, bh)
    d.text(331, by + 14, Wc(9) + " vs " + Wr(9), 9, "middle", "bold")
    d.text(331, by + 26, "Observed AUC", 8, "middle")
    d.ref(186, by + 7, 50, 20)
    d.text(211, by + 20.5, Wr(9, BLUE), 9, "middle")
    d.line([(186, by + 17), (hx0 + 150.5, by + 17)], BLUE)
    d.line([(236, by + 17), (257.5, by + 17)], BLUE)
    d.line([(hx0 + 120, 80), (hx0 + 120, by - 0.5)], NEUT)
    d.line([(hx1 + cw / 2, 30), (hx1 + cw / 2, by - 0.5)], GREEN)
    base, hx = 198, 120
    hs = [4, 10, 19, 28, 33, 29, 21, 13, 7, 3, 1]
    for k, h in enumerate(hs):
        d.rect(hx + k * 9, base - h, 8, h, LIGHT, NEUT, r=0, sw=0.5)
    d.line([(hx - 6, base), (hx + 122, base)], TEXT, head=False)
    d.line([(hx + 112, base), (hx + 112, base - 38)], GREEN, 1.8, head=False)
    d.text(hx + 48, base + 11, "Null AUCs", 8, "middle", fill=NEUT)
    d.text(hx + 116, base - 30, "Observed", 8, fill=GREEN)
    d.line([(hx0 + 75, by + bh), (hx0 + 75, 184), (hx - 4.5, 184)], NEUT)
    d.line([(331, by + bh), (331, 146), (hx + 112, 146), (hx + 112, base - 39.5)], GREEN)
    d.save("history_null")


# ---------------------------------------------------------------- Figure 1.1
def roadmap():
    # one row per problem -> EADD component -> expected effect (no hypothesis labels, rulebook C5). Rows 1, 2
    # and 4 are limitations of D3; row 3 is the cost of the permutation test that EADD adds (D3 has none)
    rows = [("Sliding Reference " + Wr(8.5), "Reservoir Reference", "Higher Recall, Shorter Delay"),
            ("Fixed AUC Threshold", "History Null", "Fewer False Alarms"),
            ("Cost of Statistical Testing", "ASPT", "Fewer Permutations"),
            ("Drifting Features Unknown", "TreeSHAP Ranking", "Drifting Features Ranked")]
    cws = [150, 112, 124]
    gap = (W - sum(cws)) / 2
    xs = [0, cws[0] + gap, cws[0] + cws[1] + 2 * gap]
    for_header = ["Design Problem or Trade-off", "Component of EADD", "Expected Effect"]
    rh, top = 24, 30
    d = Drawing(top + 4 * rh + 2)
    for x, t, cw in zip(xs, for_header, cws):
        header(d, x, t, cw)
    for i, (lim, comp, eff) in enumerate(rows):
        y = top + i * rh
        d.rect(xs[0] + 0.5, y, cws[0] - 1, 18, "#F2F2F2", NEUT)
        d.text(xs[0] + cws[0] / 2, y + 12.3, lim, 8.5, "middle")
        d.rect(xs[1] + 0.5, y, cws[1] - 1, 18, GTINT, GREEN)
        d.text(xs[1] + cws[1] / 2, y + 12.3, comp, 8.5, "middle", "bold", GREEN)
        d.rect(xs[2] + 0.5, y, cws[2] - 1, 18, "white", NEUT)
        d.text(xs[2] + cws[2] / 2, y + 12.3, eff, 8.5, "middle")
        for x in (xs[1], xs[2]):
            d.line([(x - gap + 1, y + 9), (x - 1, y + 9)], NEUT)
    d.save("roadmap")


I = lambda s: f'<tspan font-style="italic">{s}</tspan>'


def box(d, x, y, w, h, title, rows=(), fill="white", stroke=NEUT, tfill=TEXT, rfill=TEXT, dash=None, fs=8.5):
    """Box with a bold centred title and centred detail rows."""
    d.rect(x, y, w, h, fill, stroke, dash=dash)
    n = 1 + len(rows)
    y0 = y + h / 2 - (n - 1) * 5.6 + 3
    d.text(x + w / 2, y0, title, fs, "middle", "bold", tfill)
    for i, r in enumerate(rows):
        d.text(x + w / 2, y0 + 11.2 * (i + 1), r, 8, "middle", fill=rfill)


# ---------------------------------------------------------------- data preparation (Section 3.7)
def glyph(d, x, y, kind, w=36, h=14):
    """Small sketch of the mean of one feature over time."""
    rnd = random.Random(7)
    n = 36
    if kind == "step":
        ys = [0.75 if i < 12 else (0.45 if i < 24 else 0.15) for i in range(n)]
    elif kind == "flat":
        ys = [0.5 + rnd.uniform(-0.08, 0.08) for _ in range(n)]
    elif kind == "ar":
        v, ys = 0.0, []
        for _ in range(n):
            v = 0.8 * v + rnd.gauss(0, 0.12)
            ys.append(0.5 + v)
    elif kind == "insects":
        ys = [0.7 - 0.012 * i if i < 18 else 0.2 + 0.01 * (i - 18) for i in range(n)]
    else:
        ys = [0.5 + 0.25 * ((i * 37) % 11 - 5) / 5 for i in range(n)]
    pts = [(x + w * i / (n - 1), y + h * min(max(v, 0), 1)) for i, v in enumerate(ys)]
    d.line(pts, TEXT, 0.9, head=False)


def data_prep():
    # no stream counts and no stage columns: Table tab:streams gives both (each fact shown once)
    bands = [("Drift at Known Points", [
                ("Gaussian Generator", "Shifted 3 of 10 Features", "step", "Synthetic Drift", "drift"),
                ("Six Real Datasets", "Shuffled and Shifted", "step", "Injected Drift", "drift"),
                ("INSECTS Sensor Data", "Recorded Order", "insects", "Annotated Drift", "drift")]),
             ("No Drift", [
                ("Generator, Real, AR(1)", "Shuffled or Generated, No Shift", "flat", "General No Drift", "none"),
                ("AR(1) Simulator", I("ρ") + " from 0.80 to 0.97", "ar", "Autocorrelated", "none")]),
             ("Drift Unknown", [
                ("Nine Real Streams", "Recorded Order", "unknown", "Unannotated", "unknown")])]
    xs, ws = [0, 128, 310], [112, 166, 108]
    rh, bh = 26, 20
    d = Drawing(10)
    y = 11
    for x, w, t in zip(xs, ws, ["Source", "Preparation", "Stream Group"]):
        d.text(x + w / 2, y, t, 8.5, "middle", "bold")
    d.line([(0, y + 5), (W, y + 5)], NEUT, 0.6, head=False)
    y += 12
    for band, rows in bands:
        d.text(0, y + 8, band, 8, weight="bold", fill=NEUT)
        y += 13
        for src, prep, g, grp, kind in rows:
            box(d, xs[0] + 0.5, y, ws[0] - 1, bh, src, fs=8.5)
            d.rect(xs[1] + 0.5, y, ws[1] - 1, bh)
            glyph(d, xs[1] + 5, y + 3, g, 28, 14)
            d.text(xs[1] + 39, y + 13, prep, 8.5)
            if kind == "drift":
                d.rect(xs[2] + 0.5, y, ws[2] - 1, bh, GTINT, GREEN)
                col = GREEN
            elif kind == "none":
                d.ref(xs[2] + 0.5, y, ws[2] - 1, bh)
                col = BLUE
            else:
                d.rect(xs[2] + 0.5, y, ws[2] - 1, bh, "white", NEUT, dash="0.1,2.2")
                d.e[-1] = d.e[-1].replace("/>", ' stroke-linecap="round"/>')
                col = NEUT
            d.text(xs[2] + ws[2] / 2, y + 13.2, grp, 8.5, "middle", "bold", col)
            for x0, x1 in ((xs[0] + ws[0], xs[1]), (xs[1] + ws[1], xs[2])):
                d.line([(x0 + 0.5, y + bh / 2), (x1 - 0.5, y + bh / 2)], NEUT)
            y += rh
        y += 2
    d.h = y + 2
    d.save("data_prep")


# ---------------------------------------------------------------- LightGBM (Section 3.4.4)
def tree_glyph(d, x, y, flip=False):
    """Small leaf-wise tree: root, one leaf and a deeper branch."""
    s = -1 if flip else 1
    nodes = [(x, y), (x - 13 * s, y + 16), (x + 13 * s, y + 16), (x + 4 * s, y + 32), (x + 22 * s, y + 32)]
    for a, b in ((0, 1), (0, 2), (2, 3), (2, 4)):
        d.line([nodes[a], nodes[b]], NEUT, 0.9, head=False)
    for i, (nx, ny) in enumerate(nodes):
        leaf = i in (1, 3, 4)
        d.rect(nx - 4, ny - 4, 8, 8, GTINT if leaf else "white", GREEN if leaf else NEUT, r=4 if not leaf else 1, sw=0.9)


def lightgbm():
    d = Drawing(112)
    y0 = 18
    # labelled samples
    d.text(46, 10, "Labelled Samples", 8.5, "middle", "bold")
    d.ref(0.5, y0, 92, 30)
    d.text(46, y0 + 13, Wr(8) + ": Label 0", 8, "middle", fill=BLUE)
    d.text(46, y0 + 24, "500 Samples", 8, "middle", fill=BLUE)
    d.cur(0.5, y0 + 36, 92, 30)
    d.text(46, y0 + 49, Wc(8, "white") + '<tspan fill="white">: Label 1</tspan>', 8, "middle", fill="white")
    d.text(46, y0 + 60, "200 Samples", 8, "middle", fill="white")
    d.line([(93, y0 + 33), (113.5, y0 + 33)], NEUT)
    # trees
    tx = [140, 196, 288]
    for i, (x, lab) in enumerate(zip(tx, ["Tree 1", "Tree 2", "Tree 50"])):
        tree_glyph(d, x, y0 + 14, flip=(i == 1))
        d.text(x, y0 + 62, lab, 8, "middle")
    for x in (168, 224, 260):
        d.text(x, y0 + 34, "+", 10, "middle", "bold", NEUT)
    d.text(242, y0 + 34, "…", 10, "middle", "bold", NEUT)
    d.line([(118, y0 + 76), (312, y0 + 76)], NEUT, 0.8, head=True)
    d.text(215, y0 + 86, "Trees Added in Sequence", 8, "middle", fill=NEUT)
    d.line([(316, y0 + 33), (329.5, y0 + 33)], NEUT)
    box(d, 330, y0 + 6, 88, 54, "Score", ["Sum of 50 Trees", "Probability of", "Current Window"], GTINT, GREEN, GREEN)
    d.save("lightgbm")


# ---------------------------------------------------------------- C2ST with 5 folds (Section 3.4)
def c2st_folds():
    # labelled windows -> LightGBM on five folds -> out-of-fold scores -> AUC -> gate (merges the former
    # LightGBM figure into this one)
    import math
    d = Drawing(112)
    my = 51  # height of the arrows between the parts
    d.text(38.5, 10, "Labelled Samples", 8.5, "middle", "bold")
    d.ref(0.5, 20, 76, 28)
    d.text(38.5, 31.5, Wr(8, BLUE) + ": Label 0", 8, "middle", fill=BLUE)
    d.text(38.5, 42.5, "500 Samples", 8, "middle", fill=BLUE)
    d.cur(0.5, 54, 76, 28)
    d.text(38.5, 65.5, Wc(8, "white") + ": Label 1", 8, "middle", fill="white")
    d.text(38.5, 76.5, "200 Samples", 8, "middle", fill="white")
    d.line([(77, my), (87.5, my)], NEUT)
    gx, gy, cw, ch, g = 90, 20, 18, 11, 2
    d.text(gx + 49, 10, "LightGBM, 5 Folds", 8.5, "middle", "bold")
    for r in range(5):
        y = gy + r * (ch + 4)
        for c in range(5):
            x = gx + c * (cw + g)
            if c == r:
                d.rect(x, y, cw, ch, "white", GREEN, r=1, sw=1.2)
            else:
                d.rect(x, y, cw, ch, "#D9D9D9", None, r=1)
    ly = gy + 5 * (ch + 4) + 4
    d.rect(gx, ly, 10, 7, "#D9D9D9", None, r=1)
    d.text(gx + 14, ly + 6.5, "Train", 8)
    d.rect(gx + 50, ly, 10, 7, "white", GREEN, r=1, sw=1.2)
    d.text(gx + 64, ly + 6.5, "Score", 8)
    d.line([(gx + 5 * (cw + g), my), (201.5, my)], NEUT)
    # out-of-fold scores of the two windows when there is drift
    px, py, pw, ph = 204, 22, 104, 50
    d.text(px + pw / 2, 10, "Scores with Drift", 8.5, "middle", "bold")

    def dens(mu, sd):
        return [(px + pw * i / 60, py + ph - ph * 0.92 * math.exp(-0.5 * ((i / 60 - mu) / sd) ** 2)) for i in range(61)]
    d.line(dens(0.38, 0.13), BLUE, 1.2, "3,1.6", head=False)
    d.line(dens(0.64, 0.13), GREEN, 1.2, head=False)
    d.line([(px, py + ph), (px + pw, py + ph)], TEXT, 0.8, head=False)
    d.text(px, py + ph + 10, "0", 8, "middle", fill=NEUT)
    d.text(px + pw, py + ph + 10, "1", 8, "middle", fill=NEUT)
    d.text(px + pw / 2, py + ph + 10, "P(Current Window)", 8, "middle", fill=NEUT)
    d.line([(px + 2, py + ph + 22), (px + 14, py + ph + 22)], BLUE, 1.2, "3,1.6", head=False)
    d.text(px + 17, py + ph + 25, "Reference", 8)
    d.line([(px + 62, py + ph + 22), (px + 74, py + ph + 22)], GREEN, 1.2, head=False)
    d.text(px + 77, py + ph + 25, "Current", 8)
    d.line([(px + pw + 2, my), (321.5, my)], NEUT)
    box(d, 322, my - 16, 42, 32, "AUC")
    d.line([(364, my), (371.5, my)], NEUT)
    box(d, 372, my - 16, 46, 32, "Threshold", ["AUC ≥ 0.7"], ATINT, AMBER)
    d.save("c2st_folds")


# ---------------------------------------------------------------- evaluation stages (Section 3.8)
def eval_stages():
    stages = [("Stage 1", "Exploratory Benchmark", ["38 Streams", "5 Seeds (42 to 442)", "EADD and D3 Variants",
                                                    "6 Benchmark Detectors"], "Explore Components"),
              ("Stage 2", "Replication", ["34 Streams", "Seeds 1000 to 1009", "and 2000 to 2009",
                                          "EADD, D3-LightGBM, D3,", "D3 (Authors' Settings),", "6 Benchmark Detectors"], "Repeat on New Seeds"),
              ("Stage 3", "Main Evaluation", ["34 Streams", "Seeds 3000 to 3009", "EADD, EADD Full Test,",
                                              "D3-LightGBM, D3"], "Test the Hypotheses"),
              ("Stage 4", "Online Comparison", ["34 Streams", "Seeds 3000 to 3002", "MMD-, LSDD- and",
                                                "CVM-Online"], "Add Online Detectors")]
    gap, h = 12, 122
    bw = (W - 1 - 3 * gap) / 4
    d = Drawing(h + 4)
    for k, (st, name, rows, purpose) in enumerate(stages):
        x = k * (bw + gap) + 0.5
        main = k == 2
        d.rect(x, 2, bw, h, GTINT if main else "white", GREEN if main else NEUT, sw=1.3 if main else B)
        d.text(x + bw / 2, 15, st, 8, "middle", fill=NEUT)
        d.text(x + bw / 2, 26, name, 8, "middle", "bold", GREEN if main else TEXT)
        d.line([(x + 6, 32), (x + bw - 6, 32)], LIGHT, 0.6, head=False)
        for i, r in enumerate(rows):
            d.text(x + bw / 2, (42 + 10 * i) if len(rows) > 4 else (44 + 11 * i), r, 8, "middle")
        d.line([(x + 6, 99), (x + bw - 6, 99)], LIGHT, 0.6, head=False)
        d.text(x + bw / 2, 112, purpose, 8, "middle", fill=NEUT)
        if k:
            d.line([(x - gap + 1, 57), (x - 1, 57)], TEXT, 1.2)
    d.save("eval_stages")


# ---------------------------------------------------------------- full EADD flow (Section 3.4)
def eadd_flow():
    # 8 boxes and 4 decisions, drawn at 418 pt so it prints at 100% (include at \linewidth)
    d = Drawing(10)
    bx, bw = 92, 210
    cx, nx = bx + bw / 2, 394
    y = 4
    phases = []

    def step(title, rows=(), kind="plain", h=None):
        nonlocal y
        h = h or (24 if not rows else 34)
        if kind == "ref":
            d.ref(bx, y, bw, h)
            box(d, bx, y, bw, h, title, rows, BTINT, None, BLUE, fs=9)
        elif kind == "cur":
            d.cur(bx, y, bw, h)
            box(d, bx, y, bw, h, title, rows, GREEN, None, "white", "white", fs=9)
        else:
            box(d, bx, y, bw, h, title, rows, fs=9)
        y += h

    def arrow(label=None):
        nonlocal y
        d.line([(cx, y), (cx, y + 11.5)], TEXT)
        if label:
            d.text(cx + 4, y + 9, label, 8.5, weight="bold", fill=GREEN)
        y += 12

    def decision(label, to_loop=True):
        nonlocal y
        cy = y + 18
        diamond(d, cx, cy, bw / 2, 18, label)
        if to_loop:
            d.line([(cx + bw / 2, cy), (nx, cy)], NEUT, head=False)
            d.text(cx + bw / 2 + 5, cy - 4, "No", 8.5, weight="bold", fill=TEXT)
        y += 36
        return cy

    p = y
    step("New Sample " + sub("x", "t", 9))
    first_cy = p + 12
    arrow()
    cy = decision("Reference Holds 500 Samples?", to_loop=False)
    # warm-up: the first 500 samples (and the samples after a reset) fill the reference
    sx, sw = 320, 64
    d.line([(cx + bw / 2, cy), (sx - 0.5, cy)], NEUT)
    d.text(cx + bw / 2 + 3, cy - 4, "No", 8.5, weight="bold", fill=TEXT)
    d.ref(sx, cy - 12, sw, 24)
    d.text(sx + sw / 2, cy + 3.5, "Add to " + Wr(9, BLUE), 9, "middle", "bold", BLUE)
    d.line([(sx + sw, cy), (nx, cy)], NEUT, head=False)
    arrow("Yes")
    phases.append(("Input", p, y))
    p = y
    step("Add to " + Wc(9, "white"), ["200 Newest Samples"], "cur")
    arrow()
    step("Oldest Sample to " + Wr(9, BLUE), ["Once the Current Window Is Full", "Kept with Probability 500 / " + I("k")], "ref")
    arrow()
    decision("50 Samples since Last Check?")
    arrow("Yes")
    phases.append(("Windows", p, y))
    p = y
    step("LightGBM C2ST", ["Out-of-Fold AUC, 5 Folds"])
    arrow()
    decision("AUC ≥ " + I("τ") + " = 0.7?")
    arrow("Yes")
    phases.append(("Two-Sample Test", p, y))
    p = y
    step("ASPT on History Null", ["At Most 199 Null AUCs"])
    arrow()
    decision("Reject " + sub("H", "0", 8.5) + " at " + I("α") + " = 0.05?")
    arrow("Yes")
    phases.append(("Significance Test", p, y))
    p = y
    d.alarm(cx - 40, y, 80, 22)
    d.text(cx, y + 14.5, "Alarm", 9.5, "middle", "bold", AMBER)
    y += 22 + 12
    ty, ow = y, 100
    d.line([(cx - 20, ty - 12), (cx - 20, ty - 6), (bx + ow / 2, ty - 6), (bx + ow / 2, ty - 0.5)], AMBER)
    d.line([(cx + 20, ty - 12), (cx + 20, ty - 6), (bx + bw - ow / 2, ty - 6), (bx + bw - ow / 2, ty - 0.5)], AMBER)
    box(d, bx, ty, ow, 34, "TreeSHAP", ["Feature Ranking"], fs=9)
    box(d, bx + bw - ow, ty, ow, 34, "Reset", ["New " + Wr(8) + " from " + Wc(8)], fs=9)
    y = ty + 34
    phases.append(("After an Alarm", p, y))
    for name, a0, a1 in phases:
        d.rect(0.5, a0, 78, a1 - a0 - 4, "#F2F2F2", None, r=2)
        d.text(39, a0 + 13, name, 8.5, "middle", "bold", NEUT)
    # every "No" and the reset join the return line to the next sample
    d.line([(bx + bw, ty + 17), (nx, ty + 17)], AMBER, dash="3,2", head=False)
    d.line([(nx, ty + 17), (nx, first_cy), (bx + bw + 0.5, first_cy)], NEUT)
    my = (first_cy + ty + 17) / 2
    d.e.append(f'<text x="{nx + 12}" y="{my:.1f}" font-family="{FONT}" font-size="8.5" text-anchor="middle" '
               f'transform="rotate(-90 {nx + 12} {my:.1f})" fill="{NEUT}">Wait for the Next Sample</text>')
    d.h = y + 4
    d.save("eadd_flow")


# ---------------------------------------------------------------- ASPT stopping rules (Section 3.4)
def aspt_rules():
    d = Drawing(176)
    x0, x1, yb, yt = 50, 400, 140, 14
    X = lambda i: x0 + (x1 - x0) * i / 199
    Y = lambda c: yb - (yb - yt) * c / 22
    # early accept: more than 2 alpha = 10 % of the draws reach the observed AUC (from 10 draws on)
    pts = [(X(10), Y(1)), (X(199), Y(19.9)), (X(199), Y(22)), (X(10), Y(22))]
    d.e.append('<polygon points="' + " ".join(f"{a:.2f},{b:.2f}" for a, b in pts) + f'" fill="#F2F2F2"/>')
    d.line([(X(10), Y(1)), (X(199), Y(19.9))], NEUT, 1.0, "3,2", head=False)
    d.text(X(16), Y(19.4), "Early Accept: Stop, No Alarm", 8.5, weight="bold", fill=NEUT)
    d.text(X(16), Y(17.4), sub("c", "i", 8) + " / " + I("i") + " &gt; 0.1", 8, fill=NEUT)
    # early reject: no null AUC reaches the observed AUC after 59 draws
    d.line([(X(59), Y(0)), (X(199), Y(0))], GREEN, 3.2, head=False)
    d.text(X(62), Y(3.3), "Early Reject: Stop, Alarm", 8.5, weight="bold", fill=GREEN)
    d.text(X(62), Y(1.3), sub("c", "i", 8) + " = 0 after 59 Draws", 8, fill=GREEN)
    d.text(X(125), Y(7.2), "Continue Drawing", 8.5, "middle", "bold")
    # final decision at 199 draws: (1 + c) / 200 <= 2 alpha / 3 holds for c <= 5
    d.line([(X(199), Y(0)), (X(199), Y(5))], GREEN, 3.2, head=False)
    d.text(X(199) - 4, Y(5.6), "Reject if " + I("c") + " ≤ 5", 8, "end", fill=GREEN)
    d.line([(X(199), yt), (X(199), yb)], TEXT, 0.8, "2,1.6", head=False)
    d.text(X(199) - 3, yt + 8, "Final Test: " + I("p") + " ≤ 2" + I("α") + "/3", 8, "end")
    d.line([(x0, yb), (x1 + 8, yb)], TEXT)
    d.line([(x0, yb), (x0, yt - 6)], TEXT)
    for i in (0, 10, 59, 100, 199):
        d.line([(X(i), yb), (X(i), yb + 3)], TEXT, head=False)
        d.text(X(i), yb + 12, str(i), 8, "middle", fill=NEUT)
    for c in (0, 10, 20):
        d.line([(x0 - 3, Y(c)), (x0, Y(c))], TEXT, head=False)
        d.text(x0 - 5, Y(c) + 3, str(c), 8, "end", fill=NEUT)
    d.text((x0 + x1) / 2, yb + 26, "Null Draws " + I("i"), 9, "middle")
    d.e.append(f'<text x="14" y="{(yb + yt) / 2:.1f}" font-family="{FONT}" font-size="9" text-anchor="middle" '
               f'transform="rotate(-90 14 {(yb + yt) / 2:.1f})" fill="{TEXT}">Null AUCs ≥ Observed, '
               + sub("c", "i", 9) + '</text>')
    d.save("aspt_rules")


# ---------------------------------------------------------------- TreeSHAP ranking (Section 3.4)
def treeshap():
    d = Drawing(112)
    y, h = 14, 78
    box(d, 0, y, 90, h, "LightGBM", ["700 Samples"])
    d.line([(90, y + h / 2), (111.5, y + h / 2)], NEUT)
    # SHAP matrix
    gx, gy, cs = 112, y, 9.6
    for r in range(8):
        for c in range(6):
            v = [0.9, 0.2, 0.75, 0.1, 0.15, 0.05][c] * (0.8 + 0.4 * ((r * 7 + c * 3) % 5) / 4)
            g = 255 - int(min(v, 1) * 150)
            d.rect(gx + c * cs, gy + r * cs, cs, cs, f"rgb({g},{g},{g})", "white", r=0, sw=0.6)
    d.text(gx + 3 * cs, y - 4, "Features " + I("j"), 8, "middle", fill=NEUT)
    d.e.append(f'<text x="{gx - 5}" y="{y + h - 15}" font-family="{FONT}" font-size="8" text-anchor="middle" '
               f'transform="rotate(-90 {gx - 5} {y + h - 15})" fill="{NEUT}">Samples <tspan font-style="italic">i</tspan></text>')
    d.text(gx + 3 * cs, y + h + 10, "SHAP Values " + I("φ") + '<tspan font-size="5.8" baseline-shift="-1.8">'
           + I("ij") + "</tspan>", 8, "middle", fill=NEUT)
    d.line([(gx + 6 * cs, y + h / 2), (191.5, y + h / 2)], NEUT)
    box(d, 192, y, 92, h, "Feature Score", ["Mean |" + I("φ") + "|"])
    d.line([(284, y + h / 2), (299.5, y + h / 2)], NEUT)
    # ranked bars
    bars = [("Feature 1", 0.36), ("Feature 3", 0.30), ("Feature 2", 0.12), ("Feature 5", 0.09), ("Feature 4", 0.07)]
    for k, (n, v) in enumerate(bars):
        by = y + 4 + k * 15
        d.text(342, by + 9, n, 8, "end")
        d.rect(346, by, v * 175, 10, GREEN if k < 2 else LIGHT, None, r=0)
    d.text(358, y + h + 10, "Ranking", 8, "middle", fill=NEUT)
    d.save("treeshap")


# ---------------------------------------------------------------- matching of alarms (Section 3.9)
def metric_match():
    # one row of alarms above a sample axis; the axis carries only p and p + T, the alarms carry their outcome
    d = Drawing(112)
    X = lambda s: 20 + (s - 2000) * 0.031  # samples -> pt
    T, p1, p2, end = 1500, 5000, 10000, 14000
    ax, top = 90, 20
    for p, k in ((p1, "1"), (p2, "2")):
        d.rect(X(p), top, X(p + T) - X(p), ax - top, GTINT, None, r=0)
        d.line([(X(p), top - 8), (X(p), ax)], TEXT, 1.0, "3,2", head=False)
        d.text(X(p) - 3, top - 2, "Drift Point " + sub("p", k, 8), 8, "end")
        d.text(X(p + T / 2), top + 11, "Tolerance " + I("T"), 8, "middle", fill=GREEN)
        for s_, lab in ((p, sub("p", k, 8)), (p + T, sub("p", k, 8) + " + " + I("T"))):
            d.line([(X(s_), ax), (X(s_), ax + 3)], TEXT, head=False)
            d.text(X(s_), ax + 13, lab, 8, "middle", fill=NEUT)
    d.line([(X(2000), ax), (X(end), ax)], TEXT)
    d.text(X(end), ax + 13, "Samples", 8, "end", fill=NEUT)
    a1 = p1 + 600
    for a, c, lab in ((3200, NEUT, "False Alarm"), (a1, AMBER, "Matched"), (7800, NEUT, "False Alarm")):
        d.line([(X(a), ax), (X(a), 58)], c, 1.6, head=False)
        d.circle(X(a), 56, 3, c)
        d.text(X(a), 47, lab, 8, "middle", "bold", c if c == AMBER else TEXT)
    d.line([(X(p1), 76), (X(a1) - 1, 76)], AMBER, 1.0)
    d.text(X(a1) + 4, 79, "Delay " + I("a") + " − " + sub("p", "1", 8, AMBER), 8, fill=AMBER)
    d.text(X(p2 + T / 2), 52, "No Alarm", 8, "middle", "bold")
    d.text(X(p2 + T / 2), 63, "Missed", 8, "middle")
    d.save("metric_match")


if __name__ == "__main__":
    for f in (overview, reference, history_null, roadmap, data_prep, eadd_flow, aspt_rules, treeshap,
              metric_match, c2st_folds, eval_stages, lightgbm):
        f()
