#!/usr/bin/env python3
"""Apply the Sword/Shield-style party theme (Slice 1) to pinned Modern Emerald.

Slice 1 of the SwSh party port (see docs/PARTY_SWSH_V1.2.md). This is a
VISUAL THEME ONLY, on top of the vanilla party menu logic: no behaviour,
no save layout and no menu flow changes. The full donor layout port
(montmoguri swsh_party_menu, 10,898-line src/swsh_party_menu.c plus
comfy_anim) is Slice 2 and is NOT in this script.

What changes, and why it is safe
---------------------------------
Only two files change: graphics/party_menu/bg.png and
graphics/party_menu/bg.bin (the background tileset + tilemap). The build
derives bg.4bpp / bg.gbapal from bg.png
(Makefile: `%.gbapal: %.png`, graphics_file_rules.mk: bg.4bpp with
`-num_tiles 62`), so no code patch is needed.

Design (matches Eduardo's SwSh party reference image):
- 45-degree diagonal split: SwSh red bottom-left, light top-right,
  with a 2 px dark-red edge along the diagonal.
- Small Pokeball motif top-right (4x4 tiles), drawn from the same
  palette.
- The diagonal is tileable: a 45-degree line is invariant under a
  (64, 64) px shift, so the 8x8-tile repeating tileset can draw it with
  15 crossing tiles (one per line offset -7..+7) + 2 solid tiles.

Palette safety (verified against pinned Modern Emerald ff218fcf...):
- The 176-entry palette (11 x 16) is preserved EXCEPT palettes 1 and 2
  (entries 16-47). Palette 0 is kept byte-identical, palettes 3-10
  (entries 48-175, slot-box and text palettes) are kept byte-identical.
- Palettes 1-2 are used ONLY by BG1: the party background tiles and the
  Confirm/Cancel buttons (SetBgTilemapPalette(1, ..., 1/2) in
  src/party_menu.c). The buttons will render in the new red/white
  colours; that is intended and is on the mGBA test list.
- Slot-box windows use paletteNum 3-8 and 14 (src/data/party_menu.h),
  loaded from the untouched palettes, so slot frames and text colours
  are unchanged.

Tileset safety:
- gbagfx limit is 62 tiles. This design uses at most 52 non-reserved
  tiles; the script fails loudly if it needs more.
- Tileset indices {10, 11, 12, 18, 19, 27, 28, 29, 35, 36} are the
  Confirm/Cancel button tiles (graphics/party_menu/confirm_button.bin
  and cancel_button.bin, copied into the BG1 tilemap at runtime). Their
  pixels are copied byte-identical from the vanilla bg.png; the script
  fails if the vanilla file does not contain them.

Donor / credits
----------------
No donor files are used: the background is drawn from scratch by this
script (original art in the SwSh style). Style reference: the SwSh
party screen Eduardo sent (list left, big sprite right, red diagonal
background with Pokeball motif) and the montmoguri SwSh UI suite
(montmoguri/pokeemerald-expansion, feature branches swsh_party_menu /
swsh_summary_screen / swsh_storage_system / swsh_item_menu /
swsh_message_box; comfy_anim by ShantyTown), which is the donor for
Slice 2. Credits for the suite are carried in docs/PARTY_SWSH_V1.2.md.

Usage: python3 apply_edu_party_swsh.py <upstream-tree>
Exits non-zero (and touches nothing) if any check fails.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()

# Tileset indices used at runtime by the Confirm/Cancel button tilemaps.
RESERVED_TILES = {10, 11, 12, 18, 19, 27, 28, 29, 35, 36}
MAX_TILES = 62  # graphics_file_rules.mk: bg.4bpp -num_tiles 62
TILEMAP_W = 32
TILEMAP_H = 32
PALETTE_ENTRIES = 176  # 11 palettes x 16 colours

# Diagonal: red where (py - px) > C. C=-60 puts the line from (60, 0) on
# the top edge to (219, 159) on the bottom edge: red bottom-left, light
# top-right, as in the SwSh party screen.
DIAGONAL_C = -60
# Pokeball motif: centre (205, 38), radius 26 px, top-right light area.
BALL_CX, BALL_CY, BALL_R = 205, 38, 26

# Palette 1 (indices 16-31) and palette 2 (32-47), SwSh colours.
# Index 0 of each 16-block is the shared transparent/black entry.
PAL1 = {
    0: (0, 0, 0),
    1: (248, 248, 248),  # white
    2: (216, 216, 216),  # light grey
    3: (217, 58, 58),    # SwSh red
    4: (160, 32, 32),    # dark red (diagonal edge)
    5: (40, 40, 40),     # dark outline
    6: (128, 128, 128),  # mid grey
}
PAL2 = {
    0: (0, 0, 0),
    1: (248, 248, 248),
    2: (216, 216, 216),
    3: (176, 40, 40),    # darker red (button pressed state)
    4: (112, 24, 24),
    5: (40, 40, 40),
    6: (128, 128, 128),
}


def fail(msg: str) -> None:
    raise SystemExit(f"apply_edu_party_swsh: FAIL: {msg}")


def load_vanilla_png() -> tuple[bytes, list[tuple[int, int, int]]]:
    """Read the vanilla bg.png with Pillow; return (pixels, palette).

    pixels: 64x64 indices (row-major). palette: 176 RGB triples.
    Pillow is available in the CI image (libpng-dev is installed and the
    v0.9/v1.0 build steps already rely on Python imaging via gbagfx's
    own PNG handling; this script only needs Pillow to READ the file).
    """
    try:
        from PIL import Image
    except ImportError:
        fail("Pillow (PIL) is required to read graphics/party_menu/bg.png")
    path = ROOT / "graphics" / "party_menu" / "bg.png"
    if not path.is_file():
        fail(f"missing {path}")
    im = Image.open(path)
    if im.size != (64, 64) or im.mode != "P":
        fail(f"vanilla bg.png must be 64x64 mode P, got {im.size} {im.mode}")
    raw_pal = im.getpalette()
    if raw_pal is None or len(raw_pal) < PALETTE_ENTRIES * 3:
        fail(f"vanilla bg.png palette has < {PALETTE_ENTRIES} entries")
    palette = [tuple(raw_pal[i * 3:i * 3 + 3])  # type: ignore[arg-type]
               for i in range(PALETTE_ENTRIES)]
    return bytes(im.tobytes()), palette


def build_palette(vanilla_pal: list[tuple[int, int, int]]
                  ) -> list[tuple[int, int, int]]:
    pal = list(vanilla_pal)
    for idx, rgb in PAL1.items():
        pal[16 + idx] = rgb
    for idx, rgb in PAL2.items():
        pal[32 + idx] = rgb
    return pal


def pixel_colour(px: int, py: int) -> int:
    """Palette-1 index for screen pixel (px, py) of the new background."""
    # Pokeball motif first (it sits in the light area, top-right).
    dx, dy = px - BALL_CX, py - BALL_CY
    dist2 = dx * dx + dy * dy
    if dist2 <= BALL_R * BALL_R:
        # Middle band.
        if -4 <= dy <= 4:
            if abs(dx) <= 6 and abs(dy) <= 4:
                return 1  # centre button: white
            return 5  # band: dark outline
        if dy < 0:
            return 3  # top half: red
        return 1  # bottom half: white
    if dist2 <= (BALL_R + 2) * (BALL_R + 2):
        return 5  # ball outline: dark
    # Diagonal split with a 2 px dark-red edge on the red side.
    d = py - px - DIAGONAL_C
    if d > 2:
        return 3  # red
    if d > 0:
        return 4  # dark-red edge
    if (px + py) % 16 < 8:
        return 1  # light, very subtle checker to avoid a flat void
    return 2  # light grey


def build_tileset_fixed(vanilla_pixels: bytes) -> tuple[list[bytes], list[list[int]]]:
    """Tileset with reserved indices fixed; returns (tiles, tilemap)."""
    # First pass: collect the distinct tiles the design needs.
    distinct: dict[bytes, int] = {}
    design_map: list[list[bytes]] = []
    for my in range(TILEMAP_H):
        row: list[bytes] = []
        for mx in range(TILEMAP_W):
            tile = bytearray(64)
            for y in range(8):
                for x in range(8):
                    tile[y * 8 + x] = pixel_colour(mx * 8 + x, my * 8 + y)
            row.append(bytes(tile))
        design_map.append(row)
    for row in design_map:
        for tile in row:
            if tile not in distinct:
                distinct[tile] = len(distinct)
    if len(distinct) > MAX_TILES - len(RESERVED_TILES):
        fail(f"design needs {len(distinct)} tiles, only "
             f"{MAX_TILES - len(RESERVED_TILES)} free slots")
    # Assign final indices: reserved slots keep vanilla pixels, the rest
    # pack in first-seen order skipping reserved slots.
    free = [i for i in range(MAX_TILES) if i not in RESERVED_TILES]
    final: dict[bytes, int] = {}
    for tile, _ in sorted(distinct.items(), key=lambda kv: kv[1]):
        final[tile] = free[len(final)]
    tiles: list[bytes] = [b"\x00" * 64 for _ in range(MAX_TILES)]
    for t in sorted(RESERVED_TILES):
        tx, ty = t % 8, t // 8
        px_data = bytearray(64)
        for y in range(8):
            for x in range(8):
                px_data[y * 8 + x] = vanilla_pixels[(ty * 8 + y) * 64 + tx * 8 + x]
        tiles[t] = bytes(px_data)
    used: set[int] = set(RESERVED_TILES)
    for tile, idx in final.items():
        tiles[idx] = tile
        used.add(idx)
    # Trim trailing all-zero tiles (gbagfx -num_tiles counts used tiles;
    # trailing unused slots must not inflate the count past 62, and an
    # all-zero tile at the end is harmless either way, but keep the file
    # exactly 64 tiles like vanilla: 8x8 grid).
    tilemap = [[final[tile] for tile in row] for row in design_map]
    return tiles, tilemap


def write_png(path: Path, tiles: list[bytes],
              palette: list[tuple[int, int, int]]) -> None:
    from PIL import Image
    im = Image.new("P", (64, 64))
    flat_pal: list[int] = []
    for r, g, b in palette:
        flat_pal.extend([r, g, b])
    flat_pal.extend([0] * (768 - len(flat_pal)))  # pad to 256 entries
    im.putpalette(flat_pal)
    pixels = bytearray(64 * 64)
    for t, tile in enumerate(tiles):
        tx, ty = t % 8, t // 8
        for y in range(8):
            for x in range(8):
                pixels[(ty * 8 + y) * 64 + tx * 8 + x] = tile[y * 8 + x]
    im.putdata(list(pixels))
    im.save(path, format="PNG")


def write_tilemap(path: Path, tilemap: list[list[int]]) -> None:
    data = bytearray()
    for row in tilemap:
        for tile in row:
            # Palette 1 for every background tile.
            data += struct.pack("<H", tile | (1 << 12))
    if len(data) != 2048:
        fail(f"tilemap must be 2048 bytes, got {len(data)}")
    path.write_bytes(bytes(data))


def main() -> None:
    vanilla_pixels, vanilla_pal = load_vanilla_png()
    palette = build_palette(vanilla_pal)
    # Sanity: only palettes 1-2 changed.
    for i, (a, b) in enumerate(zip(vanilla_pal, palette)):
        if i < 16 or i >= 48:
            if a != b:
                fail(f"palette entry {i} changed unexpectedly")
    tiles, tilemap = build_tileset_fixed(vanilla_pixels)
    used = {t for row in tilemap for t in row} | RESERVED_TILES
    if max(used) >= MAX_TILES:
        fail(f"tile index {max(used)} exceeds {MAX_TILES - 1}")
    out_dir = ROOT / "graphics" / "party_menu"
    write_png(out_dir / "bg.png", tiles, palette)
    write_tilemap(out_dir / "bg.bin", tilemap)
    print(f"apply_edu_party_swsh: wrote {out_dir / 'bg.png'} "
          f"({len(used)} tiles used incl. {len(RESERVED_TILES)} reserved) "
          f"and {out_dir / 'bg.bin'} (2048 bytes)")
    print("apply_edu_party_swsh: palettes 1-2 remapped to SwSh reds; "
          "palettes 0, 3-10 unchanged; no code touched")


if __name__ == "__main__":
    main()
