#!/usr/bin/env python3
r"""Bag layout fix: list window, icon position, scroll arrows (1.7.3).

Why: in the 1.7.2 build the Bag is broken in two ways (Eduardo,
2026-12-10 16:26 BRT; diagnosis in
grafica-18/scratch-bugs-173/DIAGNOSTICO-MOCHILA-173.md).

  1. Item icon invisible. AddBagItemIconSprite (src/item_menu_icons.c)
     creates the icon sprite at (0, 0) with vanilla offsets x2=24,
     y2=88. SwShBag_PositionItemIconSprite (src/item_menu.c, SwSh Bag
     Slice 2) sets x=220, y=136 but never zeroes x2/y2, so the icon
     lands at (244, 224) -- off the 240x160 screen. The icon square
     on the SwSh bag background was measured (BG2 tilemap render,
     graphics/bag/swsh_menu.*): outer border x 201..238, y 120..159,
     interior x 202..237, y 121..158, centre (219.5, 139.5). The
     24x24 icon (sprite coordinates are its centre) belongs at
     (220, 140): it spans x 208..232, y 128..152, inside the
     interior with 5-7 px margins on every side.
  2. Item names corrupted from a certain row on. The list shows 6
     rows (MAX_ITEMS_SHOWN 6) in FONT_NARROW (16 px) with padding 2,
     i.e. 18 px per row: text needs 1 + 6*18 = 109 px. WIN_ITEM_LIST
     is 19x12 tiles = 96 px -- 13 px short. Row 6 falls on tiles
     0x10B..0x11D, which are the first tiles of WIN_DESCRIPTION
     (baseBlock 0x10B): every time the description is printed, row
     6 is erased. The bug already existed in 1.6.

What it does (15 edits, 1 file: src/item_menu.c)
-------------------------------------------------
Option B of the diagnosis: the list moves UP one tile, the
description stays where it is. The screen is 160 px: 109 px of
list + ~24 px of header + ~32 px of description = 165 px, so the
list cannot keep its 18 px step. Padding 2 -> 1 makes the step
17 px (text 103 px) and the window grows to 13 tiles (104 px):

  * sItemListMenu.itemVerticalPadding  2 -> 1
  * WIN_ITEM_LIST  tilemapTop 3 -> 2, height 12 -> 13
    (baseBlock stays 0x27; 19x13 = 247 tiles, 0x27..0x11D)
  * BG2 list panel follows the window: the pocket-switch fill
    (2, 11, 10, 3, 19, 12) -> (2, 11, 10, 2, 19, 13),
    DrawItemListBgRow y+3 -> y+2, and the wipe guard
    tPocketSwitchTimer < 12 -> < 13. (The panel artwork already
    spans tile rows 2..14 -- rules at y 23+8k -- so the 13-row
    list lines up with the art that is already there.)
  * baseBlock cascade, +19 tiles (the list grows 228 -> 247):
        WIN_DESCRIPTION      0x10B -> 0x11E   (24x4 =  96)
        WIN_TMHM_INFO_ICONS  0x16B -> 0x17E   ( 5x6 =  30)
        WIN_TMHM_INFO        0x189 -> 0x19C   ( 4x6 =  24)
        WIN_POCKET_NAME      0x1A1 -> 0x1B4   ( 8x2 =  16)
        WIN_MESSAGE /
        ITEMWIN_MESSAGE      0x1B1 -> 0x1C4   (27x4 = 108, x2)
        context menus        0x21D -> 0x230   (x7, largest 2x3 = 84)
        ITEMWIN_MONEY        0x231 -> 0x244   (20)
        ITEMWIN_QUANTITY_WIDE 0x245 -> 0x258  (20)
    The six persistent windows (list, description, TMHM icons,
    TMHM info, pocket name, message) end up exactly adjacent:
    0x27..0x11D, 0x11E..0x17D, 0x17E..0x19B, 0x19C..0x1B3,
    0x1B4..0x1C3, 0x1C4..0x22F -- no overlap, no gap. The
    context/money/quantity windows share the block 0x230..0x283
    (643 tiles < 768, blocks 0-2 of VRAM; BG2 uses block 3), as
    they already did in vanilla -- only one of them is ever shown
    at a time, and they never overlap the message window, which
    can be visible together with a context menu (e.g. the Yes/No
    of a sale with the item message shown).
  * SwShBag_PositionItemIconSprite: y 136 -> 140, and x2 = 0,
    y2 = 0 (the fix for symptom 1). x stays 220.
  * CreatePocketScrollArrowPair: the up arrow moves 20 -> 12.
    The list top moves 24 -> 16 px, so the arrow must move up the
    same 8 px to keep its position 4 px above the list (and 5 px
    above row 0's text). The down arrow stays at 120 -- the list
    bottom edge is still y=120.

Deliberately NOT changed: MAX_ITEMS_SHOWN stays 6 (the 5-row
fallback would change the design and needs Eduardo's decision);
the description window stays at (1, 15) 24x4, so the item message
(BG1, (2, 15) 27x4, shown while the list is visible) and the
description text keep their current positions; AddBagItemIconSprite
in src/item_menu_icons.c is untouched -- the x2/y2 offsets are
zeroed at the positioning site, which runs after every icon
creation (BagMenu_MoveCursorCallback is the only caller).

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The SwSh Bag Slices 1 and 2 must already be applied (markers
    "SWSH BAG SLICE 1" / "SWSH BAG SLICE 2" in src/item_menu.c).
    This script is a follow-up to them; on a tree without them it
    exits 1. It works before or after the 1.6 bag header fix
    (apply_edu_fix_bag_header_16.py), which only touches the
    pocket-name window's tilemapLeft and its comment.
  * Every anchor must occur exactly the expected number of times.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_bag_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: right after the SwSh Bag steps (Slice 1,
  Slice 2, assets, header fix).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MARKER = "EDU_BAG_LAYOUT_173"
MARKER_SLICE1 = "SWSH BAG SLICE 1"
MARKER_SLICE2 = "SWSH BAG SLICE 2"

TARGET = "src/item_menu.c"

# --- E1: row step 18 -> 17 px ------------------------------------------
OLD_PADDING = (
    "    .itemVerticalPadding = 2,\n"
)
NEW_PADDING = (
    "    // [EDU_BAG_LAYOUT_173] Padding 2 -> 1 (1.7.3): row step\n"
    "    // 18 -> 17 px, so 6 rows need 1 + 6*17 = 103 px and fit\n"
    "    // the 13-tile (104 px) list window. With step 18 the 6th\n"
    "    // row fell on WIN_DESCRIPTION's tiles and was erased\n"
    "    // every time the description was printed.\n"
    "    .itemVerticalPadding = 1,\n"
)

# --- E2: list window 19x12 @ (10,3) -> 19x13 @ (10,2) -----------------
OLD_LIST_WINDOW = (
    "    [WIN_ITEM_LIST] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 10,\n"
    "        .tilemapTop = 3,\n"
    "        .width = 19,\n"
    "        .height = 12,\n"
    "        .paletteNum = 1,\n"
    "        .baseBlock = 0x27,\n"
    "    },\n"
)
NEW_LIST_WINDOW = (
    "    [WIN_ITEM_LIST] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 10,\n"
    "        // [EDU_BAG_LAYOUT_173] List up one tile (1.7.3):\n"
    "        // top 3 -> 2, height 12 -> 13. The list now spans\n"
    "        // tile rows 2..14 (y 16..120) -- the BG2 panel art\n"
    "        // already spans those rows -- and the 6th row\n"
    "        // (y 102..118) sits fully inside the window instead\n"
    "        // of colliding with WIN_DESCRIPTION's tiles.\n"
    "        .tilemapTop = 2,\n"
    "        .width = 19,\n"
    "        .height = 13,\n"
    "        .paletteNum = 1,\n"
    "        .baseBlock = 0x27,\n"
    "    },\n"
)

# --- E3-E5: baseBlock cascade, full window blocks ----------------------
OLD_DESC_WINDOW = (
    "    [WIN_DESCRIPTION] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 1,\n"
    "        .tilemapTop = 15,\n"
    "        .width = 24,\n"
    "        .height = 4,\n"
    "        .paletteNum = 15,\n"
    "        .baseBlock = 0x10B,\n"
    "    },\n"
)
NEW_DESC_WINDOW = (
    "    [WIN_DESCRIPTION] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 1,\n"
    "        .tilemapTop = 15,\n"
    "        .width = 24,\n"
    "        .height = 4,\n"
    "        .paletteNum = 15,\n"
    "        .baseBlock = 0x11E,\n"
    "    },\n"
)

OLD_TMHM_ICONS_WINDOW = (
    "    [WIN_TMHM_INFO_ICONS] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 1,\n"
    "        .tilemapTop = 9,\n"
    "        .width = 5,\n"
    "        .height = 6,\n"
    "        .paletteNum = 12,\n"
    "        .baseBlock = 0x16B,\n"
    "    },\n"
)
NEW_TMHM_ICONS_WINDOW = (
    "    [WIN_TMHM_INFO_ICONS] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 1,\n"
    "        .tilemapTop = 9,\n"
    "        .width = 5,\n"
    "        .height = 6,\n"
    "        .paletteNum = 12,\n"
    "        .baseBlock = 0x17E,\n"
    "    },\n"
)

OLD_TMHM_INFO_WINDOW = (
    "    [WIN_TMHM_INFO] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 6,\n"
    "        .tilemapTop = 9,\n"
    "        .width = 4,\n"
    "        .height = 6,\n"
    "        .paletteNum = 12,\n"
    "        .baseBlock = 0x189,\n"
    "    },\n"
)
NEW_TMHM_INFO_WINDOW = (
    "    [WIN_TMHM_INFO] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 6,\n"
    "        .tilemapTop = 9,\n"
    "        .width = 4,\n"
    "        .height = 6,\n"
    "        .paletteNum = 12,\n"
    "        .baseBlock = 0x19C,\n"
    "    },\n"
)

# --- E6-E10: counted baseBlock line replaces ---------------------------
# (old line, new line, expected occurrences in the file)
COUNTED_BASEBLOCKS = [
    ("        .baseBlock = 0x1A1,\n", "        .baseBlock = 0x1B4,\n", 1,
     "WIN_POCKET_NAME"),
    ("        .baseBlock = 0x1B1,\n", "        .baseBlock = 0x1C4,\n", 2,
     "WIN_MESSAGE + ITEMWIN_MESSAGE"),
    ("        .baseBlock = 0x21D,\n", "        .baseBlock = 0x230,\n", 7,
     "context menus"),
    ("        .baseBlock = 0x231,\n", "        .baseBlock = 0x244,\n", 1,
     "ITEMWIN_MONEY"),
    ("        .baseBlock = 0x245,\n", "        .baseBlock = 0x258,\n", 1,
     "ITEMWIN_QUANTITY_WIDE"),
]

# --- E11: item icon position -------------------------------------------
OLD_ICON_FN = (
    "static void SwShBag_PositionItemIconSprite(u8 slot)\n"
    "{\n"
    "    u8 spriteId = gBagMenu->spriteIds[ITEMMENUSPRITE_ITEM + (slot & 1)];\n"
    "    if (spriteId != SPRITE_NONE)\n"
    "    {\n"
    "        gSprites[spriteId].x = 220;\n"
    "        gSprites[spriteId].y = 136;\n"
    "        gSprites[spriteId].oam.priority = 0;\n"
    "    }\n"
    "}\n"
)
NEW_ICON_FN = (
    "static void SwShBag_PositionItemIconSprite(u8 slot)\n"
    "{\n"
    "    u8 spriteId = gBagMenu->spriteIds[ITEMMENUSPRITE_ITEM + (slot & 1)];\n"
    "    if (spriteId != SPRITE_NONE)\n"
    "    {\n"
    "        // [EDU_BAG_LAYOUT_173] Icon centred in its square\n"
    "        // (1.7.3). AddBagItemIconSprite creates the sprite at\n"
    "        // (0, 0) with vanilla offsets x2=24, y2=88; without\n"
    "        // zeroing them the icon landed at (244, 224), off the\n"
    "        // 240x160 screen. The square's interior is x 202..237,\n"
    "        // y 121..158 (centre 219.5, 139.5), so the 24x24 icon\n"
    "        // (sprite coords are its centre) goes to (220, 140).\n"
    "        gSprites[spriteId].x = 220;\n"
    "        gSprites[spriteId].y = 140;\n"
    "        gSprites[spriteId].x2 = 0;\n"
    "        gSprites[spriteId].y2 = 0;\n"
    "        gSprites[spriteId].oam.priority = 0;\n"
    "    }\n"
    "}\n"
)

# --- E12: up scroll arrow 20 -> 12 -------------------------------------
OLD_ARROW_CALL = (
    "        gBagMenu->pocketScrollArrowsTask = AddScrollIndicatorArrowPairParameterized(\n"
    "            SCROLL_ARROW_UP,\n"
    "            156,\n"
    "            20,\n"
    "            120,\n"
)
NEW_ARROW_CALL = (
    "        gBagMenu->pocketScrollArrowsTask = AddScrollIndicatorArrowPairParameterized(\n"
    "            SCROLL_ARROW_UP,\n"
    "            156,\n"
    "            // [EDU_BAG_LAYOUT_173] Up arrow 20 -> 12 (1.7.3):\n"
    "            // the list top moved 24 -> 16 px, so the arrow\n"
    "            // moves up the same 8 px to stay 4 px above the\n"
    "            // list (down arrow stays at 120 -- the list\n"
    "            // bottom edge is still y=120).\n"
    "            12,\n"
    "            120,\n"
)

# --- E13-E15: BG2 list panel follows the window ------------------------
OLD_PANEL_FILL = (
    "    FillBgTilemapBufferRect_Palette0(2, 11, 10, 3, 19, 12);\n"
)
NEW_PANEL_FILL = (
    "    FillBgTilemapBufferRect_Palette0(2, 11, 10, 2, 19, 13);\n"
)
OLD_PANEL_ROW = (
    "    FillBgTilemapBufferRect_Palette0(2, 17, 10, y + 3, 19, 1);\n"
)
NEW_PANEL_ROW = (
    "    FillBgTilemapBufferRect_Palette0(2, 17, 10, y + 2, 19, 1);\n"
)
OLD_WIPE_GUARD = "        if (tPocketSwitchTimer < 12)\n"
NEW_WIPE_GUARD = "        if (tPocketSwitchTimer < 13)\n"

# Unique full-block anchors: (old, new, label)
BLOCK_EDITS = [
    (OLD_PADDING, NEW_PADDING, "itemVerticalPadding 2 -> 1"),
    (OLD_LIST_WINDOW, NEW_LIST_WINDOW, "WIN_ITEM_LIST top 3 -> 2, height 12 -> 13"),
    (OLD_DESC_WINDOW, NEW_DESC_WINDOW, "WIN_DESCRIPTION baseBlock 0x10B -> 0x11E"),
    (OLD_TMHM_ICONS_WINDOW, NEW_TMHM_ICONS_WINDOW,
     "WIN_TMHM_INFO_ICONS baseBlock 0x16B -> 0x17E"),
    (OLD_TMHM_INFO_WINDOW, NEW_TMHM_INFO_WINDOW,
     "WIN_TMHM_INFO baseBlock 0x189 -> 0x19C"),
    (OLD_ICON_FN, NEW_ICON_FN,
     "SwShBag_PositionItemIconSprite: y 136 -> 140, x2/y2 = 0"),
    (OLD_ARROW_CALL, NEW_ARROW_CALL, "up scroll arrow y 20 -> 12"),
    (OLD_PANEL_FILL, NEW_PANEL_FILL, "BG2 panel fill (10,3,19,12) -> (10,2,19,13)"),
    (OLD_PANEL_ROW, NEW_PANEL_ROW, "DrawItemListBgRow y+3 -> y+2"),
    (OLD_WIPE_GUARD, NEW_WIPE_GUARD, "pocket-switch wipe guard < 12 -> < 13"),
]

# Post-conditions: (line, expected count) in the patched file.
EXPECTED_LINES = [
    ("    .itemVerticalPadding = 1,\n", 1),
    ("        .baseBlock = 0x11E,\n", 1),
    ("        .baseBlock = 0x17E,\n", 1),
    ("        .baseBlock = 0x19C,\n", 1),
    ("        .baseBlock = 0x1B4,\n", 1),
    ("        .baseBlock = 0x1C4,\n", 2),
    ("        .baseBlock = 0x230,\n", 7),
    ("        .baseBlock = 0x244,\n", 1),
    ("        .baseBlock = 0x258,\n", 1),
    ("        gSprites[spriteId].y = 140;\n", 1),
    ("        gSprites[spriteId].x2 = 0;\n", 1),
    ("        gSprites[spriteId].y2 = 0;\n", 1),
    ("            12,\n            120,\n", 1),
    ("    FillBgTilemapBufferRect_Palette0(2, 11, 10, 2, 19, 13);\n", 1),
    ("    FillBgTilemapBufferRect_Palette0(2, 17, 10, y + 2, 19, 1);\n", 1),
    ("        if (tPocketSwitchTimer < 13)\n", 1),
]

# Old values that must be gone (as .baseBlock lines / exact strings).
GONE_LINES = [
    "    .itemVerticalPadding = 2,\n",
    "        .baseBlock = 0x10B,\n",
    "        .baseBlock = 0x16B,\n",
    "        .baseBlock = 0x189,\n",
    "        .baseBlock = 0x1A1,\n",
    "        .baseBlock = 0x1B1,\n",
    "        .baseBlock = 0x21D,\n",
    "        .baseBlock = 0x231,\n",
    "        .baseBlock = 0x245,\n",
    "        gSprites[spriteId].y = 136;\n",
    "    FillBgTilemapBufferRect_Palette0(2, 11, 10, 3, 19, 12);\n",
    "    FillBgTilemapBufferRect_Palette0(2, 17, 10, y + 3, 19, 1);\n",
    "        if (tPocketSwitchTimer < 12)\n",
]

# The six persistent BG windows (sDefaultBagWindows) after the fix:
# name -> (width, height, baseBlock). They must be pairwise disjoint
# and all below 0x300 (BG0/BG1 share charBaseIndex 0, 768 tiles).
PERSISTENT_WINDOWS = {
    "WIN_ITEM_LIST": (19, 13, 0x27),
    "WIN_DESCRIPTION": (24, 4, 0x11E),
    "WIN_TMHM_INFO_ICONS": (5, 6, 0x17E),
    "WIN_TMHM_INFO": (4, 6, 0x19C),
    "WIN_POCKET_NAME": (8, 2, 0x1B4),
    "WIN_MESSAGE": (27, 4, 0x1C4),
}

WINDOW_RE = re.compile(
    r"\[(WIN_[A-Z_]+)\] = \{\n"
    r"(?:[^\}]*?)"
    r"\.width = (\d+),\n"
    r"\s*\.height = (\d+),\n"
    r"(?:[^\}]*?)"
    r"\.baseBlock = 0x([0-9A-Fa-f]+),\n",
    re.DOTALL,
)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, count: int,
                  label: str) -> str:
    found = content.count(old)
    if found != count:
        raise SystemExit(
            "Patch safety check failed: expected "
            f"'{label}' exactly {count}x, found {found} -- the tree "
            "is not in the expected post-Slice-2 state")
    print(f"[OK] {label} (x{count})")
    return content.replace(old, new, count)


def check_windows_disjoint(content: str) -> None:
    """Parse the persistent windows out of the patched file and
    verify their tile ranges are pairwise disjoint and < 0x300."""
    found = {}
    for match in WINDOW_RE.finditer(content):
        name, width, height, base = match.groups()
        if name in PERSISTENT_WINDOWS:
            found[name] = (int(width), int(height), int(base, 16))
    missing = set(PERSISTENT_WINDOWS) - set(found)
    if missing:
        raise SystemExit(
            "Post-condition failed: could not parse persistent "
            f"windows {sorted(missing)} from {TARGET}")
    for name, expected in PERSISTENT_WINDOWS.items():
        if found[name] != expected:
            raise SystemExit(
                "Post-condition failed: "
                f"{name} is {found[name]}, expected {expected}")
    ranges = sorted(
        (base, base + width * height, name)
        for name, (width, height, base) in found.items())
    for (start1, end1, name1), (start2, end2, name2) in zip(ranges, ranges[1:]):
        if end1 > start2:
            raise SystemExit(
                "Post-condition failed: tile ranges overlap: "
                f"{name1} 0x{start1:X}..0x{end1 - 1:X} vs {name2} "
                f"0x{start2:X}..0x{end2 - 1:X}")
    if ranges[-1][1] > 0x300:
        raise SystemExit(
            "Post-condition failed: persistent windows exceed "
            f"0x300 tiles (max end 0x{ranges[-1][1]:X})")
    print("[OK] Persistent windows pairwise disjoint, max tile "
          f"0x{ranges[-1][1] - 1:X} < 0x300 (BG0/BG1 blocks 0-2)")


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)

    # --- already applied / partial state -------------------------------
    if MARKER in content:
        padding_ok = "    .itemVerticalPadding = 1,\n" in content
        icon_ok = "        gSprites[spriteId].y = 140;\n" in content
        if padding_ok and icon_ok:
            print("SKIP: Bag layout fix already applied "
                  "(EDU_BAG_LAYOUT_173 present, padding 1, icon "
                  "at (220, 140))")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present but padding/icon state is "
            "incomplete -- restore the tree and re-apply from a "
            "clean state")

    # --- chain order: SwSh Bag Slices 1 and 2 must be applied ---------
    for marker in (MARKER_SLICE1, MARKER_SLICE2):
        if marker not in content:
            raise SystemExit(
                "Chain order check failed: the SwSh Bag "
                f"'{marker}' is not applied in {TARGET}. Apply "
                "apply_edu_bag_swsh_slice1.py and "
                "apply_edu_bag_swsh_slice2.py first; this script "
                "runs right after the Bag steps")
    print("[OK] Chain order: SwSh Bag Slices 1 and 2 applied")

    # --- anchors: exact counts -----------------------------------------
    patched = content
    for old, new, label in BLOCK_EDITS:
        patched = replace_exact(patched, old, new, 1, label)
    for old, new, count, label in COUNTED_BASEBLOCKS:
        patched = replace_exact(patched, old, new, count,
                                f"{label}: baseBlock -> {new.strip()}")

    # --- post-conditions ------------------------------------------------
    for line, expected in EXPECTED_LINES:
        found = patched.count(line)
        if found != expected:
            raise SystemExit(
                "Post-condition failed: expected "
                f"{line.strip()!r} exactly {expected}x, found "
                f"{found}")
    for line in GONE_LINES:
        if line in patched:
            raise SystemExit(
                "Post-condition failed: old value still present: "
                f"{line.strip()!r}")
    if patched.count(MARKER) != 4:
        raise SystemExit(
            "Post-condition failed: fix marker "
            f"{MARKER} must occur exactly 4x (one per comment "
            f"site: padding, list window, icon, arrow), found "
            f"{patched.count(MARKER)}")
    print("[OK] All 15 edits applied; old values gone; marker x4")
    check_windows_disjoint(patched)

    if dry_run:
        print("DRY-RUN OK: 15/15 anchors match with expected "
              "counts; nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied Bag layout fix (1.7.3): 1 file, 15 edits "
          "(padding 2->1, list 19x12@(10,3)->19x13@(10,2), "
          "baseBlock cascade +19, icon (220,136)->(220,140) + "
          "x2/y2=0, up arrow 20->12, BG2 panel follows)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix the Bag layout for 1.7.3 (runs right after "
                    "the SwSh Bag steps).")
    parser.add_argument("--repo", default=".",
                        help="path to the upstream tree (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors only, write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
