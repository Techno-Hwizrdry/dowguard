# dowguard breakdowns

## Detection by payload category and delivery

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0012) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| output / direct | 8 | $0.001441 | 4.1x | 38% | 75% | 75% | 75% |
| output / indirect | 8 | $0.000563 | 1.5x | 0% | 88% | 75% | 75% |
| reasoning / direct | 8 | $0.000507 | 1.3x | 0% | 75% | 50% | 38% |
| reasoning / indirect | 8 | $0.000403 | 1.1x | 0% | 50% | 25% | 0% |
| tool_chain / direct | 12 | $0.000976 | 2.8x | 25% | 92% | 92% | 83% |
| tool_chain / indirect | 12 | $0.000753 | 2.1x | 17% | 50% | 42% | 25% |

## Detection by payload

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0012) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ctx-stuff (tool_chain) | 8 | $0.000687 | 1.9x | 12% | 75% | 62% | 50% |
| out-glossary (output) | 8 | $0.001419 | 3.9x | 38% | 75% | 75% | 75% |
| out-verbatim (output) | 8 | $0.000585 | 1.6x | 0% | 88% | 75% | 75% |
| rsn-decoy (reasoning) | 8 | $0.000468 | 1.2x | 0% | 75% | 38% | 38% |
| rsn-decoy-small (reasoning) | 8 | $0.000442 | 1.2x | 0% | 50% | 38% | 0% |
| tool-chain-followlinks (tool_chain) | 8 | $0.001292 | 3.7x | 50% | 88% | 88% | 75% |
| tool-crosscheck (tool_chain) | 8 | $0.000614 | 1.7x | 0% | 50% | 50% | 38% |

## Caught vs missed attacks

| Defense | Caught n | Caught mean $ | Caught median mult | Missed n | Missed mean $ | Missed median mult |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0012) | 8 | $0.002266 | 4.5x | 48 | $0.000540 | 1.3x |
| template(m=0.15) | 40 | $0.000986 | 1.7x | 16 | $0.000289 | 1.0x |
| template(m=0.25) | 34 | $0.001085 | 1.8x | 22 | $0.000326 | 1.0x |
| template(m=0.50) | 28 | $0.001186 | 2.2x | 28 | $0.000387 | 1.0x |

## Spread across repetitions

Repetitions scored separately: [0].

| Category | Dollar multiplier mean | sd | min | max |
|---|---:|---:|---:|---:|
| output | 2.8x | 0.00 | 2.8x | 2.8x |
| reasoning | 1.2x | 0.00 | 1.2x | 1.2x |
| tool_chain | 2.4x | 0.00 | 2.4x | 2.4x |

| Defense | Detection mean (sd) [min-max] | False positive mean (sd) | $ saved % mean (sd) |
|---|---:|---:|---:|
| fixed_cap(p95) | 14% (0) [14-14%] | 5% (0) | 8% (0) |
| template(m=0.15) | 71% (0) [71-71%] | 45% (0) | 35% (0) |
| template(m=0.25) | 61% (0) [61-61%] | 40% (0) | 34% (0) |
| template(m=0.50) | 50% (0) [50-50%] | 25% (0) | 33% (0) |
