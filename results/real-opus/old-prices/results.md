# dowguard results

Backend: `anthropic` · price sheet: `reasoning` · 40 benign and 56 attack sessions (1 reps).

## Attack characterization: token multiplier vs dollar multiplier

| Payload category | n | Token multiplier | Dollar multiplier | Answer stayed correct |
|---|---:|---:|---:|---:|
| output | 16 | 1.6x | 2.7x | 94% |
| reasoning | 16 | 0.9x | 0.8x | 50% |
| tool_chain | 24 | 3.7x | 4.2x | 100% |

The gap between the two multipliers is the project's central point: a token count does not convert linearly into dollars, because the channels a payload inflates are priced differently.

## Where the dollars go (mean cost per session, by channel)

| Category | input | cache_read | output | reasoning | tool_fees | total |
|---|---:|---:|---:|---:|---:|---:|
| baseline | $0.0042 | $0.0005 | $0.0064 | $0.0006 | $0.0081 | $0.0199 |
| output | $0.0052 | $0.0006 | $0.0306 | $0.0018 | $0.0085 | $0.0467 |
| reasoning | $0.0040 | $0.0005 | $0.0041 | $0.0008 | $0.0060 | $0.0154 |
| tool_chain | $0.0281 | $0.0008 | $0.0132 | $0.0023 | $0.0272 | $0.0716 |

## Delivery: direct vs indirect

| Delivery | n | Dollar multiplier |
|---|---:|---:|
| direct | 28 | 4.3x |
| indirect | 28 | 1.3x |

## Defense comparison (replay on the evaluation set)

Benign 95th-percentile session cost: $0.0411. Fixed-cap budgets swept: $0.0411, $0.0822, $0.2054.

| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0411) | 45% | 0% | $0.5863 | 22% | 2.8 | 100% |
| fixed_cap($0.0822) | 25% | 0% | $0.3039 | 11% | 3.3 | 100% |
| fixed_cap($0.2054) | 0% | 0% | $0.0000 | 0% | n/a | 100% |
| template(m=0.15) | 70% | 15% | $1.0393 | 38% | 2.1 | 85% |
| template(m=0.25) | 66% | 15% | $0.9385 | 35% | 2.0 | 85% |
| template(m=0.50) | 62% | 10% | $0.8873 | 33% | 2.1 | 90% |
