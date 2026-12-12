#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_conquistas_visual_191.py - Visual da Tela de Conquistas (1.9.1).

PEDIDO (Eduardo, teste da 1.9 no mGBA, 2026-12-12 00:33 BRT): a tela
de Conquistas esta pelada - fundo branco liso, prefixo "B:" estranho
em cada item, "[X]/[ ]" feio, nenhum trofeu visivel na lista. Pediu
fundo/moldura no padrao visual do jogo, trofeu dourado (desbloqueada)
/ cinza (bloqueada) ao lado de cada item, sem o prefixo estranho e
com marca de concluida mais bonita.

DIAGNOSTICO (src/achievements_screen.c da pos-1.9):
1. Trofeu invisivel = BUG, nao falta de arte: os 5 sprites do trofeu
   Q4 ja eram criados (apply_icone_fada_trofeu_19), mas a tela zera o
   DISPCNT ao abrir (case 0) e so religa o BG0 (ShowBg(0) no case 3).
   Sem DISPCNT_OBJ_ON nenhum sprite aparece. Todas as outras telas
   com sprite (Pokedex, battle_pyramid_bag) ligam OBJ_ON|OBJ_1D_MAP.
2. "B:"/"P:"/"O:"/"PL:" era o nivel (Bronze/Prata/Ouro/Platina) em
   texto, e " (X)"/" ()" o estado - placeholder da C1 que ficou.
3. Fundo branco: as 3 janelas (paleta 15 = message_box, indice 1
   branco) cobrem quase a tela toda e nenhuma moldura era desenhada,
   embora LoadMessageBoxAndBorderGfx ja carregasse os tiles da
   moldura do jogador (0x214, paleta 14) - so nao eram usados.

O QUE ESTE SCRIPT FAZ (src/achievements_screen.c + 1 byte em
src/achievements.c):
- Liga DISPCNT_OBJ_ON|DISPCNT_OBJ_1D_MAP: o trofeu 16x16 dourado/
  cinza que ja existia passa a aparecer ao lado de cada item.
  Bonus: a folha de tiles do trofeu tinha 127 bytes (faltava o
  ultimo 0x00 p/ fechar os 4 tiles de 32) - completado, senao o
  tile inferior direito do sprite lia lixo do alocador.
- Moldura padrao do jogo (tiles 0x214 do frame escolhido pelo
  jogador, paleta 14) em volta da tela + faixa separadora sob o
  titulo; colunas laterais com padrao azul-marinho (tile proprio em
  0x1DC, faixa livre entre as janelas e a moldura 0x200).
- Paleta propria da tela (paleta 15): paineis creme/dourado claro,
  texto escuro - sai o branco liso, sem tocar em outra tela.
- Lista so com o nome (sem prefixo de nivel, sem "(X)"/"()"):
  concluida ganha um "check" verde desenhado a direita da linha
  (itemPrintFunc) alem do trofeu dourado; bloqueada fica com o
  trofeu cinza. Linha separadora fina entre itens.
- Nivel e estado vao para a caixa de descricao, por extenso e
  coloridos ("Bronze - Concluida" verde / "Ouro - Bloqueada").
- "A: VOLTAR" sobe para o titulo (direita); a descricao ganha a
  linha do nivel/estado sem perder nenhuma linha de texto.
- Geometria: titulo igual; lista desce 1 tile (top 3->4, altura
  11->10 = 5 linhas de 16 px exatas, upText_Y 1->0) para caber a
  faixa separadora; descricao igual (top 14, altura 5). Navegacao,
  scroll, cursor e contador intactos (mesmo ListMenu, 30 itens).

STATE-AWARE / IDEMPOTENTE: cada bloco ou esta na forma "antes"
(aplica), ou na forma "depois" (SKIPPED), ou em nenhuma (ERRO, nada
e escrito). Uso: --repo (padrao "."), --dry-run, --check.
"""

import argparse
import os
import sys

TARGET = os.path.join("src", "achievements_screen.c")
TARGET_CORE = os.path.join("src", "achievements.c")

# Folha do trofeu com 127 bytes: completa o 4o tile (128 = 4x32).
EDITS_CORE = [
    ("""    0x12, 0x00, 0x00, 0x11, 0x11, 0x01, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
};""",
     """    0x12, 0x00, 0x00, 0x11, 0x11, 0x01, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
}; /* EDU_CONQUISTAS_VISUAL_191: 128 bytes (4 tiles); faltava 1 */"""),
]

EDITS = [
    # 1. Cabecalho: documenta o visual novo e o bug do OBJ desligado
    ("""/* EDU_CONQUISTAS_C1_TELA_19: tela de lista das conquistas (30 trofeus).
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
   VERIFICACAO-C1.md). */""",
     """/* EDU_CONQUISTAS_C1_TELA_19: tela de lista das conquistas (30 trofeus).
   Modelo: src/story_screen.c (maquina de estados CB2 + janelas BG0) e
   o ListMenu de src/battle_pyramid_bag.c (template estatico copiado
   para gMultiuseListMenuTemplate + ListMenuInit). Abre pelo menu Start
   (CONQUISTAS, 10a acao) e volta ao campo com o menu Start reaberto.
   EDU_CONQUISTAS_VISUAL_191 (pedido do Eduardo no teste da 1.9):
   moldura padrao do jogo (tiles 0x214 do frame do jogador, paleta
   14) em volta da tela, faixa separadora sob o titulo, colunas
   laterais azul-marinho (tile proprio 0x1DC) e paleta propria da
   tela (15: paineis creme/dourado, sem o branco liso). Layout:
   titulo 26x2 (baseBlock 0x8, contador + "A: VOLTAR"), lista 26x10
   (0x3C, top 4, 5 itens de 16 px, so o nome - sem prefixo de nivel
   nem "(X)"), descricao 26x5 (0x140, FONT_SMALL: nivel/estado por
   extenso + 2 linhas). Concluida = trofeu dourado + check verde a
   direita da linha; bloqueada = trofeu cinza. O trofeu ja existia
   (EDU_ICONE_FADA_TROFEU_19) mas nao aparecia: a tela zerava o
   DISPCNT e so religava o BG0 - faltava DISPCNT_OBJ_ON. */"""),
    # 2. Lista desce 1 tile (faixa separadora) e descricao reaproveita
    #    os tiles liberados (baseBlock 0x15A -> 0x140)
    ("""    {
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
    },""",
     """    {
        .bg = 0,
        .tilemapLeft = 2,
        .tilemapTop = 4, /* EDU_CONQUISTAS_VISUAL_191: faixa separadora no top 3 */
        .width = 26,
        .height = 10, /* 5 linhas de 16 px exatas */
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
        .baseBlock = 0x140
    },"""),
    # 3. Textos: sem prefixo/sufixo; nivel+estado por extenso na descricao
    ("""static const u8 sAchievementsHint[] = _("A: VOLTAR");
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
};""",
     """static const u8 sAchievementsHint[] = _("A: VOLTAR");
/* EDU_CONQUISTAS_VISUAL_191: nivel/estado por extenso na descricao
   (antes eram o prefixo "B:"/"P:"/"O:"/"PL:" e o sufixo "(X)"/"()"
   na lista). */
static const u8 sAchvStatusDone[] = _(" - Concluida");
static const u8 sAchvStatusTodo[] = _(" - Bloqueada");

/* EDU_CONQUISTAS_VISUAL_191: paleta propria da tela (paleta 15,
   carregada por cima da message_box so aqui): paineis creme e
   dourado claro em vez do branco liso. Indices usados pelo texto:
   1 = fundo da lista, 2 = texto, 3 = sombra, 6 = verde do check/
   concluida, 8 = azul do titulo, 10 = fundo titulo/descricao,
   11 = linha entre itens, 12/13 = padrao das colunas laterais,
   15 = marrom do "Bloqueada". */
static const u16 sAchievementsPalette[] =
{
    RGB(9, 14, 24),   /* 0  azul-marinho (fundo) */
    RGB(31, 30, 26),  /* 1  creme (painel da lista) */
    RGB(6, 6, 8),     /* 2  texto */
    RGB(24, 22, 17),  /* 3  sombra */
    RGB(27, 5, 4),    /* 4  vermelho */
    RGB(29, 17, 4),   /* 5  laranja/dourado escuro */
    RGB(4, 19, 7),    /* 6  verde (check/concluida) */
    RGB(17, 27, 15),  /* 7  verde claro */
    RGB(5, 11, 27),   /* 8  azul (titulo) */
    RGB(18, 23, 30),  /* 9  azul claro */
    RGB(31, 27, 17),  /* 10 dourado claro (titulo/descricao) */
    RGB(28, 25, 19),  /* 11 linha separadora dos itens */
    RGB(11, 17, 27),  /* 12 padrao lateral (base) */
    RGB(16, 23, 31),  /* 13 padrao lateral (ponto) */
    RGB(30, 23, 8),   /* 14 dourado */
    RGB(20, 14, 5),   /* 15 marrom (bloqueada) */
};

/* EDU_CONQUISTAS_VISUAL_191: tile do padrao das colunas laterais
   (losangos/pontos azul-marinho, indices 12/13 da paleta acima),
   carregado no tile livre 0x1DC (janelas terminam em 0x1C2, a
   moldura de dialogo comeca em 0x200). */
#define ACHV_BG_TILE_NUM 0x1DC
static const u8 sAchievementsBgTile[] =
{
    0xCC, 0xCD, 0xCC, 0xCD,
    0xDC, 0xCC, 0xDC, 0xCC,
    0xCC, 0xCC, 0xCC, 0xCC,
    0xCD, 0xDC, 0xCC, 0xCD,
    0xCC, 0xCD, 0xCC, 0xCD,
    0xDC, 0xCC, 0xDC, 0xCC,
    0xCC, 0xCC, 0xCC, 0xCC,
    0xCD, 0xDC, 0xCC, 0xCD,
};"""),
    # 4. Prototipos novos
    ("""static void AchievementsScreen_BuildList(void);
static void AchievementsScreen_UpdateTrophySprites(u16 scrollOffset);""",
     """static void AchievementsScreen_BuildList(void);
static void AchievementsScreen_UpdateTrophySprites(u16 scrollOffset);
static void AchievementsScreen_DrawDecor(void); /* EDU_CONQUISTAS_VISUAL_191 */
static void AchievementsScreen_PrintItem(u8 windowId, u32 itemId, u8 y);"""),
    # 5. ListMenu: itemPrintFunc (check/linha) e upText_Y 0 (5x16 exato)
    ("""    .items = NULL,
    .moveCursorFunc = AchievementsScreen_MoveCursor,
    .itemPrintFunc = NULL,""",
     """    .items = NULL,
    .moveCursorFunc = AchievementsScreen_MoveCursor,
    .itemPrintFunc = AchievementsScreen_PrintItem, /* EDU_CONQUISTAS_VISUAL_191 */"""),
    ("""    .cursor_X = 0,
    .upText_Y = 1,""",
     """    .cursor_X = 0,
    .upText_Y = 0, /* EDU_CONQUISTAS_VISUAL_191: 5 linhas de 16 px na janela de 80 */"""),
    # 6. Buffer da linha de nivel/estado da descricao
    ("""EWRAM_DATA static u8 sAchievementsTitleBuffer[24];""",
     """EWRAM_DATA static u8 sAchievementsTitleBuffer[24];
EWRAM_DATA static u8 sAchievementsStatusBuffer[32]; /* EDU_CONQUISTAS_VISUAL_191 */"""),
    # 7. Descricao: nivel/estado colorido + 2 linhas (hint foi p/ o titulo)
    ("""static void AchievementsScreen_MoveCursor(s32 itemIndex, bool8 onInit, struct ListMenu *list)
{
    (void)onInit;
    AchievementsScreen_UpdateTrophySprites(list->scrollOffset); /* EDU_ICONE_FADA_TROFEU_19 */
    FillWindowPixelBuffer(WIN_ACHV_DESC, PIXEL_FILL(1));
    AddTextPrinterParameterized(WIN_ACHV_DESC, FONT_SMALL, Achievements_GetDescriptionLine((u8)itemIndex, 0), 8, 1, TEXT_SKIP_DRAW, NULL);
    AddTextPrinterParameterized(WIN_ACHV_DESC, FONT_SMALL, Achievements_GetDescriptionLine((u8)itemIndex, 1), 8, 14, TEXT_SKIP_DRAW, NULL);
    AddTextPrinterParameterized(WIN_ACHV_DESC, FONT_SMALL, sAchievementsHint, 8, 27, TEXT_SKIP_DRAW, NULL);
    PutWindowTilemap(WIN_ACHV_DESC);
    CopyWindowToVram(WIN_ACHV_DESC, COPYWIN_FULL);
}""",
     """static void AchievementsScreen_MoveCursor(s32 itemIndex, bool8 onInit, struct ListMenu *list)
{
    /* EDU_CONQUISTAS_VISUAL_191: cores {fundo, texto, sombra} da
       paleta propria; nivel/estado por extenso na 1a linha. */
    static const u8 sDescColors[] = {10, 2, 3};
    static const u8 sDoneColors[] = {10, 6, 3};
    static const u8 sTodoColors[] = {10, 15, 3};
    bool8 unlocked = Achievements_IsUnlocked((u8)itemIndex);

    (void)onInit;
    AchievementsScreen_UpdateTrophySprites(list->scrollOffset); /* EDU_ICONE_FADA_TROFEU_19 */
    StringCopy(sAchievementsStatusBuffer,
               Achievements_GetTierName(Achievements_GetTier((u8)itemIndex)));
    StringAppend(sAchievementsStatusBuffer,
                 unlocked ? sAchvStatusDone : sAchvStatusTodo);
    FillWindowPixelBuffer(WIN_ACHV_DESC, PIXEL_FILL(10));
    AddTextPrinterParameterized4(WIN_ACHV_DESC, FONT_SMALL, 8, 1, 0, 0,
                                 unlocked ? sDoneColors : sTodoColors,
                                 TEXT_SKIP_DRAW, sAchievementsStatusBuffer);
    AddTextPrinterParameterized4(WIN_ACHV_DESC, FONT_SMALL, 8, 14, 0, 0,
                                 sDescColors, TEXT_SKIP_DRAW,
                                 Achievements_GetDescriptionLine((u8)itemIndex, 0));
    AddTextPrinterParameterized4(WIN_ACHV_DESC, FONT_SMALL, 8, 27, 0, 0,
                                 sDescColors, TEXT_SKIP_DRAW,
                                 Achievements_GetDescriptionLine((u8)itemIndex, 1));
    PutWindowTilemap(WIN_ACHV_DESC);
    CopyWindowToVram(WIN_ACHV_DESC, COPYWIN_FULL);
}

/* EDU_CONQUISTAS_VISUAL_191: decoracao de cada linha da lista,
   desenhada pelo ListMenu antes do nome (e rola junto no scroll):
   linha fina separadora e, se concluida, um check verde a direita.
   O nome em si vai limpo, sem prefixo de nivel nem "(X)". */
static void AchievementsScreen_PrintItem(u8 windowId, u32 itemId, u8 y)
{
    FillWindowPixelRect(windowId, PIXEL_FILL(11), 24, y + 15, 184, 1);
    if (Achievements_IsUnlocked((u8)itemId))
    {
        u8 i;

        for (i = 0; i < 4; i++)
            FillWindowPixelRect(windowId, PIXEL_FILL(6),
                                190 + i, y + 7 + i, 2, 2);
        for (i = 0; i < 8; i++)
            FillWindowPixelRect(windowId, PIXEL_FILL(6),
                                194 + i, y + 10 - i, 2, 2);
    }
}

/* EDU_CONQUISTAS_VISUAL_191: fundo + moldura padrao do jogo.
   Os tiles da moldura (0x214, paleta 14) ja sao carregados por
   LoadMessageBoxAndBorderGfx no frame escolhido pelo jogador;
   aqui eles so sao desenhados em volta da tela (anel x=1/28,
   y=0/19) e na faixa separadora sob o titulo (y=3). O resto do
   tilemap recebe o padrao azul-marinho (colunas laterais x=0/29);
   as janelas sobrescrevem o miolo com os paineis. */
static void AchievementsScreen_DrawDecor(void)
{
    FillBgTilemapBufferRect(0, ACHV_BG_TILE_NUM, 0, 0, 30, 20, 15);
    FillBgTilemapBufferRect(0, 0x214 + 0, 1, 0, 1, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 1, 2, 0, 26, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 2, 28, 0, 1, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 3, 1, 1, 1, 18, 14);
    FillBgTilemapBufferRect(0, 0x214 + 5, 28, 1, 1, 18, 14);
    FillBgTilemapBufferRect(0, 0x214 + 6, 1, 19, 1, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 7, 2, 19, 26, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 8, 28, 19, 1, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 7, 2, 3, 26, 1, 14);
}"""),
    # 8. Titulo: painel dourado, texto azul, "A: VOLTAR" a direita
    ("""static void AchievementsScreen_DrawTitle(void)
{
    FillWindowPixelBuffer(WIN_ACHV_TITLE, PIXEL_FILL(1));
    AddTextPrinterParameterized(WIN_ACHV_TITLE, FONT_NORMAL, sAchievementsTitleBuffer, 8, 0, TEXT_SKIP_DRAW, NULL);
    PutWindowTilemap(WIN_ACHV_TITLE);
    CopyWindowToVram(WIN_ACHV_TITLE, COPYWIN_FULL);
}""",
     """static void AchievementsScreen_DrawTitle(void)
{
    /* EDU_CONQUISTAS_VISUAL_191: painel dourado claro, titulo azul
       e o "A: VOLTAR" a direita (saiu da caixa de descricao). */
    static const u8 sTitleColors[] = {10, 8, 3};
    static const u8 sHintColors[] = {10, 15, 3};

    FillWindowPixelBuffer(WIN_ACHV_TITLE, PIXEL_FILL(10));
    AddTextPrinterParameterized4(WIN_ACHV_TITLE, FONT_NORMAL, 8, 0, 0, 0,
                                 sTitleColors, TEXT_SKIP_DRAW,
                                 sAchievementsTitleBuffer);
    AddTextPrinterParameterized4(WIN_ACHV_TITLE, FONT_SMALL, 156, 2, 0, 0,
                                 sHintColors, TEXT_SKIP_DRAW,
                                 sAchievementsHint);
    PutWindowTilemap(WIN_ACHV_TITLE);
    CopyWindowToVram(WIN_ACHV_TITLE, COPYWIN_FULL);
}"""),
    # 9. Lista: so o nome, sem prefixo de nivel nem sufixo de estado
    ("""// Nomes pre-formatados ("B: Nome (X)"): o ListMenu imprime
// items[i].name sozinho, entao o texto ja vai pronto. BSS, montado""",
     """// Nomes da lista (so o nome da conquista): o ListMenu imprime
// items[i].name sozinho. BSS, montado"""),
    ("""    for (i = 0; i < ACHV_COUNT; i++)
    {
        StringCopy(sAchievementsListNames[i], sAchvTierPrefixes[Achievements_GetTier(i)]);
        StringAppend(sAchievementsListNames[i], Achievements_GetName(i));
        if (Achievements_IsUnlocked(i))
            StringAppend(sAchievementsListNames[i], sAchvSuffixDone);
        else
            StringAppend(sAchievementsListNames[i], sAchvSuffixTodo);
        sAchievementsListItems[i].name = sAchievementsListNames[i];
        sAchievementsListItems[i].id = i;
    }""",
     """    for (i = 0; i < ACHV_COUNT; i++)
    {
        /* EDU_CONQUISTAS_VISUAL_191: nome limpo; nivel/estado vao
           no trofeu, no check e na linha da descricao. */
        StringCopy(sAchievementsListNames[i], Achievements_GetName(i));
        sAchievementsListItems[i].name = sAchievementsListNames[i];
        sAchievementsListItems[i].id = i;
    }"""),
    # 10. Init: paleta propria + tile de fundo + decoracao; trofeus na
    #     nova geometria da lista (top 4, linhas de 16 px)
    ("""        InitWindows(sAchievementsScreenWindowTemplates);
        DeactivateAllTextPrinters();
        LoadMessageBoxAndBorderGfx();
        AchievementsScreen_BuildTitle();""",
     """        InitWindows(sAchievementsScreenWindowTemplates);
        DeactivateAllTextPrinters();
        LoadMessageBoxAndBorderGfx();
        /* EDU_CONQUISTAS_VISUAL_191: paleta propria por cima da
           message_box (paleta 15) + tile de fundo + moldura. */
        LoadPalette(sAchievementsPalette, BG_PLTT_ID(15), PLTT_SIZE_4BPP);
        LoadBgTiles(0, sAchievementsBgTile, sizeof(sAchievementsBgTile),
                    ACHV_BG_TILE_NUM);
        AchievementsScreen_DrawDecor();
        AchievementsScreen_BuildTitle();"""),
    ("""        /* EDU_ICONE_FADA_TROFEU_19: trofeus das 5 linhas (janela em 16,24; icone
           em x=24..40, centro 32; linha i comeca em
           y=25+i*alturaDaFonte). */
        {
            u8 i;
            u8 rowHeight = GetFontAttribute(FONT_NORMAL,
                                            FONTATTR_MAX_LETTER_HEIGHT);

            for (i = 0; i < 5; i++)
                sAchievementsTrophySpriteIds[i] =
                    Achievements_CreateTrophySprite(
                        32, 33 + i * rowHeight, FALSE);""",
     """        /* EDU_ICONE_FADA_TROFEU_19: trofeus das 5 linhas (janela em
           16,32; icone em x=24..40, centro 32; linha i comeca em
           y=32+i*alturaDaFonte, centro y=40+i*16). */
        {
            u8 i;
            u8 rowHeight = GetFontAttribute(FONT_NORMAL,
                                            FONTATTR_MAX_LETTER_HEIGHT);

            for (i = 0; i < 5; i++)
                sAchievementsTrophySpriteIds[i] =
                    Achievements_CreateTrophySprite(
                        32, 40 + i * rowHeight, FALSE);"""),
    # 11. O bug do trofeu invisivel: ligar os sprites (OBJ)
    ("""    case 3:
        ShowBg(0);""",
     """    case 3:
        /* EDU_CONQUISTAS_VISUAL_191: sem OBJ_ON os trofeus (sprites)
           nao aparecem - o DISPCNT foi zerado no case 0 e so o BG0
           era religado. Mesmo padrao da Pokedex. */
        SetGpuReg(REG_OFFSET_DISPCNT,
                  DISPCNT_OBJ_ON | DISPCNT_OBJ_1D_MAP);
        ShowBg(0);"""),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    texts = {}
    for rel in (TARGET, TARGET_CORE):
        with open(os.path.join(args.repo, rel), "r",
                  encoding="utf-8") as f:
            texts[rel] = f.read()

    applied = skipped = 0
    for rel, edits in ((TARGET, EDITS), (TARGET_CORE, EDITS_CORE)):
        text = texts[rel]
        for old, new in edits:
            if new in text:
                skipped += 1
            elif old in text:
                if text.count(old) != 1:
                    print("ERRO: bloco ambiguo (%d ocorrencias): %r"
                          % (text.count(old), old[:60]))
                    return 1
                text = text.replace(old, new)
                applied += 1
            else:
                print("ERRO: bloco nao encontrado (estado inesperado): %r"
                      % old[:60])
                return 1
        texts[rel] = text

    if applied == 0:
        print("SKIP: visual das conquistas ja aplicado (%d blocos)" % skipped)
        return 0
    if args.check:
        print("CHECK: %d blocos mudariam, %d ja aplicados"
              % (applied, skipped))
        return 1
    if args.dry_run:
        print("DRY-RUN: %d blocos aplicariam, %d ja aplicados"
              % (applied, skipped))
        return 0
    for rel, text in texts.items():
        with open(os.path.join(args.repo, rel), "w",
                  encoding="utf-8") as f:
            f.write(text)
    print("OK: %d blocos aplicados, %d ja estavam (%s + %s)"
          % (applied, skipped, TARGET, TARGET_CORE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
