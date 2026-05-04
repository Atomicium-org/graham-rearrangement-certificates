#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p certificates/generated

printf '[1/4] R block\n'
python3 checkers/R/r_certificate_checker.py --random 200 --n 18 --exhaustive-n 12 | tee certificates/generated/R_RUN_OUTPUT.txt
python3 checkers/R/r_certificate_checker.py --json --random 200 --n 18 --exhaustive-n 12 > certificates/generated/R_results.json

printf '\n[2/4] C0.3 block\n'
python3 checkers/C03/c03_certificate_checker.py --random 100 --max-coord 1 | tee certificates/generated/C03_RUN_OUTPUT.txt
python3 checkers/C03/c03_certificate_checker.py --json --random 100 --max-coord 1 > certificates/generated/C03_results.json

printf '\n[3/4] Remaining local bricks: H0-B+, U0simple, C0.1, C0.2\n'
python3 checkers/local_bricks/local_bricks_checker.py --random 1000 --n 16 --exhaustive-c02 8 --json-out certificates/generated/local_bricks_results.json | tee certificates/generated/LOCAL_BRICKS_RUN_OUTPUT.txt

printf '\n[4/4] Small-prime computational backtest\n'
python3 checkers/computational/small_prime_graham_checker.py --max-p 13 | tee certificates/generated/SMALL_PRIME_RUN_OUTPUT.txt
python3 checkers/computational/small_prime_graham_checker.py --json --max-p 13 > certificates/generated/small_prime_results.json

cat > certificates/generated/LAST_RUN_SUMMARY.txt <<'EOF'
All default executable certification checks passed.

Scope note: this repository provides executable finite-certificate checks for the local branch discipline of the manuscript, plus small-prime computational backtests. It is not a Lean/Coq formalization of the full theorem.
EOF

printf '\nAll default executable certification checks passed.\n'
