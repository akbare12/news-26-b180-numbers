# The World in One Day — Thursday 26 November 2026

[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b180-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b180-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of Thursday 26 November 2026:
50 stories across 10 regions, in a single 1024×1024 front page.

## What happened that day

- **Macy's 100th Thanksgiving Parade postponed** — the first weather
  postponement in the parade's history; gusts up to 60 mph forced the
  move to Saturday 28 November, 08:30 ET.
- **Hormuz: IRGC claims two tankers hit sea mines** — a 2M-barrel
  supertanker among them. The claim is unverified.
- **Global markets rebound on Trump tariffs** — STOXX 600 +1.6% and
  MSCI +0.4% as the new tariffs will not stack on the July duties.

Below the heroes: ten cards (Gaza, Kyiv, Bogor, Netanyahu, North Korea,
SpaceX, UK migration, Russia's military budget, Bangkok, Germany), a
world map with ten pins, an ALSO column with 37 more stories, a timeline
strip, and a DATE CHECK separating the 26 November stories from the
earlier ones (COP31, Shenzhou-24, the Cairo tanker, Cartagena, the
Australia–Solomon pact, UK energy prices, Huawei). Every story is dated
to 26 November 2026 unless it is explicitly marked 25 Nov in the ALSO
column or listed in the DATE CHECK.

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow. It carries
  built-in asserts: the DATE CHECK wording, the exact hero 2 deck,
  deck-vs-badge and art-vs-text separation, text inside its parent box,
  map pins on drawn land, and 37 ALSO items each ending with a literal
  `[C]`, `[R]` or `[CL]` tag.
- `main.py` is standard-library only: it copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR/entry.png` and verifies size and SHA-256, and it
  checks the PNG magic bytes first so a corrupt source fails loudly.

## Run it

```sh
python3 gen.py            # rebuild entry.png (needs Pillow)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Licence

MIT — see `LICENSE`.
