#!/usr/bin/env python3
r"""PC box grid back to vanilla geometry (1.7.3).

Why: the SwSh PC Slice 2 moved the box icon grid to Sword/Shield
coordinates -- origin (84, 42), steps 22x23 -- but the box
background (wallpaper) stayed vanilla: drawn on BG2 at tile
(10, 2), 20x18 tiles, interior x 88..232, y 48..152. The grid was
computed against a box that does not exist, so in the 1.7.2 build
column 0 is cut off on the left (icons x 68..100, 12 px left of
the wallpaper edge x=80), row 0 invades the header (icons y
26..58, 22 px above the interior y=48) and there is an empty
band at the bottom. Eduardo reported it on every box
(2026-12-10 16:28 BRT); diagnosis in
grafica-18/scratch-bugs-173/DIAGNOSTICO-PC-173.md.

What it does (1 edit, 1 file)
------------------------------
``src/pokemon_storage_system.c`` -- the 4 grid ``#define``s of the
Slice 2 helper block go back to the vanilla values:

    SWSH_BOX_GRID_X_BASE  84 -> 100
    SWSH_BOX_GRID_Y_BASE  42 -> 44
    SWSH_BOX_GRID_X_STEP  22 -> 24
    SWSH_BOX_GRID_Y_STEP  23 -> 24

Every positioning path (InitBoxMonSprites, CreateBoxMonIconAtPos,
box-change scroll, GetCursorPosition, held-item icons) goes through
the SwSh_GetBoxSlotX/Y helpers, so one change to the 4 defines
moves everything consistently -- and the vanilla ``iconScrollPos``
formula ``(24 * column) + 100`` (untouched by Slice 2) becomes
consistent again. The SwSh visual theme (palettes, side panel,
windows) is untouched; only the grid geometry returns to vanilla,
which was drawn for this wallpaper.

Known measured deviation, deliberately NOT patched: the held-item
icon site adds +10 to the helper (``SwSh_GetBoxSlotX(x) + 10``),
so with vanilla defines it lands at (110 + 24x, 54 + 24y) instead
of the exact vanilla (112 + 24x, 56 + 24y) -- 2 px up-left. The
item icon is drawn on top of a 32x32 mon icon, so 2 px is
invisible; fixing it would be a fifth edit outside the diagnosed
option A.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The SwSh PC Slice 2 must already be applied (marker
    GEN_SWSH_PC_SLICE_2 and the 4 defines with the SwSh values in
    src/pokemon_storage_system.c). This script is a follow-up to
    Slice 2; on a tree without it the script exits 1.
  * The anchor must occur exactly once.
  * All replacements are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_pc_grid_vanilla_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: right after the SwSh PC Slice 2 step (it also
  works after Slice 3 -- Slice 3 does not touch these defines).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MARKER = "EDU_PC_GRID_VANILLA_173"
MARKER_SLICE2 = "GEN_SWSH_PC_SLICE_2"

TARGET = "src/pokemon_storage_system.c"

# The Slice 2 helper block, exactly as apply_edu_pc_swsh_slice2.py
# writes it (comment line + 4 defines). The comment line is part of
# the anchor so the block cannot match anywhere else.
OLD_GRID_BLOCK = (
    "// [GEN_SWSH_PC_SLICE_2] Geometria da grade 6x5 e painel lateral estilo Sword/Shield\n"
    "#define SWSH_BOX_GRID_X_BASE   84\n"
    "#define SWSH_BOX_GRID_Y_BASE   42\n"
    "#define SWSH_BOX_GRID_X_STEP   22\n"
    "#define SWSH_BOX_GRID_Y_STEP   23\n"
)

NEW_GRID_BLOCK = (
    "// [GEN_SWSH_PC_SLICE_2] Geometria da grade 6x5 e painel lateral estilo Sword/Shield\n"
    "// [EDU_PC_GRID_VANILLA_173] Grade de volta ao vanilla (1.7.3): a grade\n"
    "// SwSh (origem 84,42, passos 22x23) nao cabe no wallpaper vanilla --\n"
    "// col 0 cortada na esquerda e fileira 0 invadindo o cabecalho.\n"
    "// O tema visual SwSh (paletas, painel lateral, janelas) continua;\n"
    "// so a geometria da grade volta ao vanilla (100/44/24/24), que foi\n"
    "// desenhada para este wallpaper.\n"
    "#define SWSH_BOX_GRID_X_BASE   100\n"
    "#define SWSH_BOX_GRID_Y_BASE   44\n"
    "#define SWSH_BOX_GRID_X_STEP   24\n"
    "#define SWSH_BOX_GRID_Y_STEP   24\n"
)

# Vanilla geometry, measured independently on the pin (ff218fc):
#   x = 100 + 24 * col, y = 44 + 24 * row
#   (src/pokemon_storage_system.c: 8 * (3 * j) + 100, 8 * (3 * i) + 44)
#   iconScrollPos = (24 * column) + 100
VANILLA = {"X_BASE": 100, "Y_BASE": 44, "X_STEP": 24, "Y_STEP": 24}

DEFINE_RE = re.compile(
    r"#define SWSH_BOX_GRID_(X_BASE|Y_BASE|X_STEP|Y_STEP)\s+(\d+)"
)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def grid_defines(content: str) -> dict[str, int]:
    found = dict(DEFINE_RE.findall(content))
    return {k: int(v) for k, v in found.items()}


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)

    # --- already applied / partial state -------------------------------
    if MARKER in content:
        defines = grid_defines(content)
        if defines == VANILLA:
            print("SKIP: PC grid already at vanilla geometry "
                  "(EDU_PC_GRID_VANILLA_173 present, defines "
                  "100/44/24/24)")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present but grid defines are {defines}, "
            f"expected vanilla {VANILLA} -- restore the tree and "
            "re-apply from a clean state")

    # --- chain order: SwSh PC Slice 2 must be applied ------------------
    if MARKER_SLICE2 not in content:
        raise SystemExit(
            "Chain order check failed: the SwSh PC Slice 2 is not "
            "applied -- marker "
            f"{MARKER_SLICE2} not found in {TARGET}. Apply "
            "apply_edu_pc_swsh_slice2.py first; this script runs "
            "right after the Slice 2 step")

    # --- anchor: exactly once ------------------------------------------
    found = content.count(OLD_GRID_BLOCK)
    if found != 1:
        raise SystemExit(
            "Patch safety check failed: expected the Slice 2 grid "
            f"block exactly once, found {found} -- the tree is not "
            "in the expected post-Slice-2 state")
    print("[OK] Slice 2 grid block found exactly once (chain order)")

    patched = content.replace(OLD_GRID_BLOCK, NEW_GRID_BLOCK, 1)

    # --- post-condition: defines are vanilla, nothing else moved -------
    defines = grid_defines(patched)
    if defines != VANILLA:
        raise SystemExit(
            f"Post-condition failed: grid defines are {defines}, "
            f"expected vanilla {VANILLA}")
    if patched.count(MARKER) != 1:
        raise SystemExit(
            "Post-condition failed: fix marker "
            f"{MARKER} must occur exactly once, found "
            f"{patched.count(MARKER)}")
    print("[OK] Grid defines are vanilla 100/44/24/24 after patch")

    if dry_run:
        print("DRY-RUN OK: 1/1 anchor matches exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied PC grid vanilla geometry (1.7.3): 1 file, 4 "
          "#define (84/42/22/23 -> 100/44/24/24)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Return the PC box icon grid to vanilla geometry "
                    "(1.7.3; runs right after the SwSh PC Slice 2).")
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
