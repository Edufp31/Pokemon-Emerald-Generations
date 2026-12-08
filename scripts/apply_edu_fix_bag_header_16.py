#!/usr/bin/env python3
"""Centre the Bag (Mochila) header on the backpack and fix the cut-off
pocket name (1.6).

Eduardo tested the 1.5.1 patch in mGBA (2026-12-08 18:47 BRT) and
said the backpack itself is perfect - DO NOT redraw it, DO NOT
touch anything except the top header framing. The problem (capture
workspace/user/media_library/image/image-fad63c35.png): the top
header (pocket name "ITENS IMPOR" with the orange arrows + the five
pocket tabs underneath) sits too far right; it must move a little to
the left so it is centred on the backpack (the green backpack sprite
on the left).

Geometry, measured on the capture (mGBA screenshot, 1496x997, scale
6.23x) and confirmed in the code (src/item_menu.c, post-bag-slice
state; src/graphics.c comment "mochila 64x64 em (40, 68)"):
- Backpack sprite: SwShBag_PositionBagSprite sets (40, 68); the
  64x64 sprite spans x 8..72, centre x = 40. (The shadow tiles in
  the BG tilemap sit at grid[11][3..5], x 24..48, centre 36 - a
  pre-existing 4 px sprite/shadow mismatch that is NOT touched:
  the backpack is perfect as it is.)
- Pocket-name window (WIN_POCKET_NAME): tilemapLeft 3, width 8
  tiles -> x 24..88, centre 56. The capture shows the text
  spanning exactly 24..88 (centre 56).
- Scroll arrows (sBagScrollArrowsTemplate): firstX 16, secondX 92.
  The arrow tile is graphics/interface/scroll_indicator.png frame 0
  (16x32 PNG, top half = frame 0, left arrow): orange glyph local
  x 3..9, shadow x 2..10; RIGHT is h-flipped, orange x 6..12,
  shadow x 5..13. sprite->x IS the centre (gflib/sprite.c:
  oam.x = sprite->x + x2 + centerToCornerVecX, -8 for 16x16), so
  the on-screen corner is centre-8; the bounce is x2 = sin*2/256
  (+-2 px, both arrows walk toward the text at once). The capture
  confirms it: glyphs at 11..18 and 90..97 with 16/92 (corner 8,
  orange 11..17, shadow to 18; corner 84, orange 90..96, shadow
  to 97). (BUG-3: the v6 text measured arrow_cursor.png by mistake
  and ignored the +-2 px bounce; the values 6/75 below put shadow
  on "ITENS CHAVE" — see step 2.)
- Pocket tabs (DrawPocketIndicatorSquare): tabX = (x*2)+2 tiles ->
  tiles 2,4,6,8,10, x 16..88, centre 52.
So the whole header sits 12-16 px right of the backpack centre.

Fix (this script, all values in GBA px):
1. WIN_POCKET_NAME tilemapLeft 3 -> 1: window x 8..72, centre 40,
   exactly the backpack centre.
2. Scroll arrows firstX 16 -> 3, secondX 92 -> 77: left shadow max
   7 < 8 and right shadow min 72 > 71 at the bounce peak, so zero
   overlap with "ITENS CHAVE" (x 8..71) in any phase, on all five
   pockets (the other names are shorter and never reach the arrows
   under any alignment). Pair centre stays 40. Trade-off: at the
   left extreme of the bounce the left sprite's corner is at x=-5,
   so the arrow tip is off-screen (~3 px of glyph visible in the
   middle rows); 4/76 would leave 1 px of shadow on the text, so
   3/77 is better.
3. Tabs tabX (x*2)+2 -> (x*2)+0: tiles 0,2,4,6,8, x 0..72,
   centre 36. Tile-aligned tabs cannot centre exactly on 40 (the
   group is 72 px wide, so centres can only be 52/44/36/...); 36
   is the closest tile-aligned centre and preserves the current
   design relationship (tabs right-aligned with the pocket-name
   window, extending 8 px left), with the tab row's right edge
   aligned with the window/backpack right edge (72).
4. Pocket name "ITENS IMPORTANTES" -> "ITENS CHAVE"
   (src/strings.c, gText_KeyItemsPocket only - see the truncation
   proof below).

Truncation proof for the pocket name (not a mid-draw capture):
- "ITENS IMPORTANTES" is 99 px in FONT_NORMAL (charmap.txt +
  gFontNormalLatinGlyphWidths in src/fonts.c, same sums as
  GetStringWidth); the window is 8 tiles = 64 px.
- GetStringWidthDifference returns 0 when the string is wider
  than the window (src/international_string_util.c), so
  PrintPocketNames prints with offset 0 and the printer clips
  glyphs at the window edge (gflib/text.c: CopyGlyphToWindow).
  The capture shows exactly the 64 px that fit: "ITENS IMPOR"
  plus a partial "T" (69 px accumulated, clipped at 64).
- "ITENS CHAVE" is 63 px -> it fits (offset 0, 1 px margin).
  The other four pocket names already fit: ITENS 30, POKE BOLAS
  57, TMs e HMs 48, FRUTAS 36.
- "ITENS CHAVE" is the game's own term for this pocket: the
  translated map scripts say "O BOLSO DE ITENS CHAVE da sua
  BOLSA esta cheio." (and the slice-1 tab label already uses
  "ITENS CHAVE"). gText_KeyItemsPocket is used only in
  gPocketNamesStringsTable (the bag header); the full name stays
  as gText_Key_Items (STDSTRING_KEYITEMS) everywhere else.

Files patched: src/item_menu.c, src/strings.c. No accents in
added strings. No new .c file, no save-layout change.
Idempotent: a marker comment is left at the window change site
and a second run skips without duplicating anything. The two
files are only written after every anchor has matched, so a
failed run leaves the tree untouched.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// Generations (v1.6, fix-bag-header)"
REPORT_NAME = "edu_fix_bag_header_report.txt"


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def build_report(changes: list[str]) -> str:
    lines = [
        "Pokemon Emerald: Generations - Bag header framing fix (1.6)",
        "Script: scripts/apply_edu_fix_bag_header_16.py",
        "Files patched: src/item_menu.c, src/strings.c",
        "",
        "Decision (Eduardo, 2026-12-08 18:47 BRT, mGBA capture): the",
        "top of the Bag (pocket name + arrows + pocket tabs) sits too",
        "far right; move it a little left so it is centred on the",
        "backpack. The backpack itself is perfect and is not touched.",
        "",
        "Geometry (see the script header): backpack centre x = 40;",
        "header was at 52-56 (window 56, arrows 54, tabs 52), i.e.",
        "12-16 px too far right. After the fix: window centre 40,",
        "arrow glyphs centred on 40, tabs at 36 (closest tile-aligned",
        "centre, right edge aligned with the window/backpack at 72).",
        "",
        "Truncation proof (see the script header): \"ITENS",
        "IMPORTANTES\" is 99 px in FONT_NORMAL, the window is 64 px,",
        "offset is 0 and the printer clips at the window edge - the",
        "capture shows exactly \"ITENS IMPOR\" + partial \"T\".",
        "\"ITENS CHAVE\" is 63 px and fits; it is the game's own term",
        "for this pocket (\"O BOLSO DE ITENS CHAVE da sua BOLSA\").",
        "",
        "Changes applied:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend(
        [
            "",
            "Layout kept: SwSh Bag (tabs on top + 19x12 list, styled",
            "description panel below, item icons, 240x160 background).",
            "Verify in mGBA, all five pockets: header centred on the",
            "backpack, no clipped pocket name (KEYITEMS shows",
            "\"ITENS CHAVE\"), arrows flanking the name, tabs aligned",
            "under the header, backpack untouched.",
        ]
    )
    return "\n".join(lines) + "\n"


def patch_bag_header(root: Path, dry_run: bool) -> str:
    item_menu = "src/item_menu.c"
    strings = "src/strings.c"
    src = read_text(root, item_menu)
    src_strings = read_text(root, strings)

    if MARKER in src:
        return "SKIPPED: marker already present, fix-bag-header already applied; no changes made."

    changes: list[str] = []

    # --- 1. Pocket-name window: tilemapLeft 3 -> 1 (centre 56 -> 40).
    src = replace_exact(
        src,
        """    [WIN_POCKET_NAME] = {
        .bg = 0,
        .tilemapLeft = 3,
        .tilemapTop = 0,
        .width = 8,
        .height = 2,
        .paletteNum = 1,
        .baseBlock = 0x1A1,
    },""",
        """    [WIN_POCKET_NAME] = {
        .bg = 0,
        // Generations (v1.6, fix-bag-header): header centred on the
        // backpack (x 40). tilemapLeft 3 -> 1: the 8-tile (64 px)
        // window moves from x 24..88 (centre 56) to x 8..72
        // (centre 40), exactly the backpack centre (64x64 sprite
        // at (40, 68)). Width/height/baseBlock unchanged, so no
        // VRAM change; the pocket-switch slide animation
        // (CopyPocketNameToWindow) is unaffected.
        .tilemapLeft = 1,
        .tilemapTop = 0,
        .width = 8,
        .height = 2,
        .paletteNum = 1,
        .baseBlock = 0x1A1,
    },""",
        1,
        "WIN_POCKET_NAME tilemapLeft 3 -> 1",
    )
    changes.append("Pocket-name window: tilemapLeft 3 -> 1 (x 24..88 -> 8..72, centre 56 -> 40 = backpack centre).")
    changes.append("Marker comment left at the window change site (idempotency).")

    # --- 2. Scroll arrows: firstX 16 -> 3, secondX 92 -> 77. ---------
    # Glyph math (BUG-3, caca a bugs da 1.6): the template loads
    # scroll_indicator.png frame 0 via AddScrollIndicatorArrowPair
    # (src/list_menu.c:1073, tileTag = TAG_BAG_SCROLL_ARROW). Sprite
    # 16x16; sprite->x IS the centre (gflib/sprite.c: oam.x =
    # sprite->x + x2 + centerToCornerVecX, -8 for 16x16), so the
    # on-screen corner is centre-8. Measured on the PNG: left arrow
    # orange cols 3..9, shadow/border cols 2..10; right (h-flip)
    # orange cols 6..12, shadow cols 5..13. Bounce: x2 = sin*2/256,
    # +-2 px; both arrows walk toward the text at once (freq +8 left,
    # -8 right). Text "ITENS CHAVE": x = 8..71.
    #   Left, centre 3: shadow max. at rest 3+2 = 5; at peak (+2),
    #   3+2+2 = 7 < 8. Right, centre 77: shadow min. at rest 77-3 =
    #   74; at peak (-2), 77-2-3 = 72 > 71. Zero overlap in all
    #   phases. 4/76 would leave 1 px of shadow at the peak on each
    #   side (4+4 = 8 on the "I"; 76-5 = 71 on the "E") -- hence 3/77.
    #   Trade-off: with centre 3, the left sprite's corner is at
    #   x = -5, so the sprite is partly off-screen (arrow tip out;
    #   ~3 px of glyph visible in the middle rows).
    src = replace_exact(
        src,
        """    .firstArrowType = SCROLL_ARROW_LEFT,
    .firstX = 16,
    .firstY = 12,
    .secondArrowType = SCROLL_ARROW_RIGHT,
    .secondX = 92,
    .secondY = 12,""",
        """    .firstArrowType = SCROLL_ARROW_LEFT,
    .firstX = 3,
    .firstY = 12,
    .secondArrowType = SCROLL_ARROW_RIGHT,
    .secondX = 77,
    .secondY = 12,""",
        1,
        "sBagScrollArrowsTemplate firstX/secondX 16/92 -> 3/77",
    )
    changes.append("Scroll arrows: firstX 16 -> 3, secondX 92 -> 77 (shadow max 7 < 8 left, min 72 > 71 right at bounce peak; pair centre 40).")

    # --- 3. Pocket tabs: tabX (x*2)+2 -> (x*2)+0. --------------------
    # Tiles 0,2,4,6,8 (x 0..72, centre 36): the closest tile-aligned
    # centre to the backpack (40) - a 72 px group cannot centre
    # exactly on 40. It preserves the current design relationship
    # (tabs right-aligned with the pocket-name window, extending
    # 8 px left) and the tab row's right edge aligns with the
    # window/backpack right edge (72).
    src = replace_exact(
        src,
        """static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)
{
    u8 tabX = (x * 2) + 2;""",
        """static void DrawPocketIndicatorSquare(u8 x, bool8 isCurrentPocket)
{
    // Generations (v1.6, fix-bag-header): tabs move left with the
    // header, (x*2)+2 -> (x*2)+0: tiles 0,2,4,6,8, x 0..72,
    // centre 36 (closest tile-aligned centre to the backpack
    // centre 40; right edge aligned with the window at 72).
    u8 tabX = (x * 2) + 0;""",
        1,
        "DrawPocketIndicatorSquare tabX (x*2)+2 -> (x*2)+0",
    )
    changes.append("Pocket tabs: tabX (x*2)+2 -> (x*2)+0 (tiles 0,2,4,6,8, x 0..72, centre 36).")

    # --- 4. Pocket name: "ITENS IMPORTANTES" -> "ITENS CHAVE". -------
    # 99 px -> 63 px in FONT_NORMAL, so it fits the 64 px window.
    # gText_KeyItemsPocket is used only in gPocketNamesStringsTable
    # (the bag header); the full name stays as gText_Key_Items
    # (STDSTRING_KEYITEMS) everywhere else.
    src_strings = replace_exact(
        src_strings,
        'const u8 gText_KeyItemsPocket[] = _("ITENS IMPORTANTES");',
        """// Generations (v1.6, fix-bag-header): "ITENS IMPORTANTES" is
// 99 px in FONT_NORMAL and the pocket-name window is 64 px, so the
// printer clipped it to "ITENS IMPOR". "ITENS CHAVE" is 63 px and
// fits; it is the game's own term for this pocket ("O BOLSO DE
// ITENS CHAVE da sua BOLSA esta cheio.").
const u8 gText_KeyItemsPocket[] = _("ITENS CHAVE");""",
        1,
        "gText_KeyItemsPocket ITENS IMPORTANTES -> ITENS CHAVE",
    )
    changes.append('Pocket name: "ITENS IMPORTANTES" (99 px, clipped) -> "ITENS CHAVE" (63 px, fits the 64 px window).')

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, item_menu, src)
    write_text(root, strings, src_strings)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print(f"Applied Bag header framing fix (1.6) to {item_menu} and {strings}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Centre the Bag header on the backpack and fix the cut-off pocket name (1.6).")
    parser.add_argument("--repo", default=".", help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_bag_header(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        # Leave a report documenting the skip, but never overwrite the
        # full report from the original apply.
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - Bag header framing fix (1.6)\n"
                "SKIPPED: marker already present, fix already applied; no changes made.\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"Report written to build/{REPORT_NAME}.")
        return
    if not args.dry_run:
        print("Applied Pokemon Emerald: Generations Bag header framing fix (1.6) successfully.")


if __name__ == "__main__":
    main()
