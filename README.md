# Thursday 3 December 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/adhiejoey/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/adhiejoey/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Entry for the make.fun bounty
[Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203)
(`news-image-20261203`, $100 prize pool, top 50 paid).

## The image

A high-contrast white newspaper front page — **"THURSDAY 3 DECEMBER 2026"**
— that sums up the day in one look:

- **A pixel world map** with three red pins marking where the day's news
  happened: Kyiv, Nouadhibou (Mauritania) and Beijing.
- **Three stories, three regions, three fields** — each with its own
  illustration and one concrete human-impact number:
  1. **Ukraine — Russian strikes hit Kyiv: 24 killed, 90+ injured.**
     A drone damages the German embassy, the second foreign mission hit
     in two days. (BBC, AP, Reuters)
  2. **Mauritania — boat sinks off West Africa: 224 dead.** A migrant
     boat from Senegal capsizes near Nouadhibou; 171 survived of 395
     aboard, bound for Spain's Canary Islands. (BBC)
  3. **China — Xi hosts Kim in Beijing: 44 years.** The first North
     Korean state visit to China since 1982; the two leaders agree to
     deepen ties. (AP)
- **A UTC timeline** of how the day unfolded, and an "Also reported
  today" strip: the US Senate sends the Epstein files bill to Trump
  (unanimous), the EU boards its first "shadow fleet" tanker, and
  Spain's Feijoo is set to govern after the PP wins 132 seats.

All figures are as reported on 3 December 2026; sources are credited in
the image footer.

## How it is built

`render.py` draws the 1024×1024 PNG from scratch with Pillow at build
time (flat vector-style scenes, a hand-built pixel world map, DejaVu
fonts) and writes `entry.png`. `main.py` is standard-library only: it
copies the shipped `entry.png` byte-identically to
`$MAKEFUN_OUTPUT_DIR/entry.png` (fallback `/output`), so both runs of
the program produce identical bytes. The make.fun server runs Python
with the standard library only, so no third-party import is used at
grade time.

Run it locally:

```sh
python3 render.py                 # rebuild entry.png
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py   # copy it to out/entry.png
```

## Licence

MIT — see [LICENSE](LICENSE).
