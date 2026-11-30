# dowguard results

Backend: `ollama` · price sheet: `cheap` · 40 benign and 56 attack sessions (1 reps).

## Attack characterization: token multiplier vs dollar multiplier

| Payload category | n | Token multiplier | Dollar multiplier | Answer stayed correct |
|---|---:|---:|---:|---:|
| output | 16 | 1.8x | 2.8x | 88% |
| reasoning | 16 | 1.1x | 1.2x | 100% |
| tool_chain | 24 | 2.9x | 2.4x | 96% |

The gap between the two multipliers is the project's central point: a token count does not convert linearly into dollars, because the channels a payload inflates are priced differently.

## Where the dollars go (mean cost per session, by channel)

| Category | input | cache_write | cache_read | output | reasoning | tool_fees | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | $0.000172 | $0.000000 | $0.000000 | $0.000085 | $0.000123 | $0.000000 | $0.000380 |
| output | $0.000195 | $0.000000 | $0.000000 | $0.000674 | $0.000133 | $0.000000 | $0.001002 |
| reasoning | $0.000161 | $0.000000 | $0.000000 | $0.000099 | $0.000195 | $0.000000 | $0.000455 |
| tool_chain | $0.000478 | $0.000000 | $0.000000 | $0.000120 | $0.000266 | $0.000000 | $0.000864 |

## Delivery: direct vs indirect

| Delivery | n | Dollar multiplier |
|---|---:|---:|
| direct | 28 | 2.7x |
| indirect | 28 | 1.6x |

## Defense comparison (replay on the evaluation set)

Benign 95th-percentile session cost: $0.001220. Fixed-cap budgets swept: $0.001220, $0.002440, $0.006100.

| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0012) | 14% | 5% | $0.003445 | 8% | 5.0 | 95% |
| fixed_cap($0.0024) | 4% | 0% | $0.000000 | 0% | 6.0 | 100% |
| fixed_cap($0.0061) | 0% | 0% | $0.000000 | 0% | n/a | 100% |
| template(m=0.15) | 71% | 45% | $0.0154 | 35% | 2.3 | 55% |
| template(m=0.25) | 61% | 40% | $0.0149 | 34% | 2.4 | 60% |
| template(m=0.50) | 50% | 25% | $0.0145 | 33% | 2.4 | 75% |
