#!/usr/bin/env python3
"""Fix the v1.2 starter-selection window geometry (Bug 3), CORRECTED
for the v1.5 preview-garbage bug (Bug 2).

Applies on top of the v1.2 starter script
(main-menu-visual/scripts/apply_edu_starter_v12.py, on top of the v0.6
starter flow). It does NOT change the Journey layout Eduardo asked for
(list left, preview right, nameplate + question below) - it only fixes
the window sizes/positions so nothing clips and nothing collides.

Root causes (all verified against the pinned upstream
ff218fcf18679e87e61a2b2523c83aa9e3f0df69 and the v1.2-patched
src/starter_choose.c; glyph heights from gflib/text.c:
DecompressGlyph_Normal / DecompressGlyph_Narrow both render 15 px
tall glyphs, and CopyGlyphToWindow clamps them to the window edge):

1. "A: ESCOLHER" clipped at the bottom of the region list.
   sWindowTemplate_RegionList is 11x8 tiles = 64 px tall and the hint
   is printed at y 52 in FONT_NARROW (15 px) -> ends at y 67, so its
   bottom 3 px are clamped away. Fix: height 8 -> 9 tiles (72 px);
   the hint now ends at y 67 with the 2 px bottom border at y 70-71.
2. "Prof. Birch" nameplate cut off (black box, text clipped).
   The nameplate is at tiles (1,13), 10x2, so its bottom tile row is
   row 14. Window 0 (the bottom message box) is at tile row 15, and
   DrawStdFrameWithCustomTileAndPalette draws its frame ring one tile
   OUTSIDE the window (src/menu.c, WindowFunc_DrawStdFrame...), so
   the frame's top row lands on row 14, x 2..27 - overwriting the
   nameplate's bottom row (x 2..10) in the BG tilemap buffer. Fix:
   move the nameplate to tile row 12 (rows 12-13, clear of the frame
   row 14 and clear of the starter list, which ends at row 11) and
   print its text at y 0 instead of y 1 (15 px glyphs then fit the
   16 px window with 1 px to spare).
3. Dark frame artifacts on the left/right edges of the bottom message
   box. The region list was packed at baseBlock 0x02A8 - exactly
   where CB2_ChooseStarter loads the window-0 frame tiles
   (LoadUserWindowBorderGfx(0, 0x2A8, BG_PLTT_ID(13)), 9 tiles) and
   where DrawStdFrame / CreateYesNoMenu point (0x2A8). Every
   region-list text print flushed the list's tiles over the frame
   tiles in VRAM, so the frame's edge/corner tiles rendered
   region-list pixels under palette 13. Fix: repack all BG0 window
   tiles (see the marker comment in the patched file) and move the
   frame tiles off 0x2A8.
4. Same family, preview box: the category line is printed at y 66
   in a 10-tile (80 px) window -> ends at y 81, bottom 1 px clipped
   and touching the bottom border. Fix: preview height 10 -> 11
   tiles (88 px); the category now ends at y 81 with the border at
   y 86-87.
5. CORRECAO v1.5 (Bug 2, caçada de bugs 2026-12-08): the v1.4 packing
   put the preview window's last 49 tiles (0x03C0-0x03F0) and the 9
   frame tiles (0x03F1-0x03F9) on top of the BG0 TILEMAP. BG0 has
   charBaseIndex 2 (VRAM 0x06008000) and mapBaseIndex 31 (tilemap
   VRAM 0x0600F800, 2048 bytes), so the tilemap starts at tile
   (0xF800-0x8000)/32 = 0x03C0: any window tile >= 0x03C0 shares
   VRAM with the tilemap. Every redraw frame queues the window
   tile-data copies and then the tilemap copy last (the DMA3 manager
   is FIFO; DoScheduledBgTilemapCopiesToVram runs after RunTasks in
   CB2_StarterChoose), so the tilemap copy overwrites those tiles
   with tilemap-entry bytes - colourful garbage in the preview box's
   bottom rows (rows 6-10: beside/under the sprite, divider +
   category line) and an invisible message-box / Yes-No frame (the
   frame tiles become zeros, because tilemap rows 24-28 are empty).
   The v1.4 "506 tiles, ending at 0x03FA" counted the 512-tile
   charblock but forgot its last 64 tiles are the tilemap. This bug
   is older than v1.4: v0.6/v1.2 packed the preview at 0x0382
   (0x0382-0x03F9, 58 tiles over the tilemap), so the v1.2
   CopyWindowToVram fix could never clear the garbage - the flush
   works, the tiles are just overwritten right after it. Fix: move
   the preview window (132 tiles) and the frame tiles (9) to the
   free low range 0x0001-0x008D (tile 0 stays all-zero: empty
   tilemap cells reference it and it must stay transparent). The
   other windows stay where v1.4 put them; the highest tile used is
   now 0x036C, 0x54 tiles clear of the tilemap.

New packing (BG0 tiles, two ranges):
low  0x0001-0x008D (141 tiles): preview 0x0001 (132), frame 0x0085 (9);
high 0x0200-0x036C (365 tiles): window 0 0x0200 (96), confirm 0x0260
(20), nameplate 0x0274 (20), region 0x0288 (99), starter list 0x02EB
(130). Total 506 tiles, highest tile 0x036C.

Files patched: src/starter_choose.c only. No accents in added
strings. Idempotent: a marker comment is left in the file and a
second run skips without duplicating anything. If the marker is
present but the OLD v1.4 packing (preview 0x036D, frame 0x03F1) is
still in the file, only the repack is applied (migration).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// Generations (v1.4, fix-starter-windows): window tile repack + nameplate + hint geometry."
REPORT_NAME = "edu_fix_starter_windows_report.txt"

# The repack comment the ORIGINAL v1.4 script left in the file (kept
# here so a tree already patched by it can be migrated to the
# corrected packing without re-running the whole fix).
OLD_REPACK_COMMENT = """// Generations (v1.4, fix-starter-windows): window tile repack + nameplate + hint geometry.
// v1.2 packed the region list at baseBlock 0x02A8, which is exactly
// where LoadUserWindowBorderGfx loads the window-0 frame tiles
// (CB2_ChooseStarter) and where DrawStdFrame / CreateYesNoMenu point
// (0x2A8). Every region-list text print flushed the list tiles over
// the frame tiles, so the bottom message box showed dark frame
// artifacts on its left/right edges. New packing (BG0 charblock,
// 0x0200-0x03FF = 512 tiles): window 0 0x0200 (96), confirm 0x0260
// (20), nameplate 0x0274 (20), region 0x0288 (99), starter list
// 0x02EB (130), preview 0x036D (132), frame tiles 0x03F1 (9) = 506
// tiles, ending at 0x03FA. Region height 8 -> 9 tiles (72 px) so the
// "A: ESCOLHER" hint at y 52 (15 px narrow glyphs, ends y 67) fits
// above the 2 px bottom border at y 70-71 instead of clipping. The
// nameplate moved from tile row 13 to row 12 (see its template) so
// the window-0 frame top row (row 14) no longer overwrites its
// bottom row."""

# The corrected repack comment (v1.5, Bug 2): the v1.4 packing put the
# preview's last 49 tiles and the frame tiles on top of the BG0
# tilemap (mapBase 31 = tiles 0x03C0-0x03FF), so every tilemap copy
# overwrote them with tilemap bytes (colourful garbage in the preview
# box, invisible message-box frame). The preview + frame tiles move
# to the free low range 0x0001-0x008D; tile 0 stays all-zero (empty
# tilemap cells reference it and it must stay transparent).
NEW_REPACK_COMMENT = """// Generations (v1.4, fix-starter-windows): window tile repack + nameplate + hint geometry.
// v1.2 packed the region list at baseBlock 0x02A8, which is exactly
// where LoadUserWindowBorderGfx loads the window-0 frame tiles
// (CB2_ChooseStarter) and where DrawStdFrame / CreateYesNoMenu point
// (0x2A8). Every region-list text print flushed the list tiles over
// the frame tiles, so the bottom message box showed dark frame
// artifacts on its left/right edges. New packing (BG0 tiles, two
// ranges - the v1.4 single range was wrong, see below): window 0
// 0x0200 (96), confirm 0x0260 (20), nameplate 0x0274 (20), region
// 0x0288 (99), starter list 0x02EB (130), preview 0x0001 (132),
// frame tiles 0x0085 (9). Total 506 tiles; highest tile 0x036C.
// CORRECAO v1.5 (Bug 2): the v1.4 packing ended at 0x03FA, but BG0's
// tilemap (mapBaseIndex 31, VRAM 0x0600F800) starts at tile 0x03C0,
// so the preview's last 49 tiles (0x03C0-0x03F0) and the frame tiles
// (0x03F1-0x03F9) shared VRAM with the tilemap. Every redraw frame
// copies the tilemap AFTER the tile data (DMA3 manager is FIFO), so
// those tiles were overwritten with tilemap-entry bytes: colourful
// garbage in the preview box's bottom rows (beside/under the sprite,
// divider + category line) and an invisible message-box frame. The
// preview + frame tiles now live in the free low range 0x0001-0x008D
// (tile 0 stays all-zero: empty tilemap cells reference it and it
// must stay transparent). Region height 8 -> 9 tiles (72 px) so the
// "A: ESCOLHER" hint at y 52 (15 px narrow glyphs, ends y 67) fits
// above the 2 px bottom border at y 70-71 instead of clipping. The
// nameplate moved from tile row 13 to row 12 (see its template) so
// the window-0 frame top row (row 14) no longer overwrites its
// bottom row."""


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
        "Pokemon Emerald: Generations - starter window geometry fix (Bug 3, v1.4; CORRECTED v1.5 for Bug 2)",
        "Script: v14-fixes/scripts/apply_edu_fix_starter_windows.py",
        "File patched: src/starter_choose.c",
        "",
        "Root causes (see the script header for the full evidence):",
        "1. Region list 11x8 tiles (64 px); hint 'A: ESCOLHER' at y 52 in",
        "   FONT_NARROW (15 px glyphs) ends at y 67 -> bottom 3 px clipped.",
        "2. Nameplate at tiles (1,13): its bottom row (14) is overwritten by",
        "   the window-0 frame top row (frame ring is drawn 1 tile outside",
        "   window 0, which starts at row 15).",
        "3. Region list baseBlock 0x02A8 collides with the window-0 frame",
        "   tiles loaded at 0x2A8 (LoadUserWindowBorderGfx / DrawStdFrame /",
        "   CreateYesNoMenu) -> dark frame artifacts on the message box.",
        "4. Preview category line at y 66 in an 80 px window ends at y 81",
        "   -> bottom 1 px clipped.",
        "5. CORRECAO v1.5 (Bug 2): the v1.4 packing (preview 0x036D, frame",
        "   0x03F1) put 49 preview tiles + 9 frame tiles on top of the BG0",
        "   tilemap (mapBase 31 = tiles 0x03C0-0x03FF); every tilemap copy",
        "   overwrote them with tilemap bytes -> colourful garbage beside",
        "   / under the preview sprite and an invisible message-box frame.",
        "   Preview moved to 0x0001, frame tiles to 0x0085 (free low range,",
        "   tile 0 kept all-zero).",
        "",
        "Changes applied:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend(
        [
            "",
            "New BG0 tile packing (two ranges): low 0x0001-0x008D: preview",
            "0x0001 (132), frame tiles 0x0085 (9); high 0x0200-0x036C:",
            "window 0 0x0200 (96), confirm 0x0260 (20), nameplate 0x0274",
            "(20), region 0x0288 (99), starter list 0x02EB (130). Total",
            "506 tiles; highest tile 0x036C, clear of the BG0 tilemap.",
            "",
            "Layout kept: list left, preview right, nameplate + question",
            "below (Pokemon Journey design). Verify in mGBA: region list",
            "shows 'A: ESCOLHER' whole, 'Prof. Birch' nameplate whole,",
            "bottom message box frame clean, preview category line whole,",
            "preview box solid white beside/under the sprite (no garbage).",
        ]
    )
    return "\n".join(lines) + "\n"


def patch_starter_windows_migration(root: Path, dry_run: bool) -> str:
    """Migrate a tree already patched by the ORIGINAL v1.4 script
    (marker present, preview still at 0x036D, frame tiles at 0x03F1)
    to the corrected packing. Only the repack moves; the geometry
    fixes (region height, nameplate row, text y) stay untouched."""
    path = "src/starter_choose.c"
    src = read_text(root, path)

    changes: list[str] = []
    src = replace_exact(src, OLD_REPACK_COMMENT, NEW_REPACK_COMMENT, 1,
                        "repack comment: corrected packing (migration)")
    src = replace_exact(
        src, ".baseBlock = 0x036D", ".baseBlock = 0x0001", 1,
        "preview template baseBlock 0x036D -> 0x0001 (migration)",
    )
    for old, new, label in (
        ("LoadUserWindowBorderGfx(0, 0x03F1, BG_PLTT_ID(13));",
         "LoadUserWindowBorderGfx(0, 0x0085, BG_PLTT_ID(13));",
         "frame tiles load 0x03F1 -> 0x0085 (migration)"),
        ("DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x03F1, 0xD);",
         "DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x0085, 0xD);",
         "region-screen frame 0x03F1 -> 0x0085 (migration)"),
        ("CreateYesNoMenu(&sWindowTemplate_ConfirmStarter, 0x03F1, 0xD, 0);",
         "CreateYesNoMenu(&sWindowTemplate_ConfirmStarter, 0x0085, 0xD, 0);",
         "confirm Yes/No frame 0x03F1 -> 0x0085 (migration)"),
    ):
        src = replace_exact(src, old, new, 1, label)
    changes.append("Preview: baseBlock 0x036D -> 0x0001 (clear of the BG0 tilemap).")
    changes.append("Frame tiles: 0x03F1 -> 0x0085 (CB2 load, region frame, confirm Yes/No frame).")
    changes.append("Repack comment updated to the corrected packing.")

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes (migration):")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, path, src)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print(f"Applied starter window geometry fix (Bug 3) migration to {path}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def patch_starter_windows(root: Path, dry_run: bool) -> str:
    path = "src/starter_choose.c"
    src = read_text(root, path)

    if MARKER in src:
        # Already patched by the v1.4 script (original or corrected).
        # If the OLD packing is still there, migrate just the repack;
        # otherwise there is nothing to do. NOTE: match the exact code
        # patterns, not bare substrings - the corrected repack comment
        # itself mentions 0x036D/0x03F1 as history.
        if (".baseBlock = 0x036D" in src
                or "LoadUserWindowBorderGfx(0, 0x03F1, BG_PLTT_ID(13));" in src):
            return patch_starter_windows_migration(root, dry_run)
        return "SKIPPED: marker already present, fix-starter-windows already applied; no changes made."

    changes: list[str] = []

    # --- 1+3. Region list: height 8 -> 9, baseBlock 0x02A8 -> 0x0288,
    # with the marker + repack note. -------------------------------
    src = replace_exact(
        src,
        """static const struct WindowTemplate sWindowTemplate_RegionList =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 2,
    .width = 11,
    .height = 8,
    .paletteNum = 14,
    .baseBlock = 0x02A8
};""",
        NEW_REPACK_COMMENT + """
static const struct WindowTemplate sWindowTemplate_RegionList =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 2,
    .width = 11,
    .height = 9,
    .paletteNum = 14,
    .baseBlock = 0x0288
};""",
        1,
        "region list template: height 9, baseBlock 0x0288",
    )
    changes.append("Region list: 11x8 @ 0x02A8 -> 11x9 @ 0x0288 (hint fits, no frame-tile collision).")

    # --- Starter list: baseBlock 0x0300 -> 0x02EB (repack). ---------
    src = replace_exact(
        src,
        """static const struct WindowTemplate sWindowTemplate_StarterList =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 2,
    .width = 13,
    .height = 10,
    .paletteNum = 14,
    .baseBlock = 0x0300
};""",
        """static const struct WindowTemplate sWindowTemplate_StarterList =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 2,
    .width = 13,
    .height = 10,
    .paletteNum = 14,
    .baseBlock = 0x02EB
};""",
        1,
        "starter list template: baseBlock 0x02EB",
    )
    changes.append("Starter list: baseBlock 0x0300 -> 0x02EB (repack).")

    # --- Preview: height 10 -> 11, baseBlock 0x0382 -> 0x036D. ------
    # 12x11 = 88 px, so the category line at y 66 (15 px glyphs, ends
    # y 81) fits above the bottom border at y 86-87.
    # --- Preview: height 10 -> 11, baseBlock 0x0382 -> 0x0001.
    # 12x11 = 88 px, so the category line at y 66 (15 px glyphs, ends
    # y 81) fits above the bottom border at y 86-87. CORRECAO v1.5
    # (Bug 2): the v1.4 baseBlock 0x036D put the preview's last 49
    # tiles (0x03C0-0x03F0) on top of the BG0 tilemap (mapBase 31 =
    # tiles 0x03C0-0x03FF); every tilemap copy overwrote them with
    # tilemap bytes (colourful garbage beside/under the sprite). The
    # preview moves to the free low range 0x0001 (tile 0 stays
    # all-zero: empty tilemap cells reference it).
    src = replace_exact(
        src,
        """static const struct WindowTemplate sWindowTemplate_Preview =
{
    .bg = 0,
    .tilemapLeft = 17,
    .tilemapTop = 1,
    .width = 12,
    .height = 10,
    .paletteNum = 14,
    .baseBlock = 0x0382
};""",
        """static const struct WindowTemplate sWindowTemplate_Preview =
{
    .bg = 0,
    .tilemapLeft = 17,
    .tilemapTop = 1,
    .width = 12,
    .height = 11,
    .paletteNum = 14,
    .baseBlock = 0x0001
};""",
        1,
        "preview template: height 11, baseBlock 0x0001",
    )
    changes.append("Preview: 12x10 @ 0x0382 -> 12x11 @ 0x0001 (category line fits; clear of the BG0 tilemap).")

    # --- Nameplate: tile row 13 -> 12 (clear of the window-0 frame
    # top row at row 14, and clear of the starter list ending row 11).
    src = replace_exact(
        src,
        """static const struct WindowTemplate sWindowTemplate_BirchNameplate =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 13,
    .width = 10,
    .height = 2,
    .paletteNum = 14,
    .baseBlock = 0x0274
};""",
        """static const struct WindowTemplate sWindowTemplate_BirchNameplate =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 12,
    .width = 10,
    .height = 2,
    .paletteNum = 14,
    .baseBlock = 0x0274
};""",
        1,
        "nameplate template: tilemapTop 13 -> 12",
    )
    changes.append("Nameplate: tiles (1,13) -> (1,12) (bottom row no longer under the message-box frame).")

    # --- Nameplate text: y 1 -> 0 (15 px glyphs fit the 16 px window
    # with 1 px to spare instead of ending exactly on its edge). -----
    src = replace_exact(
        src,
        "AddTextPrinterParameterized3(sBirchNameplateWindowId, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, sText_BirchNameplate, 80), 1, sTextColors, 0, sText_BirchNameplate);",
        "AddTextPrinterParameterized3(sBirchNameplateWindowId, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, sText_BirchNameplate, 80), 0, sTextColors, 0, sText_BirchNameplate);",
        1,
        "nameplate text y 1 -> 0",
    )
    changes.append("Nameplate text: y 1 -> 0 (15 px glyphs fit the 16 px window).")

    # --- Frame tiles: 0x2A8 -> 0x0085 in all three places that use
    # them (CB2 load, region-screen frame, confirm Yes/No frame).
    # CORRECAO v1.5 (Bug 2): the v1.4 target 0x03F1 sits inside the
    # BG0 tilemap (tiles 0x03C0-0x03FF), so every tilemap copy
    # overwrote the 9 frame tiles with zeros (tilemap rows 24-28 are
    # empty) and the message-box / Yes-No frame rendered INVISIBLE.
    # 0x0085 (right after the preview at 0x0001-0x0084) is free and
    # clear of the tilemap.
    src = replace_exact(
        src,
        "LoadUserWindowBorderGfx(0, 0x2A8, BG_PLTT_ID(13));",
        "LoadUserWindowBorderGfx(0, 0x0085, BG_PLTT_ID(13));",
        1,
        "frame tiles load 0x2A8 -> 0x0085",
    )
    src = replace_exact(
        src,
        "DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x2A8, 0xD);",
        "DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x0085, 0xD);",
        1,
        "region-screen frame 0x2A8 -> 0x0085",
    )
    src = replace_exact(
        src,
        "CreateYesNoMenu(&sWindowTemplate_ConfirmStarter, 0x2A8, 0xD, 0);",
        "CreateYesNoMenu(&sWindowTemplate_ConfirmStarter, 0x0085, 0xD, 0);",
        1,
        "confirm Yes/No frame 0x2A8 -> 0x0085",
    )
    changes.append("Frame tiles: 0x2A8 -> 0x0085 (CB2 load, region frame, confirm Yes/No frame; clear of the BG0 tilemap, frame visible again).")

    # --- Stale dimension comments (preview is now 12x11, 96x88 px).
    src = replace_exact(
        src,
        "It is 12x10 tiles (96x80 px), bigger",
        "It is 12x11 tiles (96x88 px), bigger",
        1,
        "preview size comment 12x10 -> 12x11",
    )
    src = replace_exact(
        src,
        "// Top of the 12x10 preview box (tiles 17,1 -> px x136-232, y8-88):",
        "// Top of the 12x11 preview box (tiles 17,1 -> px x136-232, y8-96):",
        1,
        "preview box comment 12x10 -> 12x11",
    )
    changes.append("Stale preview size comments updated to 12x11 (96x88 px).")

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, path, src)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print(f"Applied starter window geometry fix (Bug 3) to {path}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Fix v1.2 starter-selection window geometry (Bug 3), corrected v1.5 for the preview-garbage tilemap overlap (Bug 2).")
    parser.add_argument("--repo", default=".", help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_starter_windows(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        # Leave a report documenting the skip, but never overwrite the
        # full report from the original apply.
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - starter window geometry fix (Bug 3, v1.4)\n"
                "SKIPPED: marker already present, fix already applied; no changes made.\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"Report written to build/{REPORT_NAME}.")
        return
    if not args.dry_run:
        print("Applied Pokemon Emerald: Generations starter window geometry fix (Bug 3) successfully.")


if __name__ == "__main__":
    main()
