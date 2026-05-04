# Final pre-publication audit

Date: 2026-05-04

## Mechanical status

- ZIP source tree inspected.
- Python files compile with `python3 -m py_compile`.
- `bash scripts/run_all.sh` completes and ends with `All default executable certification checks passed.`
- `bash scripts/run_stress.sh` completes and ends with `All stress checks passed.`
- LaTeX source compiles to a 54-page PDF with no undefined references and no hyperref PDF-string warnings.
- PDF was rendered to images for visual spot-checking of key pages.
- Stored JSON certificate outputs are valid JSON.
- Git dry-run staging contains no `__pycache__`, `.pyc`, LaTeX auxiliary files, or `certificates/generated/` outputs.

## Corrections applied during the final audit

- Optimised the synthetic random-orbit generator in the `R` checker so the default CI run is fast and reproducible.
- Recompiled the manuscript after cleaning section headings that produced hyperref warnings.
- Updated certificate reports so they are consistent with the full package, not only with the earlier `R`/`C0.3` subset.
- Replaced stale package-manifest entries that listed generated files and Python cache files.
- Updated the global certificate to reference `bash scripts/run_all.sh` and the current four-part default run.

## Current default run

```text
All default executable certification checks passed.
```

## Current stress run

```text
All stress checks passed.
```

## Scope warning

The package is ready for public audit as a proof candidate with executable finite local certification. It is not a Lean/Coq formalization and should not be advertised as a peer-reviewed or formally accepted proof. The main mathematical audit target remains the semantic bridge from manuscript branches to finite certificates.
