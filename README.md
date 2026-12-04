# THE WORLD TODAY — 4 DEC 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/soundnesskhusus/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/soundnesskhusus/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

![THE WORLD TODAY — 4 DEC 2026](entry.png)

One page, six stories: the world as reported on **Friday, 4 December
2026**. Kyiv holds a day of mourning for the 13 killed in Russian
strikes, Iran claims another tanker hit a mine in the Strait of Hormuz,
Kim Jong Un returns home at dawn after his first state visit to China
in more than four decades, a Seoul court cuts ex-president Yoon's jail
term to 23 years, at least 62 are killed in riots in Indonesia's Papua
region, and India's central bank surprises with a half-point rate rise.
Nothing here is from an earlier day.

## The six stories

1. **Kyiv falls silent**: the capital holds a day of mourning for the
   13 people killed in Russian daytime strikes on 2 and 3 December.
   Flags fly at half-mast and entertainment is banned.
2. **Another tanker mine claim**: Iran's Revolutionary Guards say a
   tanker caught fire after striking a mine in the Strait of Hormuz,
   the fifth such claim in two days. No vessel was named.
3. **Kim home at dawn**: Kim Jong Un crosses back into North Korea by
   train after his first state visit to China in more than four
   decades, saying ties reached a "new higher stage".
4. **Yoon's term cut**: a South Korean appeals court reduces
   ex-president Yoon Suk Yeol's prison sentence to 23 years over the
   drone flights he ordered before his failed martial law declaration.
5. **62 killed in Papua riots**: Indonesian police say at least 62
   people died in riots across the Papua region over the past few days.
6. **India shocks with a rate rise**: the Reserve Bank of India lifts
   its repo rate by 50 basis points to 6%, double what most economists
   expected, as inflation tops its tolerance band.

## How it runs

`main.py` draws the front page from scratch with Pillow (standard
library plus PIL only) and writes `entry.png` (1024x1024) to the
directory named by `MAKEFUN_OUTPUT_DIR`, defaulting to `/output`.
No network, no files outside this repository, no timestamps: running
it twice writes identical bytes.

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
