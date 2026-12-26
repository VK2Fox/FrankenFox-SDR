"""Render original FrankenFox H2 splash artwork from the embedded logo.

No graphics libraries required. 240x304, uncompressed 24-bit bottom-up BMP
matches the PortaPack H2 LCD loader (16-pixel system status bar above it).
"""
import math
import pathlib
import re
import shutil
import struct

W, H = 240, 304
DESIGNS = {
    "ff-blue.bmp": ((5, 13, 27), (12, 44, 71), (45, 221, 255), "radar"),
    "ff-amber.bmp": ((19, 12, 13), (77, 38, 21), (255, 168, 71), "signal"),
    "ff-green.bmp": ((4, 19, 19), (12, 58, 42), (102, 255, 170), "grid"),
}


def render(logo, base, glow, accent, style):
    data = bytearray(W * H * 3)

    def put(x, y, col):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            data[i:i + 3] = bytes(col)

    def rect(x, y, w, h, col):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                put(xx, yy, col)

    def line(x0, y0, x1, y1, col):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for j in range(steps + 1):
            put(round(x0 + (x1 - x0) * j / steps),
                round(y0 + (y1 - y0) * j / steps), col)

    def logo_part(x0, x1, x, y, scale, col):
        for sy in range(16):
            for sx in range(x0, x1):
                bit = sy * 80 + sx
                if logo[bit // 8] & (1 << (bit % 8)):
                    rect(x + (sx - x0) * scale, y + sy * scale, scale, scale, col)

    for y in range(H):
        for x in range(W):
            dx, dy = x - 120, y - 115
            strength = max(0, 1 - math.hypot(dx, dy * .82) / 170)
            pattern = 0
            if style == "radar":
                radius = math.hypot(dx, dy)
                pattern = .15 if any(abs(radius - r) < .75 for r in (57, 79, 101, 123)) else 0
                if (x == 120 or y == 115) and radius < 123:
                    pattern += .08
            elif style == "grid":
                pattern = .10 if x % 16 == 0 or y % 16 == 0 else 0
                if (x + y) % 38 == 0:
                    pattern += .035
            elif style == "signal":
                pattern = .12 if (x + 2 * y) % 38 < 2 else 0
            f = min(1, strength * .86 + pattern)
            put(x, y, tuple(round(a + (b - a) * f) for a, b in zip(base, glow)))

    # Thin framing and short bright corner registration marks.
    dim = tuple((a + b) // 2 for a, b in zip(base, glow))
    for x in (9, 230):
        line(x, 10, x, 293, dim)
        for y, sign in ((10, 1), (293, -1)):
            line(x, y, x, y + sign * 16, accent)
            line(x, y, x + (16 if x == 9 else -16), y, accent)
    line(9, 10, 230, 10, dim)
    line(9, 293, 230, 293, dim)
    # The fox mark and wordmark are exact pixel shapes from the firmware.
    logo_part(0, 16, 72, 55, 6, accent)
    rect(23, 167, 194, 51, base)
    logo_part(16, 80, 24, 169, 3, (232, 246, 250))
    line(33, 222, 207, 222, dim)
    # Stylised RF signature, independent of real captured signals.
    last = (24, 255)
    for x in range(25, 216):
        envelope = max(0, 1 - abs(x - 120) / 96)
        y = 255 + round(16 * envelope * math.sin(x * .24) * math.cos(x * .071))
        line(*last, x, y, accent)
        last = x, y
    for x in range(25, 216, 10):
        line(x, 279, x, 281 + (3 if x % 20 == 5 else 0), dim)
    row_bytes = W * 3  # already divisible by four
    bgr = bytearray()
    for y in range(H - 1, -1, -1):
        for x in range(W):
            i = y * row_bytes + x * 3
            bgr.extend(data[i:i + 3][::-1])
    return (struct.pack("<2sIHHI", b"BM", 54 + len(bgr), 0, 0, 54)
            + struct.pack("<IiiHHIIiiII", 40, W, H, 1, 24, 0, len(bgr), 2835, 2835, 0, 0)
            + bgr)


def generate_splashes(source, sd):
    header = (source / "firmware/application/bitmap.hpp").read_text()
    body = re.search(r"bitmap_titlebar_image_data\[\] = \{(.*?)\};", header, re.S).group(1)
    logo = bytes(int(v, 16) for v in re.findall(r"0x([0-9a-fA-F]{2})", body))
    if len(logo) != 160:
        raise ValueError("Expected 80x16 FrankenFox logo")
    folder = sd / "FFSPLASH"
    folder.mkdir(parents=True, exist_ok=True)
    for filename, (base, glow, accent, style) in DESIGNS.items():
        (folder / filename).write_bytes(render(logo, base, glow, accent, style))
    shutil.copyfile(folder / "ff-blue.bmp", sd / "ffboot.bmp")
    (folder / "README.txt").write_text(
        "FrankenFox SDR H2 splash screens\n"
        "Blue (default), Amber, Green. 240x304 RGB BMP.\n"
        "More Apps > Settings > Splash settings: enable Show splash,\n"
        "Select pict., open a BMP and press Right to make it the default.\n"
        "Enable Random splash on boot and Save to choose randomly from FFSPLASH.\n"
        "Old /splash.bmp and /SPLASH are ignored and can be retained for Mayhem.\n"
        "Back up /ffboot.bmp before unpacking if you have a custom selection.\n",
        encoding="ascii")


if __name__ == "__main__":
    import sys
    generate_splashes(*(pathlib.Path(p) for p in sys.argv[1:]))
