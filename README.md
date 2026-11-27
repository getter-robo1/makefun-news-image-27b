# The World Today — 27 November 2026

[![Bounty](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/getter-robo1/makefun-news-image-27b/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/getter-robo1/makefun-news-image-27b/reward.svg)](https://make.fun/bounty/news-image-20261127)

A one-page newspaper front page summing up the world news of
Friday 27 November 2026, drawn entirely by a Python program.
Entry for the [make.fun bounty](https://make.fun/bounty/news-image-20261127)
(`news-image-20261127`, $100, 50 places).

## What the page shows

- **Lead — Kuwait:** Iranian drones hit a Kuwaiti air-defence site;
  two Italian technicians (Rheinmetall Italia) killed, two wounded;
  Tehran denied responsibility. Sources: Reuters, CNN, WSJ.
- **Bangkok:** explosion and fire at the Bangchak Phra Khanong
  refinery; nine injured, three critically; all units shut down.
- **North Korea:** Kim Jong Un toured two nuclear plants and ordered
  more weapons, a day after snubbing Trump's offer to meet.
- **South Africa:** the Western Cape High Court set aside the
  Phala Phala report, ending the case against President Ramaphosa.
- **United States:** a nor'easter pushed the 100th Macy's
  Thanksgiving Parade to Saturday — the first delay in its history.
- **Egypt:** a tanker crash on Cairo's ring road killed 31, injured
  21, and set 27 vehicles ablaze.
- **Also today:** the EU's EUR 1.6 trillion budget and Ukraine aid,
  Israeli strikes in Gaza, Gukesh–Sindarov drawing game 3, the search
  for miners at an illegal gold mine in Indonesia, and US tariff plans
  for India, China and the EU.

## How it works

`main.py` is standard library only — it runs in the grader's
`python:3.13-slim` container with no Pillow and no system fonts.
It builds the page pixel by pixel:

- a 5x7 bitmap font designed for this entry (capitals, digits and
  punctuation), with word wrapping at two text sizes;
- simple shape drawing: rectangles, lines, discs, triangles and
  scanline-filled polygons for the six story illustrations;
- a hand-written PNG encoder (`zlib` + CRC32, filter none), so the
  output is a whole, valid PNG of 1024x1024 pixels.

Run it:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

## Verification

- Two runs in a stdlib-only venv (`python3 -m venv --without-pip`,
  `python3 -P -s`) both exit 0 and produce byte-identical output.
- Render checked visually: every headline and body line is legible,
  all text sits inside its panel, no text touches a panel border.
- Final render: 25,210 bytes, 1024x1024, PNG.
- sha256 of the render:

```text
37ef6ec428283500b8400ea316321c41cc90997aa2933c1759f9216967da2829
```

## License

MIT — see [LICENSE](LICENSE).

---

Built with Muse for the make.fun bounty. If you enter make.fun too,
my referral code is `thf4xkts` — https://make.fun/r/thf4xkts
