#!/usr/bin/env python3
"""
Aplica o Menu de Configuracoes estilo Pokemon Journey (3 abas L/R + 13 opcoes QoL)
em include/option_menu.h e src/option_menu.c do projeto Pokemon Emerald: Generations.

Uso:
  python3 apply_journey_option_menu.py --repo /caminho/do/repo --dry-run
  python3 apply_journey_option_menu.py --repo /caminho/do/repo
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

MARKER = "JOURNEY_OPTION_MENU_V1"

NEW_OPTION_MENU_H = r"""#ifndef GUARD_OPTION_MENU_H
#define GUARD_OPTION_MENU_H

/* JOURNEY_OPTION_MENU_V1 */

enum
{
    OPT_TAB_GENERAL,
    OPT_TAB_FIELD,
    OPT_TAB_BATTLE,
    OPT_TAB_COUNT
};

enum
{
    OPT_ID_TEXT_SPEED,
    OPT_ID_INSTANT_TEXT,
    OPT_ID_SOUND,
    OPT_ID_AUTO_SAVE,
    OPT_ID_TIME_SPEED,
    OPT_ID_AUTO_RUN,
    OPT_ID_RUN_SHORTCUT,
    OPT_ID_REQUIRE_BADGES,
    OPT_ID_OVERWORLD_POISON,
    OPT_ID_BATTLE_STYLE,
    OPT_ID_EXP_SHARE,
    OPT_ID_SHINY_ODDS,
    OPT_ID_CATCH_COMBO,
    OPT_ID_COUNT
};

enum
{
    OPT_SHINY_1_4096,
    OPT_SHINY_1_2048,
    OPT_SHINY_1_1024,
    OPT_SHINY_COUNT
};

enum
{
    OPT_TIME_NORMAL,
    OPT_TIME_X2,
    OPT_TIME_X4,
    OPT_TIME_X12,
    OPT_TIME_COUNT
};

void CB2_InitOptionMenu(void);

u8 OptionMenu_GetOptionValue(u8 optionId);
bool8 OptionMenu_IsAutoRunEnabled(void);
bool8 OptionMenu_IsInstantTextEnabled(void);
bool8 OptionMenu_IsExpShareEnabled(void);
bool8 OptionMenu_IsAutoSaveEnabled(void);
bool8 OptionMenu_IsRunShortcutEnabled(void);
u8 OptionMenu_GetShinyOddsMode(void);
bool8 OptionMenu_IsCatchComboEnabled(void);
u8 OptionMenu_GetTimeSpeedMode(void);
bool8 OptionMenu_IsBadgeRequiredForProgress(void);
bool8 OptionMenu_IsOverworldPoisonEnabled(void);

#endif // GUARD_OPTION_MENU_H
"""

NEW_OPTION_MENU_C = r"""/* JOURNEY_OPTION_MENU_V1 */
#include "global.h"
#include "option_menu.h"
#include "bg.h"
#include "gpu_regs.h"
#include "international_string_util.h"
#include "main.h"
#include "menu.h"
#include "palette.h"
#include "scanline_effect.h"
#include "sound.h"
#include "sprite.h"
#include "strings.h"
#include "task.h"
#include "text.h"
#include "text_window.h"
#include "window.h"
#include "gba/m4a_internal.h"
#include "constants/rgb.h"
#include "constants/songs.h"
#include "event_data.h"

#define tMenuSelection data[0]
#define tActiveTab     data[1]
#define tOptBase       2

enum
{
    WIN_TABS,
    WIN_OPTIONS,
    WIN_HELP,
    WIN_COUNT
};

enum
{
    OPT_BOOL_ON = 0,
    OPT_BOOL_OFF = 1,
};

struct OptionDef
{
    u8 id;
    u8 numChoices;
    const u8 *name;
    const u8 *const *choices;
    const u8 *helpLine1;
    const u8 *helpLine2;
};

struct OptionTabDef
{
    const u8 *title;
    u16 accentColor;
    u16 rowHighlightColor;
    u8 optionCount;
    const struct OptionDef *options;
};

struct JourneyExtraOptions
{
    bool8 initialized;
    u8 values[OPT_ID_COUNT];
};

EWRAM_DATA static struct JourneyExtraOptions sExtraOptions = {0};
EWRAM_DATA static u16 sActiveUiPalette[16] = {0};

static void Task_OptionMenuFadeIn(u8 taskId);
static void Task_OptionMenuProcessInput(u8 taskId);
static void Task_OptionMenuSave(u8 taskId);
static void Task_OptionMenuFadeOut(u8 taskId);
static void Options_InitDefaultsIfNeeded(void);
static void Options_LoadToTask(u8 taskId);
static void Options_SaveFromTask(u8 taskId);
static void ApplyTabThemePalette(u8 tab);
static void DrawTabHeader(u8 activeTab);
static void DrawOptionsList(u8 taskId);
static void DrawHelpFooter(u8 activeTab, u8 selection);
static void DrawLeftArrow(u8 windowId, u8 x, u8 y, u8 color);
static void DrawRightArrow(u8 windowId, u8 x, u8 y, u8 color);
static void DrawTabPill(u8 windowId, s16 x, s16 y, s16 w, s16 h, u8 fillColor, u8 borderColor);

// Paleta BG1 (fundo externo escuro 240x160)
static const u16 sJourneyBgPalette[16] =
{
    RGB(3, 4, 7),
    RGB(4, 5, 9),
    RGB(6, 8, 13),
};

// Tile 0: transparente, Tile 1: solido cor 1, Tile 2: solido cor 2
static const u32 sJourneyBgTiles[24] =
{
    0x00000000, 0x00000000, 0x00000000, 0x00000000,
    0x00000000, 0x00000000, 0x00000000, 0x00000000,
    0x11111111, 0x11111111, 0x11111111, 0x11111111,
    0x11111111, 0x11111111, 0x11111111, 0x11111111,
    0x22222222, 0x22222222, 0x22222222, 0x22222222,
    0x22222222, 0x22222222, 0x22222222, 0x22222222,
};

// Paleta base BG0 para abas, cartoes, texto e rodape de ajuda
static const u16 sJourneyUiPaletteBase[16] =
{
    RGB(0, 0, 0),     // 0: transparente
    RGB(31, 31, 31),  // 1: branco puro
    RGB(4, 5, 8),     // 2: texto escuro
    RGB(12, 13, 17),  // 3: texto secundario
    RGB(30, 30, 31),  // 4: linha par
    RGB(28, 29, 30),  // 5: linha impar
    RGB(25, 28, 31),  // 6: linha selecionada (dinamico por aba)
    RGB(5, 13, 27),   // 7: faixa e destaque da aba (dinamico por aba)
    RGB(24, 25, 28),  // 8: aba inativa
    RGB(3, 4, 7),     // 9: fundo da linha de ajuda
    RGB(21, 22, 26),  // 10: divisoria sutil
    RGB(20, 22, 27),  // 11: borda dos botoes/abas
    RGB(23, 24, 26),  // 12: sombra clara
    RGB(2, 2, 4),     // 13: sombra escura
    RGB(31, 23, 6),   // 14: destaque dourado
    RGB(16, 18, 22),  // 15: cinza medio
};

static const u8 sColorDarkText[]    = {0, 2, 12};
static const u8 sColorMutedText[]   = {0, 3, 12};
static const u8 sColorWhiteText[]   = {0, 1, 13};
static const u8 sColorAccentText[]  = {0, 7, 12};
static const u8 sColorGoldText[]    = {0, 14, 13};

static const u8 sText_TabGeneral[]      = _("Geral");
static const u8 sText_TabField[]        = _("Campo");
static const u8 sText_TabBattle[]       = _("Batalha");
static const u8 sText_KeyL[]            = _("L");
static const u8 sText_KeyR[]            = _("R");
static const u8 sText_NextBtn[]         = _("Proximo");
static const u8 sText_FooterHints[]     = _("L/R: Aba   Setas: Alterar   B: Salvar");
static const u8 sText_HelpNext1[]       = _("Avanca para a proxima aba de");
static const u8 sText_HelpNext2[]       = _("configuracoes do menu.");
static const u8 sText_HelpFinish1[]     = _("Salva todas as configuracoes");
static const u8 sText_HelpFinish2[]     = _("e retorna para o jogo.");

// Nomes das 13 opcoes (pt-BR sem acento)
static const u8 sOptName_TextSpeed[]       = _("Velocidade do texto");
static const u8 sOptName_BattleStyle[]     = _("Estilo de batalha");
static const u8 sOptName_Sound[]           = _("Som");
static const u8 sOptName_AutoRun[]         = _("Corrida automatica");
static const u8 sOptName_InstantText[]     = _("Texto instantaneo");
static const u8 sOptName_ExpShare[]        = _("Compartilhar EXP");
static const u8 sOptName_AutoSave[]        = _("Salvamento automatico");
static const u8 sOptName_RunShortcut[]     = _("Atalho de corrida");
static const u8 sOptName_ShinyOdds[]       = _("Chance de shiny");
static const u8 sOptName_CatchCombo[]      = _("Combo de captura");
static const u8 sOptName_TimeSpeed[]       = _("Velocidade do tempo");
static const u8 sOptName_RequireBadges[]   = _("Exigir insignia para progredir");
static const u8 sOptName_OverworldPoison[] = _("Dano de veneno fora da batalha");

// Valores das opcoes
static const u8 sVal_Slow[]       = _("Lenta");
static const u8 sVal_Mid[]        = _("Media");
static const u8 sVal_Fast[]       = _("Rapida");
static const u8 sVal_Shift[]      = _("Trocar");
static const u8 sVal_Set[]        = _("Fixo");
static const u8 sVal_Mono[]       = _("Mono");
static const u8 sVal_Stereo[]     = _("Estereo");
static const u8 sVal_OnFem[]      = _("Ligada");
static const u8 sVal_OffFem[]     = _("Desligada");
static const u8 sVal_OnMasc[]     = _("Ligado");
static const u8 sVal_OffMasc[]    = _("Desligado");
static const u8 sVal_Shiny4096[]  = _("1/4096");
static const u8 sVal_Shiny2048[]  = _("1/2048");
static const u8 sVal_Shiny1024[]  = _("1/1024");
static const u8 sVal_TimeNormal[] = _("Normal");
static const u8 sVal_Time2x[]     = _("x2");
static const u8 sVal_Time4x[]     = _("x4");
static const u8 sVal_Time12x[]    = _("x12");

static const u8 *const sChoices_TextSpeed[]   = { sVal_Slow, sVal_Mid, sVal_Fast };
static const u8 *const sChoices_BattleStyle[] = { sVal_Shift, sVal_Set };
static const u8 *const sChoices_Sound[]       = { sVal_Mono, sVal_Stereo };
static const u8 *const sChoices_OnOffFem[]    = { sVal_OnFem, sVal_OffFem };
static const u8 *const sChoices_OnOffMasc[]   = { sVal_OnMasc, sVal_OffMasc };
static const u8 *const sChoices_ShinyOdds[]   = { sVal_Shiny4096, sVal_Shiny2048, sVal_Shiny1024 };
static const u8 *const sChoices_TimeSpeed[]   = { sVal_TimeNormal, sVal_Time2x, sVal_Time4x, sVal_Time12x };

// Textos da linha de ajuda (pt-BR sem acento)
static const u8 sHelp_TextSpeed1[]       = _("Controla a velocidade de exibicao");
static const u8 sHelp_TextSpeed2[]       = _("dos textos nas caixas de dialogo.");
static const u8 sHelp_InstantText1[]     = _("Mostra os dialogos inteiros de");
static const u8 sHelp_InstantText2[]     = _("uma vez, sem animacao por letra.");
static const u8 sHelp_Sound1[]           = _("Alterna a saida de audio entre");
static const u8 sHelp_Sound2[]           = _("canal Mono e Estereo.");
static const u8 sHelp_AutoSave1[]        = _("Salva seu progresso sozinho em");
static const u8 sHelp_AutoSave2[]        = _("momentos importantes da jornada.");
static const u8 sHelp_TimeSpeed1[]       = _("Define o ritmo de avanco do");
static const u8 sHelp_TimeSpeed2[]       = _("relogio interno do jogo.");

static const u8 sHelp_AutoRun1[]         = _("Corre automaticamente ao andar");
static const u8 sHelp_AutoRun2[]         = _("sem precisar segurar o botao B.");
static const u8 sHelp_RunShortcut1[]     = _("Permite ligar ou desligar a");
static const u8 sHelp_RunShortcut2[]     = _("corrida rapida com um atalho.");
static const u8 sHelp_RequireBadges1[]   = _("Mantem a exigencia de insignias");
static const u8 sHelp_RequireBadges2[]   = _("para liberar novas areas e HMs.");
static const u8 sHelp_Poison1[]          = _("Define se Pokemon envenenados");
static const u8 sHelp_Poison2[]          = _("perdem HP ao caminhar no mapa.");

static const u8 sHelp_BattleStyle1[]     = _("Trocar permite mudar ao vencer;");
static const u8 sHelp_BattleStyle2[]     = _("Fixo mantem o Pokemon atual.");
static const u8 sHelp_ExpShare1[]        = _("Divide a experiencia ganha com");
static const u8 sHelp_ExpShare2[]        = _("toda a equipe apos as batalhas.");
static const u8 sHelp_ShinyOdds1[]       = _("Ajusta a chance base de encontrar");
static const u8 sHelp_ShinyOdds2[]       = _("Pokemon brilhantes na natureza.");
static const u8 sHelp_CatchCombo1[]      = _("Aumenta a chance de captura ao");
static const u8 sHelp_CatchCombo2[]      = _("pegar a mesma especie seguida.");

static const struct OptionDef sTabGeneralOptions[] =
{
    { OPT_ID_TEXT_SPEED,   3, sOptName_TextSpeed,   sChoices_TextSpeed, sHelp_TextSpeed1,   sHelp_TextSpeed2 },
    { OPT_ID_INSTANT_TEXT, 2, sOptName_InstantText, sChoices_OnOffMasc, sHelp_InstantText1, sHelp_InstantText2 },
    { OPT_ID_SOUND,        2, sOptName_Sound,       sChoices_Sound,     sHelp_Sound1,       sHelp_Sound2 },
    { OPT_ID_AUTO_SAVE,    2, sOptName_AutoSave,    sChoices_OnOffMasc, sHelp_AutoSave1,    sHelp_AutoSave2 },
    { OPT_ID_TIME_SPEED,   4, sOptName_TimeSpeed,   sChoices_TimeSpeed, sHelp_TimeSpeed1,   sHelp_TimeSpeed2 },
};

static const struct OptionDef sTabFieldOptions[] =
{
    { OPT_ID_AUTO_RUN,         2, sOptName_AutoRun,         sChoices_OnOffFem,  sHelp_AutoRun1,       sHelp_AutoRun2 },
    { OPT_ID_RUN_SHORTCUT,     2, sOptName_RunShortcut,     sChoices_OnOffMasc, sHelp_RunShortcut1,   sHelp_RunShortcut2 },
    { OPT_ID_REQUIRE_BADGES,   2, sOptName_RequireBadges,   sChoices_OnOffMasc, sHelp_RequireBadges1, sHelp_RequireBadges2 },
    { OPT_ID_OVERWORLD_POISON, 2, sOptName_OverworldPoison, sChoices_OnOffMasc, sHelp_Poison1,        sHelp_Poison2 },
};

static const struct OptionDef sTabBattleOptions[] =
{
    { OPT_ID_BATTLE_STYLE, 2, sOptName_BattleStyle, sChoices_BattleStyle, sHelp_BattleStyle1, sHelp_BattleStyle2 },
    { OPT_ID_EXP_SHARE,    2, sOptName_ExpShare,    sChoices_OnOffMasc,   sHelp_ExpShare1,    sHelp_ExpShare2 },
    { OPT_ID_SHINY_ODDS,   3, sOptName_ShinyOdds,   sChoices_ShinyOdds,   sHelp_ShinyOdds1,   sHelp_ShinyOdds2 },
    { OPT_ID_CATCH_COMBO,  2, sOptName_CatchCombo,  sChoices_OnOffMasc,   sHelp_CatchCombo1,  sHelp_CatchCombo2 },
};

static const struct OptionTabDef sOptionTabs[OPT_TAB_COUNT] =
{
    [OPT_TAB_GENERAL] = {
        .title = sText_TabGeneral,
        .accentColor = RGB(5, 13, 27),
        .rowHighlightColor = RGB(24, 27, 31),
        .optionCount = ARRAY_COUNT(sTabGeneralOptions),
        .options = sTabGeneralOptions,
    },
    [OPT_TAB_FIELD] = {
        .title = sText_TabField,
        .accentColor = RGB(4, 18, 10),
        .rowHighlightColor = RGB(24, 30, 26),
        .optionCount = ARRAY_COUNT(sTabFieldOptions),
        .options = sTabFieldOptions,
    },
    [OPT_TAB_BATTLE] = {
        .title = sText_TabBattle,
        .accentColor = RGB(25, 6, 8),
        .rowHighlightColor = RGB(31, 25, 26),
        .optionCount = ARRAY_COUNT(sTabBattleOptions),
        .options = sTabBattleOptions,
    },
};

static const struct WindowTemplate sOptionMenuWinTemplates[] =
{
    [WIN_TABS] = {
        .bg = 0,
        .tilemapLeft = 1,
        .tilemapTop = 0,
        .width = 28,
        .height = 3,
        .paletteNum = 1,
        .baseBlock = 0x001,
    },
    [WIN_OPTIONS] = {
        .bg = 0,
        .tilemapLeft = 1,
        .tilemapTop = 3,
        .width = 28,
        .height = 12,
        .paletteNum = 1,
        .baseBlock = 0x055,
    },
    [WIN_HELP] = {
        .bg = 0,
        .tilemapLeft = 1,
        .tilemapTop = 15,
        .width = 28,
        .height = 5,
        .paletteNum = 1,
        .baseBlock = 0x1A5,
    },
    DUMMY_WIN_TEMPLATE
};

static const struct BgTemplate sOptionMenuBgTemplates[] =
{
    {
        .bg = 0,
        .charBaseIndex = 0,
        .mapBaseIndex = 31,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 0,
        .baseTile = 0
    },
    {
        .bg = 1,
        .charBaseIndex = 2,
        .mapBaseIndex = 30,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 1,
        .baseTile = 0
    }
};

static void Options_InitDefaultsIfNeeded(void)
{
    if (sExtraOptions.initialized)
        return;

    sExtraOptions.initialized = TRUE;
    sExtraOptions.values[OPT_ID_INSTANT_TEXT]     = OPT_BOOL_OFF;
    sExtraOptions.values[OPT_ID_AUTO_SAVE]        = OPT_BOOL_OFF;
    sExtraOptions.values[OPT_ID_TIME_SPEED]       = OPT_TIME_NORMAL;
    sExtraOptions.values[OPT_ID_AUTO_RUN]         = OPT_BOOL_OFF;
    sExtraOptions.values[OPT_ID_RUN_SHORTCUT]     = OPT_BOOL_OFF;
    sExtraOptions.values[OPT_ID_REQUIRE_BADGES]   = OPT_BOOL_ON;
    sExtraOptions.values[OPT_ID_OVERWORLD_POISON] = OPT_BOOL_ON;
    sExtraOptions.values[OPT_ID_EXP_SHARE]        = OPT_BOOL_OFF;
    sExtraOptions.values[OPT_ID_SHINY_ODDS]       = OPT_SHINY_1_4096;
    sExtraOptions.values[OPT_ID_CATCH_COMBO]      = OPT_BOOL_OFF;
}

static void Options_LoadToTask(u8 taskId)
{
    u8 i;

    Options_InitDefaultsIfNeeded();
    for (i = 0; i < OPT_ID_COUNT; i++)
        gTasks[taskId].data[tOptBase + i] = sExtraOptions.values[i];

    // Sincroniza as 3 opcoes nativas de SaveBlock2
    gTasks[taskId].data[tOptBase + OPT_ID_TEXT_SPEED] = gSaveBlock2Ptr->optionsTextSpeed;
    if (gTasks[taskId].data[tOptBase + OPT_ID_TEXT_SPEED] >= 3)
        gTasks[taskId].data[tOptBase + OPT_ID_TEXT_SPEED] = 1;

    gTasks[taskId].data[tOptBase + OPT_ID_BATTLE_STYLE] = gSaveBlock2Ptr->optionsBattleStyle & 1;
    gTasks[taskId].data[tOptBase + OPT_ID_SOUND]        = gSaveBlock2Ptr->optionsSound & 1;
}

static void Options_SaveFromTask(u8 taskId)
{
    u8 i;

    Options_InitDefaultsIfNeeded();
    for (i = 0; i < OPT_ID_COUNT; i++)
        sExtraOptions.values[i] = gTasks[taskId].data[tOptBase + i];

    gSaveBlock2Ptr->optionsTextSpeed   = gTasks[taskId].data[tOptBase + OPT_ID_TEXT_SPEED];
    gSaveBlock2Ptr->optionsBattleStyle = gTasks[taskId].data[tOptBase + OPT_ID_BATTLE_STYLE];
    gSaveBlock2Ptr->optionsSound       = gTasks[taskId].data[tOptBase + OPT_ID_SOUND];
    SetPokemonCryStereo(gSaveBlock2Ptr->optionsSound);
}

static void MainCB2(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}

static void VBlankCB(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

void CB2_InitOptionMenu(void)
{
    switch (gMain.state)
    {
    default:
    case 0:
        SetVBlankCallback(NULL);
        gMain.state++;
        break;
    case 1:
        DmaClearLarge16(3, (void *)(VRAM), VRAM_SIZE, 0x1000);
        DmaClear32(3, OAM, OAM_SIZE);
        DmaClear16(3, PLTT, PLTT_SIZE);
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        ResetBgsAndClearDma3BusyFlags(0);
        InitBgsFromTemplates(0, sOptionMenuBgTemplates, ARRAY_COUNT(sOptionMenuBgTemplates));
        ChangeBgX(0, 0, BG_COORD_SET);
        ChangeBgY(0, 0, BG_COORD_SET);
        ChangeBgX(1, 0, BG_COORD_SET);
        ChangeBgY(1, 0, BG_COORD_SET);
        InitWindows(sOptionMenuWinTemplates);
        DeactivateAllTextPrinters();
        SetGpuReg(REG_OFFSET_BLDCNT, 0);
        SetGpuReg(REG_OFFSET_BLDALPHA, 0);
        SetGpuReg(REG_OFFSET_BLDY, 0);
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);
        ShowBg(0);
        ShowBg(1);
        gMain.state++;
        break;
    case 2:
        ResetPaletteFade();
        ScanlineEffect_Stop();
        ResetTasks();
        ResetSpriteData();
        gMain.state++;
        break;
    case 3:
        LoadBgTiles(1, sJourneyBgTiles, sizeof(sJourneyBgTiles), 0);
        FillBgTilemapBufferRect(1, 1, 0, 0, 30, 20, 0);
        CopyBgTilemapBufferToVram(1);
        gMain.state++;
        break;
    case 4:
        LoadPalette(sJourneyBgPalette, BG_PLTT_ID(0), sizeof(sJourneyBgPalette));
        CpuCopy16(sJourneyUiPaletteBase, sActiveUiPalette, sizeof(sActiveUiPalette));
        LoadPalette(sActiveUiPalette, BG_PLTT_ID(1), PLTT_SIZE_4BPP);
        gMain.state++;
        break;
    case 5:
    {
        u8 taskId = CreateTask(Task_OptionMenuFadeIn, 0);

        gTasks[taskId].tActiveTab = OPT_TAB_GENERAL;
        gTasks[taskId].tMenuSelection = 0;
        Options_LoadToTask(taskId);

        PutWindowTilemap(WIN_TABS);
        PutWindowTilemap(WIN_OPTIONS);
        PutWindowTilemap(WIN_HELP);

        ApplyTabThemePalette(OPT_TAB_GENERAL);
        DrawTabHeader(OPT_TAB_GENERAL);
        DrawOptionsList(taskId);
        DrawHelpFooter(OPT_TAB_GENERAL, 0);

        CopyWindowToVram(WIN_TABS, COPYWIN_FULL);
        CopyWindowToVram(WIN_OPTIONS, COPYWIN_FULL);
        CopyWindowToVram(WIN_HELP, COPYWIN_FULL);
        gMain.state++;
        break;
    }
    case 6:
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetVBlankCallback(VBlankCB);
        SetMainCallback2(MainCB2);
        return;
    }
}

static void ApplyTabThemePalette(u8 tab)
{
    sActiveUiPalette[6] = sOptionTabs[tab].rowHighlightColor;
    sActiveUiPalette[7] = sOptionTabs[tab].accentColor;
    LoadPalette(sActiveUiPalette, BG_PLTT_ID(1), PLTT_SIZE_4BPP);
}

static void DrawLeftArrow(u8 windowId, u8 x, u8 y, u8 color)
{
    FillWindowPixelRect(windowId, color, x + 0, y + 3, 1, 1);
    FillWindowPixelRect(windowId, color, x + 1, y + 2, 1, 3);
    FillWindowPixelRect(windowId, color, x + 2, y + 1, 1, 5);
    FillWindowPixelRect(windowId, color, x + 3, y + 0, 1, 7);
}

static void DrawRightArrow(u8 windowId, u8 x, u8 y, u8 color)
{
    FillWindowPixelRect(windowId, color, x + 0, y + 0, 1, 7);
    FillWindowPixelRect(windowId, color, x + 1, y + 1, 1, 5);
    FillWindowPixelRect(windowId, color, x + 2, y + 2, 1, 3);
    FillWindowPixelRect(windowId, color, x + 3, y + 3, 1, 1);
}

static void DrawTabPill(u8 windowId, s16 x, s16 y, s16 w, s16 h, u8 fillColor, u8 borderColor)
{
    FillWindowPixelRect(windowId, fillColor,   x + 1,     y + 1,     w - 2, h - 1);
    FillWindowPixelRect(windowId, borderColor, x + 1,     y,         w - 2, 1);
    FillWindowPixelRect(windowId, borderColor, x,         y + 1,     1,     h - 1);
    FillWindowPixelRect(windowId, borderColor, x + w - 1, y + 1,     1,     h - 1);
}

static void DrawTabHeader(u8 activeTab)
{
    u8 i;
    static const s16 tabX[OPT_TAB_COUNT] = { 24, 83, 142 };
    const s16 tabWidth = 56;

    FillWindowPixelBuffer(WIN_TABS, PIXEL_FILL(9));

    // Indicador [L] a esquerda
    DrawTabPill(WIN_TABS, 4, 4, 16, 13, 8, 11);
    FillWindowPixelRect(WIN_TABS, 11, 5, 16, 14, 1);
    AddTextPrinterParameterized3(WIN_TABS, FONT_SMALL, 9, 4, sColorDarkText, TEXT_SKIP_DRAW, sText_KeyL);

    // 3 abas no centro
    for (i = 0; i < OPT_TAB_COUNT; i++)
    {
        bool8 isActive = (i == activeTab);
        u8 fillColor   = isActive ? 7 : 8;
        u8 borderColor = isActive ? 7 : 11;
        const u8 *textColor = isActive ? sColorWhiteText : sColorMutedText;
        s32 xOff = GetStringCenterAlignXOffset(FONT_SMALL, sOptionTabs[i].title, tabWidth);

        DrawTabPill(WIN_TABS, tabX[i], isActive ? 2 : 4, tabWidth, isActive ? 18 : 16, fillColor, borderColor);
        AddTextPrinterParameterized3(WIN_TABS, FONT_SMALL, tabX[i] + xOff, isActive ? 4 : 5, textColor, TEXT_SKIP_DRAW, sOptionTabs[i].title);
    }

    // Indicador [R] a direita
    DrawTabPill(WIN_TABS, 204, 4, 16, 13, 8, 11);
    FillWindowPixelRect(WIN_TABS, 11, 205, 16, 14, 1);
    AddTextPrinterParameterized3(WIN_TABS, FONT_SMALL, 209, 4, sColorDarkText, TEXT_SKIP_DRAW, sText_KeyR);

    // Faixa colorida da aba ativa em toda a largura
    FillWindowPixelRect(WIN_TABS, 7, 0, 20, 224, 4);
}

static void DrawOptionsList(u8 taskId)
{
    u8 i;
    u8 activeTab = gTasks[taskId].tActiveTab;
    u8 selection = gTasks[taskId].tMenuSelection;
    const struct OptionTabDef *tab = &sOptionTabs[activeTab];

    FillWindowPixelBuffer(WIN_OPTIONS, PIXEL_FILL(4));

    for (i = 0; i < tab->optionCount; i++)
    {
        const struct OptionDef *opt = &tab->options[i];
        u8 val = gTasks[taskId].data[tOptBase + opt->id];
        bool8 isSelected = (i == selection);
        u8 rowY = i * 16;
        u8 rowBg = isSelected ? 6 : ((i & 1) ? 5 : 4);
        const u8 *valStr = opt->choices[val];
        s32 valOffset = GetStringCenterAlignXOffset(FONT_SMALL, valStr, 54);
        u8 arrowColor = isSelected ? 7 : 15;

        FillWindowPixelRect(WIN_OPTIONS, rowBg, 0, rowY, 224, 15);
        FillWindowPixelRect(WIN_OPTIONS, 10, 0, rowY + 15, 224, 1);

        if (isSelected)
            FillWindowPixelRect(WIN_OPTIONS, 7, 0, rowY, 3, 15);

        AddTextPrinterParameterized3(WIN_OPTIONS, FONT_SMALL, 6, rowY + 2, sColorDarkText, TEXT_SKIP_DRAW, opt->name);

        // Valor a direita com setas
        DrawLeftArrow(WIN_OPTIONS, 150, rowY + 4, arrowColor);
        AddTextPrinterParameterized3(
            WIN_OPTIONS,
            FONT_SMALL,
            156 + valOffset,
            rowY + 2,
            isSelected ? sColorAccentText : sColorDarkText,
            TEXT_SKIP_DRAW,
            valStr
        );
        DrawRightArrow(WIN_OPTIONS, 212, rowY + 4, arrowColor);
    }

    // Limpa linhas nao usadas antes do botao Proximo
    if (tab->optionCount < 5)
        FillWindowPixelRect(WIN_OPTIONS, 4, 0, tab->optionCount * 16, 224, (5 - tab->optionCount) * 16);

    // Linha do botao "Proximo" sempre na 6a faixa (y = 80..95)
    {
        bool8 nextSelected = (selection == tab->optionCount);
        u8 btnY = 80;
        u8 btnFill = nextSelected ? 7 : 8;
        u8 btnBorder = nextSelected ? 7 : 11;
        const u8 *btnColor = nextSelected ? sColorWhiteText : sColorDarkText;
        s32 btnTextX = 148 + GetStringCenterAlignXOffset(FONT_SMALL, sText_NextBtn, 60);

        FillWindowPixelRect(WIN_OPTIONS, nextSelected ? 6 : 4, 0, btnY, 224, 16);
        if (nextSelected)
            FillWindowPixelRect(WIN_OPTIONS, 7, 0, btnY, 3, 16);

        FillWindowPixelRect(WIN_OPTIONS, btnFill, 148, btnY + 2, 68, 12);
        FillWindowPixelRect(WIN_OPTIONS, btnBorder, 148, btnY + 1, 68, 1);
        FillWindowPixelRect(WIN_OPTIONS, btnBorder, 148, btnY + 14, 68, 1);
        FillWindowPixelRect(WIN_OPTIONS, btnBorder, 147, btnY + 2, 1, 12);
        FillWindowPixelRect(WIN_OPTIONS, btnBorder, 216, btnY + 2, 1, 12);

        AddTextPrinterParameterized3(WIN_OPTIONS, FONT_SMALL, btnTextX, btnY + 2, btnColor, TEXT_SKIP_DRAW, sText_NextBtn);
        DrawRightArrow(WIN_OPTIONS, 208, btnY + 4, nextSelected ? 14 : 3);
    }
}

static void DrawHelpFooter(u8 activeTab, u8 selection)
{
    const struct OptionTabDef *tab = &sOptionTabs[activeTab];
    const u8 *line1;
    const u8 *line2;

    FillWindowPixelBuffer(WIN_HELP, PIXEL_FILL(9));
    FillWindowPixelRect(WIN_HELP, 7, 0, 0, 224, 2);

    if (selection < tab->optionCount)
    {
        line1 = tab->options[selection].helpLine1;
        line2 = tab->options[selection].helpLine2;
    }
    else if (activeTab < OPT_TAB_COUNT - 1)
    {
        line1 = sText_HelpNext1;
        line2 = sText_HelpNext2;
    }
    else
    {
        line1 = sText_HelpFinish1;
        line2 = sText_HelpFinish2;
    }

    AddTextPrinterParameterized3(WIN_HELP, FONT_SMALL, 6, 4,  sColorWhiteText, TEXT_SKIP_DRAW, line1);
    AddTextPrinterParameterized3(WIN_HELP, FONT_SMALL, 6, 15, sColorWhiteText, TEXT_SKIP_DRAW, line2);
    FillWindowPixelRect(WIN_HELP, 15, 4, 27, 216, 1);
    AddTextPrinterParameterized3(WIN_HELP, FONT_SMALL, 6, 28, sColorGoldText, TEXT_SKIP_DRAW, sText_FooterHints);
}

static void SwitchOptionTab(u8 taskId, s8 delta)
{
    s16 nextTab = (s16)gTasks[taskId].tActiveTab + delta;

    if (nextTab < 0)
        nextTab = OPT_TAB_COUNT - 1;
    else if (nextTab >= OPT_TAB_COUNT)
        nextTab = 0;

    gTasks[taskId].tActiveTab = (u8)nextTab;
    gTasks[taskId].tMenuSelection = 0;

    PlaySE(SE_SELECT);
    ApplyTabThemePalette((u8)nextTab);
    DrawTabHeader((u8)nextTab);
    DrawOptionsList(taskId);
    DrawHelpFooter((u8)nextTab, 0);

    CopyWindowToVram(WIN_TABS, COPYWIN_GFX);
    CopyWindowToVram(WIN_OPTIONS, COPYWIN_GFX);
    CopyWindowToVram(WIN_HELP, COPYWIN_GFX);
}

static void Task_OptionMenuFadeIn(u8 taskId)
{
    if (!gPaletteFade.active)
        gTasks[taskId].func = Task_OptionMenuProcessInput;
}

static void Task_OptionMenuProcessInput(u8 taskId)
{
    u8 activeTab = gTasks[taskId].tActiveTab;
    u8 selection = gTasks[taskId].tMenuSelection;
    const struct OptionTabDef *tab = &sOptionTabs[activeTab];
    u8 maxSelection = tab->optionCount; // indice do botao Proximo

    if (JOY_NEW(B_BUTTON))
    {
        PlaySE(SE_SELECT);
        gTasks[taskId].func = Task_OptionMenuSave;
        return;
    }

    if (JOY_NEW(L_BUTTON))
    {
        SwitchOptionTab(taskId, -1);
        return;
    }

    if (JOY_NEW(R_BUTTON))
    {
        SwitchOptionTab(taskId, 1);
        return;
    }

    if (JOY_NEW(DPAD_UP))
    {
        gTasks[taskId].tMenuSelection = (selection == 0) ? maxSelection : (selection - 1);
        PlaySE(SE_SELECT);
        DrawOptionsList(taskId);
        DrawHelpFooter(activeTab, gTasks[taskId].tMenuSelection);
        CopyWindowToVram(WIN_OPTIONS, COPYWIN_GFX);
        CopyWindowToVram(WIN_HELP, COPYWIN_GFX);
        return;
    }

    if (JOY_NEW(DPAD_DOWN))
    {
        gTasks[taskId].tMenuSelection = (selection >= maxSelection) ? 0 : (selection + 1);
        PlaySE(SE_SELECT);
        DrawOptionsList(taskId);
        DrawHelpFooter(activeTab, gTasks[taskId].tMenuSelection);
        CopyWindowToVram(WIN_OPTIONS, COPYWIN_GFX);
        CopyWindowToVram(WIN_HELP, COPYWIN_GFX);
        return;
    }

    if (selection == maxSelection)
    {
        if (JOY_NEW(A_BUTTON))
        {
            if (activeTab < OPT_TAB_COUNT - 1)
            {
                SwitchOptionTab(taskId, 1);
            }
            else
            {
                PlaySE(SE_SELECT);
                gTasks[taskId].func = Task_OptionMenuSave;
            }
        }
        return;
    }

    if (JOY_NEW(DPAD_RIGHT | A_BUTTON) || JOY_NEW(DPAD_LEFT))
    {
        const struct OptionDef *opt = &tab->options[selection];
        s16 currentVal = gTasks[taskId].data[tOptBase + opt->id];

        if (JOY_NEW(DPAD_LEFT))
            currentVal = (currentVal == 0) ? (opt->numChoices - 1) : (currentVal - 1);
        else
            currentVal = (currentVal + 1 >= opt->numChoices) ? 0 : (currentVal + 1);

        gTasks[taskId].data[tOptBase + opt->id] = currentVal;
        if (opt->id == OPT_ID_SOUND)
            SetPokemonCryStereo(currentVal);

        PlaySE(SE_SELECT);
        DrawOptionsList(taskId);
        CopyWindowToVram(WIN_OPTIONS, COPYWIN_GFX);
    }
}

static void Task_OptionMenuSave(u8 taskId)
{
    Options_SaveFromTask(taskId);
    BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
    gTasks[taskId].func = Task_OptionMenuFadeOut;
}

static void Task_OptionMenuFadeOut(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        DestroyTask(taskId);
        FreeAllWindowBuffers();
        SetMainCallback2(gMain.savedCallback);
    }
}

// Getters publicos para integracao com os demais modulos do jogo
u8 OptionMenu_GetOptionValue(u8 optionId)
{
    Options_InitDefaultsIfNeeded();
    if (optionId == OPT_ID_TEXT_SPEED)
        return gSaveBlock2Ptr->optionsTextSpeed;
    if (optionId == OPT_ID_BATTLE_STYLE)
        return gSaveBlock2Ptr->optionsBattleStyle & 1;
    if (optionId == OPT_ID_SOUND)
        return gSaveBlock2Ptr->optionsSound & 1;
    if (optionId < OPT_ID_COUNT)
        return sExtraOptions.values[optionId];
    return 0;
}

bool8 OptionMenu_IsAutoRunEnabled(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_AUTO_RUN) == OPT_BOOL_ON;
}

bool8 OptionMenu_IsInstantTextEnabled(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_INSTANT_TEXT) == OPT_BOOL_ON;
}

bool8 OptionMenu_IsExpShareEnabled(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_EXP_SHARE) == OPT_BOOL_ON;
}

bool8 OptionMenu_IsAutoSaveEnabled(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_AUTO_SAVE) == OPT_BOOL_ON;
}

bool8 OptionMenu_IsRunShortcutEnabled(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_RUN_SHORTCUT) == OPT_BOOL_ON;
}

u8 OptionMenu_GetShinyOddsMode(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_SHINY_ODDS);
}

bool8 OptionMenu_IsCatchComboEnabled(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_CATCH_COMBO) == OPT_BOOL_ON;
}

u8 OptionMenu_GetTimeSpeedMode(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_TIME_SPEED);
}

bool8 OptionMenu_IsBadgeRequiredForProgress(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_REQUIRE_BADGES) == OPT_BOOL_ON;
}

bool8 OptionMenu_IsOverworldPoisonEnabled(void)
{
    return OptionMenu_GetOptionValue(OPT_ID_OVERWORLD_POISON) == OPT_BOOL_ON;
}
"""


def resolve_targets(repo_dir: Path) -> tuple[Path, Path]:
    header_candidates = [
        repo_dir / "include" / "option_menu.h",
        repo_dir / "include-option_menu.h",
    ]
    source_candidates = [
        repo_dir / "src" / "option_menu.c",
        repo_dir / "src-option_menu.c",
    ]

    header_path = next((p for p in header_candidates if p.is_file()), None)
    source_path = next((p for p in source_candidates if p.is_file()), None)

    if header_path is None or source_path is None:
        raise FileNotFoundError(
            f"Nao foi possivel localizar option_menu.h / option_menu.c em: {repo_dir}"
        )
    return header_path, source_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica o Menu de Configuracoes estilo Pokemon Journey (13 opcoes)."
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
        help="Simula as alteracoes e mostra o diff completo sem gravar arquivos.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.",
    )
    args = parser.parse_args()

    try:
        header_path, source_path = resolve_targets(args.repo.resolve())
    except FileNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    header_orig = header_path.read_text(encoding="utf-8")
    source_orig = source_path.read_text(encoding="utf-8")

    header_applied = MARKER in header_orig
    source_applied = MARKER in source_orig

    if header_applied and source_applied:
        print(
            f"[SKIP] {header_path} e {source_path} ja possuem '{MARKER}' aplicado. "
            "Nenhuma duplicacao realizada."
        )
        return 0

    if header_applied != source_applied:
        print(
            "[ERRO] Estado parcial detectado entre option_menu.h e option_menu.c. "
            "Restaure ambos para a versao limpa antes de aplicar.",
            file=sys.stderr,
        )
        return 1

    if "CB2_InitOptionMenu" not in header_orig or "CB2_InitOptionMenu" not in source_orig:
        print(
            "[ERRO] Assinatura esperada 'CB2_InitOptionMenu' nao encontrada nos arquivos alvo.",
            file=sys.stderr,
        )
        return 1

    if args.check:
        print("[PENDENTE] Menu de configuracoes Journey ainda nao foi aplicado.")
        return 2

    diffs = [
        (header_path, header_orig, NEW_OPTION_MENU_H),
        (source_path, source_orig, NEW_OPTION_MENU_C),
    ]

    for path, old_txt, new_txt in diffs:
        print(f"Arquivo alvo: {path} ({len(old_txt.splitlines())} -> {len(new_txt.splitlines())} linhas)")

    if args.dry_run:
        print("\n[DRY-RUN] Nenhuma alteracao foi gravada em disco. Preview do diff:")
        for path, old_txt, new_txt in diffs:
            diff_lines = difflib.unified_diff(
                old_txt.splitlines(keepends=True),
                new_txt.splitlines(keepends=True),
                fromfile=f"a/{path.name}",
                tofile=f"b/{path.name}",
                n=2,
            )
            sys.stdout.writelines(diff_lines)
        return 0

    for path, _, new_txt in diffs:
        path.write_text(new_txt, encoding="utf-8")
        print(f"[OK] Gravado: {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())