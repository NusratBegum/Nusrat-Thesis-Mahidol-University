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
    # EADD only: the stream enters the two windows, then one check runs from left to right (rulebook D23:
    # no evaluation steps and no hypothesis labels in this figure; the details of one check are in Figure 3.3)
    d = Drawing(140)
    # input stream
    d.text(0, 68, "Stream", 9, weight="bold")
    for k in range(12):
        d.line([(2 + k * 3.6, 76), (2 + k * 3.6, 84)], NEUT, 0.8, head=False)
    d.line([(46, 80), (60, 80), (60, 57), (73.5, 57)], NEUT)
    d.line([(60, 80), (60, 107), (73.5, 107)], NEUT)
    # windows
    d.ref(74, 40, 84, 34)
    d.text(81, 54, "Reference " + Wr(9, BLUE), 9, weight="bold", fill=BLUE)
    d.text(81, 66, "Reservoir of 500", 8)
    d.cur(74, 90, 84, 34)
    d.text(81, 104, "Current " + Wc(9, "white"), 9, weight="bold", fill="white")
    d.text(81, 116, "Newest 200", 8, fill="white")
    d.line([(158, 57), (165, 57), (165, 74), (171.5, 74)], BLUE)
    d.line([(158, 107), (165, 107), (165, 90), (171.5, 90)], GREEN)
    # classifier two-sample test
    d.rect(172, 61, 62, 42)
    d.text(203, 77, "C2ST", 9, "middle", "bold")
    d.text(203, 90, "LightGBM AUC", 8, "middle")
    d.line([(234, 82), (279.5, 82)], NEUT)
    d.text(257, 77, "AUC ≥ 0.7", 8, "middle")
    # permutation test
    d.rect(280, 61, 54, 42)
    d.text(307, 77, "ASPT", 9, "middle", "bold")
    d.text(307, 90, "History Null", 8, "middle")
    d.line([(334, 82), (363.5, 82)], NEUT)
    d.text(349, 77, '<tspan font-style="italic">p</tspan> ≤ <tspan font-style="italic">α</tspan>', 8, "middle")
    # alarm, attribution and reset
    d.alarm(364, 68, 46, 28)
    d.text(387, 86, "Alarm", 9, "middle", "bold", AMBER)
    d.line([(387, 96), (387, 105.5)], AMBER)
    d.rect(346, 106, 64, 30)
    d.text(378, 119, "TreeSHAP", 9, "middle", "bold")
    d.text(378, 130, "Feature Ranks", 8, "middle")
    d.line([(387, 68), (387, 28), (116, 28), (116, 39.5)], AMBER, dash="3,2")
    d.text(253, 24, "New Reference", 8, "middle", fill=AMBER)
    d.save("overview")


def header(d, x, title, bw):
    """Column header shared by the overview and the conceptual framework."""
    d.rect(x + 0.5, 0.5, bw - 1, 21, "#F2F2F2", NEUT, r=3)
    d.text(x + bw / 2, 14.5, title, 9, "middle", "bold")


# ---------------------------------------------------------------- Figure 3.2
def diamond(d, cx, cy, hw, hh, label):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.e.append(f'<polygon points="{pts}" fill="white" stroke="{TEXT}" stroke-width="{B}"/>')
    d.text(cx, cy + 3, label, 8.5, "middle")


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
    for s, lab in ((0, "Last Alarm"), (dr, "d"), (t, "t")):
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
    for k in range(6):
        d.rect(hx0 + 4.5 * k, 35 + 5 * k, cw, 3.6, NEUT, None, r=0)
        d.rect(hx1 - cw - 4.5 * (5 - k), 35 + 5 * k, cw, 3.6, NEUT, None, r=0)
    d.text((hx0 + hx1) / 2, 52, ". . .", 9, "middle", fill=NEUT)
    d.line([(hx1, 14), (hx1, 70)], TEXT, 0.8, "2,1.6", head=False)
    d.text(hx0, 75, "Earlier Windows " + '<tspan font-style="italic">V</tspan>', 8, fill=NEUT)
    by, bh = 96, 34
    d.rect(hx0, by, 150, bh)
    V = '<tspan font-style="italic">V</tspan>'
    d.text(hx0 + 75, by + 14, "Earlier Window " + V + " vs " + Wr(9) + " \\ " + V, 9, "middle", "bold")
    d.text(hx0 + 75, by + 26, "Null AUC", 8, "middle")
    d.rect(258, by, 146, bh)
    d.text(331, by + 14, Wc(9) + " vs " + Wr(9), 9, "middle", "bold")
    d.text(331, by + 26, "Observed AUC", 8, "middle")
    d.ref(186, by + 7, 50, 20)
    d.text(211, by + 20.5, Wr(9, BLUE), 9, "middle")
    d.line([(186, by + 17), (hx0 + 150.5, by + 17)], BLUE)
    d.line([(236, by + 17), (257.5, by + 17)], BLUE)
    d.line([(hx0 + 60, 80), (hx0 + 60, by - 0.5)], NEUT)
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
    d.rect(274, 168, 130, 24, "white", NEUT)
    d.text(339, 184, '<tspan font-style="italic">p</tspan> = (<tspan font-style="italic">c</tspan> + 1) / '
                     '(<tspan font-style="italic">B</tspan> + 1)', 9.5, "middle")
    d.save("history_null")


# ---------------------------------------------------------------- Figure 1.1
def roadmap():
    # one row per limitation: D3 limitation -> EADD component -> expected effect (no hypothesis labels, rulebook C5)
    rows = [("Reference Moves with the Drift", "Reservoir Reference", "Higher Recall, Shorter Delay"),
            ("Threshold Ignores Autocorrelation", "History Null", "Fewer False Alarms"),
            ("Full Permutation Test Is Costly", "ASPT", "Fewer Permutations"),
            ("No Drifting Feature Reported", "TreeSHAP Ranking", "Drifting Features Ranked")]
    cw, gap = 128, (W - 3 * 128) / 2
    xs = [0, cw + gap, 2 * (cw + gap)]
    for_header = ["Limitation of D3", "Component of EADD", "Expected Effect"]
    rh, top = 24, 30
    d = Drawing(top + 4 * rh + 2)
    for x, t in zip(xs, for_header):
        header(d, x, t, cw)
    for i, (lim, comp, eff) in enumerate(rows):
        y = top + i * rh
        d.rect(xs[0] + 0.5, y, cw - 1, 18, "white", AMBER, sw=1.3, dash="0.1,2.2")
        d.e[-1] = d.e[-1].replace("/>", ' stroke-linecap="round"/>')
        d.text(xs[0] + cw / 2, y + 12.3, lim, 8, "middle")
        d.rect(xs[1] + 0.5, y, cw - 1, 18, GTINT, GREEN)
        d.text(xs[1] + cw / 2, y + 12.3, comp, 8.5, "middle", "bold", GREEN)
        d.rect(xs[2] + 0.5, y, cw - 1, 18, "white", NEUT)
        d.text(xs[2] + cw / 2, y + 12.3, eff, 8, "middle")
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
    bands = [("Drift at Known Points", [
                ("Gaussian Generator", "Shift 3 of 10 Features", "step", "Synthetic Drift (4)", "drift", (1, 1)),
                ("Six Real Datasets", "Shuffle Rows, Then Shift", "step", "Injected Drift (18)", "drift", (1, 1)),
                ("INSECTS Sensor Data", "Kept in Recorded Order", "insects", "Annotated Drift (4)", "drift", (0, 1))]),
             ("No Drift", [
                ("Generator, Real Data", "No Shift, Rows Shuffled", "flat", "General No Drift (8)", "none", (1, 1)),
                ("AR(1) Simulator", I("ρ") + " from 0.80 to 0.97", "ar", "Autocorrelated (6)", "none", (1, 0))]),
             ("Drift Unknown", [
                ("Nine Real Streams", "Kept in Recorded Order", "unknown", "Unannotated (9)", "unknown", (0, 1))])]
    xs, ws = [0, 100, 248], [94, 140, 94]
    cx = [358, 392]
    rh, bh = 26, 20
    d = Drawing(10)
    y = 11
    for x, w, t in zip(xs + cx, ws + [0, 0], ["Source", "Preparation", "Stream Group", "Main", "Benchmark"]):
        d.text(x + w / 2, y, t, 8.5, "middle", "bold")
    d.line([(0, y + 5), (W, y + 5)], NEUT, 0.6, head=False)
    y += 12
    for band, rows in bands:
        d.text(0, y + 8, band, 8, weight="bold", fill=NEUT)
        y += 13
        for src, prep, g, grp, kind, use in rows:
            box(d, xs[0] + 0.5, y, ws[0] - 1, bh, src, fs=8)
            d.rect(xs[1] + 0.5, y, ws[1] - 1, bh)
            glyph(d, xs[1] + 5, y + 3, g, 28, 14)
            d.text(xs[1] + 39, y + 13, prep, 8)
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
            d.text(xs[2] + ws[2] / 2, y + 13.2, grp, 8, "middle", "bold", col)
            for x0, x1 in ((xs[0] + ws[0], xs[1]), (xs[1] + ws[1], xs[2])):
                d.line([(x0 + 0.5, y + bh / 2), (x1 - 0.5, y + bh / 2)], NEUT)
            for c, u in zip(cx, use):
                if u:
                    d.circle(c, y + bh / 2, 4.2, GREEN)
                else:
                    d.circle(c, y + bh / 2, 4.2, "white", LIGHT)
            y += rh
        y += 2
    d.h = y + 2
    d.save("data_prep")


# ---------------------------------------------------------------- LightGBM classifier (Section 3.4)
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
    d = Drawing(118)
    gx, gy, cw, ch, g = 40, 20, 22, 12, 2
    d.text(gx + 2.5 * (cw + g), 10, "Five Folds of 700 Samples", 8.5, "middle", "bold")
    for r in range(5):
        y = gy + r * (ch + 4)
        d.text(gx - 4, y + 9, f"Round {r + 1}", 8, "end")
        for c in range(5):
            x = gx + c * (cw + g)
            if c == r:
                d.rect(x, y, cw, ch, "white", GREEN, r=1, sw=1.2)
            else:
                d.rect(x, y, cw, ch, "#D9D9D9", None, r=1)
    ly = gy + 5 * (ch + 4) + 6
    d.rect(gx, ly, 10, 7, "#D9D9D9", None, r=1)
    d.text(gx + 14, ly + 6.5, "Train", 8)
    d.rect(gx + 50, ly, 10, 7, "white", GREEN, r=1, sw=1.2)
    d.text(gx + 64, ly + 6.5, "Score", 8)
    d.line([(gx + 5 * (cw + g) + 2, 56), (175.5, 56)], NEUT)
    # score densities
    import math
    px, py, pw, ph = 182, 24, 112, 56
    d.text(px + pw / 2, 10, "Out-of-Fold Scores", 8.5, "middle", "bold")
    def dens(mu, sd):
        return [(px + pw * i / 60, py + ph - ph * 0.92 * math.exp(-0.5 * ((i / 60 - mu) / sd) ** 2)) for i in range(61)]
    d.line(dens(0.38, 0.13), BLUE, 1.2, "3,1.6", head=False)
    d.line(dens(0.64, 0.13), GREEN, 1.2, head=False)
    d.line([(px, py + ph), (px + pw, py + ph)], TEXT, 0.8, head=False)
    d.text(px, py + ph + 10, "0", 8, "middle", fill=NEUT)
    d.text(px + pw, py + ph + 10, "1", 8, "middle", fill=NEUT)
    d.text(px + pw / 2, py + ph + 10, "Score", 8, "middle", fill=NEUT)
    d.line([(px + 2, py + ph + 22), (px + 14, py + ph + 22)], BLUE, 1.2, "3,1.6", head=False)
    d.text(px + 17, py + ph + 25, "Reference", 8)
    d.line([(px + 62, py + ph + 22), (px + 74, py + ph + 22)], GREEN, 1.2, head=False)
    d.text(px + 77, py + ph + 25, "Current", 8)
    d.line([(px + pw + 4, 56), (311.5, 56)], NEUT)
    box(d, 312, 34, 46, 44, "AUC", ["Ranks of", "Scores"])
    d.line([(358, 56), (367.5, 56)], NEUT)
    box(d, 368, 34, 50, 44, "Gate", ["AUC " + "≥ " + I("τ"), "= 0.7"], ATINT, AMBER)
    d.save("c2st_folds")


# ---------------------------------------------------------------- evaluation stages (Section 3.8)
def eval_stages():
    stages = [("Stage 1", "Exploratory Benchmark", ["42 Streams", "Seeds 42 to 442 (5)", "EADD and D3 Variants",
                                                    "6 Benchmark Detectors"], "Explore Components"),
              ("Stage 2", "Replication", ["35 Streams", "Seeds 1000 to 1009", "and 2000 to 2009",
                                          "EADD, D3-LightGBM, D3"], "Repeat on New Seeds"),
              ("Stage 3", "Main Evaluation", ["34 Streams", "Seeds 3000 to 3009", "EADD, EADD Full Test,",
                                              "D3-LightGBM, D3"], "Test H1 to H4"),
              ("Stage 4", "Online Comparison", ["34 Streams", "Seeds 3000 to 3002", "MMD-, LSDD- and",
                                                "CVM-Online"], "Add Online Detectors")]
    bw, gap, h = 100, 5.5, 110
    d = Drawing(h + 4)
    for k, (st, name, rows, purpose) in enumerate(stages):
        x = k * (bw + gap) + 0.5
        main = k == 2
        d.rect(x, 2, bw, h, GTINT if main else "white", GREEN if main else NEUT, sw=1.3 if main else B)
        d.text(x + bw / 2, 15, st, 8, "middle", fill=NEUT)
        d.text(x + bw / 2, 26, name, 8, "middle", "bold", GREEN if main else TEXT)
        d.line([(x + 6, 32), (x + bw - 6, 32)], LIGHT, 0.6, head=False)
        for i, r in enumerate(rows):
            d.text(x + bw / 2, 44 + 11 * i, r, 8, "middle")
        d.line([(x + 6, 87), (x + bw - 6, 87)], LIGHT, 0.6, head=False)
        d.text(x + bw / 2, 100, purpose, 8, "middle", fill=NEUT)
        if k:
            d.line([(x - gap + 0.5, 57), (x - 0.5, 57)], NEUT)
    d.save("eval_stages")


# ---------------------------------------------------------------- full EADD flow (Section 3.4)
def eadd_flow():
    d = Drawing(612)
    bx, bw = 92, 236
    cx, nx = bx + bw / 2, 392
    y = 6
    phases = []

    def step(title, rows=(), kind="plain", h=32):
        nonlocal y
        if kind == "ref":
            d.ref(bx, y, bw, h)
            box(d, bx, y, bw, h, title, rows, BTINT, None, BLUE)
        elif kind == "cur":
            d.cur(bx, y, bw, h)
            box(d, bx, y, bw, h, title, rows, GREEN, None, "white", "white")
        elif kind == "alarm":
            d.alarm(bx + 68, y, bw - 136, h)
            d.text(cx, y + h / 2 + 3.5, title, 9.5, "middle", "bold", AMBER)
        else:
            box(d, bx, y, bw, h, title, rows)
        top = y
        y += h
        return top

    def arrow(gapv=12, color=TEXT, label=None):
        nonlocal y
        d.line([(cx, y), (cx, y + gapv - 0.5)], color)
        if label:
            d.text(cx + 4, y + gapv - 3, label, 8, fill=NEUT)
        y += gapv

    def decision(label, hw=126, no_to_loop=True, no_label="No"):
        nonlocal y
        cy = y + 16
        diamond(d, cx, cy, hw, 16, label)
        if no_to_loop:
            d.line([(cx + hw, cy), (nx - 0.5, cy)], NEUT, head=False)
            d.text(cx + hw + 5, cy - 4, no_label, 8, fill=NEUT)
        y += 32
        return cy

    p0 = y
    step("New Sample " + I("x") + '<tspan font-size="6.1" baseline-shift="-1.9">' + I("t") + "</tspan> Arrives",
         ["One Sample at a Time, No Label, No Scaling"])
    arrow()
    decision("Reference Holds 500 Samples?", no_label="No")
    arrow(label="Yes")
    phases.append(("Input", p0, y))
    p1 = y
    step("Add the Sample to the Current Window " + Wc(8.5, "white"), ["Keeps the 200 Newest Samples"], "cur")
    arrow()
    step("Oldest Sample Leaves " + Wc(8.5, BLUE), ["Enters the Reservoir " + Wr(8, BLUE) + " with Probability 500 / "
                                                 + I("k")], "ref", h=34)
    arrow()
    decision("50 Samples since the Last Check?")
    arrow(label="Yes")
    phases.append(("Windows", p1, y))
    p2 = y
    step("Label " + Wr(8.5) + " as 0 and " + Wc(8.5) + " as 1", ["500 + 200 = 700 Samples"])
    arrow()
    step("LightGBM Classifier", ["Stratified 5-Fold Cross-Validation"])
    arrow()
    step("Out-of-Fold AUC", ["0.5 Means the Windows Cannot Be Separated"])
    arrow()
    decision("AUC ≥ " + I("τ") + " = 0.7?")
    arrow(label="Yes")
    phases.append(("Two-Sample Test", p2, y))
    p3 = y
    step("History Null", ["Earlier 200-Sample Windows since the Last Alarm"])
    arrow()
    step("ASPT", ["Null AUCs Drawn One at a Time, at Most 199"])
    arrow()
    decision("Reject " + sub("H", "0", 8.5) + " at " + I("α") + " = 0.05?")
    arrow(label="Yes")
    phases.append(("Significance Test", p3, y))
    p4 = y
    step("Alarm", kind="alarm", h=22)
    y += 12
    ty = y
    d.line([(cx - 20, ty - 12), (cx - 20, ty - 6), (bx + 56, ty - 6), (bx + 56, ty - 0.5)], AMBER)
    d.line([(cx + 20, ty - 12), (cx + 20, ty - 6), (bx + bw - 56, ty - 6), (bx + bw - 56, ty - 0.5)], AMBER)
    box(d, bx, ty, 112, 42, "TreeSHAP Ranking", ["Mean |SHAP| per Feature"])
    box(d, bx + bw - 112, ty, 112, 42, "Reset", ["New " + Wr(8) + " from the Last " + Wc(8),
                                                 "Next Check after 500"])
    y = ty + 42
    phases.append(("After an Alarm", p4, y))
    # phase labels on the left
    for name, a, b in phases:
        d.rect(0.5, a, 78, b - a - 4, "#F2F2F2", None, r=2)
        d.text(39, a + 13, name, 8.5, "middle", "bold", NEUT)
    # every "No" joins the return line to the next sample
    first_cy = 6 + 16
    d.line([(nx, y - 21), (nx, first_cy)], NEUT, head=False)
    d.line([(nx, first_cy), (bx + bw + 0.5, first_cy)], NEUT)
    d.e.append(f'<text x="{nx + 11}" y="300" font-family="{FONT}" font-size="8" text-anchor="middle" '
               f'transform="rotate(-90 {nx + 11} 300)" fill="{NEUT}">Wait for the Next Sample</text>')
    d.h = y + 4
    d.line([(bx + bw, y - 21), (nx, y - 21)], AMBER, dash="3,2", head=False)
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
    d.text(X(16), Y(17.4), "More than 10% of Null AUCs Reach the Observed AUC", 8, fill=NEUT)
    # early reject: no null AUC reaches the observed AUC after 59 draws
    d.line([(X(59), Y(0)), (X(199), Y(0))], GREEN, 3.2, head=False)
    d.text(X(62), Y(3.3), "Early Reject: Stop, Alarm", 8.5, weight="bold", fill=GREEN)
    d.text(X(62), Y(1.3), "No Null AUC Reaches the Observed AUC", 8, fill=GREEN)
    d.text(X(150), Y(7.2), "Continue Drawing", 8.5, "middle", "bold")
    d.line([(X(199), yt), (X(199), yb)], TEXT, 0.8, "2,1.6", head=False)
    d.text(X(199) - 3, yt + 8, "Final Test at " + I("B") + ": " + I("p") + " ≤ 2" + I("α") + "/3", 8, "end")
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
               f'transform="rotate(-90 14 {(yb + yt) / 2:.1f})" fill="{TEXT}">Null AUCs ≥ Observed '
               f'<tspan font-style="italic">c</tspan></text>')
    d.save("aspt_rules")


# ---------------------------------------------------------------- TreeSHAP ranking (Section 3.4)
def treeshap():
    d = Drawing(112)
    y, h = 14, 78
    box(d, 0, y, 96, h, "LightGBM", ["Trained after an Alarm", "on " + Wr(8) + " and " + Wc(8), "700 Samples"])
    d.line([(96, y + h / 2), (111.5, y + h / 2)], NEUT)
    # SHAP matrix
    gx, gy, cs = 112, y, 9.6
    for r in range(8):
        for c in range(6):
            v = [0.9, 0.2, 0.75, 0.1, 0.15, 0.05][c] * (0.8 + 0.4 * ((r * 7 + c * 3) % 5) / 4)
            g = 255 - int(min(v, 1) * 150)
            d.rect(gx + c * cs, gy + r * cs, cs, cs, f"rgb({g},{g},{g})", "white", r=0, sw=0.6)
    d.text(gx + 3 * cs, y + h + 10, "SHAP Values " + I("φ") + '<tspan font-size="5.8" baseline-shift="-1.8">'
           + I("ij") + "</tspan>", 8, "middle", fill=NEUT)
    d.line([(gx + 6 * cs, y + h / 2), (191.5, y + h / 2)], NEUT)
    box(d, 192, y, 92, h, "Feature Score", ["Mean |" + I("φ") + "| over", "the 700 Samples,", "Normalised to Sum 1"])
    d.line([(284, y + h / 2), (299.5, y + h / 2)], NEUT)
    # ranked bars
    bars = [("Feature 1", 0.36), ("Feature 3", 0.30), ("Feature 2", 0.12), ("Feature 5", 0.09), ("Feature 4", 0.07)]
    for k, (n, v) in enumerate(bars):
        by = y + 4 + k * 15
        d.text(342, by + 9, n, 8, "end")
        d.rect(346, by, v * 190, 10, GREEN if k < 2 else LIGHT, None, r=0)
    d.text(380, y + h + 10, "Ranking", 8, "middle", fill=NEUT)
    d.save("treeshap")


# ---------------------------------------------------------------- matching of alarms (Section 3.9)
def metric_match():
    d = Drawing(118)
    X = lambda s: 20 + (s - 2000) * 0.031  # samples -> pt
    T, p1, p2, end = 1500, 5000, 10000, 14000
    yl = 64
    for p in (p1, p2):
        d.rect(X(p), 24, X(p + T) - X(p), 52, GTINT, None, r=0)
        d.line([(X(p), 14), (X(p), 84)], TEXT, 1.0, "3,2", head=False)
        d.text(X(p) - 3, 11, "Drift Point " + I("p"), 8, "end")
        d.text(X(p + T / 2) + 2, 36, "Tolerance " + I("T"), 8, "middle", fill=GREEN)
    d.line([(X(2000), 84), (X(end), 84)], TEXT)
    d.text(X(end), 108, "Samples", 8, "end", fill=NEUT)
    for a, c, lab in ((3200, NEUT, "False Alarm"), (p1 + 450, AMBER, "Matched"), (7800, NEUT, "False Alarm")):
        d.line([(X(a), 84), (X(a), yl - 4)], c, 1.6, head=False)
        d.circle(X(a), yl - 6, 3, c)
        d.text(X(a), 96, lab, 8, "middle", fill=AMBER if c == AMBER else TEXT)
    d.line([(X(p1), yl + 10), (X(p1 + 450) - 1, yl + 10)], AMBER, 1.0)
    d.text(X(p1 + 450), 107, "Delay " + I("a") + " − " + I("p"), 8, "middle", fill=AMBER)
    d.text(X(p2 + T / 2) + 2, yl - 2, "No Alarm", 8, "middle", weight="bold")
    d.text(X(p2 + T / 2), 96, "Missed: Delay Counted as " + I("T"), 8, "middle")
    d.save("metric_match")


# ---------------------------------------------------------------- statistical analysis (Section 3.10)
def stats_flow():
    d = Drawing(58)
    steps = [("Runs", ["10 Seeds"]), ("Stream Means", ["One per Stream"]),
             ("Differences", ["EADD vs Other"]), ("One-Sided Test", ["Wilcoxon or TOST"]),
             ("Holm Correction", ["Then Verdict"])]
    bw, gap = 74.4, 11.5
    for k, (t, rows) in enumerate(steps):
        x = k * (bw + gap)
        box(d, x + 0.5, 6, bw - 1, 44, t, rows, fs=8.5)
        if k:
            d.line([(x - gap + 0.5, 28), (x - 0.5, 28)], NEUT)
    d.save("stats_flow")


if __name__ == "__main__":
    for f in (overview, reference, history_null, roadmap, data_prep, eadd_flow, aspt_rules, treeshap,
              metric_match, stats_flow, lightgbm, c2st_folds, eval_stages):
        f()
