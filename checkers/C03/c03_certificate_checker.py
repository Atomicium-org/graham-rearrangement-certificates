#!/usr/bin/env python3
"""
Finite branch checker for the C0.3 block in the Graham/Erdos #475 manuscript.

Scope
-----
This executable audit harness checks the *finite branch discipline* claimed in
C0.3 (global successful surgery and renormalisation): every certified C0.3
outcome must fall into at least one of the following mutually auditable families:

1. strict descent of Xi or Xi+;
2. visible trigger: edge trace, destroyed germ, proper non-atomic envelope,
   first return, boundary relation;
3. detectable neutrality: a visible register changes and is routed to R,
   H0-B+, C0, a classified exit, or rho discharge;
4. perfect neutrality: same complete visible class and same Xi+, together with
   a finite contraction certificate showing that the neutral segment can be
   removed without changing the visible endpoints.

This is NOT a full formal proof of Erdős #475. It is an executable consistency
checker for the finite-certificate language of C0.3. It is meant to accompany,
not replace, a human or proof-assistant verification of the local lemmas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set, Tuple
import argparse
import json
import random

Label = int
XiTuple = Tuple[int, int, int, int, int, int]

XI_FIELDS = ("cells", "active_support", "components", "crossings", "height", "secondary")
VISIBLE_FIELDS = (
    "block",
    "cycle_edges",
    "germs",
    "active_cells",
    "boundaries",
    "active_support",
    "frontier_relations",
    "envelopes",
    "provenance",
)


@dataclass(frozen=True, order=True)
class Edge:
    tail: Label
    head: Label

    def support(self) -> FrozenSet[Label]:
        return frozenset({self.tail, self.head})

    def as_tuple(self) -> Tuple[Label, Label]:
        return (self.tail, self.head)


@dataclass(frozen=True, order=True)
class Germ:
    pred: Label
    label: Label
    succ: Label

    def support(self) -> FrozenSet[Label]:
        return frozenset({self.pred, self.label, self.succ})


@dataclass(frozen=True, order=True)
class CellSig:
    name: str
    sign: int = 0
    support: FrozenSet[Label] = frozenset()
    eta: int = 0
    atomic: bool = True


@dataclass(frozen=True, order=True)
class EnvelopeSig:
    name: str
    support: FrozenSet[Label] = frozenset()
    cell_count: int = 1
    globally_admissible: bool = True
    horizontal: bool = True

    @property
    def non_atomic(self) -> bool:
        return self.cell_count != 1


@dataclass(frozen=True)
class VisibleClass:
    """Complete finite visible description used by C0.3.

    The checker treats equality of this object as equality of visible class after
    canonical sorting. Every local predicate checked here is a function of these
    fields.
    """

    block: FrozenSet[Label] = frozenset()
    cycle_edges: FrozenSet[Edge] = frozenset()
    germs: FrozenSet[Germ] = frozenset()
    active_cells: Tuple[CellSig, ...] = ()
    boundaries: FrozenSet[Label] = frozenset()
    active_support: FrozenSet[Label] = frozenset()
    frontier_relations: Tuple[Tuple[FrozenSet[Label], FrozenSet[Label]], ...] = ()
    envelopes: Tuple[EnvelopeSig, ...] = ()
    provenance: Tuple[str, ...] = ()

    def canonical(self) -> "VisibleClass":
        return VisibleClass(
            block=frozenset(self.block),
            cycle_edges=frozenset(self.cycle_edges),
            germs=frozenset(self.germs),
            active_cells=tuple(sorted(self.active_cells)),
            boundaries=frozenset(self.boundaries),
            active_support=frozenset(self.active_support),
            frontier_relations=tuple(sorted(self.frontier_relations)),
            envelopes=tuple(sorted(self.envelopes)),
            provenance=tuple(sorted(self.provenance)),
        )

    def diff_fields(self, other: "VisibleClass") -> FrozenSet[str]:
        a = self.canonical()
        b = other.canonical()
        diff: Set[str] = set()
        for field_name in VISIBLE_FIELDS:
            if getattr(a, field_name) != getattr(b, field_name):
                diff.add(field_name)
        return frozenset(diff)

    def visible_support(self) -> FrozenSet[Label]:
        s: Set[Label] = set(self.block) | set(self.boundaries) | set(self.active_support)
        for e in self.cycle_edges:
            s.update(e.support())
        for g in self.germs:
            s.update(g.support())
        for c in self.active_cells:
            s.update(c.support)
        for l, r in self.frontier_relations:
            s.update(l)
            s.update(r)
        for env in self.envelopes:
            s.update(env.support)
        return frozenset(s)


@dataclass(frozen=True, order=True)
class Potential:
    """Composite and refined potential used by C0.3."""

    xi: XiTuple
    spectrum: Tuple[int, ...] = ()
    germ_count: int = 0
    d_cert: int = 0
    iota: int = 0

    def xi_plus(self) -> Tuple[XiTuple, Tuple[int, ...], int, int, int]:
        return (self.xi, self.spectrum, self.germ_count, self.d_cert, self.iota)

    def first_xi_drop(self, other: "Potential") -> Optional[str]:
        """Return first Xi coordinate in which self<other, if Xi descends."""
        if self.xi < other.xi:
            for name, a, b in zip(XI_FIELDS, self.xi, other.xi):
                if a < b:
                    return name
                if a > b:
                    break
            return "lexicographic_Xi"
        return None

    def first_xiplus_drop(self, other: "Potential") -> Optional[str]:
        if self.xi_plus() < other.xi_plus():
            if self.xi < other.xi:
                return self.first_xi_drop(other)
            if self.spectrum < other.spectrum:
                return "spectrum"
            if self.germ_count < other.germ_count:
                return "germ_count"
            if self.d_cert < other.d_cert:
                return "d_cert"
            if self.iota < other.iota:
                return "iota"
            return "lexicographic_Xi_plus"
        return None


@dataclass(frozen=True)
class Config:
    name: str
    visible: VisibleClass
    potential: Potential


@dataclass(frozen=True)
class ClassifiedBlock:
    size: int
    q: int
    total_size: int

    def classification(self) -> str:
        if self.size == self.q:
            return "switch_horizontal"
        if self.q < self.size <= self.total_size // 2:
            return "promotion_relative"
        if self.size < self.q:
            return "capuchon_deficitaire"
        # In the manuscript the candidate is balanced by replacing B0 by its
        # complement if necessary. This branch means the checker was handed an
        # unbalanced representative.
        comp = self.total_size - self.size
        if comp == self.q:
            return "switch_horizontal_after_complement"
        if self.q < comp <= self.total_size // 2:
            return "promotion_relative_after_complement"
        if comp < self.q:
            return "capuchon_deficitaire_after_complement"
        return "unclassified_block_size"

    def is_classified(self) -> bool:
        return self.classification() != "unclassified_block_size"


@dataclass(frozen=True)
class VisibleTrigger:
    kind: str
    support: FrozenSet[Label] = frozenset()
    sub_potential: Optional[Potential] = None
    block: Optional[ClassifiedBlock] = None
    envelope: Optional[EnvelopeSig] = None


@dataclass(frozen=True)
class SegmentTransition:
    """Finite transition used only for contraction tests."""

    source: VisibleClass
    target: VisibleClass
    read_fields: FrozenSet[str] = frozenset(VISIBLE_FIELDS)
    name: str = "transition"

    def stable_under(self, replacement_source: VisibleClass, replacement_target: VisibleClass) -> bool:
        """A neighbour is stable if all fields it reads are unchanged."""
        src_diff = self.source.diff_fields(replacement_source)
        tgt_diff = self.target.diff_fields(replacement_target)
        return not (src_diff & self.read_fields) and not (tgt_diff & self.read_fields)


@dataclass(frozen=True)
class ContractionCertificate:
    """Finite certificate that a perfect-neutral segment can be contracted."""

    left_neighbour: Optional[SegmentTransition]
    right_neighbour: Optional[SegmentTransition]
    segment_start: VisibleClass
    segment_end: VisibleClass
    minimality_measure_before: int
    minimality_measure_after: int

    def verify(self) -> Tuple[bool, List[str]]:
        reasons: List[str] = []
        if self.segment_start.canonical() != self.segment_end.canonical():
            reasons.append("segment endpoints are not the same visible class")
        if self.minimality_measure_after >= self.minimality_measure_before:
            reasons.append("contraction does not shorten the declared minimality measure")
        if self.left_neighbour is not None:
            if not self.left_neighbour.stable_under(self.left_neighbour.source, self.segment_start):
                reasons.append("left neighbour is not stable under contraction")
        if self.right_neighbour is not None:
            if not self.right_neighbour.stable_under(self.segment_end, self.right_neighbour.target):
                reasons.append("right neighbour is not stable under contraction")
        return (len(reasons) == 0, reasons)


@dataclass(frozen=True)
class C03Certificate:
    name: str
    initial: Config
    raw_after_surgery: Config
    normalised: Config
    triggers: Tuple[VisibleTrigger, ...] = ()
    contraction: Optional[ContractionCertificate] = None


@dataclass(frozen=True)
class BranchConclusion:
    branch: str
    target: str
    detail: str


class C03CheckError(Exception):
    pass


def validate_trigger(trigger: VisibleTrigger, initial: Config) -> BranchConclusion:
    k = trigger.kind
    if k == "edge_trace":
        if not trigger.support:
            raise C03CheckError("edge_trace trigger has empty support")
        return BranchConclusion("visible_trigger", "R", "edge removed/restored or neutral edge trace detected")
    if k == "germ_destroyed":
        if not trigger.support:
            raise C03CheckError("germ_destroyed trigger has empty support")
        return BranchConclusion("visible_trigger", "H0-B+", "active germ destroyed")
    if k == "proper_nonatomic_envelope":
        if trigger.envelope is None or not trigger.envelope.non_atomic:
            raise C03CheckError("proper_nonatomic_envelope trigger lacks a non-atomic envelope")
        if trigger.sub_potential is None:
            raise C03CheckError("proper_nonatomic_envelope trigger lacks a sub-potential")
        drop = trigger.sub_potential.first_xi_drop(initial.potential)
        if drop is None:
            raise C03CheckError("proper_nonatomic_envelope does not certify Xi'<Xi")
        return BranchConclusion("visible_trigger", "C0", f"proper non-atomic envelope; Xi drops at {drop}")
    if k == "first_return":
        if trigger.block is None or not trigger.block.is_classified():
            raise C03CheckError("first_return trigger lacks a classified block")
        return BranchConclusion("visible_trigger", trigger.block.classification(), "first return gives zero-sum block")
    if k == "boundary_relation":
        if trigger.block is None or not trigger.block.is_classified():
            raise C03CheckError("boundary_relation trigger lacks a classified block")
        return BranchConclusion("visible_trigger", trigger.block.classification(), "boundary relation gives classified block")
    raise C03CheckError(f"unknown trigger kind {k!r}")


def classify_detectable_neutrality(diff: FrozenSet[str]) -> List[BranchConclusion]:
    conclusions: List[BranchConclusion] = []
    if "cycle_edges" in diff:
        conclusions.append(BranchConclusion("detectable_neutrality", "R", "visible edge register changed"))
    if "germs" in diff:
        conclusions.append(BranchConclusion("detectable_neutrality", "H0-B+", "visible germ register changed"))
    if "active_cells" in diff or "envelopes" in diff or "active_support" in diff:
        conclusions.append(BranchConclusion("detectable_neutrality", "C0", "visible cellular/support register changed"))
    if "boundaries" in diff or "frontier_relations" in diff or "block" in diff:
        conclusions.append(BranchConclusion("detectable_neutrality", "classified_exit", "visible boundary/block register changed"))
    if "provenance" in diff:
        conclusions.append(BranchConclusion("detectable_neutrality", "rho_discharge", "provenance mark changed"))
    return conclusions


def check_c03_certificate(cert: C03Certificate) -> Dict[str, object]:
    conclusions: List[BranchConclusion] = []
    errors: List[str] = []

    # 1. Direct Xi/Xi+ descent after normalisation.
    xi_drop = cert.normalised.potential.first_xi_drop(cert.initial.potential)
    if xi_drop is not None:
        conclusions.append(BranchConclusion("direct_descent", "Xi", f"Xi drops at {xi_drop}"))
    else:
        xip_drop = cert.normalised.potential.first_xiplus_drop(cert.initial.potential)
        if xip_drop is not None:
            conclusions.append(BranchConclusion("refined_descent", "Xi+", f"Xi+ drops at {xip_drop}"))

    # 2. Visible triggers.
    for trig in cert.triggers:
        try:
            conclusions.append(validate_trigger(trig, cert.initial))
        except C03CheckError as exc:
            errors.append(str(exc))

    # 3. Detectable neutrality if visible class changes without a direct drop.
    diff = cert.initial.visible.diff_fields(cert.normalised.visible)
    if diff:
        conclusions.extend(classify_detectable_neutrality(diff))

    # 4. Perfect neutrality: same visible class and same refined potential.
    if not diff and cert.normalised.potential.xi_plus() == cert.initial.potential.xi_plus() and not conclusions:
        if cert.contraction is None:
            errors.append("perfect neutrality branch lacks a contraction certificate")
        else:
            ok, reasons = cert.contraction.verify()
            if ok:
                conclusions.append(BranchConclusion("perfect_neutrality", "contraction", "same visible class and Xi+; segment contractible"))
            else:
                errors.extend(reasons)

    # A C0.3 branch is certified if at least one valid conclusion exists and no trigger/contraction error occurred.
    payload = {
        "name": cert.name,
        "visible_diff": sorted(diff),
        "conclusions": [c.__dict__ for c in conclusions],
        "errors": errors,
        "pass": bool(conclusions) and not errors,
    }
    return payload


def edge(a: int, b: int) -> Edge:
    return Edge(a, b)


def germ(a: int, b: int, c: int) -> Germ:
    return Germ(a, b, c)


def base_visible(seed: int = 0, n: int = 8) -> VisibleClass:
    labels = list(range(1, n + 1))
    cyc = frozenset(edge(labels[i], labels[(i + 1) % n]) for i in range(n))
    germs = frozenset(germ(labels[(i - 1) % n], labels[i], labels[(i + 1) % n]) for i in range(n))
    cell = CellSig("A", sign=1, support=frozenset({1, 2, 3}), eta=0, atomic=False)
    env = EnvelopeSig("E", support=frozenset({1, 2, 3, 4}), cell_count=2, globally_admissible=True)
    return VisibleClass(
        block=frozenset({1, 2, 3, 4}),
        cycle_edges=cyc,
        germs=germs,
        active_cells=(cell,),
        boundaries=frozenset({1, 4}),
        active_support=frozenset({1, 2, 3, 4}),
        frontier_relations=((frozenset({1, 2}), frozenset({3, 4})),),
        envelopes=(env,),
        provenance=(f"src{seed % 3}",),
    ).canonical()


def base_potential(xi: XiTuple = (3, 8, 5, 2, 2, 4), spectrum: Tuple[int, ...] = (4, 6)) -> Potential:
    return Potential(xi=xi, spectrum=spectrum, germ_count=2, d_cert=3, iota=10)


def config(name: str, vis: Optional[VisibleClass] = None, pot: Optional[Potential] = None) -> Config:
    return Config(name=name, visible=(vis or base_visible()), potential=(pot or base_potential()))


def with_visible_change(vis: VisibleClass, field_name: str) -> VisibleClass:
    if field_name == "cycle_edges":
        return VisibleClass(**{**vis.__dict__, "cycle_edges": frozenset(set(vis.cycle_edges) ^ {edge(100, 101)})}).canonical()
    if field_name == "germs":
        return VisibleClass(**{**vis.__dict__, "germs": frozenset(set(vis.germs) ^ {germ(100, 101, 102)})}).canonical()
    if field_name == "active_cells":
        return VisibleClass(**{**vis.__dict__, "active_cells": vis.active_cells + (CellSig("B", support=frozenset({5, 6}), atomic=False),)}).canonical()
    if field_name == "boundaries":
        return VisibleClass(**{**vis.__dict__, "boundaries": frozenset(set(vis.boundaries) ^ {99})}).canonical()
    if field_name == "active_support":
        return VisibleClass(**{**vis.__dict__, "active_support": frozenset(set(vis.active_support) ^ {99})}).canonical()
    if field_name == "frontier_relations":
        return VisibleClass(**{**vis.__dict__, "frontier_relations": vis.frontier_relations + ((frozenset({5}), frozenset({6})),)}).canonical()
    if field_name == "envelopes":
        return VisibleClass(**{**vis.__dict__, "envelopes": vis.envelopes + (EnvelopeSig("F", support=frozenset({5, 6}), cell_count=2),)}).canonical()
    if field_name == "provenance":
        return VisibleClass(**{**vis.__dict__, "provenance": vis.provenance + ("closed",)}).canonical()
    if field_name == "block":
        return VisibleClass(**{**vis.__dict__, "block": frozenset(set(vis.block) ^ {99})}).canonical()
    raise KeyError(field_name)


def make_cert_direct_descent() -> C03Certificate:
    init = config("K")
    norm = config("K_norm", pot=Potential(xi=(3, 7, 9, 9, 9, 9), spectrum=(4, 6), germ_count=2, d_cert=3, iota=10))
    return C03Certificate("direct_support_descent", init, norm, norm)


def make_cert_refined_descent() -> C03Certificate:
    init = config("K")
    norm = config("K_norm", pot=Potential(xi=init.potential.xi, spectrum=(3, 9), germ_count=2, d_cert=3, iota=10))
    return C03Certificate("spectrum_descent", init, norm, norm)


def make_cert_trigger(kind: str) -> C03Certificate:
    init = config("K")
    norm = config("K_norm")
    if kind == "edge_trace":
        trig = VisibleTrigger("edge_trace", support=frozenset({1, 2}))
    elif kind == "germ_destroyed":
        trig = VisibleTrigger("germ_destroyed", support=frozenset({1, 2, 3}))
    elif kind == "proper_nonatomic_envelope":
        sub = Potential(xi=(2, 8, 5, 2, 2, 4), spectrum=(4, 6), germ_count=2, d_cert=3, iota=10)
        trig = VisibleTrigger("proper_nonatomic_envelope", support=frozenset({1, 2}), sub_potential=sub, envelope=EnvelopeSig("sub", support=frozenset({1, 2}), cell_count=2))
    elif kind == "first_return":
        trig = VisibleTrigger("first_return", support=frozenset({1, 2, 3}), block=ClassifiedBlock(size=3, q=4, total_size=10))
    elif kind == "boundary_relation":
        trig = VisibleTrigger("boundary_relation", support=frozenset({1, 2, 3, 4}), block=ClassifiedBlock(size=4, q=4, total_size=10))
    else:
        raise KeyError(kind)
    return C03Certificate(f"trigger_{kind}", init, norm, norm, triggers=(trig,))


def make_cert_detectable(field_name: str) -> C03Certificate:
    init = config("K")
    changed = with_visible_change(init.visible, field_name)
    norm = config("K_norm", vis=changed, pot=init.potential)
    return C03Certificate(f"detectable_{field_name}", init, norm, norm)


def make_cert_perfect_neutrality() -> C03Certificate:
    init = config("K")
    norm = config("K_norm", vis=init.visible, pot=init.potential)
    left = SegmentTransition(source=with_visible_change(init.visible, "provenance"), target=init.visible, read_fields=frozenset(VISIBLE_FIELDS), name="left")
    right = SegmentTransition(source=norm.visible, target=with_visible_change(init.visible, "boundaries"), read_fields=frozenset(VISIBLE_FIELDS), name="right")
    contraction = ContractionCertificate(
        left_neighbour=left,
        right_neighbour=right,
        segment_start=init.visible,
        segment_end=norm.visible,
        minimality_measure_before=5,
        minimality_measure_after=3,
    )
    return C03Certificate("perfect_neutrality_contractible", init, norm, norm, contraction=contraction)


def run_unit_tests() -> Dict[str, object]:
    certs = [
        make_cert_direct_descent(),
        make_cert_refined_descent(),
        make_cert_trigger("edge_trace"),
        make_cert_trigger("germ_destroyed"),
        make_cert_trigger("proper_nonatomic_envelope"),
        make_cert_trigger("first_return"),
        make_cert_trigger("boundary_relation"),
        make_cert_perfect_neutrality(),
    ]
    for field in VISIBLE_FIELDS:
        certs.append(make_cert_detectable(field))

    results = [check_c03_certificate(c) for c in certs]
    failures = [r for r in results if not r["pass"]]
    if failures:
        raise AssertionError(f"unit test failures: {failures}")

    # Negative controls: these must fail.
    init = config("K")
    bad_perfect = C03Certificate("bad_perfect_no_contraction", init, init, init)
    bad_env = C03Certificate(
        "bad_nonatomic_no_drop",
        init,
        init,
        init,
        triggers=(VisibleTrigger("proper_nonatomic_envelope", support=frozenset({1}), sub_potential=init.potential, envelope=EnvelopeSig("bad", support=frozenset({1}), cell_count=2)),),
    )
    negatives = [check_c03_certificate(bad_perfect), check_c03_certificate(bad_env)]
    if any(r["pass"] for r in negatives):
        raise AssertionError(f"negative control passed unexpectedly: {negatives}")

    return {
        "positive_cases": len(results),
        "negative_controls": len(negatives),
        "sample_results": results[:5],
        "negative_samples": negatives,
    }


def random_xi(rng: random.Random) -> XiTuple:
    return tuple(rng.randint(0, 6) for _ in range(6))  # type: ignore[return-value]


def make_random_cert(rng: random.Random, idx: int) -> C03Certificate:
    branch = rng.choice(["xi", "xip", "trigger", "detectable", "perfect"])
    vis = base_visible(seed=idx, n=8)
    xi = random_xi(rng)
    # Avoid the all-zero tuple when constructing descents.
    if xi == (0, 0, 0, 0, 0, 0):
        xi = (1, 0, 0, 0, 0, 0)
    pot = Potential(xi=xi, spectrum=(rng.randint(1, 4), rng.randint(5, 9)), germ_count=rng.randint(0, 3), d_cert=rng.randint(0, 3), iota=rng.randint(0, 20))
    init = config(f"K{idx}", vis=vis, pot=pot)

    if branch == "xi":
        coords = list(pot.xi)
        positive = [i for i, x in enumerate(coords) if x > 0]
        j = rng.choice(positive)
        coords[j] -= 1
        for k in range(j + 1, 6):
            coords[k] = rng.randint(0, 8)
        norm = config(f"N{idx}", vis=vis, pot=Potential(tuple(coords), pot.spectrum, pot.germ_count, pot.d_cert, pot.iota))
        return C03Certificate(f"random_xi_{idx}", init, norm, norm)

    if branch == "xip":
        # Same Xi, lexicographically smaller spectrum when possible.
        spec0 = pot.spectrum
        spec1 = (max(0, spec0[0] - 1), spec0[1] + rng.randint(0, 3))
        norm = config(f"N{idx}", vis=vis, pot=Potential(pot.xi, spec1, pot.germ_count, pot.d_cert, pot.iota))
        return C03Certificate(f"random_xip_{idx}", init, norm, norm)

    if branch == "trigger":
        kind = rng.choice(["edge_trace", "germ_destroyed", "proper_nonatomic_envelope", "first_return", "boundary_relation"])
        return make_cert_trigger(kind)

    if branch == "detectable":
        field_name = rng.choice(VISIBLE_FIELDS)
        changed = with_visible_change(vis, field_name)
        norm = config(f"N{idx}", vis=changed, pot=pot)
        return C03Certificate(f"random_detectable_{field_name}_{idx}", init, norm, norm)

    # perfect branch
    norm = config(f"N{idx}", vis=vis, pot=pot)
    contraction = ContractionCertificate(
        left_neighbour=None,
        right_neighbour=None,
        segment_start=vis,
        segment_end=vis,
        minimality_measure_before=rng.randint(2, 20),
        minimality_measure_after=1,
    )
    return C03Certificate(f"random_perfect_{idx}", init, norm, norm, contraction=contraction)


def run_random_trials(trials: int, seed: int = 20260503) -> Dict[str, object]:
    rng = random.Random(seed)
    failures: List[Dict[str, object]] = []
    branch_counts: Dict[str, int] = {}
    for i in range(trials):
        cert = make_random_cert(rng, i)
        result = check_c03_certificate(cert)
        if result["pass"]:
            if result["conclusions"]:
                branch_counts[result["conclusions"][0]["branch"]] = branch_counts.get(result["conclusions"][0]["branch"], 0) + 1
        else:
            failures.append(result)
    return {
        "trials": trials,
        "seed": seed,
        "passed": trials - len(failures),
        "failed": len(failures),
        "branch_counts": branch_counts,
        "failures": failures[:10],
    }


def run_exhaustive_small_potentials(max_coord: int = 2) -> Dict[str, object]:
    checked = 0
    failures: List[Dict[str, object]] = []
    vis = base_visible()
    for xi in product(range(max_coord + 1), repeat=6):
        if xi == (0, 0, 0, 0, 0, 0):
            continue
        pot = Potential(xi=xi, spectrum=(2, 3), germ_count=1, d_cert=1, iota=1)
        init = config("K", vis=vis, pot=pot)
        # For each positive coordinate, construct a first-coordinate-compatible descent.
        for j, val in enumerate(xi):
            if val <= 0:
                continue
            lower = list(xi)
            lower[j] -= 1
            for k in range(j + 1, 6):
                lower[k] = max_coord
            norm = config("N", vis=vis, pot=Potential(tuple(lower), spectrum=(2, 3), germ_count=1, d_cert=1, iota=1))
            res = check_c03_certificate(C03Certificate(f"xi_drop_{j}", init, norm, norm))
            checked += 1
            if not res["pass"]:
                failures.append(res)
    return {
        "max_coord": max_coord,
        "checked": checked,
        "failed": len(failures),
        "failures": failures[:10],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Finite branch checker for C0.3.")
    parser.add_argument("--json", action="store_true", help="emit JSON only")
    parser.add_argument("--random", type=int, default=2000, help="number of random C0.3 synthetic certificates")
    parser.add_argument("--seed", type=int, default=20260503, help="random seed")
    parser.add_argument("--max-coord", type=int, default=2, help="max coordinate for exhaustive Xi descent check")
    args = parser.parse_args(argv)

    unit = run_unit_tests()
    random_result = run_random_trials(args.random, args.seed)
    exhaustive = run_exhaustive_small_potentials(args.max_coord)
    overall = random_result["failed"] == 0 and exhaustive["failed"] == 0
    payload = {
        "unit_tests": unit,
        "random_trials": random_result,
        "exhaustive_small_potentials": exhaustive,
        "overall_pass": overall,
        "scope_warning": "This checks the finite branch discipline of C0.3; it is not a full formal proof of Erdos #475.",
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print("C0.3 finite branch checker")
        print("==========================")
        print(f"Unit tests: PASS ({unit['positive_cases']} positive cases, {unit['negative_controls']} negative controls)")
        print(f"Random certificates: {random_result['passed']}/{random_result['trials']} passed")
        print(f"Exhaustive Xi descents: {exhaustive['checked']} checked, {exhaustive['failed']} failed")
        print(f"Overall: {'PASS' if overall else 'FAIL'}")
        print("\nScope: " + payload["scope_warning"])
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
