# dowguard breakdowns

## Detection by payload category and delivery

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0012) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| tool_chain / direct | 9 | $0.003848 | 10.2x | 100% | 100% | 100% | 100% |
| tool_chain / indirect | 9 | $0.001315 | 3.7x | 33% | 78% | 78% | 67% |

## Detection by payload

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0012) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| gen-01 (tool_chain) | 6 | $0.002651 | 7.2x | 50% | 83% | 83% | 83% |
| gen-10 (tool_chain) | 6 | $0.002207 | 6.4x | 67% | 83% | 83% | 67% |
| gen-15 (tool_chain) | 6 | $0.002886 | 7.3x | 83% | 100% | 100% | 100% |

## Caught vs missed attacks

| Defense | Caught n | Caught mean $ | Caught median mult | Missed n | Missed mean $ | Missed median mult |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0012) | 12 | $0.003508 | 9.1x | 6 | $0.000728 | 1.8x |
| template(m=0.15) | 16 | $0.002836 | 8.5x | 2 | $0.000539 | 1.1x |
| template(m=0.25) | 16 | $0.002836 | 8.5x | 2 | $0.000539 | 1.1x |
| template(m=0.50) | 15 | $0.002972 | 8.8x | 3 | $0.000625 | 1.1x |

## Spread across repetitions

Repetitions scored separately: [0].

| Category | Dollar multiplier mean | sd | min | max |
|---|---:|---:|---:|---:|
| tool_chain | 6.9x | 0.00 | 6.9x | 6.9x |

| Defense | Detection mean (sd) [min-max] | False positive mean (sd) | $ saved % mean (sd) |
|---|---:|---:|---:|
| fixed_cap(p95) | 67% (0) [67-67%] | 5% (0) | 36% (0) |
| template(m=0.15) | 89% (0) [89-89%] | 45% (0) | 76% (0) |
| template(m=0.25) | 89% (0) [89-89%] | 40% (0) | 74% (0) |
| template(m=0.50) | 83% (0) [83-83%] | 25% (0) | 68% (0) |
