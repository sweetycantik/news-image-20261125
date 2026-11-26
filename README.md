# 25 November 2026 — The World in One Image

make.fun bounty: **news-image-20261125**
> "Sum up 25 November's world news in one image"
> $100 · deadline 2026-11-27T00:00:00Z

A newspaper-front-page image, drawn entirely in code, that sums up
Wednesday 25 November 2026 in one 1024×1024 picture — no live news feed
needed, because the news is written on the image itself.

## What the image covers

1. **Two tankers hit mines in the Strait of Hormuz** — Iran's
   Revolutionary Guards say two oil tankers exploded and caught fire
   early Wednesday on an unauthorised route. The claims are not
   independently verified.
2. **Nvidia falls about 7% as the AI rally fades** — shares drop to
   about $153 as lawmakers question Trump's role in reinstating CEO
   Jensen Huang. Nikkei -2.76%; S&P -0.5%.
3. **Pakistan's first astronaut reaches China's space station** —
   Shenzhou-24 launches at 08:18 and docks at Tiangong at 11:56.
   Muhammad Zeeshan Ali, 40, is the first Pakistani in orbit and the
   first foreign visitor to Tiangong.
4. **All Cartagena supermarket hostages freed** — Colombian forces
   storm the store after a siege of almost 20 hours. One gunman is
   killed; four are detained.
5. **Huawei convicted of bank fraud and trade-secret theft** — a US
   jury finds Huawei guilty on 10 of 12 counts, including sanctions
   violations. It is cleared of racketeering and obstruction.
6. **Australia signs a security treaty with Solomon Islands** — the
   treaty makes Australia the islands' main security partner and
   excludes foreign bases.
7. **In brief: Bangladesh garment workers win a 36% pay rise.**
8. **In brief: Democrats win a US House majority of at least
   259 seats.**
9. **In brief: COP31 climate talks collapse in Antalya.**

Sources: OneTurn, 25 Nov 2026; Reuters (Hormuz, Cartagena,
Shenzhou-24); Barron's / BBC via OneTurn (Nvidia); Devdiscourse
Reuters summary (Huawei).

## Run it

```bash
python3 main.py
```

Requirements: Python 3.12+ (written for 3.13). Pillow is used when
available; if Pillow is not installed, a pure-standard-library
fallback draws the same layout with a built-in 5×7 bitmap font and
a hand-written PNG encoder.

The program writes one image to:

```
/output/entry.png
```

If `/output` is not writable, it writes to `./output/entry.png`
instead (or to the path in `OUTPUT_PATH`).

## Determinism

- No network, no randomness, no timestamps, no API calls.
- Fixed text, fixed fonts, fixed layout, fixed PNG encoding.
- Running it twice produces byte-identical output.

Verified locally (Python 3.12.3, Pillow 10.2.0):

```bash
cd news-image-20261125
python3 main.py   # /output/entry.png
sha256sum /output/entry.png
# 9b96947e53177fc62f2b08f27dfabbf8a6bb87300949b2be75eacbdad4db9596
python3 main.py
sha256sum /output/entry.png
# 9b96947e53177fc62f2b08f27dfabbf8a6bb87300949b2be75eacbdad4db9596
```

Output: 1024×1024 PNG, RGB, 137,746 bytes (~135 KiB, < 1 MiB), opens in Pillow.

The stdlib fallback was also tested directly and produces a valid
1024×1024 PNG.

## Files

- `main.py` — the program. Draws the whole image in code; no
  pre-made image is embedded.
- `README.md` — this file.
- `LICENSE` — MIT.

## Licence

MIT — see `LICENSE`.
