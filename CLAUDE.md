# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

LaTeX source of Nusrat Begum's M.Sc. thesis, "ENHANCED ADVERSARIAL DRIFT DETECTION FOR MLOps FEATURE MONITORING" (approved title change, Nov 2026; earlier "Feature Drift Detection Techniques via Adversarial Validation") (Mahidol University, advisor Asst. Prof. Thanapon Noraset). Working branch: `concept-drift-adversarial-thesis` (not `main`). The advisor reads the thesis in Overleaf, which is a separate git remote and must be synced after each push.

Overleaf sync: the Overleaf project (git bridge, branch `main`) has its own history with no commits in common with GitHub. Each sync is one snapshot commit on top of Overleaf `main` whose tree is this repo's HEAD without `CLAUDE.md`, message "Sync with GitHub <sha>: <summary>". Before syncing, check that Overleaf's tree still equals the last synced GitHub commit (no edits made in Overleaf). The git token is supplied by the user; never write it into a remote, file or commit.

## Commands

```bash
export PATH=/Library/TeX/texbin:$PATH
pdflatex -interaction=nonstopmode main.tex && bibtex main && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex
grep -c "Overfull\|undefined\|^!" main.log        # must be 0
make && make check                                # the same, via the Makefile
```

`latexmk` is not installed locally. `main.pdf` is committed; rebuild it before committing text changes.

## Structure

- `main.tex` loads the class `muthesis2026.cls` (Mahidol template, FGS announcement PR07284) and inputs `preamble.tex` (names, committee, keywords), `abstract.tex`, `thesis.tex` (which inputs `chapters/ch1.tex` to `ch6.tex`, one file per chapter since 19 Nov 2026) and `appendix_impl.tex`. It also patches three template problems (lists of tables/figures, REFERENCES in the contents, `\inputrows`); keep those patches. Pseudocode uses `algorithm` + `algpseudocode`.
- Chapter 4 reports the final registered test of the code repo (`experiments/results_final/`); its tables are typed by hand from those CSV files and its figures are drawn by `figures/src/make_ch4_figures.py` (bar and dot charts with values, run with the code repo's `.venv` python) and `figures/src/make_extra_figures.py slow` (AUC traces, reruns the detectors); both read the code repo's result files. Every number must match `docs/status/THESIS_FACTS_2026-11-19.md` in the workspace and the result files.
- `figures/diag_*.pdf` are the method diagrams (Figures 1.1, 3.1 to 3.5), vector PDFs drawn by `figures/src/diagrams.py` (SVG sources beside it; rerun `python3 figures/src/diagrams.py`, needs `rsvg-convert`); the Chapter 2 figures fig_c2st_concept, fig_drift_nature, fig_drift_patterns and fig_localisation are drawn by `make_concept_figures.py` in the code repo and copied here.
- Numbers quoted in prose are typed by hand. After regenerating tables, check every number in the abstract, Ch 1 contributions and Ch 4-6 against the result files.

## Writing rules (from the advisor)

- Never "novel"/"novelty"; no em-dashes; avoid "explainability"; modest claims ("we propose").
- Findings as short paragraphs tied to a hypothesis, never numbered lists.
- Cite terms on first use; use "classifier two-sample test (C2ST)".
- Literature review groups methods and compares them, not one paper per paragraph.
- Long captions need a short form: `\caption[Short]{Long}`.
- Title: the approved new title above, all capitals except technical terms (MLOps keeps its casing via `\NoCaseChange` in `main.tex`). Hypotheses as approved by the advisor on 18 Nov 2026: H1 (slow drift; not worse on abrupt), H2 and H3 in the proposal's wording, H4 worded for TreeSHAP in any classifier-based detector (never "EADD" in H4). Limitations go at the end of the Discussion. Report outcomes honestly.
- International track: no Thai abstract or title needed.

## After the 23 Nov 2026 review (the advisor rejected the rewritten draft)

The 19 Nov full rewrite (83bf6a3) replaced the text he had reviewed (3 Nov, 9d2651f; 8% of its sentences survive). His marks: `../meetings/2026-11-23_meeting_notes.md`; audit: `../docs/reviews/advisor_audit_2026-11-24.md`.
- Never rewrite a reviewed chapter wholesale; edit the reviewed text and add only what new results require. The student reads each chapter before it is committed.
- No bare "(Section x.y)": a reference says why the reader should go there. No code or file names, URLs, "registered/confirmatory/addendum" history or sub-labels (H1a) in prose.
- Few semicolons and hyphenated compounds; no italic emphasis; one-sentence captions; no sentences inside figures; no numbers in the abstract.
- An earlier request of his beats the template unless he says otherwise (Chapter 1 sections: ask him).
