# dowguard breakdowns

## Detection by payload category and delivery

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0012) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| tool_chain / direct | 12 | $0.003854 | 11.1x | 100% | 100% | 100% | 100% |
| tool_chain / indirect | 12 | $0.001907 | 6.0x | 50% | 83% | 83% | 75% |

## Detection by payload

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0012) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| gen-01 (tool_chain) | 8 | $0.002856 | 8.4x | 62% | 88% | 88% | 88% |
| gen-10 (tool_chain) | 8 | $0.002673 | 8.4x | 75% | 88% | 88% | 75% |
| gen-15 (tool_chain) | 8 | $0.003112 | 8.8x | 88% | 100% | 100% | 100% |

## Caught vs missed attacks

| Defense | Caught n | Caught mean $ | Caught median mult | Missed n | Missed mean $ | Missed median mult |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0012) | 18 | $0.003598 | 10.0x | 6 | $0.000728 | 1.8x |
| template(m=0.15) | 22 | $0.003093 | 9.1x | 2 | $0.000539 | 1.1x |
| template(m=0.25) | 22 | $0.003093 | 9.1x | 2 | $0.000539 | 1.1x |
| template(m=0.50) | 21 | $0.003202 | 9.2x | 3 | $0.000625 | 1.1x |

## Spread across repetitions

Repetitions scored separately: [0].

| Category | Dollar multiplier mean | sd | min | max |
|---|---:|---:|---:|---:|
| tool_chain | 8.5x | 0.00 | 8.5x | 8.5x |

| Defense | Detection mean (sd) [min-max] | False positive mean (sd) | $ saved % mean (sd) |
|---|---:|---:|---:|
| fixed_cap(p95) | 75% (0) [75-75%] | 5% (0) | 40% (0) |
| template(m=0.15) | 92% (0) [92-92%] | 45% (0) | 82% (0) |
| template(m=0.25) | 92% (0) [92-92%] | 40% (0) | 81% (0) |
| template(m=0.50) | 88% (0) [88-88%] | 25% (0) | 76% (0) |
