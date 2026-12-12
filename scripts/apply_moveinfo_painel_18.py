#!/usr/bin/env python3
r"""Painel de info do golpe na batalha (1.8) -- porte da Soul Gold.

O menu de golpes mostra PP e TIPO (ja existe) e ganha um botao
"L INFO DO GOLPE" na borda esquerda; apertar L abre a caixa de
detalhe do golpe (CAT com icone / PWR / ACC + descricao). Decisoes
do Eduardo (2026-12-11 00:59 BRT): versao 1.8; botao em pt-BR
("INFO DO GOLPE" sem o "DO": nao cabe nos 40 px da janela, ver
teste); L tambem fecha a caixa (alem de A/B/START).

O que faz (9 edicoes em 4 arquivos):
  E1  include/constants/battle.h: B_WIN_MOVE_INFO = 25.
  E2a src/battle_bg.c: template da janela do botao (5x4 tiles, left 0,
      top 50, pal 5, baseBlock 0x03C0) no array padrao.
  E2b src/battle_bg.c: idem no array da Battle Arena.
  E3a src/battle_message.c: texto da janela do botao (fill 0xE,
      FONT_NARROW, cores dinamicas da descricao) na tabela normal.
  E3b src/battle_message.c: idem na tabela da Arena.
  E4a src/battle_controller_player.c: forward declarations das 3
      funcoes novas.
  E4b src/battle_controller_player.c: icones CAT 8x8 + Show/Hide do
      botao + icone por categoria, antes de HandleInputChooseMove.
  E4c src/battle_controller_player.c: gatilho START -> L no handler
      (abre com L, fecha com L/A/B/START; esconde o botao ao abrir
      a caixa e mostra de volta ao fechar).
  E4d src/battle_controller_player.c: mostra o botao ao abrir o menu
      de golpes (InitMoveSelectionsVarsAndStrings).
  E4e src/battle_controller_player.c: MegaQuestionShow esconde o
      botao (a pergunta usa a janela 24, que cobre as celulas dele).
  E4f src/battle_controller_player.c: MegaQuestionHide mostra o
      botao de volta.

Geometria (medida na arvore, ver teste): com o menu aberto o BG0
esta rolado para DISPLAY_HEIGHT * 2 (320), entao a linha R do
tilemap aparece na tela em y = R*8 - 320. Botao: linhas 50-53 ->
y 80-112, x 0-40 (nao toca o mon do jogador, centrado em (72,80),
x 40-104; nao toca o painel PP/TIPO, x 168+). Caixa de detalhe
(janela 24): linhas 47-52 -> y 56-104, x 8-152 -- COBRE o botao
em x 8-40 / y 80-104; por isso o botao some ao abrir a caixa
(E4c/E4e) e volta ao fechar (E4c/E4f). O menu fecha sozinho por
rolagem do BG0 (o botao some junto, sem precisar esconder no B/A).
baseBlock 0x03C0: a descricao (0x0350, 18x6=108 tiles) termina em
0x03BC; o botao usa 20 tiles (0x03C0-0x03D4), sem colisao. A janela
e SEM moldura: com moldura o interior teria 24 px e a 1a linha
(glifo L de 16 px + " INFO" = 38 px) nao caberia; sem moldura os
40 px bastam (38 <= 40, "GOLPE" 25 <= 40).

Categoria (Gen III, por tipo; sem split fisico/especial): power 0
-> status; tipos fisicos Normal, Fighting, Flying, Poison, Ground,
Rock, Bug, Ghost, Steel; o resto (incl. Fada, que entra na 1.9)
-> especial. PWR/ACC mostram "-" quando < 2 (vanilla; ex.: Growl
mostra "PWR: -", como na Soul Gold). Os rotulos voltam a PWR:/ACC:
(a arvore atual tem FOR:/PREC: de uma traducao; o desenho aprovado
usa PWR:/ACC:, igual ao painel PP/TYPE/ em ingles e aos nomes de
golpes em ingles -- se o Eduardo preferir FOR:/PREC:, e 1 linha
no NEW_DESC abaixo e os CLEAR_TO continuam os mesmos).

Nao conflita com: item 5 da 1.6 opcao C (cores vivem nas janelas
de nome do golpe; a caixa usa a janela 24 e nao toca nelas);
1.7.4 msgbox (outro template, outra regiao); Mega (o toggle de
START da Fatia 2 fica no START -- o L so abre a caixa -- e a
pergunta da Mega ganha os ganchos E4e/E4f); tutor, save, Fada.

Uso: apply_moveinfo_painel_18.py --repo DIR [--dry-run] [--check]
  --repo: raiz da arvore do projeto (contem src/, include/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Os ganchos da Mega (E4e/E4f) sao CONDICIONAIS: se a
pergunta da Mega nao estiver na arvore, sao pulados com aviso
(a 1.8 tem a Mega da 1.7.x, entao no chain eles DEVEM aplicar --
o builder confere o log); se o marcador estiver presente mas a
ancora nao casar, e FAIL. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_MOVEINFO_PAINEL_18"
MEGA_MARKER = "EDU_MEGA_QUESTION_173"

# ------------------------------------------------------------------
# Icones CAT 8x8, 4bpp, 32 bytes cada (8 linhas x 4 bytes). Nibble
# baixo = pixel da esquerda; indice 0 = transparente no blit
# (BlitBitmapRectToWindow usa colorKey 0). Paleta 5
# (graphics/battle_interface/text.pal): 3 laranja (255,164,98),
# 4 marrom (131,82,49), 11 cinza (131,131,131), 12 cinza escuro
# (74,74,74), 14 branco (255,255,255), 15 cinza-claro (213,213,205).
# ------------------------------------------------------------------
ICON_PHYSICAL = [
    0x44, 0x44, 0x44, 0x44,
    0x34, 0x33, 0x33, 0x43,
    0x34, 0xE3, 0x3E, 0x43,
    0x34, 0xEE, 0xEE, 0x43,
    0x34, 0xEE, 0xEE, 0x43,
    0x34, 0xE3, 0x3E, 0x43,
    0x34, 0x33, 0x33, 0x43,
    0x44, 0x44, 0x44, 0x44,
]
ICON_SPECIAL = [
    0xBB, 0xBB, 0xBB, 0xBB,
    0xFB, 0xFF, 0xFF, 0xBF,
    0xFB, 0xBF, 0xFB, 0xBF,
    0xFB, 0xEB, 0xBE, 0xBF,
    0xFB, 0xEB, 0xBE, 0xBF,
    0xFB, 0xBF, 0xFB, 0xBF,
    0xFB, 0xFF, 0xFF, 0xBF,
    0xBB, 0xBB, 0xBB, 0xBB,
]
ICON_STATUS = [
    0xFF, 0xFF, 0xFF, 0xFF,
    0xBF, 0xBB, 0xBB, 0xFB,
    0xBF, 0xFB, 0xBF, 0xFB,
    0xBF, 0xCF, 0xFC, 0xFB,
    0xBF, 0xCF, 0xFC, 0xFB,
    0xBF, 0xFB, 0xBF, 0xFB,
    0xBF, 0xBB, 0xBB, 0xFB,
    0xFF, 0xFF, 0xFF, 0xFF,
]

# Desenho esperado (para o teste decodificar e conferir):
# fisico: borda 4, fundo 3, cruz 14. especial: borda 11, fundo 15,
# anel 11, centro 14. status: borda 15, fundo 11, anel 15, centro 12.
ICON_PHYSICAL_ROWS = [
    [4, 4, 4, 4, 4, 4, 4, 4],
    [4, 3, 3, 3, 3, 3, 3, 4],
    [4, 3, 3, 14, 14, 3, 3, 4],
    [4, 3, 14, 14, 14, 14, 3, 4],
    [4, 3, 14, 14, 14, 14, 3, 4],
    [4, 3, 3, 14, 14, 3, 3, 4],
    [4, 3, 3, 3, 3, 3, 3, 4],
    [4, 4, 4, 4, 4, 4, 4, 4],
]
ICON_SPECIAL_ROWS = [
    [11, 11, 11, 11, 11, 11, 11, 11],
    [11, 15, 15, 15, 15, 15, 15, 11],
    [11, 15, 15, 11, 11, 15, 15, 11],
    [11, 15, 11, 14, 14, 11, 15, 11],
    [11, 15, 11, 14, 14, 11, 15, 11],
    [11, 15, 15, 11, 11, 15, 15, 11],
    [11, 15, 15, 15, 15, 15, 15, 11],
    [11, 11, 11, 11, 11, 11, 11, 11],
]
ICON_STATUS_ROWS = [
    [15, 15, 15, 15, 15, 15, 15, 15],
    [15, 11, 11, 11, 11, 11, 11, 15],
    [15, 11, 11, 15, 15, 11, 11, 15],
    [15, 11, 15, 12, 12, 15, 11, 15],
    [15, 11, 15, 12, 12, 15, 11, 15],
    [15, 11, 11, 15, 15, 11, 11, 15],
    [15, 11, 11, 11, 11, 11, 11, 15],
    [15, 15, 15, 15, 15, 15, 15, 15],
]


def _icon_c(name, rows):
    lines = []
    for row in rows:
        byts = []
        for i in range(0, 8, 2):
            byts.append("0x%02X" % ((row[i + 1] << 4) | row[i]))
        lines.append("    " + ", ".join(byts) + ",")
    return ("static const u8 %s[32] =\n{\n" % name
            + "\n".join(lines) + "\n};\n")


NEW_FUNCTIONS = (
    "/* === " + MARKER + " START === */\n"
    "// Painel de info do golpe na batalha (1.8, porte da Soul Gold).\n"
    "// Botao \"L INFO DO GOLPE\" na borda esquerda do menu de golpes\n"
    "// (janela B_WIN_MOVE_INFO) + caixa de detalhe com CAT/PWR/ACC ao\n"
    "// apertar L. Decisoes do Eduardo (2026-12-11 00:59 BRT): 1.8;\n"
    "// botao em pt-BR (\"INFO DO GOLPE\" sem o \"DO\": nao cabe nos\n"
    "// 40 px da janela); L tambem fecha a caixa (alem de A/B/START).\n"
    "// O botao some quando a caixa de detalhe abre (a janela 24 cobre\n"
    "// as celulas dele) e volta quando ela fecha; some junto com o\n"
    "// menu porque o BG0 rola para outra pagina (nao precisa esconder\n"
    "// no B/A). A pergunta da Mega usa a mesma janela 24:\n"
    "// MegaQuestionShow esconde o botao e MegaQuestionHide mostra de\n"
    "// volta (ganchos no fim deste arquivo).\n"
    + _icon_c("sEduMoveInfoIconPhysical", ICON_PHYSICAL_ROWS)
    + "\n"
    + _icon_c("sEduMoveInfoIconSpecial", ICON_SPECIAL_ROWS)
    + "\n"
    + _icon_c("sEduMoveInfoIconStatus", ICON_STATUS_ROWS)
    + "\n"
    + "static const u8 *EduMoveInfoCategoryIcon(u16 move)\n"
    + "{\n"
    + "    if (gBattleMoves[move].power == 0)\n"
    + "        return sEduMoveInfoIconStatus;\n"
    + "    switch (gBattleMoves[move].type)\n"
    + "    {\n"
    + "    case TYPE_NORMAL:\n"
    + "    case TYPE_FIGHTING:\n"
    + "    case TYPE_FLYING:\n"
    + "    case TYPE_POISON:\n"
    + "    case TYPE_GROUND:\n"
    + "    case TYPE_ROCK:\n"
    + "    case TYPE_BUG:\n"
    + "    case TYPE_GHOST:\n"
    + "    case TYPE_STEEL:\n"
    + "        return sEduMoveInfoIconPhysical;\n"
    + "    default:\n"
    + "        return sEduMoveInfoIconSpecial;\n"
    + "    }\n"
    + "}\n"
    + "\n"
    + "static void EduMoveInfoButtonShow(void)\n"
    + "{\n"
    + "    static const u8 sText_MoveInfoButton[] = _(\"{L_BUTTON}{FONT_NARROW} INFO\\nGOLPE\");\n"
    + "    FillWindowPixelBuffer(B_WIN_MOVE_INFO, PIXEL_FILL(0xE));\n"
    + "    BattlePutTextOnWindow(sText_MoveInfoButton, B_WIN_MOVE_INFO);\n"
    + "    CopyWindowToVram(B_WIN_MOVE_INFO, COPYWIN_FULL);\n"
    + "}\n"
    + "\n"
    + "static void EduMoveInfoButtonHide(void)\n"
    + "{\n"
    + "    FillWindowPixelBuffer(B_WIN_MOVE_INFO, PIXEL_FILL(0));\n"
    + "    ClearStdWindowAndFrame(B_WIN_MOVE_INFO, FALSE);\n"
    + "    CopyWindowToVram(B_WIN_MOVE_INFO, COPYWIN_GFX);\n"
    + "}\n"
    + "/* === " + MARKER + " END === */\n"
    + "\n"
)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

# ------------------------------------------------------------------
# Ancoras. OLD_DESC tem 2 variantes: a do pin (PWR:/ACC:) e a da
# arvore atual (FOR:/PREC:, traducao aplicada antes da 1.7.3 -- ver
# tree-gate da pergunta da Mega). O NEW e o mesmo nas duas.
# ------------------------------------------------------------------

BATTLE_H_OLD = "#define B_WIN_MOVE_DESCRIPTION   24\n"

BATTLE_H_NEW = (
    "#define B_WIN_MOVE_DESCRIPTION   24\n"
    "#define B_WIN_MOVE_INFO          25 // \"L INFO DO GOLPE\" button (1.8)\n"
)

MOVE_INFO_TEMPLATE = (
    "    [B_WIN_MOVE_INFO] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 0,\n"
    "        .tilemapTop = 50,\n"
    "        .width = 5,\n"
    "        .height = 4,\n"
    "        .paletteNum = 5,\n"
    "        .baseBlock = 0x03c0,\n"
    "    },\n"
)

DESC_TEMPLATE = (
    "    [B_WIN_MOVE_DESCRIPTION] = {\n"
    "        .bg = 0,\n"
    "        .tilemapLeft = 1,\n"
    "        .tilemapTop = 47,\n"
    "        .width = 18,\n"
    "        .height = 6,\n"
    "        .paletteNum = 5,\n"
    "        .baseBlock = 0x0350,\n"
    "    },\n"
)

# O fim de cada array e diferente (o padrao e seguido pelo array da
# Arena; o da Arena, pela tabela de ponteiros) -- e o que distingue
# as duas ocorrencias da entrada da descricao.
BG_STD_OLD = (
    DESC_TEMPLATE
    + "    DUMMY_WIN_TEMPLATE\n"
    + "};\n"
    + "\n"
    + "static const struct WindowTemplate sBattleArenaWindowTemplates[] =\n"
)

BG_STD_NEW = (
    DESC_TEMPLATE
    + MOVE_INFO_TEMPLATE
    + "    DUMMY_WIN_TEMPLATE\n"
    + "};\n"
    + "\n"
    + "static const struct WindowTemplate sBattleArenaWindowTemplates[] =\n"
)

BG_ARENA_OLD = (
    DESC_TEMPLATE
    + "    DUMMY_WIN_TEMPLATE\n"
    + "};\n"
    + "\n"
    + "const struct WindowTemplate * const gBattleWindowTemplates[] =\n"
)

BG_ARENA_NEW = (
    DESC_TEMPLATE
    + MOVE_INFO_TEMPLATE
    + "    DUMMY_WIN_TEMPLATE\n"
    + "};\n"
    + "\n"
    + "const struct WindowTemplate * const gBattleWindowTemplates[] =\n"
)

MOVE_INFO_TEXTINFO = (
    "    [B_WIN_MOVE_INFO] = {\n"
    "        .fillValue = PIXEL_FILL(0xE),\n"
    "        .fontId = FONT_NARROW,\n"
    "        .x = 0,\n"
    "        .y = 1,\n"
    "        .letterSpacing = 0,\n"
    "        .lineSpacing = 0,\n"
    "        .speed = 0,\n"
    "        .fgColor = TEXT_DYNAMIC_COLOR_4,\n"
    "        .bgColor = TEXT_DYNAMIC_COLOR_5,\n"
    "        .shadowColor = TEXT_DYNAMIC_COLOR_6,\n"
    "    },\n"
)

DESC_TEXTINFO = (
    "    [B_WIN_MOVE_DESCRIPTION] = {\n"
    "        .fillValue = PIXEL_FILL(0xE),\n"
    "        .fontId = FONT_NARROW,\n"
    "        .x = 0,\n"
    "        .y = 1,\n"
    "        .letterSpacing = 0,\n"
    "        .lineSpacing = 0,\n"
    "        .speed = 0,\n"
    "        .fgColor = TEXT_DYNAMIC_COLOR_4,\n"
    "        .bgColor = TEXT_DYNAMIC_COLOR_5,\n"
    "        .shadowColor = TEXT_DYNAMIC_COLOR_6,\n"
    "    },\n"
)

MSG_NORMAL_OLD = (
    DESC_TEXTINFO
    + "};\n"
    + "\n"
    + "static const struct BattleWindowText sTextOnWindowsInfo_Arena[] =\n"
)

MSG_NORMAL_NEW = (
    DESC_TEXTINFO
    + MOVE_INFO_TEXTINFO
    + "};\n"
    + "\n"
    + "static const struct BattleWindowText sTextOnWindowsInfo_Arena[] =\n"
)

MSG_ARENA_OLD = (
    DESC_TEXTINFO
    + "};\n"
    + "\n"
    + "static const struct BattleWindowText *const sBattleTextOnWindowsInfo[] =\n"
)

MSG_ARENA_NEW = (
    DESC_TEXTINFO
    + MOVE_INFO_TEXTINFO
    + "};\n"
    + "\n"
    + "static const struct BattleWindowText *const sBattleTextOnWindowsInfo[] =\n"
)

FWD_DECL_OLD = "static void HandleInputChooseMove(void);\n"

FWD_DECL_NEW = (
    "static void HandleInputChooseMove(void);\n"
    "static void EduMoveInfoButtonShow(void);\n"
    "static void EduMoveInfoButtonHide(void);\n"
    "static const u8 *EduMoveInfoCategoryIcon(u16 move);\n"
)

DEF_ANCHOR = "static void HandleInputChooseMove(void)\n{\n"

# Bloco do submenu no handler (pin, linhas ~627-645). O toggle da
# Mega da Fatia 2 fica ANTES do ramo A (nao e tocado); o gancho da
# pergunta da Mega fica NO ramo A (nao e tocado). So este bloco muda:
# START deixa de abrir a caixa (o START passa a ser so o toggle da
# Mega) e o L abre E fecha.
SUBMENU_OLD = (
    "    if (sDescriptionSubmenu)\n"
    "    {\n"
    "        if (JOY_NEW(START_BUTTON) || JOY_NEW(A_BUTTON) || JOY_NEW(B_BUTTON))\n"
    "        {\n"
    "            sDescriptionSubmenu = FALSE;\n"
    "            FillWindowPixelBuffer(B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0));\n"
    "            ClearStdWindowAndFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
    "            CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_GFX);\n"
    "            PlaySE(SE_SELECT);\n"
    "            MoveSelectionDisplayPpNumber();\n"
    "            MoveSelectionDisplayMoveType();\n"
    "        }\n"
    "    }\n"
    "    else if (JOY_NEW(START_BUTTON)) //AdditionalBattleInfo\n"
    "    {\n"
    "        sDescriptionSubmenu = TRUE;\n"
    "        MoveSelectionDisplayMoveDescription();\n"
    "    }\n"
)

SUBMENU_NEW = (
    "    if (sDescriptionSubmenu)\n"
    "    {\n"
    "        if (JOY_NEW(L_BUTTON) || JOY_NEW(START_BUTTON) || JOY_NEW(A_BUTTON) || JOY_NEW(B_BUTTON))\n"
    "        {\n"
    "            sDescriptionSubmenu = FALSE;\n"
    "            FillWindowPixelBuffer(B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0));\n"
    "            ClearStdWindowAndFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
    "            CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_GFX);\n"
    "            PlaySE(SE_SELECT);\n"
    "            MoveSelectionDisplayPpNumber();\n"
    "            MoveSelectionDisplayMoveType();\n"
    "            EduMoveInfoButtonShow();\n"
    "        }\n"
    "    }\n"
    "    else if (JOY_NEW(L_BUTTON)) //AdditionalBattleInfo\n"
    "    {\n"
    "        EduMoveInfoButtonHide();\n"
    "        sDescriptionSubmenu = TRUE;\n"
    "        MoveSelectionDisplayMoveDescription();\n"
    "    }\n"
)

INIT_OLD = (
    "void InitMoveSelectionsVarsAndStrings(void)\n"
    "{\n"
    "    MoveSelectionDisplayMoveNames();\n"
    "    gMultiUsePlayerCursor = 0xFF;\n"
    "    MoveSelectionCreateCursorAt(gMoveSelectionCursor[gActiveBattler], 0);\n"
    "    MoveSelectionDisplayPpString();\n"
    "    MoveSelectionDisplayPpNumber();\n"
    "    MoveSelectionDisplayMoveType();\n"
    "}\n"
)

INIT_NEW = (
    "void InitMoveSelectionsVarsAndStrings(void)\n"
    "{\n"
    "    MoveSelectionDisplayMoveNames();\n"
    "    gMultiUsePlayerCursor = 0xFF;\n"
    "    MoveSelectionCreateCursorAt(gMoveSelectionCursor[gActiveBattler], 0);\n"
    "    MoveSelectionDisplayPpString();\n"
    "    MoveSelectionDisplayPpNumber();\n"
    "    MoveSelectionDisplayMoveType();\n"
    "    EduMoveInfoButtonShow();\n"
    "}\n"
)


def _desc_old(pwr_label, acc_label):
    return (
        "static void MoveSelectionDisplayMoveDescription(void)\n"
        "{\n"
        "    struct ChooseMoveStruct *moveInfo = (struct ChooseMoveStruct*)(&gBattleBufferA[gActiveBattler][4]);\n"
        "    u16 move = moveInfo->moves[gMoveSelectionCursor[gActiveBattler]];\n"
        "    u16 pwr = gBattleMoves[move].power;\n"
        "    u16 acc = gBattleMoves[move].accuracy;\n"
        "    s16 pri = gBattleMoves[move].priority;\n"
        "    u8 pwr_num[3], acc_num[3], pri_num[3], i;\n"
        "    u8 pwr_desc[7] = _(\"" + pwr_label + "\");\n"
        "    u8 acc_desc[7] = _(\"" + acc_label + "\");\n"
        "    u8 pri_desc[7] = _(\"PRI: \");\n"
        "    u8 pwr_start[] = _(\"{CLEAR_TO 0x03}\");\n"
        "    u8 acc_start[] = _(\"{CLEAR_TO 0x38}\");\n"
        "    u8 pri_start[] = _(\"{CLEAR_TO 0x6D}\");\n"
        "    LoadMessageBoxAndBorderGfx();\n"
        "    DrawStdWindowFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
        "    if (pwr < 2)\n"
        "        StringCopy(pwr_num, gText_BattleSwitchWhich5);\n"
        "    else\n"
        "        ConvertIntToDecimalStringN(pwr_num, pwr, STR_CONV_MODE_LEFT_ALIGN, 3);\n"
        "    if (acc < 2)\n"
        "        StringCopy(acc_num, gText_BattleSwitchWhich5);\n"
        "    else\n"
        "        ConvertIntToDecimalStringN(acc_num, acc, STR_CONV_MODE_LEFT_ALIGN, 3);\n"
        "    ConvertIntToDecimalStringN(pri_num, pri, STR_CONV_MODE_LEFT_ALIGN, 2);\n"
        "    StringCopy(gDisplayedStringBattle, pwr_start);\n"
        "    StringAppend(gDisplayedStringBattle, pwr_desc);\n"
        "    StringAppend(gDisplayedStringBattle, pwr_num);\n"
        "    StringAppend(gDisplayedStringBattle, acc_start);\n"
        "    StringAppend(gDisplayedStringBattle, acc_desc);\n"
        "    StringAppend(gDisplayedStringBattle, acc_num);\n"
        "    StringAppend(gDisplayedStringBattle, pri_start);\n"
        "    StringAppend(gDisplayedStringBattle, pri_desc);\n"
        "    StringAppend(gDisplayedStringBattle, pri_num);\n"
        "    StringAppend(gDisplayedStringBattle, gText_NewLine);\n"
        "    StringAppend(gDisplayedStringBattle, gMoveDescriptionPointers[move -1]);\n"
        "    BattlePutTextOnWindow(gDisplayedStringBattle, B_WIN_MOVE_DESCRIPTION);\n"
        "    CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_FULL);\n"
        "}\n"
    )


OLD_DESC_PIN = _desc_old("PWR: ", "ACC: ")
OLD_DESC_TREE = _desc_old("FOR: ", "PREC: ")

# 1a linha: "CAT: " (21 px) + icone 8x8 em (25,4) + "PWR: n" a
# partir de 0x23 (35 px) + "ACC: n" a partir de 0x4E (78 px).
# Pior caso: PWR: 120 termina em 35+36=71 (< 78); ACC: 100 termina
# em 78+36=114 (< 144, a janela tem 18 tiles). pwr_num/acc_num [4]:
# 3 digitos + EOS (a vanilla usava [3], estouro de 1 byte).
NEW_DESC = (
    "static void MoveSelectionDisplayMoveDescription(void)\n"
    "{\n"
    "    struct ChooseMoveStruct *moveInfo = (struct ChooseMoveStruct*)(&gBattleBufferA[gActiveBattler][4]);\n"
    "    u16 move = moveInfo->moves[gMoveSelectionCursor[gActiveBattler]];\n"
    "    u16 pwr = gBattleMoves[move].power;\n"
    "    u16 acc = gBattleMoves[move].accuracy;\n"
    "    u8 pwr_num[4], acc_num[4];\n"
    "    u8 cat_desc[7] = _(\"CAT: \");\n"
    "    u8 pwr_desc[7] = _(\"PWR: \");\n"
    "    u8 acc_desc[7] = _(\"ACC: \");\n"
    "    u8 pwr_start[] = _(\"{CLEAR_TO 0x23}\");\n"
    "    u8 acc_start[] = _(\"{CLEAR_TO 0x4E}\");\n"
    "    const u8 *cat_icon;\n"
    "    LoadMessageBoxAndBorderGfx();\n"
    "    DrawStdWindowFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
    "    if (pwr < 2)\n"
    "        StringCopy(pwr_num, gText_BattleSwitchWhich5);\n"
    "    else\n"
    "        ConvertIntToDecimalStringN(pwr_num, pwr, STR_CONV_MODE_LEFT_ALIGN, 3);\n"
    "    if (acc < 2)\n"
    "        StringCopy(acc_num, gText_BattleSwitchWhich5);\n"
    "    else\n"
    "        ConvertIntToDecimalStringN(acc_num, acc, STR_CONV_MODE_LEFT_ALIGN, 3);\n"
    "    StringCopy(gDisplayedStringBattle, cat_desc);\n"
    "    StringAppend(gDisplayedStringBattle, pwr_start);\n"
    "    StringAppend(gDisplayedStringBattle, pwr_desc);\n"
    "    StringAppend(gDisplayedStringBattle, pwr_num);\n"
    "    StringAppend(gDisplayedStringBattle, acc_start);\n"
    "    StringAppend(gDisplayedStringBattle, acc_desc);\n"
    "    StringAppend(gDisplayedStringBattle, acc_num);\n"
    "    StringAppend(gDisplayedStringBattle, gText_NewLine);\n"
    "    StringAppend(gDisplayedStringBattle, gMoveDescriptionPointers[move -1]);\n"
    "    BattlePutTextOnWindow(gDisplayedStringBattle, B_WIN_MOVE_DESCRIPTION);\n"
    "    cat_icon = EduMoveInfoCategoryIcon(move);\n"
    "    BlitBitmapRectToWindow(B_WIN_MOVE_DESCRIPTION, cat_icon, 0, 0, 8, 8, 25, 4, 8, 8);\n"
    "    CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_FULL);\n"
    "}\n"
)

# Ganchos da Mega (condicionais). A ancora do Show e a linha do
# sText_MegaNo: nenhuma das correcoes da 1.7.4 (pp/lado/limpar)
# toca nela (o limpar insere o Fill DEPOIS dela). A ancora do Hide
# e o bloco de 5 linhas sem o PlaySE no meio (o ramo de fechar o
# submenu tem PlaySE entre o Copy e o PpNumber, entao nao casa).
MEGA_SHOW_OLD = "    static const u8 sText_MegaNo[] = _(\"  Nao\");\n"
MEGA_SHOW_NEW = (
    "    static const u8 sText_MegaNo[] = _(\"  Nao\");\n"
    "    EduMoveInfoButtonHide();\n"
)
MEGA_HIDE_OLD = (
    "    FillWindowPixelBuffer(B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0));\n"
    "    ClearStdWindowAndFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
    "    CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_GFX);\n"
    "    MoveSelectionDisplayPpNumber();\n"
    "    MoveSelectionDisplayMoveType();\n"
)
MEGA_HIDE_NEW = (
    "    FillWindowPixelBuffer(B_WIN_MOVE_DESCRIPTION, PIXEL_FILL(0));\n"
    "    ClearStdWindowAndFrame(B_WIN_MOVE_DESCRIPTION, FALSE);\n"
    "    CopyWindowToVram(B_WIN_MOVE_DESCRIPTION, COPYWIN_GFX);\n"
    "    MoveSelectionDisplayPpNumber();\n"
    "    MoveSelectionDisplayMoveType();\n"
    "    EduMoveInfoButtonShow();\n"
)

BATTLE_H_REL = "include/constants/battle.h"
BG_REL = "src/battle_bg.c"
MSG_REL = "src/battle_message.c"
PLAYER_REL = "src/battle_controller_player.c"

# (arquivo, rotulo, old, new, applied_check). old pode ser lista de
# alternativas (tenta em ordem; exatamente 1 ocorrencia de uma delas).
# applied_check: string cuja presenca significa 'ja aplicado' (para
# insercoes, onde o new contem o old, e para os templates/textos,
# cujo new e igual nos dois arrays/tabelas -- o contexto desambigua).
EDITS = [
    (BATTLE_H_REL, "B_WIN_MOVE_INFO = 25", BATTLE_H_OLD, BATTLE_H_NEW, None),
    (BG_REL, "template padrao B_WIN_MOVE_INFO", BG_STD_OLD, BG_STD_NEW, BG_STD_NEW),
    (BG_REL, "template arena B_WIN_MOVE_INFO", BG_ARENA_OLD, BG_ARENA_NEW, BG_ARENA_NEW),
    (MSG_REL, "texto normal B_WIN_MOVE_INFO", MSG_NORMAL_OLD, MSG_NORMAL_NEW, MSG_NORMAL_NEW),
    (MSG_REL, "texto arena B_WIN_MOVE_INFO", MSG_ARENA_OLD, MSG_ARENA_NEW, MSG_ARENA_NEW),
    (PLAYER_REL, "forward declarations", FWD_DECL_OLD, FWD_DECL_NEW, None),
    (PLAYER_REL, "funcoes novas antes de HandleInputChooseMove",
     DEF_ANCHOR, NEW_FUNCTIONS + DEF_ANCHOR, MARKER),
    (PLAYER_REL, "submenu START -> L", SUBMENU_OLD, SUBMENU_NEW, None),
    (PLAYER_REL, "mostrar botao ao abrir o menu", INIT_OLD, INIT_NEW, None),
    (PLAYER_REL, "descricao CAT/PWR/ACC + icone",
     [OLD_DESC_PIN, OLD_DESC_TREE], NEW_DESC,
     "u8 cat_desc[7] = _(\"CAT: \");"),
]

MEGA_EDITS = [
    (PLAYER_REL, "MegaQuestionShow esconde o botao",
     MEGA_SHOW_OLD, MEGA_SHOW_NEW),
    (PLAYER_REL, "MegaQuestionHide mostra o botao",
     MEGA_HIDE_OLD, MEGA_HIDE_NEW),
]

def apply_edit(text, old, new, label, applied_check=None):
    """Aplica uma edicao. Retorna (novo_texto, status).

    status: 'applied' (trocou), 'skip' (ja estava), 'fail'.
    old pode ser lista de alternativas (tenta em ordem).
    applied_check: string cuja presenca significa 'ja aplicado'
    (para insercoes, onde o new contem o old).
    """
    if applied_check is not None and applied_check in text:
        return text, "skip"
    if applied_check is None and new in text:
        return text, "skip"
    olds = old if isinstance(old, list) else [old]
    for candidate in olds:
        if text.count(candidate) == 1:
            return text.replace(candidate, new, 1), "applied"
    return text, "fail"


def load_all(repo):
    files = {}
    for rel in (BATTLE_H_REL, BG_REL, MSG_REL, PLAYER_REL):
        files[rel] = read_text(repo + "/" + rel)
    return files


def core_status(files):
    """Retorna (applied, pending, partial): listas de rotulos."""
    applied, pending, partial = [], [], []
    # (rel, rotulo, new, olds, insert?) -- insert=True quando o new
    # contem o old (forward decls, bloco de funcoes novas): ai
    # 'applied' e so new in body, sem exigir old ausente.
    checks = [
        (BATTLE_H_REL, "B_WIN_MOVE_INFO = 25",
         BATTLE_H_NEW, [BATTLE_H_OLD], True),
        (BG_REL, "template padrao B_WIN_MOVE_INFO",
         MOVE_INFO_TEMPLATE, [BG_STD_OLD], False),
        (BG_REL, "template arena B_WIN_MOVE_INFO",
         MOVE_INFO_TEMPLATE, [BG_ARENA_OLD], False),
        (MSG_REL, "texto normal B_WIN_MOVE_INFO",
         MOVE_INFO_TEXTINFO, [MSG_NORMAL_OLD], False),
        (MSG_REL, "texto arena B_WIN_MOVE_INFO",
         MOVE_INFO_TEXTINFO, [MSG_ARENA_OLD], False),
        (PLAYER_REL, "forward declarations",
         FWD_DECL_NEW, [FWD_DECL_OLD], True),
        (PLAYER_REL, "funcoes novas antes de HandleInputChooseMove",
         MARKER, [DEF_ANCHOR], True),
        (PLAYER_REL, "submenu START -> L",
         SUBMENU_NEW, [SUBMENU_OLD], False),
        (PLAYER_REL, "mostrar botao ao abrir o menu",
         INIT_NEW, [INIT_OLD], False),
        (PLAYER_REL, "descricao CAT/PWR/ACC + icone",
         NEW_DESC, [OLD_DESC_PIN, OLD_DESC_TREE], False),
    ]
    text = files
    for rel, label, new, olds, insert in checks:
        body = text[rel]
        if insert:
            if new in body:
                applied.append(label)
            elif any(body.count(o) == 1 for o in olds):
                pending.append(label)
            else:
                partial.append(label)
            continue
        if new in body and all(o not in body for o in olds):
            applied.append(label)
        elif any(body.count(o) == 1 for o in olds):
            pending.append(label)
        else:
            partial.append(label)
    return applied, pending, partial


def mega_status(player_text):
    """Retorna ('absent'|'applied'|'pending'|'partial', detalhe)."""
    if MEGA_MARKER not in player_text:
        return "absent", "pergunta da Mega nao esta na arvore"
    applied = []
    pending = []
    partial = []
    # Os news contem os olds (insercao de 1 linha): 'applied' e so
    # new in text; 'pending' e new ausente e old 1x.
    for _rel, label, old, new in MEGA_EDITS:
        if new in player_text:
            applied.append(label)
        elif player_text.count(old) == 1:
            pending.append(label)
        else:
            partial.append(label)
    if partial:
        return "partial", ", ".join(partial)
    if pending and applied:
        return "partial", "Mega meio aplicada: %s" % ", ".join(pending)
    if pending:
        return "pending", ", ".join(pending)
    return "applied", ", ".join(applied)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz da arvore do projeto (contem src/, include/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo.rstrip("/")

    files = load_all(repo)
    applied, pending, partial = core_status(files)
    mega_state, mega_detail = mega_status(files[PLAYER_REL])

    if args.check:
        for label in applied:
            print("OK: %s" % label)
        for label in pending:
            print("PENDENTE: %s" % label)
        for label in partial:
            print("PARCIAL: %s" % label)
        print("Mega: %s (%s)" % (mega_state, mega_detail))
        if partial or mega_state == "partial":
            fail("estado parcial -- restaurar a arvore e reaplicar")
        if pending or mega_state == "pending":
            print("CHECK: pendente (%d edicoes)" % len(pending))
            return 1
        print("SKIP: painel de info do golpe ja aplicado")
        return 0

    if partial:
        fail("estado parcial em: %s" % ", ".join(partial))
    if mega_state == "partial":
        fail("estado parcial na Mega: %s" % mega_detail)

    if not pending and mega_state in ("applied", "absent"):
        if mega_state == "absent":
            print("AVISO: ganchos da Mega pulados (%s)" % mega_detail)
        print("SKIP: painel de info do golpe ja aplicado")
        return 0

    shas_before = {rel: sha256(repo + "/" + rel) for rel in files}

    # --- aplica as edicoes core -------------------------------------
    new_files = dict(files)
    for rel, label, old, new, applied_check in EDITS:
        new_files[rel], status = apply_edit(
            new_files[rel], old, new, label, applied_check)
        if status == "fail":
            fail("ancora nao casou 1x: %s (%s)" % (label, rel))
        print("%s: %s" % (status.upper(), label))

    # --- ganchos da Mega (condicionais) ------------------------------
    if mega_state == "absent":
        print("AVISO: ganchos da Mega pulados (%s) -- a arvore nao tem "
              "a pergunta da Mega; no chain da 1.8 eles DEVEM aplicar; "
              "se este aviso aparecer no build da 1.8, a ordem do "
              "workflow esta errada" % mega_detail)
    else:
        for rel, label, old, new in MEGA_EDITS:
            new_files[rel], status = apply_edit(
                new_files[rel], old, new, label)
            if status == "fail":
                fail("ancora da Mega nao casou 1x: %s" % label)
            print("%s: %s" % (status.upper(), label))

    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    for rel, content in new_files.items():
        if content != files[rel]:
            with open(repo + "/" + rel, "w",
                      encoding="utf-8", newline="") as f:
                f.write(content)

    # --- round-trip: rele e verifica ----------------------------------
    after = load_all(repo)
    applied2, pending2, partial2 = core_status(after)
    mega_state2, _ = mega_status(after[PLAYER_REL])
    if pending2 or partial2:
        fail("auto-verificacao: round-trip divergiu "
             "(pendentes: %s; parciais: %s)"
             % (", ".join(pending2), ", ".join(partial2)))
    if mega_state == "pending" and mega_state2 != "applied":
        fail("auto-verificacao: ganchos da Mega nao aplicaram")
    if after[PLAYER_REL].count("=== " + MARKER + " START ===") != 1:
        fail("auto-verificacao: bloco START do marcador nao ocorre 1x")
    if after[PLAYER_REL].count("=== " + MARKER + " END ===") != 1:
        fail("auto-verificacao: bloco END do marcador nao ocorre 1x")
    for rel in files:
        print("sha256 antes (%s): %s" % (rel, shas_before[rel]))
        print("sha256 depois (%s): %s" % (rel, sha256(repo + "/" + rel)))
    print("OK: painel de info do golpe aplicado (%d edicoes core"
          % len(EDITS)
          + (" + 2 ganchos da Mega" if mega_state != "absent" else "")
          + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
