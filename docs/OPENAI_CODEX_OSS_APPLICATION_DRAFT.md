# Draft: OpenAI Codex for Open Source application note

Use this only after the repository is public, reproducible, and has a clean
README.

## Repository description

This repository provides an open-source, reproducible certificate-checking
framework for a proof candidate around Graham's rearrangement conjecture / Erdős
#475, a problem in additive combinatorics.

The project includes a mathematical manuscript, finite local-branch checkers,
small-prime computational backtests, and a CI-ready certification script.

## Why this qualifies as open source

- Public repository.
- MIT-licensed code.
- CC BY 4.0 manuscript.
- Reproducible checks through `bash scripts/run_all.sh`.
- Clear roadmap for extending the checkers and improving proof auditability.

## Intended use of ChatGPT Pro / Codex / API credits

- Maintain and improve the finite certificate checkers.
- Add schema validation for certificate objects.
- Expand negative tests and stress tests.
- Improve documentation for external mathematical reviewers.
- Explore related additive-combinatorics problems using the same certificate
  framework.

## Recommended wording

Do not write: "I solved Erdős #475."

Prefer:

> I maintain an open-source mathematical verification project around a candidate
> certificate-based proof of Graham's rearrangement conjecture / Erdős #475.
> The repository provides reproducible scripts for local proof-branch checking
> and a roadmap toward broader certificate-based verification in additive
> combinatorics.
