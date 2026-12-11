#!/usr/bin/env python3
r"""Fix Bug 1B (1.7.3) -- the two remaining stripes: menu flat rows in the
fly intro + the dark PRESS START bar on the title screen.

Why (measured, see grafica-18/scratch-bugs-173/VERIFICACAO-FIX-BUG1B-LISTRAS.md)
------------------------------------------------------------------------------
The Bug 1 fix (apply_fix_menu_bg_faixa_173.py) flattened menu tile rows
4, 5, 8, 9 to one colour each -- the row's MARGIN average (cols 0-1 and
28-29). That is the right colour for rows 4-5 (the margins there are sky)
but the WRONG colour for rows 5, 8, 9: their margins are dark vegetation
(palms on the left, cliff on the right), so the flat tiles came out dark
sage/olive while the middle of those rows is sky/sea. The 90-frame fly
intro (Task_EduMenuFlyIntro, main_menu.c) shows the menu background with
NO window drawn and NO scrolling at all (BG2VOFS stays 0 for all 90
frames), so the two flat bands sit at fixed screen positions for the
whole intro -- rows 4-5 at y 32-47, rows 8-9 at y 64-79 -- and read as
two stripes across Rayquaza / Treecko. Measured on Eduardo's mGBA
captures (in-game colours, decoded from the .gbapal, NOT the converter
render -- see the R/B note below):

  * row 4 (y 32-39): (238,213,156) cream -- already the row's centre
    average; blends (edge vs sky above: 36.7, in line with the scene's
    own edges of 47-70). UNCHANGED.
  * row 5 (y 40-47): (213,213,197) grey-green vs cream sky around it
    (edges 48.0 / 59.1) -> centre average (238,222,180), edges 25.6 / 34.2.
  * row 8 (y 64-71): (148,164,139) sage vs cream clouds above
    (edge 116.6, the worst in the whole picture) -> centre average
    (213,213,197), edge 47.5.
  * row 9 (y 72-79): (115,139,82) olive vs orange sea below
    (edge 84.2) -> centre average (189,197,156), edge 50.1; the
    remaining row 9 -> row 10 edge (103.7) is the art's OWN horizon
    (the unflattened art measures 103.5 there).

The title screen's dark strip is a DIFFERENT cause, not a flat menu row:
the title screen shows edu_v06_title_bg, never the menu background, and
the strip (x 86-168, y 145-158) is the paint-over that removed the baked
PRESS START text (paint_over_title_extras): one smooth horizontal
gradient, the same for all 14 rows, i.e. a flat dark band (mean
luminance 97.4, top edge 49.8 against the sea's natural row-to-row
change of ~16). It is replaced by a bilinear inpaint from the four
surrounding edges (top y=144, bottom y=159, left x=85, right x=169),
each pixel snapped to the nearest colour already present in the source
image, so the painted image keeps exactly 256 distinct colours: the
title palette is only permuted, the render is byte-identical outside
the strip, and the strip's edges fall inside the sea's natural
variation (top 19.9, bottom 7.7 vs the natural ~16). PRESS START
readability is unchanged (mean glyph/background luminance difference
68.1 vs 66.6 before; 47% of glyph pixels above contrast ratio 2 vs
52% before).

R/B note: the converter's pal_to_gbapal packs BGR (pal[:,2] in bits
0-4), so the .gbapal -- and the hardware -- show every colour with R
and B swapped relative to the converter's PNG renders and the source
art (blue sky renders as an orange sunset in-game, the yellow logo
renders cyan). The renders in this script are un-swapped before any
colour is measured, and the flat-row target colours below are given in
SOURCE/RENDER space (the space the converter's palette lives in);
their in-game appearance is the R/B swap of those values.

What it does
------------
1. ``title-v06/scripts/convert_title_v06_assets.py``:
   * ``convert_background`` gains ``flat_row_colors``: an explicit
     target colour per flat row (same RGB space as the palette).
     The menu call passes the rows' CENTRE averages (render space):
     row 4 (156,213,238), row 5 (180,222,238), row 8 (197,213,213),
     row 9 (156,197,189). In-game these are (238,213,156),
     (238,222,180), (213,213,197), (189,197,156) -> palette indices
     [56, 22, 27, 61]. The palette itself does not change.
   * ``paint_over_title_extras`` replaces the flat gradient with the
     bilinear inpaint described above (snapped to existing colours).
2. Regenerates ``title-v06/assets/`` with the converter. Measured
   (this script asserts all of it):
   * menu: still 482 tiles / 30848 bytes / VRAM 0x0000-0x7880, no flip
     dedup; ``.gbapal`` byte-identical to before (SHA 825913bd...);
     ``.bin.lz`` byte-identical to before (SHA cb132d93...) -- only the
     three flat tiles' pixel data change in ``.4bpp.lz``.
   * title: still 598 tiles / 38272 bytes / VRAM 0x0000-0x9580;
     ``.bin.lz`` byte-identical to before (SHA f30dbe16...) -- only
     tile data (``.4bpp.lz``) and the palette permutation (``.gbapal``)
     change. The render is byte-identical outside the strip.
   * every OTHER asset the converter emits is byte-identical.
3. ``title-v06/scripts/apply_edu_title_v06.py`` -- docstrings only
   (no size changes: 38272 and 30848 bytes are unchanged), so a fresh
   chain run also installs the fixed art.
4. Installs the regenerated ``edu_v06_menu_bg.{4bpp.lz,bin.lz,gbapal}``
   into ``graphics/interface/`` and ``edu_v06_title_bg.{4bpp.lz,bin.lz,
   gbapal}`` into ``graphics/title_screen/`` of the repo tree. No
   ``src/`` change: this is an asset-only fix.

Why NOT option (b) (restore the art in rows 4-5/8-9): measured again
with the converter -- unflattened 582 tiles, flatten only (4,5) 532,
only (8,9) 532, all four 482; the 512-tile ceiling needs 70 fewer
tiles, flip dedup saves 0, and even lossy merging of tiles that differ
in <=16 of 64 pixels saves only 34 (548 tiles) while visibly altering
the art. Restoring the art inside 512 tiles is impossible without
destroying it; the 1.9 pixel-art title is the only way to get the real
art back in those rows.

Residual, stated honestly: the flat rows are still flat -- the fix
makes them the colour of the sky/sea that is actually there, so they
read as sky/sea instead of stripes. The row 9 -> row 10 horizon edge
(103.7) stays, because it is the art's own horizon, present in the
unflattened art too (103.5). The intro still lasts 90 frames and any
of A/B/START still skips it.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The Bug 1 fix is already applied (marker ``EDU_FIX_MENU_FAIXA_173``
    in both scripts, converter flattening rows (4, 5, 8, 9), menu 482
    tiles) -- i.e. the tree is in the 1.7.3 post-Bug-1 state.
  * All replacements are computed first; the assets directory is
    backed up before regeneration and restored on failure.

Usage: apply_fix_listras_1b_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors and measure the fixed assets (menu flat
  indices [56, 22, 27, 61], title 598 tiles, strip edges) from a
  patched COPY of the converter in a temp dir; write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: after apply_fix_menu_bg_faixa_173.py (the Bug 1
  fix); it also works on any later 1.7.3 tree that already has it.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

MARKER = "EDU_FIX_LISTRAS_1B_173"
MARKER_BUG1 = "EDU_FIX_MENU_FAIXA_173"
MARKER_TITLE_V06 = "// EDU_TITLE_V06"

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
CONVERTER = PROJECT_ROOT / "title-v06" / "scripts" / "convert_title_v06_assets.py"
APPLY_TITLE = PROJECT_ROOT / "title-v06" / "scripts" / "apply_edu_title_v06.py"
ASSETS_DIR = PROJECT_ROOT / "title-v06" / "assets"
MENU_SRC_PNG = (PROJECT_ROOT / "title-v06" / "menu"
                / "menu_principal_fundo_gba_240x160.png")
TITLE_SRC_PNG = (PROJECT_ROOT / "title-v06"
                 / "title_screen_gba_240x160.png")

# Flat-row target colours, RENDER space (= source-PNG space, the space
# the converter palette lives in). In-game (R/B swapped, as the
# hardware shows them) they are: row 4 (238,213,156), row 5
# (238,222,180), row 8 (213,213,197), row 9 (189,197,156) -- the rows'
# centre averages (cols 2-27 of the source art), measured in the
# diagnosis. Nearest allowed palette indices: [56, 22, 27, 61].
FLAT_ROW_COLORS = {4: (156, 213, 238), 5: (180, 222, 238),
                   8: (197, 213, 213), 9: (156, 197, 189)}
FLAT_ROW_INDICES = [56, 22, 27, 61]
# In-game (hardware) colours of the four flat rows after the fix.
FLAT_ROW_INGAME = {4: (238, 213, 156), 5: (238, 222, 180),
                   8: (213, 213, 197), 9: (189, 197, 156)}
MENU_TILES = 482
MENU_RAW_BYTES = 482 * 64  # 30848
MENU_VRAM_RANGE = "0x0000-0x7880"
MENU_GBAPAL_SHA256 = ("825913bd60442f36386e160734e124ae4038546c8951f9d9d2ac"
                      "fc6b977c1201")  # menu palette must not change
MENU_BINLZ_SHA256 = ("cb132d93102529fd33f84432dbf61aa1635bbd0cac8c5e8caad6"
                     "760c5941f619")  # menu tilemap must not change
TITLE_TILES = 598
TITLE_RAW_BYTES = 598 * 64  # 38272
TITLE_VRAM_RANGE = "0x0000-0x9580"
TITLE_BINLZ_SHA256 = ("f30dbe16f3de1de6fac68bf800a38b548d8ecb7d8ca7f0187c"
                      "a25a928f07b9eb")  # title tilemap must not change

MENU_FILES = ("edu_v06_menu_bg.4bpp.lz", "edu_v06_menu_bg.bin.lz",
              "edu_v06_menu_bg.gbapal")
TITLE_FILES = ("edu_v06_title_bg.4bpp.lz", "edu_v06_title_bg.bin.lz",
               "edu_v06_title_bg.gbapal")

# --- exact anchors ---------------------------------------------------

CONVERTER_SIG_OLD = (
    "def convert_background(name: str, src_png: Path, reserved: set[int],\n"
    "                       max_tiles: int, report: dict,\n"
    "                       flatten_tile_rows: tuple[int, ...] = ()) -> None:"
)

CONVERTER_SIG_NEW = (
    "def convert_background(name: str, src_png: Path, reserved: set[int],\n"
    "                       max_tiles: int, report: dict,\n"
    "                       flatten_tile_rows: tuple[int, ...] = (),\n"
    "                       flat_row_colors: dict[int, tuple[int, int, int]]"
    " | None = None) -> None:"
)

CONVERTER_FLAT_LOOP_OLD = (
    "            avg = pal5[margin.reshape(-1)].mean(axis=0)\n"
    "            # Nearest colour among the ALLOWED palette slots only: the\n"
    "            # reserved ranges (32-47, 240-255) are overwritten by the\n"
    "            # window palettes at runtime and must never be referenced.\n"
    "            dists = ((pal5 - avg) ** 2).sum(axis=1).astype(np.int64)"
)

CONVERTER_FLAT_LOOP_NEW = (
    "            if flat_row_colors and tr in flat_row_colors:\n"
    "                # [EDU_FIX_LISTRAS_1B_173] Explicit target colour\n"
    "                # (same RGB space as the palette, i.e. the\n"
    "                # source-PNG space): the flat tile takes the\n"
    "                # nearest allowed palette entry to it, NOT the\n"
    "                # row's margin average. Bug 1B (1.7.3): the\n"
    "                # margins of rows 5/8/9 are dark vegetation, so\n"
    "                # the margin average painted a dark stripe across\n"
    "                # the sky/sea of the fly intro; the centre\n"
    "                # average is the sky/sea that is actually there.\n"
    "                avg = np.array(flat_row_colors[tr], dtype=np.int32)\n"
    "            else:\n"
    "                avg = pal5[margin.reshape(-1)].mean(axis=0)\n"
    "            # Nearest colour among the ALLOWED palette slots only: the\n"
    "            # reserved ranges (32-47, 240-255) are overwritten by the\n"
    "            # window palettes at runtime and must never be referenced.\n"
    "            dists = ((pal5 - avg) ** 2).sum(axis=1).astype(np.int64)"
)

CONVERTER_CALL_OLD = (
    "    convert_background(\n"
    '        "edu_v06_menu_bg",\n'
    '        TITLE_V06 / "menu" / "menu_principal_fundo_gba_240x160.png",\n'
    "        reserved=set(range(32, 48)) | set(range(240, 256)),\n"
    "        max_tiles=512, report=report,\n"
    "        # [EDU_FIX_MENU_FAIXA_173] Bug 1 (1.7.3): flatten ONLY tile\n"
    "        # rows 4, 5, 8, 9, cols 2-27 -- the rows covered by a menu\n"
    "        # window in BOTH states (WIN0 rows 4-5 + WIN1 rows 8-9\n"
    "        # without a save; WIN2 rows 4-9 with one). Rows 6-7 MUST\n"
    "        # keep their art: they are exposed below OPCOES in the\n"
    "        # menu without a save and visible during the 90-frame fly\n"
    "        # intro, when no window is drawn yet. Flattening 4-9 (the\n"
    "        # 1.7.2 call) put a 6-stripe band behind Rayquaza / PRESS\n"
    "        # START and below OPCOES. 482 tiles, VRAM 0x0000-0x7880.\n"
    "        flatten_tile_rows=(4, 5, 8, 9))\n"
)

CONVERTER_CALL_NEW = (
    "    convert_background(\n"
    '        "edu_v06_menu_bg",\n'
    '        TITLE_V06 / "menu" / "menu_principal_fundo_gba_240x160.png",\n'
    "        reserved=set(range(32, 48)) | set(range(240, 256)),\n"
    "        max_tiles=512, report=report,\n"
    "        # [EDU_FIX_MENU_FAIXA_173] Bug 1 (1.7.3): flatten ONLY tile\n"
    "        # rows 4, 5, 8, 9, cols 2-27 -- the rows covered by a menu\n"
    "        # window in BOTH states (WIN0 rows 4-5 + WIN1 rows 8-9\n"
    "        # without a save; WIN2 rows 4-9 with one). Rows 6-7 MUST\n"
    "        # keep their art: they are exposed below OPCOES in the\n"
    "        # menu without a save and visible during the 90-frame fly\n"
    "        # intro, when no window is drawn yet. Flattening 4-9 (the\n"
    "        # 1.7.2 call) put a 6-stripe band behind Rayquaza / PRESS\n"
    "        # START and below OPCOES. 482 tiles, VRAM 0x0000-0x7880.\n"
    "        flatten_tile_rows=(4, 5, 8, 9),\n"
    "        # [EDU_FIX_LISTRAS_1B_173] Bug 1B (1.7.3): flat colours\n"
    "        # are the rows' CENTRE averages (render space), not the\n"
    "        # margin averages -- the margins of rows 5/8/9 are dark\n"
    "        # vegetation, and the margin average painted a dark\n"
    "        # stripe across the sky/sea during the 90-frame fly\n"
    "        # intro, when no window is drawn yet. In-game (R/B\n"
    "        # swapped by the .gbapal packing) the rows are cream\n"
    "        # (238,213,156), cream (238,222,180), pale (213,213,197)\n"
    "        # and pale (189,197,156) -> palette indices [56, 22, 27,\n"
    "        # 61]. The palette itself does not change.\n"
    "        flat_row_colors={4: (156, 213, 238), 5: (180, 222, 238),\n"
    "                         8: (197, 213, 213), 9: (156, 197, 189)})\n"
)

CONVERTER_DOC_OLD = (
    "    BUG 1 (1.7.3, EDU_FIX_MENU_FAIXA_173): only rows covered by a\n"
    "    window in EVERY state may be flattened -- rows 4, 5, 8, 9\n"
    "    (WIN0 rows 4-5 + WIN1 rows 8-9 without a save; WIN2 rows 4-9\n"
    "    with one). NEVER flatten rows 6-7: they are exposed below\n"
    "    OPCOES in the menu without a save, and during the 90-frame fly\n"
    "    intro no window is drawn at all, so any flattened row shows\n"
    "    as a stripe behind Rayquaza / PRESS START. Flattening 4-9\n"
    "    (the 1.7.2 call) did exactly that. With rows 4, 5, 8, 9 the\n"
    "    menu art is 482 tiles; unflattened it is 582 and breaks the\n"
    "    ceiling (flip dedup, palette cuts and blurring were all\n"
    "    measured and give no usable saving on this art).\n"
)

CONVERTER_DOC_NEW = (
    "    BUG 1 (1.7.3, EDU_FIX_MENU_FAIXA_173): only rows covered by a\n"
    "    window in EVERY state may be flattened -- rows 4, 5, 8, 9\n"
    "    (WIN0 rows 4-5 + WIN1 rows 8-9 without a save; WIN2 rows 4-9\n"
    "    with one). NEVER flatten rows 6-7: they are exposed below\n"
    "    OPCOES in the menu without a save, and during the 90-frame fly\n"
    "    intro no window is drawn at all, so any flattened row shows\n"
    "    as a stripe behind Rayquaza / PRESS START. Flattening 4-9\n"
    "    (the 1.7.2 call) did exactly that. With rows 4, 5, 8, 9 the\n"
    "    menu art is 482 tiles; unflattened it is 582 and breaks the\n"
    "    ceiling (flip dedup, palette cuts and blurring were all\n"
    "    measured and give no usable saving on this art).\n"
    "    BUG 1B (1.7.3, EDU_FIX_LISTRAS_1B_173): the flat colour must\n"
    "    be the row's CENTRE average (flat_row_colors), not the margin\n"
    "    average -- the margins of rows 5/8/9 are dark vegetation, so\n"
    "    the margin average painted a dark sage/olive stripe across\n"
    "    the sky/sea during the 90-frame fly intro. With the centre\n"
    "    averages the flat edges fall to 25-50, in line with the\n"
    "    scene's own edges; only the row 9 -> row 10 horizon stays\n"
    "    (103.7), and that is the art's own horizon (103.5\n"
    "    unflattened). Restoring the art is impossible inside the\n"
    "    512-tile ceiling (unflattened 582; flatten only (4,5) or\n"
    "    only (8,9) 532; lossy merging at <=16/64 differing pixels\n"
    "    saves only 34 tiles) -- the 1.9 pixel-art title is the only\n"
    "    way to get the real art back in those rows.\n"
)

PAINT_DOC_OLD = (
    '    """Remove the baked PRESS START text from the title background.\n'
    "\n"
    "    PRESS START strip (x 86-168, y 145-158): one smooth horizontal\n"
    "    gradient from the median colour of the left edge column to the\n"
    "    median colour of the right edge column, the same for every row.\n"
    "    Returns a new array; the caller renders it to check the result.\n"
    '    """\n'
)

PAINT_DOC_NEW = (
    '    """Remove the baked PRESS START text from the title background.\n'
    "\n"
    "    PRESS START strip (x 86-168, y 145-158): a bilinear inpaint\n"
    "    from the four surrounding edges (top y=144, bottom y=159,\n"
    "    left x=85, right x=169), each pixel snapped to the nearest\n"
    "    colour already present in the source image, so the painted\n"
    "    image keeps exactly 256 distinct colours and the palette is\n"
    "    only permuted -- the render is byte-identical outside the\n"
    "    strip. [EDU_FIX_LISTRAS_1B_173] Bug 1B (1.7.3): the previous\n"
    "    flat horizontal gradient (the same for all 14 rows) read as\n"
    "    a dark stripe on the title screen (mean luminance 97.4,\n"
    "    top edge 49.8 vs the sea's natural row-to-row change of\n"
    "    ~16); the inpaint follows the sea's own darkening and its\n"
    "    edges fall inside the natural variation (top 19.9, bottom\n"
    "    7.7). PRESS START readability is unchanged (the glyphs keep\n"
    "    their dark outline over the sea).\n"
    "    Returns a new array; the caller renders it to check the result.\n"
    '    """\n'
)

PAINT_BODY_OLD = (
    "    # PRESS START strip: one smooth horizontal gradient from the median\n"
    "    # colour of the left edge column to the median colour of the right\n"
    "    # edge column, the same for every row. (Per-row interpolation\n"
    "    # banded horizontally; vertical extension striped vertically. The\n"
    "    # strip sits on the cliff/sea boundary, which runs horizontally.)\n"
    "    left = np.median(rgb[145:159, 85, :].astype(np.int32), axis=0)\n"
    "    right = np.median(rgb[145:159, 169, :].astype(np.int32), axis=0)\n"
    "    for x in range(86, 169):\n"
    "        f = (x - 86) / 82.0\n"
    "        out[145:159, x, :] = (left * (1 - f) + right * f).astype(np.int32)\n"
)

PAINT_BODY_NEW = (
    "    # PRESS START strip: bilinear inpaint from the four surrounding\n"
    "    # edges (top y=144, bottom y=159, left x=85, right x=169).\n"
    "    # Each pixel is snapped to the nearest colour already present\n"
    "    # in the source image, so the painted image keeps exactly 256\n"
    "    # distinct colours and the title palette is only permuted:\n"
    "    # the render outside the strip is byte-identical. (A plain\n"
    "    # bilinear inpaint adds ~1000 new colours and re-quantizes\n"
    "    # the whole palette -- 909 pixels change outside the strip.\n"
    "    # A vertical extension of row 144 stripes vertically and\n"
    "    # moves the seam to the bottom edge, 52.9.)\n"
    "    uniq = np.unique(rgb.reshape(-1, 3), axis=0).astype(np.float64)\n"
    "    for y in range(145, 159):\n"
    "        fy = (y - 144) / 15.0\n"
    "        for x in range(86, 169):\n"
    "            fx = (x - 85) / 84.0\n"
    "            top = rgb[144, x, :].astype(np.float64)\n"
    "            bot = rgb[159, x, :].astype(np.float64)\n"
    "            lef = rgb[y, 85, :].astype(np.float64)\n"
    "            rig = rgb[y, 169, :].astype(np.float64)\n"
    "            v = (top * (1 - fy) + bot * fy\n"
    "                 + lef * (1 - fx) + rig * fx) / 2.0\n"
    "            d = ((uniq - v) ** 2).sum(axis=1)\n"
    "            out[y, x, :] = uniq[int(np.argmin(d))].astype(np.int32)\n"
)

APPLY_TITLE_DOC_OLD = (
    "  * Title background: graphics/title_screen/edu_v06_title_bg.* (8bpp,\n"
    "    598 tiles, 38272 bytes, VRAM 0x0000-0x9580, tilemap screenbase 31).\n"
    "    The baked PRESS START text was painted out of the art (one smooth\n"
    "    cliff/sea gradient strip) so the sprite below can blink it.\n"
)

APPLY_TITLE_DOC_NEW = (
    "  * Title background: graphics/title_screen/edu_v06_title_bg.* (8bpp,\n"
    "    598 tiles, 38272 bytes, VRAM 0x0000-0x9580, tilemap screenbase 31).\n"
    "    The baked PRESS START text was painted out of the art (bilinear\n"
    "    inpaint from the surrounding sea, snapped to existing colours)\n"
    "    so the sprite below can blink it -- [EDU_FIX_LISTRAS_1B_173]\n"
    "    Bug 1B (1.7.3): the previous flat gradient strip read as a\n"
    "    dark stripe at the bottom of the title screen. Tilemap\n"
    "    byte-identical to before; only tile data and the palette\n"
    "    permutation change.\n"
)

APPLY_MENU_DOC_OLD = (
    "  * Menu background: graphics/interface/edu_v06_menu_bg.* (8bpp, 482\n"
    "    tiles, 30848 bytes, VRAM 0x0000-0x7880). Tile rows 4-5 and 8-9,\n"
    "    cols 2-27, are flat bands of the row's margin-average colour:\n"
)

APPLY_MENU_DOC_NEW = (
    "  * Menu background: graphics/interface/edu_v06_menu_bg.* (8bpp, 482\n"
    "    tiles, 30848 bytes, VRAM 0x0000-0x7880). Tile rows 4-5 and 8-9,\n"
    "    cols 2-27, are flat bands of the row's centre-average colour\n"
    "    ([EDU_FIX_LISTRAS_1B_173] Bug 1B (1.7.3): the margin average\n"
    "    painted a dark stripe across the sky/sea during the fly intro\n"
    "    -- the margins of rows 5/8/9 are dark vegetation; the centre\n"
    "    average is the sky/sea that is actually there, palette\n"
    "    indices [56, 22, 27, 61], palette byte-identical):\n"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_text(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Required file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, label: str) -> str:
    found = content.count(old)
    if found != 1:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected the anchor "
            f"exactly once, found {found}")
    return content.replace(old, new, 1)


def check_preconditions(repo: Path) -> None:
    """Fail loudly unless the tree is in the 1.7.3 post-Bug-1 state."""
    main_menu = read_text(repo / "src" / "main_menu.c")
    if MARKER_TITLE_V06 not in main_menu:
        raise SystemExit(
            "Chain order check failed: the v0.6 title is not applied -- "
            f"marker {MARKER_TITLE_V06} not found in src/main_menu.c. "
            "Run apply_edu_title_v06.py first; this script runs after it")
    conv = read_text(CONVERTER)
    appl = read_text(APPLY_TITLE)
    if MARKER_BUG1 not in conv or MARKER_BUG1 not in appl:
        raise SystemExit(
            "Chain order check failed: the Bug 1 fix "
            f"({MARKER_BUG1}) is not applied -- run "
            "apply_fix_menu_bg_faixa_173.py first; this script runs "
            "after it")
    if "flatten_tile_rows=(4, 5, 8, 9)" not in conv:
        raise SystemExit(
            "Chain order check failed: the converter does not flatten "
            "rows (4, 5, 8, 9) -- the tree is not in the expected "
            "1.7.3 post-Bug-1 state")
    for name in MENU_FILES:
        if not (repo / "graphics" / "interface" / name).is_file():
            raise SystemExit(
                "Chain order check failed: installed menu asset missing: "
                f"graphics/interface/{name}")
    for name in TITLE_FILES:
        if not (repo / "graphics" / "title_screen" / name).is_file():
            raise SystemExit(
                "Chain order check failed: installed title asset missing: "
                f"graphics/title_screen/{name}")
    if not MENU_SRC_PNG.is_file():
        raise SystemExit(f"Menu source art not found: {MENU_SRC_PNG}")
    if not TITLE_SRC_PNG.is_file():
        raise SystemExit(f"Title source art not found: {TITLE_SRC_PNG}")
    print("[OK] Preconditions: v0.6 title + Bug 1 fix applied, "
          "menu + title assets installed")


def check_state(repo: Path) -> str | None:
    """Return 'APPLIED' if the fix is already in place, else None.

    Raises on a partial/corrupt state.
    """
    conv = read_text(CONVERTER)
    appl = read_text(APPLY_TITLE)
    conv_done = MARKER in conv
    appl_done = MARKER in appl
    if conv_done != appl_done:
        raise SystemExit(
            "Partial state: fix marker present in only one of "
            "convert_title_v06_assets.py / apply_edu_title_v06.py. "
            "Refusing to continue; review manually")
    if not conv_done:
        return None
    # Marker present in both: verify the installed state matches.
    if "flat_row_colors=" not in conv:
        raise SystemExit(
            "Partial/corrupt state: marker present but the converter "
            "does not carry flat_row_colors")
    if "bilinear inpaint" not in conv:
        raise SystemExit(
            "Partial/corrupt state: marker present but the converter "
            "does not carry the bilinear title inpaint")
    report_path = ASSETS_DIR / "assets_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    menu = report.get("edu_v06_menu_bg", {})
    title = report.get("edu_v06_title_bg", {})
    if menu.get("flattened_row_palette_indices") != FLAT_ROW_INDICES:
        raise SystemExit(
            "Partial/corrupt state: marker present but assets report "
            "says menu flat indices "
            f"{menu.get('flattened_row_palette_indices')}, expected "
            f"{FLAT_ROW_INDICES}")
    if menu.get("tiles") != MENU_TILES or title.get("tiles") != TITLE_TILES:
        raise SystemExit(
            "Partial/corrupt state: marker present but assets report "
            f"says menu {menu.get('tiles')} / title {title.get('tiles')} "
            f"tiles, expected {MENU_TILES} / {TITLE_TILES}")
    for name in MENU_FILES:
        installed = repo / "graphics" / "interface" / name
        if sha256(installed) != sha256(ASSETS_DIR / name):
            raise SystemExit(
                "Partial/corrupt state: marker present but installed "
                f"{name} differs from the regenerated asset")
    for name in TITLE_FILES:
        installed = repo / "graphics" / "title_screen" / name
        if sha256(installed) != sha256(ASSETS_DIR / name):
            raise SystemExit(
                "Partial/corrupt state: marker present but installed "
                f"{name} differs from the regenerated asset")
    print("SKIP: stripe fix already applied "
          "(EDU_FIX_LISTRAS_1B_173 present, menu flat [56, 22, 27, 61], "
          "title inpainted, assets installed)")
    return "SKIPPED"


def ensure_gbagfx() -> Path:
    """Make sure the converter can run gbagfx (same staging as Bug 1).

    The converter execs ``/tmp/gbagfx-build/gbagfx``. Its own fallback
    builds the binary at ``/tmp/gbagfx-build/gbagfx/gbagfx`` (directory/
    binary confusion) and then fails with PermissionError trying to
    execute the directory. Stage a real binary file at the exact path
    the converter expects; reuse it when it is already there.
    """
    gbagfx = Path("/tmp/gbagfx-build/gbagfx")
    if gbagfx.is_file() and os.access(gbagfx, os.X_OK):
        print(f"[OK] gbagfx already staged: {gbagfx}")
        return gbagfx
    src = (PROJECT_ROOT / "title-fix-256color" / "build-test" / "upstream"
           / "tools" / "gbagfx")
    if not (src / "Makefile").is_file():
        raise SystemExit(f"gbagfx sources not found: {src}")
    build = Path(tempfile.mkdtemp(prefix="gbagfx-fix1b-", dir=SCRIPT_DIR))
    try:
        shutil.copytree(src, build / "gbagfx")
        built = subprocess.run(
            ["make", "-j4"], cwd=str(build / "gbagfx"),
            capture_output=True, text=True)
        if built.returncode != 0:
            raise SystemExit(
                "gbagfx build failed:\n" + built.stdout + built.stderr)
        binary = build / "gbagfx" / "gbagfx"
        if not binary.is_file():
            raise SystemExit("gbagfx build produced no binary")
        if gbagfx.is_dir():
            shutil.rmtree("/tmp/gbagfx-build")
        elif gbagfx.exists():
            gbagfx.unlink()
        gbagfx.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(binary, gbagfx)
        os.chmod(gbagfx, 0o755)
    finally:
        shutil.rmtree(build, ignore_errors=True)
    print(f"[OK] gbagfx staged: {gbagfx}")
    return gbagfx

def snapshot_assets() -> dict[str, str]:
    return {p.name: sha256(p) for p in ASSETS_DIR.iterdir() if p.is_file()}


def restore_assets(snapshot: dict[str, str], backup: Path) -> None:
    for name in snapshot:
        shutil.copyfile(backup / name, ASSETS_DIR / name)
    print("[ROLLBACK] title-v06/assets restored from backup")


def unswap_rgb(px):
    """Converter renders are R/B-swapped vs the hardware (pal_to_gbapal
    packs BGR); swap back so measurements are in in-game colours."""
    import numpy as np
    return px[:, :, ::-1]


def load_render(path):
    """Load a converter render PNG as an in-game-colour array."""
    from PIL import Image
    import numpy as np
    return unswap_rgb(np.asarray(Image.open(path).convert("RGB")))


def verify_regenerated(old_render_menu, old_render_title) -> dict:
    """Assert every post-condition on the regenerated assets."""
    import numpy as np
    from PIL import Image
    report = json.loads(
        (ASSETS_DIR / "assets_report.json").read_text(encoding="utf-8"))
    menu = report.get("edu_v06_menu_bg")
    title = report.get("edu_v06_title_bg")
    if not menu or not title:
        raise SystemExit("Post-condition failed: missing edu_v06_menu_bg "
                         "or edu_v06_title_bg entry in assets_report.json")
    checks = [
        ("menu tiles", menu.get("tiles"), MENU_TILES),
        ("menu tiles_exact", menu.get("tiles_exact"), MENU_TILES),
        ("menu tile_bytes", menu.get("tile_bytes"), MENU_RAW_BYTES),
        ("menu vram_range", menu.get("vram_range"), MENU_VRAM_RANGE),
        ("menu flip_dedup", menu.get("flip_dedup"), False),
        ("menu flattened_tile_rows", menu.get("flattened_tile_rows"),
         [4, 5, 8, 9]),
        ("menu flattened_row_palette_indices",
         menu.get("flattened_row_palette_indices"), FLAT_ROW_INDICES),
        ("title tiles", title.get("tiles"), TITLE_TILES),
        ("title tiles_exact", title.get("tiles_exact"), TITLE_TILES),
        ("title tile_bytes", title.get("tile_bytes"), TITLE_RAW_BYTES),
        ("title vram_range", title.get("vram_range"), TITLE_VRAM_RANGE),
        ("title flip_dedup", title.get("flip_dedup"), False),
    ]
    for label, got, want in checks:
        if got != want:
            raise SystemExit(
                f"Post-condition failed: {label} is {got!r}, "
                f"expected {want!r}")
    print(f"[OK] Regenerated menu: {MENU_TILES} tiles, {MENU_RAW_BYTES} "
          f"bytes, VRAM {MENU_VRAM_RANGE}, flat indices {FLAT_ROW_INDICES}")
    print(f"[OK] Regenerated title: {TITLE_TILES} tiles, "
          f"{TITLE_RAW_BYTES} bytes, VRAM {TITLE_VRAM_RANGE}")

    # Menu palette must be byte-identical to the pre-fix one; menu
    # tilemap must be byte-identical too (only the three flat tiles'
    # pixel data change). Title tilemap must be byte-identical (only
    # tile data + the palette permutation change).
    if sha256(ASSETS_DIR / "edu_v06_menu_bg.gbapal") != MENU_GBAPAL_SHA256:
        raise SystemExit(
            "Post-condition failed: menu .gbapal changed -- the recolour "
            "must reuse existing palette entries")
    if sha256(ASSETS_DIR / "edu_v06_menu_bg.bin.lz") != MENU_BINLZ_SHA256:
        raise SystemExit(
            "Post-condition failed: menu .bin.lz changed -- the tilemap "
            "must be identical (only flat-tile pixels change)")
    if sha256(ASSETS_DIR / "edu_v06_title_bg.bin.lz") != TITLE_BINLZ_SHA256:
        raise SystemExit(
            "Post-condition failed: title .bin.lz changed -- the tilemap "
            "must be identical (only tile data + palette change)")
    print("[OK] Menu palette + tilemap byte-identical; title tilemap "
          "byte-identical (title palette permuted only)")

    # Menu render check (in-game colours): flat rows are 1 colour each
    # in cols 2-27, equal to the expected centre averages, and the flat
    # edges fall in line with the scene's own edges (worst flat edge
    # < 60; before the fix the row 7 -> row 8 edge was 116.6).
    px = load_render(ASSETS_DIR / "edu_v06_menu_bg.png")
    doms = []
    for tr in range(20):
        band = px[tr * 8:(tr + 1) * 8, 16:224]
        cols, counts = np.unique(band.reshape(-1, 3), axis=0,
                                 return_counts=True)
        doms.append(cols[counts.argmax()])
    for tr in (4, 5, 8, 9):
        band = px[tr * 8:(tr + 1) * 8, 16:224]
        n = len(np.unique(band.reshape(-1, 3), axis=0))
        if n != 1:
            raise SystemExit(
                f"Post-condition failed: rendered menu row {tr} has "
                f"{n} colours in cols 2-27, expected 1 (flat)")
        got = tuple(int(v) for v in doms[tr])
        want = FLAT_ROW_INGAME[tr]
        if any(abs(g - w) > 3 for g, w in zip(got, want)):
            raise SystemExit(
                f"Post-condition failed: rendered menu row {tr} is "
                f"{got}, expected in-game {want} (centre average)")
    edges = [float(np.linalg.norm(doms[i + 1].astype(float)
                                  - doms[i].astype(float)))
             for i in range(19)]
    # Edges around the flat rows, EXCLUDING the row 9 -> row 10 edge:
    # that one is the art's OWN horizon (sky -> sea), which the
    # unflattened art also has (103.5); it must stay, not vanish.
    flat_edges = [edges[i] for i in (3, 4, 5, 7, 8)]
    horizon = edges[9]
    if max(flat_edges) >= 60:
        raise SystemExit(
            "Post-condition failed: worst flat-row edge is "
            f"{max(flat_edges):.1f}, expected < 60 (was 116.6 before)")
    if sum(flat_edges) / len(flat_edges) >= 55:
        raise SystemExit(
            "Post-condition failed: mean flat-row edge is "
            f"{sum(flat_edges) / len(flat_edges):.1f}, expected < 55 "
            "(was 66.2 before)")
    if not 95 <= horizon <= 110:
        raise SystemExit(
            "Post-condition failed: row 9 -> row 10 horizon edge is "
            f"{horizon:.1f}, expected 95-110 (the art's own horizon, "
            "103.5 unflattened)")
    print(f"[OK] Menu render (in-game): flat rows {FLAT_ROW_INGAME}, "
          f"flat edges {[f'{e:.1f}' for e in flat_edges]} (max "
          f"{max(flat_edges):.1f}, was 116.6), horizon {horizon:.1f} "
          "(art's own)")

    # Title render check (in-game colours): identical outside the
    # strip, and the strip's edges fall inside the sea's natural
    # row-to-row variation (~16); no flat plateau anymore.
    new_title = load_render(ASSETS_DIR / "edu_v06_title_bg.png")
    old_title = old_render_title
    mask = np.ones((160, 240), dtype=bool)
    mask[145:159, 86:169] = False
    if not np.array_equal(new_title[mask], old_title[mask]):
        diffsum = (np.abs(new_title.astype(int)
                   - old_title.astype(int))).sum(axis=2)
        changed = int((diffsum[mask] > 0).sum())
        raise SystemExit(
            "Post-condition failed: title render changed outside the "
            f"PRESS START strip ({changed} pixels) -- the inpaint must "
            "only touch the strip")
    top = float(np.abs(new_title[145, 86:169].astype(int)
                        - new_title[144, 86:169].astype(int)).mean())
    bot = float(np.abs(new_title[159, 86:169].astype(int)
                        - new_title[158, 86:169].astype(int)).mean())
    row_means = [float(new_title[y, 86:169].mean()) for y in range(145, 159)]
    std = float(np.std(row_means))
    if top > 25 or bot > 15:
        raise SystemExit(
            "Post-condition failed: title strip edges still stripe-like "
            f"(top {top:.1f} > 25 or bottom {bot:.1f} > 15; before: "
            "top 49.8, bottom 18.4)")
    if std <= 5:
        raise SystemExit(
            "Post-condition failed: title strip row luminance std is "
            f"{std:.1f} -- the strip is still a flat plateau (was 0.0)")
    print(f"[OK] Title render (in-game): identical outside the strip; "
          f"strip edges top {top:.1f} / bottom {bot:.1f} (was 49.8 / "
          f"18.4); strip row-luminance std {std:.1f} (was 0.0)")

    # PRESS START readability over the new strip: composite the sprite
    # sheet (magenta = transparent) at its 8 positions and compare
    # each glyph pixel with the background pixel behind it.
    ps = load_render(ASSETS_DIR / "edu_v06_press_start.png")
    mag = (ps == [255, 0, 255]).all(axis=2)
    comp = new_title.copy()
    for i, cx in enumerate([80, 112, 144, 176]):
        x0 = cx - 16
        for (sy, dy) in ((0, 144), (8, 152)):
            sl = ps[sy:sy + 8, i * 32:(i + 1) * 32]
            m = mag[sy:sy + 8, i * 32:(i + 1) * 32]
            comp[dy:dy + 8, x0:x0 + 32] = np.where(
                m[:, :, None], comp[dy:dy + 8, x0:x0 + 32], sl)
    diff = (comp != new_title).any(axis=2)
    glyph = comp[diff].astype(float)
    behind = new_title[diff].astype(float)
    lg = glyph.mean(axis=1)
    lb = behind.mean(axis=1)
    ratio = (np.maximum(lg, lb) + 0.05) / (np.minimum(lg, lb) + 0.05)
    mean_diff = float(np.abs(lg - lb).mean())
    frac2 = float((ratio > 2).mean())
    if mean_diff < 60 or frac2 < 0.40:
        raise SystemExit(
            "Post-condition failed: PRESS START readability degraded "
            f"(mean glyph/background luminance difference {mean_diff:.1f}"
            f", fraction above contrast 2 is {frac2:.2f}; before: 66.6 "
            "and 0.52)")
    print(f"[OK] PRESS START readability: mean glyph/background "
          f"difference {mean_diff:.1f} (was 66.6), fraction above "
          f"contrast 2 is {frac2:.2f} (was 0.52)")
    return {"menu": menu, "title": title}


def verify_other_assets_unchanged(snapshot: dict[str, str]) -> None:
    """Every non-menu/non-title asset must be byte-identical to before.

    assets_report.json/.txt are exempt: they legitimately change
    because they record the new menu/title numbers (their non-menu,
    non-title entries are checked separately by verify_report()).
    """
    changed = []
    for name, old_sha in snapshot.items():
        if name.startswith(("edu_v06_menu_bg", "edu_v06_title_bg")):
            continue
        if name in ("assets_report.json", "assets_report.txt"):
            continue
        path = ASSETS_DIR / name
        if not path.is_file() or sha256(path) != old_sha:
            changed.append(name)
    if changed:
        raise SystemExit(
            "Post-condition failed: the converter changed non-menu, "
            f"non-title assets (expected deterministic output): {changed}")
    print("[OK] All non-menu/non-title assets byte-identical "
          "(converter deterministic)")


def verify_report(old_report: dict) -> None:
    """The regenerated report must differ ONLY in the menu/title entries."""
    report = json.loads(
        (ASSETS_DIR / "assets_report.json").read_text(encoding="utf-8"))
    for name, old_entry in old_report.items():
        if name in ("edu_v06_menu_bg", "edu_v06_title_bg"):
            continue
        new_entry = report.get(name)
        if new_entry != old_entry:
            raise SystemExit(
                "Post-condition failed: assets report entry for "
                f"{name} changed (expected only the menu/title entries "
                "to change)")
    if set(report) != set(old_report):
        raise SystemExit(
            "Post-condition failed: asset report entry set changed: "
            f"{sorted(set(report) ^ set(old_report))}")
    print("[OK] Asset report differs only in the edu_v06_menu_bg / "
          "edu_v06_title_bg entries")


def install_assets(repo: Path) -> None:
    for name in MENU_FILES:
        src = ASSETS_DIR / name
        dest = repo / "graphics" / "interface" / name
        shutil.copyfile(src, dest)
        if sha256(dest) != sha256(src):
            raise SystemExit(f"Install failed: {name} differs after copy")
        print(f"[OK] Installed graphics/interface/{name} "
              f"({src.stat().st_size} bytes)")
    for name in TITLE_FILES:
        src = ASSETS_DIR / name
        dest = repo / "graphics" / "title_screen" / name
        shutil.copyfile(src, dest)
        if sha256(dest) != sha256(src):
            raise SystemExit(f"Install failed: {name} differs after copy")
        print(f"[OK] Installed graphics/title_screen/{name} "
              f"({src.stat().st_size} bytes)")


def patched_converter_text() -> str:
    """The converter source with this fix's 5 replacements applied.

    Used by the dry-run (on a temp copy) so the measurement exercises
    the real new code without writing anything to the workspace.
    """
    conv = read_text(CONVERTER)
    conv = replace_exact(conv, CONVERTER_SIG_OLD, CONVERTER_SIG_NEW,
                         "converter signature")
    conv = replace_exact(conv, CONVERTER_FLAT_LOOP_OLD,
                         CONVERTER_FLAT_LOOP_NEW, "converter flat loop")
    conv = replace_exact(conv, CONVERTER_CALL_OLD, CONVERTER_CALL_NEW,
                         "converter menu call")
    conv = replace_exact(conv, CONVERTER_DOC_OLD, CONVERTER_DOC_NEW,
                         "converter docstring")
    conv = replace_exact(conv, PAINT_DOC_OLD, PAINT_DOC_NEW,
                         "paint_over docstring")
    conv = replace_exact(conv, PAINT_BODY_OLD, PAINT_BODY_NEW,
                         "paint_over body")
    return conv


def measure_dry_run() -> None:
    """Dry-run: measure the fixed assets without writing anything.

    Writes the patched converter to a temp file, imports it, and runs
    only the menu + title conversions into a temp OUT dir.
    """
    import numpy as np
    from PIL import Image
    ensure_gbagfx()
    with tempfile.TemporaryDirectory(prefix="listras1b-dryrun-") as tmp:
        tmp = Path(tmp)
        patched = tmp / "convert_title_v06_assets_1b.py"
        patched.write_text(patched_converter_text(), encoding="utf-8")
        spec = importlib.util.spec_from_file_location(
            "convert_title_v06_assets_1b", str(patched))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.OUT = tmp
        module.GBAGFX = Path("/tmp/gbagfx-build/gbagfx")
        module.TITLE_V06 = PROJECT_ROOT / "title-v06"
        report: dict = {}
        module.convert_background(
            "edu_v06_menu_bg", MENU_SRC_PNG,
            reserved=set(range(32, 48)) | set(range(240, 256)),
            max_tiles=512, report=report,
            flatten_tile_rows=(4, 5, 8, 9),
            flat_row_colors=dict(FLAT_ROW_COLORS))
        menu = report["edu_v06_menu_bg"]
        if (menu["tiles"] != MENU_TILES
                or menu["flattened_row_palette_indices"] != FLAT_ROW_INDICES
                or menu["tile_bytes"] != MENU_RAW_BYTES):
            raise SystemExit(
                "Dry-run measurement failed: menu recolour gives "
                f"{menu['tiles']} tiles / indices "
                f"{menu['flattened_row_palette_indices']} / "
                f"{menu['tile_bytes']} bytes, expected {MENU_TILES} / "
                f"{FLAT_ROW_INDICES} / {MENU_RAW_BYTES}")
        if sha256(tmp / "edu_v06_menu_bg.gbapal") != MENU_GBAPAL_SHA256:
            raise SystemExit(
                "Dry-run measurement failed: menu .gbapal would change")
        if sha256(tmp / "edu_v06_menu_bg.bin.lz") != MENU_BINLZ_SHA256:
            raise SystemExit(
                "Dry-run measurement failed: menu .bin.lz would change")
        print(f"[OK] Dry-run menu: {MENU_TILES} tiles, flat indices "
              f"{FLAT_ROW_INDICES}, palette + tilemap unchanged")
        # Title: paint with the new function, then convert.
        title_rgb = np.asarray(Image.open(TITLE_SRC_PNG).convert("RGB"))
        painted = module.paint_over_title_extras(title_rgb)
        if len(np.unique(painted.reshape(-1, 3), axis=0)) != 256:
            raise SystemExit(
                "Dry-run measurement failed: painted title has "
                f"{len(np.unique(painted.reshape(-1, 3), axis=0))} "
                "distinct colours, expected exactly 256")
        painted_path = tmp / "_title_painted_tmp.png"
        Image.fromarray(painted.astype(np.uint8)).save(painted_path)
        module.convert_background(
            "edu_v06_title_bg", painted_path,
            reserved=set(), max_tiles=992, report=report)
        title = report["edu_v06_title_bg"]
        if (title["tiles"] != TITLE_TILES
                or title["tile_bytes"] != TITLE_RAW_BYTES):
            raise SystemExit(
                "Dry-run measurement failed: title inpaint gives "
                f"{title['tiles']} tiles / {title['tile_bytes']} bytes, "
                f"expected {TITLE_TILES} / {TITLE_RAW_BYTES}")
        if sha256(tmp / "edu_v06_title_bg.bin.lz") != TITLE_BINLZ_SHA256:
            raise SystemExit(
                "Dry-run measurement failed: title .bin.lz would change")
        old_render = load_render(ASSETS_DIR / "edu_v06_title_bg.png")
        new_render = load_render(tmp / "edu_v06_title_bg.png")
        mask = np.ones((160, 240), dtype=bool)
        mask[145:159, 86:169] = False
        if not np.array_equal(new_render[mask], old_render[mask]):
            raise SystemExit(
                "Dry-run measurement failed: title render would change "
                "outside the PRESS START strip")
        top = float(np.abs(new_render[145, 86:169].astype(int)
                            - new_render[144, 86:169].astype(int)).mean())
        bot = float(np.abs(new_render[159, 86:169].astype(int)
                            - new_render[158, 86:169].astype(int)).mean())
        if top > 25 or bot > 15:
            raise SystemExit(
                "Dry-run measurement failed: title strip edges still "
                f"stripe-like (top {top:.1f}, bottom {bot:.1f})")
        print(f"[OK] Dry-run title: {TITLE_TILES} tiles, tilemap "
              f"unchanged, render identical outside the strip, strip "
              f"edges top {top:.1f} / bottom {bot:.1f}")
        print("DRY-RUN OK: 6/6 anchors match exactly once; fixed assets "
              "measured; nothing was written")

def patch(repo: Path, dry_run: bool) -> str:
    check_preconditions(repo)
    state = check_state(repo)
    if state == "SKIPPED":
        return "SKIPPED"

    conv_text = read_text(CONVERTER)
    appl_text = read_text(APPLY_TITLE)

    # --- anchors: exactly once each, before writing anything --------
    anchors = [
        (conv_text, CONVERTER_SIG_OLD, "converter signature"),
        (conv_text, CONVERTER_FLAT_LOOP_OLD, "converter flat loop"),
        (conv_text, CONVERTER_CALL_OLD, "converter menu call"),
        (conv_text, CONVERTER_DOC_OLD, "converter docstring"),
        (conv_text, PAINT_DOC_OLD, "paint_over docstring"),
        (conv_text, PAINT_BODY_OLD, "paint_over body"),
        (appl_text, APPLY_TITLE_DOC_OLD, "apply-script title docstring"),
        (appl_text, APPLY_MENU_DOC_OLD, "apply-script menu docstring"),
    ]
    for content, old, label in anchors:
        if content.count(old) != 1:
            raise SystemExit(
                "Patch safety check failed: expected the anchor for "
                f"{label} exactly once, found {content.count(old)}")
    print("[OK] All 8 anchors match exactly once (chain order + "
          "1.7.3 post-Bug-1 state)")

    if dry_run:
        measure_dry_run()
        return "DRY-RUN OK"

    # --- apply: patch both scripts, regenerate, install -------------
    # Keep originals in memory so a failure below can roll back.
    import numpy as np
    from PIL import Image
    old_render_title = load_render(ASSETS_DIR / "edu_v06_title_bg.png")
    old_render_menu = load_render(ASSETS_DIR / "edu_v06_menu_bg.png")
    backup = Path(tempfile.mkdtemp(prefix="listras1b-backup-"))
    try:
        for name in os.listdir(ASSETS_DIR):
            shutil.copyfile(ASSETS_DIR / name, backup / name)
        snapshot = snapshot_assets()
        old_report = json.loads(
            (backup / "assets_report.json").read_text(encoding="utf-8"))

        new_conv = replace_exact(conv_text, CONVERTER_SIG_OLD,
                                 CONVERTER_SIG_NEW, "converter signature")
        new_conv = replace_exact(new_conv, CONVERTER_FLAT_LOOP_OLD,
                                 CONVERTER_FLAT_LOOP_NEW,
                                 "converter flat loop")
        new_conv = replace_exact(new_conv, CONVERTER_CALL_OLD,
                                 CONVERTER_CALL_NEW, "converter menu call")
        new_conv = replace_exact(new_conv, CONVERTER_DOC_OLD,
                                 CONVERTER_DOC_NEW, "converter docstring")
        new_conv = replace_exact(new_conv, PAINT_DOC_OLD, PAINT_DOC_NEW,
                                 "paint_over docstring")
        new_conv = replace_exact(new_conv, PAINT_BODY_OLD, PAINT_BODY_NEW,
                                 "paint_over body")
        new_appl = replace_exact(appl_text, APPLY_TITLE_DOC_OLD,
                                 APPLY_TITLE_DOC_NEW,
                                 "apply-script title docstring")
        new_appl = replace_exact(new_appl, APPLY_MENU_DOC_OLD,
                                 APPLY_MENU_DOC_NEW,
                                 "apply-script menu docstring")
        write_text(CONVERTER, new_conv)
        write_text(APPLY_TITLE, new_appl)
        print("[OK] Converter carries flat_row_colors + bilinear title "
              "inpaint; apply script docstrings updated")

        ensure_gbagfx()
        result = subprocess.run(
            [sys.executable, str(CONVERTER)],
            cwd=str(PROJECT_ROOT), capture_output=True, text=True)
        print(result.stdout, end="")
        if result.returncode != 0:
            print(result.stderr, end="")
            raise SystemExit(
                "Converter failed with exit "
                f"{result.returncode} -- rolling back")
        verify_regenerated(old_render_menu, old_render_title)
        verify_other_assets_unchanged(snapshot)
        verify_report(old_report)
        install_assets(repo)
    except SystemExit:
        # Roll back the two scripts and the assets directory.
        write_text(CONVERTER, conv_text)
        write_text(APPLY_TITLE, appl_text)
        restore_assets(snapshot_assets_backup(backup), backup)
        raise
    finally:
        shutil.rmtree(backup, ignore_errors=True)

    print("Applied stripe fix Bug 1B (1.7.3): menu flat rows recoloured "
          "to centre averages ([56, 22, 27, 61]), title PRESS START "
          "strip inpainted, assets regenerated (menu 482 tiles, title "
          "598 tiles) and installed in the repo tree")
    return "APPLIED"


def snapshot_assets_backup(backup: Path) -> dict[str, str]:
    return {p.name: sha256(p) for p in backup.iterdir() if p.is_file()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix Bug 1B (1.7.3): remaining stripes -- menu flat "
                    "rows recoloured to centre averages + title PRESS "
                    "START strip inpainted.")
    parser.add_argument("--repo", required=True,
                        help="path to the repo tree (1.7.3 post-Bug-1 "
                             "state, v0.6 title applied)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors and measure the fixed assets; "
                             "write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
