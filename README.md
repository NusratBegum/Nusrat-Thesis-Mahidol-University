# Enhanced Adversarial Drift Detection for MLOps Feature Monitoring

**Master's Thesis**, Faculty of Information and Communication Technology, Mahidol University

**Author:** Nusrat Begum  
**Advisor:** Asst. Prof. Thanapon Noraset, Ph.D.  
**Co-Advisors:** Asst. Prof. Akara Supratak, Ph.D.; Asst. Prof. Siripen Pongpaichet, Ph.D.

**Defense:** 11 December 2026 at 11:00 (Bangkok time)

**Status (9 Dec 2026):** preparing for the scheduled defense.

**Links:** [`eadd` Python package](https://github.com/NusratBegum/eadd) · [live demo](https://eadd-demo.vercel.app) · [experiment code and results](https://github.com/NusratBegum/unsupervised-concept-drift-detection) · [JCSSE 2026 paper (IEEE)](https://ieeexplore.ieee.org/document/11596765)

---

## Summary

EADD detects feature drift, a change in the distribution of a model's inputs, in a stream of unlabelled tabular rows, and ranks the features its classifier used to distinguish earlier and recent samples. It is a classifier two-sample test (C2ST) with four parts: a LightGBM window classifier, a reservoir reference, a history null with sequential stopping (ASPT), and a TreeSHAP feature ranking.

![EADD pipeline](figures/src/eadd_flow.svg)

The main evaluation used 34 distinct streams and seeds 3000–3009. D3 and D3-LightGBM used the same window sizes and check schedule as EADD.

| Hypothesis | EADD | D3-LightGBM | D3 |
|---|---|---|---|
| H1 recall on gradual or incremental drift | 1.00 | 0.53 | 0.48 |
| H1 mean time to detection, gradual or incremental (samples, with a penalty for misses) | 443 | 879 | 1,008 |
| H2 false alarms per 10,000 samples, six stationary AR(1) streams | 5.59 | 19.50 | 18.53 |

ASPT averaged 51.9 null draws per test against 162.6 for the full history-null test (H3). TreeSHAP precision@k averaged 0.75 against 0.31 by chance (H4).

---

## Where each result comes from

| Thesis part | Source |
|---|---|
| Chapter 4 tables and figures | `experiments/results_final/` (main evaluation, seeds 3000–3009) and `experiments/results_confirm/` in the code repository |
| Registered plans (hypotheses, tests, decision rules) | `experiments/results_confirm/PREREGISTRATION.md` in the code repository |
| Every number in the text | must match the result files; checked by an independent review before each submission |

---

## Repository Structure

| File | Description |
|------|-------------|
| `main.tex` | Main LaTeX document (Thesis plan, Traditional Format) |
| `thesis.tex`, `chapters/ch1.tex`-`ch6.tex` | Thesis content: `thesis.tex` inputs one file per chapter (Chapters 1-6, as required by PR07284) |
| `abstract.tex` | English abstract |
| `acknowledgements.tex` | Acknowledgements |
| `abbreviations.tex` | List of abbreviations |
| `appendix_impl.tex` | Appendix: implementation details |
| `preamble.tex` | Candidate info, committee, keywords, biography |
| `references.bib` | Bibliography (BibTeX, `unsrtnat` style) |
| `muthesis2026.cls` | Mahidol University thesis class (2026 version) |
| `figures/` | Vector figures: `fig_*.pdf` (results, made by `figures/src/make_ch4_figures.py` and `make_final_figures.py` in the code repository from `experiments/results_final/`) and `diag_*.pdf` (method diagrams, made by `figures/src/diagrams.py` from the SVGs in `figures/src/`) |
| `tests/test_scientific_results.py` | Checks that the table numbers match the result files of the code repository |
| `main.pdf` | Compiled thesis (rebuilt before each commit) |
| `Makefile` | `make` builds `main.pdf`; `make check` fails on errors, overfull boxes or undefined references; `make clean` removes build files |
| `CITATION.cff` | Citation metadata |

Experiment code and results: [unsupervised-concept-drift-detection](https://github.com/NusratBegum/unsupervised-concept-drift-detection).

---

## Compilation

```bash
make          # pdflatex, bibtex, pdflatex x2 -> main.pdf
make check    # 0 errors, 0 overfull boxes, 0 undefined references required
```

Requires: TeX Live 2021+ with `natbib`, `hyperref`, `tikz`, `pgfplots`. On Overleaf, `main.tex` is the main document.

---

## Keywords

Feature Drift Detection, Adversarial Validation, Classifier Two-Sample Test, Permutation Test, Data Streams

---

## Citation

```bibtex
@mastersthesis{Begum2026,
  author  = {Nusrat Begum},
  title   = {Enhanced Adversarial Drift Detection for {MLOps} Feature Monitoring},
  school  = {Mahidol University},
  year    = {2026},
  type    = {Master's Thesis}
}
```

---

## License

**Copyright © 2026 Nusrat Begum.** Licensed under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). See [LICENSE](LICENSE).

| Allowed | Not allowed |
|---|---|
| Share unmodified copy for non-commercial use, with attribution | Commercial use of any kind |
| Cite the thesis in academic work | Modification, translation, or derivative works |
| Personal scholarly reading | Removing attribution or this notice |

**Commercial licensing inquiries:** `nusrat.beg@student.mahidol.ac.th`

**Thesis template attribution:** The LaTeX template is based on the [Mahidol University Thesis Template](https://github.com/ICT-Mahidol/MahidolThesis) (2026 version, updated for FGS announcement PR07284). `muthesis2026.cls` retains its own licensing.

**Institutional note:** Student retains copyright under Mahidol FGS policy; the university holds a non-exclusive right to archive and distribute the thesis for academic purposes.
