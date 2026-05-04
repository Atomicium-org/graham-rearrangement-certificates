# Graham rearrangement certificates

A certificate-based proof candidate and executable local-checking framework for
Graham's rearrangement conjecture, also listed as Erdős problem #475.

The repository is designed for public mathematical audit: it contains a clean
manuscript, finite certificate checkers for the local proof branches, stored
certification reports, and reproducible scripts to re-run the checks.

## Status

This repository should be read as a **research draft / proof candidate with
executable local certification**, not as a formally accepted proof.

What is provided:

- a cleaned manuscript in `paper/`;
- executable finite-certificate checkers for the local blocks `R`, `C0.3`,
  `H0-B+`, `U0simple`, `C0.1`, and `C0.2`;
- a small-prime computational backtest;
- CI-ready scripts that reproduce the default certification run.

What is not claimed:

- this is not a Lean/Coq formalization of the full theorem;
- this is not a peer-reviewed proof;
- the main remaining audit question is whether every mathematical branch in the
  manuscript necessarily produces a finite certificate accepted by the checkers.

## Quick start

Requires Python 3.10+ and no third-party dependencies.

```bash
git clone https://github.com/Atomicium-org/graham-rearrangement-certificates.git
cd graham-rearrangement-certificates
bash scripts/run_all.sh
```

Expected final line:

```text
All default executable certification checks passed.
```

For heavier randomized checks:

```bash
bash scripts/run_stress.sh
```

or:

```bash
make check
make stress
```

## Repository layout

```text
paper/
  graham_rearrangement_candidate.pdf
  graham_rearrangement_candidate.tex
  references.bib

checkers/
  R/                    # finite checker for the R block
  C03/                  # finite checker for C0.3
  local_bricks/         # H0-B+, U0simple, C0.1, C0.2
  computational/        # small-prime backtests

certificates/
  GLOBAL_EXECUTABLE_CERTIFICATE.md
  GLOBAL_CERTIFICATE.json
  FULL_RUN_OUTPUT.txt
  reports/
  results/

scripts/
  run_all.sh
  run_stress.sh

docs/
  EXTERNAL_REVIEW_GUIDE.md
  REPRODUCIBILITY.md
  ROADMAP.md
  OPENAI_CODEX_OSS_APPLICATION_DRAFT.md
```

## Mathematical target

The conjecture asks whether every subset of `F_p^*` admits an ordering whose
initial partial sums are pairwise distinct modulo `p`.

The manuscript uses a minimal-counterexample strategy with zero-sum reduction,
cyclic surgeries, finite local certificates, lexicographic potentials, and
contraction of neutral configurations.

The local blocks covered by the executable checkers are:

| Block | Checker | Purpose |
|---|---|---|
| `R` | `checkers/R/r_certificate_checker.py` | restored-edge traces, support carrier `Car(T)`, separable shortcut, churn descent |
| `C0.3` | `checkers/C03/c03_certificate_checker.py` | successful global surgery, normalization, visible triggers, perfect-neutrality contraction |
| `H0-B+` | `checkers/local_bricks/local_bricks_checker.py` | atomic surgery destroying a germ |
| `U0simple` | `checkers/local_bricks/local_bricks_checker.py` | transported simple horizontal relations |
| `C0.1` | `checkers/local_bricks/local_bricks_checker.py` | extraction of a proper balanced sub-composite |
| `C0.2` | `checkers/local_bricks/local_bricks_checker.py` | cellular uncrossing, including exhaustive finite interval tests |

## How to audit this project

The most useful external review is not to re-run the scripts only; it is to
attack the semantic bridge:

```text
mathematical branch in the manuscript
        -> finite local certificate
        -> checker-accepted descent / classified exit / contraction
```

Recommended audit targets:

1. completeness of the visible description `Vis`;
2. legitimacy and minimality of the carrier support `Car(T)` in the `R` block;
3. contraction of perfect neutralities in `C0.3`;
4. coverage of `H0-B+`, `U0simple`, `C0.1`, `C0.2` by the finite branch contracts;
5. the global reassembly from local exits to the conjecture.

See `docs/EXTERNAL_REVIEW_GUIDE.md` for a one-page hostile-review checklist.

## Reproducibility

The default certification run is implemented by:

```bash
bash scripts/run_all.sh
```

The scripts write fresh output under `certificates/generated/`, which is ignored
by Git. Stored historical outputs are kept under `certificates/`.

## Citation

See `CITATION.cff`. Until independent review, cite as a research draft / proof
candidate, not as a settled theorem.

## License

- Code: MIT License, see `LICENSE`.
- Manuscript: CC BY 4.0, see `LICENSES/PAPER_LICENSE_CC_BY_4_0.md`.
