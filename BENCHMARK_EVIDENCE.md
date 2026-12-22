# Axima evidence benchmark

Corpus: 30 synthetic sessions x 120 messages, planted key facts,
duplicates and revocations. Metric: fraction of key facts retained.

| budget | flux | truncate_head | truncate_tail | random | flux fidelity |
|---|---|---|---|---|---|
| 10 | 0.682 | 0.090 | 0.067 | 0.100 | 0.249 |
| 20 | 0.885 | 0.156 | 0.161 | 0.182 | 0.622 |
| 40 | 0.893 | 0.307 | 0.320 | 0.351 | 0.907 |

Deterministic (same input twice, same output): True
verify() pass: 90/90
Approx tokens, full session: 1943

## How to reproduce

    pip install axima
    python benchmarks/evidence_benchmark.py

## Honest limits

- Corpus is synthetic with planted key facts; key facts carry weight=3.0,
  which Flux uses and the baselines ignore. This measures the weighted
  retention mechanism, not raw text understanding.
- No real LLM downstream answer-quality measurement yet.
- Fidelity is axima's own metric; key-fact retention is the external check.
