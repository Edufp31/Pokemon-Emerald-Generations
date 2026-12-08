#!/usr/bin/env python3
"""Remove the Pokedex category line from the starter-selection preview
(1.5.2) and fix the cut-off starter question (same screen).

Eduardo tested the 1.5.1 patch in mGBA (2026-12-08 18:30 BRT) and
decided the category text under the preview sprite ("PEIXE LAMA
POKEMON" for Mudkip) does not belong on the starter screen. The
category stays in the Pokedex and everywhere else in the game - only
the starter-selection preview loses it. Applies to all three regions
(Kanto, Johto, Hoenn): the preview is drawn by one shared function
(DrawStarterList), so one change covers all nine starters.

Changes (src/starter_choose.c only):
1. The category block in DrawStarterList is removed
   (CopyMonCategoryText + AddTextPrinterParameterized at y 66).
2. DrawPreviewDivider goes with it: the divider at local y 64 existed
   only to separate the sprite from the category line. The function
   (definition + prototype) is deleted, not just un-called: the
   Makefile builds with -Werror, so a leftover unused static
   function would fail the build.
3. The preview sprite is re-centred in its box: it was centred at
   y 40 (spanning y 8-72, its bottom edge touching the divider);
   the box is 12x11 tiles (96x88 px, screen y 8-96), so the centre
   is now y 52 (sprite spans y 20-84, 12 px margins top and bottom).
   x stays 184 (box centre, x 136-232). The confirm-animation
   sprite (Task_HandleStarterInput, created at 184,48 and animated
   to screen centre) is a separate creation and is NOT touched.
4. The starter question is split over two lines with an explicit
   "\\n" (see the overflow proof below). Wording unchanged.

Overflow proof for the question (not a mid-draw capture):
- The text printer never wraps: gflib/text.c only breaks lines on
  CHAR_NEWLINE; CopyGlyphToWindow clips any glyph that runs past
  the window's right edge ((width*8) - currentX). So a string wider
  than its window can never show its tail on a second line - the
  capture's cut-off tail is the final state, not a photo taken
  mid-draw.
- Window 0 (sWindowTemplates[0]) is 24 tiles wide = 192 px; the
  question starts at x 8, so 184 px are available.
- Measured with the pin's own tables (charmap.txt +
  gFontNormalLatinGlyphWidths in src/fonts.c, same sums as
  GetStringWidth): "Qual POKEMON sera o seu primeiro parceiro?"
  is 221 px - 37 px too wide. The capture shows exactly
  "Qual POKEMON sera o seu primeiro pa" (183 px: the next glyph,
  "r", starts at x 191 and is clipped to 1 px).
- After the break: line 1 "Qual POKEMON sera o seu primeiro" is
  168 px (< 184), line 2 "parceiro?" is 50 px. Vertical fit:
  sFontInfos[FONT_NORMAL].maxLetterHeight is 16, lineSpacing 0, so
  line 2 starts at y 17 and its 15 px glyphs end at y 32 - exactly
  the window's 32 px height. Precedent: the same window already
  shows two lines on the region screen (gText_BirchInTrouble has
  an explicit "\\n").
- The confirm line ("Entao, voce quer o X.") was measured for all
  nine starters too: longest is CHARMANDER at 161 px < 184, so it
  fits and is not touched.

Files patched: src/starter_choose.c only. No accents in added
strings. No new .c file, no save-layout change. Idempotent: a
marker comment is left at the change site and a second run skips
without duplicating anything.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// Generations (v1.5.2, fix-starter-category): no category line in"
REPORT_NAME = "edu_fix_starter_category_report.txt"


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
        "Pokemon Emerald: Generations - starter preview category removal + question line break (1.5.2)",
        "Script: scripts/apply_edu_fix_starter_category.py",
        "File patched: src/starter_choose.c",
        "",
        "Decision (Eduardo, 2026-12-08 18:30 BRT, mGBA capture): the",
        "Pokedex category under the preview sprite (\"PEIXE LAMA",
        "POKEMON\") does not belong on the starter screen. Category",
        "kept in the Pokedex and everywhere else.",
        "",
        "Overflow proof for the question (see the script header): the",
        "text printer never wraps (gflib/text.c clips glyphs at the",
        "window edge), window 0 fits 184 px from x 8, the question is",
        "221 px, and the capture shows exactly the 183 px that fit",
        "(\"...primeiro pa\"). After the break: line 1 is 168 px,",
        "line 2 is 50 px; both 15 px lines fit the 32 px window.",
        "",
        "Changes applied:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend(
        [
            "",
            "Layout kept: list left, preview right, nameplate + question",
            "below (Pokemon Journey design). Verify in mGBA, all three",
            "regions: no category text under the preview sprite, no",
            "divider line, sprite centred in its box, question on two",
            "lines (\"Qual POKEMON sera o seu primeiro\" / \"parceiro?\").",
        ]
    )
    return "\n".join(lines) + "\n"


def patch_starter_category(root: Path, dry_run: bool) -> str:
    path = "src/starter_choose.c"
    src = read_text(root, path)

    if MARKER in src:
        return "SKIPPED: marker already present, fix-starter-category already applied; no changes made."

    changes: list[str] = []

    # --- 1. Question string: explicit line break (overflow fix). ----
    # Anchor is the whole definition line; the replacement adds the
    # proof comment above it. The string keeps Eduardo's exact words.
    src = replace_exact(
        src,
        'static const u8 sText_StarterPartnerQuestion[] = _("Qual POKEMON sera o seu primeiro parceiro?");',
        """// Generations (v1.5.2, fix-starter-question): explicit line break.
// The text printer never wraps (gflib/text.c: CopyGlyphToWindow
// clips glyphs at the window edge), and the 42-char question is
// 221 px in a 24-tile (192 px) window starting at x 8 -> the tail
// ("parceiro?") was cut off. Line 1 is 168 px, line 2 is 50 px;
// window 0 is 4 tiles (32 px) tall, so both 15 px lines fit.
static const u8 sText_StarterPartnerQuestion[] = _("Qual POKEMON sera o seu primeiro\\nparceiro?");""",
        1,
        "question string: line break after 'primeiro'",
    )
    changes.append("Question: 'Qual POKEMON sera o seu primeiro parceiro?' split with an explicit \\n (221 px -> lines of 168 px and 50 px, both fit window 0).")

    # --- 2. ShowStarterQuestion comment: the category is gone. ------
    src = replace_exact(
        src,
        """    // Bottom question on the starter screen (Journey style). The
    // species name is in the list and the category is in the preview
    // box, so the bottom box carries only the question. Text starts
    // at x = 8, not x = 0 (see the clipping fix in the header).""",
        """    // Bottom question on the starter screen (Journey style). The
    // species name is in the list, so the bottom box carries only the
    // question (the category no longer shows in the preview, v1.5.2).
    // Text starts at x = 8, not x = 0 (see the clipping fix in the header).""",
        1,
        "ShowStarterQuestion comment: category no longer in preview",
    )
    changes.append("ShowStarterQuestion comment updated (category no longer in the preview).")

    # --- 3. Preview box comment: sprite is now centred. -------------
    src = replace_exact(
        src,
        """        // Plain white panel, no frame, like the sprite preview box in
        // Eduardo's example image. It is 12x11 tiles (96x88 px), bigger
        // than the 64x64 sprite, so the sprite sits inside it with
        // white space around it instead of touching the edges.""",
        """        // Plain white panel, no frame, like the sprite preview box in
        // Eduardo's example image. It is 12x11 tiles (96x88 px), bigger
        // than the 64x64 sprite, so the sprite sits centred inside it
        // with white space around it instead of touching the edges.""",
        1,
        "preview box comment: sprite centred",
    )
    changes.append("Preview box comment updated (sprite centred).")

    # --- 4. Remove the divider call + category block (DrawStarterList).
    # The marker lives in the replacement comment at this site. -------
    src = replace_exact(
        src,
        """    FillWindowPixelBuffer(sPreviewWindowId, PIXEL_FILL(1));
    DrawStarterWindowBorder(sPreviewWindowId);
    DrawPreviewDivider(sPreviewWindowId);
    {
        // Category line under the divider, centred (Journey style).
        u8 categoryText[32];
        u16 selectedSpecies = GetStarterPokemon(gTasks[taskId].tStarterSelection);
        CopyMonCategoryText(SpeciesToNationalPokedexNum(selectedSpecies), categoryText);
        AddTextPrinterParameterized(sPreviewWindowId, FONT_NARROW, categoryText, GetStringCenterAlignXOffset(FONT_NARROW, categoryText, 96), 66, 0, NULL);
    }""",
        """    FillWindowPixelBuffer(sPreviewWindowId, PIXEL_FILL(1));
    DrawStarterWindowBorder(sPreviewWindowId);
    // Generations (v1.5.2, fix-starter-category): no category line in
    // the starter preview (Eduardo, 2026-12-08): the Pokedex category
    // ("PEIXE LAMA POKEMON") does not belong on this screen. The
    // divider above it existed only to separate the category, so it
    // goes too; the sprite is vertically centred in the box instead
    // (see CreatePreviewSprite).""",
        1,
        "preview: divider call + category block removed",
    )
    changes.append("Preview: divider call and category block removed (CopyMonCategoryText + y 66 print).")
    changes.append("Marker comment left at the removal site (idempotency).")

    # --- 5. Delete DrawPreviewDivider (definition + prototype). ------
    # Unused static functions fail the build (-Werror), so the
    # function must go entirely, not just its call.
    src = replace_exact(
        src,
        """static void DrawPreviewDivider(u8 windowId)
{
    // Thin grey divider across the preview box (Journey style), 1 px
    // (palette 14 index 2, dark grey) at local y = 64, x = 8..87:
    // tile row 8, columns 1-10, first byte-row of each tile.
    u8 *tileData = gWindows[windowId].tileData;
    u8 width = gWindows[windowId].window.width;
    u8 col, i;
    for (col = 1; col <= 10; col++)
    {
        u8 *tile = tileData + (8 * width + col) * 32;
        for (i = 0; i < 4; i++)
            tile[i] = 0x22;
    }
}
""",
        "",
        1,
        "DrawPreviewDivider definition removed",
    )
    src = replace_exact(
        src,
        "static void DrawPreviewDivider(u8 windowId);\n",
        "",
        1,
        "DrawPreviewDivider prototype removed",
    )
    changes.append("DrawPreviewDivider deleted (definition + prototype): unused static would fail the build under -Werror.")

    # --- 6. Re-centre the preview sprite (y 40 -> 52). ---------------
    src = replace_exact(
        src,
        """    // Top of the 12x11 preview box (tiles 17,1 -> px x136-232, y8-96):
    // centre y 40 puts the 64x64 sprite at y 8-72, just above the
    // divider line at local y 64.
    spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 40);""",
        """    // Top of the 12x11 preview box (tiles 17,1 -> px x136-232, y8-96):
    // centre y 52 puts the 64x64 sprite at y 20-84, centred in the
    // 88 px box now that the divider + category line are gone (v1.5.2).
    spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 52);""",
        1,
        "preview sprite centre y 40 -> 52",
    )
    changes.append("Preview sprite: centre y 40 -> 52 (64x64 sprite spans y 20-84, centred in the 88 px box).")

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, path, src)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print(f"Applied starter preview category removal (1.5.2) to {path}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Remove the Pokedex category line from the starter-selection preview and fix the cut-off starter question (1.5.2).")
    parser.add_argument("--repo", default=".", help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_starter_category(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        # Leave a report documenting the skip, but never overwrite the
        # full report from the original apply.
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - starter preview category removal (1.5.2)\n"
                "SKIPPED: marker already present, fix already applied; no changes made.\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"Report written to build/{REPORT_NAME}.")
        return
    if not args.dry_run:
        print("Applied Pokemon Emerald: Generations starter preview category removal (1.5.2) successfully.")


if __name__ == "__main__":
    main()
