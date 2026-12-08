#!/usr/bin/env python3
"""Apply the Pokemon Emerald: Generations main menu, visual version (v1.2),
to the pinned Modern Emerald source.

This is the v1.2 COMBINED version (Eduardo 2026-12-08 11:16 BRT: one
combined upload, not v1.1 then v1.2). It folds the v1.1 main-menu visual
work into v1.2 alongside the starter redesign (scripts/apply_edu_starter_v12.py),
the SwSh party theme Slice 1 (presentation-v12) and this script's own
Birch + wheel-hint fixes. The version number is v1.2 because the party
slice was already prepared as v1.2; the menu work was staged as v1.1 and
never committed.

Builds on the fuller v0.7 menu script (main-menu-v07, never committed;
the committed menu is still the minimal v0.7 script). Everything that
script did is kept: Mystery Gift / Mystery Events removed from the menu
(not just unreachable), exactly CONTINUAR / NOVO JOGO / OPCOES with a
save and NOVO JOGO / OPCOES without one, save info with the starter row,
pt-BR without accents, emerald panels + "Escolha uma opcao" help line.
What v1.2 adds on top of it:

- Main-menu scenery: the ChatGPT sunrise background Eduardo sent
  (emerald_generations_menu_bg_240x160.png, 256 colours, no text/logo/
  creatures), packed by scripts/build_edu_menu_chatgpt_assets.py into
  Edufp_Menu_GBA_Assets_256color_v1.2.zip. It is shown on BG2 (8bpp,
  charBase 0, mapBase 31, priority 3): 508 tiles (32,512 bytes,
  0x0000-0x7F00), tilemap at screenbase 31. BG1 keeps its vanilla
  template (charBase 0, mapBase 7) because the Birch speech relies on
  it. The 32 palette indices the menu windows need (BG pal 2, 32-47,
  frame; BG pal 15, 240-255, text/panels) were merged out of the art
  (nearest neighbour, worst RGB555 distance 6.7 on the darkest ocean
  teals, mostly behind the panels). The flattened v0.5 title pack
  (build_edu_menu_v11_assets.py) is superseded and NOT used.
- EDUFP wordmark at the top: pieces 6-7 of the title logo sheet as two
  64x32 OBJ sprites (x=56 and x=120, y=0), created in
  Task_DisplayMainMenu and destroyed on A/B press. The EMERALD /
  GENERATIONS words do not fit alongside the windows and stay on the
  title screen only.
- Menu windows shift down for the logo (WIN0 1->4, WIN1 5->8, WIN2
  1->4, WIN3 9->11, WIN4 13->14; help window stays at 17). The WIN0
  highlight now also covers BG2, so the scenery stays full brightness
  under the highlight. BG2 is hidden on A/B press so the Birch speech
  (which overwrites charblock 0 with its own tiles) never shows stale
  menu scenery.
- Window frames turn emerald green on this screen (palette 2 recolored
  by luminance in Task_DisplayMainMenu). The Birch speech gets its own
  soft blue-grey frame recolor (see below).
- Starter row: the sentinel. CB2_GiveStarter (src/battle_setup.c) now
  also writes the starter index+1 (1-9; 0 = unknown) into
  VAR_GIFT_UNUSED_1 (0x40DE, a var the engine writes but never reads),
  and the save-info formatter prefers it, falling back to
  VAR_STARTER_MON (with the party-count guard) for pre-v1.2 saves.
- Birch intro background, clean like the Pokemon Journey reference
  Eduardo sent (image-5ef9f84e.png): the vanilla art was black with
  green gradient bars — that IS the vanilla art, not a regression.
  v1.2 recolors it with palettes only (no new tiles): light blue/white
  gradient at the top (map rows 0-3 reversed so the darkest band is on
  top, like the reference), light-blue oval platform, near-white field.
  The Birch message-box frame is recolored soft blue-grey. Birch's
  sprite is unchanged.
- Key-item wheel hint (Screenshot_8): gText_SelectWithoutRegisteredItem
  was still English in v1.0; translated to pt-BR without accents
  ("Um item da MOCHILA pode ser registrado no SELECT para uso facil.").

Files patched: src/main_menu.c, src/battle_setup.c, src/strings.c,
include/strings.h, data/text/birch_speech.inc, data/event_scripts.s,
graphics/birch_speech/bg0.pal, graphics/birch_speech/bg1.pal,
graphics/birch_speech/bg2.pal, graphics/birch_speech/map.bin.
Graphics installed: graphics/interface/edu_menu_bg.{4bpp.lz,bin.lz,gbapal},
graphics/interface/edu_menu_logo.{4bpp.lz,gbapal}.
"""

from __future__ import annotations

import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(relative: str, content: str) -> None:
    (ROOT / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def patch_main_menu() -> None:
    path = "src/main_menu.c"
    src = read_text(path)

    # Forward declarations must precede every task that calls these
    # static helpers. Keep them at the top of the translation unit:
    # the helper definitions are intentionally near the end of the file.
    visual_prototypes = """static void RecolorMainMenuFrameToEmerald(void);
static void RecolorBirchSpeechFrameToBlueGray(void);
static void CreateEduMenuLogo(void);
static void DestroyEduMenuLogo(void);

"""
    if "static void RecolorMainMenuFrameToEmerald(void);" not in src:
        src = visual_prototypes + src

    # --- Includes: Mystery Gift/Event menus are no longer entered from
    # here; VAR_STARTER_MON and GetStarterPokemon() are needed for the
    # starter shown in the save info. -------------------------------
    src = replace_exact(
        src,
        '#include "mystery_event_menu.h"\n',
        "",
        1,
        "remove mystery event menu include",
    )
    src = replace_exact(
        src,
        '#include "mystery_gift_menu.h"\n#include "constants/flags.h"',
        '#include "constants/flags.h"\n#include "constants/vars.h"\n#include "starter_choose.h"',
        1,
        "remove mystery gift menu include, add vars/starter includes",
    )

    # --- State-machine doc at the top of the file: drop the mystery
    # notes so the comment matches the menu that is actually built. ---
    src = replace_exact(
        src,
        """ *  - Note that the check to enable Mystery Events would normally happen
 *    here, but this version of Emerald has them disabled.""",
        """ *  - Generations never enables a mystery entry: a valid save always
 *    means HAS_SAVED_GAME and no save always means HAS_NO_SAVED_GAME.""",
        1,
        "menu state doc: no mystery check",
    )
    src = replace_exact(
        src,
        """ *  - Display the buttons to the user. If the menu is in HAS_MYSTERY_EVENTS
 *    mode, there are too many buttons for one screen and a scrollbar is added,
 *    and the scrollbar task is spawned (Task_ScrollIndicatorArrowPairOnMainMenu).""",
        """ *  - Display the buttons to the user (CONTINUAR / NOVO JOGO / OPCOES
 *    with a save, NOVO JOGO / OPCOES without one), the save info and
 *    the help line at the bottom of the screen.""",
        1,
        "menu state doc: display step",
    )
    src = replace_exact(
        src,
        """ *  - If Up or Down is pressed, handle scrolling if there is a scroll bar, change
 *    the selection, then go back to Task_HighlightSelectedMainMenuItem.""",
        """ *  - If Up or Down is pressed, change the selection, then go back to
 *    Task_HighlightSelectedMainMenuItem.""",
        1,
        "menu state doc: no scroll bar",
    )
    src = replace_exact(
        src,
        """ *  - If the user selected Mystery Gift, advance to CB2_InitMysteryGift. However,
 *    if the wireless adapter was removed, instead advance to
 *    Task_DisplayMainMenuInvalidActionError.
 *  - Code to start a Mystery Event is present here, but is unreachable in this
 *    version.
""",
        "",
        1,
        "menu state doc: remove mystery gift note",
    )
    src = replace_exact(
        src,
        """ * Task_DisplayMainMenuInvalidActionError
 *  - Print one of three different error messages, wait for the text to stop
 *    printing, and then wait for A or B to be pressed.
 * - Then advance to Task_HandleMainMenuBPressed.
 *
 * Task_NewGameBirchSpeech_Init""",
        """ * Task_NewGameBirchSpeech_Init""",
        1,
        "menu state doc: remove invalid-action error section",
    )

    # --- Forward declarations -----------------------------------------
    src = replace_exact(
        src,
        "static void Task_DisplayMainMenuInvalidActionError(u8);\n",
        "",
        1,
        "remove invalid-action error declaration",
    )
    src = replace_exact(
        src,
        "static void HighlightSelectedMainMenuItem(u8, u8, s16);",
        "static void HighlightSelectedMainMenuItem(u8, u8);",
        1,
        "highlight function declaration (no scroll state)",
    )

    # --- Menu scenery graphics (v1.2): the vanilla blue backdrop
    # palette is gone (BG2 covers the screen); these are the ChatGPT
    # sunrise background + the EDUFP wordmark slice. ------------------
    src = replace_exact(
        src,
        'static const u16 sMainMenuBgPal[] = INCBIN_U16("graphics/interface/main_menu_bg.gbapal");',
        """static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_menu_bg.4bpp.lz");
static const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_menu_bg.bin.lz");
static const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_menu_bg.gbapal");
static const u32 sEduMenuLogoGfx[] = INCBIN_U32("graphics/interface/edu_menu_logo.4bpp.lz");
static const u16 sEduMenuLogoPal[] = INCBIN_U16("graphics/interface/edu_menu_logo.gbapal");""",
        1,
        "menu scenery graphics includes (BG2 bg + EDUFP logo)",
    )
    src = replace_exact(
        src,
        "static void MainMenu_FormatSavegamePokedex(void);",
        "static void MainMenu_FormatSavegameStarter(void);",
        1,
        "savegame starter formatter declaration",
    )

    # --- Menu types: only the two Generations states exist. The
    # tItemCount = tMenuType + 2 arithmetic then yields exactly 2
    # items with no save and 3 with a save. Window templates 5 and 6
    # (the old mystery slots) stay in sWindowTemplates_MainMenu so
    # window 7, the error window, keeps its index. ------------------
    src = replace_exact(
        src,
        """enum
{
    HAS_NO_SAVED_GAME,  //NEW GAME, OPTION
    HAS_SAVED_GAME,     //CONTINUE, NEW GAME, OPTION
    HAS_MYSTERY_GIFT,   //CONTINUE, NEW GAME, MYSTERY GIFT, OPTION
    HAS_MYSTERY_EVENTS, //CONTINUE, NEW GAME, MYSTERY GIFT, MYSTERY EVENTS, OPTION
};""",
        """enum
{
    HAS_NO_SAVED_GAME,  // NOVO JOGO, OPCOES
    HAS_SAVED_GAME,     // CONTINUAR, NOVO JOGO, OPCOES
};""",
        1,
        "menu type enum (no mystery states)",
    )
    src = replace_exact(
        src,
        """enum
{
    ACTION_NEW_GAME,
    ACTION_CONTINUE,
    ACTION_OPTION,
    ACTION_MYSTERY_GIFT,
    ACTION_MYSTERY_EVENTS,
    ACTION_EREADER,
    ACTION_INVALID
};""",
        """enum
{
    ACTION_NEW_GAME,
    ACTION_CONTINUE,
    ACTION_OPTION,
};""",
        1,
        "menu action enum (no mystery actions)",
    )

    # --- The unused mystery window slots (templates 5 and 6) stay in
    # the array so the error window keeps index 7, but their comments
    # must not still advertise mystery options. ----------------------
    src = replace_exact(
        src,
        "    // OPTION / MYSTERY GIFT",
        "    // Unused legacy slot",
        1,
        "retire mystery gift window comment",
    )
    src = replace_exact(
        src,
        "    // OPTION / MYSTERY EVENTS",
        "    // Unused legacy slot",
        1,
        "retire mystery events window comment",
    )

    # --- BG2 scenery template (v1.2): the ChatGPT sunrise background,
    # 8bpp, charBase 0 (tiles 0x0000-0x7F00), mapBase 31 (tilemap
    # 0xF800-0xFFFF), priority 3 (behind the BG0 windows). BG1 keeps
    # its vanilla template (charBase 0, mapBase 7, hidden): the Birch
    # speech relies on the menu's BG1CNT persisting. The Birch speech
    # init reuses this array (InitBgsFromTemplates at main_menu.c:1928)
    # but never shows BG2, so the template is harmless there. --------
    src = replace_exact(
        src,
        """    {
        .bg = 1,
        .charBaseIndex = 0,
        .mapBaseIndex = 7,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 3,
        .baseTile = 0
    }
};""",
        """    {
        .bg = 1,
        .charBaseIndex = 0,
        .mapBaseIndex = 7,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 3,
        .baseTile = 0
    },
    {
        .bg = 2,
        .charBaseIndex = 0,
        .mapBaseIndex = 31,
        .screenSize = 0,
        .paletteMode = 1,
        .priority = 3,
        .baseTile = 0
    }
};""",
        1,
        "BG2 scenery template (8bpp, mapBase 31)",
    )

    # --- Window tops (v1.2): the windows shift down so the EDUFP
    # wordmark (rows 0-3) fits above them. WIN5 (help, 17) and WIN6
    # (21) do not move. MENU_WIN_VCOORDS follows the defines, so the
    # highlight follows automatically. -------------------------------
    src = replace_exact(
        src,
        """#define MENU_TOP_WIN0 1
#define MENU_TOP_WIN1 5
#define MENU_TOP_WIN2 1
#define MENU_TOP_WIN3 9
#define MENU_TOP_WIN4 13""",
        """#define MENU_TOP_WIN0 4
#define MENU_TOP_WIN1 8
#define MENU_TOP_WIN2 4
#define MENU_TOP_WIN3 11
#define MENU_TOP_WIN4 14""",
        1,
        "menu window tops shifted down for the logo",
    )
    # --- Help window (index 8), bottom of the screen. baseBlock
    # 0x1DE is the first free BG0 tile: window tiles end at 0x1D5
    # (window 7: 0x16D + 26*4 tiles) and the frame tiles loaded by
    # LoadMainMenuWindowFrameTiles are 0x120 BYTES = 9 tiles at
    # 0x1D5..0x1DE. 26x2 = 52 tiles, ending at 0x212, inside BG0
    # charblock 2. No border is drawn for this window. --------------
    src = replace_exact(
        src,
        """    // Error message window
    {
        .bg = 0,
        .tilemapLeft = MENU_LEFT_ERROR,
        .tilemapTop = MENU_TOP_ERROR,
        .width = MENU_WIDTH_ERROR,
        .height = MENU_HEIGHT_ERROR,
        .paletteNum = 15,
        .baseBlock = 0x16D
    },
    DUMMY_WIN_TEMPLATE
};""",
        """    // Error message window
    {
        .bg = 0,
        .tilemapLeft = MENU_LEFT_ERROR,
        .tilemapTop = MENU_TOP_ERROR,
        .width = MENU_WIDTH_ERROR,
        .height = MENU_HEIGHT_ERROR,
        .paletteNum = 15,
        .baseBlock = 0x16D
    },
    // Help text window ("Escolha uma opcao"), bottom of the screen.
    // Plain emerald panel, no border; see the baseBlock note above.
    {
        .bg = 0,
        .tilemapLeft = MENU_LEFT,
        .tilemapTop = 17,
        .width = MENU_WIDTH,
        .height = 2,
        .paletteNum = 15,
        .baseBlock = 0x1DE
    },
    DUMMY_WIN_TEMPLATE
};""",
        1,
        "help text window template",
    )

    # --- Scroll-arrow template and shift: only the removed mystery
    # events layout scrolled. ----------------------------------------
    src = replace_exact(
        src,
        "static const struct ScrollArrowsTemplate sScrollArrowsTemplate_MainMenu = {2, 0x78, 8, 3, 0x78, 0x98, 3, 4, 1, 1, 0};\n\n",
        "",
        1,
        "remove main menu scroll arrows template",
    )
    src = replace_exact(
        src,
        "#define MENU_SCROLL_SHIFT WIN_RANGE(32, 32)\n\n",
        "",
        1,
        "remove menu scroll shift define",
    )

    # --- Menu scenery (v1.2): the ChatGPT sunrise background on BG2.
    # The old emerald-backdrop override (palette 0 colour 0) is gone:
    # BG2 covers the whole screen now. The scenery palette is the full
    # 256-entry BG palette, so it is loaded FIRST; the frame palette
    # (pal 2, loaded by LoadMainMenuWindowFrameTiles below) and the
    # text palette (pal 15) overwrite their 16-entry ranges after it.
    # The art never uses indices 32-47 or 240-255 (merged out of the
    # pack by build_edu_menu_chatgpt_assets.py), so nothing the scenery
    # shows is clobbered by those loads. ------------------------------
    src = replace_exact(
        src,
        """    LoadPalette(sMainMenuBgPal, BG_PLTT_ID(0), PLTT_SIZE_4BPP);
    LoadPalette(sMainMenuTextPal, BG_PLTT_ID(15), PLTT_SIZE_4BPP);""",
        """    LZ77UnCompVram(sEduMenuBgGfx, (void *)VRAM);
    LZ77UnCompVram(sEduMenuBgMap, (void *)(BG_SCREEN_ADDR(31)));
    LoadPalette(sEduMenuBgPal, BG_PLTT_ID(0), PLTT_SIZEOF(256));
    LoadPalette(sMainMenuTextPal, BG_PLTT_ID(15), PLTT_SIZE_4BPP);""",
        1,
        "menu scenery load (BG2, ChatGPT sunrise)",
    )

    write_text(path, src)
    print("Main menu pass 1: includes, docs, enums, help window template, scroll removal, emerald backdrop.")


def patch_main_menu_tasks() -> None:
    path = "src/main_menu.c"
    src = read_text(path)

    # --- Task_MainMenuCheckSaveFile: no Mystery increments, no
    # wireless check (it only fed the mystery paths). Returning from
    # OPTIONS still highlights OPCOES: index tMenuType + 1 is 1 with
    # no save (NOVO JOGO, OPCOES) and 2 with a save (CONTINUAR,
    # NOVO JOGO, OPCOES). --------------------------------------------
    src = replace_exact(
        src,
        """        if (IsWirelessAdapterConnected())
            tWirelessAdapterConnected = TRUE;
        switch (gSaveFileStatus)""",
        """        switch (gSaveFileStatus)""",
        1,
        "remove wireless check from save file check",
    )
    src = replace_exact(
        src,
        """            case SAVE_STATUS_OK:
                tMenuType = HAS_SAVED_GAME;
                if (IsMysteryGiftEnabled())
                    tMenuType++;
                gTasks[taskId].func = Task_MainMenuCheckBattery;
                break;""",
        """            case SAVE_STATUS_OK:
                // Generations: no Mystery Gift / Mystery Events entry.
                // A valid save always shows CONTINUAR / NOVO JOGO /
                // OPCOES, never a mystery item.
                tMenuType = HAS_SAVED_GAME;
                gTasks[taskId].func = Task_MainMenuCheckBattery;
                break;""",
        1,
        "remove Mystery increment (SAVE_STATUS_OK)",
    )
    src = replace_exact(
        src,
        """            case SAVE_STATUS_ERROR:
                CreateMainMenuErrorWindow(gText_SaveFileCorrupted);
                gTasks[taskId].func = Task_WaitForSaveFileErrorWindow;
                tMenuType = HAS_SAVED_GAME;
                if (IsMysteryGiftEnabled() == TRUE)
                    tMenuType++;
                break;""",
        """            case SAVE_STATUS_ERROR:
                CreateMainMenuErrorWindow(gText_SaveFileCorrupted);
                gTasks[taskId].func = Task_WaitForSaveFileErrorWindow;
                tMenuType = HAS_SAVED_GAME;
                break;""",
        1,
        "remove Mystery increment (SAVE_STATUS_ERROR)",
    )
    src = replace_exact(
        src,
        """        if (sCurrItemAndOptionMenuCheck & OPTION_MENU_FLAG)   // are we returning from the options menu?
        {
            switch (tMenuType)  // if so, highlight the OPTIONS item
            {
                case HAS_NO_SAVED_GAME:
                case HAS_SAVED_GAME:
                    sCurrItemAndOptionMenuCheck = tMenuType + 1;
                    break;
                case HAS_MYSTERY_GIFT:
                    sCurrItemAndOptionMenuCheck = 3;
                    break;
                case HAS_MYSTERY_EVENTS:
                    sCurrItemAndOptionMenuCheck = 4;
                    break;
            }
        }""",
        """        if (sCurrItemAndOptionMenuCheck & OPTION_MENU_FLAG)   // are we returning from the options menu?
        {
            // Highlight OPCOES on return (see the note above).
            sCurrItemAndOptionMenuCheck = tMenuType + 1;
        }""",
        1,
        "return from OPTIONS highlight (no mystery arms)",
    )

    # --- Task data defines: the scroll/wireless slots are gone. ----
    src = replace_exact(
        src,
        """#define tMenuType data[0]
#define tCurrItem data[1]
#define tItemCount data[12]
#define tScrollArrowTaskId data[13]
#define tIsScrolled data[14]
#define tWirelessAdapterConnected data[15]

#define tArrowTaskIsScrolled data[15]   // For scroll indicator arrow task""",
        """#define tMenuType data[0]
#define tCurrItem data[1]
#define tItemCount data[12]""",
        1,
        "remove scroll/wireless task data defines",
    )
    src = replace_exact(
        src,
        """#undef tMenuType
#undef tCurrItem
#undef tItemCount
#undef tScrollArrowTaskId
#undef tIsScrolled
#undef tWirelessAdapterConnected

#undef tArrowTaskIsScrolled""",
        """#undef tMenuType
#undef tCurrItem
#undef tItemCount""",
        1,
        "remove scroll/wireless task data undefs",
    )

    # --- Task_DisplayMainMenu: emerald panels with white text. -----
    # Palette 15 index 10 is both the window fill (PIXEL_FILL(0xA))
    # and the text background colour (TEXT_DYNAMIC_COLOR_1); index 11
    # is the header foreground (TEXT_DYNAMIC_COLOR_2) and index 12 the
    # text shadow (TEXT_DYNAMIC_COLOR_3). The save-info values use
    # TEXT_COLOR_WHITE (palette index 1), which vanilla tints by gender
    # (dark blue / pink); on a dark green panel the dark blue is
    # unreadable, so the values render plain white here and the gender
    # tint is dropped on this screen.
    src = replace_exact(
        src,
        """        palette = RGB_BLACK;
        LoadPalette(&palette, BG_PLTT_ID(15) + 14, PLTT_SIZEOF(1));

        palette = RGB_WHITE;
        LoadPalette(&palette, BG_PLTT_ID(15) + 10, PLTT_SIZEOF(1));

        palette = RGB(12, 12, 12);
        LoadPalette(&palette, BG_PLTT_ID(15) + 11, PLTT_SIZEOF(1));

        palette = RGB(26, 26, 25);
        LoadPalette(&palette, BG_PLTT_ID(15) + 12, PLTT_SIZEOF(1));

        // Note: If there is no save file, the save block is zeroed out,
        // so the default gender is MALE.
        if (gSaveBlock2Ptr->playerGender == MALE)
        {
            palette = RGB(4, 16, 31);
            LoadPalette(&palette, BG_PLTT_ID(15) + 1, PLTT_SIZEOF(1));
        }
        else
        {
            palette = RGB(31, 3, 21);
            LoadPalette(&palette, BG_PLTT_ID(15) + 1, PLTT_SIZEOF(1));
        }""",
        """        palette = RGB_BLACK;
        LoadPalette(&palette, BG_PLTT_ID(15) + 14, PLTT_SIZEOF(1));

        // Generations: dark emerald-green panels with white text, to
        // match the v0.5 title identity (and the clean panels of the
        // v0.6 starter selection).
        palette = RGB(4, 16, 8);
        LoadPalette(&palette, BG_PLTT_ID(15) + 10, PLTT_SIZEOF(1));

        palette = RGB_WHITE;
        LoadPalette(&palette, BG_PLTT_ID(15) + 11, PLTT_SIZEOF(1));

        palette = RGB(1, 6, 3);
        LoadPalette(&palette, BG_PLTT_ID(15) + 12, PLTT_SIZEOF(1));

        palette = RGB_WHITE;
        LoadPalette(&palette, BG_PLTT_ID(15) + 1, PLTT_SIZEOF(1));""",
        1,
        "emerald menu panel palette",
    )

    # --- Task_DisplayMainMenu: remove the two mystery display cases.
    # (Order matters: the help-line insert below anchors on the text
    # that follows the HAS_SAVED_GAME case once these are gone.) -----
    src = replace_exact(
        src,
        """            case HAS_MYSTERY_GIFT:
                FillWindowPixelBuffer(2, PIXEL_FILL(0xA));
                FillWindowPixelBuffer(3, PIXEL_FILL(0xA));
                FillWindowPixelBuffer(4, PIXEL_FILL(0xA));
                FillWindowPixelBuffer(5, PIXEL_FILL(0xA));
                AddTextPrinterParameterized3(2, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuContinue);
                AddTextPrinterParameterized3(3, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuNewGame);
                AddTextPrinterParameterized3(4, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuMysteryGift);
                AddTextPrinterParameterized3(5, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuOption);
                MainMenu_FormatSavegameText();
                PutWindowTilemap(2);
                PutWindowTilemap(3);
                PutWindowTilemap(4);
                PutWindowTilemap(5);
                CopyWindowToVram(2, COPYWIN_GFX);
                CopyWindowToVram(3, COPYWIN_GFX);
                CopyWindowToVram(4, COPYWIN_GFX);
                CopyWindowToVram(5, COPYWIN_GFX);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[2], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[3], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[4], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[5], MAIN_MENU_BORDER_TILE);
                break;
""",
        "",
        1,
        "remove mystery gift display case",
    )
    src = replace_exact(
        src,
        """            case HAS_MYSTERY_EVENTS:
                FillWindowPixelBuffer(2, PIXEL_FILL(0xA));
                FillWindowPixelBuffer(3, PIXEL_FILL(0xA));
                FillWindowPixelBuffer(4, PIXEL_FILL(0xA));
                FillWindowPixelBuffer(5, PIXEL_FILL(0xA));
                FillWindowPixelBuffer(6, PIXEL_FILL(0xA));
                AddTextPrinterParameterized3(2, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuContinue);
                AddTextPrinterParameterized3(3, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuNewGame);
                AddTextPrinterParameterized3(4, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuMysteryGift2);
                AddTextPrinterParameterized3(5, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuMysteryEvents);
                AddTextPrinterParameterized3(6, FONT_NORMAL, 0, 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuOption);
                MainMenu_FormatSavegameText();
                PutWindowTilemap(2);
                PutWindowTilemap(3);
                PutWindowTilemap(4);
                PutWindowTilemap(5);
                PutWindowTilemap(6);
                CopyWindowToVram(2, COPYWIN_GFX);
                CopyWindowToVram(3, COPYWIN_GFX);
                CopyWindowToVram(4, COPYWIN_GFX);
                CopyWindowToVram(5, COPYWIN_GFX);
                CopyWindowToVram(6, COPYWIN_GFX);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[2], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[3], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[4], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[5], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[6], MAIN_MENU_BORDER_TILE);
                tScrollArrowTaskId = AddScrollIndicatorArrowPair(&sScrollArrowsTemplate_MainMenu, &sCurrItemAndOptionMenuCheck);
                gTasks[tScrollArrowTaskId].func = Task_ScrollIndicatorArrowPairOnMainMenu;
                if (sCurrItemAndOptionMenuCheck == 4)
                {
                    ChangeBgY(0, 0x2000, BG_COORD_ADD);
                    ChangeBgY(1, 0x2000, BG_COORD_ADD);
                    tIsScrolled = TRUE;
                    gTasks[tScrollArrowTaskId].tArrowTaskIsScrolled = TRUE;
                }
                break;
""",
        "",
        1,
        "remove mystery events display case",
    )

    # --- Help line, drawn for both menu types after the switch. -----
    src = replace_exact(
        src,
        """                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[2], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[3], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[4], MAIN_MENU_BORDER_TILE);
                break;
        }
        gTasks[taskId].func = Task_HighlightSelectedMainMenuItem;""",
        """                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[2], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[3], MAIN_MENU_BORDER_TILE);
                DrawMainMenuWindowBorder(&sWindowTemplates_MainMenu[4], MAIN_MENU_BORDER_TILE);
                break;
        }

        // Generations help line at the bottom of the screen, in window
        // 8: a plain emerald panel like the menu items, no border.
        FillWindowPixelBuffer(8, PIXEL_FILL(0xA));
        AddTextPrinterParameterized3(8, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, gText_MainMenuChooseOption, MENU_WIDTH * 8), 1, sTextColor_Headers, TEXT_SKIP_DRAW, gText_MainMenuChooseOption);
        PutWindowTilemap(8);
        CopyWindowToVram(8, COPYWIN_GFX);

        gTasks[taskId].func = Task_HighlightSelectedMainMenuItem;""",
        1,
        "draw help line window",
    )

    # --- Highlight: drop the scroll parameter and the mystery cases.
    src = replace_exact(
        src,
        """    HighlightSelectedMainMenuItem(gTasks[taskId].tMenuType, gTasks[taskId].tCurrItem, gTasks[taskId].tIsScrolled);""",
        """    HighlightSelectedMainMenuItem(gTasks[taskId].tMenuType, gTasks[taskId].tCurrItem);""",
        1,
        "highlight call site (no scroll state)",
    )
    src = replace_exact(
        src,
        "static void HighlightSelectedMainMenuItem(u8 menuType, u8 selectedMenuItem, s16 isScrolled)",
        "static void HighlightSelectedMainMenuItem(u8 menuType, u8 selectedMenuItem)",
        1,
        "highlight function definition (no scroll state)",
    )
    src = replace_exact(
        src,
        """        case HAS_MYSTERY_GIFT:
            switch (selectedMenuItem)
            {
                case 0:
                default:
                    SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(2));
                    break;
                case 1:
                    SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(3));
                    break;
                case 2:
                    SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(4));
                    break;
                case 3:
                    SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(5));
                    break;
            }
            break;
""",
        "",
        1,
        "remove mystery gift highlight case",
    )
    src = replace_exact(
        src,
        """        case HAS_MYSTERY_EVENTS:
            switch (selectedMenuItem)
            {
                case 0:
                default:
                    SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(2));
                    break;
                case 1:
                    if (isScrolled)
                        SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(3) - MENU_SCROLL_SHIFT);
                    else
                        SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(3));
                    break;
                case 2:
                    if (isScrolled)
                        SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(4) - MENU_SCROLL_SHIFT);
                    else
                        SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(4));
                    break;
                case 3:
                    if (isScrolled)
                        SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(5) - MENU_SCROLL_SHIFT);
                    else
                        SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(5));
                    break;
                case 4:
                    SetGpuReg(REG_OFFSET_WIN0V, MENU_WIN_VCOORDS(6) - MENU_SCROLL_SHIFT);
                    break;
            }
            break;
""",
        "",
        1,
        "remove mystery events highlight case",
    )

    # --- Input: no scroll handling, no wireless debug call. D-pad
    # bounds (tCurrItem > 0, tCurrItem < tItemCount - 1) already clamp
    # the selection to the 2 or 3 real items. ------------------------
    src = replace_exact(
        src,
        """    if (JOY_NEW(A_BUTTON))
    {
        PlaySE(SE_SELECT);
        IsWirelessAdapterConnected();   // why bother calling this here? debug? Task_HandleMainMenuAPressed will check too
        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 0x10, RGB_BLACK);
        gTasks[taskId].func = Task_HandleMainMenuAPressed;
    }""",
        """    if (JOY_NEW(A_BUTTON))
    {
        PlaySE(SE_SELECT);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 0x10, RGB_BLACK);
        gTasks[taskId].func = Task_HandleMainMenuAPressed;
    }""",
        1,
        "remove wireless debug call from menu input",
    )
    src = replace_exact(
        src,
        """    else if ((JOY_NEW(DPAD_UP)) && tCurrItem > 0)
    {
        if (tMenuType == HAS_MYSTERY_EVENTS && tIsScrolled == TRUE && tCurrItem == 1)
        {
            ChangeBgY(0, 0x2000, BG_COORD_SUB);
            ChangeBgY(1, 0x2000, BG_COORD_SUB);
            gTasks[tScrollArrowTaskId].tArrowTaskIsScrolled = tIsScrolled = FALSE;
        }
        tCurrItem--;
        sCurrItemAndOptionMenuCheck = tCurrItem;
        return TRUE;
    }""",
        """    else if ((JOY_NEW(DPAD_UP)) && tCurrItem > 0)
    {
        tCurrItem--;
        sCurrItemAndOptionMenuCheck = tCurrItem;
        return TRUE;
    }""",
        1,
        "remove scroll handling from D-pad up",
    )
    src = replace_exact(
        src,
        """    else if ((JOY_NEW(DPAD_DOWN)) && tCurrItem < tItemCount - 1)
    {
        if (tMenuType == HAS_MYSTERY_EVENTS && tCurrItem == 3 && tIsScrolled == FALSE)
        {
            ChangeBgY(0, 0x2000, BG_COORD_ADD);
            ChangeBgY(1, 0x2000, BG_COORD_ADD);
            gTasks[tScrollArrowTaskId].tArrowTaskIsScrolled = tIsScrolled = TRUE;
        }
        tCurrItem++;
        sCurrItemAndOptionMenuCheck = tCurrItem;
        return TRUE;
    }""",
        """    else if ((JOY_NEW(DPAD_DOWN)) && tCurrItem < tItemCount - 1)
    {
        tCurrItem++;
        sCurrItemAndOptionMenuCheck = tCurrItem;
        return TRUE;
    }""",
        1,
        "remove scroll handling from D-pad down",
    )

    write_text(path, src)
    print("Main menu pass 2: save check, display palette, mystery display/highlight/input removal, help line.")


def patch_main_menu_actions() -> None:
    path = "src/main_menu.c"
    src = read_text(path)

    # --- Task_HandleMainMenuAPressed: no scroll removal, no wireless
    # variable, clear the help window too, no mystery action cases. --
    src = replace_exact(
        src,
        """static void Task_HandleMainMenuAPressed(u8 taskId)
{
    bool8 wirelessAdapterConnected;
    u8 action;""",
        """static void Task_HandleMainMenuAPressed(u8 taskId)
{
    u8 action;""",
        1,
        "remove wireless variable from A-pressed handler",
    )
    src = replace_exact(
        src,
        """    if (!gPaletteFade.active)
    {
        if (gTasks[taskId].tMenuType == HAS_MYSTERY_EVENTS)
            RemoveScrollIndicatorArrowPair(gTasks[taskId].tScrollArrowTaskId);
        ClearStdWindowAndFrame(0, TRUE);""",
        """    if (!gPaletteFade.active)
    {
        ClearStdWindowAndFrame(0, TRUE);""",
        1,
        "remove scroll removal from A-pressed handler",
    )
    src = replace_exact(
        src,
        """        ClearStdWindowAndFrame(6, TRUE);
        ClearStdWindowAndFrame(7, TRUE);
        wirelessAdapterConnected = IsWirelessAdapterConnected();""",
        """        ClearStdWindowAndFrame(6, TRUE);
        ClearStdWindowAndFrame(7, TRUE);
        ClearStdWindowAndFrame(8, TRUE);""",
        1,
        "clear help window on A-pressed, drop wireless check",
    )
    src = replace_exact(
        src,
        """            case HAS_MYSTERY_GIFT:
                switch (gTasks[taskId].tCurrItem)
                {
                    case 0:
                    default:
                        action = ACTION_CONTINUE;
                        break;
                    case 1:
                        action = ACTION_NEW_GAME;
                        break;
                    case 2:
                        action = ACTION_MYSTERY_GIFT;
                        if (!wirelessAdapterConnected)
                        {
                            action = ACTION_INVALID;
                            gTasks[taskId].tMenuType = HAS_NO_SAVED_GAME;
                        }
                        break;
                    case 3:
                        action = ACTION_OPTION;
                        break;
                }
                break;
""",
        "",
        1,
        "remove mystery gift A-pressed case",
    )
    src = replace_exact(
        src,
        """            case HAS_MYSTERY_EVENTS:
                switch (gTasks[taskId].tCurrItem)
                {
                    case 0:
                    default:
                        action = ACTION_CONTINUE;
                        break;
                    case 1:
                        action = ACTION_NEW_GAME;
                        break;
                    case 2:
                        if (gTasks[taskId].tWirelessAdapterConnected)
                        {
                            action = ACTION_MYSTERY_GIFT;
                            if (!wirelessAdapterConnected)
                            {
                                action = ACTION_INVALID;
                                gTasks[taskId].tMenuType = HAS_NO_SAVED_GAME;
                            }
                        }
                        else if (wirelessAdapterConnected)
                        {
                            action = ACTION_INVALID;
                            gTasks[taskId].tMenuType = HAS_SAVED_GAME;
                        }
                        else
                        {
                            action = ACTION_EREADER;
                        }
                        break;
                    case 3:
                        if (wirelessAdapterConnected)
                        {
                            action = ACTION_INVALID;
                            gTasks[taskId].tMenuType = HAS_MYSTERY_GIFT;
                        }
                        else
                        {
                            action = ACTION_MYSTERY_EVENTS;
                        }
                        break;
                    case 4:
                        action = ACTION_OPTION;
                        break;
                }
                break;
""",
        "",
        1,
        "remove mystery events A-pressed case",
    )
    src = replace_exact(
        src,
        """            case ACTION_MYSTERY_GIFT:
                SetMainCallback2(CB2_InitMysteryGift);
                DestroyTask(taskId);
                break;
            case ACTION_MYSTERY_EVENTS:
                SetMainCallback2(CB2_InitMysteryEventMenu);
                DestroyTask(taskId);
                break;
            case ACTION_EREADER:
                SetMainCallback2(CB2_InitEReader);
                DestroyTask(taskId);
                break;
            case ACTION_INVALID:
                gTasks[taskId].tCurrItem = 0;
                gTasks[taskId].func = Task_DisplayMainMenuInvalidActionError;
                gPlttBufferUnfaded[BG_PLTT_ID(15) + 1] = RGB_WHITE;
                gPlttBufferFaded[BG_PLTT_ID(15) + 1] = RGB_WHITE;
                SetGpuReg(REG_OFFSET_BG2HOFS, 0);
                SetGpuReg(REG_OFFSET_BG2VOFS, 0);
                SetGpuReg(REG_OFFSET_BG1HOFS, 0);
                SetGpuReg(REG_OFFSET_BG1VOFS, 0);
                SetGpuReg(REG_OFFSET_BG0HOFS, 0);
                SetGpuReg(REG_OFFSET_BG0VOFS, 0);
                BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
                return;
        }""",
        """        }""",
        1,
        "remove mystery/invalid action cases",
    )

    # --- Task_HandleMainMenuBPressed: no scroll removal. B still
    # returns to the title screen, as in vanilla. --------------------
    src = replace_exact(
        src,
        """    if (!gPaletteFade.active)
    {
        if (gTasks[taskId].tMenuType == HAS_MYSTERY_EVENTS)
            RemoveScrollIndicatorArrowPair(gTasks[taskId].tScrollArrowTaskId);
        sCurrItemAndOptionMenuCheck = 0;""",
        """    if (!gPaletteFade.active)
    {
        sCurrItemAndOptionMenuCheck = 0;""",
        1,
        "remove scroll removal from B-pressed handler",
    )

    # --- Task_DisplayMainMenuInvalidActionError is now unreferenced;
    # leaving it would fail the build (-Werror, unused static). ------
    src = replace_exact(
        src,
        """static void Task_DisplayMainMenuInvalidActionError(u8 taskId)
{
    switch (gTasks[taskId].tCurrItem)
    {
        case 0:
            FillBgTilemapBufferRect_Palette0(0, 0, 0, 0, DISPLAY_TILE_WIDTH, DISPLAY_TILE_HEIGHT);
            switch (gTasks[taskId].tMenuType)
            {
                case 0:
                    CreateMainMenuErrorWindow(gText_WirelessNotConnected);
                    break;
                case 1:
                    CreateMainMenuErrorWindow(gText_MysteryGiftCantUse);
                    break;
                case 2:
                    CreateMainMenuErrorWindow(gText_MysteryEventsCantUse);
                    break;
            }
            gTasks[taskId].tCurrItem++;
            break;
        case 1:
            if (!gPaletteFade.active)
                gTasks[taskId].tCurrItem++;
            break;
        case 2:
            RunTextPrinters();
            if (!IsTextPrinterActive(7))
                gTasks[taskId].tCurrItem++;
            break;
        case 3:
            if (JOY_NEW(A_BUTTON | B_BUTTON))
            {
                PlaySE(SE_SELECT);
                BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
                gTasks[taskId].func = Task_HandleMainMenuBPressed;
            }
    }
}

""",
        "",
        1,
        "remove invalid-action error task",
    )

    # --- Save info: the starter replaces the Pokedex count row. The
    # handoff asks for name / time / badges / starter, not the Pokedex
    # count, and window 2 (6 tiles tall) has no free row for a fifth
    # line. The translated gText_ContinueMenuPokedex stays defined in
    # strings.c but is currently undisplayed. -------------------------
    src = replace_exact(
        src,
        """static void MainMenu_FormatSavegameText(void)
{
    MainMenu_FormatSavegamePlayer();
    MainMenu_FormatSavegamePokedex();
    MainMenu_FormatSavegameTime();
    MainMenu_FormatSavegameBadges();
}""",
        """static void MainMenu_FormatSavegameText(void)
{
    MainMenu_FormatSavegamePlayer();
    MainMenu_FormatSavegameStarter();
    MainMenu_FormatSavegameTime();
    MainMenu_FormatSavegameBadges();
}""",
        1,
        "save info calls starter formatter instead of pokedex",
    )
    src = replace_exact(
        src,
        """static void MainMenu_FormatSavegamePokedex(void)
{
    u8 str[0x20];
    u16 dexCount;

    if (FlagGet(FLAG_SYS_POKEDEX_GET) == TRUE)
    {
        if (IsNationalPokedexEnabled())
            dexCount = GetNationalPokedexCount(FLAG_GET_CAUGHT);
        else
            dexCount = GetHoennPokedexCount(FLAG_GET_CAUGHT);
        StringExpandPlaceholders(gStringVar4, gText_ContinueMenuPokedex);
        AddTextPrinterParameterized3(2, FONT_NORMAL, 0, 33, sTextColor_MenuInfo, TEXT_SKIP_DRAW, gStringVar4);
        ConvertIntToDecimalStringN(str, dexCount, STR_CONV_MODE_LEFT_ALIGN, 3);
        AddTextPrinterParameterized3(2, FONT_NORMAL, GetStringRightAlignXOffset(FONT_NORMAL, str, 100), 33, sTextColor_MenuInfo, TEXT_SKIP_DRAW, str);
    }
}""",
        """static void MainMenu_FormatSavegameStarter(void)
{
    u16 starterSpecies;

    // Starter audit (see VERIFICATION.md). The nine-starter flow
    // stores the absolute index 0-8 into the sStarterMon table in
    // VAR_STARTER_MON: Task_HandleConfirmStarterInput puts the task
    // selection (region * 3 + slot) in gSpecialVar_Result and
    // CB2_GiveStarter (src/battle_setup.c) writes it to
    // VAR_STARTER_MON once, when the starter is given. Nothing else
    // in the tree writes that var; story scripts only read it, and
    // the engine itself reads it back the same way (credits.c and
    // field_specials.c both do GetStarterPokemon(VarGet(
    // VAR_STARTER_MON))). GetStarterPokemon() also clamps an
    // out-of-range value to 0, so a corrupt value shows BULBASAUR
    // rather than crashing.
    //
    // Two caveats, both documented, neither blocks showing it:
    // (1) the var is zero-initialised, so 0 is ambiguous between
    // "Bulbasaur chosen" and "nothing chosen yet". A save made before
    // choosing a starter (possible right after the intro, before
    // Prof. Birch) has an empty party, so the line is hidden until
    // the player actually has a Pokemon; after that the value is the
    // choice, even if the starter later leaves the party.
    // (2) Saves from before v0.4 stored the vanilla 0-2 meaning
    // (Treecko/Torchic/Mudkip) in this var; on those saves the menu
    // shows the Kanto starter of the same index instead. v0.4+ saves
    // (the whole Generations line) store the 0-8 index and display
    // correctly. There is no save-version marker to distinguish them.
    if (CalculatePlayerPartyCount() == 0)
        return;

    starterSpecies = GetStarterPokemon(VarGet(VAR_STARTER_MON));
    StringExpandPlaceholders(gStringVar4, gText_ContinueMenuStarter);
    AddTextPrinterParameterized3(2, FONT_NORMAL, 0, 33, sTextColor_MenuInfo, TEXT_SKIP_DRAW, gStringVar4);
    AddTextPrinterParameterized3(2, FONT_NORMAL, GetStringRightAlignXOffset(FONT_NORMAL, gSpeciesNames[starterSpecies], 100), 33, sTextColor_MenuInfo, TEXT_SKIP_DRAW, gSpeciesNames[starterSpecies]);
}""",
        1,
        "save info starter formatter replaces pokedex formatter",
    )

    write_text(path, src)
    print("Main menu pass 3: A/B-pressed cleanup, invalid-action error removed, starter row in save info.")


def patch_strings() -> None:
    path = "src/strings.c"
    src = read_text(path)

    # pt-BR without accents, from translation-menu-iniciais.md sections
    # 2 (menu / save info) and 3 (Birch intro, where the string lives
    # in strings.c). All targets are plain unaccented ASCII, so no GBA
    # charmap work. Line breaks were adjusted to the GBA boxes: the
    # error window is 26 tiles wide and 4 rows tall, so the corrupted /
    # battery texts are rebroken to at most ~30 characters per line.
    # The Mystery strings are left in English on purpose: they are no
    # longer referenced from the menu, and Mystery Gift itself is not
    # translated here.
    replacements = [
        ('const u8 gText_MainMenuNewGame[] = _("NEW GAME");',
         'const u8 gText_MainMenuNewGame[] = _("NOVO JOGO");',
         "menu NEW GAME -> NOVO JOGO"),
        ('const u8 gText_MainMenuContinue[] = _("CONTINUE");',
         'const u8 gText_MainMenuContinue[] = _("CONTINUAR");',
         "menu CONTINUE -> CONTINUAR"),
        ('const u8 gText_MainMenuOption[] = _("OPTION");',
         'const u8 gText_MainMenuOption[] = _("OPCOES");',
         "menu OPTION -> OPCOES"),
        ('const u8 gText_SaveFileCorrupted[] = _("The save file is corrupted. The\\nprevious save file will be loaded.");',
         'const u8 gText_SaveFileCorrupted[] = _("O ARQUIVO DE SAVE ESTA\\nCORROMPIDO. O SAVE ANTERIOR SERA\\nCARREGADO.");',
         "save error corrupted -> pt-BR"),
        ('const u8 gText_SaveFileErased[] = _("The save file has been erased\\ndue to corruption or damage.");',
         'const u8 gText_SaveFileErased[] = _("O ARQUIVO DE SAVE FOI APAGADO\\nDEVIDO A CORRUPCAO OU DANOS.");',
         "save error erased -> pt-BR"),
        ('const u8 gText_BatteryRunDry[] = _("The internal battery has run dry.\\nThe game can be played.\\pHowever, clock-based events will\\nno longer occur.");',
         'const u8 gText_BatteryRunDry[] = _("A BATERIA INTERNA ESGOTOU.\\nO JOGO PODE SER JOGADO.\\pPOREM, EVENTOS DEPENDENTES DO\\nRELOGIO NAO IRAO MAIS ACONTECER.");',
         "battery dry -> pt-BR"),
        ('const u8 gText_BirchBoy[] = _("BOY");',
         'const u8 gText_BirchBoy[] = _("MENINO");',
         "gender BOY -> MENINO"),
        ('const u8 gText_BirchGirl[] = _("GIRL");',
         'const u8 gText_BirchGirl[] = _("MENINA");',
         "gender GIRL -> MENINA"),
        ('const u8 gText_ThisIsAPokemon[] = _("This is what we call a “POKéMON.”{PAUSE 96}\\p");',
         'const u8 gText_ThisIsAPokemon[] = _("E ASSIM QUE CHAMAMOS UM POKEMON.{PAUSE 96}\\p");',
         "Birch this-is-a-Pokemon -> pt-BR"),
        ('const u8 gText_ContinueMenuPlayer[] = _("PLAYER");',
         'const u8 gText_ContinueMenuPlayer[] = _("JOGADOR");',
         "save info PLAYER -> JOGADOR"),
        ('const u8 gText_ContinueMenuTime[] = _("TIME");',
         'const u8 gText_ContinueMenuTime[] = _("TEMPO");',
         "save info TIME -> TEMPO"),
        ('const u8 gText_ContinueMenuPokedex[] = _("POKéDEX");',
         'const u8 gText_ContinueMenuPokedex[] = _("POKEDEX");',
         "save info POKEDEX -> POKEDEX (drops the accented e; currently undisplayed, see main_menu.c)"),
        ('const u8 gText_ContinueMenuBadges[] = _("BADGES");',
         'const u8 gText_ContinueMenuBadges[] = _("INSIGNIAS");',
         "save info BADGES -> INSIGNIAS"),
    ]
    for old, new, label in replacements:
        src = replace_exact(src, old, new, 1, label)

    # New strings: the starter label in the save info, and the help
    # line at the bottom of the menu.
    src = replace_exact(
        src,
        'const u8 gText_MainMenuOption[] = _("OPCOES");',
        'const u8 gText_MainMenuOption[] = _("OPCOES");\nconst u8 gText_MainMenuChooseOption[] = _("Escolha uma opcao");',
        1,
        "add menu help line string",
    )
    src = replace_exact(
        src,
        'const u8 gText_ContinueMenuBadges[] = _("INSIGNIAS");',
        'const u8 gText_ContinueMenuBadges[] = _("INSIGNIAS");\nconst u8 gText_ContinueMenuStarter[] = _("INICIAL");',
        1,
        "add save info starter string",
    )

    write_text(path, src)
    print("Strings pass: 13 menu / save-info / Birch strings translated to pt-BR without accents; 2 new strings added.")


def patch_birch_speech() -> None:
    # Birch intro texts live in data/text/birch_speech.inc (assembled
    # via data/event_scripts.s), not in strings.c. Translations from
    # translation-menu-iniciais.md section 3, pt-BR without accents.
    # Control codes (\\n, \\p, \\l) and placeholders ({PLAYER}, {KUN})
    # are preserved in the same positions; visual line breaks were
    # adjusted to the 27-tile-wide Birch text box (at most ~34
    # characters per line; the printer auto-wraps anything longer).
    # NOT touched: gText_Birch_Pokemon (unused anywhere in the tree),
    # gText_Birch_Nuzlocke and gText_Birch_AreYouSure_* (the difficulty
    # picker is bypassed since v0.6, fixed Normal ruleset).
    path = "data/text/birch_speech.inc"
    src = read_text(path)

    src = replace_exact(
        src,
        "gText_Birch_Welcome::\n"
        "\t.string \"Hi! Sorry to keep you waiting!\\p\"\n"
        "\t.string \"Welcome to the world of POKéMON!\\p\"\n"
        "\t.string \"My name is BIRCH.\\p\"\n"
        "\t.string \"But everyone calls me the POKéMON\\n\"\n"
        "\t.string \"PROFESSOR.\\p\"\n"
        "\t.string \"$\"",
        "gText_Birch_Welcome::\n"
        "\t.string \"OI! DESCULPE POR FAZER VOCE ESPERAR!\\p\"\n"
        "\t.string \"BEM-VINDO AO MUNDO POKEMON!\\p\"\n"
        "\t.string \"MEU NOME E BIRCH.\\p\"\n"
        "\t.string \"MAS TODOS ME CHAMAM DE PROFESSOR\\n\"\n"
        "\t.string \"POKEMON.\\p\"\n"
        "\t.string \"$\"",
        1,
        "Birch welcome speech -> pt-BR",
    )
    src = replace_exact(
        src,
        "gText_Birch_MainSpeech::\n"
        "\t.string \"This world is widely inhabited by\\n\"\n"
        "\t.string \"creatures known as POKéMON.\\p\"\n"
        "\t.string \"We humans live alongside POKéMON,\\n\"\n"
        "\t.string \"at times as friendly playmates, and\\l\"\n"
        "\t.string \"at times as cooperative workmates.\\p\"\n"
        "\t.string \"And sometimes, we band together\\n\"\n"
        "\t.string \"and battle others like us.\\p\"\n"
        "\t.string \"But despite our closeness, we don't\\n\"\n"
        "\t.string \"know everything about POKéMON.\\p\"\n"
        "\t.string \"In fact, there are many, many\\n\"\n"
        "\t.string \"secrets surrounding POKéMON.\\p\"\n"
        "\t.string \"To unravel POKéMON mysteries,\\n\"\n"
        "\t.string \"I've been undertaking research.\\l\"\n"
        "\t.string \"That's what I do.\\p\"\n"
        "\t.string \"$\"",
        "gText_Birch_MainSpeech::\n"
        "\t.string \"ESTE MUNDO E HABITADO POR\\n\"\n"
        "\t.string \"CRIATURAS CONHECIDAS COMO POKEMON.\\p\"\n"
        "\t.string \"NOS, HUMANOS, VIVEMOS AO LADO DE\\n\"\n"
        "\t.string \"POKEMON, AS VEZES COMO AMIGOS E AS\\l\"\n"
        "\t.string \"VEZES COMO PARCEIROS DE TRABALHO.\\p\"\n"
        "\t.string \"E, AS VEZES, NOS NOS UNIMOS PARA\\n\"\n"
        "\t.string \"BATALHAR CONTRA OUTROS COMO NOS.\\p\"\n"
        "\t.string \"MAS, APESAR DE NOSSA PROXIMIDADE,\\n\"\n"
        "\t.string \"NAO SABEMOS TUDO SOBRE OS POKEMON.\\p\"\n"
        "\t.string \"NA VERDADE, EXISTEM MUITOS\\n\"\n"
        "\t.string \"MISTERIOS SOBRE OS POKEMON.\\p\"\n"
        "\t.string \"PARA DESVENDAR OS MISTERIOS DOS\\l\"\n"
        "\t.string \"POKEMON, TENHO REALIZADO PESQUISAS.\\l\"\n"
        "\t.string \"E ISSO QUE EU FACO.\\p\"\n"
        "\t.string \"$\"",
        1,
        "Birch main speech -> pt-BR",
    )
    src = replace_exact(
        src,
        "gText_Birch_AndYouAre::\n\t.string \"And you are?$\"",
        "gText_Birch_AndYouAre::\n\t.string \"E VOCE, QUEM E?$\"",
        1,
        "Birch and-you-are -> pt-BR",
    )
    src = replace_exact(
        src,
        "gText_Birch_BoyOrGirl::\n"
        "\t.string \"Are you a boy?\\n\"\n"
        "\t.string \"Or are you a girl?$\"",
        "gText_Birch_BoyOrGirl::\n"
        "\t.string \"VOCE E UM MENINO?\\n\"\n"
        "\t.string \"OU UMA MENINA?$\"",
        1,
        "Birch boy-or-girl -> pt-BR",
    )
    src = replace_exact(
        src,
        "gText_Birch_WhatsYourName::\n"
        "\t.string \"All right.\\n\"\n"
        "\t.string \"What's your name?$\"",
        "gText_Birch_WhatsYourName::\n"
        "\t.string \"CERTO.\\n\"\n"
        "\t.string \"QUAL E O SEU NOME?$\"",
        1,
        "Birch whats-your-name -> pt-BR",
    )
    src = replace_exact(
        src,
        "gText_Birch_SoItsPlayer::\n\t.string \"So it's {PLAYER}{KUN}?$\"",
        "gText_Birch_SoItsPlayer::\n\t.string \"ENTAO VOCE E {PLAYER}{KUN}?$\"",
        1,
        "Birch so-its-player -> pt-BR",
    )
    src = replace_exact(
        src,
        "gText_Birch_YourePlayer::\n"
        "\t.string \"Ah, okay!\\p\"\n"
        "\t.string \"You're {PLAYER}{KUN} who's moving to my\\n\"\n"
        "\t.string \"hometown of LITTLEROOT.\\l\"\n"
        "\t.string \"I get it now!\\p\"\n"
        "\t.string \"$\"",
        "gText_Birch_YourePlayer::\n"
        "\t.string \"AH, ENTENDI!\\p\"\n"
        "\t.string \"VOCE E {PLAYER}{KUN}, QUE VAI SE MUDAR\\n\"\n"
        "\t.string \"PARA MINHA CIDADE NATAL, LITTLEROOT.\\l\"\n"
        "\t.string \"AGORA ENTENDI!\\p\"\n"
        "\t.string \"$\"",
        1,
        "Birch youre-player -> pt-BR",
    )
    src = replace_exact(
        src,
        "gText_Birch_AreYouReady::\n"
        "\t.string \"All right, are you ready?\\p\"\n"
        "\t.string \"Your very own adventure is about\\n\"\n"
        "\t.string \"to unfold.\\p\"\n"
        "\t.string \"Take courage, and leap into the\\n\"\n"
        "\t.string \"world of POKéMON where dreams,\\l\"\n"
        "\t.string \"adventure, and friendships await!\\p\"\n"
        "\t.string \"Well, I'll be expecting you later.\\n\"\n"
        "\t.string \"Come see me in my POKéMON LAB.\\p\"\n"
        "\t.string \"$\"",
        "gText_Birch_AreYouReady::\n"
        "\t.string \"CERTO, ESTA PRONTO?\\p\"\n"
        "\t.string \"SUA PROPRIA AVENTURA ESTA\\n\"\n"
        "\t.string \"PRESTES A COMECAR.\\p\"\n"
        "\t.string \"TENHA CORAGEM E ENTRE NO MUNDO\\n\"\n"
        "\t.string \"POKEMON, ONDE SONHOS, AVENTURAS E\\l\"\n"
        "\t.string \"AMIZADES ESPERAM POR VOCE!\\p\"\n"
        "\t.string \"BEM, ESTARE ESPERANDO POR VOCE\\n\"\n"
        "\t.string \"MAIS TARDE. VENHA ME VISITAR NO MEU\\n\"\n"
        "\t.string \"LABORATORIO POKEMON.\\p\"\n"
        "\t.string \"$\"",
        1,
        "Birch are-you-ready -> pt-BR",
    )

    write_text(path, src)
    print("Birch speech pass: 8 intro texts translated to pt-BR without accents.")


def patch_strings_h() -> None:
    path = "include/strings.h"
    src = read_text(path)

    src = replace_exact(
        src,
        "extern const u8 gText_MainMenuContinue[];",
        "extern const u8 gText_MainMenuContinue[];\nextern const u8 gText_MainMenuChooseOption[];",
        1,
        "declare menu help line string",
    )
    src = replace_exact(
        src,
        "extern const u8 gText_ContinueMenuBadges[];",
        "extern const u8 gText_ContinueMenuBadges[];\nextern const u8 gText_ContinueMenuStarter[];",
        1,
        "declare save info starter string",
    )

    write_text(path, src)
    print("Strings header pass: new string declarations added.")


def install_graphics() -> None:
    # v1.2 pack: ChatGPT sunrise background + EDUFP wordmark slice.
    # Built by scripts/build_edu_menu_chatgpt_assets.py.
    pack = PROJECT_ROOT / "assets" / "edu_menu" / "Edufp_Menu_GBA_Assets_256color_v1.2.zip"
    if not pack.is_file():
        raise SystemExit(f"EDUFP menu graphics pack not found: {pack}")

    destination = ROOT / "graphics" / "interface"
    destination.mkdir(parents=True, exist_ok=True)
    expected = {
        "edu_menu_bg.4bpp.lz",
        "edu_menu_bg.bin.lz",
        "edu_menu_bg.gbapal",
        "edu_menu_logo.4bpp.lz",
        "edu_menu_logo.gbapal",
    }
    with zipfile.ZipFile(pack, "r") as archive:
        entries = set(archive.namelist())
        missing = sorted(expected - entries)
        if missing:
            raise SystemExit("EDUFP menu graphics pack is missing: " + ", ".join(missing))
        for name in expected:
            (destination / name).write_bytes(archive.read(name))
    print("Menu graphics pass: installed ChatGPT sunrise BG2 background + EDUFP logo from the v1.2 pack.")


def patch_menu_visual() -> None:
    path = "src/main_menu.c"
    src = read_text(path)

    # The visual helper prototypes are inserted at the top of the file
    # by patch_main_menu(), before any task can call them.

    # --- WIN0/WINOUT cover BG2 too (3 identical blocks: save-file
    # check, battery check, display). The highlight window darkens
    # BG0 only, so the scenery stays full brightness. ----------------
    src = replace_exact(
        src,
        """        SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG0 | WININ_WIN0_OBJ);
        SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG0 | WINOUT_WIN01_OBJ | WINOUT_WIN01_CLR);""",
        """        SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG0 | WININ_WIN0_BG2 | WININ_WIN0_OBJ);
        SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG0 | WINOUT_WIN01_BG2 | WINOUT_WIN01_OBJ | WINOUT_WIN01_CLR);""",
        3,
        "WIN registers cover BG2 (3 sites)",
    )

    # --- Show the scenery BG2 in InitMainMenu. -----------------------
    src = replace_exact(
        src,
        """    ShowBg(0);
    HideBg(1);""",
        """    ShowBg(0);
    HideBg(1);
    ShowBg(2);""",
        1,
        "show BG2 scenery in InitMainMenu",
    )

    # --- Emerald frame recolor in Task_DisplayMainMenu, right after
    # the emerald panel palette is set (the frame palette was loaded
    # in InitMainMenu). -----------------------------------------------
    src = replace_exact(
        src,
        """        palette = RGB_WHITE;
        LoadPalette(&palette, BG_PLTT_ID(15) + 1, PLTT_SIZEOF(1));""",
        """        palette = RGB_WHITE;
        LoadPalette(&palette, BG_PLTT_ID(15) + 1, PLTT_SIZEOF(1));

        // Generations: emerald-green window frame borders (see
        // RecolorMainMenuFrameToEmerald). Applied here, after the
        // frame palette was loaded in InitMainMenu.
        RecolorMainMenuFrameToEmerald();""",
        1,
        "emerald frame recolor in Task_DisplayMainMenu",
    )

    # --- Create the EDUFP wordmark once the windows are drawn. ------
    src = replace_exact(
        src,
        """        CopyWindowToVram(8, COPYWIN_GFX);

        gTasks[taskId].func = Task_HighlightSelectedMainMenuItem;""",
        """        CopyWindowToVram(8, COPYWIN_GFX);

        // Generations: EDUFP wordmark at the top of the menu.
        CreateEduMenuLogo();

        gTasks[taskId].func = Task_HighlightSelectedMainMenuItem;""",
        1,
        "create EDUFP logo in Task_DisplayMainMenu",
    )

    # --- A-pressed: destroy the logo and hide BG2 before leaving.
    # The Birch speech overwrites charblock 0 with its own tiles, so
    # a still-shown BG2 would display stale menu scenery as garbage.
    src = replace_exact(
        src,
        "        ClearStdWindowAndFrame(8, TRUE);",
        """        ClearStdWindowAndFrame(8, TRUE);
        DestroyEduMenuLogo();
        HideBg(2);""",
        1,
        "destroy logo + hide BG2 on A-pressed",
    )

    # --- B-pressed: same cleanup before returning to the title. -----
    src = replace_exact(
        src,
        """        sCurrItemAndOptionMenuCheck = 0;
        FreeAllWindowBuffers();""",
        """        sCurrItemAndOptionMenuCheck = 0;
        DestroyEduMenuLogo();
        HideBg(2);
        FreeAllWindowBuffers();""",
        1,
        "destroy logo + hide BG2 on B-pressed",
    )

    # --- Logo resources + helpers, before LoadMainMenuWindowFrameTiles.
    # The logo sheet is the 128x32 EDUFP slice (title logo pieces 6-7,
    # 64 tiles); piece 6 is at tile offset 0, piece 7 at 32. The two
    # sprites sit at x=56 and x=120, y=0, so the letters (y 10-21) sit
    # over the sky. Sprite IDs are deliberately left uninitialised
    # (.bss): this project's linker script discards .data, so an
    # initialised writable static fails the link (same trap as the
    # starter windows in apply_generations.py). The created flag is
    # the guard; it is set at runtime in CreateEduMenuLogo.
    src = replace_exact(
        src,
        "static void LoadMainMenuWindowFrameTiles(u8 bgId, u16 tileOffset)",
        """enum
{
    TAG_EDU_MENU_LOGO = 0xE001,
};

static u8 sEduMenuLogoSpriteId1;
static u8 sEduMenuLogoSpriteId2;
static bool8 sEduMenuLogoCreated;

static const struct OamData sEduMenuLogoOamData =
{
    .y = DISPLAY_HEIGHT,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(64x32),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(64x32),
    .tileNum = 0,
    .priority = 1,
    .paletteNum = 0,
    .affineParam = 0,
};

static const struct SpriteTemplate sEduMenuLogoSpriteTemplate =
{
    .tileTag = TAG_EDU_MENU_LOGO,
    .paletteTag = TAG_EDU_MENU_LOGO,
    .oam = &sEduMenuLogoOamData,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCB_Null,
};

static const struct CompressedSpriteSheet sSpriteSheet_EduMenuLogo[] =
{
    {
        .data = sEduMenuLogoGfx,
        .size = 0x800,
        .tag = TAG_EDU_MENU_LOGO
    },
    {},
};

static const struct SpritePalette sSpritePalette_EduMenuLogo[] =
{
    {
        .data = sEduMenuLogoPal,
        .tag = TAG_EDU_MENU_LOGO
    },
    {},
};

static void CreateEduMenuLogo(void)
{
    u16 tileStart;
    u8 spriteId;

    if (sEduMenuLogoCreated)
        return;
    LoadCompressedSpriteSheet(&sSpriteSheet_EduMenuLogo[0]);
    LoadSpritePalette(&sSpritePalette_EduMenuLogo[0]);
    tileStart = GetSpriteTileStartByTag(TAG_EDU_MENU_LOGO);
    spriteId = CreateSprite(&sEduMenuLogoSpriteTemplate, 56, 0, 1);
    if (spriteId >= MAX_SPRITES)
        return;
    gSprites[spriteId].oam.tileNum = tileStart;
    sEduMenuLogoSpriteId1 = spriteId;
    spriteId = CreateSprite(&sEduMenuLogoSpriteTemplate, 120, 0, 1);
    if (spriteId >= MAX_SPRITES)
    {
        DestroySprite(&gSprites[sEduMenuLogoSpriteId1]);
        return;
    }
    gSprites[spriteId].oam.tileNum = tileStart + 32;
    sEduMenuLogoSpriteId2 = spriteId;
    sEduMenuLogoCreated = TRUE;
}

static void DestroyEduMenuLogo(void)
{
    if (!sEduMenuLogoCreated)
        return;
    DestroySprite(&gSprites[sEduMenuLogoSpriteId1]);
    DestroySprite(&gSprites[sEduMenuLogoSpriteId2]);
    sEduMenuLogoCreated = FALSE;
}

static void RecolorMainMenuFrameToEmerald(void)
{
    // Emerald-green window frame borders: each palette-2 entry is
    // recolored by luminance (green kept, red/blue quartered),
    // preserving the frame's light/dark shading. The source palette
    // is the player's chosen frame, so the player's frame style is
    // kept. Only the main menu calls this; the Birch speech has its
    // own (blue-grey) recolor below.
    u8 i;
    u16 pal[16];
    const struct TilesPal *frame = GetWindowFrameTilesPal(gSaveBlock2Ptr->optionsWindowFrameType);
    for (i = 0; i < 16; i++)
    {
        u16 c = frame->pal[i];
        u16 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31;
        u16 lum = (r + g + b) / 3;
        pal[i] = RGB(lum / 4, lum, lum / 4);
    }
    LoadPalette(pal, BG_PLTT_ID(2), PLTT_SIZE_4BPP);
}

static void RecolorBirchSpeechFrameToBlueGray(void)
{
    // Soft blue-grey frame for the Birch intro's message box: the
    // bright green default frame clashes with the clean light-blue
    // intro (Pokemon Journey reference). Same luminance trick as the
    // menu's emerald recolor, with a cool grey-blue ramp. Only the
    // Birch speech calls this, after each LoadMainMenuWindowFrameTiles
    // (0, 0xF3) — the welcome task reloads the frame, so both sites
    // need it.
    u8 i;
    u16 pal[16];
    const struct TilesPal *frame = GetWindowFrameTilesPal(gSaveBlock2Ptr->optionsWindowFrameType);
    for (i = 0; i < 16; i++)
    {
        u16 c = frame->pal[i];
        u16 r = c & 31, g = (c >> 5) & 31, b = (c >> 10) & 31;
        u16 lum = (r + g + b) / 3;
        pal[i] = RGB(lum * 3 / 4, lum * 7 / 8, lum);
    }
    LoadPalette(pal, BG_PLTT_ID(2), PLTT_SIZE_4BPP);
}

static void LoadMainMenuWindowFrameTiles(u8 bgId, u16 tileOffset)""",
        1,
        "EDUFP logo resources + frame recolor helpers",
    )

    write_text(path, src)
    print("Main menu visual pass: BG2 scenery, shifted windows, emerald frame, EDUFP logo, BG2 hidden on exit.")


def patch_starter_sentinel() -> None:
    # CB2_GiveStarter records the starter index+1 (1-9; 0 = unknown)
    # in VAR_GIFT_UNUSED_1 (0x40DE), a var the engine writes but never
    # reads, so the main menu can show the starter in the save info
    # without relying on VAR_STARTER_MON (0 means both "Bulbasaur
    # chosen" and "nothing chosen yet", and Mystery Gift clears it).
    # Only other writer is ClearMysteryGiftVars (src/event_data.c),
    # only called from mystery_gift.c — harmless.
    path = "src/battle_setup.c"
    src = read_text(path)
    src = replace_exact(
        src,
        "*GetVarPointer(VAR_STARTER_MON) = gSpecialVar_Result;",
        """*GetVarPointer(VAR_STARTER_MON) = gSpecialVar_Result;
    // Generations: also record the choice (index+1) in the sentinel
    // var, for the main menu's save-info starter row (v1.2).
    *GetVarPointer(VAR_GIFT_UNUSED_1) = gSpecialVar_Result + 1;""",
        1,
        "starter sentinel write in CB2_GiveStarter",
    )
    write_text(path, src)

    # The save-info formatter prefers the sentinel, falling back to
    # VAR_STARTER_MON (with the party-count guard) for pre-v1.2 saves.
    path = "src/main_menu.c"
    src = read_text(path)
    src = replace_exact(
        src,
        "    starterSpecies = GetStarterPokemon(VarGet(VAR_STARTER_MON));",
        """    // Prefer the v1.2 sentinel (1-9 = starter index+1, recorded
    // when the starter was given). Fall back to VAR_STARTER_MON for
    // saves made before v1.2; the party-count guard above still
    // hides the line until the player actually has a Pokemon.
    if (VarGet(VAR_GIFT_UNUSED_1) >= 1 && VarGet(VAR_GIFT_UNUSED_1) <= 9)
        starterSpecies = GetStarterPokemon(VarGet(VAR_GIFT_UNUSED_1) - 1);
    else
        starterSpecies = GetStarterPokemon(VarGet(VAR_STARTER_MON));""",
        1,
        "save info starter formatter prefers sentinel",
    )
    write_text(path, src)
    print("Starter sentinel pass: CB2_GiveStarter records index+1 in VAR_GIFT_UNUSED_1; menu prefers it.")


def patch_wheel_hint() -> None:
    # v1.0 missed this string: the key-item wheel's "no item
    # registered" hint was still English in-game (Screenshot_8).
    # pt-BR without accents; BAG -> MOCHILA per the approved
    # translation table; SELECT stays (it is the button name).
    path = "data/event_scripts.s"
    src = read_text(path)
    src = replace_exact(
        src,
        """gText_SelectWithoutRegisteredItem::
\t.string "An item in the BAG can be\\n"
\t.string "registered to SELECT for easy use.$\"""",
        """gText_SelectWithoutRegisteredItem::
\t.string "Um item da MOCHILA pode ser\\n"
\t.string "registrado no SELECT\\n"
\t.string "para uso facil.$\"""",
        1,
        "wheel hint -> pt-BR (MOCHILA, SELECT kept)",
    )
    write_text(path, src)
    print("Wheel hint pass: gText_SelectWithoutRegisteredItem translated to pt-BR without accents.")


# --- Birch intro background (v1.2, Pokemon Journey reference) ---------
# Vanilla art is black with green gradient bars — that IS the vanilla
# look, not a regression. The fix is palettes + tile order only, no
# new tiles: light blue/white gradient at the top (map rows 0-3
# reversed so the darkest band is on top, like the reference),
# light-blue oval platform, near-white field. The gradient tiles are
# two bands each (top half / bottom half): tile 1 = {9,10}, tile 2 =
# {11,12}, tile 3 = {13,14}, tile 4 = {7,8}. Reversed rows give band
# order 7,8,13,14,11,12,9,10 top to bottom. The fade palette (bg2)
# is loaded into palette 1 [0..7] at the end of FadePlatformOut, so
# bg2[7] must equal band 7 (the darkest blue). Palette 0 index 15 is
# both the field (tile 5) and the oval's outer edge, so both go
# near-white; the oval's edge is defined by its blue gradient (1-8).
BIRCH_BG0_VANILLA = [
    (0, 0, 0), (255, 255, 164), (255, 255, 106), (222, 222, 90),
    (189, 189, 74), (156, 156, 57), (123, 123, 49), (90, 90, 32),
    (57, 57, 16), (197, 255, 205), (123, 255, 131), (115, 222, 106),
    (106, 189, 90), (98, 156, 65), (90, 123, 49), (0, 0, 0),
]
BIRCH_BG0_NEW = [
    (0, 0, 0), (232, 244, 253), (216, 235, 251), (200, 226, 249),
    (184, 217, 247), (168, 208, 245), (152, 199, 243), (136, 190, 241),
    (120, 181, 239), (232, 244, 253), (232, 244, 253), (232, 244, 253),
    (232, 244, 253), (232, 244, 253), (232, 244, 253), (250, 252, 254),
]
BIRCH_BG1_NEW = [
    (0, 0, 0), (239, 246, 253), (239, 246, 253), (239, 246, 253),
    (239, 246, 253), (239, 246, 253), (239, 246, 253), (110, 155, 216),
    (143, 178, 224), (239, 246, 253), (247, 251, 254), (214, 228, 246),
    (228, 238, 251), (169, 196, 232), (194, 212, 239), (0, 0, 0),
]
BIRCH_BG2_VANILLA = [
    (255, 255, 164), (255, 255, 106), (222, 222, 90), (189, 189, 74),
    (156, 156, 57), (123, 123, 49), (90, 90, 32), (57, 57, 16),
]
BIRCH_BG2_NEW = [
    (247, 251, 254), (239, 246, 253), (228, 238, 251), (214, 228, 246),
    (194, 212, 239), (169, 196, 232), (143, 178, 224), (110, 155, 216),
]


def _read_jasc_pal(path: str) -> list[tuple[int, int, int]]:
    text = read_text(path)
    lines = text.splitlines()
    if lines[0] != "JASC-PAL" or lines[1] != "0100":
        raise SystemExit(f"{path}: not a JASC-PAL file")
    count = int(lines[2])
    colors = [tuple(int(v) for v in lines[3 + i].split()) for i in range(count)]
    if len(colors) != count or any(len(c) != 3 for c in colors):
        raise SystemExit(f"{path}: malformed palette")
    return colors


def _write_jasc_pal(path: str, colors: list[tuple[int, int, int]]) -> None:
    body = ["JASC-PAL", "0100", str(len(colors))]
    body += [f"{r} {g} {b}" for (r, g, b) in colors]
    write_text(path, "\n".join(body) + "\n")


def patch_birch_visual() -> None:
    # Verify vanilla, then recolor. bg0 and bg1 are identical files in
    # vanilla (same 16 colours); they diverge after this patch (bg0 =
    # oval + field, bg1 = top gradient).
    for pal_path in ("graphics/birch_speech/bg0.pal", "graphics/birch_speech/bg1.pal"):
        if _read_jasc_pal(pal_path) != BIRCH_BG0_VANILLA:
            raise SystemExit(f"{pal_path}: not the vanilla palette, refusing to recolor")
    _write_jasc_pal("graphics/birch_speech/bg0.pal", BIRCH_BG0_NEW)
    _write_jasc_pal("graphics/birch_speech/bg1.pal", BIRCH_BG1_NEW)
    if _read_jasc_pal("graphics/birch_speech/bg2.pal") != BIRCH_BG2_VANILLA:
        raise SystemExit("graphics/birch_speech/bg2.pal: not the vanilla palette, refusing to recolor")
    _write_jasc_pal("graphics/birch_speech/bg2.pal", BIRCH_BG2_NEW)

    # Map: 32x20 tile entries, little-endian u16. Rows 0-3 are the
    # gradient tiles 1,2,3,4 (palette 1, flag 0x1000); reverse them so
    # the darkest band is on top. Rows 4-19 (field + oval platform)
    # must be byte-identical afterwards.
    map_path = "graphics/birch_speech/map.bin"
    raw = (ROOT / map_path).read_bytes()
    if len(raw) != 1280:
        raise SystemExit(f"{map_path}: unexpected size {len(raw)} (expected 1280)")
    entries = list(struct.unpack("<640H", raw))
    for row, tile in enumerate((1, 2, 3, 4)):
        if entries[row * 32:(row + 1) * 32] != [0x1000 | tile] * 32:
            raise SystemExit(f"{map_path}: row {row} is not vanilla gradient tile {tile}")
    for row in range(4, 20):
        if row < 9 or row > 12:
            if entries[row * 32:(row + 1) * 32] != [5] * 32:
                raise SystemExit(f"{map_path}: row {row} is not vanilla field tile 5")
    new_entries = entries[:]
    for row, tile in enumerate((4, 3, 2, 1)):
        new_entries[row * 32:(row + 1) * 32] = [0x1000 | tile] * 32
    (ROOT / map_path).write_bytes(struct.pack("<640H", *new_entries))

    # Blue-grey message-box frame, after each frame load (the welcome
    # task reloads the frame, so both sites need it). The two sites
    # have different indentation (12 spaces in the welcome task, 4 in
    # the speech init).
    path = "src/main_menu.c"
    src = read_text(path)
    src = replace_exact(
        src,
        "\n            LoadMainMenuWindowFrameTiles(0, 0xF3);",
        """
            LoadMainMenuWindowFrameTiles(0, 0xF3);
            RecolorBirchSpeechFrameToBlueGray();""",
        1,
        "Birch frame recolor (welcome task)",
    )
    src = replace_exact(
        src,
        "\n    LoadMainMenuWindowFrameTiles(0, 0xF3);",
        """
    LoadMainMenuWindowFrameTiles(0, 0xF3);
    RecolorBirchSpeechFrameToBlueGray();""",
        1,
        "Birch frame recolor (speech init)",
    )
    write_text(path, src)
    print("Birch visual pass: light blue/white gradient, light-blue oval, near-white field, blue-grey frame.")


def main() -> None:
    install_graphics()
    patch_main_menu()
    patch_main_menu_tasks()
    patch_main_menu_actions()
    patch_menu_visual()
    patch_starter_sentinel()
    patch_wheel_hint()
    patch_birch_visual()
    patch_strings()
    patch_birch_speech()
    patch_strings_h()
    print("Applied Pokemon Emerald: Generations main menu v1.2 successfully.")


if __name__ == "__main__":
    main()
