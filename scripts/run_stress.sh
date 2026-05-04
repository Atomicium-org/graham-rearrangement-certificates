#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p certificates/generated/stress

printf '[stress 1/3] R block\n'
python3 checkers/R/r_certificate_checker.py --random 1000 --n 22 --exhaustive-n 12 | tee certificates/generated/stress/R_STRESS_OUTPUT.txt
python3 checkers/R/r_certificate_checker.py --json --random 1000 --n 22 --exhaustive-n 12 > certificates/generated/stress/R_stress_results.json

printf '\n[stress 2/3] C0.3 block\n'
python3 checkers/C03/c03_certificate_checker.py --random 10000 --max-coord 3 | tee certificates/generated/stress/C03_STRESS_OUTPUT.txt
python3 checkers/C03/c03_certificate_checker.py --json --random 10000 --max-coord 3 > certificates/generated/stress/C03_stress_results.json

printf '\n[stress 3/3] Remaining local bricks\n'
python3 checkers/local_bricks/local_bricks_checker.py --random 40000 --n 18 --exhaustive-c02 8 --json-out certificates/generated/stress/local_bricks_stress_results.json | tee certificates/generated/stress/LOCAL_BRICKS_STRESS_OUTPUT.txt

printf '\nAll stress checks passed.\n'
