#!/usr/bin/env python3
r"""Bag pocket indicators: shift 1 tile left (Q6 option (b), 1.7.4).

Why: the pocket indicator squares sit on BG2 tile row 2 at
``tabX = (x * 2) + 2`` in the pin state, i.e. tiles (2,4,6,8,10).
The rightmost marker at (10,2) is covered in the default open
state: the cursor arrow (``BagMenu_PrintCursorAtPos``,
``WIN_ITEM_LIST`` tilemapLeft 10, top 2) and the HM icon (row 0,
px x 82..97, y 16..31) both sit on top of it. Reopening the Bag
with the cursor on row 0 is the default state, not a corner case.
Decision Q6 (b), in
grafica-18/scratch-bugs-173/VERIFICACAO-CORRECOES-JIM-173.md
section 4.4: move the indicators 1 tile left instead of redrawing
the bag layout (which is what D-173-011 would have done -- this
1-line fix makes that script unnecessary).

Correction to section 4.4 (found during the CI #117 diagnosis):
the covered marker at tile 10 is the KEYITEMS marker (pocket 4),
not Berries (pocket 3, tile 8 in the pin state). The geometric
fact -- the rightmost marker is covered -- is unchanged; only
the pocket name was wrong. ``BERRIES_POCKET = 3``,
``KEYITEMS_POCKET = 4`` (``include/constants/item.h``).

What it does (1 edit, 1 file, pin-state trees only)
---------------------------------------------------
``src/item_menu.c`` -- ``DrawPocketIndicatorSquare``:

    u8 tabX = (x * 2) + 2;
      ->  u8 tabX = (x * 2) + 1;

The markers move from (2,4,6,8,10) to (1,3,5,7,9), same row,
same spacing, 8 px left -- imperceptible, and it *removes* a
step from the chain instead of adding one.

Why (b) is safe, by geometry (evidence in section 4.4 of the
verification report; re-checked by this script's post-conditions):

  * The pocket-switch fill and wipe both start at tile x=10
    (``FillBgTilemapBufferRect_Palette0(2, 11, 10, 2, 19, 13)``
    and ``(2, 17, 10, y + 2, 19, 1)`` after the bag layout fix):
    the new rightmost marker is at x=9, outside both.
  * BG2 tile row 2 is uniformly tile 3 for x 0..29 -- no tab art
    to realign.
  * ``WIN_POCKET_NAME`` occupies rows 0-1, the indicators row 2.
  * The left pocket-switch arrow at (16,12), 16x16, does not
    touch marker 1 (x 8..15, active square x 9..14 -- 1 px spare).

Chain-order correction (CI #117, 2026-12-11) -- READ THIS FIRST
--------------------------------------------------------------
The v1 (SHA ``c403900a…``) of this script failed CI run #117
with::

    FAIL: Patch safety check failed: expected
    DrawPocketIndicatorSquare with 'tabX = (x * 2) + 2' exactly
    once, found 0 -- the tree is not in the expected post-bag-fix
    state

Root cause: the workflow runs ``apply_edu_fix_bag_header_16.py``
("Fix Bag header framing v1.6", step 19) BEFORE this script
(step 21), and the header fix already rewrites
``DrawPocketIndicatorSquare`` to ``tabX = (x * 2) + 0`` -- tiles
(0,2,4,6,8), centre 36, the closest tile-aligned centre to the
backpack centre (40), right edge aligned with the window at 72.
The Q6 verification (section 4.4) and the v1 gate (Q1-Q7 PASS)
were both run against trees WITHOUT the header fix -- section
4.4 cites the pin, and v1's docstring claimed "the pin matches
the post-fix tree", which is only true for the Bag fix in
isolation, not for the full CI chain.

In the chained tree the Q6 defect does NOT exist: the rightmost
(KEYITEMS) marker is at tile 8 (px 64..71), clear of the cursor
arrow (tile 10, px 80+) and of the HM icon (px 82..97), and all
markers are left of the fill/wipe rects (x=10). Shifting +0 -> +1
would implement Q6b's literal target (1,3,5,7,9) but would UNDO
the v1.6 header fix's deliberate centring (centre 36 -> 44,
right edge 72 -> 80) -- so it is NOT done. The v1 script is
therefore fixed to be state-aware:

  * ``tabX = (x * 2) + 2`` (pin state, no header fix) -> apply
    the +2 -> +1 shift (original Q6b path, unchanged).
  * ``tabX = (x * 2) + 0`` (post-header-fix state, the real CI
    chain) -> verify the (0,2,4,6,8) geometry with the same
    rigor and SKIP with exit 0, writing nothing. Q6's intent
    (rightmost marker uncovered in the default open state) is
    already satisfied; the header design is preserved.
  * ``tabX = (x * 2) + 1`` + marker present -> already applied,
    SKIP (unchanged).
  * Anything else -> FAIL loudly, as before.

Moving this step before the header fix is NOT an alternative:
the header fix's ``replace_exact`` expects ``tabX = (x * 2) + 2``
and would fail on a +1 tree.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The Bag layout fix must already be applied (marker
    ``EDU_BAG_LAYOUT_173`` in ``src/item_menu.c``). This script
    runs right after ``apply_fix_bag_173.py``; on a tree without
    it the script exits 1. (The ``DrawPocketIndicatorSquare``
    function itself is byte-identical before and after the bag
    fix -- but the geometric safety claim depends on the post-fix
    fill/wipe rects starting at x=10.)
  * The ``DrawPocketIndicatorSquare`` function span must occur
    exactly once, in one of the two known states (+2 or +0).
  * The pocket-switch fill/wipe rects must start at tile x=10
    (post-bag-fix state).
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_bag_indicators_q6b_174.py [--check | --dry-run |
       --apply] [--report PATH] --repo <repo>
  --check:   verify anchors and chain order only, write nothing.
  --dry-run: verify anchors and run all post-conditions in memory,
             write nothing.
  --apply:   apply the fix (also the default with no mode flag).
  --report:  write a short text report to PATH (default: none).
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: immediately after ``apply_fix_bag_173.py``
  (the 1.7.3 Bag layout fix). The 1.7.4 candidate
  ``apply_fix_bag_indicators_menu_173.py`` calls
  ``DrawPocketIndicatorSquare`` and inherits the new positions
  automatically.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_BAG_INDICATORS_Q6B_174"
MARKER_BAG_LAYOUT = "EDU_BAG_LAYOUT_173"

TARGET = "src/item_menu.c"

# Pocket-switch fill / wipe rects after the bag layout fix: both
# start at tile x=10. The new rightmost indicator is at x=9.
FILL_RECT = "FillBgTilemapBufferRect_Palette0(2, 11, 10, 2, 19, 13);"
WIPE_RECT = "FillBgTilemapBufferRect_Palette0(2, 17, 10, y + 2, 19, 1);"

# Geometry of the covering elements (section 4.4 evidence,
# re-verified against include/constants/item.h: BERRIES_POCKET=3,
# KEYITEMS_POCKET=4 -- the covered marker at tile 10 is KEYITEMS).
CURSOR_ARROW_TILE_X = 10   # WIN_ITEM_LIST tilemapLeft 10
HM_ICON_PX_X = (82, 97)    # row 0, px x 82..97
LEFT_ARROW_PX = (16, 31)   # pocket-switch arrow at (16,12), 16x16
FILL_WIPE_START_TILE_X = 10
TILE_PX = 8

OLD_FN = (
    "static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)\n"
    "{\n"
    "    u8 tabX = (x * 2) + 2;\n"
    "    if (!isCurrentPocket)\n"
    "        FillBgTilemapBufferRect_Palette0(2, 0x1017, tabX, 2, 1, 1);\n"
    "    else\n"
    "        FillBgTilemapBufferRect_Palette0(2, 0x102B, tabX, 2, 1, 1);\n"
    "    ScheduleBgCopyTilemapToVram(2);\n"
    "}\n"
)

# Post-header-fix state (step 19, apply_edu_fix_bag_header_16.py):
# tabX = (x * 2) + 0, markers (0,2,4,6,8). Exact span, copied from
# the reproduced CI chain (pin ff218fc + steps 6-20).
FN_HEADER = (
    "static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)\n"
    "{\n"
    "    // Generations (v1.6, fix-bag-header): tabs move left with the\n"
    "    // header, (x*2)+2 -> (x*2)+0: tiles 0,2,4,6,8, x 0..72,\n"
    "    // centre 36 (closest tile-aligned centre to the backpack\n"
    "    // centre 40; right edge aligned with the window at 72).\n"
    "    u8 tabX = (x * 2) + 0;\n"
    "    if (!isCurrentPocket)\n"
    "        FillBgTilemapBufferRect_Palette0(2, 0x1017, tabX, 2, 1, 1);\n"
    "    else\n"
    "        FillBgTilemapBufferRect_Palette0(2, 0x102B, tabX, 2, 1, 1);\n"
    "    ScheduleBgCopyTilemapToVram(2);\n"
    "}\n"
)

NEW_FN = (
    "static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)\n"
    "{\n"
    "    // [EDU_BAG_INDICATORS_Q6B_174] Indicadores 1 tile a esquerda\n"
    "    // (1.7.4, decisao Q6 opcao (b)): tabX (x*2)+2 -> (x*2)+1.\n"
    "    // Os marcadores estavam em (2,4,6,8,10) na linha 2 do BG2\n"
    "    // e o de KEYITEMS (10,2) ficava coberto pela seta do cursor\n"
    "    // e pelo icone HM no estado padrao de abertura. Em\n"
    "    // (1,3,5,7,9) ficam fora do fill e do wipe da troca de aba\n"
    "    // (ambos comecam em x=10) e a 1 px da seta esquerda.\n"
    "    u8 tabX = (x * 2) + 1;\n"
    "    if (!isCurrentPocket)\n"
    "        FillBgTilemapBufferRect_Palette0(2, 0x1017, tabX, 2, 1, 1);\n"
    "    else\n"
    "        FillBgTilemapBufferRect_Palette0(2, 0x102B, tabX, 2, 1, 1);\n"
    "    ScheduleBgCopyTilemapToVram(2);\n"
    "}\n"
)

# Pockets are 0..4 (ITEMS, POKEBALLS, TMHM, BERRIES, KEYITEMS).
NUM_POCKETS = 5


def fail(msg: str) -> None:
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        fail(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def check_chain_marker(content: str) -> None:
    """Chain order: the Bag layout fix must already be applied."""
    if MARKER_BAG_LAYOUT not in content:
        fail(
            "Chain order check failed: the Bag layout fix "
            f"'{MARKER_BAG_LAYOUT}' is not applied in {TARGET}. "
            "Apply apply_fix_bag_173.py first; this script runs "
            "immediately after it")
    print("[OK] Chain order: Bag layout fix applied "
          f"({MARKER_BAG_LAYOUT} present)")


def check_fill_wipe_rects(content: str) -> None:
    """Pocket-switch fill/wipe rects must start at tile x=10."""
    for rect, label in ((FILL_RECT, "pocket-switch fill"),
                        (WIPE_RECT, "pocket-switch wipe")):
        if content.count(rect) != 1:
            fail(
                "Geometric precondition failed: expected the "
                f"{label} rect starting at tile x=10 exactly once "
                f"({rect!r}), found {content.count(rect)} -- the "
                "tree is not in the expected post-bag-fix state")
    print("[OK] Pocket-switch fill/wipe rects start at tile x=10 "
          "(post-bag-fix state)")


def detect_state(content: str) -> str:
    """Return 'plus2' (pin state), 'plus0' (post-header-fix state)
    or 'plus1' (already applied). Raises SystemExit otherwise."""
    n_old = content.count(OLD_FN)
    n_header = content.count(FN_HEADER)
    n_new = content.count(NEW_FN)
    if n_new == 1 and n_old == 0 and n_header == 0:
        return "plus1"
    if n_old == 1 and n_header == 0 and n_new == 0:
        return "plus2"
    if n_header == 1 and n_old == 0 and n_new == 0:
        return "plus0"
    fail(
        "Patch safety check failed: DrawPocketIndicatorSquare is "
        "in an unknown state -- expected exactly one of "
        "'tabX = (x * 2) + 2' (pin), 'tabX = (x * 2) + 0' "
        "(post-header-fix) or 'tabX = (x * 2) + 1' (applied); "
        f"found +2 x{n_old}, +0 x{n_header}, +1 x{n_new}")


def check_geometry_post(patched: str) -> None:
    """Post-conditions on the patched text, including the geometry
    claim: every new marker x (1,3,5,7,9) is left of the fill/wipe
    rects (x=10)."""
    if patched.count(NEW_FN) != 1 or OLD_FN in patched:
        fail("Post-condition failed: new function must occur "
             "exactly once and the old span must be gone")
    if patched.count(MARKER) != 1:
        fail("Post-condition failed: fix marker must occur exactly "
             f"once, found {patched.count(MARKER)}")
    if patched.count("u8 tabX = (x * 2) + 1;") != 1:
        fail("Post-condition failed: 'tabX = (x * 2) + 1' must "
             "occur exactly once")
    if patched.count("u8 tabX = (x * 2) + 2;") != 0:
        fail("Post-condition failed: old 'tabX = (x * 2) + 2' "
             "still present")
    new_xs = [(x * 2) + 1 for x in range(NUM_POCKETS)]
    if max(new_xs) >= 10:
        fail("Post-condition failed: rightmost indicator "
             f"x={max(new_xs)} reaches the fill/wipe rects (x=10)")
    print("[OK] New indicator columns "
          f"{new_xs}, all < 10 (fill/wipe start) -- geometry holds")


def check_geometry_header_state() -> None:
    """Geometry of the post-header-fix state, markers (0,2,4,6,8):
    the Q6 defect (rightmost marker covered) must already be
    absent, otherwise skipping would hide a real defect."""
    header_xs = [(x * 2) + 0 for x in range(NUM_POCKETS)]
    rightmost_px = (max(header_xs) * TILE_PX,
                    max(header_xs) * TILE_PX + TILE_PX - 1)
    if max(header_xs) >= FILL_WIPE_START_TILE_X:
        fail("Header-state geometry failed: rightmost indicator "
             f"x={max(header_xs)} reaches the fill/wipe rects "
             f"(x={FILL_WIPE_START_TILE_X})")
    if rightmost_px[1] >= CURSOR_ARROW_TILE_X * TILE_PX:
        fail("Header-state geometry failed: rightmost indicator "
             f"px {rightmost_px} reaches the cursor arrow "
             f"(tile {CURSOR_ARROW_TILE_X}, px "
             f"{CURSOR_ARROW_TILE_X * TILE_PX}+)")
    if rightmost_px[1] >= HM_ICON_PX_X[0]:
        fail("Header-state geometry failed: rightmost indicator "
             f"px {rightmost_px} reaches the HM icon "
             f"(px x {HM_ICON_PX_X[0]}..{HM_ICON_PX_X[1]})")
    marker0_px = (0, TILE_PX - 1)
    if marker0_px[1] >= LEFT_ARROW_PX[0]:
        fail("Header-state geometry failed: marker 0 px "
             f"{marker0_px} reaches the left pocket-switch arrow "
             f"(px x {LEFT_ARROW_PX[0]}..{LEFT_ARROW_PX[1]})")
    print("[OK] Header-state indicator columns "
          f"{header_xs}: rightmost px {rightmost_px} clear of the "
          f"cursor arrow (px {CURSOR_ARROW_TILE_X * TILE_PX}+) and "
          f"the HM icon (px {HM_ICON_PX_X[0]}+); marker 0 px "
          f"{marker0_px} clear of the left arrow "
          f"(px {LEFT_ARROW_PX[0]}+) -- Q6 defect already absent")


def write_report(path: Path, result: str, lines: list[str]) -> None:
    path.write_text(
        "Q6 option (b) -- bag pocket indicators 1 tile left (1.7.4)\n"
        f"result: {result}\n"
        + "".join(line + "\n" for line in lines),
        encoding="utf-8", newline="\n")
    print(f"[OK] Report written to {path}")


def patch(root: Path, mode: str, report: str | None) -> str:
    content = read_text(root, TARGET)
    notes: list[str] = []

    # --- already applied ----------------------------------------------
    if MARKER in content:
        if content.count(NEW_FN) == 1 and OLD_FN not in content:
            print("SKIP: Bag pocket indicators already shifted "
                  "(EDU_BAG_INDICATORS_Q6B_174 present, "
                  "tabX = (x * 2) + 1)")
            if report:
                write_report(Path(report), "SKIPPED",
                             ["marker present, new function in place"])
            return "SKIPPED"
        fail(
            "Partial/corrupt state: marker "
            f"{MARKER} present but the new function is not in "
            "place exactly once -- restore the tree and re-apply "
            "from a clean state")

    # --- chain order + state detection ---------------------------------
    check_chain_marker(content)
    state = detect_state(content)
    check_fill_wipe_rects(content)

    if state == "plus0":
        # Post-header-fix state (the real CI chain): the Q6 defect
        # is already absent and the header centring is deliberate.
        # Verify the geometry, then skip without writing anything.
        print("[OK] State: post-header-fix "
              "(DrawPocketIndicatorSquare tabX = (x * 2) + 0, "
              "markers (0,2,4,6,8)) -- v1.6 header fix already ran")
        check_geometry_header_state()
        print("SKIP: Q6 defect already absent in the post-header-fix "
              "state (rightmost marker at tile 8, clear of cursor "
              "arrow / HM icon); shifting +0 -> +1 would undo the "
              "v1.6 header centring (centre 36 -> 44) -- nothing "
              "written (CI #117 correction)")
        if report:
            write_report(Path(report), "SKIPPED-HEADER-FIX",
                         ["post-header-fix state (tabX +0)",
                          "markers (0,2,4,6,8), geometry verified",
                          "Q6 defect already absent, nothing written"])
        return "SKIPPED-HEADER-FIX"

    # --- plus2: original Q6b path --------------------------------------
    print("[OK] State: pin state "
          "(DrawPocketIndicatorSquare tabX = (x * 2) + 2, "
          "markers (2,4,6,8,10))")

    if mode == "check":
        print("CHECK OK: chain order + anchors match; nothing was "
              "written")
        if report:
            write_report(Path(report), "CHECK OK",
                         ["chain order OK (EDU_BAG_LAYOUT_173)",
                          "DrawPocketIndicatorSquare anchor x1 (+2)",
                          "fill/wipe rects start at x=10"])
        return "CHECK OK"

    patched = content.replace(OLD_FN, NEW_FN, 1)
    check_geometry_post(patched)
    notes = ["DrawPocketIndicatorSquare: tabX (x*2)+2 -> (x*2)+1",
             "new indicator columns (1,3,5,7,9), all < 10"]

    if mode == "dry-run":
        print("DRY-RUN OK: anchor + geometry post-conditions pass; "
              "nothing was written")
        if report:
            write_report(Path(report), "DRY-RUN OK", notes)
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied Q6 option (b) (1.7.4): 1 file, 1 edit "
          "(DrawPocketIndicatorSquare tabX +2 -> +1; indicators "
          "(2,4,6,8,10) -> (1,3,5,7,9))")
    if report:
        write_report(Path(report), "APPLIED", notes)
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Q6 option (b) (1.7.4): shift the Bag pocket "
                    "indicator squares 1 tile left so the rightmost "
                    "marker is no longer covered by the cursor "
                    "arrow / HM icon. Runs immediately after "
                    "apply_fix_bag_173.py. State-aware since the "
                    "CI #117 correction: on a post-header-fix tree "
                    "(tabX +0) it verifies the geometry and skips.")
    parser.add_argument("--repo", default=".",
                        help="path to the upstream tree (default: .)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                      help="verify chain order and anchors only, "
                           "write nothing")
    mode.add_argument("--dry-run", action="store_true",
                      help="verify anchors and post-conditions in "
                           "memory, write nothing")
    mode.add_argument("--apply", action="store_true",
                      help="apply the fix (also the default)")
    parser.add_argument("--report", default=None,
                        help="write a short text report to PATH")
    args = parser.parse_args(argv)
    run_mode = "check" if args.check else (
        "dry-run" if args.dry_run else "apply")
    result = patch(Path(args.repo), run_mode, args.report)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
