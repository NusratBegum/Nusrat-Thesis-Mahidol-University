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
            row = re.sub(r"(?<=\d),(?=\d{3})", "", row).replace("$<$", "{<}")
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
        results = read_csv(FINAL / "results.csv")
        endpoints = {"H1a": "recall", "H1b": "MTD", "H1c": "abrupt", "H2": "false alarms"}
        rows = table_rows("h1-tests") + table_rows("h2-tests")
        self.assertEqual(len(rows), 4)
        for endpoint, term in endpoints.items():
            row, = [r for r in rows if term.lower() in r[0].lower() and
                    (endpoint != "H1b" or "abrupt" not in r[0].lower())]
            primary, = [r for r in results if r["hypothesis"].split()[0] == endpoint and r["role"] == "primary"]
            secondary, = [r for r in results if r["hypothesis"].split()[0] == endpoint and r["role"] == "secondary"]
            self.assertEqual((primary["against"], secondary["against"]), ("D3-LightGBM", "D3"))
            self.check_numbers(row[1:], [float(primary[k]) for k in ("n", "eadd", "other", "p_holm")]
                               + [float(secondary[k]) for k in ("other", "p_holm")])

    def test_validity_thresholds(self):
        draws = defaultdict(dict)
        for record in records("pvalues"):
            group = draws[record["source"], record["config"]]
            self.assertNotIn(record["rep"], group)
            group[record["rep"]] = record["p"]
        bounds = {(r["source"], r["config"]): float(r["upper95"])
                  for r in read_csv(FINAL / "h2a.csv")}
        sources = {"Gaussian, independent": "iid", "Shuffled Electricity": "real_elec",
                   "Shuffled PokerHand": "real_poker", "AR(1), $\\rho = 0.3$": "ar0.3", "AR(1), $\\rho = 0.5$": "ar0.5"}
        seen = []
        source = None
        for label, state, *cells in table_rows("validity"):
            if label:
                source = sources[label]
            key = (source, {"Steady state": "history10", "After an alarm": "warm31"}[state])
            seen.append(key)
            values = draws[key].values()
            self.assertEqual(len(values), 1000)
            self.check_numbers(cells, [mean(p <= 0.05 for p in values), bounds[key],
                                       mean(p <= 2 * 0.05 / 3 for p in values)])
        self.assertCountEqual(seen, bounds)
        self.assertEqual(sum(bound <= 0.075 for bound in bounds.values()), 7)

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
