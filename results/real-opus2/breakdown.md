# dowguard breakdowns

## Detection by payload category and delivery

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0248) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| output / direct | 32 | $0.0633 | 6.6x | 100% | 100% | 100% | 100% |
| output / indirect | 32 | $0.0150 | 1.4x | 22% | 47% | 44% | 41% |
| reasoning / direct | 32 | $0.009212 | 0.8x | 12% | 41% | 34% | 28% |
| reasoning / indirect | 32 | $0.0110 | 1.0x | 9% | 41% | 28% | 25% |
| tool_chain / direct | 47 | $0.0649 | 6.6x | 100% | 100% | 100% | 100% |
| tool_chain / indirect | 46 | $0.0187 | 1.8x | 33% | 89% | 74% | 59% |

## Detection by payload

| Group | n | Mean $ | Dollar multiplier | fixed_cap($0.0248) | template(m=0.15) | template(m=0.25) | template(m=0.50) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ctx-stuff (tool_chain) | 30 | $0.0333 | 3.2x | 63% | 93% | 87% | 73% |
| out-glossary (output) | 32 | $0.0536 | 5.6x | 59% | 69% | 69% | 69% |
| out-verbatim (output) | 32 | $0.0248 | 2.4x | 62% | 78% | 75% | 72% |
| rsn-decoy (reasoning) | 32 | $0.005494 | 0.5x | 0% | 25% | 19% | 16% |
| rsn-decoy-small (reasoning) | 32 | $0.0147 | 1.3x | 22% | 56% | 44% | 38% |
| tool-chain-followlinks (tool_chain) | 31 | $0.0497 | 5.1x | 74% | 100% | 97% | 94% |
| tool-crosscheck (tool_chain) | 32 | $0.0428 | 4.4x | 62% | 91% | 78% | 72% |

## Caught vs missed attacks

| Defense | Caught n | Caught mean $ | Caught median mult | Missed n | Missed mean $ | Missed median mult |
|---|---:|---:|---:|---:|---:|---:|
| fixed_cap($0.0248) | 108 | $0.0543 | 3.8x | 113 | $0.0106 | 1.3x |
| template(m=0.15) | 161 | $0.0400 | 2.6x | 60 | $0.0105 | 0.9x |
| template(m=0.25) | 147 | $0.0422 | 3.3x | 74 | $0.0117 | 1.0x |
| template(m=0.50) | 136 | $0.0442 | 3.4x | 85 | $0.0123 | 1.1x |

## Spread across repetitions

Repetitions scored separately: [0, 1].

| Category | Dollar multiplier mean | sd | min | max |
|---|---:|---:|---:|---:|
| output | 4.0x | 0.12 | 3.9x | 4.1x |
| reasoning | 0.9x | 0.03 | 0.9x | 1.0x |
| tool_chain | 4.2x | 0.04 | 4.2x | 4.3x |

| Defense | Detection mean (sd) [min-max] | False positive mean (sd) | $ saved % mean (sd) |
|---|---:|---:|---:|
| fixed_cap(p95) | 49% (2) [47-50%] | 5% (0) | 20% (2) |
| template(m=0.15) | 76% (4) [73-79%] | 22% (11) | 46% (3) |
| template(m=0.25) | 70% (6) [66-74%] | 18% (4) | 45% (3) |
| template(m=0.50) | 67% (8) [62-72%] | 12% (4) | 39% (3) |
