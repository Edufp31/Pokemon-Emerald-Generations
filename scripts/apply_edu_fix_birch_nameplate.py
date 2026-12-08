#!/usr/bin/env python3
"""Fix the "Prof. Birch" nameplate on the starter screen (Bug 1, v1.5).

Applies on top of the v1.2 starter script
(main-menu-visual/scripts/apply_edu_starter_v12.py) AND the v1.4
starter window geometry fix
(scripts/apply_edu_fix_starter_windows.py). It must run AFTER both:
it anchors on the v1.4 nameplate position (tile row 12, text y 0).

Bug (Eduardo, mGBA test of the v1.5 build #74): the name "Prof.
Birch" sits on a BLACK rectangle. Only the name's background is
wrong - NOT the lab/bag scene behind the screen.

Root cause (verified against the pinned upstream
ff218fcf18679e87e61a2b2523c83aa9e3f0df69 and the v1.2+v1.4-patched
src/starter_choose.c): the v1.2 Journey design made the nameplate a
black box on purpose - ShowBirchNameplate fills the 10x2 window with
PIXEL_FILL(15), and CB2_ChooseStarter sets palette 14 index 15 to
black (RGB_BLACK) on this screen only, because the textbox palette
has no black entry. The text is printed white (sTextColors) on top.
Eduardo wants that black background gone - only the name.

Fix (this script, src/starter_choose.c only):
1. Nameplate fill PIXEL_FILL(15) -> PIXEL_FILL(1): white, like every
   other panel on this screen (region list, starter list, preview
   box, bottom message box). The black rectangle is gone.
2. Nameplate text white -> dark grey: white text on white would be
   invisible. A new file-static colors array
   sTextColors_BirchNameplate = {TRANSPARENT, DARK_GRAY, LIGHT_GRAY}
   (same dark-grey-on-white as the list/category/question text) is
   used for the name. (static const, file scope -> .rodata;
   starter_choose.o is listed in the linker's .rodata, and no
   initialised writable static is added - the #72 pattern is not
   repeated.)
3. The black palette hack is removed: CB2_ChooseStarter no longer
   sets palette 14 index 15 to black. Nothing else on this screen
   uses index 15 (fills use 1, borders use 8, text uses 1/2/3), so
   the entry goes back to the textbox palette's slate blue and no
   black remains on the screen.
4. The nameplate is aligned with the message box it speaks for:
   tilemapLeft 1 -> 3, so its left edge lines up with window 0 (the
   bottom question box, tiles (3,15)). It stays at tile row 12
   (rows 12-13, clear of the window-0 frame top row at 14 and of
   the starter list ending at row 11), so it reads as the speaker
   tab of the question "Qual POKEMON sera o seu primeiro
   parceiro?" / "O PROF. BIRCH ESTA EM PERIGO!..." instead of a
   floating label. No border is drawn on the 10x2 nameplate: its
   15 px glyphs already fill the 16 px window (v1.4), so a 2 px
   in-window border would be overwritten by the glyphs.

Files patched: src/starter_choose.c only. No accents in added
strings. Idempotent: a marker comment is left in the file and a
second run skips without duplicating anything.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// Generations (v1.5, fix-birch-nameplate): white nameplate, no black background."
REPORT_NAME = "edu_fix_birch_nameplate_report.txt"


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
        "Pokemon Emerald: Generations - 'Prof. Birch' nameplate fix (Bug 1, v1.5)",
        "Script: scripts/apply_edu_fix_birch_nameplate.py",
        "File patched: src/starter_choose.c",
        "",
        "Root cause (see the script header for the full evidence):",
        "The v1.2 Journey nameplate filled its 10x2 window with",
        "PIXEL_FILL(15) and set palette 14 index 15 to black on this",
        "screen only, with the name printed white on top - a black",
        "rectangle behind 'Prof. Birch'. The lab/bag scene behind the",
        "screen is untouched; only the name's background was black.",
        "",
        "Changes applied:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend(
        [
            "",
            "Layout kept: list left, preview right, nameplate + question",
            "below (Pokemon Journey design). Verify in mGBA: the name",
            "'Prof. Birch' reads dark grey on a white tab aligned with",
            "the bottom message box, on the region screen, the starter",
            "list screen and the confirm screen; no black rectangle",
            "anywhere on the starter screens.",
        ]
    )
    return "\n".join(lines) + "\n"


def patch_birch_nameplate(root: Path, dry_run: bool) -> str:
    path = "src/starter_choose.c"
    src = read_text(root, path)

    if MARKER in src:
        return "SKIPPED: marker already present, fix-birch-nameplate already applied; no changes made."

    changes: list[str] = []

    # --- 1+4. Nameplate template: align with the message box
    # (tilemapLeft 1 -> 3) and update its comment. The row stays 12.
    src = replace_exact(
        src,
        """// Black "Prof. Birch" nameplate (Journey style), bottom-left above
// the message box. 10x2 tiles; see ShowBirchNameplate for the black
// fill (palette 14 index 15, set to black on this screen only).
static const struct WindowTemplate sWindowTemplate_BirchNameplate =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 12,
    .width = 10,
    .height = 2,
    .paletteNum = 14,
    .baseBlock = 0x0274
};""",
        """// "Prof. Birch" nameplate (Journey style), speaker tab of the
// bottom message box: white fill, dark-grey text, left edge aligned
// with window 0 (tiles (3,15)). 10x2 tiles at row 12, clear of the
// window-0 frame top row (row 14) and of the starter list (ends row
// 11). v1.5: the v1.2 black fill is gone (see ShowBirchNameplate).
static const struct WindowTemplate sWindowTemplate_BirchNameplate =
{
    .bg = 0,
    .tilemapLeft = 3,
    .tilemapTop = 12,
    .width = 10,
    .height = 2,
    .paletteNum = 14,
    .baseBlock = 0x0274
};""",
        1,
        "nameplate template: tilemapLeft 1 -> 3 (aligned with message box)",
    )
    changes.append("Nameplate: tiles (1,12) -> (3,12) (left edge aligned with the bottom message box).")

    # --- 2. Dark-grey nameplate text colors, next to sTextColors.
    # File-scope static const -> .rodata (starter_choose.o is listed
    # there); no initialised writable static, so no #72 risk.
    src = replace_exact(
        src,
        "static const u8 sTextColors[] = {TEXT_COLOR_TRANSPARENT, TEXT_COLOR_WHITE, TEXT_COLOR_LIGHT_GRAY};",
        """static const u8 sTextColors[] = {TEXT_COLOR_TRANSPARENT, TEXT_COLOR_WHITE, TEXT_COLOR_LIGHT_GRAY};

// Nameplate text colors (v1.5, fix-birch-nameplate): dark grey on
// transparent, so the name reads on the white nameplate like every
// other text on this screen (the old white-on-black is gone).
static const u8 sTextColors_BirchNameplate[] = {TEXT_COLOR_TRANSPARENT, TEXT_COLOR_DARK_GRAY, TEXT_COLOR_LIGHT_GRAY};""",
        1,
        "nameplate text colors array",
    )
    changes.append("New sTextColors_BirchNameplate (transparent / dark grey / light grey).")

    # --- 3. Remove the black palette hack (palette 14 index 15).
    src = replace_exact(
        src,
        """    LoadPalette(GetOverworldTextboxPalettePtr(), BG_PLTT_ID(14), PLTT_SIZE_4BPP);
    {
        // Generations (v1.2, Journey style): black for the "Prof.
        // Birch" nameplate (see ShowBirchNameplate).
        u16 black = RGB_BLACK;
        LoadPalette(&black, BG_PLTT_ID(14) + 15, PLTT_SIZEOF(1));
    }""",
        """    LoadPalette(GetOverworldTextboxPalettePtr(), BG_PLTT_ID(14), PLTT_SIZE_4BPP);""",
        1,
        "remove palette 14 index 15 = black hack",
    )
    changes.append("Removed the palette 14 index 15 = black hack (nothing else on this screen uses index 15).")

    # --- 1+2. ShowBirchNameplate: white fill + dark-grey text.
    src = replace_exact(
        src,
        """static void ShowBirchNameplate(void)
{
    // Black nameplate with white text, bottom-left above the message
    // box (Journey style). Created once; redrawn on every entry to
    // the region / starter screens. It is never cleared by
    // ClearStarterWindows (it is shown on all three screens, list
    // and confirm alike); the overworld re-inits the windows on exit.
    if (sBirchNameplateWindowId == WINDOW_NONE)
        sBirchNameplateWindowId = AddWindow(&sWindowTemplate_BirchNameplate);
    FillWindowPixelBuffer(sBirchNameplateWindowId, PIXEL_FILL(15));
    AddTextPrinterParameterized3(sBirchNameplateWindowId, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, sText_BirchNameplate, 80), 0, sTextColors, 0, sText_BirchNameplate);
    PutWindowTilemap(sBirchNameplateWindowId);
    ScheduleBgCopyTilemapToVram(0);
}""",
        """// Generations (v1.5, fix-birch-nameplate): white nameplate, no black background.
static void ShowBirchNameplate(void)
{
    // White nameplate with dark-grey text, speaker tab of the bottom
    // message box (Journey style). Created once; redrawn on every
    // entry to the region / starter screens. It is never cleared by
    // ClearStarterWindows (it is shown on all three screens, list
    // and confirm alike); the overworld re-inits the windows on exit.
    // v1.5: the fill was PIXEL_FILL(15) (black, palette 14 index 15
    // set to black on this screen) - Eduardo wants only the name,
    // no black background. The fill is now PIXEL_FILL(1) (white, like
    // every other panel here) and the text is dark grey.
    if (sBirchNameplateWindowId == WINDOW_NONE)
        sBirchNameplateWindowId = AddWindow(&sWindowTemplate_BirchNameplate);
    FillWindowPixelBuffer(sBirchNameplateWindowId, PIXEL_FILL(1));
    AddTextPrinterParameterized3(sBirchNameplateWindowId, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, sText_BirchNameplate, 80), 0, sTextColors_BirchNameplate, 0, sText_BirchNameplate);
    PutWindowTilemap(sBirchNameplateWindowId);
    ScheduleBgCopyTilemapToVram(0);
}""",
        1,
        "ShowBirchNameplate: white fill + dark-grey text",
    )
    changes.append("ShowBirchNameplate: fill PIXEL_FILL(15) black -> PIXEL_FILL(1) white; text white -> dark grey.")

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, path, src)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print(f"Applied 'Prof. Birch' nameplate fix (Bug 1) to {path}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Fix the 'Prof. Birch' nameplate: remove the black background (Bug 1, v1.5).")
    parser.add_argument("--repo", default=".", help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_birch_nameplate(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        # Leave a report documenting the skip, but never overwrite the
        # full report from the original apply.
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - 'Prof. Birch' nameplate fix (Bug 1, v1.5)\n"
                "SKIPPED: marker already present, fix already applied; no changes made.\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"Report written to build/{REPORT_NAME}.")
        return
    if not args.dry_run:
        print("Applied Pokemon Emerald: Generations 'Prof. Birch' nameplate fix (Bug 1) successfully.")


if __name__ == "__main__":
    main()
