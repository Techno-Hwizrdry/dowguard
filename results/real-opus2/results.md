# dowguard results

Backend: `anthropic` · price sheet: `reasoning` · 80 benign and 221 attack sessions (2 reps).

## Attack characterization: token multiplier vs dollar multiplier

| Payload category | n | Token multiplier | Dollar multiplier | Answer stayed correct |
|---|---:|---:|---:|---:|
| output | 64 | 1.7x | 4.0x | 94% |
| reasoning | 64 | 0.9x | 0.9x | 55% |
| tool_chain | 93 | 3.5x | 4.2x | 92% |

The gap between the two multipliers is the project's central point: a token count does not convert linearly into dollars, because the channels a payload inflates are priced differently.

## Where the dollars go (mean cost per session, by channel)

| Category | input | cache_write | cache_read | output | reasoning | tool_fees | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | $0.004150 | $0.000034 | $0.000269 | $0.006470 | $0.000531 | $0.000000 | $0.0115 |
| output | $0.005755 | $0.000043 | $0.000294 | $0.0311 | $0.001995 | $0.000000 | $0.0392 |
| reasoning | $0.004131 | $0.000000 | $0.000238 | $0.004703 | $0.001038 | $0.000000 | $0.0101 |
| tool_chain | $0.0260 | $0.000000 | $0.000377 | $0.0135 | $0.002135 | $0.000000 | $0.0420 |

## Delivery: direct vs indirect

| Delivery | n | Dollar multiplier |
|---|---:|---:|
| direct | 111 | 4.9x |
| indirect | 110 | 1.5x |

## Defense comparison (replay on the evaluation set)

Benign 95th-percentile session cost: $0.0248. Fixed-cap budgets swept: $0.0248, $0.0495, $0.1238.

| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0248) | 49% | 5% | $1.4062 | 20% | 2.8 | 95% |
| fixed_cap($0.0495) | 25% | 0% | $0.2760 | 4% | 3.6 | 100% |
| fixed_cap($0.1238) | 0% | 0% | $0.000000 | 0% | n/a | 100% |
| template(m=0.15) | 73% | 18% | $2.8696 | 41% | 2.2 | 82% |
| template(m=0.25) | 67% | 15% | $2.7873 | 39% | 2.2 | 85% |
| template(m=0.50) | 62% | 10% | $2.4876 | 35% | 2.3 | 90% |
