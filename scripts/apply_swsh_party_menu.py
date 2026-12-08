#!/usr/bin/env python3
"""
Aplica o layout e visual completo estilo Sword/Shield ao Menu de Grupo
(src/party_menu.c) do projeto Pokemon Emerald: Generations.

Uso:
  python3 apply_swsh_party_menu.py --dry-run
  python3 apply_swsh_party_menu.py --repo /caminho/do/pokeemerald
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

MARKER_DEFS_START = "/* SWSH_PARTY_MENU_DEFS_START */"
MARKER_DEFS_END = "/* SWSH_PARTY_MENU_DEFS_END */"

MARKER_ALL = [
    MARKER_DEFS_START,
    MARKER_DEFS_END,
    "/* SWSH_PARTY_MENU_INTERNAL_FIELDS */",
    "/* SWSH_PARTY_MENU_INIT_FIELDS */",
    "/* SWSH_PARTY_MENU_FREE_HOOK */",
    "/* SWSH_PARTY_MENU_BG_HOOK */",
    "/* SWSH_PARTY_MENU_BOXES_HOOK */",
    "/* SWSH_PARTY_MENU_CANCEL_SPR_HOOK */",
    "/* SWSH_PARTY_MENU_ANIMATE_HOOK */",
    "/* SWSH_PARTY_MENU_DRAW_BTN_HOOK */",
    "/* SWSH_PARTY_MENU_NAV_HOOK */",
    "/* SWSH_PARTY_MENU_WINDOWS_HOOK */",
    "/* SWSH_PARTY_MENU_BTN_WIN_HOOK */",
    "/* SWSH_PARTY_MENU_EMPTY_SLOT_HOOK */",
    "/* SWSH_PARTY_MENU_STDMSG_HOOK */",
    "/* SWSH_PARTY_MENU_SWITCH_DIR_HOOK */",
    "/* SWSH_PARTY_MENU_SLIDE_OFF_HOOK */",
    "/* SWSH_PARTY_MENU_SWITCH_POST_HOOK */",
    "/* SWSH_PARTY_MENU_HP_UPD_HOOK */",
    "/* SWSH_PARTY_MENU_RARE_CANDY_HOOK */",
    "/* SWSH_PARTY_MENU_HELD_UPD_HOOK */",
    "/* SWSH_PARTY_MENU_MED_UPD_HOOK */",
]

SWSH_DEFS_BLOCK = r"""/* SWSH_PARTY_MENU_DEFS_START */
#define TAG_SWSH_PREVIEW_PIC  55200
#define TAG_SWSH_PREVIEW_PAL  55201
#define SWSH_MON_PIC_SIZE     0x800
#define SWSH_MON_PIC_BUF_SIZE 0x2000
#define SWSH_POKEBALL_TILE_START 0x100
#define SWSH_POKEBALL_DIM_TILES  10
#define SWSH_POKEBALL_PAL_NUM    11
#define SWSH_UI_PAL_NUM          12

static void BlitBitmapToPartyWindow_SwSh(u8 windowId, u8 x, u8 y, u8 width, u8 height, bool8 hideHP);
static void SwSh_DrawEmptySlot(u8 windowId);
static void SwSh_SetupBg1Backdrop(void);
static void SwSh_InitRightPanelWindows(void);
static void SwSh_DestroyPreviewSprite(void);
static void SwSh_UpdateSelectedPreview(u8 slot, bool8 forceReload);
static void SwSh_UpdateSelectedInfoPanel(u8 slot);

static const u16 sSwShPokeballBgPalette[16] =
{
    RGB(0, 0, 0),
    RGB(7, 2, 3),
    RGB(26, 10, 12),
    RGB(25, 22, 23),
    RGB(11, 4, 5),
    RGB(31, 30, 30),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
};

static const u16 sSwShUiPalette[16] =
{
    RGB(0, 0, 0),
    RGB(31, 31, 31),
    RGB(4, 4, 6),
    RGB(21, 4, 6),
    RGB(29, 28, 29),
    RGB(11, 21, 31),
    RGB(31, 14, 18),
    RGB(14, 14, 16),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
    RGB(0, 0, 0),
};

static const u8 sSwShFontWhite[]  = {0, 1, 2};
static const u8 sSwShFontMale[]   = {0, 5, 2};
static const u8 sSwShFontFemale[] = {0, 6, 2};

static const struct OamData sSwShPreviewOam =
{
    .y = 0,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(64x64),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(64x64),
    .tileNum = 0,
    .priority = 1,
    .paletteNum = 0,
    .affineParam = 0,
};

static const struct SpriteTemplate sSwShPreviewSpriteTemplate =
{
    .tileTag = TAG_SWSH_PREVIEW_PIC,
    .paletteTag = TAG_SWSH_PREVIEW_PAL,
    .oam = &sSwShPreviewOam,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

static const struct WindowTemplate sSwShSinglePartyMenuWindowTemplate[] =
{
    { .bg = 0, .tilemapLeft = 1, .tilemapTop = 0,  .width = 14, .height = 3, .paletteNum = 3, .baseBlock = 0x060 },
    { .bg = 0, .tilemapLeft = 1, .tilemapTop = 3,  .width = 14, .height = 3, .paletteNum = 4, .baseBlock = 0x08A },
    { .bg = 0, .tilemapLeft = 1, .tilemapTop = 6,  .width = 14, .height = 3, .paletteNum = 5, .baseBlock = 0x0B4 },
    { .bg = 0, .tilemapLeft = 1, .tilemapTop = 9,  .width = 14, .height = 3, .paletteNum = 6, .baseBlock = 0x0DE },
    { .bg = 0, .tilemapLeft = 1, .tilemapTop = 12, .width = 14, .height = 3, .paletteNum = 7, .baseBlock = 0x108 },
    { .bg = 0, .tilemapLeft = 1, .tilemapTop = 15, .width = 14, .height = 3, .paletteNum = 8, .baseBlock = 0x132 },
    { .bg = 2, .tilemapLeft = 2, .tilemapTop = 15, .width = 26, .height = 4, .paletteNum = 14, .baseBlock = 0x295 },
    DUMMY_WIN_TEMPLATE,
};

static const struct WindowTemplate sSwShHeaderWindowTemplate =
{
    .bg = 0, .tilemapLeft = 16, .tilemapTop = 0, .width = 13, .height = 2, .paletteNum = SWSH_UI_PAL_NUM, .baseBlock = 0x15C
};

static const struct WindowTemplate sSwShDetailsWindowTemplate =
{
    .bg = 0, .tilemapLeft = 16, .tilemapTop = 10, .width = 13, .height = 3, .paletteNum = SWSH_UI_PAL_NUM, .baseBlock = 0x176
};

static const struct WindowTemplate sSwShConfirmButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 16, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x19D
};

static const struct WindowTemplate sSwShCancelButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 23, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x1AB
};

static const struct WindowTemplate sSwShMultiCancelButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 23, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x1AB
};

static const struct WindowTemplate sSwShDefaultPartyMsgWindowTemplate =
{
    .bg = 2, .tilemapLeft = 16, .tilemapTop = 14, .width = 12, .height = 3, .paletteNum = 14, .baseBlock = 0x250
};

static const u8 sSwShPartyMenuSpriteCoords[PARTY_SIZE][8] =
{
    { 16,  14, 26,  17, 44,  16, 10,  11 },
    { 16,  38, 26,  41, 44,  40, 10,  35 },
    { 16,  62, 26,  65, 44,  64, 10,  59 },
    { 16,  86, 26,  89, 44,  88, 10,  83 },
    { 16, 110, 26, 113, 44, 112, 10, 107 },
    { 16, 134, 26, 137, 44, 136, 10, 131 },
};

static const struct PartyMenuBoxInfoRects sSwShPartyBoxInfoRects =
{
    .blitFunc = BlitBitmapToPartyWindow_SwSh,
    .dimensions =
    {
        28,  0, 56, 8,  // Nickname
        28, 11, 24, 8,  // Level
        96,  0,  8, 8,  // Gender
        60, 12, 24, 8,  // Current HP
        79, 12, 24, 8,  // Max HP
        60,  9, 44, 0,  // HP Bar (x, y, maxWidth)
    },
    .descTextLeft = 58,
    .descTextTop = 9,
    .descTextWidth = 52,
    .descTextHeight = 14,
};

static void SwSh_FillRectClipped(u8 windowId, u8 color, s16 rx, s16 ry, s16 rw, s16 rh, s16 cx, s16 cy, s16 cw, s16 ch)
{
    s16 x1 = (rx > cx) ? rx : cx;
    s16 y1 = (ry > cy) ? ry : cy;
    s16 x2 = ((rx + rw) < (cx + cw)) ? (rx + rw) : (cx + cw);
    s16 y2 = ((ry + rh) < (cy + ch)) ? (ry + rh) : (cy + ch);

    if (x2 > x1 && y2 > y1)
        FillWindowPixelRect(windowId, color, x1, y1, x2 - x1, y2 - y1);
}

static void BlitBitmapToPartyWindow_SwSh(u8 windowId, u8 x, u8 y, u8 width, u8 height, bool8 hideHP)
{
    s16 cx, cy, cw, ch;
    u8 borderColor = sPartyBoxPalOffsets1[0];
    u8 innerColor  = sPartyBoxPalOffsets1[1];
    u8 fillColor   = sPartyBoxPalOffsets1[2];
    u8 tabColor    = sPartyBoxPalOffsets2[0];
    u8 divColor    = sPartyBoxPalOffsets2[1];

    if (width == 0 && height == 0)
    {
        cx = 0;
        cy = 0;
        cw = 112;
        ch = 24;
    }
    else
    {
        cx = x * 8;
        cy = y * 8;
        cw = width * 8;
        ch = height * 8;
        if (cy >= 16 && ch <= 8)
        {
            cy -= 4;
            ch += 4;
        }
        if (cx + cw > 112)
            cw = 112 - cx;
        if (cy + ch > 24)
            ch = 24 - cy;
    }

    // Fundo transparente nas quinas e corpo do cartao
    SwSh_FillRectClipped(windowId, 0,          0,  0, 112, 24, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, fillColor,  1,  1, 110, 22, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, tabColor,   1,  1,  23, 22, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, divColor,  24,  1,   1, 22, cx, cy, cw, ch);

    // Bordas e chanfro Sword/Shield
    SwSh_FillRectClipped(windowId, borderColor,   2,  0, 108, 1, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, borderColor,   2, 23, 108, 1, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, borderColor,   0,  2,   1, 20, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, borderColor, 111,  2,   1, 20, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, borderColor,   1,  1,   1,  1, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, borderColor, 110,  1,   1,  1, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, borderColor,   1, 22,   1,  1, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, borderColor, 110, 22,   1,  1, cx, cy, cw, ch);

    SwSh_FillRectClipped(windowId, innerColor, 2, 1, 108, 1, cx, cy, cw, ch);
    SwSh_FillRectClipped(windowId, innerColor, 2, 22, 108, 1, cx, cy, cw, ch);

    if (!hideHP)
    {
        SwSh_FillRectClipped(windowId, 0x02, 58,  8, 48, 5, cx, cy, cw, ch);
        SwSh_FillRectClipped(windowId, 0x0D, 60,  9, 44, 1, cx, cy, cw, ch);
        SwSh_FillRectClipped(windowId, 0x02, 60, 10, 44, 2, cx, cy, cw, ch);
    }
}

static void SwSh_DrawEmptySlot(u8 windowId)
{
    u8 borderColor = sPartyBoxNoMonPalOffsets[0];
    u8 fillColor   = sPartyBoxNoMonPalOffsets[1];

    FillWindowPixelRect(windowId, 0,           0,  0, 112, 24);
    FillWindowPixelRect(windowId, fillColor,   1,  1, 110, 22);
    FillWindowPixelRect(windowId, borderColor, 2,  0, 108,  1);
    FillWindowPixelRect(windowId, borderColor, 2, 23, 108,  1);
    FillWindowPixelRect(windowId, borderColor, 0,  2,   1, 20);
    FillWindowPixelRect(windowId, borderColor, 111, 2,  1, 20);
    FillWindowPixelRect(windowId, borderColor, 1,  1,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 110, 1,  1,  1);
    FillWindowPixelRect(windowId, borderColor, 1, 22,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 110, 22, 1,  1);
}

static void SwSh_SetupBg1Backdrop(void)
{
    u8 *tiles;
    u16 *tilemap;
    u16 bgBaseTile;
    s32 tx, ty;
    s32 px, py;
    const s32 totalPx = SWSH_POKEBALL_DIM_TILES * 8;
    const s32 center = totalPx / 2;

    tilemap = (u16 *)sPartyBgTilemapBuffer;
    bgBaseTile = tilemap[29];
    FillBgTilemapBufferRect(1, bgBaseTile & 0x3FF, 0, 0, 30, 20, bgBaseTile >> 12);

    tiles = AllocZeroed(SWSH_POKEBALL_DIM_TILES * SWSH_POKEBALL_DIM_TILES * 32);
    if (tiles != NULL)
    {
        for (py = 0; py < totalPx; py++)
        {
            s32 dy = py - center;
            for (px = 0; px < totalPx; px++)
            {
                s32 dx = px - center;
                s32 r2 = dx * dx + dy * dy;
                u8 color = 0;

                if (r2 <= 38 * 38)
                {
                    if (r2 >= 34 * 34)
                        color = 1;
                    else if (r2 <= 12 * 12)
                    {
                        if (r2 >= 9 * 9)
                            color = 1;
                        else if (r2 <= 4 * 4)
                            color = 3;
                        else
                            color = 5;
                    }
                    else if (dy >= -4 && dy <= 4)
                    {
                        color = (dy == -4 || dy == 4) ? 1 : 4;
                    }
                    else if (dy < -4)
                    {
                        color = 2;
                    }
                    else
                    {
                        color = 3;
                    }
                }

                if (color != 0)
                {
                    u32 tileIdx = ((py >> 3) * SWSH_POKEBALL_DIM_TILES) + (px >> 3);
                    u32 byteIdx = (tileIdx * 32) + ((py & 7) * 4) + ((px & 7) >> 1);
                    if (px & 1)
                        tiles[byteIdx] |= (color & 0xF) << 4;
                    else
                        tiles[byteIdx] |= (color & 0xF);
                }
            }
        }
        LoadBgTiles(1, tiles, SWSH_POKEBALL_DIM_TILES * SWSH_POKEBALL_DIM_TILES * 32, SWSH_POKEBALL_TILE_START);
        Free(tiles);

        for (ty = 0; ty < SWSH_POKEBALL_DIM_TILES; ty++)
        {
            for (tx = 0; tx < SWSH_POKEBALL_DIM_TILES; tx++)
            {
                u16 tileId = SWSH_POKEBALL_TILE_START + (ty * SWSH_POKEBALL_DIM_TILES) + tx;
                tilemap[((2 + ty) * 32) + (18 + tx)] = (SWSH_POKEBALL_PAL_NUM << 12) | tileId;
            }
        }
    }
    ScheduleBgCopyTilemapToVram(1);
}

static void SwSh_InitRightPanelWindows(void)
{
    if (sPartyMenuInternal == NULL)
        return;

    if (sPartyMenuInternal->swshHeaderWindowId == WINDOW_NONE)
    {
        sPartyMenuInternal->swshHeaderWindowId = AddWindow(&sSwShHeaderWindowTemplate);
        FillWindowPixelBuffer(sPartyMenuInternal->swshHeaderWindowId, PIXEL_FILL(0));
        PutWindowTilemap(sPartyMenuInternal->swshHeaderWindowId);
    }
    if (sPartyMenuInternal->swshDetailsWindowId == WINDOW_NONE)
    {
        sPartyMenuInternal->swshDetailsWindowId = AddWindow(&sSwShDetailsWindowTemplate);
        FillWindowPixelBuffer(sPartyMenuInternal->swshDetailsWindowId, PIXEL_FILL(0));
        PutWindowTilemap(sPartyMenuInternal->swshDetailsWindowId);
    }
    ScheduleBgCopyTilemapToVram(0);
}

static void SwSh_DestroyPreviewSprite(void)
{
    if (sPartyMenuInternal != NULL && sPartyMenuInternal->swshPreviewSpriteId != SPRITE_NONE)
    {
        if (gSprites[sPartyMenuInternal->swshPreviewSpriteId].inUse)
            DestroySprite(&gSprites[sPartyMenuInternal->swshPreviewSpriteId]);
        FreeSpriteTilesByTag(TAG_SWSH_PREVIEW_PIC);
        FreeSpritePaletteByTag(TAG_SWSH_PREVIEW_PAL);
        sPartyMenuInternal->swshPreviewSpriteId = SPRITE_NONE;
    }
}

static void SwSh_UpdateSelectedInfoPanel(u8 slot)
{
    struct Pokemon *mon;
    u16 species;
    u16 heldItem;
    u8 nameBuf[POKEMON_NAME_LENGTH + 1];
    u8 lineBuf[32];
    u8 *ptr;

    if (sPartyMenuInternal == NULL || slot >= PARTY_SIZE)
        return;
    if (sPartyMenuInternal->swshHeaderWindowId == WINDOW_NONE || sPartyMenuInternal->swshDetailsWindowId == WINDOW_NONE)
        return;

    mon = &gPlayerParty[slot];
    species = GetMonData(mon, MON_DATA_SPECIES);
    if (species == SPECIES_NONE)
        return;

    // Cabecalho superior direito (Nome + Genero + Nivel)
    FillWindowPixelRect(sPartyMenuInternal->swshHeaderWindowId, 3, 0, 0, 104, 15);
    FillWindowPixelRect(sPartyMenuInternal->swshHeaderWindowId, 4, 0, 15, 104, 1);

    GetMonNickname(mon, nameBuf);
    AddTextPrinterParameterized3(sPartyMenuInternal->swshHeaderWindowId, FONT_SMALL, 3, 2, sSwShFontWhite, 0, nameBuf);

    if (!GetMonData(mon, MON_DATA_IS_EGG))
    {
        u8 gender = GetMonGender(mon);
        if (!((species == SPECIES_NIDORAN_M || species == SPECIES_NIDORAN_F) && StringCompare(nameBuf, gSpeciesNames[species]) == 0))
        {
            if (gender == MON_MALE)
                AddTextPrinterParameterized3(sPartyMenuInternal->swshHeaderWindowId, FONT_SMALL, 66, 2, sSwShFontMale, 0, gText_MaleSymbol);
            else if (gender == MON_FEMALE)
                AddTextPrinterParameterized3(sPartyMenuInternal->swshHeaderWindowId, FONT_SMALL, 66, 2, sSwShFontFemale, 0, gText_FemaleSymbol);
        }
        ConvertIntToDecimalStringN(gStringVar2, GetMonData(mon, MON_DATA_LEVEL), STR_CONV_MODE_LEFT_ALIGN, 3);
        StringCopy(lineBuf, gText_LevelSymbol);
        StringAppend(lineBuf, gStringVar2);
        AddTextPrinterParameterized3(sPartyMenuInternal->swshHeaderWindowId, FONT_SMALL, 75, 2, sSwShFontWhite, 0, lineBuf);
    }
    CopyWindowToVram(sPartyMenuInternal->swshHeaderWindowId, COPYWIN_GFX);

    // Painel de detalhes direito (HP + Item segurado)
    FillWindowPixelRect(sPartyMenuInternal->swshDetailsWindowId, 2, 0, 0, 104, 24);
    FillWindowPixelRect(sPartyMenuInternal->swshDetailsWindowId, 4, 0, 0, 104, 1);
    FillWindowPixelRect(sPartyMenuInternal->swshDetailsWindowId, 4, 0, 23, 104, 1);

    if (GetMonData(mon, MON_DATA_IS_EGG))
    {
        static const u8 sEggHpText[] = _("HP ---/---");
        static const u8 sEggItemText[] = _("Item: ---");
        AddTextPrinterParameterized3(sPartyMenuInternal->swshDetailsWindowId, FONT_SMALL, 4, 2, sSwShFontWhite, 0, sEggHpText);
        AddTextPrinterParameterized3(sPartyMenuInternal->swshDetailsWindowId, FONT_SMALL, 4, 12, sSwShFontWhite, 0, sEggItemText);
    }
    else
    {
        static const u8 sHpLabel[] = _("HP ");
        static const u8 sItemLabel[] = _("Item: ");
        static const u8 sNoItemLabel[] = _("---");

        StringCopy(lineBuf, sHpLabel);
        ptr = ConvertIntToDecimalStringN(gStringVar1, GetMonData(mon, MON_DATA_HP), STR_CONV_MODE_LEFT_ALIGN, 3);
        ptr[0] = CHAR_SLASH;
        ptr[1] = EOS;
        StringAppend(lineBuf, gStringVar1);
        ConvertIntToDecimalStringN(gStringVar2, GetMonData(mon, MON_DATA_MAX_HP), STR_CONV_MODE_LEFT_ALIGN, 3);
        StringAppend(lineBuf, gStringVar2);
        AddTextPrinterParameterized3(sPartyMenuInternal->swshDetailsWindowId, FONT_SMALL, 4, 2, sSwShFontWhite, 0, lineBuf);

        StringCopy(lineBuf, sItemLabel);
        heldItem = GetMonData(mon, MON_DATA_HELD_ITEM);
        if (heldItem != ITEM_NONE)
        {
            CopyItemName(heldItem, gStringVar1);
            StringAppend(lineBuf, gStringVar1);
        }
        else
        {
            StringAppend(lineBuf, sNoItemLabel);
        }
        AddTextPrinterParameterized3(sPartyMenuInternal->swshDetailsWindowId, FONT_SMALL, 4, 12, sSwShFontWhite, 0, lineBuf);
    }
    CopyWindowToVram(sPartyMenuInternal->swshDetailsWindowId, COPYWIN_GFX);
    ScheduleBgCopyTilemapToVram(0);
}

static void SwSh_UpdateSelectedPreview(u8 slot, bool8 forceReload)
{
    struct Pokemon *mon;
    u16 species;
    u32 personality;
    u8 *picBuffer;
    struct SpriteSheet sheet;
    const struct CompressedSpritePalette *pal;
    struct CompressedSpritePalette spritePal;

    if (sPartyMenuInternal == NULL || gPartyMenu.layout != PARTY_LAYOUT_SINGLE)
        return;
    if (slot >= PARTY_SIZE || GetMonData(&gPlayerParty[slot], MON_DATA_SPECIES) == SPECIES_NONE)
        return;

    if (!forceReload && sPartyMenuInternal->swshPreviewSlot == slot && sPartyMenuInternal->swshPreviewSpriteId != SPRITE_NONE)
    {
        SwSh_UpdateSelectedInfoPanel(slot);
        return;
    }

    SwSh_DestroyPreviewSprite();
    mon = &gPlayerParty[slot];
    species = GetMonData(mon, MON_DATA_SPECIES_OR_EGG);
    personality = GetMonData(mon, MON_DATA_PERSONALITY);

    picBuffer = AllocZeroed(SWSH_MON_PIC_BUF_SIZE);
    if (picBuffer != NULL)
    {
        HandleLoadSpecialPokePic(&gMonFrontPicTable[species], picBuffer, species, personality);
        sheet.data = picBuffer;
        sheet.size = SWSH_MON_PIC_SIZE;
        sheet.tag = TAG_SWSH_PREVIEW_PIC;
        LoadSpriteSheet(&sheet);
        Free(picBuffer);

        pal = GetMonSpritePalStruct(mon);
        spritePal.data = pal->data;
        spritePal.tag = TAG_SWSH_PREVIEW_PAL;
        LoadCompressedSpritePalette(&spritePal);

        sPartyMenuInternal->swshPreviewSpriteId = CreateSprite(&sSwShPreviewSpriteTemplate, 184, 52, 10);
        sPartyMenuInternal->swshPreviewSlot = slot;
    }
    SwSh_UpdateSelectedInfoPanel(slot);
}
/* SWSH_PARTY_MENU_DEFS_END */"""


# Formato: (label, func_scope_or_None, old_snippet, new_snippet, allowed_counts)
REPLACEMENTS = [
    (
        "Adicionar campos de preview SwSh em struct PartyMenuInternal",
        None,
        "    u16 palBuffer[BG_PLTT_SIZE / sizeof(u16)];\n    s16 data[16];\n};",
        "    u16 palBuffer[BG_PLTT_SIZE / sizeof(u16)];\n    s16 data[16];\n    /* SWSH_PARTY_MENU_INTERNAL_FIELDS */\n    u8 swshPreviewSpriteId;\n    u8 swshPreviewSlot;\n    u8 swshHeaderWindowId;\n    u8 swshDetailsWindowId;\n};",
        (1,),
    ),
    (
        "Inserir definicoes, templates e helpers Sword/Shield apos data/party_menu.h",
        None,
        '#include "data/pokemon/tutor_learnsets.h"\n#include "data/party_menu.h"',
        '#include "data/pokemon/tutor_learnsets.h"\n#include "data/party_menu.h"\n\n' + SWSH_DEFS_BLOCK,
        (1,),
    ),
    (
        "Inicializar campos SwSh em InitPartyMenu",
        None,
        "        sPartyMenuInternal->spriteIdConfirmPokeball = 0x7F;\n        sPartyMenuInternal->spriteIdCancelPokeball = 0x7F;",
        "        sPartyMenuInternal->spriteIdConfirmPokeball = 0x7F;\n        sPartyMenuInternal->spriteIdCancelPokeball = 0x7F;\n        /* SWSH_PARTY_MENU_INIT_FIELDS */\n        sPartyMenuInternal->swshPreviewSpriteId = SPRITE_NONE;\n        sPartyMenuInternal->swshPreviewSlot = 0xFF;\n        sPartyMenuInternal->swshHeaderWindowId = WINDOW_NONE;\n        sPartyMenuInternal->swshDetailsWindowId = WINDOW_NONE;",
        (1,),
    ),
    (
        "Preparar fundo BG1 com Pokebola em AllocPartyMenuBgGfx",
        None,
        "    case 7:\n        PartyPaletteBufferCopy(8);\n        sPartyMenuInternal->data[0]++;\n        break;\n    default:\n        return TRUE;",
        "    case 7:\n        PartyPaletteBufferCopy(8);\n        sPartyMenuInternal->data[0]++;\n        break;\n    case 8:\n        /* SWSH_PARTY_MENU_BG_HOOK */\n        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n            SwSh_SetupBg1Backdrop();\n        sPartyMenuInternal->data[0]++;\n        break;\n    default:\n        return TRUE;",
        (1,),
    ),
    (
        "Liberar sprite de preview em FreePartyPointers",
        None,
        "static void FreePartyPointers(void)\n{\n    if (sPartyMenuInternal)",
        "static void FreePartyPointers(void)\n{\n    /* SWSH_PARTY_MENU_FREE_HOOK */\n    SwSh_DestroyPreviewSprite();\n    if (sPartyMenuInternal)",
        (1,),
    ),
    (
        "Usar sSwShPartyBoxInfoRects e sSwShPartyMenuSpriteCoords em InitPartyMenuBoxes",
        None,
        """    for (i = 0; i < PARTY_SIZE; i++)
    {
        sPartyMenuBoxes[i].infoRects = &sPartyBoxInfoRects[PARTY_BOX_RIGHT_COLUMN];
        sPartyMenuBoxes[i].spriteCoords = sPartyMenuSpriteCoords[layout][i];
        sPartyMenuBoxes[i].windowId = i;
        sPartyMenuBoxes[i].monSpriteId = SPRITE_NONE;
        sPartyMenuBoxes[i].itemSpriteId = SPRITE_NONE;
        sPartyMenuBoxes[i].pokeballSpriteId = SPRITE_NONE;
        sPartyMenuBoxes[i].statusSpriteId = SPRITE_NONE;
    }
    // The first party mon goes in the left column
    sPartyMenuBoxes[0].infoRects = &sPartyBoxInfoRects[PARTY_BOX_LEFT_COLUMN];""",
        """    for (i = 0; i < PARTY_SIZE; i++)
    {
        /* SWSH_PARTY_MENU_BOXES_HOOK */
        if (layout == PARTY_LAYOUT_SINGLE)
        {
            sPartyMenuBoxes[i].infoRects = &sSwShPartyBoxInfoRects;
            sPartyMenuBoxes[i].spriteCoords = sSwShPartyMenuSpriteCoords[i];
        }
        else
        {
            sPartyMenuBoxes[i].infoRects = &sPartyBoxInfoRects[PARTY_BOX_RIGHT_COLUMN];
            sPartyMenuBoxes[i].spriteCoords = sPartyMenuSpriteCoords[layout][i];
        }
        sPartyMenuBoxes[i].windowId = i;
        sPartyMenuBoxes[i].monSpriteId = SPRITE_NONE;
        sPartyMenuBoxes[i].itemSpriteId = SPRITE_NONE;
        sPartyMenuBoxes[i].pokeballSpriteId = SPRITE_NONE;
        sPartyMenuBoxes[i].statusSpriteId = SPRITE_NONE;
    }
    // The first party mon goes in the left column
    if (layout != PARTY_LAYOUT_SINGLE)
        sPartyMenuBoxes[0].infoRects = &sPartyBoxInfoRects[PARTY_BOX_LEFT_COLUMN];""",
        (1,),
    ),
    (
        "Posicionar botoes e inicializar painel direito em CreateCancelConfirmPokeballSprites",
        None,
        """        if (sPartyMenuInternal->chooseHalf)
        {
            sPartyMenuInternal->spriteIdConfirmPokeball = CreateSmallPokeballButtonSprite(0xBF, 0x88);
            DrawCancelConfirmButtons();
            sPartyMenuInternal->spriteIdCancelPokeball = CreateSmallPokeballButtonSprite(0xBF, 0x98);
        }
        else
        {
            sPartyMenuInternal->spriteIdCancelPokeball = CreatePokeballButtonSprite(198, 148);
        }
        AnimatePartySlot(gPartyMenu.slotId, 1);""",
        """        /* SWSH_PARTY_MENU_CANCEL_SPR_HOOK */
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        {
            SwSh_InitRightPanelWindows();
            DrawCancelConfirmButtons();
            if (sPartyMenuInternal->chooseHalf)
            {
                sPartyMenuInternal->spriteIdConfirmPokeball = CreateSmallPokeballButtonSprite(136, 152);
                sPartyMenuInternal->spriteIdCancelPokeball = CreateSmallPokeballButtonSprite(192, 152);
            }
            else
            {
                sPartyMenuInternal->spriteIdCancelPokeball = CreatePokeballButtonSprite(198, 152);
            }
        }
        else if (sPartyMenuInternal->chooseHalf)
        {
            sPartyMenuInternal->spriteIdConfirmPokeball = CreateSmallPokeballButtonSprite(0xBF, 0x88);
            DrawCancelConfirmButtons();
            sPartyMenuInternal->spriteIdCancelPokeball = CreateSmallPokeballButtonSprite(0xBF, 0x98);
        }
        else
        {
            sPartyMenuInternal->spriteIdCancelPokeball = CreatePokeballButtonSprite(198, 148);
        }
        AnimatePartySlot(gPartyMenu.slotId, 1);""",
        (1,),
    ),
    (
        "Atualizar preview e paleta dos botoes SwSh em AnimatePartySlot",
        None,
        """    default:
        if (GetMonData(&gPlayerParty[slot], MON_DATA_SPECIES) != SPECIES_NONE)
        {
            LoadPartyBoxPalette(&sPartyMenuBoxes[slot], GetPartyBoxPaletteFlags(slot, animNum));
            AnimateSelectedPartyIcon(sPartyMenuBoxes[slot].monSpriteId, animNum);
            PartyMenuStartSpriteAnim(sPartyMenuBoxes[slot].pokeballSpriteId, animNum);
        }
        return;
    case PARTY_SIZE: // Confirm
        if (animNum == 0)
            SetBgTilemapPalette(1, 23, 16, 7, 2, 1);
        else
            SetBgTilemapPalette(1, 23, 16, 7, 2, 2);
        spriteId = sPartyMenuInternal->spriteIdConfirmPokeball;
        break;
    case PARTY_SIZE + 1: // Cancel
        // The position of the Cancel button changes if Confirm is present
        if (!sPartyMenuInternal->chooseHalf)
        {
            if (animNum == 0)
                SetBgTilemapPalette(1, 23, 17, 7, 2, 1);
            else
                SetBgTilemapPalette(1, 23, 17, 7, 2, 2);
        }
        else if (animNum == 0)
        {
            SetBgTilemapPalette(1, 23, 18, 7, 2, 1);
        }
        else
        {
            SetBgTilemapPalette(1, 23, 18, 7, 2, 2);
        }
        spriteId = sPartyMenuInternal->spriteIdCancelPokeball;
        break;""",
        """    default:
        if (GetMonData(&gPlayerParty[slot], MON_DATA_SPECIES) != SPECIES_NONE)
        {
            LoadPartyBoxPalette(&sPartyMenuBoxes[slot], GetPartyBoxPaletteFlags(slot, animNum));
            AnimateSelectedPartyIcon(sPartyMenuBoxes[slot].monSpriteId, animNum);
            PartyMenuStartSpriteAnim(sPartyMenuBoxes[slot].pokeballSpriteId, animNum);
            /* SWSH_PARTY_MENU_ANIMATE_HOOK */
            if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && animNum == 1)
                SwSh_UpdateSelectedPreview(slot, FALSE);
        }
        return;
    case PARTY_SIZE: // Confirm
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
            SetBgTilemapPalette(1, 16, 18, 7, 2, animNum == 0 ? 1 : 2);
        else if (animNum == 0)
            SetBgTilemapPalette(1, 23, 16, 7, 2, 1);
        else
            SetBgTilemapPalette(1, 23, 16, 7, 2, 2);
        spriteId = sPartyMenuInternal->spriteIdConfirmPokeball;
        break;
    case PARTY_SIZE + 1: // Cancel
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        {
            SetBgTilemapPalette(1, 23, 18, 7, 2, animNum == 0 ? 1 : 2);
        }
        else if (!sPartyMenuInternal->chooseHalf)
        {
            if (animNum == 0)
                SetBgTilemapPalette(1, 23, 17, 7, 2, 1);
            else
                SetBgTilemapPalette(1, 23, 17, 7, 2, 2);
        }
        else if (animNum == 0)
        {
            SetBgTilemapPalette(1, 23, 18, 7, 2, 1);
        }
        else
        {
            SetBgTilemapPalette(1, 23, 18, 7, 2, 2);
        }
        spriteId = sPartyMenuInternal->spriteIdCancelPokeball;
        break;""",
        (1,),
    ),
    (
        "Desenhar tilemaps de Confirm/Cancel na linha 18 em DrawCancelConfirmButtons",
        None,
        """static void DrawCancelConfirmButtons(void)
{
    CopyToBgTilemapBufferRect_ChangePalette(1, sConfirmButton_Tilemap, 23, 16, 7, 2, 17);
    CopyToBgTilemapBufferRect_ChangePalette(1, sCancelButton_Tilemap, 23, 18, 7, 2, 17);
    ScheduleBgCopyTilemapToVram(1);
}""",
        """static void DrawCancelConfirmButtons(void)
{
    /* SWSH_PARTY_MENU_DRAW_BTN_HOOK */
    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
    {
        if (sPartyMenuInternal->chooseHalf)
            CopyToBgTilemapBufferRect_ChangePalette(1, sConfirmButton_Tilemap, 16, 18, 7, 2, 1);
        CopyToBgTilemapBufferRect_ChangePalette(1, sCancelButton_Tilemap, 23, 18, 7, 2, 1);
    }
    else
    {
        CopyToBgTilemapBufferRect_ChangePalette(1, sConfirmButton_Tilemap, 23, 16, 7, 2, 17);
        CopyToBgTilemapBufferRect_ChangePalette(1, sCancelButton_Tilemap, 23, 18, 7, 2, 17);
    }
    ScheduleBgCopyTilemapToVram(1);
}""",
        (1,),
    ),
    (
        "Adaptar navegacao esquerda/direita para lista vertical unica em UpdatePartySelectionSingleLayout",
        None,
        """    case MENU_DIR_RIGHT:
        if (gPlayerPartyCount != 1 && *slotPtr == 0)
        {
            if (sPartyMenuInternal->lastSelectedSlot == 0)
                *slotPtr = 1;
            else
                *slotPtr = sPartyMenuInternal->lastSelectedSlot;
        }
        break;
    case MENU_DIR_LEFT:
        if (*slotPtr != 0 && *slotPtr != PARTY_SIZE && *slotPtr != PARTY_SIZE + 1)
        {
            sPartyMenuInternal->lastSelectedSlot = *slotPtr;
            *slotPtr = 0;
        }
        break;""",
        """    case MENU_DIR_RIGHT:
        /* SWSH_PARTY_MENU_NAV_HOOK */
        if (*slotPtr < PARTY_SIZE)
        {
            sPartyMenuInternal->lastSelectedSlot = *slotPtr;
            *slotPtr = sPartyMenuInternal->chooseHalf ? PARTY_SIZE : (PARTY_SIZE + 1);
        }
        else if (sPartyMenuInternal->chooseHalf && *slotPtr == PARTY_SIZE)
        {
            *slotPtr = PARTY_SIZE + 1;
        }
        break;
    case MENU_DIR_LEFT:
        if (*slotPtr == PARTY_SIZE + 1 && sPartyMenuInternal->chooseHalf)
        {
            *slotPtr = PARTY_SIZE;
        }
        else if (*slotPtr >= PARTY_SIZE)
        {
            *slotPtr = (sPartyMenuInternal->lastSelectedSlot < gPlayerPartyCount) ? sPartyMenuInternal->lastSelectedSlot : 0;
        }
        break;""",
        (1,),
    ),
    (
        "Inicializar janelas SwSh em InitPartyMenuWindows",
        "InitPartyMenuWindows",
        """    case PARTY_LAYOUT_SINGLE:
        InitWindows(sSinglePartyMenuWindowTemplate);
        break;""",
        """    case PARTY_LAYOUT_SINGLE:
        /* SWSH_PARTY_MENU_WINDOWS_HOOK */
        InitWindows(sSwShSinglePartyMenuWindowTemplate);
        break;""",
        (1,),
    ),
    (
        "Carregar paletas 11 e 12 em InitPartyMenuWindows",
        "InitPartyMenuWindows",
        "    LoadPalette(gStandardMenuPalette, BG_PLTT_ID(15), PLTT_SIZE_4BPP);\n}",
        "    LoadPalette(gStandardMenuPalette, BG_PLTT_ID(15), PLTT_SIZE_4BPP);\n    if (layout == PARTY_LAYOUT_SINGLE)\n    {\n        LoadPalette(sSwShPokeballBgPalette, BG_PLTT_ID(SWSH_POKEBALL_PAL_NUM), PLTT_SIZE_4BPP);\n        LoadPalette(sSwShUiPalette, BG_PLTT_ID(SWSH_UI_PAL_NUM), PLTT_SIZE_4BPP);\n    }\n}",
        (1,),
    ),
    (
        "Usar templates SwSh para Confirm/Cancel em CreateCancelConfirmWindows",
        None,
        """        if (chooseHalf == TRUE)
        {
            confirmWindowId = AddWindow(&sConfirmButtonWindowTemplate);
            FillWindowPixelBuffer(confirmWindowId, PIXEL_FILL(0));
            mainOffset = GetStringCenterAlignXOffset(FONT_SMALL, gMenuText_Confirm, 48);
            AddTextPrinterParameterized4(confirmWindowId, FONT_SMALL, mainOffset, 1, 0, 0, sFontColorTable[0], TEXT_SKIP_DRAW, gMenuText_Confirm);
            PutWindowTilemap(confirmWindowId);
            CopyWindowToVram(confirmWindowId, COPYWIN_GFX);
            cancelWindowId = AddWindow(&sMultiCancelButtonWindowTemplate);
            offset = 0;
        }
        else
        {
            cancelWindowId = AddWindow(&sCancelButtonWindowTemplate);
            offset = 3;
        }""",
        """        /* SWSH_PARTY_MENU_BTN_WIN_HOOK */
        if (chooseHalf == TRUE)
        {
            confirmWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sSwShConfirmButtonWindowTemplate : &sConfirmButtonWindowTemplate);
            FillWindowPixelBuffer(confirmWindowId, PIXEL_FILL(0));
            mainOffset = GetStringCenterAlignXOffset(FONT_SMALL, gMenuText_Confirm, 48);
            AddTextPrinterParameterized4(confirmWindowId, FONT_SMALL, mainOffset, 1, 0, 0, sFontColorTable[0], TEXT_SKIP_DRAW, gMenuText_Confirm);
            PutWindowTilemap(confirmWindowId);
            CopyWindowToVram(confirmWindowId, COPYWIN_GFX);
            cancelWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sSwShMultiCancelButtonWindowTemplate : &sMultiCancelButtonWindowTemplate);
            offset = 0;
        }
        else
        {
            cancelWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sSwShCancelButtonWindowTemplate : &sCancelButtonWindowTemplate);
            offset = 3;
        }""",
        (1,),
    ),
    (
        "Desenhar slot vazio 14x3 no modo SwSh em DrawEmptySlot",
        None,
        """static void DrawEmptySlot(u8 windowId)
{
    BlitBitmapToPartyWindow(windowId, sSlotTilemap_WideEmpty, 18, 0, 0, 18, 3);
}""",
        """static void DrawEmptySlot(u8 windowId)
{
    /* SWSH_PARTY_MENU_EMPTY_SLOT_HOOK */
    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        SwSh_DrawEmptySlot(windowId);
    else
        BlitBitmapToPartyWindow(windowId, sSlotTilemap_WideEmpty, 18, 0, 0, 18, 3);
}""",
        (1,),
    ),
    (
        "Ajustar janela padrao de prompt inferior direito em DisplayPartyMenuStdMessage",
        None,
        """        default:
            *windowPtr = AddWindow(&sDefaultPartyMsgWindowTemplate);
            break;
        }

        if (stringId == PARTY_MSG_CHOOSE_MON)
        {
            if (sPartyMenuInternal->chooseHalf)
                stringId = PARTY_MSG_CHOOSE_MON_AND_CONFIRM;
            else if (!ShouldUseChooseMonText())
                stringId = PARTY_MSG_CHOOSE_MON_OR_CANCEL;
        }
        DrawStdFrameWithCustomTileAndPalette(*windowPtr, FALSE, 0x4F, 13);
        StringExpandPlaceholders(gStringVar4, sActionStringTable[stringId]);
        AddTextPrinterParameterized(*windowPtr, FONT_NORMAL, gStringVar4, 0, 1, 0, 0);""",
        """        default:
            /* SWSH_PARTY_MENU_STDMSG_HOOK */
            if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
                *windowPtr = AddWindow(&sSwShDefaultPartyMsgWindowTemplate);
            else
                *windowPtr = AddWindow(&sDefaultPartyMsgWindowTemplate);
            break;
        }

        if (stringId == PARTY_MSG_CHOOSE_MON)
        {
            if (sPartyMenuInternal->chooseHalf)
                stringId = PARTY_MSG_CHOOSE_MON_AND_CONFIRM;
            else if (!ShouldUseChooseMonText())
                stringId = PARTY_MSG_CHOOSE_MON_OR_CANCEL;
        }
        DrawStdFrameWithCustomTileAndPalette(*windowPtr, FALSE, 0x4F, 13);
        StringExpandPlaceholders(gStringVar4, sActionStringTable[stringId]);
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && GetWindowAttribute(*windowPtr, WINDOW_TILEMAP_LEFT) == 16)
            AddTextPrinterParameterized(*windowPtr, FONT_SMALL, gStringVar4, 0, 1, 0, 0);
        else
            AddTextPrinterParameterized(*windowPtr, FONT_NORMAL, gStringVar4, 0, 1, 0, 0);""",
        (1,),
    ),
    (
        "Configurar direcao de slide para esquerda nos cartoes SwSh em SwitchSelectedMons",
        None,
        """        if (tSlot1Width == 10)
            tSlot1SlideDir = -1;
        else
            tSlot1SlideDir = 1;
        windowIds[1] = sPartyMenuBoxes[gPartyMenu.slotId2].windowId;
        tSlot2Left = GetWindowAttribute(windowIds[1], WINDOW_TILEMAP_LEFT);
        tSlot2Top = GetWindowAttribute(windowIds[1], WINDOW_TILEMAP_TOP);
        tSlot2Width = GetWindowAttribute(windowIds[1], WINDOW_WIDTH);
        tSlot2Height = GetWindowAttribute(windowIds[1], WINDOW_HEIGHT);
        tSlot2Offset = 0;
        if (tSlot2Width == 10)
            tSlot2SlideDir = -1;
        else
            tSlot2SlideDir = 1;""",
        """        /* SWSH_PARTY_MENU_SWITCH_DIR_HOOK */
        if (tSlot1Width == 10 || gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
            tSlot1SlideDir = -1;
        else
            tSlot1SlideDir = 1;
        windowIds[1] = sPartyMenuBoxes[gPartyMenu.slotId2].windowId;
        tSlot2Left = GetWindowAttribute(windowIds[1], WINDOW_TILEMAP_LEFT);
        tSlot2Top = GetWindowAttribute(windowIds[1], WINDOW_TILEMAP_TOP);
        tSlot2Width = GetWindowAttribute(windowIds[1], WINDOW_WIDTH);
        tSlot2Height = GetWindowAttribute(windowIds[1], WINDOW_HEIGHT);
        tSlot2Offset = 0;
        if (tSlot2Width == 10 || gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
            tSlot2SlideDir = -1;
        else
            tSlot2SlideDir = 1;""",
        (1,),
    ),
    (
        "Corrigir deteccao de saida de tela no slide da coluna esquerda em Task_SlideSelectedSlotsOffscreen",
        None,
        """    slidingSlotPositions[0] = tSlot1Left + tSlot1Offset;
    slidingSlotPositions[1] = tSlot2Left + tSlot2Offset;

    // Both slots have slid offscreen
    if (slidingSlotPositions[0] > 33 && slidingSlotPositions[1] > 33)""",
        """    slidingSlotPositions[0] = tSlot1Left + tSlot1Offset;
    slidingSlotPositions[1] = tSlot2Left + tSlot2Offset;

    // Both slots have slid offscreen
    /* SWSH_PARTY_MENU_SLIDE_OFF_HOOK */
    if ((gPartyMenu.layout == PARTY_LAYOUT_SINGLE
         && (s16)(tSlot1Left + tSlot1Offset + tSlot1Width) <= 0
         && (s16)(tSlot2Left + tSlot2Offset + tSlot2Width) <= 0)
        || (gPartyMenu.layout != PARTY_LAYOUT_SINGLE
         && slidingSlotPositions[0] > 33 && slidingSlotPositions[1] > 33))""",
        (1,),
    ),
    (
        "Forcar recarga do sprite grande apos trocar Pokemon em SwitchPartyMon",
        None,
        """    else if (gPartyMenu.slotId2 == VarGet(VAR_SURF_MON_SLOT))
    {
        VarSet(VAR_SURF_MON_SLOT, gPartyMenu.slotId);
    }
}""",
        """    else if (gPartyMenu.slotId2 == VarGet(VAR_SURF_MON_SLOT))
    {
        VarSet(VAR_SURF_MON_SLOT, gPartyMenu.slotId);
    }
    /* SWSH_PARTY_MENU_SWITCH_POST_HOOK */
    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        SwSh_UpdateSelectedPreview(gPartyMenu.slotId2, TRUE);
}""",
        (1,),
    ),
    (
        "Atualizar HP no painel direito durante Task_PartyMenuModifyHP",
        "Task_PartyMenuModifyHP",
        "    DisplayPartyPokemonHPCheck(&gPlayerParty[tPartyId], &sPartyMenuBoxes[tPartyId], 1);\n    DisplayPartyPokemonHPBarCheck(&gPlayerParty[tPartyId], &sPartyMenuBoxes[tPartyId]);",
        "    DisplayPartyPokemonHPCheck(&gPlayerParty[tPartyId], &sPartyMenuBoxes[tPartyId], 1);\n    DisplayPartyPokemonHPBarCheck(&gPlayerParty[tPartyId], &sPartyMenuBoxes[tPartyId]);\n    /* SWSH_PARTY_MENU_HP_UPD_HOOK */\n    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && sPartyMenuInternal != NULL && sPartyMenuInternal->swshPreviewSlot == tPartyId)\n        SwSh_UpdateSelectedInfoPanel(tPartyId);",
        (1, 2),
    ),
    (
        "Atualizar painel direito apos Rare Candy em UpdateMonDisplayInfoAfterRareCandy",
        "UpdateMonDisplayInfoAfterRareCandy",
        "    AnimatePartySlot(slot, 1);\n    ScheduleBgCopyTilemapToVram(0);",
        "    AnimatePartySlot(slot, 1);\n    /* SWSH_PARTY_MENU_RARE_CANDY_HOOK */\n    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n        SwSh_UpdateSelectedInfoPanel(slot);\n    ScheduleBgCopyTilemapToVram(0);",
        (1,),
    ),
    (
        "Atualizar item segurado no painel direito em Task_UpdateHeldItemSprite",
        "Task_UpdateHeldItemSprite",
        "        UpdatePartyMonHeldItemSprite(mon, &sPartyMenuBoxes[gPartyMenu.slotId]);",
        "        UpdatePartyMonHeldItemSprite(mon, &sPartyMenuBoxes[gPartyMenu.slotId]);\n        /* SWSH_PARTY_MENU_HELD_UPD_HOOK */\n        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n            SwSh_UpdateSelectedInfoPanel(gPartyMenu.slotId);",
        (1, 2),
    ),
    (
        "Atualizar painel direito apos cura de status/HP em ItemUseCB_Medicine",
        "ItemUseCB_Medicine",
        "        if (gSprites[sPartyMenuBoxes[gPartyMenu.slotId].statusSpriteId].invisible)\n            DisplayPartyPokemonLevelCheck(mon, &sPartyMenuBoxes[gPartyMenu.slotId], 1);",
        "        if (gSprites[sPartyMenuBoxes[gPartyMenu.slotId].statusSpriteId].invisible)\n            DisplayPartyPokemonLevelCheck(mon, &sPartyMenuBoxes[gPartyMenu.slotId], 1);\n        /* SWSH_PARTY_MENU_MED_UPD_HOOK */\n        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n            SwSh_UpdateSelectedInfoPanel(gPartyMenu.slotId);",
        (1, 2),
    ),
]


def resolve_party_menu_path(repo_dir: Path) -> Path:
    candidates = [
        repo_dir / "src" / "party_menu.c",
        repo_dir / "src-party_menu.c",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        f"Nao foi possivel encontrar src/party_menu.c (nem src-party_menu.c) em: {repo_dir}"
    )


def count_present_markers(text: str) -> int:
    return sum(1 for m in MARKER_ALL if m in text)


def find_match_lines(text: str, snippet: str, base_offset: int = 0) -> list[int]:
    lines: list[int] = []
    start = 0
    while True:
        idx = text.find(snippet, start)
        if idx == -1:
            break
        lines.append(base_offset + text[:idx].count("\n") + 1)
        start = idx + len(snippet)
    return lines


def find_function_span(text: str, func_name: str) -> tuple[int, int]:
    pattern = re.compile(
        rf"^(?:static\s+)?(?:void|u8|u16|u32|s8|s16|s32|bool8|bool32)\s+\b{re.escape(func_name)}\s*\([^;{{}}]*\)\s*\n\{{",
        re.MULTILINE,
    )
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError(
            f"Nao foi possivel localizar definicao unica da funcao '{func_name}' (encontrou {len(matches)})."
        )

    start = matches[0].start()
    brace_pos = matches[0].end() - 1
    depth = 0
    i = brace_pos
    n = len(text)
    in_line_comment = False
    in_block_comment = False
    in_string = False
    in_char = False

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
        elif in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 1
        elif in_string:
            if ch == "\\":
                i += 1
            elif ch == '"':
                in_string = False
        elif in_char:
            if ch == "\\":
                i += 1
            elif ch == "'":
                in_char = False
        else:
            if ch == "/" and nxt == "/":
                in_line_comment = True
                i += 1
            elif ch == "/" and nxt == "*":
                in_block_comment = True
                i += 1
            elif ch == '"':
                in_string = True
            elif ch == "'":
                in_char = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return start, i + 1
        i += 1

    raise ValueError(f"Chave de fechamento nao encontrada para a funcao '{func_name}'.")


def apply_patches(original: str) -> tuple[str, list[str]]:
    updated = original
    applied_labels: list[str] = []

    for label, func_scope, old_snippet, new_snippet, allowed_counts in REPLACEMENTS:
        if func_scope is None:
            occurrences = updated.count(old_snippet)
            if occurrences not in allowed_counts:
                lines = find_match_lines(updated, old_snippet)
                raise ValueError(
                    f"Ancora invalida para '{label}': esperava {allowed_counts}, "
                    f"encontrou {occurrences} (linhas: {lines})."
                )
            updated = updated.replace(old_snippet, new_snippet)
        else:
            span_start, span_end = find_function_span(updated, func_scope)
            func_body = updated[span_start:span_end]
            occurrences = func_body.count(old_snippet)
            if occurrences not in allowed_counts:
                base_line = updated[:span_start].count("\n")
                lines = find_match_lines(func_body, old_snippet, base_offset=base_line)
                raise ValueError(
                    f"Ancora invalida para '{label}' dentro de '{func_scope}': "
                    f"esperava {allowed_counts}, encontrou {occurrences} (linhas: {lines})."
                )
            patched_body = func_body.replace(old_snippet, new_snippet)
            updated = updated[:span_start] + patched_body + updated[span_end:]

        applied_labels.append(label)

    return updated, applied_labels


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica o Grupo estilo Sword/Shield em src/party_menu.c."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula todas as alteracoes e mostra o diff sem modificar arquivos.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.",
    )
    args = parser.parse_args()

    try:
        target_path = resolve_party_menu_path(args.repo.resolve())
    except FileNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    original_text = target_path.read_text(encoding="utf-8")
    marker_count = count_present_markers(original_text)

    if marker_count == len(MARKER_ALL):
        print(f"[SKIP] {target_path} ja possui todas as {len(MARKER_ALL)} marcacoes SwSh aplicadas. Nenhuma duplicacao feita.")
        return 0
    if marker_count > 0:
        print(
            f"[ERRO] Estado parcial detectado em {target_path} ({marker_count}/{len(MARKER_ALL)} marcacoes). "
            "Restaure o arquivo limpo antes de reaplicar.",
            file=sys.stderr,
        )
        return 1

    if args.check:
        print(f"[PENDENTE] {target_path} ainda nao possui o patch Sword/Shield.")
        return 2

    try:
        patched_text, applied_labels = apply_patches(original_text)
    except ValueError as exc:
        print(f"[ERRO] Falha ao validar ancoras: {exc}", file=sys.stderr)
        return 1

    diff_lines = list(
        difflib.unified_diff(
            original_text.splitlines(keepends=True),
            patched_text.splitlines(keepends=True),
            fromfile=f"a/{target_path.name}",
            tofile=f"b/{target_path.name}",
            n=2,
        )
    )

    print(f"Arquivo alvo: {target_path}")
    print(f"Blocos aplicados ({len(applied_labels)}):")
    for idx, label in enumerate(applied_labels, 1):
        print(f"  {idx:02d}. {label}")

    if args.dry_run:
        print("\n[DRY-RUN] Nenhuma alteracao foi gravada em disco. Preview do diff:")
        sys.stdout.writelines(diff_lines)
        return 0

    target_path.write_text(patched_text, encoding="utf-8")
    print(f"\n[OK] Patch gravado com sucesso em {target_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())