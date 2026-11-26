#!/usr/bin/env python3
"""
25 November 2026 - The World in One Image
make.fun bounty: news-image-20261125

Writes one deterministic 1024x1024 PNG to /output/entry.png
(or ./output/entry.png when /output is not writable).

No network. No randomness. No timestamps. No API calls.
Only the news text below, fixed in this file, is drawn.

Pillow is used when available. A pure-standard-library fallback
(PNG encoder + 5x7 bitmap font) draws the same layout when
Pillow is not installed, so the program still runs anywhere.
"""

import os
import sys

W = 1024
H = 1024

TITLE_DATE = "25 NOVEMBER 2026"
TITLE_SUB = "THE WORLD IN ONE IMAGE"

# Fixed news content - Wednesday 25 November 2026.
# Sources: OneTurn (25 Nov 2026), Reuters (Hormuz, Cartagena, Shenzhou-24),
# Barron's / BBC via OneTurn (Nvidia), Devdiscourse Reuters summary (Huawei).
STORIES = [
    {
        "kicker": "STRAIT OF HORMUZ  |  TANKER MINES",
        "headline": "Two tankers hit mines in the Strait of Hormuz",
        "summary": "Iran's Revolutionary Guards say two oil tankers exploded and caught fire early Wednesday on an unauthorised route. The claims are not independently verified.",
        "lead": True,
    },
    {
        "kicker": "SANTA CLARA  |  NVIDIA",
        "headline": "Nvidia falls about 7% as the AI rally fades",
        "summary": "Shares drop to about $153 as lawmakers question Trump's role in reinstating CEO Jensen Huang. Nikkei -2.76%; S&P -0.5%.",
        "lead": False,
    },
    {
        "kicker": "JIUQUAN  |  SPACE",
        "headline": "Pakistan's first astronaut reaches China's space station",
        "summary": "Shenzhou-24 launches at 08:18 and docks at Tiangong at 11:56. Muhammad Zeeshan Ali, 40, is the first Pakistani in orbit and the first foreign visitor to Tiangong.",
        "lead": False,
    },
    {
        "kicker": "CARTAGENA  |  HOSTAGE SIEGE",
        "headline": "All Cartagena supermarket hostages freed",
        "summary": "Colombian forces storm the store after a siege of almost 20 hours and free all the hostages. One gunman is killed; four are detained.",
        "lead": False,
    },
    {
        "kicker": "NEW YORK  |  HUAWEI VERDICT",
        "headline": "Huawei convicted of bank fraud and trade-secret theft",
        "summary": "A US jury finds Huawei guilty on 10 of 12 counts, including sanctions violations. It is cleared of racketeering and obstruction.",
        "lead": False,
    },
    {
        "kicker": "HONIARA  |  PACIFIC TREATY",
        "headline": "Australia signs security treaty with Solomon Islands",
        "summary": "The treaty makes Australia the islands' main security partner and excludes foreign bases - seen as a blow to China.",
        "lead": False,
    },
]

BRIEF = [
    ("Bangladesh:", "Garment workers win a 36% pay rise."),
    ("US politics:", "Democrats win a House majority of at least 259 seats."),
    ("COP31:", "Climate talks collapse in Antalya."),
]

PAPER = (253, 248, 232)
WHITE = (255, 255, 255)
INK = (17, 17, 17)
RED = (178, 34, 34)
GREY = (80, 80, 80)
LIGHT_GREY = (230, 225, 210)


def output_path():
    """Return /output/entry.png when possible, else ./output/entry.png."""
    override = os.environ.get("OUTPUT_PATH")
    if override:
        parent = os.path.dirname(os.path.abspath(override))
        os.makedirs(parent, exist_ok=True)
        return override
    for base in ("/output", "output"):
        try:
            os.makedirs(base, exist_ok=True)
            probe = os.path.join(base, ".write-test")
            with open(probe, "wb") as f:
                f.write(b"")
            os.remove(probe)
            return os.path.join(base, "entry.png")
        except OSError:
            continue
    # Last resort: next to this file.
    here = os.path.dirname(os.path.abspath(__file__))
    outdir = os.path.join(here, "output")
    os.makedirs(outdir, exist_ok=True)
    return os.path.join(outdir, "entry.png")


# ---------------------------------------------------------------- Pillow path
def _find_font(bold, serif=False):
    candidates = []
    if serif:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        ]
    elif bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def _wrap(draw, text, font, max_width):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _draw_panel_pillow(draw, box, story, fonts):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=WHITE, outline=INK, width=2)
    pad = 20 if not story["lead"] else 28
    inner_x = x0 + pad
    inner_w = (x1 - x0) - 2 * pad
    if story["lead"]:
        draw.rectangle([x0, y0, x0 + 12, y1], fill=RED)
        inner_x = x0 + 36
        inner_w = (x1 - x0) - 36 - 24
    y = y0 + 16
    draw.text((inner_x, y), story["kicker"], font=fonts["kicker"], fill=RED)
    y += 26
    # Headline, up to 2 lines for side panels, 2 lines for lead.
    size = 36 if story["lead"] else 28
    while size >= 22:
        font = fonts["headline"](size)
        lines = _wrap(draw, story["headline"], font, inner_w)
        if len(lines) <= 2:
            break
        size -= 2
    for line in lines[:2]:
        draw.text((inner_x, y), line, font=font, fill=INK)
        y += size + 6
    y += 4
    sfont = fonts["summary"](20 if story["lead"] else 18)
    slines = _wrap(draw, story["summary"], sfont, inner_w)
    for line in slines[:3]:
        draw.text((inner_x, y), line, font=sfont, fill=INK)
        y += (24 if story["lead"] else 22)


def run_pillow(path):
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    def font(bold=False, serif=False, size=20):
        p = _find_font(bold, serif)
        if p:
            return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    fonts = {
        "kicker": font(bold=True, size=16),
        "headline": lambda s: font(bold=True, size=s),
        "summary": lambda s: font(bold=False, size=s),
    }

    # Outer frame.
    draw.rectangle([12, 12, 1011, 1011], outline=INK, width=3)
    draw.rectangle([20, 20, 1003, 1003], outline=INK, width=1)

    # Masthead.
    draw.text((512, 42), TITLE_DATE, font=font(bold=True, serif=True, size=52),
              fill=INK, anchor="ma")
    draw.text((512, 98), TITLE_SUB, font=font(bold=True, size=30),
              fill=INK, anchor="ma")
    draw.rectangle([32, 132, 992, 138], fill=RED)
    draw.text((512, 150), "WEDNESDAY  |  SIX STORIES THAT DEFINED THE DAY",
              font=font(bold=True, size=17), fill=GREY, anchor="ma")

    # Lead story (1).
    _draw_panel_pillow(draw, (32, 172, 992, 380), STORIES[0], fonts)
    # Row 2: stories 2 and 3.
    _draw_panel_pillow(draw, (32, 396, 500, 598), STORIES[1], fonts)
    _draw_panel_pillow(draw, (524, 396, 992, 598), STORIES[2], fonts)
    # Row 3: stories 4 (Riyadh) and 5 (Kenya).
    _draw_panel_pillow(draw, (32, 614, 500, 816), STORIES[3], fonts)
    _draw_panel_pillow(draw, (524, 614, 992, 816), STORIES[4], fonts)

    # Bottom panel: story 6 (Kyiv) as a wide strip, with its own summary.
    draw.rectangle([32, 832, 992, 920], fill=WHITE, outline=INK, width=2)
    draw.rectangle([32, 832, 44, 920], fill=RED)
    draw.text((60, 840), STORIES[5]["kicker"], font=fonts["kicker"], fill=RED)
    draw.text((60, 860), STORIES[5]["headline"],
              font=fonts["headline"](24), fill=INK)
    draw.text((60, 892), STORIES[5]["summary"],
              font=fonts["summary"](16), fill=INK)

    # IN BRIEF strip: stories 7 (GTA 6) and 8 (IMF).
    draw.rectangle([32, 932, 992, 988], fill=(238, 232, 214), outline=INK, width=2)
    draw.text((48, 942), "IN BRIEF:", font=font(bold=True, size=18), fill=RED)
    draw.text((170, 942), "Bangladesh: garment pay +36%.  |  Democrats: House majority of 259+ seats.",
              font=font(bold=False, size=18), fill=INK)
    draw.text((48, 966), "COP31 climate talks collapse in Antalya. All stories from 25 November 2026.",
              font=font(bold=False, size=15), fill=GREY)

    # Deterministic save: Pillow PNG has no timestamp chunk.
    img.save(path, format="PNG", optimize=True)
    return path


# ------------------------------------------------------- Pure-stdlib fallback
# 5x7 bitmap font, uppercase only. Used only when Pillow is unavailable.
_FONT_5X7 = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11],
    "X": [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ",": [0, 0, 0, 0, 0x0C, 0x04, 0x08],
    "-": [0, 0, 0, 0x1F, 0, 0, 0],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    ";": [0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08],
    "%": [0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13],
    "$": [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "/": [0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10],
    "|": [0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "~": [0, 0, 0x0A, 0x15, 0, 0, 0],
}


def _clean_ascii(text):
    return (
        text.replace("\u2013", "-").replace("\u2014", "-")
        .replace("\u2019", "'").replace("\u2022", "|")
        .replace("\u00e9", "E")
    )


class _Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def rect(self, x0, y0, x1, y1, color, fill=True):
        for y in range(max(0, y0), min(H, y1)):
            for x in range(max(0, x0), min(W, x1)):
                if fill or x in (x0, x1 - 1) or y in (y0, y1 - 1):
                    i = (y * W + x) * 3
                    self.px[i:i + 3] = bytes(color)

    def text(self, x, y, text, scale, color):
        text = _clean_ascii(text).upper()
        cx = x
        for ch in text:
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            for row, bits in enumerate(glyph):
                for col in range(5):
                    if bits >> (4 - col) & 1:
                        for dy in range(scale):
                            for dx in range(scale):
                                px = cx + col * scale + dx
                                py = y + row * scale + dy
                                if 0 <= px < W and 0 <= py < H:
                                    i = (py * W + px) * 3
                                    self.px[i:i + 3] = bytes(color)
            cx += 6 * scale

    def wrap(self, text, scale, max_w):
        max_chars = max(1, max_w // (6 * scale))
        words = _clean_ascii(text).upper().split()
        lines, cur = [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if len(t) <= max_chars:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines


def run_stdlib(path):
    import struct
    import zlib

    c = _Canvas()
    c.rect(0, 0, W, H, PAPER)
    c.rect(12, 12, 1012, 1012, INK, fill=False)
    c.text(200, 36, TITLE_DATE, 7, INK)
    c.text(220, 100, TITLE_SUB, 5, INK)
    c.rect(32, 132, 992, 140, RED)
    c.text(200, 152, "WEDNESDAY - SIX STORIES", 3, GREY)
    y = 180
    for s in STORIES:
        c.rect(32, y, 992, y + 118, WHITE, fill=False)
        c.text(48, y + 10, s["kicker"], 2, RED)
        for i, line in enumerate(c.wrap(s["headline"], 3, 880)):
            c.text(48, y + 32 + i * 24, line, 3, INK)
        for i, line in enumerate(c.wrap(s["summary"], 2, 880)[:2]):
            c.text(48, y + 80 + i * 16, line, 2, INK)
        y += 128
    c.text(48, 960, "IN BRIEF: BANGLADESH PAY +36% - DEMOCRATS 259+ SEATS - COP31 COLLAPSES", 2, INK)

    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(c.px[yy * W * 3:(yy + 1) * W * 3])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return path


def main():
    path = output_path()
    try:
        import PIL  # noqa: F401
        run_pillow(path)
    except ImportError:
        run_stdlib(path)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
