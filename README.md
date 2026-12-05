# The World in One Day — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/YA0King/makefun-news-image-20261204-v6/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/YA0King/makefun-news-image-20261204-v6/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One page, one day: 42 verified stories from Friday 4 December 2026
(UTC), drawn as a single 1024×1024 newspaper front page.

- 3 main stories, 12 more of the day, 27 also-ran items
- every story verified against an authoritative source (see
  VERIFICATION_1204.md); the Iran tanker story is an unverified
  claim and is labelled CLAIM (red) under the four-tier credibility
  system — OFFICIAL / CONFIRMED / REPORTED / CLAIM, defined in the
  footer legend
- v6 rebuilds the page on the top-5 leaderboard pattern (diagnosed
  from the actual 12-04 top entries): a dark navy full-width
  masthead with a headline ticker; every picture strip is a data
  graphic drawn in code (13 candles for Kyiv, Wamena death bars,
  3-hit/2-turned-back tankers, expected-vs-actual jobs bars, the
  Bitcoin $126K→$48.9K plunge, the 6.00% rate seal, the 41.7°
  thermometer, the 5.5–3.5 chess score bar) — the only kept scene
  illustration is the Saudi missile intercept; 12 medium cards in
  a tight 6×2 grid with a black ALSO section; a bigger map with
  region-coloured numbered pins; a red DATE CHECK box listing the
  excluded Dec-3 items.

Build it with:

```
python3 render.py
```

It draws the data graphics and composites them with the map from
`land-110m.geojson` and the one kept scene illustration in
`assets/` (the other 14 scene files are unused build inputs, kept
for reference) and writes `entry.png` next to it. `render.py`
needs PIL and the Liberation/DejaVu fonts, so it runs at build
time only. The grading entry point is `main.py`, which is pure
Python standard library: it copies the bundled `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png` when that
directory exists) and verifies the checksum.
