#!/usr/bin/env python3
"""Apply the first Pokémon Emerald: Generations gameplay changes to the pinned upstream source."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()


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


def patch_starters() -> None:
    path = "src/starter_choose.c"
    src = read_text(path)

    # --- Generations data: 9 starters, 3 per region -----------------------
    src = replace_exact(
        src,
        "#define STARTER_MON_COUNT   3",
        "#define STARTER_MON_COUNT   9\n#define STARTER_PAGE_SIZE   3",
        1,
        "starter count",
    )
    src = replace_exact(
        src,
        "static const u8 sPokeballCoords[STARTER_MON_COUNT][2]",
        "static const u8 sPokeballCoords[STARTER_PAGE_SIZE][2]",
        1,
        "starter ball coordinate table size",
    )
    src = replace_exact(
        src,
        "static const u8 sStarterLabelCoords[STARTER_MON_COUNT][2]",
        "static const u8 sStarterLabelCoords[STARTER_PAGE_SIZE][2]",
        1,
        "starter label coordinate table size",
    )
    src = replace_exact(
        src,
        """static const u16 sStarterMon[STARTER_MON_COUNT] =
{
    SPECIES_TREECKO,
    SPECIES_TORCHIC,
    SPECIES_MUDKIP,
};""",
        """static const u16 sStarterMon[STARTER_MON_COUNT] =
{
    // Kanto
    SPECIES_BULBASAUR,
    SPECIES_CHARMANDER,
    SPECIES_SQUIRTLE,
    // Johto
    SPECIES_CHIKORITA,
    SPECIES_CYNDAQUIL,
    SPECIES_TOTODILE,
    // Hoenn
    SPECIES_TREECKO,
    SPECIES_TORCHIC,
    SPECIES_MUDKIP,
};

// Region names shown in the region list (first screen).
static const u8 sText_RegionKanto[] = _("KANTO");
static const u8 sText_RegionJohto[] = _("JOHTO");
static const u8 sText_RegionHoenn[] = _("HOENN");

static const u8 *const sRegionNames[STARTER_PAGE_SIZE] =
{
    sText_RegionKanto,
    sText_RegionJohto,
    sText_RegionHoenn,
};

// Generation headers shown above the starter list (second screen).
static const u8 sText_StarterKanto[] = _("KANTO - GEN I");
static const u8 sText_StarterJohto[] = _("JOHTO - GEN II");
static const u8 sText_StarterHoenn[] = _("HOENN - GEN III");

static const u8 sText_RegionHint[] = _("A: ESCOLHER");
static const u8 sText_ListCursor[] = _(">");""",
        1,
        "nine starter species table",
    )
    src = replace_exact(
        src,
        "if (chosenStarterId > STARTER_MON_COUNT)",
        "if (chosenStarterId >= STARTER_MON_COUNT)",
        1,
        "starter bounds check",
    )

    # --- Forward declarations: old label / ball-cursor flow is gone --------
    src = replace_exact(
        src,
        """static void CB2_StarterChoose(void);
static void ClearStarterLabel(void);
static void Task_StarterChoose(u8 taskId);
static void Task_HandleStarterChooseInput(u8 taskId);
static void Task_WaitForStarterSprite(u8 taskId);
static void Task_AskConfirmStarter(u8 taskId);
static void Task_HandleConfirmStarterInput(u8 taskId);
static void Task_DeclineStarter(u8 taskId);
static void Task_MoveStarterChooseCursor(u8 taskId);
static void Task_CreateStarterLabel(u8 taskId);
static void CreateStarterPokemonLabel(u8 selection);
static u8 CreatePokemonFrontSprite(u16 species, u8 x, u8 y);
static void SpriteCB_SelectionHand(struct Sprite *sprite);
static void SpriteCB_Pokeball(struct Sprite *sprite);
static void SpriteCB_StarterPokemon(struct Sprite *sprite);""",
        """static void CB2_StarterChoose(void);
static void Task_ShowRegionList(u8 taskId);
static void Task_HandleRegionInput(u8 taskId);
static void Task_ShowStarterList(u8 taskId);
static void Task_HandleStarterInput(u8 taskId);
static void Task_WaitForStarterSprite(u8 taskId);
static void Task_AskConfirmStarter(u8 taskId);
static void Task_HandleConfirmStarterInput(u8 taskId);
static void Task_DeclineStarter(u8 taskId);
static void DrawRegionList(u8 taskId);
static void DrawStarterList(u8 taskId);
static void CreatePreviewSprite(u8 taskId);
static void DestroyPreviewSprite(void);
static void ClearStarterWindows(void);
static void UpdateStarterInfoText(u8 taskId);
static void SpriteCB_PreviewPokemon(struct Sprite *sprite);
static u8 CreatePokemonFrontSprite(u16 species, u8 x, u8 y);
static void SpriteCB_SelectionHand(struct Sprite *sprite);
static void SpriteCB_Pokeball(struct Sprite *sprite);
static void SpriteCB_StarterPokemon(struct Sprite *sprite);""",
        1,
        "starter task declarations",
    )

    # --- Task data: region + phase, on top of the vanilla fields -----------
    src = replace_exact(
        src,
        """// Data for Task_StarterChoose
#define tStarterSelection   data[0]
#define tPkmnSpriteId       data[1]
#define tCircleSpriteId     data[2]""",
        """// Data for the starter-selection tasks
#define tStarterSelection   data[0]
#define tPkmnSpriteId       data[1]
#define tCircleSpriteId     data[2]
#define tRegion             data[3]
#define tPhase              data[4]

// Selection phases: pick a region first, then a starter from that region.
#define STARTER_PHASE_REGION  0
#define STARTER_PHASE_STARTER 1""",
        1,
        "starter task data",
    )

    # --- Windows: region list, starter list, preview box -------------------
    # baseBlocks: region 0x02A8 (88 tiles) -> list 0x0300 (130 tiles) ->
    # preview 0x0382 (120 tiles) -> ends 0x03FA, inside the 0x400-tile BG0
    # map. None of them overlap window 0 (0x0200) or the confirm window.
    # v0.6: the three list/preview panels are PLAIN white rectangles
    # (FillWindowPixelBuffer + PutWindowTilemap, NO DrawStdFrame call).
    # That is the look Eduardo asked for, exactly like his example
    # images: light clean lists over the overworld, no big dark frames.
    # It also fixes the v0.4 clearing bugs by construction: DrawStdFrame
    # draws a 1-tile frame ring OUTSIDE the window rectangle, and
    # ClearWindowTilemap only erases the window itself, so the ring was
    # left on screen after B (back) and after A (confirm). With no frame
    # there is no ring to leave behind. Window 0 (the bottom message
    # box) keeps its normal vanilla frame: it is the standard message
    # box, it is never removed, and the example images show the bottom
    # Birch box framed too.
    src = replace_exact(
        src,
        """static const struct WindowTemplate sWindowTemplate_StarterLabel =
{
    .bg = 0,
    .tilemapLeft = 0,
    .tilemapTop = 0,
    .width = 13,
    .height = 4,
    .paletteNum = 14,
    .baseBlock = 0x0274
};""",
        """static const struct WindowTemplate sWindowTemplate_RegionList =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 2,
    .width = 11,
    .height = 8,
    .paletteNum = 14,
    .baseBlock = 0x02A8
};

static const struct WindowTemplate sWindowTemplate_StarterList =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 2,
    .width = 13,
    .height = 10,
    .paletteNum = 14,
    .baseBlock = 0x0300
};

static const struct WindowTemplate sWindowTemplate_Preview =
{
    .bg = 0,
    .tilemapLeft = 17,
    .tilemapTop = 1,
    .width = 12,
    .height = 10,
    .paletteNum = 14,
    .baseBlock = 0x0382
};

// NOTE: these are deliberately left uninitialised (they live in .bss).
// This project's linker script (ld_script_modern.ld) has no .data output
// section and discards .data, so an initialised writable static such as
// "static u8 sRegionWindowId = WINDOW_NONE;" fails the link with
// ".data referenced in section .text ... defined in discarded section
// .data". The 0xFF values are set at runtime in CB2_ChooseStarter below,
// exactly as vanilla did for sStarterLabelWindowId.
static u8 sRegionWindowId;
static u8 sStarterListWindowId;
static u8 sPreviewWindowId;
static u8 sPreviewSpriteId;""",
        1,
        "starter list window templates",
    )
    src = replace_exact(
        src,
        "static u16 sStarterLabelWindowId;\n",
        "",
        1,
        "remove old starter label window id",
    )

    # --- CB2 setup: no hand / Poké Ball sprites, no window darkening -------
    src = replace_exact(
        src,
        """    SetGpuReg(REG_OFFSET_WININ, WININ_WIN0_BG_ALL | WININ_WIN0_OBJ | WININ_WIN0_CLR);
    SetGpuReg(REG_OFFSET_WINOUT, WINOUT_WIN01_BG_ALL | WINOUT_WIN01_OBJ);
    SetGpuReg(REG_OFFSET_WIN0H, 0);
    SetGpuReg(REG_OFFSET_WIN0V, 0);
    SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG2 | BLDCNT_TGT1_BG3 | BLDCNT_TGT1_OBJ | BLDCNT_TGT1_BD | BLDCNT_EFFECT_DARKEN);
    SetGpuReg(REG_OFFSET_BLDALPHA, 0);
    SetGpuReg(REG_OFFSET_BLDY, 7);
    SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_WIN0_ON | DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);""",
        """    // No window clipping or darkening: the list windows and the preview
    // sprite are meant to be fully bright over the bag background.
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDY, 0);
    SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);""",
        1,
        "starter screen display registers",
    )
    src = replace_exact(
        src,
        """    taskId = CreateTask(Task_StarterChoose, 0);
    gTasks[taskId].tStarterSelection = 1;

    // Create hand sprite
    spriteId = CreateSprite(&sSpriteTemplate_Hand, 120, 56, 2);
    gSprites[spriteId].data[0] = taskId;

    // Create three Poké Ball sprites
    spriteId = CreateSprite(&sSpriteTemplate_Pokeball, sPokeballCoords[0][0], sPokeballCoords[0][1], 2);
    gSprites[spriteId].sTaskId = taskId;
    gSprites[spriteId].sBallId = 0;

    spriteId = CreateSprite(&sSpriteTemplate_Pokeball, sPokeballCoords[1][0], sPokeballCoords[1][1], 2);
    gSprites[spriteId].sTaskId = taskId;
    gSprites[spriteId].sBallId = 1;

    spriteId = CreateSprite(&sSpriteTemplate_Pokeball, sPokeballCoords[2][0], sPokeballCoords[2][1], 2);
    gSprites[spriteId].sTaskId = taskId;
    gSprites[spriteId].sBallId = 2;

    sStarterLabelWindowId = WINDOW_NONE;""",
        """    taskId = CreateTask(Task_ShowRegionList, 0);
    gTasks[taskId].tStarterSelection = 0;
    gTasks[taskId].tRegion = 0;
    gTasks[taskId].tPhase = STARTER_PHASE_REGION;

    // Initialise the window/sprite ids here (see the note above their
    // declarations): they must not be initialised at file scope, or the
    // link fails on the discarded .data section.
    sRegionWindowId = WINDOW_NONE;
    sStarterListWindowId = WINDOW_NONE;
    sPreviewWindowId = WINDOW_NONE;
    sPreviewSpriteId = 0xFF;""",
        1,
        "starter screen task setup",
    )

    # --- New two-screen flow, replacing the old single-screen flow --------
    src = replace_exact(
        src,
        """static void Task_StarterChoose(u8 taskId)
{
    CreateStarterPokemonLabel(gTasks[taskId].tStarterSelection);
    DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x2A8, 0xD);
    AddTextPrinterParameterized(0, FONT_NORMAL, gText_BirchInTrouble, 0, 1, 0, NULL);
    PutWindowTilemap(0);
    ScheduleBgCopyTilemapToVram(0);
    gTasks[taskId].func = Task_HandleStarterChooseInput;
}""",
        """// First screen: region list on the left (KANTO / JOHTO / HOENN only).
// The bottom window keeps Prof. Birch's message, as in the example.
// The overworld/bag background stays visible behind the lists, like in
// Eduardo's example images: no new full screen, just clean light panels.
static void Task_ShowRegionList(u8 taskId)
{
    gTasks[taskId].tPhase = STARTER_PHASE_REGION;
    // Defensive: make sure no starter-list/preview window is left on
    // the BG when coming back with B (v0.4 left their frame rings here).
    // ClearStarterWindows() is a no-op when nothing is open.
    ClearStarterWindows();
    DrawRegionList(taskId);
    FillWindowPixelBuffer(0, PIXEL_FILL(1));
    DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x2A8, 0xD);
    AddTextPrinterParameterized(0, FONT_NORMAL, gText_BirchInTrouble, 0, 1, 0, NULL);
    PutWindowTilemap(0);
    ScheduleBgCopyTilemapToVram(0);
    gTasks[taskId].func = Task_HandleRegionInput;
}

static void DrawRegionList(u8 taskId)
{
    u8 i;
    u8 row = gTasks[taskId].tRegion;

    if (sRegionWindowId == WINDOW_NONE)
    {
        // Plain white panel, no frame: the list sits over the overworld
        // exactly like the region list in Eduardo's example image.
        sRegionWindowId = AddWindow(&sWindowTemplate_RegionList);
    }
    FillWindowPixelBuffer(sRegionWindowId, PIXEL_FILL(1));
    for (i = 0; i < STARTER_PAGE_SIZE; i++)
    {
        if (i == row)
            AddTextPrinterParameterized(sRegionWindowId, FONT_NORMAL, sText_ListCursor, 4, 4 + i * 16, 0, NULL);
        AddTextPrinterParameterized(sRegionWindowId, FONT_NORMAL, sRegionNames[i], 16, 4 + i * 16, 0, NULL);
    }
    AddTextPrinterParameterized(sRegionWindowId, FONT_NARROW, sText_RegionHint, 8, 52, 0, NULL);
    PutWindowTilemap(sRegionWindowId);
    ScheduleBgCopyTilemapToVram(0);
}

static void Task_HandleRegionInput(u8 taskId)
{
    if (JOY_NEW(DPAD_UP) && gTasks[taskId].tRegion > 0)
    {
        gTasks[taskId].tRegion--;
        PlaySE(SE_SELECT);
        DrawRegionList(taskId);
    }
    else if (JOY_NEW(DPAD_DOWN) && gTasks[taskId].tRegion < STARTER_PAGE_SIZE - 1)
    {
        gTasks[taskId].tRegion++;
        PlaySE(SE_SELECT);
        DrawRegionList(taskId);
    }
    else if (JOY_NEW(A_BUTTON))
    {
        PlaySE(SE_SELECT);
        ClearStarterWindows();
        gTasks[taskId].tStarterSelection = gTasks[taskId].tRegion * STARTER_PAGE_SIZE;
        gTasks[taskId].func = Task_ShowStarterList;
    }
}

// Second screen: the chosen region's 3 starters in a list on the left,
// with a sprite preview box on the right showing the selected Pokémon.
static void Task_ShowStarterList(u8 taskId)
{
    gTasks[taskId].tPhase = STARTER_PHASE_STARTER;
    DrawStarterList(taskId);
    CreatePreviewSprite(taskId);
    UpdateStarterInfoText(taskId);
    gTasks[taskId].func = Task_HandleStarterInput;
}

static void DrawStarterList(u8 taskId)
{
    u8 i;
    u8 region = gTasks[taskId].tRegion;
    u8 slot = gTasks[taskId].tStarterSelection % STARTER_PAGE_SIZE;
    const u8 *generationName;

    if (region == 0)
        generationName = sText_StarterKanto;
    else if (region == 1)
        generationName = sText_StarterJohto;
    else
        generationName = sText_StarterHoenn;

    if (sStarterListWindowId == WINDOW_NONE)
    {
        // Plain white panel, no frame, like the starter list in
        // Eduardo's example image.
        sStarterListWindowId = AddWindow(&sWindowTemplate_StarterList);
    }
    if (sPreviewWindowId == WINDOW_NONE)
    {
        // Plain white panel, no frame, like the sprite preview box in
        // Eduardo's example image. It is 12x10 tiles (96x80 px), bigger
        // than the 64x64 sprite, so the sprite sits inside it with
        // white space around it instead of touching the edges.
        sPreviewWindowId = AddWindow(&sWindowTemplate_Preview);
    }
    FillWindowPixelBuffer(sStarterListWindowId, PIXEL_FILL(1));
    // The preview box MUST be filled white on every redraw. In v0.4 it
    // was never filled, so its tiles kept whatever was in VRAM and the
    // bottom of the box showed colourful garbage under the sprite.
    FillWindowPixelBuffer(sPreviewWindowId, PIXEL_FILL(1));
    AddTextPrinterParameterized(sStarterListWindowId, FONT_NARROW, generationName, 4, 2, 0, NULL);
    for (i = 0; i < STARTER_PAGE_SIZE; i++)
    {
        u16 species = sStarterMon[region * STARTER_PAGE_SIZE + i];
        if (i == slot)
            AddTextPrinterParameterized(sStarterListWindowId, FONT_NORMAL, sText_ListCursor, 4, 18 + i * 16, 0, NULL);
        AddTextPrinterParameterized(sStarterListWindowId, FONT_NORMAL, gSpeciesNames[species], 16, 18 + i * 16, 0, NULL);
    }
    PutWindowTilemap(sStarterListWindowId);
    PutWindowTilemap(sPreviewWindowId);
    ScheduleBgCopyTilemapToVram(0);
}

static void CreatePreviewSprite(u8 taskId)
{
    u8 spriteId;

    DestroyPreviewSprite();
    // Centre of the 12x10 preview box (tiles 17,1 -> px x136-232, y8-88).
    spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 48);
    if (spriteId == 0xFF)
        return;
    gSprites[spriteId].callback = SpriteCB_PreviewPokemon;
    sPreviewSpriteId = spriteId;
}

static void DestroyPreviewSprite(void)
{
    if (sPreviewSpriteId != 0xFF)
    {
        FreeOamMatrix(gSprites[sPreviewSpriteId].oam.matrixNum);
        FreeAndDestroyMonPicSprite(sPreviewSpriteId);
        sPreviewSpriteId = 0xFF;
    }
}

static void SpriteCB_PreviewPokemon(struct Sprite *sprite)
{
    // The preview sprite stays in its box; it does not drift anywhere.
    (void)sprite;
}

static void ClearStarterWindows(void)
{
    // Erase each list/preview panel completely. v0.4 used
    // FillWindowPixelBuffer(0) + ClearWindowTilemap + RemoveWindow,
    // which only erases the window's own tilemap rectangle. The frame
    // drawn by DrawStdFrame lives in a 1-tile ring OUTSIDE that
    // rectangle (see WindowFunc_DrawStdFrameWithCustomTileAndPalette in
    // src/menu.c), so the ring stayed on screen after B (back to the
    // region list) and after A (confirm): the empty preview frame on
    // the right and the dark strip under the region list in Eduardo's
    // screenshots are exactly those rings. ClearStdWindowAndFrameTo-
    // Transparent erases the window AND the ring (tilemap rect
    // tilemapLeft-1, tilemapTop-1, width+2, height+2, filled with tile
    // 0), and since v0.6 draws no frames at all there is no ring left
    // to forget in the first place. Belt and braces both.
    DestroyPreviewSprite();
    if (sRegionWindowId != WINDOW_NONE)
    {
        ClearStdWindowAndFrameToTransparent(sRegionWindowId, FALSE);
        RemoveWindow(sRegionWindowId);
        sRegionWindowId = WINDOW_NONE;
    }
    if (sStarterListWindowId != WINDOW_NONE)
    {
        ClearStdWindowAndFrameToTransparent(sStarterListWindowId, FALSE);
        RemoveWindow(sStarterListWindowId);
        sStarterListWindowId = WINDOW_NONE;
    }
    if (sPreviewWindowId != WINDOW_NONE)
    {
        ClearStdWindowAndFrameToTransparent(sPreviewWindowId, FALSE);
        RemoveWindow(sPreviewWindowId);
        sPreviewWindowId = WINDOW_NONE;
    }
    ScheduleBgCopyTilemapToVram(0);
}

// Bottom window on the starter screen: species name and category on two
// separate lines, 16 px apart. The old label crammed generation +
// category + name into one 32 px window at y = 0 / 9 / 17, which is why
// the three lines overlapped in the v0.2/v0.3 mGBA test.
// v0.6: text starts at x = 8, not x = 0. In v0.4 the first glyph sat
// exactly on the panel/frame edge (measured in the mGBA screenshot: the
// "C" of CHIKORITA starts at game px 25, the white panel at px 24),
// so at the emulator's non-integer scaling it looked cut off. The 8 px
// margin matches the text inset in Eduardo's example images. The Birch
// and confirm texts in window 0 stay at vanilla (0, 1): they were not
// cut, and their longest line only just fits the 192 px window.
static void UpdateStarterInfoText(u8 taskId)
{
    u8 categoryText[32];
    u16 species = GetStarterPokemon(gTasks[taskId].tStarterSelection);

    CopyMonCategoryText(SpeciesToNationalPokedexNum(species), categoryText);
    FillWindowPixelBuffer(0, PIXEL_FILL(1));
    AddTextPrinterParameterized(0, FONT_NORMAL, gSpeciesNames[species], 8, 1, 0, NULL);
    AddTextPrinterParameterized(0, FONT_NARROW, categoryText, 8, 17, 0, NULL);
    PutWindowTilemap(0);
    ScheduleBgCopyTilemapToVram(0);
}

static void Task_HandleStarterInput(u8 taskId)
{
    u8 slot = gTasks[taskId].tStarterSelection % STARTER_PAGE_SIZE;

    if (JOY_NEW(A_BUTTON))
    {
        u8 spriteId;

        ClearStarterWindows();

        // Create white circle background at the preview position
        // (centre of the 12x10 preview box, px 184,48).
        spriteId = CreateSprite(&sSpriteTemplate_StarterCircle, 184, 48, 1);
        gTasks[taskId].tCircleSpriteId = spriteId;

        // Create Pokémon sprite at the preview position; the vanilla
        // callback animates it to the centre of the screen.
        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 48);
        gSprites[spriteId].affineAnims = &sAffineAnims_StarterPokemon;
        gSprites[spriteId].callback = SpriteCB_StarterPokemon;

        gTasks[taskId].tPkmnSpriteId = spriteId;
        gTasks[taskId].func = Task_WaitForStarterSprite;
    }
    else if (JOY_NEW(DPAD_UP) && slot > 0)
    {
        gTasks[taskId].tStarterSelection--;
        PlaySE(SE_SELECT);
        DrawStarterList(taskId);
        CreatePreviewSprite(taskId);
        UpdateStarterInfoText(taskId);
    }
    else if (JOY_NEW(DPAD_DOWN) && slot < STARTER_PAGE_SIZE - 1)
    {
        gTasks[taskId].tStarterSelection++;
        PlaySE(SE_SELECT);
        DrawStarterList(taskId);
        CreatePreviewSprite(taskId);
        UpdateStarterInfoText(taskId);
    }
    else if (JOY_NEW(B_BUTTON))
    {
        // Back to the region list.
        PlaySE(SE_SELECT);
        ClearStarterWindows();
        gTasks[taskId].tPhase = STARTER_PHASE_REGION;
        gTasks[taskId].func = Task_ShowRegionList;
    }
}""",
        1,
        "two-screen starter selection flow",
    )

    # --- Delete the old single-screen input handler and label code ---------
    src = replace_exact(
        src,
        """static void Task_HandleStarterChooseInput(u8 taskId)
{
    u8 selection = gTasks[taskId].tStarterSelection;

    if (JOY_NEW(A_BUTTON))
    {
        u8 spriteId;

        ClearStarterLabel();

        // Create white circle background
        spriteId = CreateSprite(&sSpriteTemplate_StarterCircle, sPokeballCoords[selection][0], sPokeballCoords[selection][1], 1);
        gTasks[taskId].tCircleSpriteId = spriteId;

        // Create Pokémon sprite
        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), sPokeballCoords[selection][0], sPokeballCoords[selection][1]);
        gSprites[spriteId].affineAnims = &sAffineAnims_StarterPokemon;
        gSprites[spriteId].callback = SpriteCB_StarterPokemon;

        gTasks[taskId].tPkmnSpriteId = spriteId;
        gTasks[taskId].func = Task_WaitForStarterSprite;
    }
    else if (JOY_NEW(DPAD_LEFT) && selection > 0)
    {
        gTasks[taskId].tStarterSelection--;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
    else if (JOY_NEW(DPAD_RIGHT) && selection < STARTER_MON_COUNT - 1)
    {
        gTasks[taskId].tStarterSelection++;
        gTasks[taskId].func = Task_MoveStarterChooseCursor;
    }
}""",
        "",
        1,
        "remove old starter input handler",
    )
    src = replace_exact(
        src,
        """    gTasks[taskId].func = Task_StarterChoose;
}""",
        """    gTasks[taskId].func = Task_ShowStarterList;
}""",
        1,
        "declined starter returns to the starter list",
    )
    src = replace_exact(
        src,
        """static void CreateStarterPokemonLabel(u8 selection)
{
    u8 categoryText[32];
    struct WindowTemplate winTemplate;
    const u8 *speciesName;
    s32 width;
    u8 labelLeft, labelRight, labelTop, labelBottom;

    u16 species = GetStarterPokemon(selection);
    CopyMonCategoryText(SpeciesToNationalPokedexNum(species), categoryText);
    speciesName = gSpeciesNames[species];

    winTemplate = sWindowTemplate_StarterLabel;
    winTemplate.tilemapLeft = sStarterLabelCoords[selection][0];
    winTemplate.tilemapTop = sStarterLabelCoords[selection][1];

    sStarterLabelWindowId = AddWindow(&winTemplate);
    FillWindowPixelBuffer(sStarterLabelWindowId, PIXEL_FILL(0));

    width = GetStringCenterAlignXOffset(FONT_NARROW, categoryText, 0x68);
    AddTextPrinterParameterized3(sStarterLabelWindowId, FONT_NARROW, width, 1, sTextColors, 0, categoryText);

    width = GetStringCenterAlignXOffset(FONT_NORMAL, speciesName, 0x68);
    AddTextPrinterParameterized3(sStarterLabelWindowId, FONT_NORMAL, width, 17, sTextColors, 0, speciesName);

    PutWindowTilemap(sStarterLabelWindowId);
    ScheduleBgCopyTilemapToVram(0);

    labelLeft = sStarterLabelCoords[selection][0] * 8 - 4;
    labelRight = (sStarterLabelCoords[selection][0] + 13) * 8 + 4;
    labelTop = sStarterLabelCoords[selection][1] * 8;
    labelBottom = (sStarterLabelCoords[selection][1] + 4) * 8;
    SetGpuReg(REG_OFFSET_WIN0H, WIN_RANGE(labelLeft, labelRight));
    SetGpuReg(REG_OFFSET_WIN0V, WIN_RANGE(labelTop, labelBottom));
}""",
        "",
        1,
        "remove old overlapping starter label",
    )
    src = replace_exact(
        src,
        """static void ClearStarterLabel(void)
{
    FillWindowPixelBuffer(sStarterLabelWindowId, PIXEL_FILL(0));
    ClearWindowTilemap(sStarterLabelWindowId);
    RemoveWindow(sStarterLabelWindowId);
    sStarterLabelWindowId = WINDOW_NONE;
    SetGpuReg(REG_OFFSET_WIN0H, 0);
    SetGpuReg(REG_OFFSET_WIN0V, 0);
    ScheduleBgCopyTilemapToVram(0);
}""",
        "",
        1,
        "remove old starter label cleanup",
    )
    src = replace_exact(
        src,
        """static void Task_MoveStarterChooseCursor(u8 taskId)
{
    ClearStarterLabel();
    gTasks[taskId].func = Task_CreateStarterLabel;
}

static void Task_CreateStarterLabel(u8 taskId)
{
    CreateStarterPokemonLabel(gTasks[taskId].tStarterSelection);
    gTasks[taskId].func = Task_HandleStarterChooseInput;
}""",
        "",
        1,
        "remove old starter cursor tasks",
    )

    write_text(path, src)


def patch_single_normal_mode() -> None:
    path = "src/main_menu.c"
    src = read_text(path)
    old = """NewGameBirchSpeech_ClearGenderWindow(1, 1);
            gTasks[taskId].func = Task_NewGameBirchSpeech_Nuzlocke;"""
    new = """NewGameBirchSpeech_ClearGenderWindow(1, 1);
            // Generations has one fixed Normal ruleset; no challenge/difficulty picker.
            FlagClear(FLAG_HARD);
            FlagClear(FLAG_NUZLOCKE);
            gTasks[taskId].func = Task_NewGameBirchSpeech_WhatsYourName;"""
    src = replace_exact(src, old, new, 2, "fixed Normal ruleset")
    write_text(path, src)


BOSS_ITEMS = {
    "ROXANNE": ["ITEM_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
    "BRAWLY": ["ITEM_SUPER_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
    "WATTSON": ["ITEM_SUPER_POTION", "ITEM_SUPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "FLANNERY": ["ITEM_SUPER_POTION", "ITEM_SUPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "NORMAN": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "WINONA": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "TATE&LIZA": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "JUAN": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "SIDNEY": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "PHOEBE": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "GLACIA": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "DRAKE": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "WALLACE": ["ITEM_FULL_RESTORE", "ITEM_FULL_RESTORE", "ITEM_NONE", "ITEM_NONE"],
    "ARCHIE": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "MAXIE": ["ITEM_HYPER_POTION", "ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE"],
    "MATT": ["ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
    "SHELLY": ["ITEM_HYPER_POTION", "ITEM_NONE", "ITEM_NONE", "ITEM_NONE"],
}

BOSS_CLASSES = {
    "TRAINER_CLASS_LEADER",
    "TRAINER_CLASS_ELITE_FOUR",
    "TRAINER_CLASS_AQUA_LEADER",
    "TRAINER_CLASS_MAGMA_LEADER",
}
BOSS_AI_FLAGS = [
    "AI_SCRIPT_CHECK_BAD_MOVE",
    "AI_SCRIPT_TRY_TO_FAINT",
    "AI_SCRIPT_CHECK_VIABILITY",
    "AI_SCRIPT_HP_AWARE",
    "AI_SCRIPT_SETUP_FIRST_TURN",
]


def patch_trainers() -> None:
    path = "src/data/trainers.h"
    src = read_text(path)
    entry_re = re.compile(
        r"(?m)^    \[(TRAINER_[A-Z0-9_]+)\] =\n    \{\n(.*?)^    \},",
        re.DOTALL,
    )
    changed_items = set()
    changed_ai = 0

    def update_entry(match: re.Match[str]) -> str:
        nonlocal changed_ai
        trainer_id = match.group(1)
        block = match.group(2)

        name_match = re.search(r'\.trainerName\s*=\s*_\("([^"]+)"\)', block)
        trainer_name = name_match.group(1) if name_match else ""
        class_match = re.search(r"\.trainerClass\s*=\s*([A-Z0-9_]+)", block)
        trainer_class = class_match.group(1) if class_match else ""

        if trainer_class in BOSS_CLASSES or trainer_name in BOSS_ITEMS:
            ai_match = re.search(r"(\.aiFlags\s*=\s*)([^,]+)(,)", block)
            if ai_match:
                current = [flag.strip() for flag in ai_match.group(2).split("|")]
                for flag in BOSS_AI_FLAGS:
                    if flag not in current:
                        current.append(flag)
                replacement = ai_match.group(1) + " | ".join(current) + ai_match.group(3)
                block = block[:ai_match.start()] + replacement + block[ai_match.end():]
                changed_ai += 1

        if trainer_name in BOSS_ITEMS:
            items = ", ".join(BOSS_ITEMS[trainer_name])
            replacement = ".items = {" + items + "}"
            block, count = re.subn(r"\.items\s*=\s*\{[^}]*\}", replacement, block, count=1)
            if count != 1:
                raise SystemExit(f"Could not set trainer items for {trainer_id} ({trainer_name})")
            changed_items.add(trainer_name)

        return match.group(0).replace(match.group(2), block, 1)

    src = entry_re.sub(update_entry, src)
    missing = sorted(set(BOSS_ITEMS) - changed_items)
    if missing:
        raise SystemExit("Trainer item targets not found in this upstream revision: " + ", ".join(missing))
    if changed_ai < 8:
        raise SystemExit(f"Expected to upgrade at least 8 boss AI entries, upgraded {changed_ai}")
    write_text(path, src)
    print(f"Trainer pass: {len(changed_items)} boss groups receive item stocks; {changed_ai} boss AI entries upgraded.")


def main() -> None:
    patch_starters()
    patch_single_normal_mode()
    patch_trainers()
    print("Applied Pokémon Emerald: Generations gameplay baseline successfully.")


if __name__ == "__main__":
    main()
