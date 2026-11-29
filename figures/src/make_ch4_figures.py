"""Chapter 4 result figures, redrawn full width after the student's review of 27 Nov 2026 (fixes.pdf).

    python3 figures/src/make_ch4_figures.py [name ...]

Reads the result files of the code repo (experiments/results_final, results_benchmark, results_addendum7) and
writes figures/<name>.pdf with outlined text. System B (MU-IEEE-Paper): 5.8 in wide, Arial 8-9 pt, EADD solid green,
D3-LightGBM blue //// hatch, D3 amber .... hatch, other detectors grey; every bar carries its value.
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from make_extra_figures import (AMBER, BLUE, CODE, GREEN, GREY, INK, LIGHT_GREEN, SAMPLES, W, panel,
                                save_outlined)

R = os.path.join(CODE, "experiments")
S = {"EADD": dict(facecolor=GREEN, edgecolor=GREEN),
     "D3-LightGBM": dict(facecolor="white", edgecolor=BLUE, hatch="////"),
     "D3": dict(facecolor="white", edgecolor=AMBER, hatch="...."),
     "grey1": dict(facecolor="white", edgecolor=GREY, hatch="xxx"),
     "grey2": dict(facecolor="white", edgecolor=GREY, hatch="\\\\\\\\"),
     "plain": dict(facecolor="white", edgecolor=GREY),
     "tint": dict(facecolor=LIGHT_GREEN, edgecolor=GREEN)}
MK = {"EADD": dict(marker="o", color=GREEN, mfc=GREEN), "D3-LightGBM": dict(marker="s", color=BLUE, mfc="white"),
      "D3": dict(marker="^", color=AMBER, mfc="white"), "LSDD-Online": dict(marker="D", color=GREY, mfc="white"),
      "MMD-Online": dict(marker="X", color=GREY, mfc="white"), "CVM-Online": dict(marker="P", color=GREY, mfc="white")}


def grouped(ax, groups, series, fmt, rot=0, w=None, pad=2, fs=8):
    """Vertical grouped bars. series: list of (label, style key, values per group)."""
    n = len(series)
    w = w or 0.8 / n
    x = np.arange(len(groups))
    for i, (lab, st, vals) in enumerate(series):
        b = ax.bar(x + (i - (n - 1) / 2) * w, vals, w * 0.92, label=lab, linewidth=1, **S[st])
        ax.bar_label(b, labels=[fmt(v) for v in vals], padding=pad, rotation=rot, fontsize=fs)
    ax.set_xticks(x, groups)
    ax.tick_params(axis="x", length=0)
    return x


# ---------------------------------------------------------------- 4.1 exploratory benchmark, by drift pattern
def fig_components():
    import analyze_benchmark as ab
    ps = pd.read_csv(os.path.join(R, "results_benchmark", "per_stream.csv"))
    ps["t"] = ps.dataset.map(ab.drift_type)
    # only MTD by pattern: recall and the all-stream means are in tab:components, so the figure does not repeat them
    V = [("D3 (500/200, every 50)", "D3", "D3"),
         ("D3-LightGBM (500/200, every 50)", "D3-LightGBM", "D3-LightGBM"),
         ("EADD parts: sliding, threshold only", "EADD, Sliding Reference Only", "plain"),
         ("EADD parts: reservoir, threshold only", "EADD, Reservoir Added", "tint"),
         ("EADD (fixed, history null, stride 10)", "EADD, All Components", "EADD")]
    pats = ["abrupt", "gradual", "incremental", "recurring"]
    n = {p: ps[(ps.variant == V[0][0]) & (ps.t == p)].shape[0] for p in pats}
    fig, ax = plt.subplots(figsize=(W, 3.9))
    h = 0.8 / len(V)
    y = np.arange(len(pats))
    for i, (raw, lab, st) in enumerate(V):
        sub = ps[ps.variant == raw]
        assert len(sub) == 20
        v = [sub[sub.t == p].mtd.mean() for p in pats]
        b = ax.barh(y + (i - (len(V) - 1) / 2) * h, v, h * 0.9, label=lab, linewidth=1, **S[st])
        ax.bar_label(b, labels=[f"{x:,.0f}" for x in v], padding=3, fontsize=8)
    ax.set_yticks(y, [f"{p.capitalize()} ({n[p]})" for p in pats])
    ax.invert_yaxis()
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, 1150)
    ax.xaxis.set_major_formatter(SAMPLES)
    ax.set_xlabel("MTD (Samples, Lower Is Better)")
    ax.set_ylabel("Drift Pattern (Streams)")
    fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=3)
    save_outlined(fig, "fig_components")


# ---------------------------------------------------------------- 4.2 H1 by pattern
def fig_h1_bars():
    cwd = os.getcwd()
    os.chdir(CODE)
    sys.path.insert(0, CODE)
    import make_final_figures as mf
    df = mf.per_pattern()
    os.chdir(cwd)
    pats = ["gradual", "incremental", "abrupt"]
    dets = ["EADD", "D3-LightGBM", "D3"]
    groups = [f"{p.capitalize()} Drift (7 Streams)" for p in pats]
    fig, axs = plt.subplots(3, 1, figsize=(W, 5.6))
    for ax, m, lab, fmt, top, p in ((axs[0], "recall", "Recall", lambda v: f"{v + 1e-9:.2f}", 1.18, "a"),
                                    (axs[1], "mtd", "MTD (Samples)", lambda v: f"{v:,.0f}", 1650, "b"),
                                    (axs[2], "delay", "Delay When\nDetected (Samples)", lambda v: f"{v:,.0f}", 1050, "c")):
        series = [(d, d, [df[(df.variant == d) & (df.pattern == q)][m].mean() for q in pats]) for d in dets]
        grouped(ax, groups, series, fmt)
        ax.set_ylim(0, top)
        ax.set_ylabel(lab)
        panel(ax, p)
    for ax in axs[1:]:
        ax.yaxis.set_major_formatter(SAMPLES)
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper center", ncol=3)
    save_outlined(fig, "fig_final_recall_mtd")


# ---------------------------------------------------------------- 4.3 H2 per stream
def fig_h2_bars():
    ps = pd.read_csv(os.path.join(R, "results_final", "per_stream.csv"))
    pt = pd.read_csv(os.path.join(R, "results_final", "per_type.csv"))
    ac = ps[ps.group == "autocorrelated"].pivot(index="dataset", columns="variant", values="fa_per_10k")
    ac = ac.loc[sorted(ac.index, key=lambda s: float(s[2:]))]
    groups = [rf"$\rho$ = {float(s[2:]):.2f}" for s in ac.index] + ["Mean of 6", "8 Streams\nwithout Drift"]
    dets = ["EADD", "D3-LightGBM", "D3"]
    series = []
    for d in dets:
        v = list(ac[d]) + [ac[d].mean(), pt[(pt.group == "no drift") & (pt.variant == d)].fa_per_10k.iloc[0]]
        series.append((d, d, v))
    fig, ax = plt.subplots(figsize=(W, 2.9))
    x = grouped(ax, groups, series, lambda v: f"{v:.2f}", rot=90)
    ax.axvline(x[-3] + 0.5, color="#BFBFBF", lw=0.6)
    ax.set_ylim(0, 25.5)
    ax.set_ylabel("False Alarms per\n10,000 Samples")
    ax.set_xlabel("Streams without Drift")
    fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=3)
    save_outlined(fig, "fig_final_false_alarms")


def fig_h2_source():
    df = pd.read_csv(os.path.join(R, "results_addendum7", "h2_source.csv"))
    groups = [rf"$\rho$ = {float(s[2:]):.2f}" for s in df.dataset] + ["Mean"]
    # D3-LightGBM and the shuffling-null variant sit at the same ceiling on every stream: one line, not 14 equal bars
    ceil = df["D3-LightGBM"].iloc[0]
    assert (df["D3-LightGBM"] == ceil).all() and (df["EADD, label-shuffle null"] == ceil).all()
    cols = [("EADD", "EADD", "EADD"), ("EADD, sliding + history null", "Sliding Reference, History Null", "tint")]
    series = [(lab, st, list(df[c]) + [df[c].mean()]) for c, lab, st in cols]
    fig, ax = plt.subplots(figsize=(W, 2.8))
    x = grouped(ax, groups, series, lambda v: f"{v:.2f}")
    ax.axhline(ceil, color=BLUE, ls="--", lw=0.9, label="D3-LightGBM and Reservoir, Shuffling Null")
    ax.annotate(f"{ceil:.2f}", (x[-1] + 0.45, ceil), xytext=(0, 3), textcoords="offset points", ha="right", va="bottom",
                fontsize=8, color=BLUE)
    ax.axvline(x[-2] + 0.5, color="#BFBFBF", lw=0.6)
    ax.set_xlim(x[0] - 0.55, x[-1] + 0.55)
    ax.set_ylim(0, 22)
    ax.set_ylabel("False Alarms per 10,000\nSamples (Lower Is Better)")
    ax.set_xlabel("Autocorrelated AR(1) Streams without Drift")
    fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=3)
    save_outlined(fig, "fig_h2_source")


def fig_validity():
    a = pd.read_csv(os.path.join(R, "results_final", "h2a.csv"))
    lab = {"iid": "Gaussian,\nIndependent", "real_elec": "Shuffled\nElectricity", "real_poker": "Shuffled\nPokerHand",
           "ar0.3": "AR(1),\n" + r"$\rho$ = 0.3", "ar0.5": "AR(1),\n" + r"$\rho$ = 0.5"}
    fig, ax = plt.subplots(figsize=(W, 2.9))
    x = np.arange(len(lab))
    for off, cfg, name, m, mfc in ((-0.15, "history10", "Steady State", "o", GREEN),
                                   (0.15, "warm31", "First Check after an Alarm", "s", "white")):
        r = a[a.config == cfg].set_index("source").loc[list(lab)]
        ax.vlines(x + off, r.reject_rate, r.upper95, color=GREEN, lw=1.2)
        ax.plot(x + off, r.upper95, ls="none", marker="_", ms=8, mew=1.2, color=GREEN)
        ax.plot(x + off, r.reject_rate, ls="none", marker=m, ms=6, color=GREEN, mfc=mfc, mew=1.2, label=name, zorder=3)
        for xi, v in zip(x + off, r.reject_rate):
            ax.annotate(f"{v:.3f}", (xi, v), xytext=(-4 if off < 0 else 4, -3), textcoords="offset points",
                        ha="right" if off < 0 else "left", va="top", fontsize=8)
    ax.axhline(0.05, color=GREY, ls=":", lw=0.8, label="Nominal Level 0.05")
    ax.axhline(0.075, color=GREY, ls="--", lw=0.8, label="Reference Margin 0.075")
    ax.set_xticks(x, list(lab.values()))
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.6, len(lab) - 0.4)
    ax.set_ylim(0.02, 0.09)
    ax.set_ylabel("Share of Tests with $p$ ≤ 0.05")
    fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=4)
    save_outlined(fig, "fig_test_validity")


# ---------------------------------------------------------------- 4.4 H3
def fig_aspt():
    ps = pd.read_csv(os.path.join(R, "results_final", "per_stream.csv"))
    # the null-draw saving (former panel c) is a row of tab:h3, so only the two equal-values plots remain
    fig, (axa, axb) = plt.subplots(1, 2, figsize=(W, 3.0))
    pts = dict(ls="none", marker="o", ms=5, color=GREEN, mec="white", mew=0.5)
    dr = ps[ps.group.isin(["slow", "abrupt"])]
    for ax, m, xl, yl, p in ((axa, "mtd", "MTD with the Full Test (Samples)", "MTD with ASPT (Samples)", "a"),
                             (axb, "fa", "False Alarms per Stream, Full Test", "False Alarms per Stream, ASPT", "b")):
        t = dr.pivot(index="dataset", columns="variant", values=m)
        hi = t[["EADD", "EADD, full test"]].max().max() * 1.06
        lim = [-0.04 * hi, hi]
        ax.plot(lim, lim, color=GREY, lw=0.8, ls=":", label="Equal Values")
        ax.plot(t["EADD, full test"], t["EADD"], label="One Drift Stream", **pts)
        ax.set_xlim(lim); ax.set_ylim(lim); ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel(xl); ax.set_ylabel(yl)
        panel(ax, p)
        if m == "mtd":
            ax.xaxis.set_major_formatter(SAMPLES); ax.yaxis.set_major_formatter(SAMPLES)
    fig.legend(*axa.get_legend_handles_labels(), loc="outside upper center", ncol=2)
    save_outlined(fig, "fig_aspt_equivalence")


# ---------------------------------------------------------------- 4.5 H4
def fig_h4():
    import matplotlib.patheffects as pe
    h = pd.read_csv(os.path.join(R, "results_final", "h4_per_stream.csv")).sort_values("precision")

    def name(d):
        pat, _, src = d.replace("Inject", "").partition("_")
        if not src:
            return f"Synthetic ({d.replace('Synth', '')})"
        # "INSECTS Base", not "INSECTS Incremental": avoids a clash with the annotated stream INSECTS Incremental-abrupt
        src = src.replace("InsectsIncrementalBalanced", "INSECTS Base").replace("RialtoBridgeTimelapse", "Rialto")
        return f"{src} ({pat})"
    fig, ax = plt.subplots(figsize=(W, 3.8))
    y = np.arange(len(h))
    ax.grid(axis="x", color="#D9D9D9", lw=0.5)
    b = ax.barh(y, h.precision, 0.55, color=GREEN, edgecolor=GREEN, lw=1, label="TreeSHAP Precision@$k$")
    ax.bar_label(b, fmt="%.2f", padding=3)
    ax.scatter(h.chance, y, color=INK, marker="|", s=110, linewidths=1.4, zorder=3, label="Chance, $k/d$",
               path_effects=[pe.withStroke(linewidth=2.2, foreground="white")])
    ax.set_yticks(y, [name(d) for d in h.dataset])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.6, len(h) - 0.4)
    ax.set_xlim(0, 1.12)
    ax.set_xticks(np.arange(0, 1.01, 0.2))
    ax.set_xlabel("Precision@$k$ at the First Detection of Each Drift Point")
    fig.legend(*ax.get_legend_handles_labels(), loc="outside upper center", ncol=2)
    save_outlined(fig, "fig_h4_precision")


def fig_h4_uni():
    df = pd.read_csv(os.path.join(R, "results_addendum7", "h4_univariate_per_stream.csv"))

    def pat(ds):
        for p in ("Abrupt", "Gradual", "Incremental"):
            if ds.startswith(("Synth" + p, "Inject" + p)):
                return p
        return "Other"
    df["pattern"] = df.dataset.map(pat)
    groups = ["Abrupt", "Gradual", "Incremental"]  # the all-stream means are in tab:h4-univariate
    sub = lambda g: df[df.pattern == g]
    fig, axs = plt.subplots(2, 1, figsize=(W, 5.2), gridspec_kw=dict(height_ratios=[1, 1.15]))
    ax = axs[0]
    series = [("TreeSHAP", "EADD", [sub(g).treeshap.mean() for g in groups]),
              ("SMD", "grey2", [sub(g).smd.mean() for g in groups]),
              ("KS", "grey1", [sub(g).ks.mean() for g in groups])]
    grouped(ax, [f"{g} ({len(sub(g))})" for g in groups], series, lambda v: f"{v:.2f}")
    ax.axhline(df.chance.mean(), color=GREY, ls=":", lw=0.8, label="Chance")
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Mean Precision@$k$")
    panel(ax, "a")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=4)
    ax = axs[1]
    ax.plot([0.38, 1.03], [0.38, 1.03], color=GREY, ls=":", lw=0.8, label="Equal Values")
    # hollow markers of different sizes, so points that coincide at KS = 1.0 stay visible
    for p, m, ms in (("Abrupt", "o", 8), ("Gradual", "s", 6), ("Incremental", "^", 5)):
        s = df[df.pattern == p]
        ax.plot(s.treeshap, s.ks, ls="none", marker=m, ms=ms, mew=1, mec=INK, mfc="none",
                label=f"{p} Drift Stream", zorder=3, clip_on=False)
    ax.set_xlim(0.38, 1.03); ax.set_ylim(0.38, 1.03)
    ax.set_xlabel("TreeSHAP Precision@$k$"); ax.set_ylabel("KS Precision@$k$")
    ax.legend(loc="lower right")
    panel(ax, "b")
    save_outlined(fig, "fig_h4_univariate")


# ---------------------------------------------------------------- 4.6 online detectors
OFF = {("slow", "MMD-Online"): (-8, 14, "right"), ("slow", "LSDD-Online"): (-6, -18, "right"),
       ("abrupt", "D3"): (40, 14, "left"), ("abrupt", "D3-LightGBM"): (40, 0, "left"),
       ("abrupt", "EADD"): (40, -14, "left")}


def fig_online():
    t = pd.read_csv(os.path.join(R, "results_final", "online_per_type.csv"))
    t["variant"] = t.variant.str.replace(" (100k)", "", regex=False)
    fig, axs = plt.subplots(2, 1, figsize=(W, 5.2))
    for ax, grp, p, title, ymax in ((axs[0], "slow", "a", "Gradual and Incremental Drift (14 Streams)", 1180),
                                     (axs[1], "abrupt", "b", "Abrupt Drift (7 Streams)", 150)):
        for v in MK:
            r = t[(t.group == grp) & (t.variant == v)]
            ax.plot(r.fa, r.mtd, ls="none", ms=7, mew=1.2, label=v, **MK[v])
            dx, dy, ha = OFF.get((grp, v), (8, 0, "left"))
            ax.annotate(v, (r.fa.iloc[0], r.mtd.iloc[0]),  # name only: the values are in tab:newer
                        xytext=(dx, dy), textcoords="offset points", va="center", ha=ha, fontsize=8,
                        arrowprops=dict(arrowstyle="-", color="#BFBFBF", lw=0.6, shrinkA=0, shrinkB=4) if (grp, v) in OFF else None)
        ax.set_xlim(-0.5, 13.5)
        ax.set_ylim(0, ymax)
        ax.set_xlabel("False Alarms per Stream (Lower Is Better)")
        ax.set_ylabel("MTD (Samples,\nLower Is Better)")
        ax.yaxis.set_major_formatter(SAMPLES)
        panel(ax, p, title)
    save_outlined(fig, "fig_newer_detectors")  # no legend: every point carries its detector's name


ALL = dict(components=fig_components, h1=fig_h1_bars, h2=fig_h2_bars, h2src=fig_h2_source, validity=fig_validity,
           aspt=fig_aspt, h4=fig_h4, h4uni=fig_h4_uni, online=fig_online)

if __name__ == "__main__":
    sys.path.insert(0, CODE)
    for k in sys.argv[1:] or ALL:
        ALL[k]()
        print("done", k)
