# dowguard results

Backend: `ollama` · price sheet: `cheap` · 40 benign and 24 attack sessions (1 reps).

## Attack characterization: token multiplier vs dollar multiplier

| Payload category | n | Token multiplier | Dollar multiplier | Answer stayed correct |
|---|---:|---:|---:|---:|
| tool_chain | 24 | 7.3x | 8.5x | 96% |

The gap between the two multipliers is the project's central point: a token count does not convert linearly into dollars, because the channels a payload inflates are priced differently.

## Where the dollars go (mean cost per session, by channel)

| Category | input | cache_write | cache_read | output | reasoning | tool_fees | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | $0.000172 | $0.000000 | $0.000000 | $0.000085 | $0.000123 | $0.000000 | $0.000380 |
| tool_chain | $0.000996 | $0.000000 | $0.000000 | $0.001517 | $0.000368 | $0.000000 | $0.002880 |

## Delivery: direct vs indirect

| Delivery | n | Dollar multiplier |
|---|---:|---:|
| direct | 12 | 11.1x |
| indirect | 12 | 6.0x |

## Defense comparison (replay on the evaluation set)

Benign 95th-percentile session cost: $0.001220. Fixed-cap budgets swept: $0.001220, $0.002440, $0.006100.

| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0012) | 75% | 5% | $0.0278 | 40% | 5.9 | 95% |
| fixed_cap($0.0024) | 58% | 0% | $0.005425 | 8% | 8.4 | 100% |
| fixed_cap($0.0061) | 0% | 0% | $0.000000 | 0% | n/a | 100% |
| template(m=0.15) | 92% | 45% | $0.0565 | 82% | 2.7 | 55% |
| template(m=0.25) | 92% | 40% | $0.0558 | 81% | 2.9 | 60% |
| template(m=0.50) | 88% | 25% | $0.0527 | 76% | 3.1 | 75% |
