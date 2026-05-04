# Independent executable-audit summary

Date: 2026-05-04

## Files checked

- `checkers/R/r_certificate_checker.py`
- `checkers/C03/c03_certificate_checker.py`
- `checkers/local_bricks/local_bricks_checker.py`
- `checkers/computational/small_prime_graham_checker.py`
- `scripts/run_all.sh`
- `scripts/run_stress.sh`

## Mechanical checks

The Python files compile with:

```bash
python3 -m py_compile \
  checkers/R/r_certificate_checker.py \
  checkers/C03/c03_certificate_checker.py \
  checkers/local_bricks/local_bricks_checker.py \
  checkers/computational/small_prime_graham_checker.py
```

The default run is reproducible with:

```bash
bash scripts/run_all.sh
```

and ends with:

```text
All default executable certification checks passed.
```

The stress run is reproducible with:

```bash
bash scripts/run_stress.sh
```

and ends with:

```text
All stress checks passed.
```

## Logical audit summary

The checkers are finite audit harnesses for the branch discipline of the local mechanisms:

- `R`: finite transition tuple, computed carrier support, `S1^flat`, shortcut closure, churn decrease, and table-based classification of shadow intersections.
- `C0.3`: strict descent of `Xi`/`Xi+`, visible triggers, detectable neutrality routing, and perfect-neutrality contraction certificates.
- `H0-B+`, `U0simple`, `C0.1`, `C0.2`: finite branch contracts, classified exits, proper transfers, provenance marking, and cellular uncrossing checks.
- `computational`: exhaustive backtests for small primes only.

## Important limitation

These scripts do **not** constitute a proof-assistant formalisation of Erdős #475. They check the internal finite-certificate language supplied to them. The main remaining mathematical audit target is coverage: proving that every branch of the manuscript can be encoded into the finite certificate objects accepted by the checkers.

## Verdict

The repository is mechanically reproducible and internally coherent as an executable finite-certificate audit package. It should be described as a proof candidate with executable local certification, not as a peer-reviewed or formally verified proof.
