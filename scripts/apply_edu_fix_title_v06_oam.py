#!/usr/bin/env python3
"""Fix the build #77 failure: title v0.6 PRESS START OAM size.

CI run 48190081185 (2m13s, step "Compile Generations gameplay
baseline") failed in src/title_screen.c:

    src/title_screen.c:337: `SPRITE_SIZE_64x16' undeclared here
    src/title_screen.c:337: initializer element for
        `sEdufpTitleV06PressStartOamData.shape' is not constant
    src/title_screen.c:340: `SPRITE_SIZE_64x16' undeclared /
        `.size' is not constant
    src/title_screen.c:345: initializer element is not constant

Cause (proven, not assumed)
---------------------------
scripts/apply_edu_title_v06.py inserts
sEdufpTitleV06PressStartOamData with
`.shape = SPRITE_SHAPE(64x16), .size = SPRITE_SIZE(64x16)`.
The macros in include/gba/types.h (pin ff218fc) token-paste the
dimension onto SPRITE_SIZE_<dim>:

    #define SPRITE_SIZE(dim)  ((SPRITE_SIZE_##dim >> 2) & 0x03)
    #define SPRITE_SHAPE(dim) (SPRITE_SIZE_##dim & 0x03)

and the header defines only these 64-wide sizes: SPRITE_SIZE_64x64
(square) and SPRITE_SIZE_64x32 (horizontal). There is no
SPRITE_SIZE_64x16 -- 64x16 is not a GBA OAM size at all. The
horizontal sizes are 16x8, 32x8, 32x16, 64x32. So SPRITE_SIZE(64x16)
expands to the undeclared SPRITE_SIZE_64x16, which is not a constant
expression, hence all four errors. The local chain never compiles
(no ARM toolchain here); only the CI compiles, which is why this
slipped through the 84/84 chain.

Why NOT a single 64x32 sprite
------------------------------
The sheet (graphics/title_screen/edu_v06_press_start.4bpp.lz,
decompressed 0x400 = 32 tiles) comes from a 128x16 PNG, and
convert_title_v06_assets.py:sprite_4bpp emits tiles row-major over
the whole image: tiles 0-15 are the top row ("PRESS " 0-7,
"START" 8-15), tiles 16-31 the bottom row ("PRESS " 16-23,
"START" 24-31). A 64x32 sprite reads 32 consecutive tiles as
4 rows of 8, so it would render PRESS-top / START-top /
PRESS-bottom / START-bottom stacked -- a jumbled image, 64 wide
instead of 128, sticking 8 px above and below the 16 px bottom
bar. The "two 64x16 halves" design cannot be saved by changing
the size alone: no 64-wide GBA sprite is 16 tall, and the
tileNum offset in the old code (tileStart + 8 for the second
half) was wrong under every reading (a second 64x16 half would
start at +16, not +8).

Fix: eight 32x8 slices, no asset change
----------------------------------------
32x8 IS a GBA OAM size (SPRITE_SIZE_32x8, used by the pin itself
in src/battle_interface.c and src/battle_anim_smokescreen.c) and
one 32x8 sprite reads exactly one 4-tile row of the sheet, which
is exactly how the row-major sheet is laid out. So the 128x16
image becomes eight 32x8 sprites, same pixels, same place
(x 64-192, y 144-160), same blink:

    top row    (y 144-152, centre y 148): tileStart+0, +4, +8, +12
               at x centres 80, 112, 144, 176
    bottom row (y 152-160, centre y 156): tileStart+16, +20, +24, +28
               at x centres 80, 112, 144, 176

Sprite x/y are centre coordinates (gflib/sprite.c: BuildOamBuffer
writes oam.x = sprite->x + x2 + centerToCornerVecX), so a 32-wide
slice centred at 80 covers x 64-96, etc. The blink callback is
unchanged and shared by all eight sprites; data[0] is zeroed
explicitly at creation so the eight slices blink in sync.
The sheet, its size (0x400) and the template are untouched.

What changes
------------
src/title_screen.c only:
  * OAM comment: "two 64x16 halves" -> eight 32x8 slices (with the
    marker, so the fix is idempotent).
  * .shape/.size: SPRITE_SHAPE(64x16) -> SPRITE_SHAPE(32x8),
    SPRITE_SIZE(64x16) -> SPRITE_SIZE(32x8).
  * CreateEdufpTitleV06PressStart: two 64x16 sprites -> eight
    32x8 slices with the tile offsets above.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * The v0.6 title code must already be applied (the chain step
    "Apply title v0.6" ran): sEdufpTitleV06PressStartOamData must
    be present. On a pristine tree this script exits 1 and writes
    nothing (negative control).
  * The installed PRESS START sheet must decompress to exactly
    1024 bytes (32 tiles); otherwise the slice math is wrong and
    the script refuses to run.

Usage: apply_edu_fix_title_v06_oam.py [--dry-run] --repo <repo>
  --dry-run: verify every anchor and the asset, print what would
  change, exit 0 without modifying any file.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: right after "Apply title v0.6" (chain steps
  45b-d: dry-run / apply / second), before the rest of the chain.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// EDU_TITLE_V06_OAM_FIX_77"
REPORT_NAME = "edu_fix_title_v06_oam_report.txt"
PRESS_START_ASSET = "graphics/title_screen/edu_v06_press_start.4bpp.lz"
PRESS_START_RAW_SIZE = 1024  # 32 tiles, 0x400


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int,
                  label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} "
            f"occurrence(s), found {found}")
    return content.replace(old, new)


def lz77_decompressed_size(data: bytes) -> int:
    """GBA LZ77 (type 0x10) payload size from the header, verified by
    actually decompressing (cheap at these sizes)."""
    if len(data) < 4 or data[0] != 0x10:
        raise SystemExit("Not a GBA LZ77 (0x10) payload")
    size = int.from_bytes(data[1:4], "little")
    out = bytearray()
    i = 4
    while len(out) < size:
        flags = data[i]
        i += 1
        for bit in range(7, -1, -1):
            if len(out) >= size:
                break
            if flags >> bit & 1:
                v = (data[i] << 8) | data[i + 1]
                i += 2
                n = (v >> 12) + 3
                disp = (v & 0xFFF) + 1
                for _ in range(n):
                    out.append(out[-disp])
            else:
                out.append(data[i])
                i += 1
    if len(out) != size:
        raise SystemExit(f"LZ77 decompress size mismatch: got {len(out)}, "
                         f"header says {size}")
    return size


OAM_COMMENT_OLD = """// EDU_TITLE_V06: PRESS START in the v0.6 pixel font -- two 64x16
// halves ("PRESS " and "START"), 32 tiles, one 16-colour palette."""
OAM_COMMENT_NEW = """// EDU_TITLE_V06_OAM_FIX_77: PRESS START in the v0.6 pixel font --
// eight 32x8 slices of the 128x16 sheet ("PRESS " + "START"),
// 32 tiles, one 16-colour palette. 64x16 is not a GBA OAM size
// (horizontal sizes are 16x8, 32x8, 32x16, 64x32) -- the v0.6
// script's 64x16 shape/size broke build #77.
// A single 64x32 sprite is NOT the fix: the sheet is row-major
// 128x16, so 64x32 would stack PRESS-top / START-top /
// PRESS-bottom / START-bottom. See CreateEdufpTitleV06PressStart."""

OAM_SHAPE_OLD = "    .shape = SPRITE_SHAPE(64x16),"
OAM_SHAPE_NEW = "    .shape = SPRITE_SHAPE(32x8),"
OAM_SIZE_OLD = "    .size = SPRITE_SIZE(64x16),"
OAM_SIZE_NEW = "    .size = SPRITE_SIZE(32x8),"

CREATE_FUNC_OLD = """static void CreateEdufpTitleV06PressStart(void)
{
    u8 spriteId;
    u16 tileStart = GetSpriteTileStartByTag(TAG_EDUFP_TITLE_V06_PRESS_START);

    // Two 64x16 halves, centred on the bottom bar (x 64-192, y 144-160).
    // Sprites are positioned by their centre: (96, 152) and (160, 152).
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 96, 152, 0);
    if (spriteId != MAX_SPRITES)
        gSprites[spriteId].oam.tileNum = tileStart;
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 160, 152, 0);
    if (spriteId != MAX_SPRITES)
        gSprites[spriteId].oam.tileNum = tileStart + 8;
}"""

CREATE_FUNC_NEW = """static void CreateEdufpTitleV06PressStart(void)
{
    u8 spriteId;
    u16 tileStart = GetSpriteTileStartByTag(TAG_EDUFP_TITLE_V06_PRESS_START);

    // Eight 32x8 slices of the 128x16 sheet, on the bottom bar
    // (x 64-192, y 144-160). The sheet is row-major: tiles 0-15 are
    // the top row ("PRESS " 0-7, "START" 8-15), tiles 16-31 the
    // bottom row ("PRESS " 16-23, "START" 24-31). Each slice is one
    // 4-tile row, so tileNum advances by 4 per slice. Sprites are
    // positioned by their centre (gflib/sprite.c: oam.x = sprite->x
    // + x2 + centerToCornerVecX): top row y 148, bottom row y 156.
    // data[0] is zeroed explicitly so all eight slices share the
    // same blink phase in SpriteCB_EdufpTitleV06PressStart.
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 80, 148, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart;
        gSprites[spriteId].data[0] = 0;
    }
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 112, 148, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart + 4;
        gSprites[spriteId].data[0] = 0;
    }
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 144, 148, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart + 8;
        gSprites[spriteId].data[0] = 0;
    }
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 176, 148, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart + 12;
        gSprites[spriteId].data[0] = 0;
    }
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 80, 156, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart + 16;
        gSprites[spriteId].data[0] = 0;
    }
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 112, 156, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart + 20;
        gSprites[spriteId].data[0] = 0;
    }
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 144, 156, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart + 24;
        gSprites[spriteId].data[0] = 0;
    }
    spriteId = CreateSprite(&sEdufpTitleV06PressStartSpriteTemplate, 176, 156, 0);
    if (spriteId != MAX_SPRITES)
    {
        gSprites[spriteId].oam.tileNum = tileStart + 28;
        gSprites[spriteId].data[0] = 0;
    }
}"""


def build_report(changes: list[str]) -> str:
    lines = [
        "Pokemon Emerald: Generations - Title v0.6 PRESS START OAM fix (build #77)",
        "Script: scripts/apply_edu_fix_title_v06_oam.py",
        "Files patched: src/title_screen.c",
        "",
        "Build #77 failed in the title v0.6 PRESS START sprite:",
        "SPRITE_SIZE_64x16 is undeclared (src/title_screen.c:337/340).",
        "64x16 is not a GBA OAM size; the header defines only 64x64",
        "and 64x32 for 64-wide sprites. The fix keeps the exact same",
        "pixels in the exact same place: the 128x16 sheet becomes",
        "eight 32x8 sprites (a real OAM size, used by the pin itself",
        "in src/battle_interface.c) instead of two impossible 64x16",
        "sprites. No asset change; the sheet stays 0x400 (32 tiles).",
        "",
        "Changes applied:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend([
        "",
        "Verify in mGBA on the title screen: PRESS START blinks on",
        "one line at the bottom (x 64-192, y 144-160), same as the",
        "v0.6 reference; nothing else on the title changes.",
    ])
    return "\n".join(lines) + "\n"


def patch_title_oam(root: Path, dry_run: bool) -> str:
    path = "src/title_screen.c"
    src = read_text(root, path)

    if MARKER in src:
        return ("SKIPPED: marker already present, title v0.6 OAM fix "
                "already applied; no changes made.")
    if "sEdufpTitleV06PressStartOamData" not in src:
        raise SystemExit(
            f"{path}: v0.6 title PRESS START code not found. This script "
            f"fixes scripts/apply_edu_title_v06.py -- run the chain up "
            f"to the title v0.6 step first, then this script.")

    # Preflight: the slice math assumes the 128x16 sheet, 32 tiles.
    asset_path = root / PRESS_START_ASSET
    if not asset_path.is_file():
        raise SystemExit(f"Required asset not found: {asset_path}")
    got = lz77_decompressed_size(asset_path.read_bytes())
    if got != PRESS_START_RAW_SIZE:
        raise SystemExit(
            f"{PRESS_START_ASSET}: decompressed size {got}, expected "
            f"{PRESS_START_RAW_SIZE} (32 tiles). The 8-slice layout "
            f"does not apply to this sheet.")

    changes: list[str] = []

    src = replace_exact(src, OAM_COMMENT_OLD, OAM_COMMENT_NEW, 1,
                        "PRESS START OAM comment two 64x16 -> eight 32x8")
    changes.append("OAM comment: two 64x16 halves -> eight 32x8 slices (with fix marker).")

    src = replace_exact(src, OAM_SHAPE_OLD, OAM_SHAPE_NEW, 1,
                        "OamData .shape SPRITE_SHAPE(64x16) -> (32x8)")
    changes.append("OamData .shape: SPRITE_SHAPE(64x16) -> SPRITE_SHAPE(32x8).")

    src = replace_exact(src, OAM_SIZE_OLD, OAM_SIZE_NEW, 1,
                        "OamData .size SPRITE_SIZE(64x16) -> (32x8)")
    changes.append("OamData .size: SPRITE_SIZE(64x16) -> SPRITE_SIZE(32x8).")

    src = replace_exact(src, CREATE_FUNC_OLD, CREATE_FUNC_NEW, 1,
                        "CreateEdufpTitleV06PressStart 2 sprites -> 8 slices")
    changes.append("CreateEdufpTitleV06PressStart: two 64x16 sprites at (96,152)/(160,152) -> eight 32x8 slices at x 80/112/144/176, y 148/156, tileNum tileStart+0/4/8/12/16/20/24/28, data[0] zeroed for a shared blink phase.")

    # The string "64x16" still appears in the new comment (as history:
    # what the broken code said), so the guard checks the broken CODE
    # forms only, not the bare string.
    for bad in ("SPRITE_SHAPE(64x16)", "SPRITE_SIZE(64x16)",
                "SPRITE_SIZE_64x16"):
        if bad in src:
            raise SystemExit(
                f"{path}: broken OAM size {bad} still present after "
                f"patch -- the fix is incomplete, refusing to write.")

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, path, src)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8",
                                         newline="\n")
    print(f"Applied title v0.6 OAM fix (build #77) to {path}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fix the build #77 title v0.6 PRESS START OAM size (64x16 -> eight 32x8 slices).")
    parser.add_argument("--repo", default=".",
                        help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_title_oam(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        # Leave a report documenting the skip, but never overwrite the
        # full report from the original apply.
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - Title v0.6 PRESS START OAM fix (build #77)\n"
                "SKIPPED: marker already present, fix already applied; no changes made.\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"Report written to build/{REPORT_NAME}.")
        return
    if result.startswith("DRY-RUN"):
        print(result)
        return
    print(result)


if __name__ == "__main__":
    main()
