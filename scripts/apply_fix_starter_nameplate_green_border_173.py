#!/usr/bin/env python3
r"""Starter screen (1.7.3): remove the "Prof. Birch" nameplate, green
borders, atomic clear+redraw on region/starter switches.

Why (measured, Eduardo's video, grafica-18/scratch-bugs-173/video-edu)
------------------------------------------------------------------------
Eduardo's 1.7.3 mGBA video (TRANSCRICAO.md) shows two defects on the
starter-choice screen:

1. The nameplate. Switching region (KANTO -> JOHTO -> HOENN) or going
   back leaves "Prof. Birch" cut in half (capture
   image-c795bbee.png, video frames a_010/a_012 ~9.6 s). Cause, measured
   in src/starter_choose.c: the nameplate window (3,12, 10x2, baseBlock
   0x0274) was designed to be "never cleared" (ShowBirchNameplate
   comment), but the starter list window (1,2,13,10) is cleared by
   WindowFunc_ClearStdWindowAndFrameToTransparent (menu.c:820), which
   erases the rectangle (left-1, top-1, w+2, h+2) = rows 1-12, columns
   0-14 -- including the nameplate's whole top row. The nameplate is
   only redrawn when the next screen is entered, so the transition
   frame shows the name cut in half. Eduardo's decision (2026-12-10
   21:35 BRT): remove the name, it is not needed. This revokes the
   old decision ("professor name and question below"); only the
   question stays.

2. The torn frame. In the same transitions the old list and the old
   message are not erased before the new ones are drawn (frames a_040,
   ~10.1 s: old "O PROF. BIRCH ESTA EM PERIGO!..." still on screen
   while the new list is gone). Cause: the input handlers only switch
   the task function (gTasks[taskId].func = Task_Show...) -- the clear
   runs in frame N (input handler) and the redraw in frame N+1 (the new
   task function), so the intermediate frame shows the screen torn.
   The fix calls the show function directly in the same frame, so
   clear+redraw are atomic: no intermediate frame exists. The show
   functions already flush synchronously (AddTextPrinterParameterized
   with speed 0 renders synchronously + CopyWindowToVram, and the
   functions call PutWindowTilemap + ScheduleBgCopyTilemapToVram), so
   the direct call paints the new screen before the frame is shown.

What it does (1 file, src/starter_choose.c)
--------------------------------------------
A. Nameplate removed, completely: forward declaration, template
   (sWindowTemplate_BirchNameplate), text (sText_BirchNameplate),
   colors (sTextColors_BirchNameplate), window id
   (sBirchNameplateWindowId, declaration + init), the ShowBirchNameplate
   function and its 2 call sites (Task_ShowRegionList,
   Task_ShowStarterList). No window, no tiles, no ghost left behind.
B. Green borders (Eduardo: like the Birch intro dialogue box):
   * Lists (region / starter / preview): DrawStarterWindowBorder now
     paints palette 14 index 13 (0xDD byte) instead of index 8 (0x88).
     Index 13 of the message-box palette is the Birch green
     (0,248,152 measured in graphics/text_window/message_box.gbapal,
     entry 0x4fe0); index 8 is the old blue (48,80,200, entry 0x6546).
     No .pal edit: the palette is already loaded as palette 14 on
     this screen (LoadPalette(GetOverworldTextboxPalettePtr(),
     BG_PLTT_ID(14), ...) in CB2_ChooseStarter).
   * Question box (window 0): the user frame
     (DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x0085, 0xD),
     palette 13, dark grey-blue) is replaced by the Birch dialogue
     border -- a local copy of NewGameBirchSpeech_CreateDialogueWindowBorder
     (main_menu.c), reading the message-box frame tiles from 0x0274
     (the range freed by the nameplate) instead of 0xFC. The 14
     message-box tiles (gMessageBox_Gfx, 0x1C0 bytes) are loaded in
     CB2_ChooseStarter with LoadMessageBoxGfx(0, 0x0274, BG_PLTT_ID(15)).
     CallWindowFunction passes window 0's palette (14) to the border
     function, so the border renders in the message-box palette and
     its green is the exact Birch green. The Yes/No menu
     (CreateYesNoMenu, frame 0x0085) is untouched -- outside the scope
     ("list + question").
C. Atomic transitions: Task_HandleRegionInput (A),
   Task_HandleStarterInput (A sprite-failure path and B) and
   Task_DeclineStarter call Task_ShowStarterList / Task_ShowRegionList
   directly instead of switching gTasks[taskId].func to them. The show
   functions set tPhase and func at the end, so the flow is unchanged;
   the only difference is that the redraw happens in the same frame as
   the clear. The A path on the starter screen (confirm sprite flight)
   is untouched -- the old question during the flight is intentional.
D. Tile packing updated in the header comment: the nameplate's
   0x0274-0x0287 range is free; the 14 message-box frame tiles occupy
   0x0274-0x0281. Total 506 -> 500 tiles. Both packings are accepted:
   starter list at 0x02EB (tree-pc, accumulated 1.7.3 tree) and at
   0x008E (the 1.7.2 Bug 01 fix, as the CI chain has it) -- the code
   edits are identical in both; only the "highest tile" comment line
   differs.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * gflib/window.c: CallWindowFunction passes window.paletteNum as
    the 6th argument (the border function receives palette 14).
  * include/text_window.h declares LoadMessageBoxGfx.
  * src/text_window.c: LoadMessageBoxGfx loads gMessageBox_Gfx
    (0x1C0 = 14 tiles) and the overworld textbox palette.
  * graphics/text_window/message_box.gbapal: entry 13 == 0x4fe0
    (Birch green) and entry 8 == 0x6546 (old blue, differs).
    Chain-order correction (CI #118): the .gbapal is NOT a committed
    file -- it is generated at build time from the committed
    graphics/text_window/message_box.png (upstream Makefile rule
    "%.gbapal: %.png ; $(GFX) $< $@", gbagfx), so it only exists after
    a make. The nameplate step runs before Compile, so in the CI chain
    the .gbapal is absent and the check above cannot use it. The
    fallback reads the same 16 entries from the PNG's PLTE chunk
    (stdlib only, no PIL): entry 13 decodes to 0x4FE0 and entry 8 to
    0x6546, byte-identical to the .gbapal values. When the .gbapal
    DOES exist (a tree where a make already ran, as in the original
    19/19 gate), it is used exactly as before -- the original path is
    untouched. When neither file exists, the script still FAILs.
  * src/starter_choose.c loads the message-box palette into
    palette 14 (LoadPalette(GetOverworldTextboxPalettePtr(),
    BG_PLTT_ID(14), PLTT_SIZE_4BPP)).
  * Every anchor occurs exactly once (two accepted variants for the
    "highest tile" comment line).
  * All substitutions are computed in memory first; nothing is
    written until all of them check out.

Usage: apply_fix_starter_nameplate_green_border_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: none -- an isolated fix in src/starter_choose.c,
  with no chain order against the other 1.7.3 fixes. It applies on
  the accumulated 1.7.3 tree (starter list at 0x02EB) and on the CI
  chain (starter list at 0x008E, the 1.7.2 Bug 01 fix).
"""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

MARKER = "EDU_FIX_STARTER_NAMEPLATE_GREEN_173"

TARGET = "src/starter_choose.c"
WINDOW_C = "gflib/window.c"
TEXT_WINDOW_C = "src/text_window.c"
TEXT_WINDOW_H = "include/text_window.h"
MESSAGE_BOX_PAL = "graphics/text_window/message_box.gbapal"
MESSAGE_BOX_PNG = "graphics/text_window/message_box.png"

# --- A1: forward declaration: nameplate out, dialogue border in --------
OLD_FWD = "static void ShowBirchNameplate(void);\n"
NEW_FWD = (
    "static void StarterChoose_CreateDialogueWindowBorder(u8, u8, u8, u8, u8, u8);\n"
)

# --- A2: header comment --------------------------------------------------
OLD_HEADER = (
    "// Generations (v1.4, fix-starter-windows): window tile repack + nameplate + hint geometry.\n"
)
NEW_HEADER = (
    "// Generations (v1.4, fix-starter-windows): window tile repack + hint geometry.\n"
    "// 1.7.3: the \"Prof. Birch\" nameplate is gone (Eduardo: no name, question\n"
    "// only); its 0x0274-0x0287 range now holds the 14 message-box frame tiles\n"
    "// (0x0274-0x0281) that draw the green Birch dialogue border on window 0.\n"
)

# --- A3: packing line ----------------------------------------------------
OLD_PACK = "// 0x0200 (96), confirm 0x0260 (20), nameplate 0x0274 (20), region\n"
NEW_PACK = "// 0x0200 (96), confirm 0x0260 (20), msg-box frame 0x0274 (14), region\n"

# --- A4: total line (two packings) ---------------------------------------
OLD_TOTAL_A = "// frame tiles 0x0085 (9). Total 506 tiles; highest tile 0x036C.\n"
NEW_TOTAL_A = "// frame tiles 0x0085 (9). Total 500 tiles; highest tile 0x036C.\n"
OLD_TOTAL_B = "// frame tiles 0x0085 (9). Total 506 tiles; highest tile 0x02EA.\n"
NEW_TOTAL_B = "// frame tiles 0x0085 (9). Total 500 tiles; highest tile 0x02EA.\n"

# --- A5: nameplate-moved sentence ----------------------------------------
OLD_MOVED = (
    "// nameplate moved from tile row 13 to row 12 (see its template) so\n"
    "// the window-0 frame top row (row 14) no longer overwrites its\n"
    "// bottom row.\n"
)
NEW_MOVED = (
    "// 1.7.3: the nameplate is gone (see above) -- its row-12 tab no longer\n"
    "// exists, so the window-0 frame top row (row 14) has nothing to\n"
    "// overwrite above it.\n"
)

# --- A6: nameplate template + text ---------------------------------------
OLD_TEMPLATE = (
    "// \"Prof. Birch\" nameplate (Journey style), speaker tab of the\n"
    "// bottom message box: white fill, dark-grey text, left edge aligned\n"
    "// with window 0 (tiles (3,15)). 10x2 tiles at row 12, clear of the\n"
    "// window-0 frame top row (row 14) and of the starter list (ends row\n"
    "// 11). v1.5: the v1.2 black fill is gone (see ShowBirchNameplate).\n"
    "static const struct WindowTemplate sWindowTemplate_BirchNameplate =\n"
    "{\n"
    "    .bg = 0,\n"
    "    .tilemapLeft = 3,\n"
    "    .tilemapTop = 12,\n"
    "    .width = 10,\n"
    "    .height = 2,\n"
    "    .paletteNum = 14,\n"
    "    .baseBlock = 0x0274\n"
    "};\n"
    "\n"
    "static const u8 sText_BirchNameplate[] = _(\"Prof. Birch\");\n"
)
NEW_TEMPLATE = (
    "// 1.7.3 [" + MARKER + "]: the \"Prof. Birch\" nameplate template\n"
    "// and text are gone (Eduardo: no name on this screen, question\n"
    "// only). Its tile range 0x0274-0x0287 is free and now holds the 14\n"
    "// message-box frame tiles (LoadMessageBoxGfx in CB2_ChooseStarter),\n"
    "// which draw the green dialogue border on window 0.\n"
)

# --- A7: nameplate window id ---------------------------------------------
OLD_ID = "static u8 sBirchNameplateWindowId;\n"

# --- A8: nameplate text colors -------------------------------------------
OLD_COLORS = (
    "// Nameplate text colors (v1.5, fix-birch-nameplate): dark grey on\n"
    "// transparent, so the name reads on the white nameplate like every\n"
    "// other text on this screen (the old white-on-black is gone).\n"
    "static const u8 sTextColors_BirchNameplate[] = {TEXT_COLOR_TRANSPARENT, TEXT_COLOR_DARK_GRAY, TEXT_COLOR_LIGHT_GRAY};\n"
)

# --- A9: setup: load the message-box frame tiles, drop the id init -------
OLD_LOAD = "    LoadUserWindowBorderGfx(0, 0x0085, BG_PLTT_ID(13));\n"
NEW_LOAD = (
    "    LoadUserWindowBorderGfx(0, 0x0085, BG_PLTT_ID(13));\n"
    "    // 1.7.3 [" + MARKER + "]: message-box frame tiles\n"
    "    // (gMessageBox_Gfx, 14 tiles) in the range freed by the removed\n"
    "    // nameplate (0x0274-0x0281); window 0's dialogue border below draws\n"
    "    // from them, so it is the same green Birch border as the intro.\n"
    "    LoadMessageBoxGfx(0, 0x0274, BG_PLTT_ID(15));\n"
)
OLD_ID_INIT = "    sBirchNameplateWindowId = WINDOW_NONE;\n"

# --- A10: Task_ShowRegionList: no nameplate, green dialogue border -------
OLD_REGION_SHOW = (
    "    DrawRegionList(taskId);\n"
    "    ShowBirchNameplate();\n"
    "    FillWindowPixelBuffer(0, PIXEL_FILL(1));\n"
    "    DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x0085, 0xD);\n"
)
NEW_REGION_SHOW = (
    "    DrawRegionList(taskId);\n"
    "    FillWindowPixelBuffer(0, PIXEL_FILL(1));\n"
    "    // 1.7.3 [" + MARKER + "]: green Birch dialogue border\n"
    "    // (message-box frame tiles at 0x0274, palette 14) instead of\n"
    "    // the user frame at 0x0085 / palette 13 (dark grey-blue).\n"
    "    CallWindowFunction(0, StarterChoose_CreateDialogueWindowBorder);\n"
)

# --- A11: DrawStarterWindowBorder: blue 0x88 -> green 0xDD ---------------
OLD_BORDER_C1 = (
    "    // Journey-style blue border (2 px, palette 14 index 8, the\n"
    "    // message-box blue), drawn INSIDE the window's own pixel buffer,\n"
)
NEW_BORDER_C1 = (
    "    // 1.7.3 [" + MARKER + "]: green border (2 px, palette 14\n"
    "    // index 13, the Birch message-box green (0,248,152)), drawn\n"
    "    // INSIDE the window's own pixel buffer,\n"
)
OLD_BORDER_C2 = (
    "    // low nibble = left pixel); a whole byte of 0x88 is two blue\n"
    "    // pixels, so the edges are set a byte at a time.\n"
)
NEW_BORDER_C2 = (
    "    // low nibble = left pixel); a whole byte of 0xDD is two green\n"
    "    // pixels, so the edges are set a byte at a time.\n"
)

# --- A12: ShowBirchNameplate function -> dialogue border function --------
OLD_NAMEPLATE_FN = (
    "// Generations (v1.5, fix-birch-nameplate): white nameplate, no black background.\n"
    "static void ShowBirchNameplate(void)\n"
    "{\n"
    "    // White nameplate with dark-grey text, speaker tab of the bottom\n"
    "    // message box (Journey style). Created once; redrawn on every\n"
    "    // entry to the region / starter screens. It is never cleared by\n"
    "    // ClearStarterWindows (it is shown on all three screens, list\n"
    "    // and confirm alike); the overworld re-inits the windows on exit.\n"
    "    // v1.5: the fill was PIXEL_FILL(15) (black, palette 14 index 15\n"
    "    // set to black on this screen) - Eduardo wants only the name,\n"
    "    // no black background. The fill is now PIXEL_FILL(1) (white, like\n"
    "    // every other panel here) and the text is dark grey.\n"
    "    if (sBirchNameplateWindowId == WINDOW_NONE)\n"
    "        sBirchNameplateWindowId = AddWindow(&sWindowTemplate_BirchNameplate);\n"
    "    FillWindowPixelBuffer(sBirchNameplateWindowId, PIXEL_FILL(1));\n"
    "    AddTextPrinterParameterized3(sBirchNameplateWindowId, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, sText_BirchNameplate, 80), 0, sTextColors_BirchNameplate, 0, sText_BirchNameplate);\n"
    "    PutWindowTilemap(sBirchNameplateWindowId);\n"
    "    ScheduleBgCopyTilemapToVram(0);\n"
    "}\n"
)
# Same shape as NewGameBirchSpeech_CreateDialogueWindowBorder
# (main_menu.c), but the message-box frame tiles sit at 0x0274
# (tile index k -> 0x0274 + k), not 0xFC. The side fills use
# height + 1 (5 for this 4-tall window): they cover the 4 window rows
# plus the bottom-border row, whose two end cells are then overwritten
# by the bottom-row corner tiles below -- exactly the Birch geometry.
NEW_BORDER_FN = (
    "// 1.7.3 [" + MARKER + "]: green Birch dialogue border for\n"
    "// window 0 (the question box). Same shape as\n"
    "// NewGameBirchSpeech_CreateDialogueWindowBorder (main_menu.c), but\n"
    "// reading the message-box frame tiles from 0x0274 -- the range freed\n"
    "// by the removed nameplate -- instead of 0xFC. CallWindowFunction\n"
    "// passes window 0's palette (14 = message-box palette, whose index 13\n"
    "// is the Birch green), so the border is the same green as the intro.\n"
    "// Tiles (gMessageBox_Gfx, 14 tiles, loaded by LoadMessageBoxGfx in\n"
    "// CB2_ChooseStarter): 1 = top-left corner, 3 = top shoulder,\n"
    "// 4 = top edge, 5 = top shoulder, 6 = top-right corner, 7 = left\n"
    "// edge, 9 = white fill, 10 = right edge; the bottom row is the same\n"
    "// tiles with V_FLIP. The border sits 2 tiles left and 1 tile\n"
    "// above/right of the window, exactly like the Birch dialogue box.\n"
    "static void StarterChoose_CreateDialogueWindowBorder(u8 bg, u8 x, u8 y, u8 width, u8 height, u8 palNum)\n"
    "{\n"
    "    FillBgTilemapBufferRect(bg, 0x275,  x-2,       y-1, 1,       1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, 0x277,  x-1,       y-1, 1,       1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, 0x278,  x,         y-1, width,   1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, 0x279,  x+width-1, y-1, 1,       1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, 0x27A,  x+width,   y-1, 1,       1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, 0x27B,  x-2,       y,   1,       height + 1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, 0x27D,  x-1,       y,   width+1, height + 1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, 0x27E,  x+width,   y,   1,       height + 1, palNum);\n"
    "\n"
    "    FillBgTilemapBufferRect(bg, BG_TILE_V_FLIP(0x275),  x-2,       y+height, 1,       1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, BG_TILE_V_FLIP(0x277),  x-1,       y+height, 1,       1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, BG_TILE_V_FLIP(0x278),  x,         y+height, width-1, 1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, BG_TILE_V_FLIP(0x279),  x+width-1, y+height, 1,       1, palNum);\n"
    "    FillBgTilemapBufferRect(bg, BG_TILE_V_FLIP(0x27A),  x+width,   y+height, 1,       1, palNum);\n"
    "}\n"
)

# --- A13: Task_ShowStarterList: no nameplate ------------------------------
OLD_STARTER_SHOW = (
    "    DrawStarterList(taskId);\n"
    "    CreatePreviewSprite(taskId);\n"
    "    ShowBirchNameplate();\n"
    "    ShowStarterQuestion(taskId);\n"
)
NEW_STARTER_SHOW = (
    "    DrawStarterList(taskId);\n"
    "    CreatePreviewSprite(taskId);\n"
    "    ShowStarterQuestion(taskId);\n"
)

# --- A14: region A: atomic redraw ----------------------------------------
OLD_REGION_A = (
    "        ClearStarterWindows();\n"
    "        gTasks[taskId].tStarterSelection = gTasks[taskId].tRegion * STARTER_PAGE_SIZE;\n"
    "        gTasks[taskId].func = Task_ShowStarterList;\n"
)
NEW_REGION_A = (
    "        ClearStarterWindows();\n"
    "        gTasks[taskId].tStarterSelection = gTasks[taskId].tRegion * STARTER_PAGE_SIZE;\n"
    "        // 1.7.3 [" + MARKER + "]: redraw in the same frame\n"
    "        // (atomic clear+redraw) -- the old next-frame func switch\n"
    "        // showed one torn frame with the old list and the old\n"
    "        // message still on screen (Eduardo's video).\n"
    "        Task_ShowStarterList(taskId);\n"
)

# --- A15: starter A sprite-failure path: atomic redraw --------------------
OLD_STARTER_A_FAIL = (
    "        if (spriteId == 0xFF || spriteId >= MAX_SPRITES)\n"
    "        {\n"
    "            gTasks[taskId].func = Task_ShowStarterList;\n"
    "            return;\n"
    "        }\n"
)
NEW_STARTER_A_FAIL = (
    "        if (spriteId == 0xFF || spriteId >= MAX_SPRITES)\n"
    "        {\n"
    "            // 1.7.3 [" + MARKER + "]: same-frame redraw (see the\n"
    "            // A branch in Task_HandleRegionInput).\n"
    "            Task_ShowStarterList(taskId);\n"
    "            return;\n"
    "        }\n"
)

# --- A16: starter B: atomic redraw ---------------------------------------
OLD_STARTER_B = (
    "        PlaySE(SE_SELECT);\n"
    "        ClearStarterWindows();\n"
    "        gTasks[taskId].tPhase = STARTER_PHASE_REGION;\n"
    "        gTasks[taskId].func = Task_ShowRegionList;\n"
)
NEW_STARTER_B = (
    "        PlaySE(SE_SELECT);\n"
    "        ClearStarterWindows();\n"
    "        gTasks[taskId].tPhase = STARTER_PHASE_REGION;\n"
    "        // 1.7.3 [" + MARKER + "]: redraw in the same frame\n"
    "        // (atomic clear+redraw) -- the old next-frame func switch\n"
    "        // showed one torn frame with the old list and the old\n"
    "        // message still on screen (Eduardo's video).\n"
    "        Task_ShowRegionList(taskId);\n"
)

# --- A17: Task_DeclineStarter: atomic redraw ------------------------------
OLD_DECLINE = (
    "static void Task_DeclineStarter(u8 taskId)\n"
    "{\n"
    "    gTasks[taskId].func = Task_ShowStarterList;\n"
    "}\n"
)
NEW_DECLINE = (
    "static void Task_DeclineStarter(u8 taskId)\n"
    "{\n"
    "    // 1.7.3 [" + MARKER + "]: same-frame redraw.\n"
    "    Task_ShowStarterList(taskId);\n"
    "}\n"
)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def count(content: str, needle: str) -> int:
    return content.count(needle)


def read_png_palette_entries(path: Path) -> tuple[int, ...]:
    """Decode the 16 GBA15 palette entries of an indexed-color PNG.

    Reads only the PLTE chunk (stdlib only, no PIL, no IDAT decode):
    each 3-byte RGB triple becomes ((B >> 3) << 10) | ((G >> 3) << 5)
    | (R >> 3), the same conversion gbagfx applies when it generates
    the .gbapal from this PNG at build time. Used only when the
    generated .gbapal is absent (CI #118)."""
    data = path.read_bytes()
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(
            f"Palette precondition failed: {MESSAGE_BOX_PNG} is not "
            "a PNG file")
    pos = 8
    plte: bytes | None = None
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        chunk_type = data[pos + 4:pos + 8]
        start = pos + 8
        end = start + length
        if end + 4 > len(data):
            raise SystemExit(
                f"Palette precondition failed: {MESSAGE_BOX_PNG} has "
                "a truncated "
                f"{chunk_type.decode('ascii', 'replace')} chunk")
        if chunk_type == b"PLTE":
            plte = data[start:end]
            break
        if chunk_type == b"IEND":
            break
        pos = end + 4
    if plte is None:
        raise SystemExit(
            f"Palette precondition failed: {MESSAGE_BOX_PNG} has no "
            "PLTE chunk (not an indexed-color PNG)")
    if len(plte) != 48:
        raise SystemExit(
            f"Palette precondition failed: {MESSAGE_BOX_PNG} PLTE "
            f"chunk is {len(plte)} bytes, expected 48 (16 entries)")
    entries: list[int] = []
    for i in range(16):
        r, g, b = plte[i * 3], plte[i * 3 + 1], plte[i * 3 + 2]
        entries.append(((b >> 3) << 10) | ((g >> 3) << 5) | (r >> 3))
    return tuple(entries)


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)
    window_c = read_text(root, WINDOW_C)
    text_window_c = read_text(root, TEXT_WINDOW_C)
    text_window_h = read_text(root, TEXT_WINDOW_H)

    # --- engine preconditions -------------------------------------------
    if "func(window.bg, window.tilemapLeft, window.tilemapTop, window.width, window.height, window.paletteNum);" not in window_c:
        raise SystemExit(
            "Engine precondition failed: CallWindowFunction in "
            "gflib/window.c does not pass window.paletteNum as the "
            "6th argument -- the dialogue border would not receive "
            "palette 14")
    if "void LoadMessageBoxGfx(u8 windowId, u16 destOffset, u8 palOffset);" not in text_window_h:
        raise SystemExit(
            "Engine precondition failed: LoadMessageBoxGfx is not "
            "declared in include/text_window.h")
    if "LoadBgTiles(GetWindowAttribute(windowId, WINDOW_BG), gMessageBox_Gfx, 0x1C0, destOffset);" not in text_window_c:
        raise SystemExit(
            "Engine precondition failed: LoadMessageBoxGfx in "
            "src/text_window.c does not load gMessageBox_Gfx "
            "(0x1C0 = 14 tiles)")
    # --- palette: generated .gbapal if present, else the PNG source ---
    # CI #118: the .gbapal is a build-time product (Makefile
    # "%.gbapal: %.png", gbagfx) and does not exist in a fresh checkout
    # -- the nameplate step runs before Compile, so in the CI chain it
    # is always absent. The committed source, message_box.png, carries
    # the same 16 entries in its PLTE chunk (entry 13 = 0x4FE0 Birch
    # green, entry 8 = 0x6546 old blue, verified against the pin).
    # When the .gbapal DOES exist (a tree where a make already ran),
    # it is read exactly as before.
    pal_path = root / MESSAGE_BOX_PAL
    pal_source = MESSAGE_BOX_PAL
    if pal_path.is_file():
        pal_bytes = pal_path.read_bytes()
        if len(pal_bytes) != 32:
            raise SystemExit(
                f"Palette precondition failed: {MESSAGE_BOX_PAL} is "
                f"{len(pal_bytes)} bytes, expected 32 (16 entries)")
        entries = struct.unpack("<16H", pal_bytes)
    else:
        png_path = root / MESSAGE_BOX_PNG
        if not png_path.is_file():
            raise SystemExit(
                f"Required palette file not found: {pal_path} "
                f"(nor the committed source {png_path})")
        entries = read_png_palette_entries(png_path)
        pal_source = MESSAGE_BOX_PNG
        print(f"[OK] Palette source: {MESSAGE_BOX_PNG} (PLTE chunk; "
              "the .gbapal is build-generated and not present yet)")
    if entries[13] != 0x4FE0:
        raise SystemExit(
            "Palette precondition failed: "
            f"{pal_source} entry 13 "
            f"is 0x{entries[13]:04X}, expected 0x4FE0 (Birch green)")
    if entries[8] != 0x6546:
        raise SystemExit(
            "Palette precondition failed: "
            f"{pal_source} entry 8 "
            f"is 0x{entries[8]:04X}, expected 0x6546 (old blue)")
    if "LoadPalette(GetOverworldTextboxPalettePtr(), BG_PLTT_ID(14), PLTT_SIZE_4BPP);" not in content:
        raise SystemExit(
            "Precondition failed: CB2_ChooseStarter does not load the "
            "message-box palette into palette 14 -- the green border "
            "would not render green")
    print("[OK] Engine preconditions hold (CallWindowFunction passes "
          "paletteNum, LoadMessageBoxGfx loads 14 tiles, pal 14 = "
          "message-box palette, entry 13 = Birch green 0x4FE0; "
          f"palette read from {pal_source})")

    # --- already applied / partial state ---------------------------------
    if MARKER in content:
        ok = (
            count(content, NEW_FWD) == 1
            and count(content, NEW_TEMPLATE) == 1
            and count(content, NEW_LOAD) == 1
            and count(content, NEW_REGION_SHOW) == 1
            and count(content, NEW_BORDER_FN) == 1
            and count(content, NEW_STARTER_SHOW) == 1
            and count(content, NEW_REGION_A) == 1
            and count(content, NEW_STARTER_A_FAIL) == 1
            and count(content, NEW_STARTER_B) == 1
            and count(content, NEW_DECLINE) == 1
            and "ShowBirchNameplate" not in content
            and "BirchNameplate" not in content
            and count(content, " = 0xDD;") == 4
            and count(content, "gTasks[taskId].func = Task_ShowStarterList;") == 0
            and count(content, "gTasks[taskId].func = Task_ShowRegionList;") == 0
        )
        if ok:
            print("SKIP: starter nameplate/green-border fix already "
                  "applied (" + MARKER + " present, all new anchors "
                  "in place, no nameplate left)")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt state: marker " + MARKER + " present but "
            "the new anchors are not all present exactly once, or "
            "nameplate remnants / old func switches remain -- restore "
            "the tree and re-apply from a clean state")

    # --- anchors: exactly once each --------------------------------------
    anchors = [
        ("forward declaration", OLD_FWD),
        ("header comment", OLD_HEADER),
        ("packing line", OLD_PACK),
        ("nameplate-moved sentence", OLD_MOVED),
        ("nameplate template + text", OLD_TEMPLATE),
        ("nameplate window id", OLD_ID),
        ("nameplate text colors", OLD_COLORS),
        ("message-box tile load site", OLD_LOAD),
        ("nameplate id init", OLD_ID_INIT),
        ("Task_ShowRegionList body", OLD_REGION_SHOW),
        ("border comment (blue)", OLD_BORDER_C1),
        ("border comment (0x88 byte)", OLD_BORDER_C2),
        ("ShowBirchNameplate function", OLD_NAMEPLATE_FN),
        ("Task_ShowStarterList body", OLD_STARTER_SHOW),
        ("region A branch", OLD_REGION_A),
        ("starter A failure path", OLD_STARTER_A_FAIL),
        ("starter B branch", OLD_STARTER_B),
        ("Task_DeclineStarter", OLD_DECLINE),
    ]
    for name, old in anchors:
        found = count(content, old)
        if found != 1:
            raise SystemExit(
                f"Patch safety check failed: anchor '{name}' expected "
                f"exactly once, found {found} -- the tree is not in "
                "the expected state")
    total_a = count(content, OLD_TOTAL_A)
    total_b = count(content, OLD_TOTAL_B)
    if total_a + total_b != 1:
        raise SystemExit(
            "Patch safety check failed: expected exactly one of the "
            "two 'highest tile' comment variants (0x036C for the "
            f"0x02EB packing, 0x02EA for the 0x008E packing); found "
            f"{total_a} x 0x036C and {total_b} x 0x02EA")
    if count(content, " = 0x88;") != 4:
        raise SystemExit(
            "Patch safety check failed: expected the blue border byte "
            "0x88 exactly 4 times in DrawStarterWindowBorder, found "
            f"{count(content, ' = 0x88;')}")
    print("[OK] All 18 anchors found exactly once "
          f"(packing variant: {'0x02EB' if total_a else '0x008E'})")

    patched = content
    patched = patched.replace(OLD_FWD, NEW_FWD, 1)
    patched = patched.replace(OLD_HEADER, NEW_HEADER, 1)
    patched = patched.replace(OLD_PACK, NEW_PACK, 1)
    patched = patched.replace(OLD_MOVED, NEW_MOVED, 1)
    patched = patched.replace(OLD_TEMPLATE, NEW_TEMPLATE, 1)
    patched = patched.replace(OLD_ID, "", 1)
    patched = patched.replace(OLD_COLORS, "", 1)
    patched = patched.replace(OLD_LOAD, NEW_LOAD, 1)
    patched = patched.replace(OLD_ID_INIT, "", 1)
    patched = patched.replace(OLD_REGION_SHOW, NEW_REGION_SHOW, 1)
    patched = patched.replace(OLD_BORDER_C1, NEW_BORDER_C1, 1)
    patched = patched.replace(OLD_BORDER_C2, NEW_BORDER_C2, 1)
    patched = patched.replace(OLD_NAMEPLATE_FN, NEW_BORDER_FN, 1)
    patched = patched.replace(OLD_STARTER_SHOW, NEW_STARTER_SHOW, 1)
    patched = patched.replace(OLD_REGION_A, NEW_REGION_A, 1)
    patched = patched.replace(OLD_STARTER_A_FAIL, NEW_STARTER_A_FAIL, 1)
    patched = patched.replace(OLD_STARTER_B, NEW_STARTER_B, 1)
    patched = patched.replace(OLD_DECLINE, NEW_DECLINE, 1)
    if total_a == 1:
        patched = patched.replace(OLD_TOTAL_A, NEW_TOTAL_A, 1)
    else:
        patched = patched.replace(OLD_TOTAL_B, NEW_TOTAL_B, 1)
    patched = patched.replace(" = 0x88;", " = 0xDD;", 4)

    # --- post-conditions --------------------------------------------------
    checks = [
        ("no nameplate symbol left", "BirchNameplate" not in patched),
        ("no ShowBirchNameplate left", "ShowBirchNameplate" not in patched),
        ("no old user-frame call on window 0",
         "DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x0085, 0xD);" not in patched),
        ("no old func switch to Task_ShowStarterList",
         "gTasks[taskId].func = Task_ShowStarterList;" not in patched),
        ("no old func switch to Task_ShowRegionList",
         "gTasks[taskId].func = Task_ShowRegionList;" not in patched),
        ("no blue border byte left", " = 0x88;" not in patched),
        ("green border byte x4", count(patched, " = 0xDD;") == 4),
        ("msg-box tiles loaded at 0x0274",
         count(patched, "LoadMessageBoxGfx(0, 0x0274, BG_PLTT_ID(15));") == 1),
        ("dialogue border function defined once",
         count(patched, "static void StarterChoose_CreateDialogueWindowBorder(u8 bg, u8 x, u8 y, u8 width, u8 height, u8 palNum)") == 1),
        ("dialogue border called once",
         count(patched, "CallWindowFunction(0, StarterChoose_CreateDialogueWindowBorder);") == 1),
        ("direct Task_ShowStarterList calls x3",
         count(patched, "Task_ShowStarterList(taskId);") == 3),
        ("direct Task_ShowRegionList call x1",
         count(patched, "Task_ShowRegionList(taskId);") == 1),
        ("marker x9", count(patched, MARKER) == 9),
        ("total tiles updated to 500",
         "Total 500 tiles;" in patched and "Total 506 tiles;" not in patched),
    ]
    for name, ok in checks:
        if not ok:
            raise SystemExit(f"Post-condition failed: {name}")
    print("[OK] Post-conditions hold (nameplate gone, green borders, "
          "atomic redraws, 9 markers)")

    if dry_run:
        print("DRY-RUN OK: 18/18 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print(f"WROTE {TARGET} (nameplate removed, green borders, "
          "atomic clear+redraw)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="1.7.3 starter screen: remove Prof. Birch nameplate, "
        "green borders, atomic clear+redraw on region/starter switches.")
    parser.add_argument("--repo", required=True,
                        help="path to the tree root (contains src/)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors only, write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
