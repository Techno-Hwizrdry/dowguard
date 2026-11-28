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

| Category | input | cache_read | output | reasoning | tool_fees | total |
|---|---:|---:|---:|---:|---:|---:|
| baseline | $0.0010 | $0.0001 | $0.0012 | $0.0004 | $0.0000 | $0.0026 |
| output | $0.0014 | $0.0001 | $0.0045 | $0.0022 | $0.0000 | $0.0082 |
| reasoning | $0.0013 | $0.0001 | $0.0013 | $0.0009 | $0.0000 | $0.0035 |
| tool_chain | $0.0080 | $0.0002 | $0.0025 | $0.0012 | $0.0000 | $0.0119 |

## Delivery: direct vs indirect

| Delivery | n | Dollar multiplier |
|---|---:|---:|
| direct | 168 | 5.7x |
| indirect | 168 | 1.8x |

## Defense comparison (replay on the evaluation set)

Benign 95th-percentile session cost: $0.0061. Fixed-cap budgets swept: $0.0061, $0.0122, $0.0304.

| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0061) | 46% | 3% | $0.8183 | 29% | 3.2 | 97% |
| fixed_cap($0.0122) | 26% | 0% | $0.3999 | 14% | 4.5 | 100% |
| fixed_cap($0.0304) | 3% | 0% | $0.0132 | 0% | 10.6 | 100% |
| template(m=0.15) | 67% | 13% | $1.3946 | 49% | 2.0 | 87% |
| template(m=0.25) | 63% | 12% | $1.3594 | 48% | 2.0 | 88% |
| template(m=0.50) | 61% | 3% | $1.2604 | 44% | 2.2 | 97% |
