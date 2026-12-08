#!/usr/bin/env python3
"""Apply the Pokemon Journey-style starter selection (v1.2) to the pinned
Modern Emerald source, on top of the v0.6 starter flow.

This is part of the v1.2 COMBINED version (Eduardo 2026-12-08 11:16 BRT:
one combined upload). It runs AFTER scripts/apply_generations.py (the
v0.6 starter flow) and after the translation script, and it replaces the
v0.6 starter layout with the exact Pokemon Journey design Eduardo sent
(image-b7de73ed.png list screen, image-099bca13.png confirm screen,
2026-12-08 11:09 BRT): "Aqui, eu quero assim, a tela de escolha do
Pokemon. Assim, exatamente assim. Algo simples."

Design (see main-menu-visual/docs/STARTER_V12_DESIGN.md for the full
spec, references and root-cause evidence):
- The overworld/bag scene stays as the background (no new lab map).
- List + preview boxes get a Journey blue border (2 px, palette 14
  index 8, the message-box blue), drawn INSIDE each window's own pixel
  buffer so clearing the window erases the border too (the v0.4
  DrawStdFrame ring bug cannot recur).
- Preview box: sprite shifted up (centre y 40, so it ends above the
  divider), thin grey divider line, category line centred under it
  (e.g. "SEMENTE POKEMON"). The species name is in the list; the
  bottom box shows the question.
- Black "Prof. Birch" nameplate, bottom-left above the message box.
  Palette 14 has no black entry, so its unused index 15 (slate blue)
  is set to black on this screen only (the palette is reloaded on the
  next screen).
- Bottom question (starter screen): "Qual POKEMON sera o seu primeiro
  parceiro?" (NEW string, not in the approved table). Region screen
  keeps the approved "O PROF. BIRCH ESTA EM PERIGO!...".
- Confirm: NO white circle (Journey shows the Pokemon big in the
  scene); the Pokemon animates to screen centre (120, 64) and the
  bottom text is "Entao, voce quer o {SPECIES}. E essa a sua escolha?"
  with SIM/NAO. The Yes/No box keeps the standard frame (its blue
  border is a follow-up; CreateYesNoMenu owns that window).
- Region header stays "KANTO - GEN I" (not "GERACAO I").

Bug fixes (root causes verified against the pinned upstream):
1. Preview-box garbage pixels (Screenshot_6): the preview window never
   got its tile data copied to VRAM. PutWindowTilemap only writes the
   tilemap buffer; the tile DATA is copied by CopyWindowToVram, which
   the text printer calls as it renders — and the preview window gets
   no text, so nothing ever flushed it. Its tiles kept stale VRAM
   contents (colourful vertical-stripe garbage). Fix: explicit
   CopyWindowToVram(sPreviewWindowId, COPYWIN_GFX) in DrawStarterList
   (the category line now printed into the preview window also flushes
   it, but the explicit copy makes the white fill visible immediately).
2. Bottom text clipped at the left edge (Screenshot_5/7): window-0
   texts printed at x=0 lose the first glyph's left pixels. The v0.6
   info text at x=8 in the SAME window is clean (Screenshot_6), so
   the Birch + confirm texts move to x=8 too.
3. Preview sprite replayed the battle scale-in on every DPAD change
   (CreateMonPicSprite_Affine sets affineAnims to the battle opponent
   table). The preview sprite is now static (affineMode off).

Files patched: src/starter_choose.c only. The two new strings are
file-static in starter_choose.c (like the v0.6 region/starter strings),
so nothing in strings.c / strings.h changes and the translation script
cannot overwrite them. The white-circle sprite resources stay in the
file (unused but harmless; removing them is a separate cleanup).
"""

from __future__ import annotations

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


def patch_starter_v12() -> None:
    path = "src/starter_choose.c"
    src = read_text(path)

    # --- string_util.h for StringCopy / StringExpandPlaceholders /
    # gStringVar1 / gStringVar4 (the Journey confirm text). -----------
    src = replace_exact(
        src,
        '#include "strings.h"',
        '#include "strings.h"\n#include "string_util.h"',
        1,
        "include string_util.h for the confirm text",
    )

    # --- Declarations: UpdateStarterInfoText is replaced by the
    # question + nameplate helpers and the border/divider helpers. ---
    src = replace_exact(
        src,
        "static void UpdateStarterInfoText(u8 taskId);",
        """static void ShowStarterQuestion(u8 taskId);
static void ShowBirchNameplate(void);
static void DrawStarterWindowBorder(u8 windowId);
static void DrawPreviewDivider(u8 windowId);""",
        1,
        "starter v1.2 helper declarations",
    )

    # --- Nameplate window template + id (see the .bss note in
    # apply_generations.py: uninitialised, set at runtime). The
    # nameplate is 10x2 tiles at (1,13), baseBlock 0x0274: the gap
    # between the confirm window (0x0260, 20 tiles) and the region
    # list (0x02A8) is free (the old starter label used 0x0274). ----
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
    .height = 10,
    .paletteNum = 14,
    .baseBlock = 0x0382
};

// Black "Prof. Birch" nameplate (Journey style), bottom-left above
// the message box. 10x2 tiles; see ShowBirchNameplate for the black
// fill (palette 14 index 15, set to black on this screen only).
static const struct WindowTemplate sWindowTemplate_BirchNameplate =
{
    .bg = 0,
    .tilemapLeft = 1,
    .tilemapTop = 13,
    .width = 10,
    .height = 2,
    .paletteNum = 14,
    .baseBlock = 0x0274
};

static const u8 sText_BirchNameplate[] = _("Prof. Birch");
static const u8 sText_StarterPartnerQuestion[] = _("Qual POKEMON sera o seu primeiro parceiro?");
static const u8 sText_ConfirmStarterJourney[] = _("Entao, voce quer o {STR_VAR_1}.\\nE essa a sua escolha?$");""",
        1,
        "Birch nameplate template + v1.2 strings",
    )
    src = replace_exact(
        src,
        """static u8 sRegionWindowId;
static u8 sStarterListWindowId;
static u8 sPreviewWindowId;
static u8 sPreviewSpriteId;""",
        """static u8 sRegionWindowId;
static u8 sStarterListWindowId;
static u8 sPreviewWindowId;
static u8 sPreviewSpriteId;
static u8 sBirchNameplateWindowId;""",
        1,
        "Birch nameplate window id",
    )

    # --- Nameplate id initialised with the other window ids. --------
    src = replace_exact(
        src,
        """    sRegionWindowId = WINDOW_NONE;
    sStarterListWindowId = WINDOW_NONE;
    sPreviewWindowId = WINDOW_NONE;
    sPreviewSpriteId = 0xFF;""",
        """    sRegionWindowId = WINDOW_NONE;
    sStarterListWindowId = WINDOW_NONE;
    sPreviewWindowId = WINDOW_NONE;
    sPreviewSpriteId = 0xFF;
    sBirchNameplateWindowId = WINDOW_NONE;""",
        1,
        "initialise Birch nameplate window id",
    )

    # --- Palette 14 index 15 becomes black on this screen only (the
    # textbox palette has no black entry; index 15 is slate blue and
    # unused on this screen — the windows use 1, 2, 3 and the border
    # uses 8). The palette is reloaded on the next screen. ------------
    src = replace_exact(
        src,
        """    LoadPalette(GetOverworldTextboxPalettePtr(), BG_PLTT_ID(14), PLTT_SIZE_4BPP);""",
        """    LoadPalette(GetOverworldTextboxPalettePtr(), BG_PLTT_ID(14), PLTT_SIZE_4BPP);
    {
        // Generations (v1.2, Journey style): black for the "Prof.
        // Birch" nameplate (see ShowBirchNameplate).
        u16 black = RGB_BLACK;
        LoadPalette(&black, BG_PLTT_ID(14) + 15, PLTT_SIZEOF(1));
    }""",
        1,
        "palette 14 index 15 = black for the nameplate",
    )

    # --- Border / divider / nameplate / question helpers, before
    # DrawRegionList. --------------------------------------------------
    src = replace_exact(
        src,
        "static void DrawRegionList(u8 taskId)\n{",
        """static void DrawStarterWindowBorder(u8 windowId)
{
    // Journey-style blue border (2 px, palette 14 index 8, the
    // message-box blue), drawn INSIDE the window's own pixel buffer,
    // so clearing the window erases the border too — no ring left
    // behind on B or A (the v0.4 DrawStdFrame bug). 4bpp tile data:
    // each tile is 32 bytes (8 rows x 4 bytes, 2 pixels per byte,
    // low nibble = left pixel); a whole byte of 0x88 is two blue
    // pixels, so the edges are set a byte at a time.
    u8 *tileData = gWindows[windowId].tileData;
    u8 width = gWindows[windowId].window.width;
    u8 height = gWindows[windowId].window.height;
    u8 tx, ty, i;
    for (tx = 0; tx < width; tx++)
    {
        u8 *top = tileData + (0 * width + tx) * 32;
        u8 *bottom = tileData + ((height - 1) * width + tx) * 32;
        for (i = 0; i < 8; i++)
        {
            top[i] = 0x88;
            bottom[24 + i] = 0x88;
        }
    }
    for (ty = 0; ty < height; ty++)
    {
        u8 *left = tileData + (ty * width + 0) * 32;
        u8 *right = tileData + (ty * width + (width - 1)) * 32;
        for (i = 0; i < 8; i++)
        {
            left[i * 4] = 0x88;
            right[i * 4 + 3] = 0x88;
        }
    }
}

static void DrawPreviewDivider(u8 windowId)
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

static void ShowBirchNameplate(void)
{
    // Black nameplate with white text, bottom-left above the message
    // box (Journey style). Created once; redrawn on every entry to
    // the region / starter screens. It is never cleared by
    // ClearStarterWindows (it is shown on all three screens, list
    // and confirm alike); the overworld re-inits the windows on exit.
    if (sBirchNameplateWindowId == WINDOW_NONE)
        sBirchNameplateWindowId = AddWindow(&sWindowTemplate_BirchNameplate);
    FillWindowPixelBuffer(sBirchNameplateWindowId, PIXEL_FILL(15));
    AddTextPrinterParameterized3(sBirchNameplateWindowId, FONT_NORMAL, GetStringCenterAlignXOffset(FONT_NORMAL, sText_BirchNameplate, 80), 1, sTextColors, 0, sText_BirchNameplate);
    PutWindowTilemap(sBirchNameplateWindowId);
    ScheduleBgCopyTilemapToVram(0);
}

static void ShowStarterQuestion(u8 taskId)
{
    // Bottom question on the starter screen (Journey style). The
    // species name is in the list and the category is in the preview
    // box, so the bottom box carries only the question. Text starts
    // at x = 8, not x = 0 (see the clipping fix in the header).
    FillWindowPixelBuffer(0, PIXEL_FILL(1));
    AddTextPrinterParameterized(0, FONT_NORMAL, sText_StarterPartnerQuestion, 8, 1, 0, NULL);
    PutWindowTilemap(0);
    ScheduleBgCopyTilemapToVram(0);
}

static void DrawRegionList(u8 taskId)
{""",
        1,
        "starter v1.2 border/divider/nameplate/question helpers",
    )

    # --- Region screen: Birch text at x = 8 (clipping fix) + the
    # nameplate. The region list itself keeps the story line
    # (approved gText_BirchInTrouble). --------------------------------
    src = replace_exact(
        src,
        """    ClearStarterWindows();
    DrawRegionList(taskId);
    FillWindowPixelBuffer(0, PIXEL_FILL(1));
    DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x2A8, 0xD);
    AddTextPrinterParameterized(0, FONT_NORMAL, gText_BirchInTrouble, 0, 1, 0, NULL);""",
        """    ClearStarterWindows();
    DrawRegionList(taskId);
    ShowBirchNameplate();
    FillWindowPixelBuffer(0, PIXEL_FILL(1));
    DrawStdFrameWithCustomTileAndPalette(0, FALSE, 0x2A8, 0xD);
    AddTextPrinterParameterized(0, FONT_NORMAL, gText_BirchInTrouble, 8, 1, 0, NULL);""",
        1,
        "region screen: Birch text x=8 + nameplate",
    )

    # --- Region list gets the blue border. ---------------------------
    src = replace_exact(
        src,
        """    FillWindowPixelBuffer(sRegionWindowId, PIXEL_FILL(1));
    for (i = 0; i < STARTER_PAGE_SIZE; i++)""",
        """    FillWindowPixelBuffer(sRegionWindowId, PIXEL_FILL(1));
    DrawStarterWindowBorder(sRegionWindowId);
    for (i = 0; i < STARTER_PAGE_SIZE; i++)""",
        1,
        "region list blue border",
    )

    # --- Starter screen: nameplate + question (replaces the old
    # species/category bottom text). ----------------------------------
    src = replace_exact(
        src,
        """static void Task_ShowStarterList(u8 taskId)
{
    gTasks[taskId].tPhase = STARTER_PHASE_STARTER;
    DrawStarterList(taskId);
    CreatePreviewSprite(taskId);
    UpdateStarterInfoText(taskId);
    gTasks[taskId].func = Task_HandleStarterInput;
}""",
        """static void Task_ShowStarterList(u8 taskId)
{
    gTasks[taskId].tPhase = STARTER_PHASE_STARTER;
    DrawStarterList(taskId);
    CreatePreviewSprite(taskId);
    ShowBirchNameplate();
    ShowStarterQuestion(taskId);
    gTasks[taskId].func = Task_HandleStarterInput;
}""",
        1,
        "starter screen: nameplate + question",
    )

    # --- DrawStarterList: blue borders, preview divider + category,
    # and the VRAM flush that fixes the garbage pixels. The sprite is
    # shifted up (centre y 40 in CreatePreviewSprite) so it ends above
    # the divider; the category sits under the divider at local y 66.
    src = replace_exact(
        src,
        """    FillWindowPixelBuffer(sStarterListWindowId, PIXEL_FILL(1));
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
}""",
        """    FillWindowPixelBuffer(sStarterListWindowId, PIXEL_FILL(1));
    DrawStarterWindowBorder(sStarterListWindowId);
    // The preview box MUST be filled white on every redraw AND its
    // tile data flushed to VRAM. In v0.4 it was never filled, so its
    // tiles kept whatever was in VRAM; v0.6 filled it but never
    // flushed it — PutWindowTilemap only writes the tilemap buffer,
    // and the text printer (which flushes a window's tile data as it
    // renders) never prints into this window. So the box showed
    // colourful garbage under the sprite (Screenshot_6). The explicit
    // CopyWindowToVram below is the fix.
    FillWindowPixelBuffer(sPreviewWindowId, PIXEL_FILL(1));
    DrawStarterWindowBorder(sPreviewWindowId);
    DrawPreviewDivider(sPreviewWindowId);
    {
        // Category line under the divider, centred (Journey style).
        u8 categoryText[32];
        u16 selectedSpecies = GetStarterPokemon(gTasks[taskId].tStarterSelection);
        CopyMonCategoryText(SpeciesToNationalPokedexNum(selectedSpecies), categoryText);
        AddTextPrinterParameterized(sPreviewWindowId, FONT_NARROW, categoryText, GetStringCenterAlignXOffset(FONT_NARROW, categoryText, 96), 66, 0, NULL);
    }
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
    CopyWindowToVram(sPreviewWindowId, COPYWIN_GFX);
    ScheduleBgCopyTilemapToVram(0);
}""",
        1,
        "starter list: borders, divider, category, VRAM flush",
    )

    # --- Preview sprite: shifted up (centre y 40) so it ends above
    # the divider, and static (no battle scale-in on every DPAD
    # change). ---------------------------------------------------------
    src = replace_exact(
        src,
        """    DestroyPreviewSprite();
    // Centre of the 12x10 preview box (tiles 17,1 -> px x136-232, y8-88).
    spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 48);""",
        """    DestroyPreviewSprite();
    // Top of the 12x10 preview box (tiles 17,1 -> px x136-232, y8-88):
    // centre y 40 puts the 64x64 sprite at y 8-72, just above the
    // divider line at local y 64.
    spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 40);
    // Static preview: CreateMonPicSprite_Affine gives the sprite the
    // battle opponent scale-in animation, which replayed on every
    // DPAD change. Turn affine off (Journey's preview is static).
    gSprites[spriteId].oam.affineMode = ST_OAM_AFFINE_OFF;
    gSprites[spriteId].affineAnims = gDummySpriteAffineAnimTable;""",
        1,
        "preview sprite shifted up + static",
    )

    # --- Remove the old bottom info text (name + category in window
    # 0). Its job is split: the category lives in the preview box
    # (DrawStarterList) and the bottom box carries the question
    # (ShowStarterQuestion). ------------------------------------------
    src = replace_exact(
        src,
        """// Bottom window on the starter screen: species name and category on two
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

""",
        "",
        1,
        "remove old bottom info text",
    )

    # --- DPAD handlers: no more UpdateStarterInfoText (the category
    # updates inside DrawStarterList). --------------------------------
    src = replace_exact(
        src,
        """    else if (JOY_NEW(DPAD_UP) && slot > 0)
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
    }""",
        """    else if (JOY_NEW(DPAD_UP) && slot > 0)
    {
        gTasks[taskId].tStarterSelection--;
        PlaySE(SE_SELECT);
        DrawStarterList(taskId);
        CreatePreviewSprite(taskId);
    }
    else if (JOY_NEW(DPAD_DOWN) && slot < STARTER_PAGE_SIZE - 1)
    {
        gTasks[taskId].tStarterSelection++;
        PlaySE(SE_SELECT);
        DrawStarterList(taskId);
        CreatePreviewSprite(taskId);
    }""",
        1,
        "DPAD handlers drop UpdateStarterInfoText",
    )

    # --- A-button: no white circle (Journey shows the Pokemon big in
    # the scene). The Pokemon sprite still animates to screen centre
    # (120, 64) via SpriteCB_StarterPokemon. --------------------------
    src = replace_exact(
        src,
        """        ClearStarterWindows();

        // Create white circle background at the preview position
        // (centre of the 12x10 preview box, px 184,48).
        spriteId = CreateSprite(&sSpriteTemplate_StarterCircle, 184, 48, 1);
        gTasks[taskId].tCircleSpriteId = spriteId;

        // Create Pokémon sprite at the preview position; the vanilla
        // callback animates it to the centre of the screen.
        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 48);""",
        """        ClearStarterWindows();

        // No white circle (Journey style): the Pokemon stands big in
        // the scene. Create it at the preview position; the vanilla
        // callback animates it to the centre of the screen.
        spriteId = CreatePokemonFrontSprite(GetStarterPokemon(gTasks[taskId].tStarterSelection), 184, 48);""",
        1,
        "confirm: no white circle",
    )

    # --- Wait for the Pokemon sprite (not the removed circle) to
    # reach screen centre. --------------------------------------------
    src = replace_exact(
        src,
        """static void Task_WaitForStarterSprite(u8 taskId)
{
    if (gSprites[gTasks[taskId].tCircleSpriteId].affineAnimEnded &&
        gSprites[gTasks[taskId].tCircleSpriteId].x == STARTER_PKMN_POS_X &&
        gSprites[gTasks[taskId].tCircleSpriteId].y == STARTER_PKMN_POS_Y)
    {
        gTasks[taskId].func = Task_AskConfirmStarter;
    }
}""",
        """static void Task_WaitForStarterSprite(u8 taskId)
{
    // No circle any more (v1.2): wait for the Pokemon sprite itself
    // to reach screen centre (120, 64). SpriteCB_StarterPokemon moves
    // it 4 px/frame horizontally and 2 px/frame vertically, so from
    // (184, 48) it lands exactly on (120, 64).
    if (gSprites[gTasks[taskId].tPkmnSpriteId].x == STARTER_PKMN_POS_X &&
        gSprites[gTasks[taskId].tPkmnSpriteId].y == STARTER_PKMN_POS_Y)
    {
        gTasks[taskId].func = Task_AskConfirmStarter;
    }
}""",
        1,
        "wait for Pokemon sprite at centre",
    )

    # --- Confirm text: Journey wording with the species name, at
    # x = 8 (clipping fix). -------------------------------------------
    src = replace_exact(
        src,
        """static void Task_AskConfirmStarter(u8 taskId)
{
    PlayCry_Normal(GetStarterPokemon(gTasks[taskId].tStarterSelection), 0);
    FillWindowPixelBuffer(0, PIXEL_FILL(1));
    AddTextPrinterParameterized(0, FONT_NORMAL, gText_ConfirmStarterChoice, 0, 1, 0, NULL);""",
        """static void Task_AskConfirmStarter(u8 taskId)
{
    PlayCry_Normal(GetStarterPokemon(gTasks[taskId].tStarterSelection), 0);
    FillWindowPixelBuffer(0, PIXEL_FILL(1));
    StringCopy(gStringVar1, gSpeciesNames[GetStarterPokemon(gTasks[taskId].tStarterSelection)]);
    StringExpandPlaceholders(gStringVar4, sText_ConfirmStarterJourney);
    AddTextPrinterParameterized(0, FONT_NORMAL, gStringVar4, 8, 1, 0, NULL);""",
        1,
        "confirm text: Journey wording + species name, x=8",
    )

    # --- NO branch: no circle to destroy any more. -------------------
    src = replace_exact(
        src,
        """    case 1:  // NO
    case MENU_B_PRESSED:
        PlaySE(SE_SELECT);
        spriteId = gTasks[taskId].tPkmnSpriteId;
        FreeOamMatrix(gSprites[spriteId].oam.matrixNum);
        FreeAndDestroyMonPicSprite(spriteId);

        spriteId = gTasks[taskId].tCircleSpriteId;
        FreeOamMatrix(gSprites[spriteId].oam.matrixNum);
        DestroySprite(&gSprites[spriteId]);
        gTasks[taskId].func = Task_DeclineStarter;""",
        """    case 1:  // NO
    case MENU_B_PRESSED:
        PlaySE(SE_SELECT);
        spriteId = gTasks[taskId].tPkmnSpriteId;
        FreeOamMatrix(gSprites[spriteId].oam.matrixNum);
        FreeAndDestroyMonPicSprite(spriteId);
        gTasks[taskId].func = Task_DeclineStarter;""",
        1,
        "NO branch: no circle to destroy",
    )

    write_text(path, src)
    print("Starter v1.2 pass: Journey blue borders, divider + category, nameplate, question, confirm without circle, garbage + clipping fixes.")


def main() -> None:
    patch_starter_v12()
    print("Applied Pokemon Emerald: Generations starter selection v1.2 successfully.")


if __name__ == "__main__":
    main()
