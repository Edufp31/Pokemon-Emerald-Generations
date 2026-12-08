#!/usr/bin/env python3
"""Convert the Pokemon Emerald: Generations v0.6 title + menu art to GBA assets.

Inputs (workspace/pokemon-emerald-generations/title-v06/):
  title_screen_gba_240x160.png            240x160, 256 colours (title scene)
  menu/menu_principal_fundo_gba_240x160.png  240x160, 256 colours (menu scene)
  logo.png, press-start.png                RGBA logo / PRESS START art
  rayquaza-olho-aberto.png, rayquaza-olho-fechado.png   RGBA Rayquaza (blink frames)
  menu/rayquaza_perto_transparente.png, menu/rayquaza_cara_na_tela.png
  menu/treecko_posicao_luta_transparente.png

Outputs (title-v06/assets/, raw + LZ77-compressed with the project's own
gbagfx, same filenames/layout as the v0.3 converter in
title-fix-256color/convert_bg_8bpp.py):
  edu_v06_title_bg.{4bpp.lz,bin.lz,gbapal}  title BG, 8bpp
  edu_v06_menu_bg.{4bpp.lz,bin.lz,gbapal}   menu BG, 8bpp
  edu_v06_rayquaza_fly.{4bpp.lz,gbapal}     Rayquaza fly frames, 2x 64x64, 4bpp
  edu_v06_treecko.{4bpp.lz,gbapal}          Treecko battle-pose sprite, 64x64, 4bpp
  edu_v06_press_start.{4bpp.lz,gbapal}      PRESS START sprite, 2x 64x16, 4bpp
  edu_v06_rayquaza_aberto/fechado.{4bpp.lz,gbapal}
                                            blink frames, 64x32, reference only
  edu_v06_logo.{4bpp.lz,gbapal}             logo, reference only (NOT installed)
  assets_report.json / assets_report.txt   tile counts, colour counts, sizes, SHAs

Method (backgrounds): same as the v0.3 256-colour converter -- colours are
reduced to GBA 15-bit (BGR555) space, median-cut quantized to 256 colours
with NO dithering (dithering explodes the unique-tile count), palette
entry 0 is the most frequent colour, the image is split into 8x8 tiles
and deduplicated by exact match, tilemap entries are plain tile indices.

Title background surgery (before conversion): the v0.6 title art is a
finished composite with PRESS START baked in. It is painted over so
the animated PRESS START sprite can own it:
  * PRESS START text (x 86-168, y 145-158) is removed with one smooth
    horizontal gradient from the median colour of the left edge column
    to the median colour of the right edge column (the cliff/sea
    boundary runs horizontally there).
Rayquaza's eye is NOT painted over and no eye sprite is installed:
the baked eye is a ~3-5 px slit that cannot be isolated reliably, and
the aberto/fechado frames are different art whose eye region (head
stripe + scales + mouth) does not isolate to a clean sprite. The
blink is PENDING; see docs/PREPARE_TITLE_ANIM.md.
The logo, Rayquaza and Treecko stay baked into the background: the
separate logo.png is a tall stacked layout (1200x748) that cannot land
on this 240x160 scene without covering Rayquaza, and the separate
Rayquaza/Treecko layers are different art from the composite, so they
cannot overlay 1:1. See docs/PREPARE_TITLE_ANIM.md.

Menu background palette reservation: the main-menu windows need BG
palette 2 (indices 32-47, frame) and BG palette 15 (indices 240-255,
text/panels), which the menu code loads AFTER the scenery palette. The
menu art is therefore quantized to 224 colours placed only in indices
0-31 and 48-239; the reserved ranges are written as black and are
overwritten at runtime, exactly like the v1.2 ChatGPT menu pack.

GBA limits checked here:
  * title BG: tile data must end before the tilemap at screenbase 31
    (0xF800 = 992 tiles at 8bpp). The 512-tile figure is the 4bpp
    charblock capacity that bit the v0.2 background; the v0.3 8bpp
    background already spans charblocks 0-2 (596 tiles) on this screen.
  * menu BG: BG0 windows live at charbase 2 (0x8000), so the BG2
    scenery at charbase 0 must stay below 0x8000 = 512 tiles at 8bpp.
    Flip-dedup is used for the tilemap if the exact count exceeds it.
  * OBJ sprites: 4bpp, 16 colours per sprite palette including the
    transparent index 0 (15 opaque colours max).
"""

from __future__ import annotations

import hashlib
import json
import struct
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

TITLE_V06 = Path(__file__).resolve().parent.parent
OUT = TITLE_V06 / "assets"
GBAGFX = Path("/tmp/gbagfx-build/gbagfx")
# Fallback: build gbagfx from the pristine upstream tree if /tmp copy is gone.
UPSTREAM_TOOLS = Path.home() / "workspace" / "pokemon-emerald-generations" / \
    "title-fix-256color" / "build-test" / "upstream" / "tools" / "gbagfx"


def to_15bit(rgb: np.ndarray) -> np.ndarray:
    return rgb.astype(np.uint16) >> 3


def from_15bit(c5: np.ndarray) -> np.ndarray:
    return (c5.astype(np.uint16) * 255 // 31).astype(np.uint8)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def gbagfx_compress(raw: Path, out: Path) -> None:
    """Compress a raw asset with the project's own gbagfx (LZ77 .lz)."""
    if not GBAGFX.is_file():
        src = UPSTREAM_TOOLS
        build = Path("/tmp/gbagfx-build")
        build.mkdir(parents=True, exist_ok=True)
        subprocess.run(["cp", "-r", str(src), str(build)], check=True)
        subprocess.run(["make", "-j4"], cwd=str(build / "gbagfx"),
                       check=True, capture_output=True)
    subprocess.run([str(GBAGFX), str(raw), str(out)],
                   check=True, capture_output=True)
    raw.unlink()


def quantize_rgb(rgb: np.ndarray, n_colors: int):
    """Median-cut quantize an RGB image to n_colors (no dither).

    Returns (indices HxW uint8, palette (n,3) uint8). Palette entry 0 is
    the most frequent colour.
    """
    h, w, _ = rgb.shape
    stepped = from_15bit(to_15bit(rgb))
    q = Image.fromarray(stepped, mode="RGB").quantize(
        colors=n_colors, method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE)
    idx = np.asarray(q, dtype=np.uint8)
    # getpalette() may return fewer than 256 entries when the quantizer
    # produced fewer colours than requested: pad to 256 rows.
    raw = np.asarray(q.getpalette(), dtype=np.uint8).reshape(-1, 3)
    pal_full = np.zeros((256, 3), dtype=np.uint8)
    pal_full[:len(raw)] = raw
    used_idx = sorted(set(idx.flatten().tolist()))
    counts = Counter(idx.flatten().tolist())
    most_common = counts.most_common(1)[0][0]
    order = [most_common] + [i for i in used_idx if i != most_common]
    remap = np.zeros(256, dtype=np.uint8)
    for new_i, old_i in enumerate(order):
        remap[old_i] = new_i
    idx = remap[idx]
    pal = np.zeros((256, 3), dtype=np.uint8)
    pal[:len(order)] = pal_full[order]
    return idx, pal[:n_colors]


def pal_to_gbapal(pal_rgb: np.ndarray, n: int = 256) -> bytes:
    """(n,3) RGB8 -> GBA BGR555 LE u16 array of n entries (zero-padded)."""
    pal5 = (pal_rgb.astype(np.uint16) >> 3)
    u16 = ((pal5[:, 2] & 31) | ((pal5[:, 1] & 31) << 5)
           | ((pal5[:, 0] & 31) << 10)).astype("<u2")
    full = np.zeros(n, dtype="<u2")
    full[:len(u16)] = u16
    return full.astype("<u2").tobytes()


def tile_dedup(idx: np.ndarray, use_flips: bool):
    """Split an indexed image into 8x8 tiles, deduplicate.

    Returns (tile_list, tilemap 32x32 u16). With use_flips, a tile that
    matches an already-stored tile under h/v flip shares its entry and
    the tilemap carries the flip bits (0x0400 = h-flip, 0x0800 = v-flip,
    GBA text-mode format). flip_seen maps RENDERED tile bytes to the
    (index, flip bits) entry that renders them.
    """
    tiles: dict[bytes, int] = {}
    tile_list: list[np.ndarray] = []
    tilemap = np.zeros((32, 32), dtype="<u2")
    flip_seen: dict[bytes, tuple[int, int]] = {}
    for ty in range(20):
        for tx in range(30):
            tile = idx[ty * 8:(ty + 1) * 8, tx * 8:(tx + 1) * 8]
            key = tile.tobytes()
            if not use_flips:
                if key not in tiles:
                    tiles[key] = len(tile_list)
                    tile_list.append(tile.copy())
                tilemap[ty, tx] = tiles[key]
            else:
                hit = flip_seen.get(key)
                if hit is None:
                    n = len(tile_list)
                    tile_list.append(tile.copy())
                    flip_seen[key] = (n, 0)
                    flip_seen[np.fliplr(tile).tobytes()] = (n, 0x0400)
                    flip_seen[np.flipud(tile).tobytes()] = (n, 0x0800)
                    flip_seen[np.flip(tile).tobytes()] = (n, 0x0C00)
                    tilemap[ty, tx] = n
                else:
                    tilemap[ty, tx] = hit[0] | hit[1]
    return tile_list, tilemap


def convert_background(name: str, src_png: Path, reserved: set[int],
                       max_tiles: int, report: dict,
                       flatten_tile_rows: tuple[int, ...] = ()) -> None:
    """Convert a 240x160 PNG to 8bpp GBA background assets.

    flatten_tile_rows: tile rows (0-19) whose columns 2-27 are replaced
    by a flat tile of the row's margin-average colour. Used for the menu
    background: those rectangles sit behind the opaque BG0 menu windows
    (save info / menu items, MENU_LEFT 2, MENU_WIDTH 26), so their art
    is never visible once the menu text is drawn -- flattening them is
    what brings the photographic menu art under the 512-tile ceiling
    imposed by the BG0 windows at charbase 2 (0x8000). The flat colour
    is the row's own margin average, so the bands still read as sky/sea
    during the fly intro, when the windows are not drawn yet.
    """
    im = Image.open(src_png).convert("RGB")
    assert im.size == (240, 160), f"{name}: expected 240x160, got {im.size}"
    rgb = np.asarray(im)
    distinct = len(np.unique(rgb.reshape(-1, 3), axis=0))
    print(f"[{name}] source distinct colours: {distinct}")

    allowed = [i for i in range(256) if i not in reserved]
    n_colors = len(allowed)
    idx, pal = quantize_rgb(rgb, n_colors)
    used = sorted(set(idx.flatten().tolist()))
    print(f"[{name}] quantized palette entries used: {len(used)} of {n_colors}")

    # Remap palette indices into the allowed slots (index 0 stays 0:
    # quantize_rgb already puts the most frequent colour at index 0 and
    # 0 is never in `reserved`). The remap is injective, so the tile
    # count is unaffected by it.
    lut = np.zeros(256, dtype=np.uint8)
    for old in range(n_colors):
        lut[old] = allowed[old]
    idx = lut[idx]
    pal_full = np.zeros((256, 3), dtype=np.uint8)
    for old in range(n_colors):
        pal_full[allowed[old]] = pal[old]

    # Flatten the window-covered tile rows (menu only): each flattened
    # tile row becomes one flat tile per row, coloured with the row's
    # margin average (the visible cols 0-1 and 28-29 of that row).
    flattened_rows = []
    if flatten_tile_rows:
        pal5 = pal_full.astype(np.int32)
        for tr in flatten_tile_rows:
            margin = np.concatenate([
                idx[tr * 8:(tr + 1) * 8, 0:16, ],
                idx[tr * 8:(tr + 1) * 8, 224:240, ]])
            avg = pal5[margin.reshape(-1)].mean(axis=0)
            # Nearest colour among the ALLOWED palette slots only: the
            # reserved ranges (32-47, 240-255) are overwritten by the
            # window palettes at runtime and must never be referenced.
            dists = ((pal5 - avg) ** 2).sum(axis=1).astype(np.int64)
            dists[[i for i in range(256) if i in reserved]] = 1 << 62
            best = int(np.argmin(dists))
            idx[tr * 8:(tr + 1) * 8, 16:224] = best
            flattened_rows.append((tr, best))
        print(f"[{name}] flattened tile rows {sorted(flatten_tile_rows)} "
              f"-> palette indices {[b for _, b in flattened_rows]}")

    # Exact dedup first.
    tiles, tilemap = tile_dedup(idx, use_flips=False)
    exact_count = len(tiles)
    print(f"[{name}] unique tiles (exact dedup): {exact_count}")
    flips = False
    if len(tiles) > max_tiles:
        tiles, tilemap = tile_dedup(idx, use_flips=True)
        flips = True
        print(f"[{name}] unique tiles (flip dedup): {len(tiles)}")
    assert len(tiles) <= max_tiles, \
        f"{name}: {len(tiles)} tiles exceeds {max_tiles}-tile ceiling"
    assert int(tilemap.max() & 0x3FF) == len(tiles) - 1

    tile_data = b"".join(t.astype(np.uint8).tobytes() for t in tiles)

    OUT.mkdir(parents=True, exist_ok=True)
    raw_gfx = OUT / f"{name}.8bpp"
    raw_map = OUT / f"{name}.bin"
    raw_pal = OUT / f"{name}.gbapal"
    raw_gfx.write_bytes(tile_data)
    raw_map.write_bytes(tilemap.astype("<u2").tobytes())
    raw_pal.write_bytes(pal_to_gbapal(pal_full))
    gbagfx_compress(raw_gfx, OUT / f"{name}.4bpp.lz")
    gbagfx_compress(raw_map, OUT / f"{name}.bin.lz")

    # Render back for visual verification.
    pal_rgb8 = from_15bit(to_15bit(pal_full))
    px = np.zeros((160, 240, 3), dtype=np.uint8)
    for ty in range(20):
        for tx in range(30):
            tile = tiles[int(tilemap[ty, tx] & 0x3FF)]
            # Undo the tilemap flip bits for the render.
            bits = int(tilemap[ty, tx]) & 0x0C00
            if bits & 0x0400:
                tile = np.fliplr(tile)
            if bits & 0x0800:
                tile = np.flipud(tile)
            px[ty * 8:(ty + 1) * 8, tx * 8:(tx + 1) * 8] = pal_rgb8[tile]
    Image.fromarray(px).save(OUT / f"{name}.png")

    report[name] = {
        "source": src_png.name,
        "source_distinct_colours": distinct,
        "palette_entries_used": len(used),
        "palette_reserved_indices": sorted(reserved),
        "tiles_exact": exact_count,
        "tiles": len(tiles),
        "flattened_tile_rows": sorted(flatten_tile_rows),
        "flattened_row_palette_indices": [b for _, b in flattened_rows],
        "tile_bytes": len(tile_data),
        "tilemap_bytes": 2048,
        "flip_dedup": flips,
        "charblocks_spanned": (len(tile_data) - 1) // 16384 + 1,
        "vram_range": f"0x0000-0x{len(tile_data):04X}",
        "files": {
            f"{name}.4bpp.lz": (OUT / f"{name}.4bpp.lz").stat().st_size,
            f"{name}.bin.lz": (OUT / f"{name}.bin.lz").stat().st_size,
            f"{name}.gbapal": 512,
        },
    }
    print(f"[{name}] tiles={len(tiles)} bytes={len(tile_data)} "
          f"VRAM 0x0000-0x{len(tile_data):04X} flips={flips}")


def paint_over_title_extras(rgb: np.ndarray) -> np.ndarray:
    """Remove the baked PRESS START text from the title background.

    PRESS START strip (x 86-168, y 145-158): one smooth horizontal
    gradient from the median colour of the left edge column to the
    median colour of the right edge column, the same for every row.
    Returns a new array; the caller renders it to check the result.
    """
    out = rgb.copy().astype(np.int32)
    # PRESS START strip: one smooth horizontal gradient from the median
    # colour of the left edge column to the median colour of the right
    # edge column, the same for every row. (Per-row interpolation
    # banded horizontally; vertical extension striped vertically. The
    # strip sits on the cliff/sea boundary, which runs horizontally.)
    left = np.median(rgb[145:159, 85, :].astype(np.int32), axis=0)
    right = np.median(rgb[145:159, 169, :].astype(np.int32), axis=0)
    for x in range(86, 169):
        f = (x - 86) / 82.0
        out[145:159, x, :] = (left * (1 - f) + right * f).astype(np.int32)
    # Eye: NOT painted over. The baked eye is a ~3-5 px yellow slit
    # (around x 181-184, y 46-47) that cannot be isolated reliably
    # from the composite, and the separate aberto/fechado frames are
    # different art whose eye region (head stripe + scales + mouth)
    # does not isolate to a clean 16x16 sprite. The Rayquaza blink is
    # therefore PENDING (see docs/PREPARE_TITLE_ANIM.md); the baked
    # eye stays as-is and no eye sprite is installed.
    return out.astype(np.uint8)


def sprite_4bpp(rgba: np.ndarray) -> tuple[bytes, np.ndarray]:
    """RGBA (H,W,4) with alpha 0/255 -> (raw 4bpp bytes, palette (16,3)).

    Tiles are emitted row-major, 8x8, 4bpp (low nibble = left pixel).
    Palette index 0 is transparent; indices 1..15 are the quantized
    opaque colours (<=15).
    """
    h, w, _ = rgba.shape
    assert h % 8 == 0 and w % 8 == 0, f"sprite size {w}x{h} not 8-aligned"
    alpha = rgba[:, :, 3]
    rgb = rgba[:, :, :3]
    opaque = alpha > 127
    assert opaque.any(), "sprite is fully transparent"
    # Quantize only the opaque pixels.
    px = rgb[opaque].reshape(-1, 3)
    distinct = len(np.unique(px, axis=0))
    if distinct <= 15:
        cols = np.unique(px, axis=0)
        # Order by frequency so the most common is index 1.
        counts = Counter(map(tuple, px.tolist()))
        cols = np.array(sorted(cols.tolist(),
                               key=lambda c: -counts[tuple(c)]), dtype=np.uint8)
        pal_idx = {tuple(c): i + 1 for i, c in enumerate(cols)}
        idx = np.zeros((h, w), dtype=np.uint8)
        for y in range(h):
            for x in range(w):
                if opaque[y, x]:
                    idx[y, x] = pal_idx[tuple(rgb[y, x])]
        pal = np.zeros((16, 3), dtype=np.uint8)
        pal[1:1 + len(cols)] = cols
        n_used = len(cols)
    else:
        stepped = from_15bit(to_15bit(rgb))
        q = Image.fromarray(stepped, mode="RGB").quantize(
            colors=15, method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE)
        qidx = np.asarray(q, dtype=np.uint8)
        qpal = np.asarray(q.getpalette(), dtype=np.uint8).reshape(-1, 3)[:15]
        counts = Counter(qidx[opaque].flatten().tolist())
        order = sorted(range(15), key=lambda i: -counts.get(i, 0))
        remap = np.zeros(256, dtype=np.uint8)
        for new_i, old_i in enumerate(order):
            remap[old_i] = new_i + 1
        idx = np.where(opaque, remap[qidx], 0).astype(np.uint8)
        pal = np.zeros((16, 3), dtype=np.uint8)
        pal[1:] = qpal[order]
        n_used = 15
    # Emit tiles row-major.
    out = bytearray()
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            tile = idx[ty:ty + 8, tx:tx + 8]
            for y in range(8):
                for x in range(0, 8, 2):
                    out.append(int(tile[y, x]) | (int(tile[y, x + 1]) << 4))
    return bytes(out), pal, n_used, distinct


def convert_sprite(name: str, rgba: np.ndarray, report: dict,
                   install: bool) -> None:
    """Convert one RGBA sprite image to .4bpp.lz + .gbapal, with a render."""
    raw, pal, n_used, distinct = sprite_4bpp(rgba)
    h, w, _ = rgba.shape
    n_tiles = (w // 8) * (h // 8)
    assert len(raw) == n_tiles * 32
    raw_path = OUT / f"{name}.4bpp"
    raw_path.write_bytes(raw)
    (OUT / f"{name}.gbapal").write_bytes(pal_to_gbapal(pal, 16))
    gbagfx_compress(raw_path, OUT / f"{name}.4bpp.lz")
    # Render the quantized sprite over magenta for visual check.
    idx_img = np.zeros((h, w), dtype=np.uint8)
    # Re-derive indices from the raw bytes for the render.
    pos = 0
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            for y in range(8):
                for x in range(0, 8, 2):
                    b = raw[pos]; pos += 1
                    idx_img[ty + y, tx + x] = b & 0xF
                    idx_img[ty + y, tx + x + 1] = (b >> 4) & 0xF
    pal8 = from_15bit(to_15bit(pal))
    render = pal8[idx_img]
    mask = idx_img == 0
    render[mask] = [255, 0, 255]
    Image.fromarray(render).save(OUT / f"{name}.png")
    report[name] = {
        "size_px": f"{w}x{h}",
        "tiles": n_tiles,
        "tile_bytes": len(raw),
        "source_distinct_opaque_colours": distinct,
        "palette_opaque_colours_used": n_used,
        "installed_in_rom": install,
        "files": {
            f"{name}.4bpp.lz": (OUT / f"{name}.4bpp.lz").stat().st_size,
            f"{name}.gbapal": 32,
        },
    }
    print(f"[{name}] {w}x{h} tiles={n_tiles} bytes={len(raw)} "
          f"colours: source={distinct} used={n_used}/15 installed={install}")


def crop_alpha(im: Image.Image, pad: int = 0) -> Image.Image:
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.where(a > 10)
    x0, x1 = max(0, xs.min() - pad), min(im.width, xs.max() + 1 + pad)
    y0, y1 = max(0, ys.min() - pad), min(im.height, ys.max() + 1 + pad)
    return im.crop((x0, y0, x1, y1))


def scale_to(im: Image.Image, w: int, h: int) -> Image.Image:
    return im.resize((w, h), Image.LANCZOS)


def main() -> None:
    report: dict = {}
    OUT.mkdir(parents=True, exist_ok=True)

    # ---- 1. Title background (paint over PRESS START + eye first). ----
    title_rgb = np.asarray(Image.open(
        TITLE_V06 / "title_screen_gba_240x160.png").convert("RGB"))
    painted = paint_over_title_extras(title_rgb)
    Image.fromarray(painted).save(OUT / "edu_v06_title_bg_painted.png")
    painted_path = OUT / "_title_painted_tmp.png"
    Image.fromarray(painted).save(painted_path)
    convert_background("edu_v06_title_bg", painted_path,
                       reserved=set(), max_tiles=992, report=report)
    painted_path.unlink()

    # ---- 2. Menu background (reserve window palettes). ----
    convert_background(
        "edu_v06_menu_bg",
        TITLE_V06 / "menu" / "menu_principal_fundo_gba_240x160.png",
        reserved=set(range(32, 48)) | set(range(240, 256)),
        max_tiles=512, report=report,
        # Tile rows 4-9, cols 2-27 sit behind the opaque save-info /
        # menu-item windows (WIN2 rows 4-9 with a save; WIN0 rows 4-5
        # and WIN1 rows 8-9 without one). See convert_background doc.
        flatten_tile_rows=(4, 5, 6, 7, 8, 9))

    # ---- 3. Rayquaza blink frames (REFERENCE ONLY, not installed).
    # The aberto/fechado frames are converted to 64x32 4bpp sprites
    # and their colour counts reported, but they are NOT installed:
    # they are different art from the composite (their Rayquaza does
    # not overlay 1:1 on the baked one), and the eye alone does not
    # isolate to a clean sprite at GBA size. The blink is PENDING;
    # see docs/PREPARE_TITLE_ANIM.md.
    for frame_name, fname in (("aberto", "rayquaza-olho-aberto.png"),
                              ("fechado", "rayquaza-olho-fechado.png")):
        rq = crop_alpha(Image.open(TITLE_V06 / fname).convert("RGBA"))
        rq = np.array(scale_to(rq, 64, 32))
        rq[:, :, 3] = np.where(rq[:, :, 3] > 127, 255, 0).astype(np.uint8)
        convert_sprite(f"edu_v06_rayquaza_{frame_name}", rq, report,
                       install=False)

    # ---- 4. Rayquaza fly frames (perto + cara, one sheet, one palette).
    def prep_fly(path: Path) -> np.ndarray:
        im = crop_alpha(Image.open(path).convert("RGBA"))
        return np.array(scale_to(im, 64, 64))
    perto = prep_fly(TITLE_V06 / "menu" / "rayquaza_perto_transparente.png")
    cara = prep_fly(TITLE_V06 / "menu" / "rayquaza_cara_na_tela.png")
    for nm in ("perto", "cara"):
        arr = perto if nm == "perto" else cara
        arr[:, :, 3] = np.where(arr[:, :, 3] > 127, 255, 0).astype(np.uint8)
    # Joint quantize: stack both frames, quantize once, split again.
    joint = np.concatenate([perto, cara], axis=0)  # (128, 64, 4)
    raw, pal, n_used, distinct = sprite_4bpp(joint)
    # sprite_4bpp treats the input as one image; split the raw bytes into
    # two 64-tile halves (frame 0 = rows 0-63, frame 1 = rows 64-127).
    assert len(raw) == 128 * 32
    raw_path = OUT / "edu_v06_rayquaza_fly.4bpp"
    raw_path.write_bytes(raw)
    (OUT / "edu_v06_rayquaza_fly.gbapal").write_bytes(pal_to_gbapal(pal, 16))
    gbagfx_compress(raw_path, OUT / "edu_v06_rayquaza_fly.4bpp.lz")
    report["edu_v06_rayquaza_fly"] = {
        "size_px": "2 frames of 64x64 (longe/perto = frame 0 scaled, cara = frame 1)",
        "tiles": 128,
        "tile_bytes": len(raw),
        "source_distinct_opaque_colours": distinct,
        "palette_opaque_colours_used": n_used,
        "installed_in_rom": True,
        "files": {
            "edu_v06_rayquaza_fly.4bpp.lz":
                (OUT / "edu_v06_rayquaza_fly.4bpp.lz").stat().st_size,
            "edu_v06_rayquaza_fly.gbapal": 32,
        },
    }
    print(f"[edu_v06_rayquaza_fly] 2x 64x64 tiles=128 bytes={len(raw)} "
          f"colours: source={distinct} used={n_used}/15")
    # Render both frames over magenta for visual check.
    pal8 = from_15bit(to_15bit(pal))
    sheet = Image.new("RGB", (128, 64), (255, 0, 255))
    for f in range(2):
        frame = Image.new("RGB", (64, 64), (255, 0, 255))
        fpx = np.array(frame)
        base = f * 64 * 32
        for ty in range(8):
            for tx in range(8):
                t0 = base + (ty * 8 + tx) * 32
                for y in range(8):
                    for x in range(0, 8, 2):
                        b = raw[t0 + y * 4 + x // 2]
                        fpx[ty * 8 + y, tx * 8 + x] = pal8[b & 0xF]
                        fpx[ty * 8 + y, tx * 8 + x + 1] = pal8[(b >> 4) & 0xF]
        sheet.paste(Image.fromarray(fpx), (f * 64, 0))
    sheet.save(OUT / "edu_v06_rayquaza_fly.png")

    # ---- 5. Treecko battle-pose sprite. ----
    treecko = crop_alpha(Image.open(
        TITLE_V06 / "menu" / "treecko_posicao_luta_transparente.png").convert("RGBA"))
    treecko = np.array(scale_to(treecko, 64, 64))
    treecko[:, :, 3] = np.where(treecko[:, :, 3] > 127, 255, 0).astype(np.uint8)
    convert_sprite("edu_v06_treecko", treecko, report, install=True)

    # ---- 6. PRESS START sprite (installed: it replaces the vanilla
    # banner on the v0.6 title; the 14x downscale stays crisp because
    # the source is a flat pixel font, and it matches the v0.6 art).
    ps = crop_alpha(Image.open(TITLE_V06 / "press-start.png").convert("RGBA"))
    # Two 64x16 halves: "PRESS " and "START".
    ps_scaled = scale_to(ps, 128, 16)
    ps_arr = np.array(ps_scaled)
    ps_arr[:, :, 3] = np.where(ps_arr[:, :, 3] > 127, 255, 0).astype(np.uint8)
    convert_sprite("edu_v06_press_start", ps_arr, report, install=True)

    # ---- 7. Logo (reference only): three words, joint-quantized. ----
    logo = crop_alpha(Image.open(TITLE_V06 / "logo.png").convert("RGBA"))
    logo_small = np.array(scale_to(logo, 192, 120))
    logo_small[:, :, 3] = np.where(logo_small[:, :, 3] > 127, 255, 0).astype(np.uint8)
    convert_sprite("edu_v06_logo", logo_small, report, install=False)

    # ---- Report. ----
    for name, info in report.items():
        for fname, size in info.get("files", {}).items():
            info.setdefault("sha256", {})[fname] = sha256(OUT / fname)
    (OUT / "assets_report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    lines = ["EDU TITLE v0.6 ASSET REPORT", "=" * 40]
    for name, info in report.items():
        lines.append(f"\n{name}")
        for k, v in info.items():
            if k != "files":
                lines.append(f"  {k}: {v}")
        for fname, size in info.get("files", {}).items():
            lines.append(f"  file {fname}: {size} bytes "
                         f"sha256={info['sha256'][fname][:16]}...")
    (OUT / "assets_report.txt").write_text("\n".join(lines) + "\n",
                                           encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
