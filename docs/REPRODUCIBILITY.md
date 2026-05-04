# Reproducibility

## Environment

- Python 3.10 or newer.
- No third-party Python dependencies.
- Optional: a LaTeX distribution if you want to rebuild the PDF from `paper/`.

## Default run

```bash
bash scripts/run_all.sh
```

This runs:

1. the `R` finite-certificate checker;
2. the `C0.3` finite-branch checker;
3. the remaining local-brick checker for `H0-B+`, `U0simple`, `C0.1`, `C0.2`;
4. the small-prime computational backtest.

Fresh outputs are written to `certificates/generated/`.

## Stress run

```bash
bash scripts/run_stress.sh
```

This increases the random trial counts and the `C0.3` potential range.

## CI

The GitHub Actions workflow at `.github/workflows/ci.yml` compiles the Python
files and runs the default certification script on every push and pull request.

## Scope warning

Passing these scripts confirms the finite branch discipline encoded in the
checkers. It does not by itself prove that the manuscript's mathematical cases
always produce certificates in the required format.
