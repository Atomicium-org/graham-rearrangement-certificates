# Certificates and stored results

This folder stores historical certification outputs and reports.

- `GLOBAL_EXECUTABLE_CERTIFICATE.md` - human-readable global certificate.
- `GLOBAL_CERTIFICATE.json` - machine-readable global certificate.
- `FULL_RUN_OUTPUT.txt` - stored output of a complete run.
- `reports/` - detailed block reports.
- `results/` - stored JSON/TXT results.
- `generated/` - fresh outputs produced by `scripts/run_all.sh` or `make check`.

`generated/` is ignored by Git so local re-runs do not pollute commits.
