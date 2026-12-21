# Week 15 operating record

2026-12-21T12:51:54.461154+00:00 · Opening registration 12:20:18 UTC on December 21. The new allowance is independent of Week 14. One thread per worker, maximum five under the live Gear 2 controls. No GPU.

## Completed attempts

| Unit | Native completion UTC | CPU seconds | Review SHA-256 |
|---|---|---:|---|
| BIND | 2026-12-21T12:34:03.452571+00:00 | 2.8906 | 89c26007644505a941536f56cc9ebcee1204ea192dbb8cbd393b37d851eb2030 |
| PARETO-bind | 2026-12-21T12:34:03.165103+00:00 | 3.0781 | a8d7833982f8686c44dce4b9b57089daf61afd0358a387d6fd87b060e3dec064 |
| CALLOUT-stack-bind | 2026-12-21T12:34:16.526890+00:00 | 15.3906 | a4a40dfbae6912cc0b7e5a16011918f42206b654554212470e0078724d816adf |
| CALLOUT-menu-bind | 2026-12-21T12:34:19.284510+00:00 | 9.9688 | d6c8d0eb4cbde271fef32f2581a75b8fffd9bb3127c16e7642d94e527e5a788d |
| ARROW-bind | 2026-12-21T12:34:08.037787+00:00 | 3.5625 | 3c7b80fd496fa89772a0934ca105423980e97a77e28f4c10ae44e844456eb979 |
| PREEMPT-bind | 2026-12-21T12:34:10.115589+00:00 | 3.6094 | e1963860090ca9eb621676636cd0a97d6f42870186ac4a4dc05e0a40f7847704 |
| COOL-bind | 2026-12-21T12:34:22.635427+00:00 | 14.9375 | 38a3c227df5c75cf97fa61a15ac332e62cd0f191005304c53831faa9b52cc823 |
| CALLOUT-horizon-bind | 2026-12-21T12:34:15.183496+00:00 | 5.3906 | e1bc1bbe712659626af722a708e3c6694400c6e153360a453338518d1b78309f |
| PARETO-anchor | 2026-12-21T12:35:56.668301+00:00 | 2.1875 | a424237822d9b223092f0720c44de9d8237d56085117869b7cf32d56f512ef84 |
| PARETO-ceiling | 2026-12-21T12:36:03.192842+00:00 | 2.2812 | 5cfedfcd6a72a7880403a6a8baf29d678e0455f836aaa9973547a9398f54b807 |
| PARETO-mediator-cal | 2026-12-21T12:41:33.995548+00:00 | 177.2188 | 1bca09e1cf745fd93077f9ea6704ff2d18216cf88810b862218e009ad9e84dc9 |
| PARETO-mediator | 2026-12-21T12:41:47.284022+00:00 | 2.7344 | b020f300ddb4f03a7f7e7a4ba397afe19a5ad753d1d6ce17136e6835901014e5 |
| ARROW-place-cal | 2026-12-21T12:41:26.554823+00:00 | 32.5156 | 22263eef4c9165c8a8a7c8268d3695241c8d71c01514cfb5e0a445b2a0cc4fcf |
| CALLOUT-stack-cal | 2026-12-21T12:44:32.573433+00:00 | 61.5312 | 4e7b2338762e393a12fa6460d9f4a4c6dc0d17fb6b968ea0aee49b4be3170967 |
| CALLOUT-stack | 2026-12-21T12:46:17.182000+00:00 | 54.9219 | a384da4c1260a09d7c3e5500104c9b6ad8e24dd36434b73576d8cb8a49ee7883 |
| CALLOUT-stack-null | 2026-12-21T12:47:21.444456+00:00 | 58.7812 | 693c9b5a16c6061d9dd6e81ee40f0e359a19d1cca93f715f69ab01d005d0d534 |
| PARETO-separate | 2026-12-21T12:46:37.934422+00:00 | 2.3594 | f6b8783f2a350bcdc4803abe85643cc8c82960e4a736ae41488dc05fddfc9d6e |
| PARETO-separate-null | 2026-12-21T12:47:14.328885+00:00 | 32.3125 | 02b3dd24e73bc825de3fcaf23afabc4f350b1d5365b2484b1b3a4c5403ca8533 |
| CHECK15-mediator | 2026-12-21T12:45:24.708062+00:00 | 2.6719 | 64ad03489bee9bb2fc448244366d7618ff8a3727cb474f196d9e076f9c251d5a |
| CHECK15-stack | 2026-12-21T12:48:30.274668+00:00 | 29.9219 | 891f42bf749d6f3e0ac4a6fd5968ba3ab91ca88e682008dca1a77c02a076b34a |
| CHECK15-separate | 2026-12-21T12:48:02.945505+00:00 | 2.3906 | 1c639bebdc7306267530e5efc7d09eb346a37031b674f7713c9cba8805e9cd99 |
| CHECK15-ceiling | 2026-12-21T12:45:23.740167+00:00 | 1.7969 | cfc806a6307c570e6926816beff5a5742919b4433b4f983ebcd732c6d3b8e494 |

## Admission latency

Each entry starts at the native plan timestamp. The time for attempted admissions includes rechecking identity and pins. The conservative upper bound charges all pre-claim waiting, including capacity waits, as potential idle time.

| Unit | Plan to claim, seconds |
|---|---:|
| BIND | 2.544 |
| PARETO-bind | 3.246 |
| CALLOUT-stack-bind | 4.589 |
| CALLOUT-menu-bind | 5.334 |
| ARROW-bind | 7.114 |
| PREEMPT-bind | 9.199 |
| COOL-bind | 10.692 |
| CALLOUT-horizon-bind | 12.256 |
| PARETO-anchor | 0.105 |
| PARETO-ceiling | 0.110 |
| PARETO-mediator-cal | 0.103 |
| ARROW-place-cal | 0.155 |
| PARETO-mediator | 0.138 |
| CALLOUT-stack-cal | 0.516 |
| CALLOUT-stack | 0.529 |
| CHECK15-mediator | 1.169 |
| CHECK15-ceiling | 2.201 |
| CALLOUT-stack-null | 0.487 |
| PARETO-separate | 0.158 |
| PARETO-separate-null | 0.163 |
| CHECK15-stack | 0.453 |
| CHECK15-separate | 1.179 |

Potential eligible idle time is bounded by 0.01734 slot hours after plan creation. No free slot was deliberately held for a wake. Time before qualification is build time. The interruption test preserved the valid checkpoint and rejected changed bytes.
