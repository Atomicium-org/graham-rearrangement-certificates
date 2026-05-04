#!/usr/bin/env python3
"""
Small-prime computational backtest for Graham's rearrangement conjecture.

For every subset S of F_p^* up to a chosen prime p, this script searches for an
ordering of S whose non-empty initial partial sums are pairwise distinct modulo p.

This is a backtest only. It is not part of the proof and it does not certify the
local manuscript lemmas.
"""
from __future__ import annotations

import argparse
import json
from functools import lru_cache
from itertools import combinations
from typing import Dict, List, Optional, Sequence, Tuple


def primes_upto(n: int) -> List[int]:
    primes: List[int] = []
    for x in range(2, n + 1):
        ok = True
        for q in primes:
            if q * q > x:
                break
            if x % q == 0:
                ok = False
                break
        if ok:
            primes.append(x)
    return primes


def find_ordering(p: int, elems: Tuple[int, ...]) -> Optional[Tuple[int, ...]]:
    """Return a valid ordering or None if no ordering is found."""
    n = len(elems)
    if n <= 1:
        return elems
    all_mask = (1 << n) - 1

    @lru_cache(None)
    def dfs(remaining_mask: int, current_sum: int, seen_sums_mask: int) -> Optional[Tuple[int, ...]]:
        if remaining_mask == 0:
            return ()

        # Heuristic: try elements that avoid 0 first unless they are forced.
        candidates: List[int] = [i for i in range(n) if remaining_mask & (1 << i)]
        candidates.sort(key=lambda i: ((current_sum + elems[i]) % p == 0, elems[i]))
        for i in candidates:
            nxt = (current_sum + elems[i]) % p
            if seen_sums_mask & (1 << nxt):
                continue
            tail = dfs(remaining_mask ^ (1 << i), nxt, seen_sums_mask | (1 << nxt))
            if tail is not None:
                return (elems[i],) + tail
        return None

    return dfs(all_mask, 0, 0)


def check_prime(p: int) -> Dict[str, object]:
    elems = tuple(range(1, p))
    checked = 0
    failures: List[Dict[str, object]] = []
    examples: Dict[str, List[int]] = {}
    for r in range(0, len(elems) + 1):
        for subset in combinations(elems, r):
            checked += 1
            ordering = find_ordering(p, subset)
            if ordering is None:
                failures.append({"subset": list(subset)})
                if len(failures) >= 20:
                    return {"p": p, "checked": checked, "failures": failures, "status": "FAIL"}
            elif r in (0, 1, max(0, len(elems) // 2), len(elems)):
                examples.setdefault(str(r), list(ordering))
    return {"p": p, "checked": checked, "failures": failures, "examples": examples, "status": "PASS"}


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Small-prime backtest for Graham's rearrangement conjecture.")
    parser.add_argument("--max-p", type=int, default=13, help="largest prime to test")
    parser.add_argument("--json", action="store_true", help="emit JSON only")
    args = parser.parse_args(argv)

    results = [check_prime(p) for p in primes_upto(args.max_p)]
    overall = all(r["status"] == "PASS" for r in results)
    payload = {
        "scope": "Exhaustive small-prime computational backtest; not a proof.",
        "max_p": args.max_p,
        "overall": "PASS" if overall else "FAIL",
        "results": results,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print("Small-prime Graham backtest")
        print("===========================")
        for r in results:
            print(f"p={r['p']:>2}: checked={r['checked']:<5} status={r['status']} failures={len(r['failures'])}")
        print(f"Overall: {'PASS' if overall else 'FAIL'}")
        print("\nScope: exhaustive for listed small primes only; not a proof.")
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
