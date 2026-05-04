# Executable certificate for the Graham / Erdős #475 manuscript

## Exact status

This repository certifies the **finite local-certificate language** used by the manuscript. It checks, executablely, that the local proof branches are routed toward one of the permitted outcomes:

- strict descent of a potential;
- classified exit;
- visible trigger toward another local brick;
- contraction of perfect neutrality;
- category transfer with a provenance mark.

This is not a Lean/Coq formalisation of the full conjecture. The honest status is:

> If the manuscript produces, in every local branch, the prescribed finite certificates, then this package checks that those certificates are routed according to the proof scheme.

## Covered local bricks

| Brick | Tool | Checked coverage |
|---|---|---|
| `R` | `checkers/R/r_certificate_checker.py` | carrier support, `S1^flat`, shortcut, orbit closure, churn decrease, shadow-intersection table |
| `C0.3` | `checkers/C03/c03_certificate_checker.py` | `Xi`/`Xi+` descents, visible triggers, detectable neutralities, contractible perfect neutralities |
| `H0-B+` | `checkers/local_bricks/local_bricks_checker.py` | atomic germ destruction or non-atomic transfer toward `C0` |
| `U0simple` | `checkers/local_bricks/local_bricks_checker.py` | transported simple horizontal relations, switches, first returns, uncrossing, laminar compensation, transfer toward `C0` |
| `C0.1` | `checkers/local_bricks/local_bricks_checker.py` | balanced proper sub-composite, admissibility or local trigger |
| `C0.2` | `checkers/local_bricks/local_bricks_checker.py` | cellular uncrossing, including exhaustive finite interval checks |
| small primes | `checkers/computational/small_prime_graham_checker.py` | exhaustive computational backtest for the listed small primes |

## Default reproduction

From the repository root:

```bash
bash scripts/run_all.sh
```

Expected final line:

```text
All default executable certification checks passed.
```

## Last default run

```text
R-certificate finite checker
============================
Unit tests: PASS (4 groups)
Random trials: 200/200 passed
Exhaustive disjoint triples: 36 checked, 0 failed
Overall: PASS

Scope: This checks the finite-certificate R-block on concrete synthetic instances; it is not a full formal proof of Erdos #475.

C0.3 finite branch checker
==========================
Unit tests: PASS (17 positive cases, 2 negative controls)
Random certificates: 100/100 passed
Exhaustive Xi descents: 192 checked, 0 failed
Overall: PASS

Scope: This checks the finite branch discipline of C0.3; it is not a full formal proof of Erdos #475.

Remaining local bricks finite checker
======================================
Unit tests: PASS
Random certificates: 4000/4000 accepted across four bricks
C0.2 exhaustive: same-sign=15012, opposite=502, failures=0
Overall: PASS

Small-prime Graham backtest
===========================
p= 2: checked=2     status=PASS failures=0
p= 3: checked=4     status=PASS failures=0
p= 5: checked=16    status=PASS failures=0
p= 7: checked=64    status=PASS failures=0
p=11: checked=1024  status=PASS failures=0
p=13: checked=4096  status=PASS failures=0
Overall: PASS

Scope: exhaustive for listed small primes only; not a proof.

All default executable certification checks passed.
```

## Stress reproduction

```bash
bash scripts/run_stress.sh
```

The stress script increases random counts and the C0.3 potential range.

## Interpretation

The package is certified at the finite executable-audit level: every local brick named by the manuscript has a checker, and the supplied tests reject known malformed branches while accepting the certified finite branch contracts.

What remains for external mathematical audit:

1. every case of the manuscript must really produce the corresponding finite certificate;
2. the passage from finite certificates back to the original geometric/additive objects must lose no data;
3. the global reassembly from classified exits and potential descents must be sound.
