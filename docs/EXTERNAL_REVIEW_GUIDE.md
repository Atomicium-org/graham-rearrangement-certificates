# External review guide

This project should be reviewed as a **proof candidate with executable local
certification**.

The useful question is not only whether the scripts pass. The useful question is:

```text
Does every mathematical branch of the manuscript necessarily produce a finite
certificate accepted by the appropriate checker?
```

## Priority audit targets

1. **Visible description `Vis`**
   - Does it contain every datum needed by the local predicates?
   - Are any geometric or cyclic facts used later but absent from `Vis`?

2. **The `R` block**
   - Is every transition certificate a genuinely finite tuple?
   - Is `Car(T)` computed only from explicit fields?
   - Can an intermediate transition depend on the trace shadow without being
     detected by `Car(T)`?

3. **The `C0.3` block**
   - Does perfect neutrality really imply a contractible segment?
   - Can normalization hide a non-trivial obstruction?
   - Are all visible triggers correctly routed?

4. **The remaining local bricks**
   - `H0-B+`: does every destroyed germ yield a classified exit or proper transfer?
   - `U0simple`: is every transfer to `C0` non-circular?
   - `C0.1`: does every balanced proper sub-composite descend?
   - `C0.2`: does uncrossing always decrease the advertised coordinate or classify
     the failure?

5. **Global reassembly**
   - Are classified exits really contradictory to the minimal counterexample?
   - Is the finite state graph used without hidden infinitary assumptions?

## Minimal reproduction command

```bash
bash scripts/run_all.sh
```

## Stronger stress command

```bash
bash scripts/run_stress.sh
```

## Suggested reviewer output

A useful review should state one of:

- the proof candidate fails at a specific lemma/branch, with an explicit reason;
- the semantic bridge from manuscript to finite certificate is incomplete at a
  specific point;
- the branch contracts appear sound, but further formalization is needed;
- the manuscript can be strengthened into a formal proof with specified edits.
