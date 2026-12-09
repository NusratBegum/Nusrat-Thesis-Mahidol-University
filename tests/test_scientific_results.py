"""Run with python3 -m unittest discover -s tests in the thesis checkout.

Expected evidence is the sibling unsupervised-concept-drift-detection checkout.
"""

import csv
import json
import re
import unittest
from collections import defaultdict
from pathlib import Path
from statistics import mean

THESIS = Path(__file__).resolve().parents[1]
EXPERIMENTS = THESIS.parent / "unsupervised-concept-drift-detection" / "experiments"
BENCHMARK = EXPERIMENTS / "results_benchmark"
FINAL = EXPERIMENTS / "results_final"


def read_csv(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def records(prefix):
    for path in sorted(FINAL.glob(f"{prefix}.*.jsonl")):
        with path.open() as source:
            for line in source:
                yield json.loads(line)


def table_rows(label):
    source = (THESIS / "chapters/ch4.tex").read_text()
    table = source.split(r"\label{tab:" + label + "}", 1)[1]
    body = table.split(r"\midrule", 1)[1].split(r"\bottomrule", 1)[0]
    rows = []
    for row in body.split(r"\\"):
        if "&" in row:
            row = re.sub(r"\\(?:midrule|addlinespace|quad)\b", "", row)
            row = re.sub(r"\\best\{[^}]+\}\{([^}]+)\}", r"\1", row)
            row = re.sub(r"\\textbf\{([^}]+)\}", r"\1", row)
            row = re.sub(r"(?<=\d)(?:,|\{,\})(?=\d{3})", "", row).replace("$<$", "{<}")
            rows.append([cell.strip() for cell in row.split("&")])
    return rows


class ScientificResults(unittest.TestCase):
    def check_numbers(self, actual_cells, expected):
        self.assertEqual(len(actual_cells), len(expected))
        for cell, value in zip(actual_cells, expected):
            if cell.startswith("{<}"):
                self.assertLess(value, float(cell[3:]))
            else:
                # Compare at the precision actually displayed in the thesis.
                decimals = len(cell.partition(".")[2])
                self.assertAlmostEqual(float(cell), value, delta=0.5 * 10**-decimals + 1e-9)

    def test_exploratory_component_table(self):
        variants = {
            "D3 (logistic regression)": "D3 (500/200, every 50)",
            "D3-LightGBM": "D3-LightGBM (500/200, every 50)",
            "EADD, sliding reference only": "EADD parts: sliding, threshold only",
            "EADD, reservoir added": "EADD parts: reservoir, threshold only",
            "EADD, all components": "EADD (fixed, history null, stride 10)",
        }
        streams = read_csv(BENCHMARK / "per_stream.csv")
        patterns = {(r["variant"], r["drift_type"]): float(r["recall"])
                    for r in read_csv(BENCHMARK / "drift_type.csv")}
        rows = table_rows("components")
        self.assertCountEqual([r[0] for r in rows], variants)
        for detector, *cells in rows:
            with self.subTest(detector=detector):
                variant = variants[detector]
                data = [r for r in streams if r["variant"] == variant]
                self.assertEqual(len({r["dataset"] for r in data}), len(data))
                self.assertEqual(len(data), 20)
                expected = [patterns[variant, p] for p in ("abrupt", "gradual", "incremental", "recurring")]
                expected.extend(mean(float(r[m]) for r in data) for m in ("recall", "mtd", "fa"))
                self.check_numbers(cells, expected)

    def test_primary_and_secondary_families(self):
        # The validity table was removed at the advisor's request (29 Nov 2026), so only H1 and H2 are checked here.
        results = read_csv(FINAL / "results.csv")
        source = (THESIS / "chapters/ch4.tex").read_text()
        number = r"(?:\$<\$)?\d[\d,]*(?:\.\d+)?"
        h1 = source.split(r"\label{tab:h1-tests}", 1)[1].split(r"\bottomrule", 1)[0].split(r"\midrule", 1)[1]
        lines = [l for l in h1.splitlines() if "&" in l]
        self.assertEqual(len(lines), 3)
        for endpoint, line in zip(("H1a", "H1b", "H1c"), lines):
            tail = line.split(r"\end{tabular}")[-1] if endpoint != "H1c" else line.split("Abrupt", 1)[1]
            cells = [c.replace(",", "").replace("$<$", "{<}") for c in re.findall(number, re.sub(r"\\textbf\{([^}]+)\}", r"\1", tail))]
            primary, = [r for r in results if r["hypothesis"].split()[0] == endpoint and r["role"] == "primary"]
            secondary, = [r for r in results if r["hypothesis"].split()[0] == endpoint and r["role"] == "secondary"]
            self.assertEqual((primary["against"], secondary["against"]), ("D3-LightGBM", "D3"))
            with self.subTest(endpoint=endpoint):
                self.check_numbers(cells, [float(primary[k]) for k in ("n", "eadd", "other", "p_holm")]
                                   + [float(secondary[k]) for k in ("other", "p_holm")])
        h2 = source.split(r"\label{tab:h2}", 1)[1].split(r"\bottomrule", 1)[0]
        mean_row, = [l for l in h2.splitlines() if l.startswith("Mean of the 6")]
        p_row, = [l for l in h2.splitlines() if "Holm-adjusted" in l]
        means = re.findall(r"\d+\.\d+", re.sub(r"\\best\{[^}]+\}", "", mean_row))[:3]
        ps = re.findall(r"\d+\.\d+", p_row)
        primary, = [r for r in results if r["hypothesis"].split()[0] == "H2" and r["role"] == "primary"]
        secondary, = [r for r in results if r["hypothesis"].split()[0] == "H2" and r["role"] == "secondary"]
        self.check_numbers(means + ps, [float(primary["eadd"]), float(primary["other"]), float(secondary["other"]),
                                        float(primary["p_holm"]), float(secondary["p_holm"])])

    def test_online_comparison_uses_matched_seeds(self):
        estimates = {(r["variant"], r["group"]): r for r in read_csv(FINAL / "online_per_type.csv")}
        rows = table_rows("newer")
        self.assertCountEqual([r[0] for r in rows],
                              ["EADD", "CVM-Online", "LSDD-Online", "MMD-Online", "D3-LightGBM", "D3"])
        for detector, *cells in rows:
            variant = "CVM-Online (100k)" if detector == "CVM-Online" else detector
            with self.subTest(variant=variant):
                expected = [float(estimates[variant, group][metric])
                            for group in ("slow", "abrupt") for metric in ("recall", "mtd", "fa")]
                expected.extend(float(estimates[variant, group]["fa_per_10k"])
                                for group in ("no drift", "autocorrelated"))
                self.check_numbers(cells, expected)

    def test_h3_equivalence_and_cost(self):
        results = [r for r in read_csv(FINAL / "results.csv") if r["hypothesis"].startswith("H3")]
        rows = table_rows("h3")
        self.assertEqual(len(rows), 5)
        checked = []
        for row in rows:
            if not row[2]:  # The cost test has no equivalence margin.
                result, = [r for r in results if r["hypothesis"].startswith("H3b")]
            else:
                metrics = {"Recall": "recall", "MTD (samples)": "mtd",
                           "False alarms per drift stream": "fa",
                           "False alarms per $10^4$ samples, no drift": "fa_per_10k"}
                metric = metrics[row[0]]
                result, = [r for r in results if f"equivalent {metric} on" in r["hypothesis"]]
                margin = float(re.search(r"margin ([0-9.]+)\)", result["hypothesis"])[1])
                self.check_numbers([row[2]], [margin])
            checked.append(result["hypothesis"])
            self.check_numbers([row[1], *row[3:]], [float(result[k]) for k in ("n", "eadd", "other", "p")])

        self.assertCountEqual(checked, [r["hypothesis"] for r in results])

    def test_h1_every_row(self):
        # every cell of tab:h1 from per_stream.csv (delay: per run, then seeds, then streams)
        rows = [r for r in read_csv(FINAL / "per_stream.csv") if r["group"] in ("slow", "abrupt")]
        prefixes = {"Gradual": ("SynthGradual", "InjectGradual_"), "Incremental": ("SynthIncremental", "InjectIncremental_"),
                    "Gradual and": ("SynthGradual", "InjectGradual_", "SynthIncremental", "InjectIncremental_"),
                    "Abrupt": ("SynthAbrupt", "InjectAbrupt_")}
        pattern, n = None, 0
        for label, variant, streams, recall, mtd, delay, fa in table_rows("h1"):
            pattern = pattern if label in ("", "incremental") else label  # "incremental" continues "Gradual and"
            sel = [r for r in rows if r["variant"] == variant and r["dataset"].startswith(prefixes[pattern])]
            self.assertEqual(len(sel), int(streams))
            col = lambda k: mean(float(r[k]) for r in sel if r[k] != "")
            self.check_numbers([recall, mtd, delay, fa], [col("recall"), col("mtd"), col("delay"), col("fa")])
            n += 1
        self.assertEqual(n, 12)

    def test_h2_every_row(self):
        rows = {(r["dataset"], r["variant"]): float(r["fa_per_10k"]) for r in read_csv(FINAL / "per_stream.csv")
                if r["group"] in ("autocorrelated", "no drift")}
        for row in table_rows("h2"):
            if row[0].startswith("AR(1)"):
                ds = f"AR{float(row[0].split('=')[1].strip(' $')):g}"
                self.check_numbers(row[1:4], [rows[ds, v] for v in ("EADD", "D3-LightGBM", "D3")])
        groups = defaultdict(list)
        for r in read_csv(FINAL / "per_stream.csv"):
            if r["group"] == "no drift" and r["variant"] in ("EADD", "D3-LightGBM", "D3"):
                groups[r["variant"]].append(float(r["fa_per_10k"]))
        last, = [r for r in table_rows("h2") if r[0].startswith("Mean of the 8")]
        self.assertEqual({len(v) for v in groups.values()}, {8})
        self.check_numbers(last[1:4], [mean(groups[v]) for v in ("EADD", "D3-LightGBM", "D3")])

    def test_incremental_delay_with_and_without_misses(self):
        # Gradual and incremental evaluations use a 1,500-sample tolerance.
        # Each stream contributes equally, including those with fewer detected drifts.
        streams = defaultdict(list)
        for run in records("runs"):
            if not run["dataset"].startswith(("SynthIncremental", "InjectIncremental_")):
                continue
            if run["variant"] not in {"EADD", "D3-LightGBM", "D3"}:
                continue
            delays = []
            drifts = run["true_drifts"]
            for drift in drifts:
                matches = [t - drift for t in run["detections"] if drift <= t <= drift + 1500]
                if matches:
                    delays.append(min(matches))
            missed = len(drifts) - len(delays)
            streams[run["variant"], run["dataset"]].append(
                ((sum(delays) + missed * 1500) / len(drifts), mean(delays) if delays else None)
            )
        pattern = None
        tested = []
        for label, variant, _, _, mtd, delay, _ in table_rows("h1"):
            if label:
                pattern = label
            if pattern == "Incremental":
                tested.append(variant)
                runs = [v for (detector, _), v in streams.items() if detector == variant]
                self.assertEqual(len(runs), 7)
                for group in runs:
                    self.assertEqual(len(group), 10)
                delays = [[d for _, d in group if d is not None] for group in runs]
                self.check_numbers([mtd, delay], [mean(mean(v[0] for v in group) for group in runs),
                                                  mean(mean(group) for group in delays if group)])
        self.assertCountEqual(tested, ["EADD", "D3-LightGBM", "D3"])
