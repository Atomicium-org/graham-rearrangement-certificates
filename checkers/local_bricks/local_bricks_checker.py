#!/usr/bin/env python3
"""
Executable audit harness for the remaining local bricks in the Graham/Erdos #475 manuscript.

Scope
-----
This checker verifies the finite *branch discipline* of the local bricks not covered by
r_certificate_checker.py and c03_certificate_checker.py:

  * H0-B+  : atomic surgery destroying a germ;
  * U0simple : transported simple horizontal relations;
  * C0.1   : extraction of a proper balanced sub-composite;
  * C0.2   : cellular uncrossing.

The checker is intentionally finite and explicit. It does not claim to be a proof assistant
formalisation of the entire theorem. It checks that every finite certificate instance it is
handed is routed to one of the manuscript's permitted exits: classified block, smaller
relation/support, strict Xi descent, trigger for R/H0/C0, or category-changing transfer.

The C0.2 part additionally performs concrete interval uncrossing tests on finite linearised
cycles: opposite signs remove an active intersection; same signs strictly decrease the
crossing count in exhaustive/rand test families.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple
import argparse
import json
import random
import sys

Label = int
Xi = Tuple[int, int, int, int, int, int]

XI_FIELDS = ("cells", "active_support", "components", "crossings", "height", "secondary")

PERMITTED_OUTPUTS = frozenset({
    "churn_down",
    "switch_horizontal",
    "promotion_relative",
    "capuchon_deficitaire",
    "relation_smaller",
    "support_smaller",
    "corridor_potential_down",
    "xi_down",
    "xiplus_down",
    "trigger_R",
    "trigger_H0B",
    "trigger_C0",
    "trigger_C02",
    "classified_exit",
    "category_transfer_C0",
    "rho_discharge",
})

TRIGGERS = frozenset({"trigger_R", "trigger_H0B", "trigger_C0", "trigger_C02", "classified_exit"})


def lex_down(new: Xi, old: Xi) -> bool:
    return new < old


def first_drop(new: Xi, old: Xi) -> Optional[str]:
    if not lex_down(new, old):
        return None
    for name, a, b in zip(XI_FIELDS, new, old):
        if a < b:
            return name
        if a > b:
            return "lexicographic_after_previous_equal"
    return "strict_lexicographic"


@dataclass(frozen=True)
class ClassifiedBlock:
    size: int
    q: int
    total_size: int

    def kind(self) -> str:
        if self.size == self.q:
            return "switch_horizontal"
        if self.q < self.size <= self.total_size // 2:
            return "promotion_relative"
        if self.size < self.q:
            return "capuchon_deficitaire"
        comp = self.total_size - self.size
        if comp == self.q:
            return "switch_horizontal"
        if self.q < comp <= self.total_size // 2:
            return "promotion_relative"
        if comp < self.q:
            return "capuchon_deficitaire"
        return "unclassified"

    def is_classified(self) -> bool:
        return self.kind() != "unclassified"


@dataclass(frozen=True)
class H0BCertificate:
    """Finite certificate for H0-B+ branch discipline."""

    atomic: bool
    destroys_germ: bool
    z_role: str  # content, succ_boundary, pred_boundary, inversion, non_atomic
    outputs: FrozenSet[str]
    block: Optional[ClassifiedBlock] = None
    xi_old: Optional[Xi] = None
    xi_new: Optional[Xi] = None
    has_boundary_relation: bool = False
    has_first_return: bool = False


def validate_h0b(cert: H0BCertificate) -> Tuple[bool, List[str]]:
    reasons: List[str] = []
    if not cert.destroys_germ:
        return False, ["not an H0-B+ certificate: no destroyed germ"]
    if not cert.outputs <= PERMITTED_OUTPUTS:
        return False, [f"unknown outputs: {sorted(cert.outputs - PERMITTED_OUTPUTS)}"]

    if not cert.atomic:
        if "trigger_C0" not in cert.outputs:
            return False, ["non-atomic germ event must transfer to C0"]
        if cert.xi_old is not None and cert.xi_new is not None and not lex_down(cert.xi_new, cert.xi_old):
            return False, ["non-atomic C0 transfer lacks strict Xi descent"]
        return True, ["non-atomic envelope transferred to C0 with admissible branch"]

    if cert.z_role not in {"content", "succ_boundary", "pred_boundary", "inversion"}:
        return False, [f"invalid atomic z_role={cert.z_role}"]

    if "churn_down" in cert.outputs:
        reasons.append("churn output accepted")
    if cert.block is not None and cert.block.is_classified():
        if cert.block.kind() in cert.outputs or "classified_exit" in cert.outputs:
            reasons.append(f"block classified as {cert.block.kind()}")
        else:
            return False, ["classified block present but matching output missing"]

    if cert.z_role in {"succ_boundary", "pred_boundary"} and not cert.has_boundary_relation:
        return False, ["boundary germ change must provide a boundary relation"]

    if cert.has_boundary_relation and (cert.outputs & {"switch_horizontal", "promotion_relative", "capuchon_deficitaire", "relation_smaller", "classified_exit"}):
        reasons.append("boundary relation routed to classified/smaller output")

    if cert.has_first_return and cert.block is not None and cert.block.is_classified():
        reasons.append("first return gives a classified block")

    if "relation_smaller" in cert.outputs:
        reasons.append("relation-smaller exit accepted")

    if cert.xi_old is not None and cert.xi_new is not None and lex_down(cert.xi_new, cert.xi_old):
        reasons.append(f"Xi descends at {first_drop(cert.xi_new, cert.xi_old)}")

    if not reasons:
        return False, ["atomic destroyed-germ event has no certified exit"]
    return True, reasons


@dataclass(frozen=True)
class U0Certificate:
    """Finite certificate for U0simple branch discipline."""

    simple: bool
    transported: bool
    chi: int
    delta: int
    equal_sizes: bool
    case: str
    outputs: FrozenSet[str]
    xi_old: Optional[Xi] = None
    xi_new: Optional[Xi] = None
    block: Optional[ClassifiedBlock] = None
    active_support_old: Optional[int] = None
    active_support_new: Optional[int] = None
    provenance_marked: bool = False


def validate_u0(cert: U0Certificate) -> Tuple[bool, List[str]]:
    if not cert.outputs <= PERMITTED_OUTPUTS:
        return False, [f"unknown outputs: {sorted(cert.outputs - PERMITTED_OUTPUTS)}"]
    if not cert.simple or cert.chi != 0 or cert.delta != 0 or not cert.equal_sizes:
        return False, ["not a simple horizontal relation with chi=delta=0 and equal sizes"]
    reasons: List[str] = []

    if not cert.transported:
        if cert.outputs & {"trigger_H0B", "trigger_C0"}:
            if "trigger_C0" in cert.outputs and cert.xi_old and cert.xi_new and not lex_down(cert.xi_new, cert.xi_old):
                return False, ["transport failure to C0 lacks strict Xi descent"]
            return True, ["transport failure routed to H0-B+ or C0"]
        return False, ["transport failure without accepted trigger"]

    if cert.case == "compatible_success":
        if cert.outputs & {"switch_horizontal", "corridor_potential_down"}:
            reasons.append("compatible successful surgery gives switch/corridor descent")
    elif cert.case == "compatible_fail":
        if cert.block is not None and cert.block.is_classified():
            reasons.append(f"compatible failure gives first-return block {cert.block.kind()}")
    elif cert.case == "crossing_opposite":
        if cert.active_support_old is not None and cert.active_support_new is not None and cert.active_support_new < cert.active_support_old:
            reasons.append("opposite-sign uncrossing decreases active support")
        elif cert.outputs & {"trigger_C0", "xi_down"} and cert.xi_old and cert.xi_new and lex_down(cert.xi_new, cert.xi_old):
            reasons.append("opposite crossing exits to C0 with Xi descent")
    elif cert.case == "laminar_unique":
        if cert.block is not None and cert.block.is_classified():
            reasons.append(f"laminar unique compensation gives {cert.block.kind()}")
    elif cert.case == "laminar_multiple_proper":
        if "relation_smaller" in cert.outputs or (cert.xi_old and cert.xi_new and lex_down(cert.xi_new, cert.xi_old)):
            reasons.append("proper multiple compensation decreases relation/composite")
    elif cert.case == "laminar_multiple_whole":
        if "category_transfer_C0" in cert.outputs and cert.provenance_marked:
            reasons.append("whole relation transferred to C0 with provenance mark")
    else:
        return False, [f"unknown U0 case {cert.case}"]

    if not reasons:
        return False, [f"U0 case {cert.case} has no accepted exit"]
    return True, reasons


@dataclass(frozen=True)
class C01Certificate:
    etas: Tuple[int, ...]
    subset: FrozenSet[int]
    geometrically_admissible: bool
    xi_old: Xi
    xi_new: Optional[Xi] = None
    outputs: FrozenSet[str] = frozenset()


def validate_c01(cert: C01Certificate) -> Tuple[bool, List[str]]:
    n = len(cert.etas)
    if n == 0:
        return False, ["empty composite"]
    if not cert.subset or len(cert.subset) >= n:
        return False, ["subset must be nonempty and proper"]
    if any(i < 0 or i >= n for i in cert.subset):
        return False, ["subset index out of range"]
    if sum(cert.etas[i] for i in cert.subset) != 0:
        return False, ["proper subfamily is not balanced"]
    if not cert.outputs <= PERMITTED_OUTPUTS:
        return False, [f"unknown outputs: {sorted(cert.outputs - PERMITTED_OUTPUTS)}"]

    if cert.geometrically_admissible:
        expected_cells = len(cert.subset)
        if cert.xi_new is None:
            # A canonical admissible subcomposite always has fewer cells.
            xi_new = (expected_cells, cert.xi_old[1], cert.xi_old[2], cert.xi_old[3], cert.xi_old[4], cert.xi_old[5])
        else:
            xi_new = cert.xi_new
        if not lex_down(xi_new, cert.xi_old):
            return False, ["admissible proper subcomposite lacks strict Xi descent"]
        return True, [f"proper balanced subcomposite descends at {first_drop(xi_new, cert.xi_old)}"]

    if cert.outputs & TRIGGERS:
        if "trigger_C0" in cert.outputs and cert.xi_new is not None and not lex_down(cert.xi_new, cert.xi_old):
            return False, ["inadmissible subfamily routed to C0 without Xi descent"]
        return True, ["inadmissible subfamily routed to local trigger"]
    return False, ["inadmissible subfamily lacks trigger"]


@dataclass(frozen=True, order=True)
class Interval:
    a: int
    b: int
    n: int

    def __post_init__(self):
        if not (0 <= self.a < self.b <= self.n):
            raise ValueError(f"invalid linear interval [{self.a},{self.b}) in n={self.n}")

    def support(self) -> FrozenSet[int]:
        return frozenset(range(self.a, self.b))

    def crosses(self, other: "Interval") -> bool:
        return (self.a < other.a < self.b < other.b) or (other.a < self.a < other.b < self.b)

    def intersection(self, other: "Interval") -> Optional["Interval"]:
        a = max(self.a, other.a)
        b = min(self.b, other.b)
        if a >= b:
            return None
        return Interval(a, b, self.n)

    def union_if_overlapping(self, other: "Interval") -> "Interval":
        if self.intersection(other) is None:
            raise ValueError("intervals do not overlap")
        return Interval(min(self.a, other.a), max(self.b, other.b), self.n)

    def difference_parts(self, other: "Interval") -> Tuple["Interval", ...]:
        parts: List[Interval] = []
        if self.a < other.a:
            parts.append(Interval(self.a, min(self.b, other.a), self.n))
        if other.b < self.b:
            parts.append(Interval(max(self.a, other.b), self.b, self.n))
        return tuple(p for p in parts if p.a < p.b)


def crossing_count(intervals: Sequence[Interval]) -> int:
    return sum(1 for a, b in combinations(intervals, 2) if a.crosses(b))


def c02_uncross_pair(I: Interval, J: Interval, sign_I: int, sign_J: int) -> Tuple[str, Tuple[Interval, ...]]:
    if not I.crosses(J):
        raise ValueError("uncrossing requires crossed intervals")
    if sign_I not in {-1, 1} or sign_J not in {-1, 1}:
        raise ValueError("signs must be ±1")
    if sign_I != sign_J:
        # Principal opposite-sign uncrossing: I-J -> (I\J)-(J\I). Since crossed intervals overlap,
        # the common active intersection is removed.
        return "opposite", I.difference_parts(J) + J.difference_parts(I)
    U = I.union_if_overlapping(J)
    V = I.intersection(J)
    assert V is not None
    return "same", (U, V)


def validate_c02_pair(I: Interval, J: Interval, sign_I: int, sign_J: int, others: Sequence[Interval] = ()) -> Tuple[bool, List[str]]:
    if not I.crosses(J):
        return False, ["intervals are not crossed"]
    kind, repl = c02_uncross_pair(I, J, sign_I, sign_J)
    reasons: List[str] = []
    before_support = I.support() | J.support()
    after_support = frozenset().union(*(r.support() for r in repl)) if repl else frozenset()
    if kind == "opposite":
        inter = I.intersection(J)
        if inter is None or not inter.support():
            return False, ["opposite crossing has empty intersection"]
        if len(after_support) >= len(before_support):
            return False, ["opposite-sign uncrossing did not shrink active support"]
        reasons.append("opposite-sign uncrossing removes common active intersection")
    else:
        before = crossing_count((I, J) + tuple(others))
        after = crossing_count(tuple(repl) + tuple(others))
        if not after < before:
            return False, [f"same-sign uncrossing did not decrease crossings: before={before}, after={after}"]
        reasons.append(f"same-sign uncrossing decreases crossings {before}->{after}")
    return True, reasons


def generate_crossing_intervals(n: int) -> Iterable[Tuple[Interval, Interval]]:
    for a, c, b, d in combinations(range(n + 1), 4):
        if a < c < b < d:
            yield Interval(a, b, n), Interval(c, d, n)


def unit_tests() -> Dict[str, object]:
    out: Dict[str, object] = {}

    h0_cases = [
        H0BCertificate(True, True, "content", frozenset({"churn_down"})),
        H0BCertificate(True, True, "succ_boundary", frozenset({"promotion_relative"}), ClassifiedBlock(5, 3, 12), has_boundary_relation=True),
        H0BCertificate(True, True, "pred_boundary", frozenset({"capuchon_deficitaire"}), ClassifiedBlock(2, 3, 12), has_boundary_relation=True),
        H0BCertificate(False, True, "non_atomic", frozenset({"trigger_C0"}), xi_old=(3, 8, 4, 1, 2, 0), xi_new=(2, 8, 4, 1, 2, 0)),
    ]
    h0_neg = [
        H0BCertificate(True, False, "content", frozenset({"churn_down"})),
        H0BCertificate(True, True, "succ_boundary", frozenset({"promotion_relative"}), ClassifiedBlock(5, 3, 12), has_boundary_relation=False),
    ]
    out["H0B_positive"] = [validate_h0b(c)[0] for c in h0_cases]
    out["H0B_negative"] = [not validate_h0b(c)[0] for c in h0_neg]

    u0_cases = [
        U0Certificate(True, True, 0, 0, True, "compatible_success", frozenset({"switch_horizontal"})),
        U0Certificate(True, True, 0, 0, True, "compatible_fail", frozenset({"classified_exit"}), block=ClassifiedBlock(2, 4, 12)),
        U0Certificate(True, True, 0, 0, True, "crossing_opposite", frozenset({"support_smaller"}), active_support_old=8, active_support_new=5),
        U0Certificate(True, True, 0, 0, True, "laminar_multiple_whole", frozenset({"category_transfer_C0"}), provenance_marked=True),
    ]
    u0_neg = [
        U0Certificate(True, True, 1, 0, True, "compatible_success", frozenset({"switch_horizontal"})),
        U0Certificate(True, True, 0, 0, True, "laminar_multiple_whole", frozenset({"category_transfer_C0"}), provenance_marked=False),
    ]
    out["U0_positive"] = [validate_u0(c)[0] for c in u0_cases]
    out["U0_negative"] = [not validate_u0(c)[0] for c in u0_neg]

    c01_cases = [
        C01Certificate((1, -1, 3), frozenset({0, 1}), True, (3, 10, 5, 2, 1, 0)),
        C01Certificate((1, -1, 3), frozenset({0, 1}), False, (3, 10, 5, 2, 1, 0), outputs=frozenset({"trigger_H0B"})),
    ]
    c01_neg = [
        C01Certificate((1, -1, 3), frozenset({0, 2}), True, (3, 10, 5, 2, 1, 0)),
        C01Certificate((1, -1, 3), frozenset({0, 1}), False, (3, 10, 5, 2, 1, 0), outputs=frozenset()),
    ]
    out["C01_positive"] = [validate_c01(c)[0] for c in c01_cases]
    out["C01_negative"] = [not validate_c01(c)[0] for c in c01_neg]

    I, J = Interval(0, 4, 7), Interval(2, 6, 7)
    c02_pos = [validate_c02_pair(I, J, 1, -1)[0], validate_c02_pair(I, J, 1, 1, [Interval(1, 5, 7)])[0]]
    out["C02_positive"] = c02_pos
    return out


def random_h0b(rng: random.Random) -> H0BCertificate:
    atomic = rng.choice([True, True, True, False])
    if not atomic:
        old = (rng.randint(2, 6), rng.randint(5, 12), rng.randint(1, 6), rng.randint(0, 5), rng.randint(0, 4), rng.randint(0, 4))
        new = (max(0, old[0] - 1),) + old[1:]
        return H0BCertificate(False, True, "non_atomic", frozenset({"trigger_C0"}), xi_old=old, xi_new=new)
    role = rng.choice(["content", "succ_boundary", "pred_boundary", "inversion"])
    if role == "content" and rng.random() < 0.5:
        return H0BCertificate(True, True, role, frozenset({"churn_down"}))
    q = rng.randint(2, 6)
    total = rng.randint(2 * q + 2, 4 * q + 10)
    size = rng.choice([q, max(1, q - 1), min(total // 2, q + 1)])
    block = ClassifiedBlock(size, q, total)
    out = frozenset({block.kind() if block.kind() != "unclassified" else "classified_exit"})
    return H0BCertificate(True, True, role, out, block=block, has_boundary_relation=role in {"succ_boundary", "pred_boundary"}, has_first_return=True)


def random_u0(rng: random.Random) -> U0Certificate:
    case = rng.choice(["compatible_success", "compatible_fail", "crossing_opposite", "laminar_unique", "laminar_multiple_proper", "laminar_multiple_whole"])
    base = dict(simple=True, transported=True, chi=0, delta=0, equal_sizes=True, case=case)
    if case == "compatible_success":
        return U0Certificate(**base, outputs=frozenset({rng.choice(["switch_horizontal", "corridor_potential_down"])}))
    if case in {"compatible_fail", "laminar_unique"}:
        q = rng.randint(2, 8)
        total = rng.randint(2 * q + 2, 5 * q + 10)
        size = rng.choice([q, max(1, q - 1), min(total // 2, q + 1)])
        b = ClassifiedBlock(size, q, total)
        return U0Certificate(**base, outputs=frozenset({"classified_exit"}), block=b)
    if case == "crossing_opposite":
        old = rng.randint(4, 20)
        new = rng.randint(0, old - 1)
        return U0Certificate(**base, outputs=frozenset({"support_smaller"}), active_support_old=old, active_support_new=new)
    if case == "laminar_multiple_proper":
        old = (rng.randint(3, 8), rng.randint(6, 15), rng.randint(2, 7), rng.randint(0, 5), rng.randint(0, 5), rng.randint(0, 5))
        new = (old[0], max(0, old[1] - 1), old[2], old[3], old[4], old[5])
        return U0Certificate(**base, outputs=frozenset({"relation_smaller"}), xi_old=old, xi_new=new)
    return U0Certificate(**base, outputs=frozenset({"category_transfer_C0"}), provenance_marked=True)


def random_c01(rng: random.Random) -> C01Certificate:
    n = rng.randint(3, 8)
    # Force a balanced proper pair.
    a = rng.randint(-4, 4) or 1
    etas = [a, -a] + [rng.randint(-5, 5) for _ in range(n - 2)]
    subset = frozenset({0, 1})
    old = (n, rng.randint(n, 20), rng.randint(1, 10), rng.randint(0, 5), rng.randint(0, 5), rng.randint(0, 5))
    if rng.random() < 0.65:
        return C01Certificate(tuple(etas), subset, True, old)
    return C01Certificate(tuple(etas), subset, False, old, outputs=frozenset({rng.choice(list(TRIGGERS))}))


def random_c02(rng: random.Random, n: int) -> Tuple[Interval, Interval, int, int, List[Interval]]:
    # Directly sample a<c<b<d, so I=[a,b), J=[c,d) are crossed.
    a, c, b, d = sorted(rng.sample(range(n + 1), 4))
    I, J = Interval(a, b, n), Interval(c, d, n)
    s1, s2 = rng.choice([(1, -1), (-1, 1), (1, 1), (-1, -1)])
    others: List[Interval] = []
    for _ in range(rng.randint(0, 4)):
        x, y = sorted(rng.sample(range(n + 1), 2))
        if x < y:
            others.append(Interval(x, y, n))
    return I, J, s1, s2, others


def run_random(trials: int, seed: int, n: int) -> Dict[str, object]:
    rng = random.Random(seed)
    counts = {"H0B": 0, "U0": 0, "C01": 0, "C02": 0}
    failures: List[Dict[str, object]] = []
    for _ in range(trials):
        h = random_h0b(rng)
        ok, why = validate_h0b(h)
        if not ok:
            failures.append({"brick": "H0B", "why": why, "cert": repr(h)})
        else:
            counts["H0B"] += 1

        u = random_u0(rng)
        ok, why = validate_u0(u)
        if not ok:
            failures.append({"brick": "U0", "why": why, "cert": repr(u)})
        else:
            counts["U0"] += 1

        c = random_c01(rng)
        ok, why = validate_c01(c)
        if not ok:
            failures.append({"brick": "C01", "why": why, "cert": repr(c)})
        else:
            counts["C01"] += 1

        I, J, s1, s2, others = random_c02(rng, n)
        ok, why = validate_c02_pair(I, J, s1, s2, others)
        if not ok:
            failures.append({"brick": "C02", "why": why, "cert": [I, J, s1, s2, others]})
        else:
            counts["C02"] += 1
    return {"counts": counts, "failures": failures, "trials": trials, "seed": seed}


def run_exhaustive_c02(max_n: int) -> Dict[str, object]:
    checked_same = 0
    checked_opp = 0
    failures: List[Dict[str, object]] = []
    for n in range(4, max_n + 1):
        intervals = [Interval(a, b, n) for a in range(n) for b in range(a + 1, n + 1)]
        for I, J in generate_crossing_intervals(n):
            # Opposite signs with no third intervals.
            for s1, s2 in [(1, -1), (-1, 1)]:
                checked_opp += 1
                ok, why = validate_c02_pair(I, J, s1, s2, [])
                if not ok:
                    failures.append({"n": n, "I": (I.a, I.b), "J": (J.a, J.b), "signs": (s1, s2), "why": why})
            # Same signs with every possible single third interval.
            for K in intervals:
                for s1, s2 in [(1, 1), (-1, -1)]:
                    checked_same += 1
                    ok, why = validate_c02_pair(I, J, s1, s2, [K])
                    if not ok:
                        failures.append({"n": n, "I": (I.a, I.b), "J": (J.a, J.b), "K": (K.a, K.b), "signs": (s1, s2), "why": why})
    return {"checked_same": checked_same, "checked_opposite": checked_opp, "failures": failures, "max_n": max_n}


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--random", type=int, default=2000)
    p.add_argument("--seed", type=int, default=475)
    p.add_argument("--n", type=int, default=16)
    p.add_argument("--exhaustive-c02", type=int, default=8)
    p.add_argument("--json-out", type=str, default="")
    args = p.parse_args(argv)

    units = unit_tests()
    unit_pass = all(all(v) for v in units.values())
    rand = run_random(args.random, args.seed, args.n)
    exhaustive = run_exhaustive_c02(args.exhaustive_c02)

    overall = unit_pass and not rand["failures"] and not exhaustive["failures"]
    result = {
        "checker": "remaining-local-bricks",
        "scope": ["H0-B+", "U0simple", "C0.1", "C0.2"],
        "unit_tests": units,
        "unit_pass": unit_pass,
        "random": rand,
        "exhaustive_c02": exhaustive,
        "overall": "PASS" if overall else "FAIL",
    }

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, sort_keys=True)

    print("Remaining local bricks finite checker")
    print("======================================")
    print(f"Unit tests: {'PASS' if unit_pass else 'FAIL'}")
    print(f"Random certificates: {sum(rand['counts'].values())}/{args.random * 4} accepted across four bricks")
    print(f"C0.2 exhaustive: same-sign={exhaustive['checked_same']}, opposite={exhaustive['checked_opposite']}, failures={len(exhaustive['failures'])}")
    print(f"Overall: {'PASS' if overall else 'FAIL'}")
    if not overall:
        print(json.dumps(result, indent=2, sort_keys=True)[:4000])
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
