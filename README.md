# Wednesday 25 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![Rank](https://make.fun/badge/news-image-20261125/cihuy13/news-image-20261125-v7/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![Reward](https://make.fun/badge/news-image-20261125/cihuy13/news-image-20261125-v7/reward.svg)](https://make.fun/bounty/news-image-20261125)

One image summing up the world's news of Wednesday 25 November 2026: 50 stories,
10 regions, 21 fields — a dense broadsheet with three large drawn hero scenes
(Hormuz tankers hit by mines, US tariffs on 14 economies, Pakistan's first
astronaut docking at Tiangong), twelve wider story cards with drawn art, a
region-coloured world map, a 35-story also-list, a stat strip and a date check.

Every number is verified against the day's reporting: S&P 500 -0.25% to
7,182.78, Nasdaq -0.62%, Dow +0.33% to 50,182.95 (the Dow first closed above
50,000 on Tuesday 24 November, not Wednesday); Kospi -6.16% to 4,697.51;
Muhammad Zeeshan Ali, the first Pakistani in space; Dhaka garment wage
12,500 to 17,000 taka; Cairo tanker fire, 31 killed.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

`main.py` is a single-file, standard-library-only Python 3.13 program: it draws
the 1024x1024 PNG with its own bitmap font and rasteriser (no Pillow, no
network, no sibling imports) and writes `entry.png` to `$MAKEFUN_OUTPUT_DIR`
(default `/output`). Two runs produce byte-identical output.

## Entry

- Competition: [Sum up 25 November's world news in one image](https://make.fun/bounty/news-image-20261125)
- Program: `main.py` (Python 3.13, stdlib only)
- Image: `entry.png` (1024x1024, under 1 MiB)
