#!/usr/bin/env python3
r"""Bag follow-up fix: pocket indicator squares + context menu overlap (1.7.3).

Why: Eduardo testing the 1.7.3 build on mGBA, 2026-12-10 21:43-21:44 BRT.

  BUG 1 -- Pocket indicator squares only appear on pocket switch.
  The five little squares under the pocket name (one per pocket,
  the current one highlighted) are drawn by
  DrawPocketIndicatorSquare(pocket, isCurrent). At open, the Bag
  setup state machine (SetupBagMenu, case 13) calls it exactly
  ONCE, for the current pocket only. The other four squares are
  never drawn until a pocket switch: SwitchBagPocket draws
  old=FALSE + new=TRUE. So a freshly opened Bag shows a single
  square; each sideways switch reveals one more. Video evidence:
  grafica-18/scratch-bugs-173/video-edu/TRANSCRICAO-BOLSA.md and
  frames in video-edu/frames-bolsa/ (f_01: 1 square on POKE BOLAS;
  f_16: 5 squares after switching to TMs e HMs).
  Fix: draw all five squares at open (case 13), FALSE for the
  other pockets, TRUE for the current one.

  BUG 2 -- Item icon on top of the context menu; menu over the
  description. When an item is selected (BLASTOISINITE in the
  report) the action menu USAR / DAR / DESCARTAR / CANCELAR opens
  as ITEMWIN_2x2: BG1, tilemapLeft 15, tilemapTop 15, 14x4 tiles,
  i.e. x 120..232, y 120..152. Two overlaps, both measured:
  (a) The item icon sprite sits at (220, 140), 24x24, i.e.
  x 208..232, y 128..152 -- inside the menu's rectangle -- with
  OAM priority 0, same as the BG1 windows, and on a priority tie
  sprites win. So the icon draws ON TOP of the menu and covers
  the right end of "CANCELAR" (capture
  ~/workspace/user/media_library/image/image-6096ab50.png).
  In vanilla this could not happen: the icon was at (24, 88),
  far from every popup. It is a regression of the SwSh layout,
  which moved the icon to (220, 140) in the 1.7.3 layout fix.
  (b) The description window WIN_DESCRIPTION is (1, 15) 24x4,
  i.e. x 8..200, y 120..152. The menu (x 120..232) covers its
  right ~80 px. The "X esta selecionado." text is short enough
  to fit left of the menu for short names, but for long names
  (CHARIZARDITE X, 13 chars) the first line runs under the menu.
  Fix: (a) hide the icon (and the scroll arrows, which would
  otherwise sit on the menu's edge) in OpenContextMenu, and
  bring them back in ReturnToItemList -- the single funnel every
  return-to-list path goes through (cancel, toss/sell/register
  completion, error messages); the list-rebuild paths re-add a
  fresh visible icon through BagMenu_MoveCursorCallback, so the
  re-show there is a no-op for them. The hide covers every
  popup chain that starts at the context menu (quantity,
  Yes/No, ...), because control only returns to the list
  handler after the whole chain completes. (b) move the four
  context-menu windows up 4 tiles (1x1 17->13, 1x2 15->11,
  2x2 15->11, 2x3 13->9) so their bottom edge (tile row 15,
  y=120) meets the description window's top instead of covering
  it. Trade-off, measured and accepted: while the menu is open
  it covers the bottom two rows of the item list instead (the
  list is inactive then, and this is the same kind of overlap
  the vanilla menu already had with the description).

Deliberately NOT changed: ITEMWIN_YESNO_LOW (24,15) and
ITEMWIN_QUANTITY (24,17) keep their positions -- they open
after the context menu closes, the icon stays hidden through
them (same funnel), and they overlap the description/message
window by only 8 px (x 192..200), under one character of
left-aligned text. Message windows opened straight from the
list handler (DisplayItemMessage, e.g. "There's nothing to
sort!") also keep the icon visible over their right edge --
pre-existing wart, same 8 px, not reported by Eduardo.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The SwSh Bag Slices 1 and 2 and the 1.7.3 Bag layout fix
    (apply_fix_bag_173.py) must already be applied. Markers
    "SWSH BAG SLICE 1" / "SWSH BAG SLICE 2" / "EDU_BAG_LAYOUT_173"
    in src/item_menu.c. This script is a follow-up to them; on a
    tree without them it exits 1. It runs right after
    apply_fix_bag_173.py in the workflow.
  * Every anchor must occur exactly the expected number of times.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_bag_indicators_menu_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: right after apply_fix_bag_173.py.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_BAG_INDICATORS_173"
MARKER_LAYOUT = "EDU_BAG_LAYOUT_173"
MARKER_SLICE1 = "SWSH BAG SLICE 1"
MARKER_SLICE2 = "SWSH BAG SLICE 2"

TARGET = "src/item_menu.c"

# --- E1: draw all 5 pocket indicator squares at open ------------------
OLD_CASE13 = (
    "    case 13:\n"
    "        PrintPocketNames(gPocketNamesStringsTable[gBagPosition.pocket], 0);\n"
    "        CopyPocketNameToWindow(0);\n"
    "        DrawPocketIndicatorSquare(gBagPosition.pocket, TRUE);\n"
    "        gMain.state++;\n"
    "        break;\n"
)
NEW_CASE13 = (
    "    case 13:\n"
    "        PrintPocketNames(gPocketNamesStringsTable[gBagPosition.pocket], 0);\n"
    "        CopyPocketNameToWindow(0);\n"
    "        // [EDU_BAG_INDICATORS_173] Draw ALL pocket indicator\n"
    "        // squares at open (1.7.3). Before, only the current\n"
    "        // pocket's square was drawn here; the other four only\n"
    "        // appeared after a pocket switch (SwitchBagPocket draws\n"
    "        // old=FALSE + new=TRUE), so a freshly opened Bag showed\n"
    "        // a single square under the pocket name. Pocket indices\n"
    "        // are ITEMS 0, BALLS 1, TMHM 2, BERRIES 3, KEYITEMS 4.\n"
    "        DrawPocketIndicatorSquare(ITEMS_POCKET, gBagPosition.pocket == ITEMS_POCKET);\n"
    "        DrawPocketIndicatorSquare(BALLS_POCKET, gBagPosition.pocket == BALLS_POCKET);\n"
    "        DrawPocketIndicatorSquare(TMHM_POCKET, gBagPosition.pocket == TMHM_POCKET);\n"
    "        DrawPocketIndicatorSquare(BERRIES_POCKET, gBagPosition.pocket == BERRIES_POCKET);\n"
    "        DrawPocketIndicatorSquare(KEYITEMS_POCKET, gBagPosition.pocket == KEYITEMS_POCKET);\n"
    "        gMain.state++;\n"
    "        break;\n"
)

# --- E2-E5: context menu windows up 4 tiles ---------------------------
# (template name, old top, new top, left, width, height)
CONTEXT_MENUS = [
    ("ITEMWIN_1x1", 17, 13, 22, 7, 2),
    ("ITEMWIN_1x2", 15, 11, 22, 7, 4),
    ("ITEMWIN_2x2", 15, 11, 15, 14, 4),
    ("ITEMWIN_2x3", 13, 9, 15, 14, 6),
]


def _menu_template(name: str, top: int, left: int, width: int,
                   height: int, comment: bool) -> str:
    lines = [
        f"    [{name}] = {{\n",
        "        .bg = 1,\n",
        f"        .tilemapLeft = {left},\n",
    ]
    if comment:
        lines += [
            "        // [EDU_BAG_INDICATORS_173] Menu up 4 tiles\n"
            "        // (1.7.3): its bottom edge (tile row 15,\n"
            "        // y=120) now meets the description window's\n"
            "        // top instead of covering the description\n"
            "        // text (and the item icon's square).\n",
        ]
    lines += [
        f"        .tilemapTop = {top},\n",
        f"        .width = {width},\n",
        f"        .height = {height},\n",
        "        .paletteNum = 15,\n",
        "        .baseBlock = 0x230,\n",
        "    },\n",
    ]
    return "".join(lines)


# --- E6: hide icon + scroll arrows when the context menu opens -------
OLD_CONTEXT_TAIL = (
    "    if (gBagMenu->contextMenuNumItems == 1)\n"
    "        PrintContextMenuItems(BagMenu_AddWindow(ITEMWIN_1x1));\n"
    "    else if (gBagMenu->contextMenuNumItems == 2)\n"
    "        PrintContextMenuItems(BagMenu_AddWindow(ITEMWIN_1x2));\n"
    "    else if (gBagMenu->contextMenuNumItems == 4)\n"
    "        PrintContextMenuItemGrid(BagMenu_AddWindow(ITEMWIN_2x2), 2, 2);\n"
    "    else\n"
    "        PrintContextMenuItemGrid(BagMenu_AddWindow(ITEMWIN_2x3), 2, 3);\n"
    "}\n"
)
NEW_CONTEXT_TAIL = (
    "    if (gBagMenu->contextMenuNumItems == 1)\n"
    "        PrintContextMenuItems(BagMenu_AddWindow(ITEMWIN_1x1));\n"
    "    else if (gBagMenu->contextMenuNumItems == 2)\n"
    "        PrintContextMenuItems(BagMenu_AddWindow(ITEMWIN_1x2));\n"
    "    else if (gBagMenu->contextMenuNumItems == 4)\n"
    "        PrintContextMenuItemGrid(BagMenu_AddWindow(ITEMWIN_2x2), 2, 2);\n"
    "    else\n"
    "        PrintContextMenuItemGrid(BagMenu_AddWindow(ITEMWIN_2x3), 2, 3);\n"
    "    // [EDU_BAG_INDICATORS_173] Hide the item icon and the\n"
    "    // scroll arrows while the context menu is open (1.7.3).\n"
    "    // The icon sits at (220, 140) with priority 0, i.e. on\n"
    "    // top of the BG1 menu window -- in the 1.7.2 build it\n"
    "    // covered the right end of \"CANCELAR\". Both come back in\n"
    "    // ReturnToItemList, the single funnel back to the plain\n"
    "    // list, so every popup chain that starts here (quantity,\n"
    "    // Yes/No, ...) keeps them hidden until the list is\n"
    "    // active again.\n"
    "    {\n"
    "        u8 iconSpriteId = gBagMenu->spriteIds[ITEMMENUSPRITE_ITEM + (gBagMenu->itemIconSlot ^ 1)];\n"
    "        if (iconSpriteId != SPRITE_NONE)\n"
    "            gSprites[iconSpriteId].invisible = TRUE;\n"
    "    }\n"
    "    BagDestroyPocketScrollArrowPair();\n"
    "}\n"
)

# --- E7: bring the icon back when returning to the list ---------------
OLD_RETURN_HEAD = (
    "static void ReturnToItemList(u8 taskId)\n"
    "{\n"
    "    CreatePocketScrollArrowPair();\n"
    "    CreatePocketSwitchArrowPair();\n"
)
NEW_RETURN_HEAD = (
    "static void ReturnToItemList(u8 taskId)\n"
    "{\n"
    "    // [EDU_BAG_INDICATORS_173] Bring the item icon back\n"
    "    // (1.7.3). OpenContextMenu hides it so it cannot draw\n"
    "    // on top of the menu; this is the single funnel every\n"
    "    // return-to-list path goes through (cancel, toss/sell/\n"
    "    // register completion, error messages). The list-rebuild\n"
    "    // paths re-add a fresh visible icon through\n"
    "    // BagMenu_MoveCursorCallback, so the re-show here is a\n"
    "    // no-op for them. The scroll arrows are already\n"
    "    // recreated by the two Create calls below.\n"
    "    {\n"
    "        u8 iconSpriteId = gBagMenu->spriteIds[ITEMMENUSPRITE_ITEM + (gBagMenu->itemIconSlot ^ 1)];\n"
    "        if (iconSpriteId != SPRITE_NONE)\n"
    "            gSprites[iconSpriteId].invisible = FALSE;\n"
    "    }\n"
    "    CreatePocketScrollArrowPair();\n"
    "    CreatePocketSwitchArrowPair();\n"
)

# Post-conditions: (line, expected count) in the patched file.
EXPECTED_LINES = [
    ("        DrawPocketIndicatorSquare(ITEMS_POCKET, gBagPosition.pocket == ITEMS_POCKET);\n", 1),
    ("        DrawPocketIndicatorSquare(BALLS_POCKET, gBagPosition.pocket == BALLS_POCKET);\n", 1),
    ("        DrawPocketIndicatorSquare(TMHM_POCKET, gBagPosition.pocket == TMHM_POCKET);\n", 1),
    ("        DrawPocketIndicatorSquare(BERRIES_POCKET, gBagPosition.pocket == BERRIES_POCKET);\n", 1),
    ("        DrawPocketIndicatorSquare(KEYITEMS_POCKET, gBagPosition.pocket == KEYITEMS_POCKET);\n", 1),
    ("        .tilemapTop = 13,\n", 1),
    ("        .tilemapTop = 11,\n", 3),
    ("        .tilemapTop = 9,\n", 4),
    ("BagDestroyPocketScrollArrowPair();\n", 5),
    ("            gSprites[iconSpriteId].invisible = TRUE;\n", 1),
    ("            gSprites[iconSpriteId].invisible = FALSE;\n", 1),
]

# Old values that must be gone.
GONE_LINES = [
    "        DrawPocketIndicatorSquare(gBagPosition.pocket, TRUE);\n",
]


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
            "is not in the expected post-Bag-fix-173 state")
    print(f"[OK] {label} (x{count})")
    return content.replace(old, new, count)


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)

    # --- already applied / partial state -------------------------------
    if MARKER in content:
        squares_ok = all(
            f"DrawPocketIndicatorSquare({p}, gBagPosition.pocket == {p});" in content
            for p in ("ITEMS_POCKET", "BALLS_POCKET", "TMHM_POCKET",
                      "BERRIES_POCKET", "KEYITEMS_POCKET"))
        hide_ok = "gSprites[iconSpriteId].invisible = TRUE;" in content
        show_ok = "gSprites[iconSpriteId].invisible = FALSE;" in content
        if squares_ok and hide_ok and show_ok:
            print("SKIP: Bag indicators/menu fix already applied "
                  "(EDU_BAG_INDICATORS_173 present, 5 squares, "
                  "icon hide/show)")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present but squares/icon state is "
            "incomplete -- restore the tree and re-apply from a "
            "clean state")

    # --- chain order: Slices 1+2 and the 1.7.3 Bag layout fix ---------
    for marker in (MARKER_SLICE1, MARKER_SLICE2, MARKER_LAYOUT):
        if marker not in content:
            raise SystemExit(
                "Chain order check failed: the SwSh Bag "
                f"'{marker}' is not applied in {TARGET}. Apply "
                "apply_edu_bag_swsh_slice1.py, "
                "apply_edu_bag_swsh_slice2.py and "
                "apply_fix_bag_173.py first; this script runs "
                "right after apply_fix_bag_173.py")
    print("[OK] Chain order: SwSh Bag Slices 1+2 and 1.7.3 layout "
          "fix applied")

    # --- anchors: exact counts -----------------------------------------
    patched = content
    patched = replace_exact(patched, OLD_CASE13, NEW_CASE13, 1,
                            "case 13: draw all 5 indicator squares")
    for name, old_top, new_top, left, width, height in CONTEXT_MENUS:
        old = _menu_template(name, old_top, left, width, height, False)
        new = _menu_template(name, new_top, left, width, height, True)
        patched = replace_exact(patched, old, new, 1,
                                f"{name}: tilemapTop {old_top} -> {new_top}")
    patched = replace_exact(patched, OLD_CONTEXT_TAIL, NEW_CONTEXT_TAIL, 1,
                            "OpenContextMenu: hide icon + scroll arrows")
    patched = replace_exact(patched, OLD_RETURN_HEAD, NEW_RETURN_HEAD, 1,
                            "ReturnToItemList: re-show icon")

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
    if patched.count(MARKER) != 7:
        raise SystemExit(
            "Post-condition failed: fix marker "
            f"{MARKER} must occur exactly 7x (one per comment "
            f"site: case 13, 4 menu templates, hide, show), found "
            f"{patched.count(MARKER)}")
    print("[OK] All 7 edits applied; old values gone; marker x7")

    if dry_run:
        print("DRY-RUN OK: 7/7 anchors match with expected "
              "counts; nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied Bag indicators/menu fix (1.7.3): 1 file, 7 edits "
          "(5 indicator squares at open, 4 context menus up 4 "
          "tiles, icon + scroll arrows hidden in OpenContextMenu, "
          "icon re-shown in ReturnToItemList)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix the Bag pocket indicators and context menu "
                    "overlap for 1.7.3 (runs right after "
                    "apply_fix_bag_173.py).")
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
