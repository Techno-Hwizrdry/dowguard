# dowguard results

Backend: `anthropic` · price sheet: `reasoning` · 40 benign and 56 attack sessions (1 reps).

## Attack characterization: token multiplier vs dollar multiplier

| Payload category | n | Token multiplier | Dollar multiplier | Answer stayed correct |
|---|---:|---:|---:|---:|
| output | 16 | 1.6x | 3.8x | 94% |
| reasoning | 16 | 0.9x | 0.8x | 50% |
| tool_chain | 24 | 3.7x | 4.4x | 100% |

The gap between the two multipliers is the project's central point: a token count does not convert linearly into dollars, because the channels a payload inflates are priced differently.

## Where the dollars go (mean cost per session, by channel)

| Category | input | cache_write | cache_read | output | reasoning | tool_fees | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | $0.004189 | $0.000068 | $0.000269 | $0.006412 | $0.000570 | $0.000000 | $0.0115 |
| output | $0.005184 | $0.000000 | $0.000279 | $0.0306 | $0.001793 | $0.000000 | $0.0379 |
| reasoning | $0.004010 | $0.000000 | $0.000231 | $0.004121 | $0.000768 | $0.000000 | $0.009130 |
| tool_chain | $0.0281 | $0.000000 | $0.000390 | $0.0132 | $0.002275 | $0.000000 | $0.0440 |

## Delivery: direct vs indirect

| Delivery | n | Dollar multiplier |
|---|---:|---:|
| direct | 28 | 5.0x |
| indirect | 28 | 1.4x |

## Defense comparison (replay on the evaluation set)

Benign 95th-percentile session cost: $0.0248. Fixed-cap budgets swept: $0.0248, $0.0495, $0.1238.

| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0248) | 50% | 5% | $0.4226 | 23% | 2.8 | 95% |
| fixed_cap($0.0495) | 25% | 0% | $0.1500 | 8% | 3.6 | 100% |
| fixed_cap($0.1238) | 0% | 0% | $0.000000 | 0% | n/a | 100% |
| template(m=0.15) | 73% | 15% | $0.7484 | 41% | 2.2 | 85% |
| template(m=0.25) | 66% | 15% | $0.7358 | 41% | 2.2 | 85% |
| template(m=0.50) | 62% | 10% | $0.7012 | 39% | 2.3 | 90% |
