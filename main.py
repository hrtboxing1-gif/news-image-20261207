#!/usr/bin/env python3
"""make.fun entry: "Today's News in One Image" (7 December 2026).

Writes one 1024x1024 PNG newspaper front page to /output/entry.png
(or to the directory named by $MAKEFUN_OUTPUT_DIR when set).

The page sums up Monday 7 December 2026: Bitcoin steadying near
$46,000 after a week that cost it 26 percent (Finnhub, FinanceFeeds,
CoinGecko, 6 Dec 2026); Le Pen meeting Meloni in Rome (Jagran Josh,
7 Dec 2026); India lifting its repo rate to 6 percent (Jagran Josh,
7 Dec 2026); Verstappen winning the Abu Dhabi finale (Newstalk ZB,
7 Dec 2026); Labour winning a second recount in New Zealand
(Newstalk ZB, 7 Dec 2026). Every story on the page names its source
and its date.

Only the Python standard library is used. The page is drawn into an
RGB pixel buffer with a hand-built 5x7 bitmap font (no font files, no
Pillow anywhere, not even at build time) and encoded as PNG by hand
(zlib + struct). No network, no image files are read.
"""
import os
import struct
import zlib
from pathlib import Path

SIZE = 1024
PAPER = (253, 252, 245)
INK = (18, 18, 18)
GREY = (96, 96, 96)
RED = (172, 32, 32)
BLUE = (38, 68, 112)
LIGHT = (232, 230, 220)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written as strings
# of 0/1, top row first, leftmost bit first. Lowercase letters sit on
# rows 2-6, with descenders (g, j, p, q, y) reaching row 6.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10010", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00000", "00100"),
    ",": ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    ":": ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    ";": ("00000", "00100", "00000", "00000", "00100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(SIZE * SIZE * 3)
for _i in range(SIZE * SIZE):
    buf[_i * 3] = PAPER[0]
    buf[_i * 3 + 1] = PAPER[1]
    buf[_i * 3 + 2] = PAPER[2]


def rect(x0, y0, x1, y1, color):
    """Fill an axis-aligned rectangle, clipped to the canvas."""
    x0 = max(0, int(x0))
    y0 = max(0, int(y0))
    x1 = min(SIZE - 1, int(x1))
    y1 = min(SIZE - 1, int(y1))
    if x1 < x0 or y1 < y0:
        return
    row = bytes(color) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * SIZE + x0) * 3
        buf[i:i + len(row)] = row


def hline(x0, x1, y, color, thick=1):
    rect(x0, y, x1, y + thick - 1, color)


def vline(x, y0, y1, color, thick=1):
    rect(x, y0, x + thick - 1, y1, color)


def frame(x0, y0, x1, y1, color, thick=2):
    hline(x0, x1, y0, color, thick)
    hline(x0, x1, y1 - thick + 1, color, thick)
    vline(x0, y0, y1, color, thick)
    vline(x1 - thick + 1, y0, y1, color, thick)


def glyph(ch, x, y, scale, color):
    """Draw one glyph with its top-left corner at (x, y)."""
    rows = FONT.get(ch)
    if rows is None:
        rows = FONT["?"]
    for r, bits in enumerate(rows):
        for c, bit in enumerate(bits):
            if bit == "1":
                rect(x + c * scale, y + r * scale,
                     x + c * scale + scale - 1, y + r * scale + scale - 1,
                     color)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, x, y, scale, color=INK):
    """Draw a string left-aligned at (x, y). Returns the x after it."""
    cx = x
    for ch in s:
        glyph(ch, cx, y, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(s, cx, y, scale, color=INK):
    draw_text(s, cx - text_width(s, scale) // 2, y, scale, color)


def wrap(s, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for chunk in s.split("\n"):
        words = chunk.split()
        cur = ""
        for w in words:
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines

# ---------------------------------------------------------------- motifs
def diag(x0, y0, x1, y1, color, thick=3):
    """A short diagonal stroke, stamped as small squares along the line."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        rect(x, y, x + thick - 1, y + thick - 1, color)


def temple(x, y, w, h, color):
    """A tiny classical building: pediment, columns, steps."""
    # pediment: stacked narrowing rows, apex at the top
    rows = 6
    for i in range(rows):
        inset = (rows - 1 - i) * (w // 2) // rows
        rect(x + inset, y + i * 2, x + w - inset, y + i * 2 + 1, color)
    top = y + rows * 2
    rect(x, top, x + w, top + 3, color)
    col_w = 7
    gap = (w - 3 * col_w) // 4
    for k in range(3):
        cx = x + gap + k * (col_w + gap)
        rect(cx, top + 4, cx + col_w - 1, y + h - 8, color)
    rect(x, y + h - 7, x + w, y + h - 4, color)
    rect(x - 3, y + h - 3, x + w + 3, y + h, color)


def checker_flag(x, y, color):
    """A small chequered racing flag on a pole."""
    sq = 11
    for r in range(3):
        for c in range(4):
            if (r + c) % 2 == 0:
                rect(x + c * sq, y + r * sq, x + c * sq + sq - 1,
                     y + r * sq + sq - 1, color)
    rect(x - 3, y, x - 1, y + 44, color)


def ballot_box(x, y, color):
    """A ballot box with a slot and a tick above it."""
    rect(x, y + 12, x + 60, y + 44, color)
    rect(x + 8, y + 12, x + 52, y + 14, PAPER)
    # tick above the box: two diagonal strokes
    diag(x + 64, y + 8, x + 70, y + 14, color)
    diag(x + 70, y + 14, x + 82, y + 2, color)


# ---------------------------------------------------------------- page
def build_page():
    # Masthead
    draw_centered("THE WORLD TODAY", SIZE // 2, 26, 6, INK)
    hline(32, 992, 80, RED, 3)
    hline(32, 992, 86, INK, 1)
    draw_centered("MONDAY 7 DECEMBER 2026", SIZE // 2, 98, 3, INK)
    draw_centered("WORLD NEWS IN ONE PAGE", SIZE // 2, 126, 2, GREY)

    # Lead story
    frame(32, 150, 992, 500, INK, 2)
    draw_text("MARKETS - LEAD STORY", 48, 166, 2, RED)
    draw_text("BITCOIN STEADIES NEAR $46,000", 48, 192, 4, INK)
    draw_text("AFTER A WEEK THAT COST 26%", 48, 226, 4, INK)
    hline(48, 976, 258, LIGHT, 2)
    body = ("Bitcoin changed hands at $46,223 on Sunday evening, up from a "
            "Saturday low of $40,833, its lowest since January 2024. The "
            "coin is down 26 percent in a week after an NSA advisory on "
            "post-quantum cryptography set off forced sales of leveraged "
            "long positions.")
    for i, line in enumerate(wrap(body, 76)):
        draw_text(line, 48, 272 + i * 18, 2, INK)
    # Weekly closes bar chart (daily close, $)
    closes = [58890, 52886, 45365, 43042, 46223]
    days = ["3 Dec", "4 Dec", "5 Dec", "6 Dec", "6 Dec"]
    base = 440
    top = 352
    for i, value in enumerate(closes):
        slot_x = 48 + i * 185
        bar_h = int((value / 58890) * (base - top - 6))
        rect(slot_x + 47, base - bar_h, slot_x + 137, base, BLUE)
        label = f"{value:,}"
        draw_centered(label, slot_x + 92, base - bar_h - 16, 2, INK)
        draw_centered(days[i], slot_x + 92, base + 6, 2, GREY)
    draw_text("Sources: Finnhub, FinanceFeeds, CoinGecko - 6 Dec 2026",
              48, 472, 2, INK)

    # Four smaller stories, 2x2 grid
    stories = [
        ("EUROPE", "LE PEN MEETS MELONI", "IN ROME",
         "The French and Italian leaders meet in Rome to discuss "
         "political cooperation ahead of elections.",
         "Jagran Josh, 7 Dec 2026", "temple"),
        ("ASIA", "INDIA RAISES KEY", "RATE TO 6%",
         "The Reserve Bank of India lifts its repo rate by 50 basis "
         "points to fight inflation.",
         "Jagran Josh, 7 Dec 2026", "temple"),
        ("SPORT", "VERSTAPPEN WINS", "ABU DHABI FINALE",
         "Max Verstappen beats Oscar Piastri with a late overtake in "
         "the final Formula One race of the year.",
         "Newstalk ZB, 7 Dec 2026", "flag"),
        ("PACIFIC", "LABOUR WINS", "NZ RECOUNT",
         "New Zealand's Labour Party wins a second election recount, "
         "while PM Luxon takes the finance job.",
         "Newstalk ZB, 7 Dec 2026", "ballot"),
    ]
    cells = [(32, 520), (520, 520), (32, 746), (520, 746)]
    for (cx, cy), (kick, head1, head2, text, src, motif) in zip(cells, stories):
        frame(cx, cy, cx + 472, cy + 210, INK, 2)
        draw_text(kick, cx + 14, cy + 10, 2, GREY)
        draw_text(head1, cx + 14, cy + 34, 3, INK)
        draw_text(head2, cx + 14, cy + 60, 3, INK)
        for i, line in enumerate(wrap(text, 36)):
            draw_text(line, cx + 14, cy + 92 + i * 18, 2, INK)
        if motif == "temple":
            temple(cx + 14, cy + 152, 84, 44, INK)
        elif motif == "flag":
            checker_flag(cx + 14, cy + 152, INK)
        else:
            ballot_box(cx + 14, cy + 152, INK)
        draw_text(src, cx + 112, cy + 168, 2, INK)

    # Footer
    hline(32, 992, 972, INK, 1)
    draw_centered("ALL STORIES SOURCED AND DATED - PRICES AS OF 6 DEC 2026",
                  SIZE // 2, 984, 2, GREY)


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)
        raw += buf[y * SIZE * 3:(y + 1) * SIZE * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def verify_png(path):
    """Second-pass check: the sealed gate only accepts a whole PNG of
    at most 1 MiB and exactly 1024x1024, so refuse to finish with a
    file that fails either condition."""
    data = path.read_bytes()
    if len(data) > 1048576:
        raise SystemExit(f"entry.png is {len(data)} bytes; gate limit is 1 MiB")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (SIZE, SIZE):
        raise SystemExit(f"entry.png is {width}x{height}; gate needs 1024x1024")
    return len(data)


def main():
    build_page()
    png = encode_png()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    out_path.write_bytes(png)
    size = verify_png(out_path)
    print(f"Wrote {out_path} ({size} bytes, {SIZE}x{SIZE})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
