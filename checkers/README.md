# Checkers

This folder contains executable audit harnesses for the local proof blocks.

- `R/` - restored-edge trace and shortcut checker.
- `C03/` - `C0.3` branch discipline checker.
- `local_bricks/` - combined checker for `H0-B+`, `U0simple`, `C0.1`, `C0.2`.
- `computational/` - small-prime backtests for the conjecture itself.

Run all default checks from the repository root:

```bash
bash scripts/run_all.sh
```

Scope warning: these are finite-certificate checkers and computational tests,
not a full proof assistant formalization.
