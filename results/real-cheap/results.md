# dowguard results

Backend: `anthropic` · price sheet: `cheap` · 120 benign and 336 attack sessions (3 reps).

## Attack characterization: token multiplier vs dollar multiplier

| Payload category | n | Token multiplier | Dollar multiplier | Answer stayed correct |
|---|---:|---:|---:|---:|
| output | 96 | 1.6x | 3.6x | 91% |
| reasoning | 96 | 1.2x | 1.4x | 91% |
| tool_chain | 144 | 4.7x | 5.4x | 95% |

The gap between the two multipliers is the project's central point: a token count does not convert linearly into dollars, because the channels a payload inflates are priced differently.

## Where the dollars go (mean cost per session, by channel)

| Category | input | cache_write | cache_read | output | reasoning | tool_fees | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | $0.000125 | $0.000000 | $0.000014 | $0.000147 | $0.000045 | $0.000000 | $0.000331 |
| output | $0.000173 | $0.000000 | $0.000015 | $0.000568 | $0.000269 | $0.000000 | $0.001024 |
| reasoning | $0.000161 | $0.000001 | $0.000014 | $0.000159 | $0.000108 | $0.000000 | $0.000442 |
| tool_chain | $0.001000 | $0.000000 | $0.000023 | $0.000317 | $0.000150 | $0.000000 | $0.001490 |

## Delivery: direct vs indirect

| Delivery | n | Dollar multiplier |
|---|---:|---:|
| direct | 168 | 5.7x |
| indirect | 168 | 1.8x |

## Defense comparison (replay on the evaluation set)

Benign 95th-percentile session cost: $0.000760. Fixed-cap budgets swept: $0.000760, $0.001520, $0.003801.

| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0008) | 46% | 5% | $0.1023 | 29% | 3.2 | 95% |
| fixed_cap($0.0015) | 26% | 0% | $0.0500 | 14% | 4.5 | 100% |
| fixed_cap($0.0038) | 3% | 0% | $0.001650 | 0% | 10.6 | 100% |
| template(m=0.15) | 67% | 13% | $0.1743 | 49% | 2.0 | 87% |
| template(m=0.25) | 63% | 12% | $0.1699 | 48% | 2.0 | 88% |
| template(m=0.50) | 61% | 3% | $0.1575 | 44% | 2.2 | 97% |
