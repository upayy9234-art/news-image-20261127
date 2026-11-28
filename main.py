#!/usr/bin/env python3
"""Draw a one-page visual summary of world news reported on 27 Nov 2026.

The program uses only the Python standard library. It renders a fixed
1024x1024 PNG with a small bitmap font and simple vector-like shapes, so two
runs in the grader produce exactly the same bytes.
"""

import binascii
import os
import struct
import zlib


WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 242, 230)
INK = (24, 31, 43)
NAVY = (18, 42, 74)
NAVY_DARK = (12, 30, 55)
RED = (190, 45, 48)
GOLD = (214, 154, 45)
TEAL = (25, 128, 128)
BLUE = (47, 102, 174)
GREEN = (53, 132, 79)
PURPLE = (105, 76, 150)
ORANGE = (214, 105, 38)
GREY = (91, 101, 112)
LIGHT_LINE = (205, 198, 184)
WHITE = (255, 255, 255)
SKY = (196, 222, 235)


FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "....#", "....#", "....#", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "2": (".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}


class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            pos = (y * self.width + x) * 3
            self.pixels[pos:pos + 3] = bytes(colour)

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * max(0, x1 - x0)
        for yy in range(y0, y1):
            pos = (yy * self.width + x0) * 3
            self.pixels[pos:pos + len(row)] = row

    def rect(self, x, y, w, h, colour, width=1):
        self.fill_rect(x, y, w, width, colour)
        self.fill_rect(x, y + h - width, w, width, colour)
        self.fill_rect(x, y, width, h, colour)
        self.fill_rect(x + w - width, y, width, h, colour)

    def circle(self, cx, cy, radius, colour, filled=True, width=3):
        for yy in range(cy - radius, cy + radius + 1):
            for xx in range(cx - radius, cx + radius + 1):
                dist2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if filled and dist2 <= radius * radius:
                    self.set_pixel(xx, yy, colour)
                if not filled and (radius - width) ** 2 <= dist2 <= radius * radius:
                    self.set_pixel(xx, yy, colour)

    def line(self, x0, y0, x1, y1, colour, width=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        radius = max(0, width // 2)
        for step in range(steps + 1):
            xx = round(x0 + (x1 - x0) * step / steps)
            yy = round(y0 + (y1 - y0) * step / steps)
            if radius == 0:
                self.set_pixel(xx, yy, colour)
            else:
                self.circle(xx, yy, radius, colour, True)

    def polygon(self, points, colour):
        min_y = min(point[1] for point in points)
        max_y = max(point[1] for point in points)
        count = len(points)
        for yy in range(min_y, max_y + 1):
            crossings = []
            for index in range(count):
                x0, y0 = points[index]
                x1, y1 = points[(index + 1) % count]
                if y0 == y1:
                    continue
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    crossings.append(round(x0 + (yy - y0) * (x1 - x0) / (y1 - y0)))
            crossings.sort()
            for index in range(0, len(crossings) - 1, 2):
                self.fill_rect(crossings[index], yy, crossings[index + 1] - crossings[index] + 1, 1, colour)

    def text_width(self, text, scale):
        if not text:
            return 0
        return len(text) * 6 * scale - scale

    def text(self, x, y, text, colour, scale=3, bold=False):
        cursor = x
        for char in text.upper():
            glyph = FONT.get(char, FONT["?"])
            for row_index, row in enumerate(glyph):
                for col_index, mark in enumerate(row):
                    if mark == "#":
                        px = cursor + col_index * scale
                        py = y + row_index * scale
                        self.fill_rect(px, py, scale, scale, colour)
                        if bold:
                            self.fill_rect(px + max(1, scale // 2), py, scale, scale, colour)
            cursor += 6 * scale
        return cursor - x

    def centred_text(self, centre_x, y, text, colour, scale=3, bold=False):
        width = self.text_width(text, scale) + (max(1, scale // 2) if bold and text else 0)
        return self.text(centre_x - width // 2, y, text, colour, scale, bold)


def draw_globe(canvas, cx, cy, radius):
    canvas.circle(cx, cy, radius, SKY, True)
    canvas.circle(cx, cy, radius, WHITE, False, 4)
    canvas.line(cx - radius, cy, cx + radius, cy, NAVY, 3)
    canvas.line(cx, cy - radius, cx, cy + radius, NAVY, 3)
    for offset in (-radius // 2, radius // 2):
        canvas.line(cx + offset, cy - radius + 10, cx + offset, cy + radius - 10, NAVY, 2)
        canvas.line(cx - radius + 10, cy + offset, cx + radius - 10, cy + offset, NAVY, 2)
    canvas.circle(cx - radius // 3, cy - radius // 4, max(5, radius // 8), GREEN, True)
    canvas.circle(cx + radius // 3, cy + radius // 5, max(4, radius // 10), GOLD, True)


def draw_icon(canvas, kind, x, y, colour):
    canvas.circle(x + 28, y + 28, 27, colour, False, 4)
    if kind == "ship":
        canvas.polygon([(x + 12, y + 36), (x + 46, y + 36), (x + 40, y + 46), (x + 18, y + 46)], colour)
        canvas.fill_rect(x + 24, y + 20, 12, 12, colour)
        canvas.line(x + 10, y + 50, x + 48, y + 50, colour, 3)
    elif kind == "drone":
        canvas.fill_rect(x + 22, y + 24, 14, 9, colour)
        canvas.line(x + 12, y + 16, x + 46, y + 40, colour, 3)
        canvas.line(x + 46, y + 16, x + 12, y + 40, colour, 3)
        for px, py in ((12, 16), (46, 16), (12, 40), (46, 40)):
            canvas.circle(x + px, y + py, 5, colour, False, 3)
    elif kind == "eu":
        for px, py in ((28, 12), (42, 20), (42, 38), (28, 46), (14, 38), (14, 20)):
            canvas.circle(x + px, y + py, 4, colour, True)
        canvas.circle(x + 28, y + 29, 6, colour, True)
    elif kind == "target":
        canvas.circle(x + 28, y + 28, 17, colour, False, 4)
        canvas.circle(x + 28, y + 28, 8, colour, False, 3)
        canvas.circle(x + 28, y + 28, 3, colour, True)
    elif kind == "boat":
        canvas.polygon([(x + 12, y + 34), (x + 46, y + 34), (x + 40, y + 45), (x + 18, y + 45)], colour)
        canvas.line(x + 28, y + 14, x + 28, y + 34, colour, 3)
        canvas.polygon([(x + 30, y + 16), (x + 42, y + 32), (x + 30, y + 32)], colour)
        canvas.line(x + 10, y + 50, x + 48, y + 50, colour, 3)
    elif kind == "shield":
        canvas.polygon([(x + 28, y + 10), (x + 46, y + 17), (x + 42, y + 38), (x + 28, y + 48), (x + 14, y + 38), (x + 10, y + 17)], colour)
        canvas.line(x + 20, y + 28, x + 27, y + 35, WHITE, 4)
        canvas.line(x + 27, y + 35, x + 38, y + 21, WHITE, 4)
    elif kind == "phone":
        canvas.rect(x + 18, y + 10, 20, 38, colour, 4)
        canvas.fill_rect(x + 25, y + 41, 6, 3, colour)
        canvas.line(x + 14, y + 28, x + 42, y + 28, colour, 3)
    elif kind == "storm":
        canvas.polygon([(x + 31, y + 8), (x + 16, y + 31), (x + 28, y + 31), (x + 22, y + 49), (x + 43, y + 24), (x + 31, y + 24)], colour)
        canvas.line(x + 12, y + 50, x + 46, y + 50, colour, 3)


STORIES = [
    {
        "label": "MIDDLE EAST",
        "colour": RED,
        "icon": "ship",
        "headline": ("HORMUZ", "BLOCKADE TESTED"),
        "detail": ("PACIFIC ARCHER DISABLED", "IRAN: HORMUZ STAYS SHUT"),
    },
    {
        "label": "UKRAINE WAR",
        "colour": BLUE,
        "icon": "drone",
        "headline": ("UKRAINE: 155", "DRONES OVERNIGHT"),
        "detail": ("6 DEAD, 25 INJURED", "KYIV URGES US PRESSURE"),
    },
    {
        "label": "EUROPE",
        "colour": PURPLE,
        "icon": "eu",
        "headline": ("EU BUDGET", "TALKS COLLAPSE"),
        "detail": ("EUR1.582TN PLAN STALLS", "EUR45BN LOAN SPLIT"),
    },
    {
        "label": "GAZA",
        "colour": ORANGE,
        "icon": "target",
        "headline": ("GAZA STRIKE", "SURVIVOR"),
        "detail": ("CHIEF'S SON SURVIVES", "SEVERAL WOUNDED: HAMAS"),
    },
    {
        "label": "MIGRATION",
        "colour": TEAL,
        "icon": "boat",
        "headline": ("CANARY", "CROSSING DEADLY"),
        "detail": ("AT LEAST 8 DEAD", "ABOUT 100 ABOARD"),
    },
    {
        "label": "AFRICA",
        "colour": GREEN,
        "icon": "shield",
        "headline": ("NIGER ATTACK", "KILLS 13 SOLDIERS"),
        "detail": ("MINISTRY: 20 WOUNDED", "GUARD POST ATTACKED"),
    },
    {
        "label": "ASIA",
        "colour": GOLD,
        "icon": "phone",
        "headline": ("INDIA FREES 164", "FROM SCAM RACKET"),
        "detail": ("92 INDONESIANS", "72 MALAYSIANS"),
    },
    {
        "label": "UNITED STATES",
        "colour": NAVY,
        "icon": "storm",
        "headline": ("US STORM", "BLACKS OUT 1M"),
        "detail": ("NEARLY 1M CUSTOMERS", "70 MPH GUSTS"),
    },
]


def draw_story_card(canvas, story, x, y, w, h):
    colour = story["colour"]
    canvas.fill_rect(x + 5, y + 6, w, h, (220, 211, 193))
    canvas.fill_rect(x, y, w, h, WHITE)
    canvas.rect(x, y, w, h, LIGHT_LINE, 2)
    canvas.fill_rect(x, y, 12, h, colour)
    canvas.fill_rect(x + 24, y + 16, 54, 5, colour)
    canvas.text(x + 24, y + 27, story["label"], colour, 2, True)
    draw_icon(canvas, story["icon"], x + w - 82, y + 18, colour)
    headline_y = y + 50
    for line in story["headline"]:
        canvas.text(x + 24, headline_y, line, INK, 4, True)
        headline_y += 31
    detail_y = y + 116
    for line in story["detail"]:
        canvas.text(x + 24, detail_y, line, (52, 62, 74), 3, True)
        detail_y += 22


def render():
    canvas = Canvas(WIDTH, HEIGHT, PAPER)
    canvas.rect(12, 12, WIDTH - 24, HEIGHT - 24, NAVY, 5)

    canvas.fill_rect(28, 28, WIDTH - 56, 126, NAVY)
    canvas.fill_rect(28, 146, WIDTH - 56, 8, RED)
    canvas.text(52, 48, "THE WORLD IN ONE DAY", WHITE, 5, True)
    canvas.text(54, 96, "FRIDAY 27 NOVEMBER 2026", GOLD, 4, True)
    draw_globe(canvas, 888, 90, 48)

    canvas.fill_rect(28, 162, WIDTH - 56, 34, RED)
    canvas.centred_text(WIDTH // 2, 170, "EIGHT STORIES THAT SHAPED THE DAY", WHITE, 3, True)

    margin = 28
    gap_x = 16
    gap_y = 12
    card_w = (WIDTH - margin * 2 - gap_x) // 2
    card_h = 164
    start_y = 208
    for index, story in enumerate(STORIES):
        col = index % 2
        row = index // 2
        x = margin + col * (card_w + gap_x)
        y = start_y + row * (card_h + gap_y)
        draw_story_card(canvas, story, x, y, card_w, card_h)

    footer_y = 912
    canvas.fill_rect(28, footer_y, WIDTH - 56, 84, NAVY_DARK)
    canvas.fill_rect(28, footer_y, WIDTH - 56, 6, GOLD)
    canvas.centred_text(WIDTH // 2, footer_y + 16, "NZ 65/130 ONE SHORT | CANADA BACKS QUEBEC BAN", WHITE, 3, True)
    canvas.centred_text(WIDTH // 2, footer_y + 48, "CLOUD ONE BREACHED | S&P +1.6% BLACK FRIDAY", WHITE, 3, True)
    return canvas


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(canvas):
    raw = bytearray()
    row_bytes = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * row_bytes
        raw.extend(canvas.pixels[start:start + row_bytes])
    header = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return b"".join((
        b"\x89PNG\r\n\x1a\n",
        png_chunk(b"IHDR", header),
        png_chunk(b"IDAT", zlib.compress(bytes(raw), 9)),
        png_chunk(b"IEND", b""),
    ))


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    image = encode_png(render())
    with open(os.path.join(output_dir, "entry.png"), "wb") as handle:
        handle.write(image)


if __name__ == "__main__":
    main()
