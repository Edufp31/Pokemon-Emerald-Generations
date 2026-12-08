#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aplica a correcao da tela do grupo (Party) da v1.6 do Pokemon Emerald: Generations.

Alvo: layout da referencia 2 enviada pelo Eduardo (2026-12-08 18:38 BRT):
6 caixas escuras em 2 colunas x 3 linhas, cada uma com icone, nome, nivel,
barra de PS com numeros e simbolo de sexo; embaixo, barra de mensagem em
largura total e os botoes Confirmar/Cancelar. Textos em pt-BR.

O que este script faz (tudo dentro de src/party_menu.c, sobre o layout SwSh
v1.3 aplicado pelo passo 14 da cadeia da 1.6):
  1. Substitui os 6 slots de 1 coluna (14x3) por 6 caixas 14x4 em 2x3, com
     novos templates, infoRects, spriteCoords e blit de caixa escura.
  2. Remove o painel direito (janelas de cabecalho/detalhes), o sprite de
     preview 64x64 e o backdrop procedural de Pokebola (fundo preto) — o
     fundo verde vanilla do grupo volta a aparecer.
  3. Escurece as paletas das caixas (override no palBuffer, sem tocar nos
     indices da barra de PS nem do simbolo de sexo).
  4. Reescreve a navegacao para grade 2x3 (cima/baixo = +-2, esquerda/
     direita = troca de coluna; Cancelar/Confirmar nas bordas).
  5. Troca a janela de mensagem 12x3 (96 px, que cortava
     "Escolha um POKEMON ou CANCELE.") por uma barra 28x2 em largura total
     (224 px, FONT_SMALL), onde a mensagem mais longa (142 px) cabe.
  6. Mantem os botoes Confirmar (16,18) e Cancelar (23,18) onde estao.

Posicao na cadeia da 1.6: logo depois do passo do menu SwSh (passo 14).
Nao mexe nos passos seguintes (TMs reutilizaveis, settings wiring).

Seguranca:
  - cada bloco tem verificacao de ancora (espera exatamente 1 ocorrencia);
  - --dry-run mostra o que mudaria sem escrever;
  - idempotente: segunda execucao detecta o marcador e pula (SKIPPED);
  - nao cria arquivo .c novo, nao usa static com inicializador em escopo de
    arquivo (a tabela de paletas e `static const`, .rodata), nao usa
    TEXT_COLOR_BLACK nem COMPOUND_STRING.

Uso:
    python3 apply_edu_fix_party_v16.py [--repo DIR] [--dry-run] [--check]
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

MARKER = "GEN16_PARTY_2X3_V1"
TARGET_REL = Path("src/party_menu.c")


# ---------------------------------------------------------------------------
# Utilidades de aplicacao
# ---------------------------------------------------------------------------

def replace_exact(text: str, old: str, new: str, name: str) -> str:
    """Substitui `old` por `new`; falha se nao houver exatamente 1 ocorrencia."""
    count = text.count(old)
    if count != 1:
        raise ValueError(
            f"Ancora invalida para {name}: esperava 1 ocorrencia, encontrou {count}."
        )
    return text.replace(old, new)


def replace_function(text: str, signature: str, new_text: str, name: str) -> str:
    """Substitui uma funcao inteira (da assinatura ate a chave de fechamento).

    Localiza a DEFINICAO de `signature` (a ocorrencia seguida de `{`, nao o
    prototipo que termina em `;`) e remove/substitui ate o `}` que fecha o
    corpo, contando chaves. As funcoes tratadas aqui nao tem `{`/`}` dentro
    de strings ou comentarios, entao a contagem e segura.
    """
    definitions = []
    search_from = 0
    while True:
        pos = text.find(signature, search_from)
        if pos < 0:
            break
        after = text[pos + len(signature):]
        stripped = after.lstrip(" \t\r\n")
        if stripped.startswith("{"):
            definitions.append(pos)
        search_from = pos + len(signature)
    if len(definitions) != 1:
        raise ValueError(
            f"Ancora invalida para {name}: esperava 1 definicao, encontrou {len(definitions)}."
        )
    start = definitions[0]
    brace = text.find("{", start)
    if brace < 0:
        raise ValueError(f"Ancora invalida para {name}: corpo nao encontrado.")
    depth = 0
    i = brace
    while i < len(text):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        i += 1
    if depth != 0:
        raise ValueError(f"Ancora invalida para {name}: chave de fechamento nao encontrada.")
    end = i + 1
    # Consome a quebra de linha seguinte para nao deixar linha em branco dupla.
    if end < len(text) and text[end] == "\n":
        end += 1
    return text[:start] + new_text + text[end:]


def remove_function(text: str, signature: str, name: str) -> str:
    """Remove uma funcao inteira (assinatura ate a chave de fechamento)."""
    return replace_function(text, signature, "", name)


# ---------------------------------------------------------------------------
# Bloco 1 — cabecalho do bloco de definicoes (defines + prototipos)
# ---------------------------------------------------------------------------

OLD_DEFS_HEAD = """/* SWSH_PARTY_MENU_DEFS_START */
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
"""

NEW_DEFS_HEAD = """/* GEN16_PARTY_2X3_V1: layout 2 colunas x 3 linhas, caixas escuras, sem painel
   direito/preview/backdrop. Substitui o layout SwSh v1.3 (1 coluna + painel
   direito) aplicado pelo passo do menu SwSh da cadeia da 1.6. */
static void BlitBitmapToPartyWindow_Gen16(u8 windowId, u8 x, u8 y, u8 width, u8 height, bool8 hideHP);
static void Gen16_DrawEmptySlot(u8 windowId);
static void Gen16_LoadDarkBoxPalettes(void);
"""

# ---------------------------------------------------------------------------
# Bloco 2 — paletas SwSh (Pokebola + UI) e fontes do painel: removidas;
# entra a tabela de override das cores das caixas + a funcao que aplica.
# ---------------------------------------------------------------------------

OLD_SWSH_PALETTES = """static const u16 sSwShPokeballBgPalette[16] =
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
"""

NEW_DARK_PALETTES = """// Cores das caixas escuras 2x3 (GEN16_PARTY_2X3_V1). Cada entrada sobrescreve
// um indice do palBuffer (copia de gPartyMenuBg_Pal) usado por
// LOAD_PARTY_BOX_PAL. Os indices 57,58 (barra de PS verde), 59,60 (macho),
// 73,74 (barra amarela), 75,76 (femea) e 89,90 (barra vermelha) NAO sao
// tocados: a barra de PS e o simbolo de sexo mantem as cores vanilla.
static const struct { u8 idx; u16 color; } sGen16DarkBoxPalOverrides[] =
{
    // Sem selecao: borda, interno, preenchimento / aba, divisoria, (reserva)
    { 52, RGB(15, 15, 16)}, { 53, RGB( 9,  9, 10)}, { 54, RGB( 6,  6,  7)},
    { 49, RGB( 8,  8,  9)}, { 55, RGB(13, 13, 14)}, { 56, RGB( 6,  6,  7)},
    // Selecionado (cursor): borda branca
    {116, RGB(31, 31, 31)}, {117, RGB(10, 10, 11)}, {118, RGB( 7,  7,  8)},
    { 97, RGB( 9,  9, 10)}, {103, RGB(16, 16, 17)}, {104, RGB( 7,  7,  8)},
    // Selecionado para acao (troca/Softboiled): borda dourada
    {100, RGB(28, 22,  6)}, {101, RGB(10, 10, 11)}, {102, RGB( 7,  7,  8)},
    {161, RGB( 9,  9, 10)}, {167, RGB(16, 16, 17)}, {168, RGB( 7,  7,  8)},
    // Desmaiado
    { 84, RGB(12, 12, 13)}, { 85, RGB( 7,  7,  8)}, { 86, RGB( 5,  5,  6)},
    { 81, RGB( 6,  6,  7)}, { 87, RGB(10, 10, 11)}, { 88, RGB( 5,  5,  6)},
    // Multi (parceiro)
    { 68, RGB(15, 15, 16)}, { 69, RGB( 9,  9, 10)}, { 70, RGB( 6,  6,  7)},
    { 65, RGB( 8,  8,  9)}, { 71, RGB(13, 13, 14)}, { 72, RGB( 6,  6,  7)},
    // Selecionado (multi)
    {132, RGB(31, 31, 31)}, {133, RGB(10, 10, 11)}, {134, RGB( 7,  7,  8)},
    // Selecionado (desmaiado)
    {148, RGB(31, 31, 31)}, {149, RGB( 8,  8,  9)}, {150, RGB( 5,  5,  6)},
    // Slot vazio (sem mon)
    { 17, RGB(10, 10, 11)}, { 27, RGB( 5,  5,  6)}, { 28, RGB( 5,  5,  6)},
};

static void Gen16_LoadDarkBoxPalettes(void)
{
    u8 i;

    if (sPartyMenuInternal == NULL)
        return;
    for (i = 0; i < sizeof(sGen16DarkBoxPalOverrides) / sizeof(sGen16DarkBoxPalOverrides[0]); i++)
        sPartyMenuInternal->palBuffer[sGen16DarkBoxPalOverrides[i].idx] = sGen16DarkBoxPalOverrides[i].color;
}
"""

# ---------------------------------------------------------------------------
# Bloco 3 — sprite de preview (OAM + template): removido.
# ---------------------------------------------------------------------------

OLD_PREVIEW_SPRITE = """static const struct OamData sSwShPreviewOam =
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
"""

# ---------------------------------------------------------------------------
# Bloco 4 — templates das janelas dos 6 slots (1 coluna -> 2x3).
# A 7a entrada (WIN_MSG, usada por PrintMessage) fica como esta no SwSh.
# ---------------------------------------------------------------------------

OLD_SINGLE_TEMPLATES = """static const struct WindowTemplate sSwShSinglePartyMenuWindowTemplate[] =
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
"""

NEW_SINGLE_TEMPLATES = """static const struct WindowTemplate sGen16SinglePartyMenuWindowTemplate[] =
{
    // 2 colunas x 3 linhas, caixas 14x4 (56 tiles cada, sem colisao).
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 0,  .width = 14, .height = 4, .paletteNum = 3, .baseBlock = 0x060 },
    { .bg = 0, .tilemapLeft = 15, .tilemapTop = 0,  .width = 14, .height = 4, .paletteNum = 4, .baseBlock = 0x098 },
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 5,  .width = 14, .height = 4, .paletteNum = 5, .baseBlock = 0x0D0 },
    { .bg = 0, .tilemapLeft = 15, .tilemapTop = 5,  .width = 14, .height = 4, .paletteNum = 6, .baseBlock = 0x108 },
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 10, .width = 14, .height = 4, .paletteNum = 7, .baseBlock = 0x140 },
    { .bg = 0, .tilemapLeft = 15, .tilemapTop = 10, .width = 14, .height = 4, .paletteNum = 8, .baseBlock = 0x178 },
    { .bg = 2, .tilemapLeft = 2, .tilemapTop = 15, .width = 26, .height = 4, .paletteNum = 14, .baseBlock = 0x295 },
    DUMMY_WIN_TEMPLATE,
};
"""

# ---------------------------------------------------------------------------
# Bloco 5 — janelas do painel direito (cabecalho/detalhes): removidas.
# ---------------------------------------------------------------------------

OLD_RIGHT_PANEL_TEMPLATES = """static const struct WindowTemplate sSwShHeaderWindowTemplate =
{
    .bg = 0, .tilemapLeft = 16, .tilemapTop = 0, .width = 13, .height = 2, .paletteNum = SWSH_UI_PAL_NUM, .baseBlock = 0x15C
};

static const struct WindowTemplate sSwShDetailsWindowTemplate =
{
    .bg = 0, .tilemapLeft = 16, .tilemapTop = 10, .width = 13, .height = 3, .paletteNum = SWSH_UI_PAL_NUM, .baseBlock = 0x176
};
"""

# ---------------------------------------------------------------------------
# Bloco 6 — botoes Confirmar/Cancelar: mesmas posicoes (16,18) e (23,18),
# so mudam os baseBlocks (0x19D/0x1AB -> 0x1B0/0x1BE) e o prefixo do nome.
# ---------------------------------------------------------------------------

OLD_BUTTON_TEMPLATES = """static const struct WindowTemplate sSwShConfirmButtonWindowTemplate =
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
"""

NEW_BUTTON_TEMPLATES = """static const struct WindowTemplate sGen16ConfirmButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 16, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x1B0
};

static const struct WindowTemplate sGen16CancelButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 23, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x1BE
};

static const struct WindowTemplate sGen16MultiCancelButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 23, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x1BE
};
"""

# ---------------------------------------------------------------------------
# Bloco 7 — janela de mensagem padrao: 12x3 em (16,14) -> barra 28x2 em (1,15).
# 28 tiles = 224 px; a mensagem mais longa ("Escolha um POKEMON ou CANCELE.",
# 142 px em FONT_SMALL) cabe numa linha. A moldura fica nas linhas 14 e 17:
# sem sobrepor os slots (terminam na linha 13) nem os botoes (linhas 18-19).
# ---------------------------------------------------------------------------

OLD_MSG_TEMPLATE = """static const struct WindowTemplate sSwShDefaultPartyMsgWindowTemplate =
{
    .bg = 2, .tilemapLeft = 16, .tilemapTop = 14, .width = 12, .height = 3, .paletteNum = 14, .baseBlock = 0x250
};
"""

NEW_MSG_TEMPLATE = """static const struct WindowTemplate sGen16DefaultPartyMsgWindowTemplate =
{
    .bg = 2, .tilemapLeft = 1, .tilemapTop = 15, .width = 28, .height = 2, .paletteNum = 14, .baseBlock = 0x1CC
};
"""

# ---------------------------------------------------------------------------
# Bloco 8 — coordenadas dos sprites (icone, item, status, Pokebola).
# Caixa 112x32: icone centrado em (24,16) / (136,16) por coluna, linhas em
# y = 16, 56 e 96. O status fica na linha do nivel (que some quando ha
# condicao, como no vanilla), o item no canto inferior direito do icone.
# ---------------------------------------------------------------------------

OLD_SPRITE_COORDS = """static const u8 sSwShPartyMenuSpriteCoords[PARTY_SIZE][8] =
{
    { 16,  14, 26,  17, 44,  16, 10,  11 },
    { 16,  38, 26,  41, 44,  40, 10,  35 },
    { 16,  62, 26,  65, 44,  64, 10,  59 },
    { 16,  86, 26,  89, 44,  88, 10,  83 },
    { 16, 110, 26, 113, 44, 112, 10, 107 },
    { 16, 134, 26, 137, 44, 136, 10, 131 },
};
"""

NEW_SPRITE_COORDS = """static const u8 sGen16PartyMenuSpriteCoords[PARTY_SIZE][8] =
{
    { 24,  16, 34,  19, 52,  18, 18,  13 },
    {136,  16, 146, 19, 164, 18, 130, 13 },
    { 24,  56, 34,  59, 52,  58, 18,  53 },
    {136,  56, 146, 59, 164, 58, 130, 53 },
    { 24,  96, 34,  99, 52,  98, 18,  93 },
    {136,  96, 146, 99, 164, 98, 130, 93 },
};
"""

# ---------------------------------------------------------------------------
# Bloco 9 — infoRects da caixa 112x32 (pixels relativos a janela).
# Nome (40,2), sexo no canto superior direito (100,2), barra de PS (52,12,
# 56 px), nivel (40,21), PS atual (68,21) e PS maximo (82,21). O "/" do PS
# atual cai em 68+13=81 e o do maximo em 82: 1 px de distancia (as duas
# barras se leem como uma so). Sem rotulo "PS": a barra + os numeros ja
# dizem tudo, como no vanilla.
# ---------------------------------------------------------------------------

OLD_INFO_RECTS = """static const struct PartyMenuBoxInfoRects sSwShPartyBoxInfoRects =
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
"""

NEW_INFO_RECTS = """static const struct PartyMenuBoxInfoRects sGen16PartyBoxInfoRects =
{
    .blitFunc = BlitBitmapToPartyWindow_Gen16,
    .dimensions =
    {
        40,  2, 56, 8,  // Nickname
        40, 21, 32, 8,  // Level
        100,  2,  8, 8,  // Gender
        68, 21, 24, 8,  // Current HP
        82, 21, 24, 8,  // Max HP
        52, 12, 56, 0,  // HP Bar (x, y, maxWidth)
    },
    .descTextLeft = 40,
    .descTextTop = 12,
    .descTextWidth = 68,
    .descTextHeight = 16,
};
"""

# ---------------------------------------------------------------------------
# Bloco 10 — blit da caixa escura 112x32 (substitui o blit SwSh 112x24).
# ---------------------------------------------------------------------------

OLD_BLIT_SIG = "static void BlitBitmapToPartyWindow_SwSh(u8 windowId, u8 x, u8 y, u8 width, u8 height, bool8 hideHP)"

NEW_BLIT = """static void BlitBitmapToPartyWindow_Gen16(u8 windowId, u8 x, u8 y, u8 width, u8 height, bool8 hideHP)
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
        ch = 32;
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
        if (cy + ch > 32)
            ch = 32 - cy;
    }

    // Fundo transparente nas quinas e corpo da caixa escura
    Gen16_FillRectClipped(windowId, 0,          0,  0, 112, 32, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, fillColor,  1,  1, 110, 30, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, tabColor,   1,  1,  23, 30, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, divColor,  24,  1,   1, 30, cx, cy, cw, ch);

    // Bordas e chanfro
    Gen16_FillRectClipped(windowId, borderColor,   2,  0, 108, 1, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, borderColor,   2, 31, 108, 1, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, borderColor,   0,  2,   1, 28, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, borderColor, 111,  2,   1, 28, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, borderColor,   1,  1,   1,  1, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, borderColor, 110,  1,   1,  1, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, borderColor,   1, 30,   1,  1, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, borderColor, 110, 30,   1,  1, cx, cy, cw, ch);

    Gen16_FillRectClipped(windowId, innerColor, 2, 1, 108, 1, cx, cy, cw, ch);
    Gen16_FillRectClipped(windowId, innerColor, 2, 30, 108, 1, cx, cy, cw, ch);

    if (!hideHP)
    {
        Gen16_FillRectClipped(windowId, 0x02, 50, 11, 60, 5, cx, cy, cw, ch);
        Gen16_FillRectClipped(windowId, 0x0D, 52, 12, 56, 1, cx, cy, cw, ch);
        Gen16_FillRectClipped(windowId, 0x02, 52, 13, 56, 2, cx, cy, cw, ch);
    }
}
"""

# ---------------------------------------------------------------------------
# Bloco 11 — slot vazio 112x32 (substitui o SwSh_DrawEmptySlot 112x24).
# ---------------------------------------------------------------------------

OLD_EMPTY_SLOT_SIG = "static void SwSh_DrawEmptySlot(u8 windowId)"

NEW_EMPTY_SLOT = """static void Gen16_DrawEmptySlot(u8 windowId)
{
    u8 borderColor = sPartyBoxNoMonPalOffsets[0];
    u8 fillColor   = sPartyBoxNoMonPalOffsets[1];

    FillWindowPixelRect(windowId, 0,           0,  0, 112, 32);
    FillWindowPixelRect(windowId, fillColor,   1,  1, 110, 30);
    FillWindowPixelRect(windowId, borderColor, 2,  0, 108,  1);
    FillWindowPixelRect(windowId, borderColor, 2, 31, 108,  1);
    FillWindowPixelRect(windowId, borderColor, 0,  2,   1, 28);
    FillWindowPixelRect(windowId, borderColor, 111, 2,   1, 28);
    FillWindowPixelRect(windowId, borderColor, 1,  1,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 110, 1,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 1, 30,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 110, 30, 1,  1);
}
"""

# ---------------------------------------------------------------------------
# Bloco 12 — funcoes do painel direito / preview / backdrop: removidas.
# (Assinaturas; o corpo inteiro sai pela contagem de chaves.)
# ---------------------------------------------------------------------------

OLD_DEFS_END = "/* SWSH_PARTY_MENU_DEFS_END */"
NEW_DEFS_END = "/* GEN16_PARTY_2X3_V1_END */"

REMOVE_FUNCTION_SIGS = [
    ("static void SwSh_SetupBg1Backdrop(void)", "backdrop de Pokebola"),
    ("static void SwSh_InitRightPanelWindows(void)", "janelas do painel direito"),
    ("static void SwSh_DestroyPreviewSprite(void)", "destruicao do preview"),
    ("static void SwSh_UpdateSelectedInfoPanel(u8 slot)", "painel de informacoes"),
    ("static void SwSh_UpdateSelectedPreview(u8 slot, bool8 forceReload)", "preview do selecionado"),
]

# ---------------------------------------------------------------------------
# Bloco 13 — campos SwSh no struct PartyMenuInternal: removidos.
# ---------------------------------------------------------------------------

OLD_INTERNAL_FIELDS = """    /* SWSH_PARTY_MENU_INTERNAL_FIELDS */
    u8 swshPreviewSpriteId;
    u8 swshPreviewSlot;
    u8 swshHeaderWindowId;
    u8 swshDetailsWindowId;
"""

# ---------------------------------------------------------------------------
# Bloco 14 — inicializacao dos campos SwSh: removida.
# ---------------------------------------------------------------------------

OLD_INIT_FIELDS = """        /* SWSH_PARTY_MENU_INIT_FIELDS */
        sPartyMenuInternal->swshPreviewSpriteId = SPRITE_NONE;
        sPartyMenuInternal->swshPreviewSlot = 0xFF;
        sPartyMenuInternal->swshHeaderWindowId = WINDOW_NONE;
        sPartyMenuInternal->swshDetailsWindowId = WINDOW_NONE;
"""

# ---------------------------------------------------------------------------
# Bloco 15 — hooks: chamadas ao preview/painel/backdrop, removidas.
# ---------------------------------------------------------------------------

OLD_BG_HOOK = """    case 8:
        /* SWSH_PARTY_MENU_BG_HOOK */
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
            SwSh_SetupBg1Backdrop();
        sPartyMenuInternal->data[0]++;
        break;
"""

NEW_BG_HOOK = """    case 8:
        // GEN16_PARTY_2X3_V1: sem backdrop de Pokebola; fica o fundo verde
        // vanilla do grupo (o backdrop deixava o preview preto).
        sPartyMenuInternal->data[0]++;
        break;
"""

OLD_FREE_HOOK = """static void FreePartyPointers(void)
{
    /* SWSH_PARTY_MENU_FREE_HOOK */
    SwSh_DestroyPreviewSprite();
    if (sPartyMenuInternal)
"""

NEW_FREE_HOOK = """static void FreePartyPointers(void)
{
    if (sPartyMenuInternal)
"""

OLD_CANCEL_SPR_HOOK = """        /* SWSH_PARTY_MENU_CANCEL_SPR_HOOK */
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        {
            SwSh_InitRightPanelWindows();
            DrawCancelConfirmButtons();
"""

NEW_CANCEL_SPR_HOOK = """        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        {
            DrawCancelConfirmButtons();
"""

OLD_ANIMATE_HOOK = """            /* SWSH_PARTY_MENU_ANIMATE_HOOK */
            if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && animNum == 1)
                SwSh_UpdateSelectedPreview(slot, FALSE);
"""

OLD_SWITCH_POST_HOOK = """    /* SWSH_PARTY_MENU_SWITCH_POST_HOOK */
    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        SwSh_UpdateSelectedPreview(gPartyMenu.slotId2, TRUE);
"""

OLD_HP_UPD_HOOK = """    /* SWSH_PARTY_MENU_HP_UPD_HOOK */
    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && sPartyMenuInternal != NULL && sPartyMenuInternal->swshPreviewSlot == tPartyId)
        SwSh_UpdateSelectedInfoPanel(tPartyId);
"""

OLD_HELD_UPD_HOOK = """        /* SWSH_PARTY_MENU_HELD_UPD_HOOK */
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
            SwSh_UpdateSelectedInfoPanel(gPartyMenu.slotId);
"""

OLD_MED_UPD_HOOK = """        /* SWSH_PARTY_MENU_MED_UPD_HOOK */
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
            SwSh_UpdateSelectedInfoPanel(gPartyMenu.slotId);
"""

OLD_RARE_CANDY_HOOK = """    /* SWSH_PARTY_MENU_RARE_CANDY_HOOK */
    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        SwSh_UpdateSelectedInfoPanel(slot);
"""

OLD_EMPTY_SLOT_HOOK = """    /* SWSH_PARTY_MENU_EMPTY_SLOT_HOOK */
    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        SwSh_DrawEmptySlot(windowId);
"""

NEW_EMPTY_SLOT_HOOK = """    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
        Gen16_DrawEmptySlot(windowId);
"""

# ---------------------------------------------------------------------------
# Bloco 16 — InitPartyMenuWindows: template 2x3 + paletas escuras.
# (O palBuffer ja foi preenchido no case 2 da tarefa de BG, antes daqui.)
# ---------------------------------------------------------------------------

OLD_WINDOWS_HOOK = """        /* SWSH_PARTY_MENU_WINDOWS_HOOK */
        InitWindows(sSwShSinglePartyMenuWindowTemplate);
"""

NEW_WINDOWS_HOOK = """        InitWindows(sGen16SinglePartyMenuWindowTemplate);
"""

OLD_UI_PAL_LOAD = """    if (layout == PARTY_LAYOUT_SINGLE)
    {
        LoadPalette(sSwShPokeballBgPalette, BG_PLTT_ID(SWSH_POKEBALL_PAL_NUM), PLTT_SIZE_4BPP);
        LoadPalette(sSwShUiPalette, BG_PLTT_ID(SWSH_UI_PAL_NUM), PLTT_SIZE_4BPP);
    }
"""

NEW_UI_PAL_LOAD = """    if (layout == PARTY_LAYOUT_SINGLE)
        Gen16_LoadDarkBoxPalettes();
"""

# ---------------------------------------------------------------------------
# Bloco 17 — InitPartyMenuBoxes: infoRects e spriteCoords novos.
# ---------------------------------------------------------------------------

OLD_BOXES_HOOK = """        /* SWSH_PARTY_MENU_BOXES_HOOK */
        if (layout == PARTY_LAYOUT_SINGLE)
        {
            sPartyMenuBoxes[i].infoRects = &sSwShPartyBoxInfoRects;
            sPartyMenuBoxes[i].spriteCoords = sSwShPartyMenuSpriteCoords[i];
        }
"""

NEW_BOXES_HOOK = """        if (layout == PARTY_LAYOUT_SINGLE)
        {
            sPartyMenuBoxes[i].infoRects = &sGen16PartyBoxInfoRects;
            sPartyMenuBoxes[i].spriteCoords = sGen16PartyMenuSpriteCoords[i];
        }
"""

# ---------------------------------------------------------------------------
# Bloco 18 — navegacao em grade 2x3 (substitui a navegacao SwSh de 1 coluna).
# Slots 0,1 = linha 0; 2,3 = linha 1; 4,5 = linha 2. Cima/baixo = +-2,
# esquerda/direita = troca de coluna; nas bordas, Cancelar (7) / Confirmar (6).
# ---------------------------------------------------------------------------

OLD_NAV_SIG = "static void UpdatePartySelectionSingleLayout(s8 *slotPtr, s8 movementDir)"

NEW_NAV = """static void UpdatePartySelectionSingleLayout(s8 *slotPtr, s8 movementDir)
{
    // PARTY_SIZE + 1 is Cancel, PARTY_SIZE is Confirm
    // Slots 0,1 = linha 0; 2,3 = linha 1; 4,5 = linha 2 (grade 2x3)
    switch (movementDir)
    {
    case MENU_DIR_UP:
        if (*slotPtr == 0 || *slotPtr == 1)
        {
            sPartyMenuInternal->lastSelectedSlot = *slotPtr;
            *slotPtr = PARTY_SIZE + 1;
        }
        else if (*slotPtr == PARTY_SIZE)
        {
            *slotPtr = gPlayerPartyCount - 1;
        }
        else if (*slotPtr == PARTY_SIZE + 1)
        {
            if (sPartyMenuInternal->chooseHalf)
                *slotPtr = PARTY_SIZE;
            else
                *slotPtr = gPlayerPartyCount - 1;
        }
        else
        {
            (*slotPtr) -= 2;
        }
        break;
    case MENU_DIR_DOWN:
        if (*slotPtr == PARTY_SIZE + 1)
        {
            *slotPtr = 0;
        }
        else if (*slotPtr == PARTY_SIZE)
        {
            *slotPtr = PARTY_SIZE + 1;
        }
        else if (*slotPtr + 2 >= gPlayerPartyCount)
        {
            sPartyMenuInternal->lastSelectedSlot = *slotPtr;
            if (sPartyMenuInternal->chooseHalf)
                *slotPtr = PARTY_SIZE;
            else
                *slotPtr = PARTY_SIZE + 1;
        }
        else
        {
            (*slotPtr) += 2;
        }
        break;
    case MENU_DIR_RIGHT:
        if (*slotPtr < PARTY_SIZE)
        {
            if ((*slotPtr & 1) == 0)
            {
                // Coluna esquerda: vai para a coluna direita da mesma linha
                if (*slotPtr + 1 < gPlayerPartyCount)
                    (*slotPtr)++;
            }
            else
            {
                // Coluna direita: vai para Confirmar/Cancelar
                sPartyMenuInternal->lastSelectedSlot = *slotPtr;
                *slotPtr = sPartyMenuInternal->chooseHalf ? PARTY_SIZE : (PARTY_SIZE + 1);
            }
        }
        else if (sPartyMenuInternal->chooseHalf && *slotPtr == PARTY_SIZE)
        {
            *slotPtr = PARTY_SIZE + 1;
        }
        break;
    case MENU_DIR_LEFT:
        if (*slotPtr < PARTY_SIZE)
        {
            if ((*slotPtr & 1) == 1)
                (*slotPtr)--;
        }
        else if (*slotPtr == PARTY_SIZE + 1 && sPartyMenuInternal->chooseHalf)
        {
            *slotPtr = PARTY_SIZE;
        }
        else
        {
            *slotPtr = (sPartyMenuInternal->lastSelectedSlot < gPlayerPartyCount) ? sPartyMenuInternal->lastSelectedSlot : 0;
        }
        break;
    }
}
"""

# ---------------------------------------------------------------------------
# Bloco 19 — mensagem padrao: template novo + condicao de fonte.
# A janela nova e a unica de mensagem com largura 28; as vanilla tem 16/18/20/21.
# ---------------------------------------------------------------------------

OLD_STDMSG_HOOK = """            /* SWSH_PARTY_MENU_STDMSG_HOOK */
            if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
                *windowPtr = AddWindow(&sSwShDefaultPartyMsgWindowTemplate);
"""

NEW_STDMSG_HOOK = """            if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
                *windowPtr = AddWindow(&sGen16DefaultPartyMsgWindowTemplate);
"""

OLD_PRINT_COND = """        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && GetWindowAttribute(*windowPtr, WINDOW_TILEMAP_LEFT) == 16)
            AddTextPrinterParameterized(*windowPtr, FONT_SMALL, gStringVar4, 0, 1, 0, 0);
"""

NEW_PRINT_COND = """        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && GetWindowAttribute(*windowPtr, WINDOW_WIDTH) == 28)
            AddTextPrinterParameterized(*windowPtr, FONT_SMALL, gStringVar4, 0, 1, 0, 0);
"""

# ---------------------------------------------------------------------------
# Bloco 20 — referencias aos templates de botao em CreateCancelConfirmWindows.
# ---------------------------------------------------------------------------

BUTTON_RENAMES = [
    ("&sSwShConfirmButtonWindowTemplate", "&sGen16ConfirmButtonWindowTemplate"),
    ("&sSwShMultiCancelButtonWindowTemplate", "&sGen16MultiCancelButtonWindowTemplate"),
    ("&sSwShCancelButtonWindowTemplate", "&sGen16CancelButtonWindowTemplate"),
]


# ---------------------------------------------------------------------------
# Aplicacao
# ---------------------------------------------------------------------------

def apply_patch(original: str) -> str:
    text = original

    # Renomeia o helper de retangulo antes de trocar o blit (o blit novo usa o nome novo).
    text = replace_exact(
        text,
        "static void SwSh_FillRectClipped(u8 windowId, u8 color, s16 rx, s16 ry, s16 rw, s16 rh, s16 cx, s16 cy, s16 cw, s16 ch)",
        "static void Gen16_FillRectClipped(u8 windowId, u8 color, s16 rx, s16 ry, s16 rw, s16 rh, s16 cx, s16 cy, s16 cw, s16 ch)",
        "helper de retangulo",
    )

    text = replace_exact(text, OLD_DEFS_HEAD, NEW_DEFS_HEAD, "cabecalho de definicoes")
    text = replace_exact(text, OLD_SWSH_PALETTES, NEW_DARK_PALETTES, "paletas SwSh -> escuras")
    text = replace_exact(text, OLD_PREVIEW_SPRITE, "", "sprite de preview")
    text = replace_exact(text, OLD_SINGLE_TEMPLATES, NEW_SINGLE_TEMPLATES, "templates 2x3")
    text = replace_exact(text, OLD_RIGHT_PANEL_TEMPLATES, "", "templates do painel direito")
    text = replace_exact(text, OLD_BUTTON_TEMPLATES, NEW_BUTTON_TEMPLATES, "templates dos botoes")
    text = replace_exact(text, OLD_MSG_TEMPLATE, NEW_MSG_TEMPLATE, "template da mensagem")
    text = replace_exact(text, OLD_SPRITE_COORDS, NEW_SPRITE_COORDS, "spriteCoords 2x3")
    text = replace_exact(text, OLD_INFO_RECTS, NEW_INFO_RECTS, "infoRects 2x3")
    text = replace_function(text, OLD_BLIT_SIG, NEW_BLIT, "blit da caixa escura")
    text = replace_function(text, OLD_EMPTY_SLOT_SIG, NEW_EMPTY_SLOT, "slot vazio")

    for sig, name in REMOVE_FUNCTION_SIGS:
        text = remove_function(text, sig, name)

    text = replace_exact(text, OLD_DEFS_END, NEW_DEFS_END, "fim do bloco de definicoes")

    text = replace_exact(text, OLD_INTERNAL_FIELDS, "", "campos SwSh no struct")
    text = replace_exact(text, OLD_INIT_FIELDS, "", "inicializacao dos campos SwSh")
    text = replace_exact(text, OLD_BG_HOOK, NEW_BG_HOOK, "hook do backdrop")
    text = replace_exact(text, OLD_FREE_HOOK, NEW_FREE_HOOK, "hook de liberacao")
    text = replace_exact(text, OLD_CANCEL_SPR_HOOK, NEW_CANCEL_SPR_HOOK, "hook dos sprites Cancel")
    text = replace_exact(text, OLD_ANIMATE_HOOK, "", "hook de animacao (preview)")
    text = replace_exact(text, OLD_SWITCH_POST_HOOK, "", "hook pos-troca (preview)")
    text = replace_exact(text, OLD_HP_UPD_HOOK, "", "hook de PS (painel)")
    text = replace_exact(text, OLD_HELD_UPD_HOOK, "", "hook de item (painel)")
    text = replace_exact(text, OLD_MED_UPD_HOOK, "", "hook de remedio (painel)")
    text = replace_exact(text, OLD_RARE_CANDY_HOOK, "", "hook de Rare Candy (painel)")
    text = replace_exact(text, OLD_EMPTY_SLOT_HOOK, NEW_EMPTY_SLOT_HOOK, "hook do slot vazio")
    text = replace_exact(text, OLD_WINDOWS_HOOK, NEW_WINDOWS_HOOK, "hook das janelas")
    text = replace_exact(text, OLD_UI_PAL_LOAD, NEW_UI_PAL_LOAD, "carga das paletas escuras")
    text = replace_exact(text, OLD_BOXES_HOOK, NEW_BOXES_HOOK, "hook das caixas")
    text = replace_function(text, OLD_NAV_SIG, NEW_NAV, "navegacao em grade 2x3")
    text = replace_exact(text, OLD_STDMSG_HOOK, NEW_STDMSG_HOOK, "hook da mensagem padrao")
    text = replace_exact(text, OLD_PRINT_COND, NEW_PRINT_COND, "condicao de fonte da mensagem")

    for old, new in BUTTON_RENAMES:
        text = replace_exact(text, old, new, f"referencia {old}")

    # Nao pode sobrar nenhuma referencia ao codigo removido.
    leftovers = [
        "SwSh_SetupBg1Backdrop", "SwSh_InitRightPanelWindows",
        "SwSh_DestroyPreviewSprite", "SwSh_UpdateSelectedPreview",
        "SwSh_UpdateSelectedInfoPanel", "sSwShPokeballBgPalette",
        "sSwShUiPalette", "sSwShFontWhite", "sSwShFontMale", "sSwShFontFemale",
        "sSwShPreviewOam", "sSwShPreviewSpriteTemplate",
        "sSwShHeaderWindowTemplate", "sSwShDetailsWindowTemplate",
        "sSwShSinglePartyMenuWindowTemplate", "sSwShDefaultPartyMsgWindowTemplate",
        "sSwShPartyMenuSpriteCoords", "sSwShPartyBoxInfoRects",
        "BlitBitmapToPartyWindow_SwSh", "SwSh_DrawEmptySlot", "SwSh_FillRectClipped",
        "TAG_SWSH_PREVIEW_PIC", "TAG_SWSH_PREVIEW_PAL", "SWSH_MON_PIC_SIZE",
        "SWSH_MON_PIC_BUF_SIZE", "SWSH_POKEBALL_TILE_START", "SWSH_POKEBALL_DIM_TILES",
        "SWSH_POKEBALL_PAL_NUM", "SWSH_UI_PAL_NUM",
        "swshPreviewSpriteId", "swshPreviewSlot", "swshHeaderWindowId",
        "swshDetailsWindowId",
    ]
    for token in leftovers:
        if token in text:
            raise ValueError(f"Referencia restante ao codigo removido: {token}")

    return text


def resolve_target(repo_dir: Path) -> Path:
    target = repo_dir / TARGET_REL
    if not target.is_file():
        raise FileNotFoundError(f"Nao foi possivel encontrar {TARGET_REL} em: {repo_dir}")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica a correcao da tela do grupo (2x3, caixas escuras) da v1.6."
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
        help="Simula as alteracoes sem modificar arquivos.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.",
    )
    args = parser.parse_args()

    try:
        target_path = resolve_target(args.repo.resolve())
    except FileNotFoundError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    original_text = target_path.read_text(encoding="utf-8")

    if MARKER in original_text:
        print(f"[SKIP] {target_path} ja possui '{MARKER}' aplicado. Nenhuma duplicacao feita.")
        return 0

    if args.check:
        print(f"[PENDENTE] {target_path} ainda nao possui '{MARKER}'.")
        return 2

    try:
        new_text = apply_patch(original_text)
    except ValueError as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"[DRY-RUN] {target_path}: aplicaria a correcao (marcador '{MARKER}').")
        print(f"[DRY-RUN] Tamanho: {len(original_text)} -> {len(new_text)} caracteres.")
        return 0

    target_path.write_text(new_text, encoding="utf-8")
    digest = hashlib.sha256(new_text.encode("utf-8")).hexdigest()
    print(f"[OK] {target_path} atualizado (marcador '{MARKER}').")
    print(f"[OK] SHA-256 do arquivo: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
