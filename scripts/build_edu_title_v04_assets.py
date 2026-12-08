#!/usr/bin/env python3
"""Build the v0.4 EDUFP title background from the v0.3 asset pack.

Why: the v0.3 background has the streaks baked into the art itself.
Rendering edu_fp_bg (tiles + tilemap + palette) outside the game shows that
pixel rows 0-11 (top) and 147-159 (bottom) are not artwork: each column just
repeats an edge colour, which makes the vertical stripes seen in mGBA. Row
159 is a single colour (palette index 239) across all 240 pixels.

What this does, and nothing else:
- keeps the clean artwork, rows 12-146, pixel for pixel;
- replaces the 12 top rows and 13 bottom rows with flat bars in colours
  that already exist in the palette: near-black (index 198) with a
  one-pixel emerald line (index 26) against the art;
- keeps the 512-byte palette byte for byte (still 256 colours, 8bpp);
- re-cuts the 8x8 tiles (exact duplicates merged, no flips, as in v0.3),
  with the bar tile as tile 0 so unused tilemap cells match the bars;
- writes a 32x32 tilemap for BG screenbase 31 (rows 20-31 and columns
  30-31 are off screen and point at tile 0);
- LZ77-compresses both files in the BIOS format, never using a back
  reference of distance 1, so LZ77UnCompVram (16-bit VRAM writes) is safe.

It also converts the EDUFP logo (EMERALD / GENERATIONS / EDUFP), drawn as
16-colour pixel art in assets/edu_fp_title/edu_title_logo.png (192x96,
indexed), into an OBJ sheet of eight 64x32 pieces (4bpp, 1D mapping, 32
tiles per piece, 0x2000 bytes) plus a 16-colour palette:
edu_title_logo.4bpp.lz and edu_title_logo.gbapal. Piece order: EMERALD 0-2,
GENERATIONS 3-5, EDUFP 6-7 (left to right).

Palette indices 0 and 239 are not used by the bars: 0 is the BG
transparent/backdrop colour and 239 is the colour the original title code
animated (UpdateLegendaryMarkingColor).

Usage (needs Pillow):
    python3 scripts/build_edu_title_v04_assets.py [--preview out.png]
Input:  assets/edu_fp_title/Edufp_Title_GBA_Assets_256color.zip   (v0.3)
        assets/edu_fp_title/edu_title_logo.png
Output: assets/edu_fp_title/Edufp_Title_GBA_Assets_256color_v0.4.zip
The output is deterministic (fixed zip timestamps).
"""

from __future__ import annotations

import argparse
import struct
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = PROJECT_ROOT / "assets" / "edu_fp_title"
SOURCE_PACK = ASSET_DIR / "Edufp_Title_GBA_Assets_256color.zip"
OUTPUT_PACK = ASSET_DIR / "Edufp_Title_GBA_Assets_256color_v0.4.zip"
LOGO_PNG = ASSET_DIR / "edu_title_logo.png"
# (top, left) of each 64x32 logo piece in edu_title_logo.png, in OBJ order.
LOGO_PIECES = ((0, 0), (0, 64), (0, 128), (32, 0), (32, 64), (32, 128), (64, 0), (64, 64))

SCREEN_W, SCREEN_H = 240, 160
MAP_W, MAP_H = 32, 32
TOP_BAD_ROWS = 12      # rows 0-11 are streaked in v0.3
BOTTOM_BAD_START = 147  # rows 147-159 are streaked in v0.3
BAR_COLOR = 198        # RGB5 (1,1,1), near black
LINE_COLOR = 26        # RGB5 (5,26,15), emerald
FORBIDDEN = {0, 239}

BG_FILES = ("edu_fp_bg.4bpp.lz", "edu_fp_bg.bin.lz", "edu_fp_bg.gbapal")
KEEP_FILES = ("edu_title_letters.4bpp.lz", "edu_title_letters.gbapal")


def lz77_decompress(data: bytes) -> bytes:
    if data[0] != 0x10:
        raise SystemExit("not a BIOS LZ77 stream")
    size = data[1] | data[2] << 8 | data[3] << 16
    out = bytearray()
    i = 4
    while len(out) < size:
        flags = data[i]
        i += 1
        for bit in range(8):
            if len(out) >= size:
                break
            if flags & (0x80 >> bit):
                v = data[i] << 8 | data[i + 1]
                i += 2
                length = (v >> 12) + 3
                dist = (v & 0xFFF) + 1
                for _ in range(length):
                    out.append(out[-dist])
            else:
                out.append(data[i])
                i += 1
    return bytes(out)


def lz77_compress(data: bytes) -> bytes:
    """Greedy BIOS LZ77 (type 0x10), VRAM-safe: distance is always >= 2."""
    out = bytearray([0x10, len(data) & 0xFF, len(data) >> 8 & 0xFF, len(data) >> 16 & 0xFF])
    i = 0
    n = len(data)
    while i < n:
        flag_pos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if i >= n:
                break
            best_len, best_dist = 0, 0
            for dist in range(2, min(i, 0x1000) + 1):
                length = 0
                while length < 18 and i + length < n and data[i + length] == data[i + length - dist]:
                    length += 1
                if length > best_len:
                    best_len, best_dist = length, dist
                    if length == 18:
                        break
            if best_len >= 3:
                flags |= 0x80 >> bit
                v = (best_len - 3) << 12 | (best_dist - 1)
                out += bytes([v >> 8, v & 0xFF])
                i += best_len
            else:
                out.append(data[i])
                i += 1
        out[flag_pos] = flags
    while len(out) % 4:
        out.append(0)
    return bytes(out)


def decode_screen(gfx: bytes, tilemap: bytes) -> list[list[int]]:
    entries = struct.unpack("<%dH" % (len(tilemap) // 2), tilemap)
    grid = []
    for y in range(SCREEN_H):
        row = []
        for x in range(SCREEN_W):
            e = entries[(y // 8) * MAP_W + x // 8]
            tile = e & 0x3FF
            tx, ty = x % 8, y % 8
            if e & 0x400:
                tx = 7 - tx
            if e & 0x800:
                ty = 7 - ty
            row.append(gfx[tile * 64 + ty * 8 + tx])
        grid.append(row)
    return grid


def fix_edges(grid: list[list[int]]) -> list[list[int]]:
    fixed = [row[:] for row in grid]
    for y in range(SCREEN_H):
        if y < TOP_BAD_ROWS - 1 or y > BOTTOM_BAD_START:
            fixed[y] = [BAR_COLOR] * SCREEN_W
        elif y in (TOP_BAD_ROWS - 1, BOTTOM_BAD_START):
            fixed[y] = [LINE_COLOR] * SCREEN_W
    return fixed


def encode_screen(grid: list[list[int]]) -> tuple[bytes, bytes]:
    bar_tile = bytes([BAR_COLOR] * 64)
    tiles: list[bytes] = [bar_tile]
    index = {bar_tile: 0}
    entries = [0] * (MAP_W * MAP_H)
    for ty in range(SCREEN_H // 8):
        for tx in range(SCREEN_W // 8):
            tile = bytes(grid[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
            if tile not in index:
                index[tile] = len(tiles)
                tiles.append(tile)
            entries[ty * MAP_W + tx] = index[tile]
    if len(tiles) > 0xF800 // 64:
        raise SystemExit(f"{len(tiles)} tiles would overlap the tilemap at screenbase 31")
    return b"".join(tiles), struct.pack("<%dH" % len(entries), *entries)


def build_logo() -> tuple[bytes, bytes]:
    from PIL import Image

    img = Image.open(LOGO_PNG)
    if img.mode != "P" or img.size != (192, 96):
        raise SystemExit("edu_title_logo.png must be an indexed 192x96 image")
    rgb = img.getpalette()[: 16 * 3]
    if max(img.tobytes()) > 15:
        raise SystemExit("edu_title_logo.png uses more than 16 colours")
    pal = b"".join(
        struct.pack("<H", (rgb[i * 3] >> 3) | (rgb[i * 3 + 1] >> 3) << 5 | (rgb[i * 3 + 2] >> 3) << 10)
        for i in range(16)
    )
    px = img.load()
    sheet = bytearray()
    for top, left in LOGO_PIECES:
        for ty in range(4):
            for tx in range(8):
                for y in range(8):
                    for x in range(0, 8, 2):
                        a = px[left + tx * 8 + x, top + ty * 8 + y]
                        b = px[left + tx * 8 + x + 1, top + ty * 8 + y]
                        sheet.append(a | b << 4)
    if len(sheet) != 0x2000:
        raise SystemExit("logo sheet must be 0x2000 bytes")
    return bytes(sheet), pal


def save_preview(grid: list[list[int]], palette: bytes, path: Path) -> None:
    from PIL import Image  # optional, only for --preview

    colors = []
    for c in struct.unpack("<256H", palette):
        colors.append(((c & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c >> 10 & 31) * 255 // 31))
    img = Image.new("RGB", (SCREEN_W, SCREEN_H))
    img.putdata([colors[v] for row in grid for v in row])
    img.resize((SCREEN_W * 3, SCREEN_H * 3), Image.NEAREST).save(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", type=Path, help="also write a 3x PNG preview of the new background")
    args = parser.parse_args()

    with zipfile.ZipFile(SOURCE_PACK) as pack:
        files = {name: pack.read(name) for name in BG_FILES + KEEP_FILES}

    palette = files["edu_fp_bg.gbapal"]
    if len(palette) != 512:
        raise SystemExit("expected a 256-colour (512-byte) palette")
    for c in (BAR_COLOR, LINE_COLOR):
        if c in FORBIDDEN:
            raise SystemExit(f"bar colour {c} is reserved")

    gfx = lz77_decompress(files["edu_fp_bg.4bpp.lz"])
    tilemap = lz77_decompress(files["edu_fp_bg.bin.lz"])
    old = decode_screen(gfx, tilemap)
    new = fix_edges(old)

    for y in range(TOP_BAD_ROWS, BOTTOM_BAD_START):
        if new[y] != old[y]:
            raise SystemExit(f"artwork row {y} changed")

    new_gfx, new_map = encode_screen(new)
    if decode_screen(new_gfx, new_map) != new:
        raise SystemExit("tile re-encode is not lossless")

    gfx_lz = lz77_compress(new_gfx)
    map_lz = lz77_compress(new_map)
    if lz77_decompress(gfx_lz) != new_gfx or lz77_decompress(map_lz) != new_map:
        raise SystemExit("LZ77 round trip failed")

    files["edu_fp_bg.4bpp.lz"] = gfx_lz
    files["edu_fp_bg.bin.lz"] = map_lz

    logo_sheet, logo_pal = build_logo()
    logo_lz = lz77_compress(logo_sheet)
    if lz77_decompress(logo_lz) != logo_sheet:
        raise SystemExit("logo LZ77 round trip failed")
    files["edu_title_logo.4bpp.lz"] = logo_lz
    files["edu_title_logo.gbapal"] = logo_pal
    with zipfile.ZipFile(OUTPUT_PACK, "w", zipfile.ZIP_DEFLATED) as pack:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 8, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            pack.writestr(info, files[name])

    print(f"tiles: {len(new_gfx) // 64} ({len(new_gfx)} bytes, VRAM 0x0000-0x{len(new_gfx):04X})")
    print(f"tilemap: {len(new_map)} bytes at screenbase 31 (0xF800-0xFFFF)")
    print(f"logo: 8 OBJ pieces 64x32, {len(logo_sheet)} bytes, 16 colours")
    print(f"wrote {OUTPUT_PACK.relative_to(PROJECT_ROOT)}")
    if args.preview:
        save_preview(new, palette, args.preview)
        print(f"preview: {args.preview}")


if __name__ == "__main__":
    main()
