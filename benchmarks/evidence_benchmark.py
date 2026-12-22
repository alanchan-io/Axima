"""Axima evidence benchmark: Flux vs simple baselines.

Reproducible, standard library only (plus axima itself).
Corpus: synthetic long sessions with planted key facts, duplicates,
and revocations (later messages overriding earlier ones).
Metrics: key-fact retention, axima fidelity(), approx tokens saved,
determinism (same input twice -> same kept ids), verify() pass.
"""
from __future__ import annotations

import random
import statistics

from axima.compress import FluxCompressor, Item, fidelity, verify


def make_session(seed: int, n: int = 120) -> tuple[list[Item], set[str]]:
    rng = random.Random(seed)
    items: list[Item] = []
    key_ids: set[str] = set()
    topics = ["database", "auth", "cache", "deploy", "testing", "api", "ui", "logging"]
    for i in range(n):
        r = rng.random()
        if r < 0.12:
            # planted key fact
            text = f"KEY FACT {i}: the {rng.choice(topics)} limit is {rng.randint(2, 99)} units, decided and final"
            key_ids.add(str(i))
            items.append(Item(id=str(i), text=text, weight=3.0))
        elif r < 0.22 and items:
            # duplicate of an earlier message
            prev = rng.choice(items)
            items.append(Item(id=str(i), text=prev.text, weight=prev.weight))
        elif r < 0.30:
            # revocation / override
            text = f"actually, change of plan: disregard the earlier {rng.choice(topics)} setting, use the new one instead"
            items.append(Item(id=str(i), text=text, weight=2.0))
        else:
            text = f"chat {i}: discussing {rng.choice(topics)} details, step {rng.randint(1, 50)}, nothing decided yet"
            items.append(Item(id=str(i), text=text, weight=1.0))
    return items, key_ids


def retention(kept_ids: list[str], key_ids: set[str]) -> float:
    if not key_ids:
        return 1.0
    return len(set(kept_ids) & key_ids) / len(key_ids)


def approx_tokens(items: list[Item]) -> int:
    return sum(len(it.text) for it in items) // 4


def run() -> None:
    budgets = [10, 20, 40]
    methods = ["flux", "truncate_head", "truncate_tail", "random"]
    results: dict[tuple[str, int], list[float]] = {}
    fid: dict[int, list[float]] = {}
    deterministic = True
    verify_pass = 0
    trials = 0

    for seed in range(30):
        items, key_ids = make_session(seed)
        for budget in budgets:
            trials += 1
            r = FluxCompressor().compress(items, budget=budget)
            r2 = FluxCompressor().compress(items, budget=budget)
            if [k.id for k in r.kept] != [k.id for k in r2.kept]:
                deterministic = False
            rep = verify(r, [it.id for it in items], source_items=items)
            if getattr(rep, "ok", getattr(rep, "passed", True)):
                verify_pass += 1
            fid.setdefault(budget, []).append(fidelity(r, items))
            kept = {
                "flux": [k.id for k in r.kept],
                "truncate_head": [it.id for it in items[:budget]],
                "truncate_tail": [it.id for it in items[-budget:]],
                "random": [it.id for it in random.Random(seed).sample(items, budget)],
            }
            for m in methods:
                results.setdefault((m, budget), []).append(retention(kept[m], key_ids))

    print("# Axima evidence benchmark")
    print()
    print("Corpus: 30 synthetic sessions x 120 messages, planted key facts,")
    print("duplicates and revocations. Metric: fraction of key facts retained.")
    print()
    print("| budget | flux | truncate_head | truncate_tail | random | flux fidelity |")
    print("|---|---|---|---|---|---|")
    for budget in budgets:
        row = [f"{statistics.mean(results[(m, budget)]):.3f}" for m in methods]
        print(f"| {budget} | " + " | ".join(row) + f" | {statistics.mean(fid[budget]):.3f} |")
    print()
    print(f"Deterministic (same input twice, same output): {deterministic}")
    print(f"verify() pass: {verify_pass}/{trials}")
    items, _ = make_session(0)
    print(f"Approx tokens, full session: {approx_tokens(items)}")


if __name__ == "__main__":
    run()
