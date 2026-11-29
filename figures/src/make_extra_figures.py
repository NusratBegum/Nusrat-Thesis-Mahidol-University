"""Generate clean, PDF/A-ready visual proof figures for Chapters 2 and 4.
The Chapter 4 bar charts are drawn by make_ch4_figures.py; the older versions below are kept only for reference."""

import os
import subprocess
import sys

import lightgbm as lgb
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import StrMethodFormatter
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.dirname(HERE)
THESIS = os.path.dirname(FIG)
CODE = os.path.join(os.path.dirname(THESIS), "unsupervised-concept-drift-detection")
sys.path.insert(0, CODE)

from synthetic_streams import SyntheticStream, ar_stream  # noqa: E402

W = 5.8
GREEN, BLUE, AMBER, GREY, INK = "#006C6C", "#0035AD", "#D55E00", "#595959", "#1A1A1A"
SAMPLES = StrMethodFormatter("{x:,.0f}")

# same rcParams as make_final_figures.py (MU-IEEE-Paper, System B): Arial, labels 9 pt, ticks and legend 8 pt
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial"], "font.size": 8,
    "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.titlesize": 9,
    "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.linewidth": 1, "xtick.major.width": 1, "ytick.major.width": 1, "xtick.major.size": 3, "ytick.major.size": 3,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "lines.linewidth": 1.2, "hatch.linewidth": 0.6, "patch.linewidth": 1,
    "legend.frameon": False, "legend.handlelength": 1.6, "legend.handletextpad": 0.5, "legend.labelspacing": 0.3,
    "legend.borderaxespad": 0.2, "legend.borderpad": 0.2, "legend.columnspacing": 1.2,
    "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
    "pdf.fonttype": 42, "figure.dpi": 150, "figure.constrained_layout.use": True,
})
LIGHT_GREEN = "#E6F0F0"


def panel(ax, letter, text=""):
    ax.set_title(rf"$\bf{{({letter})}}$  {text}", loc="left", pad=4)


def save_outlined(fig, name):
    raw = os.path.join(FIG, f"{name}.raw.pdf")
    out = os.path.join(FIG, f"{name}.pdf")
    fig.savefig(raw)  # constrained layout, no tight crop: every figure stays exactly W wide, so fonts print at their set size
    plt.close(fig)
    subprocess.run([
        "gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-dNoOutputFonts",
        f"-sOutputFile={out}", raw,
    ], check=True)
    os.remove(raw)


def c2st_oof_auc(X_ref, X_cur, seed=0):
    X = np.vstack([X_ref, X_cur])
    y = np.concatenate([np.zeros(len(X_ref), dtype=int), np.ones(len(X_cur), dtype=int)])
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    oof = np.empty(len(y), dtype=float)
    for fold, (tr, va) in enumerate(skf.split(X, y)):
        clf = lgb.LGBMClassifier(
            n_estimators=50, learning_rate=0.1, num_leaves=31,
            max_depth=-1, n_jobs=1, verbosity=-1, random_state=seed + fold,
        )
        clf.fit(X[tr], y[tr])
        oof[va] = clf.predict_proba(X[va])[:, 1]
    return float(roc_auc_score(y, oof))


def fig_autocorr_proof():
    ar = ar_stream(0.9, seed=3000, n=5000, d=10).X
    rng = np.random.default_rng(3000)
    shuf = ar[rng.permutation(len(ar))]

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(W, 2.45))

    t = np.arange(2000)
    win = 200
    mm_ar = np.convolve(ar[:2000, 0], np.ones(win) / win, mode="valid")
    mm_shuf = np.convolve(shuf[:2000, 0], np.ones(win) / win, mode="valid")
    ax0.plot(t[::8], ar[:2000:8, 0], ".", color="#BFBFBF", ms=2, zorder=1)
    ax0.axhline(0.0, color=GREY, ls=":", lw=0.8)
    ax0.plot(np.arange(win - 1, 2000), mm_ar, color=GREEN, lw=1.4, label=r"AR(1), $\rho$ = 0.9")
    ax0.plot(np.arange(win - 1, 2000), mm_shuf, color=GREY, ls="--", lw=1.2, label="Shuffled")
    ax0.set_xlim(0, 2000)
    ax0.set_ylim(-3.0, 3.0)
    ax0.xaxis.set_major_formatter(SAMPLES)
    ax0.set_xlabel("Sample")
    ax0.set_ylabel("First Feature")
    panel(ax0, "a", "Moving Mean of 200 Samples")

    # Panel (b): Reservoir reference (500 uniform from [:4500]) vs history-null windows & label-shuffled draws at AR(1) rho=0.9
    pool_idx = np.arange(4500)
    res_mask = np.zeros(len(ar), dtype=bool)
    res_mask[rng.choice(pool_idx, size=500, replace=False)] = True
    X_cur = ar[4500:4700]
    X_ref_full = ar[res_mask]
    X_comb = np.vstack([X_ref_full, X_cur])
    y_comb = np.concatenate([np.zeros(500), np.ones(200)])
    shuf_aucs = []
    for b in range(50):
        perm = rng.permutation(len(y_comb))
        X_p = X_comb[perm]
        shuf_aucs.append(c2st_oof_auc(X_p[:500], X_p[500:], seed=100 + b))

    starts = np.arange(0, 4300, 100)
    hist_aucs = []
    for i, s in enumerate(starts):
        keep = res_mask.copy()
        keep[s:s + 200] = False
        hist_aucs.append(c2st_oof_auc(ar[keep], ar[s:s + 200], seed=200 + i))
    obs_aucs = [c2st_oof_auc(X_ref_full, ar[t0:t0 + 200], seed=300 + i)
                for i, t0 in enumerate(range(4500, 4801, 50))]

    bins = np.linspace(0.40, 1.00, 19)
    shuffled_density, _, _ = ax1.hist(
        shuf_aucs, bins=bins, density=True, color="white", edgecolor=GREY,
        hatch="////", lw=1, label="Shuffling Null",
    )
    history_density, _, _ = ax1.hist(
        hist_aucs, bins=bins, density=True, color=LIGHT_GREEN, edgecolor=GREEN,
        lw=1, label="History Null",
    )
    ax1.axvline(0.70, color=INK, ls="-.", lw=1, label="AUC Screen")
    # Use a separate lane for each check while keeping its exact AUC on the x-axis.
    ax1.plot(
        obs_aucs, np.linspace(0.72, 0.96, len(obs_aucs)),
        transform=ax1.get_xaxis_transform(), ls="none", marker="|", ms=4,
        mew=1.2, color=INK, zorder=4, label="Observed AUC",
    )
    ax1.set_xlim(0.40, 1.00)
    ax1.set_ylim(0, max(shuffled_density.max(), history_density.max()) / 0.66)
    ax1.set_xlabel("AUC")
    ax1.set_ylabel("Density")
    panel(ax1, "b", "Null Distributions of the AUC")
    h0, l0 = ax0.get_legend_handles_labels()
    h1, l1 = ax1.get_legend_handles_labels()
    fig.legend(h0 + h1, l0 + l1, loc="outside upper center", ncol=6, columnspacing=1.0, handlelength=1.4)

    save_outlined(fig, "fig_autocorr_proof")


def fig_ablation_components():
    bm = os.path.join(CODE, "experiments", "results_benchmark")
    ps = pd.read_csv(os.path.join(bm, "per_stream.csv"))
    dt = pd.read_csv(os.path.join(bm, "drift_type.csv"))
    # All 20 benchmark drift streams matching Table 4.1 (16 synthetic/injected + 4 annotated INSECTS)
    variants = [
        ("D3 (500/200, every 50)", "D3"),
        ("D3-LightGBM (500/200, every 50)", "D3-LightGBM"),
        ("EADD parts: sliding, threshold only", "EADD, Parts Off"),
        ("EADD parts: reservoir, threshold only", "+ Reservoir"),
        ("EADD (fixed, history null, stride 10)", "EADD, All Parts"),
    ]
    recs_g, recs_i, recs_all, mtds, fas = [], [], [], [], []
    dt_idx = dt.set_index(["variant", "drift_type"])
    for raw_v, _ in variants:
        sub = ps[ps["variant"] == raw_v]
        assert len(sub) == 20, (raw_v, len(sub))
        recs_g.append(dt_idx.loc[(raw_v, "gradual"), "recall"])
        recs_i.append(dt_idx.loc[(raw_v, "incremental"), "recall"])
        recs_all.append(sub["recall"].mean())
        mtds.append(sub["mtd"].mean())
        fas.append(sub["fa"].mean())

    labels = [lbl for _, lbl in variants]
    # bar style per row: D3 and D3-LightGBM as everywhere; EADD with parts off in grey, partial EADD as a green tint
    styles = [dict(facecolor="white", edgecolor=AMBER, hatch="...."),
              dict(facecolor="white", edgecolor=BLUE, hatch="////"),
              dict(facecolor="white", edgecolor=GREY, hatch="xxx"),
              dict(facecolor=LIGHT_GREEN, edgecolor=GREEN),
              dict(facecolor=GREEN, edgecolor=GREEN)]
    y = np.arange(len(labels))
    fig, axs = plt.subplots(1, 3, figsize=(W, 2.3), sharey=True)

    # (a) recall as a dot plot: three subsets on one row, shapes in ink so colour is not reused for drift patterns
    ax = axs[0]
    ax.grid(axis="x", color="#D9D9D9", lw=0.5)
    for yi, rg, ri, ra in zip(y, recs_g, recs_i, recs_all):
        ax.plot([min(rg, ri, ra), max(rg, ri, ra)], [yi, yi], color="#BFBFBF", lw=1, zorder=1)
    ax.plot(recs_g, y, ls="none", marker="^", ms=5.5, mfc="white", mec=INK, mew=1, label="Gradual", zorder=3)
    ax.plot(recs_i, y, ls="none", marker="s", ms=5, mfc="white", mec=INK, mew=1, label="Incremental", zorder=3)
    ax.plot(recs_all, y, ls="none", marker="o", ms=5.5, color=INK, label="All 20", zorder=4)
    ax.set_xlim(-0.05, 1.05)
    ax.set_xticks([0, 0.5, 1])
    ax.set_xlabel("Recall")
    panel(ax, "a")

    for ax, vals, xlabel, fmt, xmax, p in ((axs[1], mtds, "MTD (Samples)", "%.0f", 560, "b"),
                                           (axs[2], fas, "False Alarms per Stream", "%.2f", 5.6, "c")):
        for yi, v, st in zip(y, vals, styles):
            b = ax.barh(yi, v, 0.55, linewidth=1, **st)
            ax.bar_label(b, fmt=fmt, padding=2)
        ax.set_xlim(0, xmax)
        ax.set_xlabel(xlabel)
        panel(ax, p)
    axs[0].set_yticks(y, labels)
    axs[0].invert_yaxis()
    for ax in axs:
        ax.tick_params(axis="y", length=0)
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper center", ncol=3)

    save_outlined(fig, "fig_ablation_components")


def detector_trace(ds, seed=3000, group=None):
    """AUC at every check of the real EADD and D3-LightGBM, configured as in experiment_final.py.
    Alarms must equal those logged in experiments/results_final/runs*.jsonl (checked below)."""
    import glob
    import json
    import detectors.d3_lightgbm as d3m
    from experiment_final import D3, EADD_KW, offset
    from experiment_hypotheses import make_detector, synthetic_stream

    d3_aucs = []
    roc = d3m.roc_auc_score
    d3m.roc_auc_score = lambda y, p: d3_aucs.append(roc(y, p)) or d3_aucs[-1]  # record D3-LightGBM's AUC per check
    eadd = make_detector("EADD", seed, 0.7, "aspt", 50, **EADD_KW)
    d3 = make_detector("D3-LightGBM", seed, 0.7, **D3("D3-LightGBM")["eadd_kwargs"])
    tr = dict(eadd_t=[], eadd_auc=[], eadd_det=[], d3_t=[], d3_det=[])
    for i, (x, _) in enumerate(synthetic_stream(ds, seed)):
        if i >= 20000:
            break
        if i < offset(seed):
            continue
        k = eadd.steps_since_check
        if eadd.update(x):
            tr["eadd_det"].append(i)
        if eadd.steps_since_check == 0 and k > 0:
            tr["eadd_t"].append(i)
            tr["eadd_auc"].append(eadd.last_auc)
        n = len(d3_aucs)
        if d3.update(x):
            tr["d3_det"].append(i)
        if len(d3_aucs) > n:
            tr["d3_t"].append(i)
    d3m.roc_auc_score = roc
    tr["d3_auc"] = d3_aucs
    logged = {r["variant"]: r["detections"] for f in glob.glob(os.path.join(CODE, "experiments", "results_final", "runs*.jsonl"))
              for r in map(json.loads, open(f))
              if r["dataset"] == ds and r["seed"] == seed and (group is None or r["group"] == group)}
    assert logged["EADD"] == tr["eadd_det"] and logged["D3-LightGBM"] == tr["d3_det"], (ds, logged, tr["eadd_det"], tr["d3_det"])
    return tr


def fig_slow_drift_proof():
    # one row per drift pattern and the legend on the right (student, 29 Nov); the AR(1) panel was dropped because
    # its AUC stays near 0.95 without drift, which belongs to H2 and is explained with Figure 2.x and Table 4.4
    panels = [("a", "Gradual Drift", "SynthGradual"), ("b", "Incremental Drift", "SynthIncremental"),
              ("c", "Abrupt Drift", "SynthAbrupt")]
    D3C = "#7FA0E6"  # light Mahidol blue for D3-LightGBM's checks, so the two detectors differ in colour, not only in shade
    fig, axs = plt.subplots(3, 1, figsize=(W, 5.0), sharex=True, sharey=True)
    for ax, (letter, title, ds) in zip(axs, panels):
        tr = detector_trace(ds)
        for p in (5000, 10000, 15000):
            if ds == "SynthAbrupt":
                ax.axvline(p, color=INK, ls="--", lw=0.8, zorder=1)
            else:
                ax.axvspan(p, p + 1000, color="#F2F2F2", zorder=0)
        ax.axhline(0.70, color=GREY, ls=":", lw=0.8, zorder=1)
        # break each line at a reset: no check runs for 500 samples after an alarm
        t, a = np.array(tr["eadd_t"], float), np.array(tr["eadd_auc"], float)
        gap = np.where(np.diff(t) > 100)[0] + 1
        td, ad = np.array(tr["d3_t"], float), np.array(tr["d3_auc"], float)
        gd = np.where(np.diff(td) > 100)[0] + 1
        ax.plot(np.insert(td, gd, np.nan), np.insert(ad, gd, np.nan), color=D3C, ls="--", lw=0.9, zorder=2)
        ax.plot(np.insert(t, gap, np.nan), np.insert(a, gap, np.nan), color=GREEN, lw=1.0, zorder=3)
        ax.plot(tr["d3_det"], [ad[list(td).index(d)] for d in tr["d3_det"]], ls="none", marker="s", ms=5.5,
                mfc="white", mec=BLUE, mew=1.2, zorder=4)
        ax.plot(tr["eadd_det"], [a[list(t).index(d)] for d in tr["eadd_det"]], ls="none", marker="o", ms=5.5,
                color=GREEN, mec="white", mew=0.6, zorder=5)
        ax.set_ylabel("C2ST AUC")
        panel(ax, letter, title)
    lo = min(min(l.get_ydata()[np.isfinite(l.get_ydata())].min() for l in ax.lines if len(l.get_ydata()) > 2)
             for ax in axs)
    axs[0].set_ylim(np.floor(lo * 20) / 20, 1.0)
    axs[0].set_xlim(0, 20000)
    axs[-1].xaxis.set_major_formatter(SAMPLES)
    axs[-1].set_xlabel("Sample")
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [Line2D([], [], color=GREEN, lw=1.0, label="EADD AUC"),
               Line2D([], [], ls="none", marker="o", ms=5.5, color=GREEN, mec="white", label="EADD Alarm"),
               Line2D([], [], color=D3C, ls="--", lw=0.9, label="D3-LightGBM AUC"),
               Line2D([], [], ls="none", marker="s", ms=5.5, mfc="white", mec=BLUE, mew=1.2, label="D3-LightGBM Alarm"),
               Line2D([], [], color=GREY, ls=":", lw=0.8, label=r"Threshold $\tau$ = 0.7"),
               Line2D([], [], color=INK, ls="--", lw=0.8, label="Drift Point"),
               Patch(color="#F2F2F2", label="Transition")]
    fig.legend(handles=handles, loc="outside right upper", ncol=1)
    save_outlined(fig, "fig_slow_drift_proof")


def fig_h2_ablation():
    df = pd.read_csv(os.path.join(CODE, "experiments", "results_addendum7", "h2_source.csv"))
    rhos = [r.replace("AR", "") for r in df["dataset"]]
    x = np.arange(len(rhos))

    fig, ax = plt.subplots(figsize=(W, 2.3))
    # the shuffling-null variant lies on the D3-LightGBM line: a larger open triangle behind a smaller square keeps both visible
    ax.plot(x, df["EADD, label-shuffle null"], marker="^", color=GREY, ls=":", lw=1.2, ms=9, mfc="white", mew=1,
            label="EADD, Shuffling Null", zorder=2)
    ax.plot(x, df["D3-LightGBM"], marker="s", color=BLUE, ls="--", lw=1.2, ms=4.5, mfc="white", mew=1,
            label="D3-LightGBM", zorder=3)
    ax.plot(x, df["EADD, sliding + history null"], marker="D", color=GREY, ls="-.", lw=1.2, ms=4.5, mfc="white", mew=1,
            label="EADD, Sliding Reference", zorder=3)
    ax.plot(x, df["EADD"], marker="o", color=GREEN, lw=1.4, ms=5.5, label="EADD", zorder=4)

    ax.set_xticks(x, [f"{float(r):.2f}" for r in rhos])
    ax.set_ylim(0, 22)
    ax.set_ylabel("False Alarms per 10,000 Samples")
    ax.set_xlabel(r"Correlation $\rho$ of the AR(1) Stream")
    h, l = ax.get_legend_handles_labels()
    order = [3, 1, 0, 2]
    fig.legend([h[i] for i in order], [l[i] for i in order], loc="outside upper center", ncol=4)
    save_outlined(fig, "fig_h2_ablation")


def fig_h4_univariate():
    df = pd.read_csv(os.path.join(CODE, "experiments", "results_addendum7", "h4_univariate_per_stream.csv"))
    def pat(ds):
        for p in ("Abrupt", "Gradual", "Incremental"):
            if p in ds and not ds.endswith("IncrementalBalanced"):
                return p
            if ds.startswith(("Synth" + p, "Inject" + p)):
                return p
        return "Other"

    df["pattern"] = df["dataset"].map(pat)
    groups = ["Abrupt", "Gradual", "Incremental", "All 21"]
    means = {}
    for g in groups:
        sub = df if g == "All 21" else df[df["pattern"] == g]
        means[g] = [sub["treeshap"].mean(), sub["smd"].mean(), sub["ks"].mean()]

    x = np.arange(len(groups))
    w = 0.26
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(W, 2.6), gridspec_kw={"width_ratios": [1.25, 1.0]})

    ax0.bar(x - w, [means[g][0] for g in groups], width=w, color=GREEN, edgecolor=GREEN, label="TreeSHAP")
    ax0.bar(x, [means[g][1] for g in groups], width=w, color="white", edgecolor=GREY, hatch="....", label="SMD")
    ax0.bar(x + w, [means[g][2] for g in groups], width=w, color="white", edgecolor=GREY, hatch="////", label="KS")
    ax0.axhline(df["chance"].mean(), color=GREY, ls=":", lw=0.8, label="Chance")
    ax0.set_xticks(x, groups)
    ax0.tick_params(axis="x", length=0)
    ax0.set_ylim(0, 1.0)
    ax0.set_ylabel(r"Mean Precision@$k$")
    panel(ax0, "a")
    ax0.legend(loc="lower center", bbox_to_anchor=(0.5, 1.07), ncol=4, handlelength=1.3, columnspacing=0.8)

    ax1.plot([0.38, 1.03], [0.38, 1.03], color=GREY, ls=":", lw=0.8)
    for p, marker, filled in [("Abrupt", "o", True), ("Gradual", "s", False), ("Incremental", "^", False)]:
        sub = df[df["pattern"] == p]
        ax1.plot(sub["treeshap"], sub["ks"], ls="none", marker=marker, ms=5.5, mew=1, mec=INK,
                 mfc=INK if filled else "white", alpha=0.85, label=p, zorder=3, clip_on=False)
    ax1.set_xlim(0.38, 1.03)
    ax1.set_ylim(0.38, 1.03)
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_xlabel(r"TreeSHAP Precision@$k$")
    ax1.set_ylabel(r"KS Precision@$k$")
    panel(ax1, "b")
    ax1.legend(loc="lower right")

    save_outlined(fig, "fig_h4_univariate")


if __name__ == "__main__":
    only = set(sys.argv[1:])
    if not only or "autocorr" in only:
        fig_autocorr_proof()
    if not only or "slow" in only:
        fig_slow_drift_proof()
    print("Generated selected figures cleanly.")
