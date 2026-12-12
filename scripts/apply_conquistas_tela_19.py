#!/usr/bin/env python3
r"""Conquistas C1 (1.9) -- tela: cria a tela de lista das conquistas
(src/achievements_screen.c + include/achievements_screen.h) e liga a
entrada nova "CONQUISTAS" no Start menu (src/start_menu.c).

Pre-requisito: o script 1 (nucleo) aplicado -- a tela chama as funcoes
de include/achievements.h (nomes, descricoes, niveis, estados) e le a
tabela de src/achievements.c para medir as larguras antes de escrever.

Tela (modelo src/story_screen.c + ListMenu de battle_pyramid_bag.c):
3 janelas sem moldura, paineis claros, paleta 15, BG0, 240x160:
  titulo    26x2,  baseBlock 0x8,   "CONQUISTAS: N / 30" (FONT_NORMAL)
  lista     26x11, baseBlock 0x3C,  5 itens visiveis, FONT_NORMAL, 16 px/linha
  descricao 26x5,  baseBlock 0x15A, 2 linhas da descricao + "A: VOLTAR" (FONT_SMALL)
Total 468 tiles (0x8..0x1DB), antes dos tiles da moldura (0x200/0x214).
Os nomes da lista sao montados em runtime ("B: Nome (X)" / "()"):
o prefixo e o nivel (Bronze/Prata/Ouro/Platina) e o sufixo e o estado.
O ListMenu imprime os nomes pre-formatados (o motor imprime
items[i].name sozinho -- um itemPrintFunc proprio imprimiria junto e
duplicaria o texto); o moveCursorFunc redesenha a descricao do item
sob o cursor. A/B/START fecham; a volta e CB2_ReturnToFieldWithOpenMenu.

Start menu (10a acao, linha 3, coluna 1):
  enum MENU_ACTION_ACHIEVEMENTS (apos MENU_ACTION_STORY, valor 14);
  sCurrentStartMenuActions[9] -> [12] (a grade normal passa a 10 acoes;
  os outros menus usam no maximo 7, sobra folga);
  rotulo "CONQUISTAS" em sStartMenuGridLabels (indice da acao) e em
  sStartMenuItems, icone 0xFF (sem arte -- como HISTORIA; a arte do
  trofeu e pendencia registrada no VERIFICACAO-C1.md);
  BuildNormalStartMenu adiciona a acao apos HISTORIA;
  caso especial no desenho do rotulo: "CONQUISTAS" tem 48 px em
  FONT_SMALL e nao cabe centralizado na celula de 38 px (invadiria a
  HISTORIA, na coluna anterior da mesma linha); alinha a esquerda da
  celula (x = 3 + col*38 + 2) -- a coluna seguinte da linha esta vazia;
  callback StartMenuAchievementsCallback no padrao do StoryCallback.
  Ancora do rotulo HISTORIA (edicao #5): aceita _("HISTÓRIA") (base
  1.8, strings acentuadas) e _("HISTORIA") (pre-1.8), preservando a
  forma encontrada; nenhuma ou as duas = FAIL. Os textos novos que
  este script insere ("CONQUISTAS", "A: VOLTAR", prefixos) nao tem
  acento a corrigir.
  Ancora da tabela de icones (edicao #8): aceita a linha STORY
  pre-Bug 01 v2 ("0xFF") e a pos-v2 ("8", HISTORIA com icone) -- a
  v2 aplica antes na CI (passos 71/102) e a C1-tela roda no passo 132.

O script mede antes de escrever (tabela real charmap.txt + fontes):
  nomes formatados da lista (FONT_NORMAL) <= 184 px (janela 208 px,
  item_X 8, margem do cursor);
  linhas de descricao (FONT_SMALL) <= 190 px;
  titulo "CONQUISTAS: 30 / 30" (FONT_NORMAL) <= 200 px.

Uso:
  python3 apply_conquistas_tela_19.py [--repo DIR] [--check] [--dry-run]

Disciplina (padrao 1.7.2): fail-high, idempotente (2a aplicacao = SKIP),
marcador EDU_CONQUISTAS_C1_TELA_19, round-trip antes de escrever.
"""

import argparse
import hashlib
import os
import re
import sys

MARKER = "EDU_CONQUISTAS_C1_TELA_19"
NUCLEO_MARKER = "EDU_CONQUISTAS_C1_NUCLEO_19"
HEADER_REL = "include/achievements_screen.h"
SOURCE_REL = "src/achievements_screen.c"
MENU_REL = "src/start_menu.c"
ACHV_SOURCE_REL = "src/achievements.c"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"

CHARMAP_RE = re.compile(r"^'(.)'\s*=\s*([0-9A-Fa-f]{2})")
WIDTHS_NORMAL_RE = re.compile(
    r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)
WIDTHS_SMALL_RE = re.compile(
    r"gFontSmallLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)
TABLE_ROW_RE = re.compile(
    r"\[ACHV_[A-Z0-9_]+\]\s*=\s*\{\s*_\(\"([^\"]*)\"\),\s*_\(\"([^\"]*)\"\),"
    r"\s*_\(\"([^\"]*)\"\),\s*ACHV_TIER_(BRONZE|SILVER|GOLD|PLATINUM)\s*\}")

TIER_PREFIX = {
    "BRONZE": "B: ",
    "SILVER": "P: ",
    "GOLD": "O: ",
    "PLATINUM": "PL: ",
}

HEADER_CONTENT = r'''/* === CONQUISTAS C1 (1.9) -- TELA === */
/* EDU_CONQUISTAS_C1_TELA_19: tela de lista das conquistas (30 trofeus),
   design conquistas-19/DESIGN.md. Aberta pelo menu Start (CONQUISTAS);
   volta ao campo com o menu Start reaberto (CB2_ReturnToFieldWithOpenMenu). */
#ifndef GUARD_ACHIEVEMENTS_SCREEN_H
#define GUARD_ACHIEVEMENTS_SCREEN_H

// Tela de lista das conquistas (C1, 1.9): as 30 com nivel, nome,
// descricao e estado (desbloqueada/bloqueada), mais o progresso total.
void CB2_InitAchievementsScreen(void);

#endif // GUARD_ACHIEVEMENTS_SCREEN_H
'''

SOURCE_CONTENT = r'''/* === CONQUISTAS C1 (1.9) -- TELA === */
/* EDU_CONQUISTAS_C1_TELA_19: tela de lista das conquistas (30 trofeus).
   Modelo: src/story_screen.c (maquina de estados CB2 + janelas BG0) e
   o ListMenu de src/battle_pyramid_bag.c (template estatico copiado
   para gMultiuseListMenuTemplate + ListMenuInit). Abre pelo menu Start
   (CONQUISTAS, 10a acao) e volta ao campo com o menu Start reaberto.
   Layout (240x160, 3 janelas sem moldura, paineis claros, paleta 15):
   titulo 26x2 (baseBlock 0x8), lista 26x11 (0x3C, 5 itens visiveis,
   FONT_NORMAL, 16 px/linha), descricao 26x5 (0x15A, FONT_SMALL).
   Total 468 tiles (0x8..0x1DB), antes dos tiles da moldura (0x200).
   Os nomes da lista sao montados em runtime ("B: Nome (X)"/"()"):
   o prefixo e o nivel (Bronze/Prata/Ouro/Platina) e o sufixo e o
   estado. A descricao do item sob o cursor e redesenhada pelo
   moveCursorFunc. A/B/START fecham a tela. Sem arte nova de trofeu:
   o nivel na lista e so o prefixo de texto (pendencia registrada no
   VERIFICACAO-C1.md). */
#include "global.h"
#include "achievements.h"
#include "achievements_screen.h"
#include "bg.h"
#include "gpu_regs.h"
#include "list_menu.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "overworld.h"
#include "palette.h"
#include "scanline_effect.h"
#include "sound.h"
#include "sprite.h"
#include "string_util.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "constants/rgb.h"
#include "constants/songs.h"

enum
{
    WIN_ACHV_TITLE,
    WIN_ACHV_LIST,
    WIN_ACHV_DESC,
};

static const struct BgTemplate sAchievementsScreenBgTemplates[] =
{
    {
        .bg = 0,
        .charBaseIndex = 2,
        .mapBaseIndex = 31,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 0,
        .baseTile = 0
    },
};

static const struct WindowTemplate sAchievementsScreenWindowTemplates[] =
{
    {
        .bg = 0,
        .tilemapLeft = 2,
        .tilemapTop = 1,
        .width = 26,
        .height = 2,
        .paletteNum = 15,
        .baseBlock = 0x8
    },
    {
        .bg = 0,
        .tilemapLeft = 2,
        .tilemapTop = 3,
        .width = 26,
        .height = 11,
        .paletteNum = 15,
        .baseBlock = 0x3C
    },
    {
        .bg = 0,
        .tilemapLeft = 2,
        .tilemapTop = 14,
        .width = 26,
        .height = 5,
        .paletteNum = 15,
        .baseBlock = 0x15A
    },
    DUMMY_WIN_TEMPLATE
};

static const u8 sAchievementsTitlePrefix[] = _("CONQUISTAS: ");
static const u8 sAchievementsTitleSuffix[] = _(" / 30");
static const u8 sAchievementsHint[] = _("A: VOLTAR");
static const u8 sAchvPrefixBronze[] = _("B: ");
static const u8 sAchvPrefixSilver[] = _("P: ");
static const u8 sAchvPrefixGold[] = _("O: ");
static const u8 sAchvPrefixPlatinum[] = _("PL: ");
static const u8 sAchvSuffixDone[] = _(" (X)");
static const u8 sAchvSuffixTodo[] = _(" ()");

static const u8 *const sAchvTierPrefixes[] =
{
    sAchvPrefixBronze,
    sAchvPrefixSilver,
    sAchvPrefixGold,
    sAchvPrefixPlatinum,
};

static void VBlankCB_AchievementsScreen(void);
static void CB2_AchievementsScreen(void);
static void Task_AchievementsScreenInput(u8 taskId);
static void Task_AchievementsScreenFadeOut(u8 taskId);
static void AchievementsScreen_MoveCursor(s32 itemIndex, bool8 onInit, struct ListMenu *list);
static void AchievementsScreen_BuildTitle(void);
static void AchievementsScreen_DrawTitle(void);
static void AchievementsScreen_BuildList(void);

static const struct ListMenuTemplate sAchievementsListMenuTemplate =
{
    .items = NULL,
    .moveCursorFunc = AchievementsScreen_MoveCursor,
    .itemPrintFunc = NULL,
    .totalItems = ACHV_COUNT,
    .maxShowed = 5,
    .windowId = WIN_ACHV_LIST,
    .header_X = 0,
    .item_X = 8,
    .cursor_X = 0,
    .upText_Y = 1,
    .cursorPal = 2,
    .fillValue = 1,
    .cursorShadowPal = 3,
    .lettersSpacing = 0,
    .itemVerticalPadding = 0,
    .scrollMultiple = LIST_NO_MULTIPLE_SCROLL,
    .fontId = FONT_NORMAL,
    .cursorKind = CURSOR_BLACK_ARROW
};

// Nomes pre-formatados ("B: Nome (X)"): o ListMenu imprime
// items[i].name sozinho, entao o texto ja vai pronto. BSS, montado
// a cada abertura (o estado nao muda com a tela aberta).
// EWRAM_DATA (nao .bss): .bss cai na IWRAM (32 KB, ja no limite);
// os dois buffers somam 1440 bytes e a EWRAM tem folga. Sao sempre
// reescritos por AchievementsScreen_BuildList antes de qualquer uso,
// entao nao dependem de zeramento na inicializacao.
EWRAM_DATA static u8 sAchievementsListNames[ACHV_COUNT][40] = {0};
EWRAM_DATA static struct ListMenuItem sAchievementsListItems[ACHV_COUNT] = {0};
EWRAM_DATA static u8 sAchievementsTitleBuffer[24];
EWRAM_DATA static u8 sAchievementsListTaskId;
EWRAM_DATA static u16 sAchievementsListScroll;
EWRAM_DATA static u16 sAchievementsListRow;


static void VBlankCB_AchievementsScreen(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void CB2_AchievementsScreen(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}

static void Task_AchievementsScreenInput(u8 taskId)
{
    s32 input;

    if (gPaletteFade.active)
        return;

    input = ListMenu_ProcessInput(sAchievementsListTaskId);
    if (input != LIST_NOTHING_CHOSEN || JOY_NEW(START_BUTTON))
    {
        PlaySE(SE_SELECT);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
        gTasks[taskId].func = Task_AchievementsScreenFadeOut;
    }
}

static void Task_AchievementsScreenFadeOut(u8 taskId)
{
    if (!UpdatePaletteFade())
    {
        DestroyListMenuTask(sAchievementsListTaskId, &sAchievementsListScroll, &sAchievementsListRow);
        DestroyTask(taskId);
        SetMainCallback2(CB2_ReturnToFieldWithOpenMenu);
    }
}

static void AchievementsScreen_MoveCursor(s32 itemIndex, bool8 onInit, struct ListMenu *list)
{
    (void)onInit;
    (void)list;
    FillWindowPixelBuffer(WIN_ACHV_DESC, PIXEL_FILL(1));
    AddTextPrinterParameterized(WIN_ACHV_DESC, FONT_SMALL, Achievements_GetDescriptionLine((u8)itemIndex, 0), 8, 1, TEXT_SKIP_DRAW, NULL);
    AddTextPrinterParameterized(WIN_ACHV_DESC, FONT_SMALL, Achievements_GetDescriptionLine((u8)itemIndex, 1), 8, 14, TEXT_SKIP_DRAW, NULL);
    AddTextPrinterParameterized(WIN_ACHV_DESC, FONT_SMALL, sAchievementsHint, 8, 27, TEXT_SKIP_DRAW, NULL);
    PutWindowTilemap(WIN_ACHV_DESC);
    CopyWindowToVram(WIN_ACHV_DESC, COPYWIN_FULL);
}

static void AchievementsScreen_BuildTitle(void)
{
    u8 numBuffer[4];

    StringCopy(sAchievementsTitleBuffer, sAchievementsTitlePrefix);
    ConvertIntToDecimalStringN(numBuffer, Achievements_GetUnlockedCount(), STR_CONV_MODE_LEFT_ALIGN, 2);
    StringAppend(sAchievementsTitleBuffer, numBuffer);
    StringAppend(sAchievementsTitleBuffer, sAchievementsTitleSuffix);
}

static void AchievementsScreen_DrawTitle(void)
{
    FillWindowPixelBuffer(WIN_ACHV_TITLE, PIXEL_FILL(1));
    AddTextPrinterParameterized(WIN_ACHV_TITLE, FONT_NORMAL, sAchievementsTitleBuffer, 8, 0, TEXT_SKIP_DRAW, NULL);
    PutWindowTilemap(WIN_ACHV_TITLE);
    CopyWindowToVram(WIN_ACHV_TITLE, COPYWIN_FULL);
}

static void AchievementsScreen_BuildList(void)
{
    u8 i;

    for (i = 0; i < ACHV_COUNT; i++)
    {
        StringCopy(sAchievementsListNames[i], sAchvTierPrefixes[Achievements_GetTier(i)]);
        StringAppend(sAchievementsListNames[i], Achievements_GetName(i));
        if (Achievements_IsUnlocked(i))
            StringAppend(sAchievementsListNames[i], sAchvSuffixDone);
        else
            StringAppend(sAchievementsListNames[i], sAchvSuffixTodo);
        sAchievementsListItems[i].name = sAchievementsListNames[i];
        sAchievementsListItems[i].id = i;
    }
}

// Maquina de estados copiada de CB2_InitStoryScreen.
void CB2_InitAchievementsScreen(void)
{
    switch (gMain.state)
    {
    case 0:
    default:
        SetVBlankCallback(NULL);
        SetHBlankCallback(NULL);
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        DmaFillLarge16(3, 0, (u8 *)VRAM, VRAM_SIZE, 0x1000);
        DmaClear32(3, OAM, OAM_SIZE);
        DmaClear16(3, PLTT, PLTT_SIZE);
        gMain.state = 1;
        break;
    case 1:
        ScanlineEffect_Stop();
        ResetTasks();
        ResetSpriteData();
        ResetPaletteFade();
        FreeAllSpritePalettes();
        gMain.state++;
        break;
    case 2:
        ResetBgsAndClearDma3BusyFlags(0);
        InitBgsFromTemplates(0, sAchievementsScreenBgTemplates, ARRAY_COUNT(sAchievementsScreenBgTemplates));
        ChangeBgX(0, 0, BG_COORD_SET);
        ChangeBgY(0, 0, BG_COORD_SET);
        SetBgTilemapBuffer(0, AllocZeroed(BG_SCREEN_SIZE));
        InitWindows(sAchievementsScreenWindowTemplates);
        DeactivateAllTextPrinters();
        LoadMessageBoxAndBorderGfx();
        AchievementsScreen_BuildTitle();
        AchievementsScreen_DrawTitle();
        AchievementsScreen_BuildList();
        gMultiuseListMenuTemplate = sAchievementsListMenuTemplate;
        gMultiuseListMenuTemplate.items = sAchievementsListItems;
        sAchievementsListTaskId = ListMenuInit(&gMultiuseListMenuTemplate, 0, 0);
        gMain.state++;
        break;
    case 3:
        ShowBg(0);
        CopyBgTilemapBufferToVram(0);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetVBlankCallback(VBlankCB_AchievementsScreen);
        SetMainCallback2(CB2_AchievementsScreen);
        CreateTask(Task_AchievementsScreenInput, 0);
        break;
    }
}
'''

# (ancora exata, substituicao exata, n. esperado) em src/start_menu.c.
# A edicao #5 (indice 4) aceita DUAS variantes do rotulo: _("HISTÓRIA")
# (base 1.8) e _("HISTORIA") (pre-1.8); a substituicao preserva a
# variante encontrada. Mesmo mecanismo da edicao #8 abaixo.
# A edicao #8 (indice 7) aceita DUAS variantes de ancora para a linha
# STORY da tabela sStartMenuGridIconByAction: pre-Bug 01 v2
# ("    0xFF, // MENU_ACTION_STORY") e pos-v2 ("    8,    //
# MENU_ACTION_STORY" -- HISTORIA ganha o icone 8, COUNT 8->9). A v2
# aplica nos passos 71/102 da CI e a C1-tela roda no passo 132, entao
# so a variante v2 existe la; na base local (sem v2) so existe a
# pre-v2. A substituicao preserva a variante encontrada e acrescenta
# a linha CONQUISTAS depois dela; estado com as duas variantes (ou
# nenhuma) continua FAIL (fail-high). As outras 10 edicoes nao mudam.
MENU_EDIT_8_ANCHORS = (
    "    0xFF, // MENU_ACTION_STORY\n",
    "    8,    // MENU_ACTION_STORY\n",
)
MENU_EDIT_8_NEW = (
    "    0xFF, // MENU_ACTION_STORY\n    0xFF, // MENU_ACTION_ACHIEVEMENTS\n",
    "    8,    // MENU_ACTION_STORY\n    0xFF, // MENU_ACTION_ACHIEVEMENTS\n",
)
MENU_EDITS = [
    ('#include "global.h"\n',
     '#include "global.h"\n#include "achievements_screen.h"\n',
     1),
    ("    MENU_ACTION_PYRAMID_BAG,\n    MENU_ACTION_STORY\n};\n",
     "    MENU_ACTION_PYRAMID_BAG,\n    MENU_ACTION_STORY,\n    MENU_ACTION_ACHIEVEMENTS\n};\n",
     1),
    ("EWRAM_DATA static u8 sCurrentStartMenuActions[9] = {0};\n",
     "EWRAM_DATA static u8 sCurrentStartMenuActions[12] = {0};\n",
     1),
    ("static bool8 StartMenuStoryCallback(void);\n",
     "static bool8 StartMenuStoryCallback(void);\nstatic bool8 StartMenuAchievementsCallback(void);\n",
     1),
    (('static const u8 sStartMenuGridLabel_Historia[] = _("HISTÓRIA");\n',
      'static const u8 sStartMenuGridLabel_Historia[] = _("HISTORIA");\n'),
     ('static const u8 sStartMenuGridLabel_Historia[] = _("HISTÓRIA");\nstatic const u8 sStartMenuGridLabel_Conquistas[] = _("CONQUISTAS");\n',
      'static const u8 sStartMenuGridLabel_Historia[] = _("HISTORIA");\nstatic const u8 sStartMenuGridLabel_Conquistas[] = _("CONQUISTAS");\n'),
     1),
    ("    [MENU_ACTION_STORY]         = {sStartMenuGridLabel_Historia, {.u8_void = StartMenuStoryCallback}},\n",
     "    [MENU_ACTION_STORY]         = {sStartMenuGridLabel_Historia, {.u8_void = StartMenuStoryCallback}},\n    [MENU_ACTION_ACHIEVEMENTS]  = {sStartMenuGridLabel_Conquistas, {.u8_void = StartMenuAchievementsCallback}},\n",
     1),
    ("    sStartMenuGridLabel_Historia,  // MENU_ACTION_STORY\n",
     "    sStartMenuGridLabel_Historia,  // MENU_ACTION_STORY\n    sStartMenuGridLabel_Conquistas,  // MENU_ACTION_ACHIEVEMENTS\n",
     1),
    (MENU_EDIT_8_ANCHORS, MENU_EDIT_8_NEW, 1),
    ("    AddStartMenuAction(MENU_ACTION_STORY);\n",
     "    AddStartMenuAction(MENU_ACTION_STORY);\n    AddStartMenuAction(MENU_ACTION_ACHIEVEMENTS);\n",
     1),
    ("        s32 labelWidth = GetStringWidth(FONT_SMALL, label, 0);\n"
     "        s16 x = (s16)(3 + col * 38 + (32 - labelWidth) / 2);\n"
     "        s16 y = 37 + row * 40;\n"
     "        if (x < 0)\n"
     "            x = 0;\n",
     "        s32 labelWidth = GetStringWidth(FONT_SMALL, label, 0);\n"
     "        s16 x = (s16)(3 + col * 38 + (32 - labelWidth) / 2);\n"
     "        s16 y = 37 + row * 40;\n"
     "        if (x < 0)\n"
     "            x = 0;\n"
     "        // Conquistas C1 (1.9): \"CONQUISTAS\" tem 48 px em FONT_SMALL e\n"
     "        // nao cabe centralizado na celula de 38 px (invadiria a\n"
     "        // HISTORIA, na coluna anterior da mesma linha); alinha a\n"
     "        // esquerda da celula -- a coluna seguinte da linha esta vazia.\n"
     "        // (Depois das declaracoes: o agbcc e C89, nao aceita\n"
     "        // declaracao apos comando.)\n"
     "        if (action == MENU_ACTION_ACHIEVEMENTS)\n"
     "            x = (s16)(3 + col * 38 + 2);\n",
     1),
    ("        SetMainCallback2(CB2_InitStoryScreen);\n\n        return TRUE;\n    }\n\n    return FALSE;\n}\n\nstatic bool8 StartMenuPokemonCallback(void)\n",
     "        SetMainCallback2(CB2_InitStoryScreen);\n\n        return TRUE;\n    }\n\n    return FALSE;\n}\n\n"
     "// Tela de Conquistas (1.9): mesmo padrao de StartMenuStoryCallback\n"
     "// (espera o fade, limpa as janelas do campo, troca o callback).\n"
     "// A volta e CB2_ReturnToFieldWithOpenMenu (a tela mesma escolhe),\n"
     "// entao o campo reabre com o menu Start aberto.\n"
     "static bool8 StartMenuAchievementsCallback(void)\n"
     "{\n"
     "    if (!gPaletteFade.active)\n"
     "    {\n"
     "        PlayRainStoppingSoundEffect();\n"
     "        RemoveExtraStartMenuWindows();\n"
     "        CleanupOverworldWindowsAndTilemaps();\n"
     "        SetMainCallback2(CB2_InitAchievementsScreen);\n"
     "\n"
     "        return TRUE;\n"
     "    }\n"
     "\n"
     "    return FALSE;\n"
     "}\n"
     "\n"
     "static bool8 StartMenuPokemonCallback(void)\n",
     1),
]

# (linha inserida em start_menu.c, n. esperado depois de aplicado)
MENU_NEW_LINES = [
    ('#include "achievements_screen.h"', 1),
    ("MENU_ACTION_ACHIEVEMENTS", 6),
    ("sCurrentStartMenuActions[12]", 1),
    ("static bool8 StartMenuAchievementsCallback(void);", 1),
    ("sStartMenuGridLabel_Conquistas", 3),
    ("AddStartMenuAction(MENU_ACTION_ACHIEVEMENTS);", 1),
    ("if (action == MENU_ACTION_ACHIEVEMENTS)", 1),
    ("CB2_InitAchievementsScreen", 1),
    ("0xFF, // MENU_ACTION_ACHIEVEMENTS", 1),
]


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    if not os.path.exists(path):
        fail("arquivo nao existe: " + path)
    with open(path, "rb") as f:
        return f.read()


def sha256(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def load_widths(repo):
    try:
        charmap_text = read_bytes(repo + "/" + CHARMAP_REL).decode("utf-8")
    except OSError:
        fail("charmap.txt nao existe na arvore")
    charmap = {}
    for line in charmap_text.splitlines():
        m = CHARMAP_RE.match(line.strip())
        if m:
            charmap[m.group(1)] = int(m.group(2), 16)
    try:
        fonts_text = read_bytes(repo + "/" + FONTS_REL).decode("utf-8")
    except OSError:
        fail("src/fonts.c nao existe na arvore")

    def table(regex, name):
        m = regex.search(fonts_text)
        if not m:
            fail("%s nao encontrada em src/fonts.c" % name)
        widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
        if len(widths) < 256:
            fail("tabela %s com %d entradas (esperava >= 256)" % (name, len(widths)))
        return widths

    normal = table(WIDTHS_NORMAL_RE, "gFontNormalLatinGlyphWidths")
    small = table(WIDTHS_SMALL_RE, "gFontSmallLatinGlyphWidths")

    def width(widths, s):
        total = 0
        for ch in s:
            if ch not in charmap:
                fail("caractere %r sem entrada no charmap.txt" % ch)
            code = charmap[ch]
            if code >= len(widths):
                fail("codigo %#x fora da tabela de larguras" % code)
            total += widths[code]
        return total

    return (lambda s: width(normal, s)), (lambda s: width(small, s))


def measure_table(repo):
    """Le a tabela de src/achievements.c e mede as strings construidas."""
    width_normal, width_small = load_widths(repo)
    text = read_bytes(os.path.join(repo, ACHV_SOURCE_REL)).decode("utf-8")
    rows = TABLE_ROW_RE.findall(text)
    if len(rows) != 30:
        fail("tabela sAchievements com %d linhas (esperava 30)" % len(rows))
    worst_list = ("", 0)
    worst_desc = ("", 0)
    for name, desc1, desc2, tier in rows:
        for suffix in (" (X)", " ()"):
            s = TIER_PREFIX[tier] + name + suffix
            w = width_normal(s)
            if w > worst_list[1]:
                worst_list = (s, w)
        for line in (desc1, desc2):
            w = width_small(line)
            if w > worst_desc[1]:
                worst_desc = (line, w)
    title = "CONQUISTAS: 30 / 30"
    title_w = width_normal(title)
    label_w = width_small("CONQUISTAS")
    print("larguras medidas (tabela da arvore):")
    print("  nome de lista mais largo: %d px (orcamento: 184 px) -- %r"
          % (worst_list[1], worst_list[0]))
    print("  descricao mais larga (FONT_SMALL): %d px (orcamento: 190 px) -- %r"
          % (worst_desc[1], worst_desc[0]))
    print("  titulo %r: %d px (orcamento: 200 px)" % (title, title_w))
    print("  rotulo CONQUISTAS (FONT_SMALL): %d px (celula 38 px, alinhado a esquerda)"
          % label_w)
    if worst_list[1] > 184:
        fail("nome de lista com %d px passa de 184 px: %r" % (worst_list[1], worst_list[0]))
    if worst_desc[1] > 190:
        fail("descricao com %d px passa de 190 px: %r" % (worst_desc[1], worst_desc[0]))
    if title_w > 200:
        fail("titulo com %d px passa de 200 px" % title_w)
    # Janelas: 26x2=52 (0x8..0x3B), 26x11=286 (0x3C..0x159), 26x5=130 (0x15A..0x1DB).
    if 0x8 + 52 != 0x3C or 0x3C + 286 != 0x15A or 0x15A + 130 != 0x1DC:
        fail("baseBlocks das janelas nao batem (0x8/0x3C/0x15A)")
    print("  janelas: 52+286+130 = 468 tiles (0x8..0x1DB, antes da moldura 0x200)")


def check_dependency(repo):
    header = os.path.join(repo, "include/achievements.h")
    if not os.path.exists(header):
        fail("pre-requisito ausente: rode o script 1 (nucleo) antes -- "
             "include/achievements.h nao existe")
    if NUCLEO_MARKER not in read_bytes(header).decode("utf-8", "replace"):
        fail("pre-requisito ausente: include/achievements.h sem o marcador "
             "do nucleo -- rode o script 1 antes")
    if not os.path.exists(os.path.join(repo, ACHV_SOURCE_REL)):
        fail("pre-requisito ausente: src/achievements.c nao existe -- "
             "rode o script 1 antes")


def state(repo):
    menu_path = os.path.join(repo, MENU_REL)
    menu_exists = os.path.exists(menu_path)
    header_path = os.path.join(repo, HEADER_REL)
    source_path = os.path.join(repo, SOURCE_REL)
    header_exists = os.path.exists(header_path)
    source_exists = os.path.exists(source_path)
    marker_n = 0
    # D2 (correcao 2026-12-10): o script e dono integral dos 2 arquivos
    # gerados, entao o estado "aplicado" exige o conteudo byte-exato
    # (espelha apply_conquistas_nucleo_19.py, linhas 1011-1014). Antes,
    # state() so checava existencia/contagens e aceitava um arquivo
    # adulterado como "ja aplicado" (SKIP) em vez de fail-high.
    header_ok = False
    source_ok = False
    if header_exists:
        header_ok = (read_bytes(header_path).decode("utf-8")
                     == HEADER_CONTENT)
    if source_exists:
        source_text = read_bytes(source_path).decode("utf-8")
        marker_n = source_text.count(MARKER)
        source_ok = (source_text == SOURCE_CONTENT)
    menu_new_ok = False
    menu_new_zero = True
    anchors_ok = False
    if menu_exists:
        text = read_bytes(menu_path).decode("utf-8")
        menu_new_ok = all(text.count(line) == n for line, n in MENU_NEW_LINES)
        menu_new_zero = all(text.count(line) == 0 for line, _n in MENU_NEW_LINES)
        anchors_ok = all(anchor_count(text, anchor) == n
                         for anchor, _new, n in MENU_EDITS)
    # Montagem 1.9: passos posteriores editam achievements_screen.c --
    # 197 (vazamento: Free do tilemap) e 221 (trofeu). Aceitar esse
    # estado sucessor assinado, exigindo header/menu exatos.
    source_successor = False
    if source_exists:
        _st = read_bytes(source_path).decode("utf-8")
        source_successor = (
            MARKER in _st
            and "Free(GetBgTilemapBuffer(0));" in _st
            and "Task_AchievementsScreenFadeOut" in _st
            and "CB2_InitAchievementsScreen" in _st)
    applied = (marker_n == 1 and header_exists and source_exists
               and header_ok and (source_ok or source_successor)
               and menu_new_ok and "sCurrentStartMenuActions[9]" not in
               (read_bytes(menu_path).decode("utf-8") if menu_exists else ""))
    pending = (marker_n == 0 and not header_exists and not source_exists
               and menu_exists and menu_new_zero and anchors_ok)
    detail = ("marcador=%d header=%s source=%s header_ok=%s source_ok=%s "
              "menu_new_ok=%s menu_new_zero=%s anchors_ok=%s"
              % (marker_n, header_exists, source_exists, header_ok,
                 source_ok, menu_new_ok, menu_new_zero, anchors_ok))
    return applied, pending, detail


def anchor_count(text, anchor):
    """Ocorrencias de uma ancora: str conta direto; tuple (variantes
    alternativas, edicoes #5/#8) soma as variantes -- com n esperado 1,
    as duas variantes juntas (2) ou nenhuma (0) dao FAIL."""
    if isinstance(anchor, tuple):
        return sum(text.count(a) for a in anchor)
    return text.count(anchor)


def apply_menu(text):
    for anchor, new, n in MENU_EDITS:
        if isinstance(anchor, tuple):
            # Edicoes #5/#8: exatamente UMA variante presente, com n
            # ocorrencias; a substituicao e a da mesma variante.
            present = [a for a in anchor if text.count(a) == n]
            if len(present) != 1:
                fail("start_menu.c: ancora %r: nenhuma ou mais de uma "
                     "variante presente (esperava exatamente 1)"
                     % (anchor[0][:60],))
            text = text.replace(present[0], new[anchor.index(present[0])])
            continue
        found = text.count(anchor)
        if found != n:
            fail("start_menu.c: ancora %r encontrada %d vez(es), esperava %d"
                 % (anchor[:60], found, n))
        text = text.replace(anchor, new)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    check_dependency(repo)
    measure_table(repo)
    aplicado, pendente, detail = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: tela C1 ja aplicada (marcador presente, 2 arquivos + "
                  "11 edicoes no Start menu)")
            return 0
        if pendente:
            print("CHECK: pendente (marcador ausente, 11 ancoras intactas)")
            return 1
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    if aplicado:
        print("SKIP: tela C1 ja aplicada (marcador presente, 2 arquivos + "
              "11 edicoes no Start menu)")
        return 0
    if not pendente:
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    menu_path = os.path.join(repo, MENU_REL)
    before_menu = sha256(menu_path)
    print("mudanca: cria include/achievements_screen.h (%d linhas)"
          % (HEADER_CONTENT.count("\n")))
    print("mudanca: cria src/achievements_screen.c (%d linhas)"
          % (SOURCE_CONTENT.count("\n")))
    print("mudanca: src/start_menu.c: 11 edicoes (acao CONQUISTAS)")
    print("sha256 antes (src/start_menu.c): %s" % before_menu)

    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    header_path = os.path.join(repo, HEADER_REL)
    source_path = os.path.join(repo, SOURCE_REL)
    with open(header_path, "w", encoding="utf-8", newline="") as f:
        f.write(HEADER_CONTENT)
    with open(source_path, "w", encoding="utf-8", newline="") as f:
        f.write(SOURCE_CONTENT)
    text = read_bytes(menu_path).decode("utf-8")
    new_text = apply_menu(text)
    if apply_menu(text) != new_text:
        fail("start_menu.c: round-trip divergiu")
    with open(menu_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)

    print("sha256 (include/achievements_screen.h): %s" % sha256(header_path))
    print("sha256 (src/achievements_screen.c): %s" % sha256(source_path))
    print("sha256 depois (src/start_menu.c): %s" % sha256(menu_path))
    print("APLICADO: tela C1 (2 arquivos + 11 edicoes no Start menu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
