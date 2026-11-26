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


def pipeline():
    d = Drawing(356)
    cx = 170
    d.rect(cx - 116, 2, 232, 20, "white", NEUT)
    d.text(cx, 15.5, "Data Stream, Checked Every 50 Samples",
           8.5, "middle")
    wy, wh = 38, 40
    d.ref(cx - 140, wy, 132, wh)
    d.text(cx - 133, wy + 14, "Reservoir Reference " + Wr(9, BLUE), 9, weight="bold", fill=BLUE)
    d.lines(cx - 133, wy + 28, ["500 Samples since the Last Alarm"], 8)
    d.cur(cx + 8, wy, 132, wh)
    d.text(cx + 15, wy + 14, "Current Window " + Wc(9, "white"), 9, weight="bold", fill="white")
    d.lines(cx + 15, wy + 28, ["200 Newest Samples"], 8, fill="white")
    for x, c in ((cx - 74, BLUE), (cx + 74, GREEN)):
        d.line([(x, 22), (x, wy - 0.5)], NEUT)
        d.line([(x, wy + wh), (x, 95.5)], c)
    d.rect(cx - 140, 96, 280, 32)
    d.text(cx, 109, "LightGBM C2ST", 8.5, "middle", "bold")
    d.text(cx, 121, Wr(8.5) + " vs " + Wc(8.5) + ", 5-Fold AUC", 8.5, "middle")
    d.line([(cx, 128), (cx, 139.5)], TEXT)
    diamond(d, cx, 158, 62, 18, 'AUC ≥ <tspan font-style="italic">τ</tspan> = 0.7?')
    d.line([(cx, 176), (cx, 191.5)], TEXT)
    d.text(cx + 4, 187, "Yes", 8, fill=NEUT)
    d.rect(cx - 140, 192, 280, 42)
    d.text(cx, 210, "ASPT with the History Null", 8.5, "middle", "bold")
    d.text(cx, 222.5, "At Most 199 Permutations", 8.5, "middle")
    d.line([(cx, 234), (cx, 245.5)], TEXT)
    diamond(d, cx, 264, 72, 18, 'Reject ' + sub("H", "0", 8.5) + ' at <tspan font-style="italic">α</tspan> = 0.05?')
    d.line([(cx, 282), (cx, 292.5)], TEXT)
    d.text(cx + 4, 290, "Yes", 8, fill=NEUT)
    d.alarm(cx - 32, 293, 64, 18)
    d.text(cx, 305.5, "Alarm", 9, "middle", "bold", AMBER)
    for x0, title, rows in ((cx - 144, "TreeSHAP Ranking", ["Features by Mean |SHAP|"]),
                            (cx + 4, "New Reference", ["Starts from the Last " + Wc(8)])):
        d.rect(x0, 322, 140, 32)
        d.text(x0 + 7, 335, title, 9, weight="bold")
        d.lines(x0 + 7, 347, rows, 8, lead=1.2)
    d.line([(cx - 12, 311), (cx - 12, 316), (cx - 74, 316), (cx - 74, 321.5)], AMBER)
    d.line([(cx + 12, 311), (cx + 12, 316), (cx + 74, 316), (cx + 74, 321.5)], AMBER)
    nx = 368
    d.rect(nx - 44, 194, 88, 38)
    d.text(nx, 207, "No Alarm", 9, "middle", "bold")
    d.lines(nx, 220, ["Next Check"], 8, anchor="middle")
    d.line([(cx + 62, 158), (nx, 158), (nx, 193.5)], NEUT)
    d.text(cx + 68, 154, "No", 8, fill=NEUT)
    d.line([(cx + 72, 264), (nx, 264), (nx, 232.5)], NEUT)
    d.text(cx + 78, 260, "No", 8, fill=NEUT)
    d.save("pipeline")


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
    rows = [("Reference Follows Slow Drift", "Reservoir Reference", "Higher Recall on Slow Drift"),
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


if __name__ == "__main__":
    for f in (overview, pipeline, reference, history_null, roadmap):
        f()
