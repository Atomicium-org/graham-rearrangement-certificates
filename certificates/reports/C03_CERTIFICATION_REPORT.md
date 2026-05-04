# C0.3 finite branch certification report

## Object checked

This report accompanies `c03_certificate_checker.py`, an executable audit harness for the local block **C0.3: successful global surgery and renormalisation** in the Graham / Erdős #475 manuscript.

The checker models a C0.3 outcome as a finite certificate containing:

- an initial configuration `K`;
- a raw post-surgery configuration;
- a normalised configuration `K''`;
- optional visible triggers;
- an optional contraction certificate for perfect neutrality.

The visible class records the registers used in the manuscript:

- block;
- cycle edges;
- germs;
- active cells;
- boundaries;
- active support;
- frontier relations;
- envelopes;
- provenance marks.

The refined potential is encoded as

```text
Xi+ = (Xi, spectrum, germ_count, d_cert, iota)
Xi  = (cells, active_support, components, crossings, height, secondary)
```

## Branch discipline checked

For each synthetic C0.3 certificate, the checker requires at least one valid conclusion among the four families used by the manuscript.

### 1. Direct descent

The checker verifies lexicographic descent of either `Xi` or `Xi+`, and records the first coordinate where the descent occurs.

### 2. Visible trigger

The checker validates the following triggers:

| Trigger | Required target |
|---|---|
| edge trace | `R` |
| destroyed germ | `H0-B+` |
| proper non-atomic envelope | `C0` with `Xi' < Xi` |
| first return | classified zero-sum block |
| boundary relation | classified zero-sum block |

For the `proper_nonatomic_envelope` case, the checker refuses the trigger unless a sub-potential is supplied and satisfies `Xi' < Xi`.

### 3. Detectable neutrality

If no strict descent occurs but the complete visible class changes, the checker maps the changed register to the appropriate local target:

| Changed visible register | Target |
|---|---|
| cycle edges | `R` |
| germs | `H0-B+` |
| active cells / envelopes / active support | `C0` |
| boundaries / frontier relations / block | classified exit |
| provenance | rho discharge |

### 4. Perfect neutrality

If the visible class and `Xi+` are unchanged, the checker requires a finite contraction certificate.

The contraction certificate verifies:

- same visible class at both ends of the neutral segment;
- the declared minimality measure strictly decreases after contraction;
- neighbouring transitions remain stable with respect to the visible fields they read.

## Run result

```text
C0.3 finite branch checker
==========================
Unit tests: PASS (17 positive cases, 2 negative controls)
Random certificates: 2000/2000 passed
Exhaustive Xi descents: 2916 checked, 0 failed
Overall: PASS

Scope: This checks the finite branch discipline of C0.3; it is not a full formal proof of Erdos #475.
```

## Negative controls

The checker includes failing controls to ensure it does not accept invalid C0.3 branches:

1. perfect neutrality with no contraction certificate;
2. non-atomic envelope trigger without a certified `Xi' < Xi` descent.

Both are rejected.

## Interpretation

This checker strengthens the audit status of C0.3: the main alternatives of the lemma are now represented as finite, executable branch checks.

It does **not** prove the full conjecture by itself. Its purpose is narrower:

> prevent the C0.3 proof branch from hiding an unclassified no-descent/no-trigger/no-contraction case.

In the full repository this checker is combined with the `R` checker and the remaining-local-bricks checker. The remaining audit question is the semantic bridge from manuscript cases to finite certificates.
