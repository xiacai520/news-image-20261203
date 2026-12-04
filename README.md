# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/xiacai520/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/xiacai520/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image that sums up the world news of Thursday 3 December 2026,
laid out as a newspaper front page:

- **Tanker struck by a mine in the Strait of Hormuz** — Iran's
  Revolutionary Guard navy said an oil tanker exploded and caught
  fire after hitting a sea mine while leaving the strait by an
  unauthorised southern route, under escort of US warplanes.
  (Reuters)
- **Russian strike hits a Kyiv mall** — four killed as a missile hit
  a shopping centre in Obolon, on a third day of attacks on the
  capital.
- **Bitcoin crashes below $55,000** — down 14% in a day to $50,900,
  its lowest since September 2024.
- **Nvidia chief faces the US Senate** — Jensen Huang testified to
  the Senate Banking Committee on China and AI chips.
- **Nepal declares 4,000 flood missing dead** — the people missing
  since August's floods were declared legally dead.
- **Eisenkot closer to ousting Netanyahu** — Israel's prime
  minister-elect gained ground as allied lawmakers broke ranks.
- Plus a ticker: the Nobel Peace Prize committee chief removed in
  Oslo, Denmark and France signing a nuclear pact, and Bad Bunny
  topping Spotify Wrapped for a record fifth time.

`main.py` paints the page itself in pure Python 3 standard library:
an RGB buffer, hand-drawn scene illustrations (tanker, Kyiv block,
falling chart, AI chip, Himalayas, parliament dome), a hand-built
5x7 bitmap typeface, and its own PNG writer (zlib + struct). It
reads no files, uses no network, clock or randomness, so every run
writes byte-identical output. `entry.png` in this repository is what
it currently produces.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
