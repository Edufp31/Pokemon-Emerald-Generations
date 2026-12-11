#!/usr/bin/env python3
r"""Bag pocket indicators: shift 1 tile left (Q6 option (b), 1.7.4).

Why: the pocket indicator squares sit on BG2 tile row 2 at
``tabX = (x * 2) + 2``, i.e. tiles (2,4,6,8,10). The Berries marker
at (10,2) is covered in the default open state: the cursor arrow
(``BagMenu_PrintCursorAtPos``, ``WIN_ITEM_LIST`` tilemapLeft 10,
top 2) and the HM icon (row 0, px x 82..97, y 16..31) both sit on
top of it. Reopening the Bag on Berries with the cursor on row 0
is the default state, not a corner case. Decision Q6 (b), in
grafica-18/scratch-bugs-173/VERIFICACAO-CORRECOES-JIM-173.md
section 4.4: move the indicators 1 tile left instead of redrawing
the bag layout (which is what D-173-011 would have done -- this
1-line fix makes that script unnecessary).

What it does (1 edit, 1 file)
------------------------------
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

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The Bag layout fix must already be applied (marker
    ``EDU_BAG_LAYOUT_173`` in ``src/item_menu.c``). This script
    runs right after ``apply_fix_bag_173.py``; on a tree without
    it the script exits 1. (The ``DrawPocketIndicatorSquare``
    function itself is byte-identical before and after the bag
    fix -- the pin in
    ``verif-jim-173/base/pin-src/item_menu.c`` matches the
    post-fix tree -- but the geometric safety claim depends on
    the post-fix fill/wipe rects starting at x=10.)
  * The ``DrawPocketIndicatorSquare`` function span must occur
    exactly once, with ``tabX = (x * 2) + 2``.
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

NEW_FN = (
    "static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)\n"
    "{\n"
    "    // [EDU_BAG_INDICATORS_Q6B_174] Indicadores 1 tile a esquerda\n"
    "    // (1.7.4, decisao Q6 opcao (b)): tabX (x*2)+2 -> (x*2)+1.\n"
    "    // Os marcadores estavam em (2,4,6,8,10) na linha 2 do BG2\n"
    "    // e o de Berries (10,2) ficava coberto pela seta do cursor\n"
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


def check_chain_and_anchors(content: str) -> None:
    """Chain order + exact anchors. Raises SystemExit on failure."""
    if MARKER_BAG_LAYOUT not in content:
        fail(
            "Chain order check failed: the Bag layout fix "
            f"'{MARKER_BAG_LAYOUT}' is not applied in {TARGET}. "
            "Apply apply_fix_bag_173.py first; this script runs "
            "immediately after it")
    print("[OK] Chain order: Bag layout fix applied "
          f"({MARKER_BAG_LAYOUT} present)")
    if content.count(OLD_FN) != 1:
        fail(
            "Patch safety check failed: expected "
            "DrawPocketIndicatorSquare with 'tabX = (x * 2) + 2' "
            f"exactly once, found {content.count(OLD_FN)} -- the "
            "tree is not in the expected post-bag-fix state")
    print("[OK] DrawPocketIndicatorSquare anchor matches exactly "
          "(tabX = (x * 2) + 2, x1)")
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

    # --- already applied / partial state -------------------------------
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

    # --- chain order + anchors -----------------------------------------
    check_chain_and_anchors(content)

    if mode == "check":
        print("CHECK OK: chain order + anchors match; nothing was "
              "written")
        if report:
            write_report(Path(report), "CHECK OK",
                         ["chain order OK (EDU_BAG_LAYOUT_173)",
                          "DrawPocketIndicatorSquare anchor x1",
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
                    "indicator squares 1 tile left so the Berries "
                    "marker is no longer covered by the cursor "
                    "arrow / HM icon. Runs immediately after "
                    "apply_fix_bag_173.py.")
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
