#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tela do time (Party) estilo Soul Gold (1.9).

Escolha do Eduardo (2026-12-11 23:37 BRT, comparativo-party/):
lista a esquerda sobre fundo azul-claro listrado, card branco
arredondado com icone/nome/barra de HP/HP/Lv e seta de cursor;
painel a direita cinza/branco com especie e Lv no topo, sprite
grande 64x64 sobre Pokebola cinza e "Item segurado" embaixo.

Credito: visual inspirado em Pokemon Soul Gold, de rahtak, cujo
readme autoriza uso de codigo e graficos com credito. Este porte
e uma RECRIACAO na engine do Generations (Emerald): nenhum byte,
tile ou codigo da ROM de terceiros foi copiado; paletas, seta e
layout foram desenhados aqui a partir da captura de referencia.

Escopo: somente PARTY_LAYOUT_SINGLE (campo, batalha simples,
choose-half/Frontier, contest, daycare, tutor, item, etc.).
DOUBLE/MULTI/MULTI_SHOWCASE ficam exatamente como estavam
(a Soul Gold nao tem layout de duplas para portar; mexer neles
seria risco sem referencia).

Adaptacoes Generations preservadas:
  - estrela shiny dourada depois do apelido (e no painel);
  - melhor golpe na Party: cor do apelido por efetividade
    (laranja/vermelho/cinza, sem verde; laranja escurecido
    para ler sobre o card claro);
  - barra de HP alinhada a coluna de texto (x do apelido);
  - textos pt-BR acentuados e nomes em caixa mista
    (especie/item/apelido padrao, botoes Confirmar/Cancelar,
    descricoes Pode/Nao pode...);
  - level cap: painel mostra "(limite)" quando o mon esta no
    limite de level por insignia (GetBadgeLevelCap);
  - 9 iniciais e Megas: preview usa a tabela de front pics
    do jogo (CreateMonPicSprite_HandleDeoxys), entao qualquer
    especie/forma/ovo/shiny aparece com a paleta certa.

VRAM (tiles BG, charBase 0): slots 0x060+6*48, painel 0x180
(12x18), botoes 0x258/0x266, msg padrao 0x274 (max 80),
WIN_MSG 0x2C4 (28x4), selecao/sim-nao/level-up 0x334
(max 160, nao simultaneos entre si) -- teto 0x3D4 < 0x400.
Sprite grande: 64 tiles OBJ + 1 paleta OBJ (tag da especie,
liberada ao trocar/sair); seta: 4 tiles OBJ + 1 paleta.

Uso: apply_party_soulgold_19.py --repo DIR [--dry-run] [--check]
State-aware e idempotente: marcador presente = SKIP (exit 0);
ancora inesperada = FAIL sem escrever nada. --check sai 1 se a
arvore mudaria, 0 se ja aplicada. --dry-run nao escreve.
Ordem na cadeia da 1.9: depois dos passos que criaram a Party
2x3/estrela/efetividade (ancora no bloco GEN16_PARTY_2X3_V1);
pode ser o ultimo passo de Party antes do Compile.
"""

import argparse
import re
import sys
from pathlib import Path

REL = "src/party_menu.c"
MARKER = "SOULGOLD_PARTY_19_V1"

# ------------------------------------------------------------------
# Bloco novo que substitui o bloco GEN16_PARTY_2X3_V1 inteiro.
# ------------------------------------------------------------------
NEW_BLOCK = r'''/* SOULGOLD_PARTY_19_V1: tela do time estilo Soul Gold (1.9).
   Visual inspirado em Pokemon Soul Gold (rahtak; o readme autoriza
   codigo e graficos com credito) e RECRIADO nesta engine: lista a
   esquerda sobre azul-claro listrado, card claro com icone, nome,
   barra de HP, HP e Lv, seta de cursor; painel a direita com
   especie/Lv, sprite grande 64x64 sobre Pokebola cinza e item
   segurado. Somente PARTY_LAYOUT_SINGLE; DOUBLE/MULTI/SHOWCASE
   nao sao tocados. Substitui o layout 2x3 escuro (GEN16). */
#define SOULGOLD_WIN_PANEL 7
#define SOULGOLD_TAG_ARROW 55130
#define SOULGOLD_SELECTION_BASE_BLOCK 0x334

static void BlitBitmapToPartyWindow_SoulGold(u8 windowId, u8 x, u8 y, u8 width, u8 height, bool8 hideHP);
static void SoulGold_DrawEmptySlot(u8 windowId);
static void SoulGold_LoadPalettes(void);
static void SoulGold_DrawBackgroundTilemap(void);
static void SoulGold_CreatePanelSprites(void);
static void SoulGold_DestroyPanelSprites(void);
static void SoulGold_ResetPanelState(void);
static void SoulGold_UpdatePanel(u8 slot);
static void SoulGold_HideArrow(void);
static void SoulGold_ToMixedCase(u8 *str);

// Cores dos cards claros. Cada entrada sobrescreve um indice do
// palBuffer (copia de gPartyMenuBg_Pal) usado por LOAD_PARTY_BOX_PAL:
// offsets1 {4,5,6} = borda, faixa superior, faixa inferior;
// offsets2 {1,7,8} = aba do icone, divisoria, reserva.
// Barra de HP (9,10), sexo (11,12), estrela (13) e efetividade
// (2,14,15) nao sao tocados aqui.
static const struct { u8 idx; u16 color; } sSoulGoldCardPalOverrides[] =
{
    // Normal: borda cinza, topo cinza-claro, baixo branco
    { 52, RGB(13, 16, 18)}, { 53, RGB(25, 25, 25)}, { 54, RGB(31, 31, 31)},
    { 49, RGB(22, 23, 24)}, { 55, RGB(17, 18, 19)}, { 56, RGB(31, 31, 31)},
    // Selecionado (cursor): borda azul-escura, topo azul-claro
    {116, RGB( 4, 13, 22)}, {117, RGB(20, 25, 29)}, {118, RGB(31, 31, 31)},
    { 97, RGB(16, 22, 27)}, {103, RGB(10, 17, 24)}, {104, RGB(31, 31, 31)},
    // Selecionado para acao (troca/Softboiled): borda laranja-escura
    {100, RGB(26, 13,  2)}, {101, RGB(29, 24, 18)}, {102, RGB(31, 31, 31)},
    {161, RGB(27, 20, 12)}, {167, RGB(22, 15,  6)}, {168, RGB(31, 31, 31)},
    // Desmaiado: cinzas apagados
    { 84, RGB(14, 14, 15)}, { 85, RGB(21, 21, 22)}, { 86, RGB(25, 25, 26)},
    { 81, RGB(18, 18, 19)}, { 87, RGB(15, 15, 16)}, { 88, RGB(25, 25, 26)},
    // Multi (parceiro; nao usado no SINGLE, mantido coerente)
    { 68, RGB(13, 16, 18)}, { 69, RGB(25, 25, 25)}, { 70, RGB(31, 31, 31)},
    { 65, RGB(22, 23, 24)}, { 71, RGB(17, 18, 19)}, { 72, RGB(31, 31, 31)},
    // Selecionado (multi)
    {132, RGB( 4, 13, 22)}, {133, RGB(20, 25, 29)}, {134, RGB(31, 31, 31)},
    // Selecionado (desmaiado)
    {148, RGB( 4, 13, 22)}, {149, RGB(21, 21, 22)}, {150, RGB(25, 25, 26)},
    // Slot vazio: borda azul-acinzentada sobre as listras
    { 17, RGB(11, 19, 25)}, { 27, RGB(15, 24, 29)}, { 28, RGB(15, 24, 29)},
};

// EDU_SHINY_STAR_V165 (mantida): estrela dourada depois do apelido,
// indice 13 da paleta do card, dourado carregado em
// LoadPartyBoxPalette em todos os estados. No card Soul Gold o
// apelido comeca em x=52 e tem no maximo 50 px, entao a estrela
// termina em no maximo 110 px, antes do sexo (x=114).
static const u8 sEduPartyShinyStarTile[32] =
{
    0x00, 0x00, 0x00, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
    0x00, 0xDD, 0xDD, 0x00,
    0xDD, 0xDD, 0xDD, 0xDD,
    0x00, 0xDD, 0xDD, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
};

static const u16 sEduPartyShinyStarGold = RGB(31, 28, 0);

// Paleta 9: fundo listrado, painel e barra de mensagem.
// 1 texto escuro, 2 sombra, 3 branco, 4/5 listras azul-claras,
// 6 azul medio, 7 azul escuro, 8 cinza do painel, 9 cinza do
// cabecalho, 10 borda cinza-escura, 11/12 Pokebola do painel,
// 13 dourado da estrela, 14 vermelho, 15 laranja-escuro.
static const u16 sSoulGoldPalette9[16] =
{
    RGB(15, 24, 29), RGB( 3,  4,  6), RGB(18, 18, 19), RGB(31, 31, 31),
    RGB(15, 24, 29), RGB(16, 25, 29), RGB( 8, 19, 26), RGB( 4, 15, 22),
    RGB(28, 28, 28), RGB(15, 15, 16), RGB(10, 13, 14), RGB(23, 23, 23),
    RGB(29, 29, 29), RGB(31, 28,  0), RGB(31,  0,  0), RGB(28, 12,  0),
};

// Paleta 10: bordas do fundo e faixa inferior (indices 4/5 azuis
// mais fortes); o resto espelha a paleta 9.
static const u16 sSoulGoldPalette10[16] =
{
    RGB( 8, 19, 26), RGB( 3,  4,  6), RGB(18, 18, 19), RGB(31, 31, 31),
    RGB( 8, 19, 26), RGB( 4, 15, 22), RGB( 8, 19, 26), RGB( 4, 15, 22),
    RGB(28, 28, 28), RGB(15, 15, 16), RGB(10, 13, 14), RGB(23, 23, 23),
    RGB(29, 29, 29), RGB(31, 28,  0), RGB(31,  0,  0), RGB(28, 12,  0),
};

static const u8 sSoulGoldTextDark[3] = {0, 1, 2};   // escuro/sombra
static const u8 sSoulGoldTextLight[3] = {0, 3, 10}; // branco/borda

static const u8 sSoulGoldTextHeldItem[] = _("Item segurado");
static const u8 sSoulGoldTextNone[] = _("Nenhum");
static const u8 sSoulGoldTextEgg[] = _("Ovo");
static const u8 sSoulGoldTextLimit[] = _(" (limite)");
static const u8 sSoulGoldTextConfirm[] = _("Confirmar");
static const u8 sSoulGoldTextCancel[] = _("Cancelar");
static const u8 sSoulGoldTextChooseConfirm[] = _("Escolha e confirme.");

// Descricoes do card em caixa mista (mesma ordem de
// sDescriptionStringTable / PARTYBOX_DESC_*).
static const u8 sSoulGoldDescNoUse[] = _("Sem uso.");
static const u8 sSoulGoldDescAble[] = _("Pode!");
static const u8 sSoulGoldDescFirst[] = _("Primeiro");
static const u8 sSoulGoldDescSecond[] = _("Segundo");
static const u8 sSoulGoldDescThird[] = _("Terceiro");
static const u8 sSoulGoldDescFourth[] = _("Quarto");
static const u8 sSoulGoldDescAble2[] = _("Pode");
static const u8 sSoulGoldDescNotAble[] = _("Não pode");
static const u8 sSoulGoldDescNotAble2[] = _("Não pode!");
static const u8 sSoulGoldDescLearned[] = _("Aprendeu");
static const u8 sSoulGoldDescHave[] = _("Tem");
static const u8 sSoulGoldDescDontHave[] = _("Não tem");
static const u8 *const sSoulGoldDescriptionTable[] =
{
    sSoulGoldDescNoUse, sSoulGoldDescAble, sSoulGoldDescFirst,
    sSoulGoldDescSecond, sSoulGoldDescThird, sSoulGoldDescFourth,
    sSoulGoldDescAble2, sSoulGoldDescNotAble, sSoulGoldDescAble,
    sSoulGoldDescNotAble2, sSoulGoldDescLearned, sSoulGoldDescHave,
    sSoulGoldDescDontHave,
};

// Janelas do SINGLE. Tiles: slots 0x060 (6x 16x3=48), WIN_MSG
// 0x2C4 (28x4), painel 0x180 (12x18). Botoes/mensagens/selecao
// tem templates proprios abaixo; teto total 0x3D4 < 0x400.
static const struct WindowTemplate sSoulGoldSinglePartyMenuWindowTemplate[] =
{
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 0,  .width = 16, .height = 3, .paletteNum = 3, .baseBlock = 0x060 },
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 3,  .width = 16, .height = 3, .paletteNum = 4, .baseBlock = 0x090 },
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 6,  .width = 16, .height = 3, .paletteNum = 5, .baseBlock = 0x0C0 },
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 9,  .width = 16, .height = 3, .paletteNum = 6, .baseBlock = 0x0F0 },
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 12, .width = 16, .height = 3, .paletteNum = 7, .baseBlock = 0x120 },
    { .bg = 0, .tilemapLeft = 1,  .tilemapTop = 15, .width = 16, .height = 3, .paletteNum = 8, .baseBlock = 0x150 },
    [WIN_MSG] = { .bg = 2, .tilemapLeft = 1, .tilemapTop = 15, .width = 28, .height = 4, .paletteNum = 14, .baseBlock = 0x2C4 },
    [SOULGOLD_WIN_PANEL] = { .bg = 0, .tilemapLeft = 18, .tilemapTop = 0, .width = 12, .height = 18, .paletteNum = 9, .baseBlock = 0x180 },
    DUMMY_WIN_TEMPLATE,
};

static const struct WindowTemplate sSoulGoldConfirmButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 16, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x258
};

static const struct WindowTemplate sSoulGoldCancelButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 23, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x266
};

static const struct WindowTemplate sSoulGoldMultiCancelButtonWindowTemplate =
{
    .bg = 0, .tilemapLeft = 23, .tilemapTop = 18, .width = 7, .height = 2, .paletteNum = 15, .baseBlock = 0x266
};

// Barra de instrucao na faixa inferior (sem moldura padrao: a
// moldura ocuparia a linha 17, por cima do ultimo card/painel).
static const struct WindowTemplate sSoulGoldMsgBarWindowTemplate =
{
    .bg = 2, .tilemapLeft = 1, .tilemapTop = 18, .width = 21, .height = 2, .paletteNum = 9, .baseBlock = 0x274
};

static const struct WindowTemplate sSoulGoldMsgBarHalfWindowTemplate =
{
    .bg = 2, .tilemapLeft = 1, .tilemapTop = 18, .width = 14, .height = 2, .paletteNum = 9, .baseBlock = 0x274
};

// Mensagens de 2 linhas: caixa sobreposta com moldura (temporaria,
// no BG2, por cima da lista/painel sem apagar os dois).
static const struct WindowTemplate sSoulGoldMsgOverlayWindowTemplate =
{
    .bg = 2, .tilemapLeft = 1, .tilemapTop = 15, .width = 20, .height = 4, .paletteNum = 14, .baseBlock = 0x274
};

static const struct WindowTemplate sSoulGoldMsgOverlayHalfWindowTemplate =
{
    .bg = 2, .tilemapLeft = 1, .tilemapTop = 15, .width = 16, .height = 4, .paletteNum = 14, .baseBlock = 0x274
};

// Icone, item, status, Pokebola (escondida no SINGLE: quem marca
// o cursor e a seta + borda azul + painel).
static const u8 sSoulGoldPartyMenuSpriteCoords[PARTY_SIZE][8] =
{
    { 32,  12, 42,  15, 70,  18, 24,  12 },
    { 32,  36, 42,  39, 70,  42, 24,  36 },
    { 32,  60, 42,  63, 70,  66, 24,  60 },
    { 32,  84, 42,  87, 70,  90, 24,  84 },
    { 32, 108, 42, 111, 70, 114, 24, 108 },
    { 32, 132, 42, 135, 70, 138, 24, 132 },
};

// Card 128x24: apelido/sexo na faixa superior, barra de HP
// alinhada ao apelido (x=52) e Lv/HP na faixa inferior.
static const struct PartyMenuBoxInfoRects sSoulGoldPartyBoxInfoRects =
{
    .blitFunc = BlitBitmapToPartyWindow_SoulGold,
    .dimensions =
    {
        52,  0, 56, 8,  // Nickname
        52, 11, 28, 8,  // Level
        114, 0,  8, 8,  // Gender
        82, 11, 24, 8,  // Current HP
        100, 11, 24, 8, // Max HP
        52, 11, 64, 0,  // HP Bar (x, y, maxWidth)
    },
    .descTextLeft = 52,
    .descTextTop = 10,
    .descTextWidth = 72,
    .descTextHeight = 12,
};

// Estado do painel/seta (EWRAM estatica, poucos bytes).
static EWRAM_DATA u8 sSoulGoldPreviewSpriteId = SPRITE_NONE;
static EWRAM_DATA u8 sSoulGoldArrowSpriteId = SPRITE_NONE;
static EWRAM_DATA u8 sSoulGoldPanelSlot = 0xFF;
static EWRAM_DATA bool8 sSoulGoldPanelReady = FALSE;
static EWRAM_DATA u16 sSoulGoldPreviewSpecies = SPECIES_NONE;
static EWRAM_DATA u32 sSoulGoldPreviewPersonality = 0;
static EWRAM_DATA u32 sSoulGoldPreviewOtId = 0;

// Seta de cursor 16x16 desenhada aqui (preta, contorno branco),
// no espirito da seta da Soul Gold. 4 tiles 4bpp.
static const u8 sSoulGoldArrowGfx[128] =
{
    0x00, 0x22, 0x00, 0x00, 0x00, 0x21, 0x02, 0x00, 0x00, 0x11, 0x21, 0x02, 0x00, 0x11, 0x11, 0x22,
    0x00, 0x11, 0x11, 0x11, 0x00, 0x11, 0x11, 0x11, 0x00, 0x11, 0x11, 0x11, 0x00, 0x11, 0x11, 0x11,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02, 0x00, 0x00, 0x00,
    0x22, 0x00, 0x00, 0x00, 0x21, 0x22, 0x00, 0x00, 0x11, 0x21, 0x22, 0x00, 0x11, 0x11, 0x21, 0x00,
    0x00, 0x11, 0x11, 0x11, 0x00, 0x11, 0x11, 0x11, 0x00, 0x11, 0x11, 0x11, 0x00, 0x11, 0x11, 0x11,
    0x00, 0x11, 0x11, 0x22, 0x00, 0x11, 0x21, 0x02, 0x00, 0x21, 0x02, 0x00, 0x00, 0x22, 0x00, 0x00,
    0x11, 0x11, 0x21, 0x00, 0x11, 0x21, 0x22, 0x00, 0x21, 0x22, 0x00, 0x00, 0x22, 0x00, 0x00, 0x00,
    0x02, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
};

static const u16 sSoulGoldArrowPal[16] =
{
    RGB(0, 0, 0), RGB(2, 2, 3), RGB(31, 31, 31), 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
};

static const struct SpriteSheet sSoulGoldArrowSheet =
{
    sSoulGoldArrowGfx, sizeof(sSoulGoldArrowGfx), SOULGOLD_TAG_ARROW
};

static const struct SpritePalette sSoulGoldArrowPalette =
{
    sSoulGoldArrowPal, SOULGOLD_TAG_ARROW
};

static const struct OamData sSoulGoldArrowOam =
{
    .shape = SPRITE_SHAPE(16x16),
    .size = SPRITE_SIZE(16x16),
    .priority = 0,
};

static const struct SpriteTemplate sSoulGoldArrowTemplate =
{
    .tileTag = SOULGOLD_TAG_ARROW,
    .paletteTag = SOULGOLD_TAG_ARROW,
    .oam = &sSoulGoldArrowOam,
    .anims = gDummySpriteAnimTable,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

static void SoulGold_ResetPanelState(void)
{
    sSoulGoldPreviewSpriteId = SPRITE_NONE;
    sSoulGoldArrowSpriteId = SPRITE_NONE;
    sSoulGoldPanelSlot = 0xFF;
    sSoulGoldPanelReady = FALSE;
    sSoulGoldPreviewSpecies = SPECIES_NONE;
    sSoulGoldPreviewPersonality = 0;
    sSoulGoldPreviewOtId = 0;
}

static void SoulGold_LoadPalettes(void)
{
    u8 i;
    u16 color;

    if (sPartyMenuInternal == NULL)
        return;
    for (i = 0; i < ARRAY_COUNT(sSoulGoldCardPalOverrides); i++)
        sPartyMenuInternal->palBuffer[sSoulGoldCardPalOverrides[i].idx] = sSoulGoldCardPalOverrides[i].color;

    // Texto escuro sobre card claro nas 6 paletas de slot:
    // 2 = sombra cinza (tambem o cinza do "sem efeito"),
    // 3 = texto principal, 15 = laranja-escuro do super efetivo
    // (o laranja claro original sumia no branco; continua laranja,
    // sem verde, como decidido). O vermelho do pouco efetivo (14)
    // ja e carregado por LoadPartyBoxPalette.
    for (i = 3; i <= 8; i++)
    {
        color = RGB(19, 19, 20);
        LoadPalette(&color, BG_PLTT_ID(i) + 2, PLTT_SIZEOF(1));
        color = RGB(3, 4, 6);
        LoadPalette(&color, BG_PLTT_ID(i) + 3, PLTT_SIZEOF(1));
        color = RGB(28, 12, 0);
        LoadPalette(&color, BG_PLTT_ID(i) + 15, PLTT_SIZEOF(1));
    }

    LoadPalette(sSoulGoldPalette9, BG_PLTT_ID(9), PLTT_SIZE_4BPP);
    LoadPalette(sSoulGoldPalette10, BG_PLTT_ID(10), PLTT_SIZE_4BPP);

    // Botoes Confirmar/Cancelar em cinza (normal) e azul (cursor),
    // no lugar do roxo: paletas 1/2 so servem aos botoes no SINGLE.
    color = RGB(10, 13, 14);
    LoadPalette(&color, BG_PLTT_ID(1) + 1, PLTT_SIZEOF(1));
    color = RGB(15, 15, 16);
    LoadPalette(&color, BG_PLTT_ID(1) + 4, PLTT_SIZEOF(1));
    color = RGB(18, 18, 19);
    LoadPalette(&color, BG_PLTT_ID(1) + 5, PLTT_SIZEOF(1));
    color = RGB(8, 19, 26);
    LoadPalette(&color, BG_PLTT_ID(1) + 15, PLTT_SIZEOF(1));
    color = RGB(4, 15, 22);
    LoadPalette(&color, BG_PLTT_ID(2) + 1, PLTT_SIZEOF(1));
    color = RGB(8, 19, 26);
    LoadPalette(&color, BG_PLTT_ID(2) + 4, PLTT_SIZEOF(1));
    color = RGB(16, 25, 29);
    LoadPalette(&color, BG_PLTT_ID(2) + 5, PLTT_SIZEOF(1));
    color = RGB(31, 31, 31);
    LoadPalette(&color, BG_PLTT_ID(2) + 15, PLTT_SIZEOF(1));
}

// Fundo do SINGLE no BG1: listras azul-claras a esquerda, painel
// a direita (coberto pela janela do painel) e faixa inferior azul.
// Tiles solidos ja existentes no bg da Party: 14 (indice 4) e
// 33 (indice 5); quem colore sao as paletas 9/10 acima.
static void SoulGold_DrawBackgroundTilemap(void)
{
    u16 *tilemap = (u16 *)sPartyBgTilemapBuffer;
    u8 x, y;

    if (tilemap == NULL)
        return;
    for (y = 0; y < 20; y++)
    {
        for (x = 0; x < 30; x++)
        {
            u16 tile;
            u16 pal;
            if (y >= 18)
            {
                tile = 14;
                pal = 10;
            }
            else if (x >= 18)
            {
                tile = 33;
                pal = 9;
            }
            else if (x == 0 || x == 17)
            {
                tile = 14;
                pal = 10;
            }
            else
            {
                tile = ((y >> 1) & 1) ? 33 : 14;
                pal = 9;
            }
            tilemap[y * 32 + x] = tile | (pal << 12);
        }
    }
    ScheduleBgCopyTilemapToVram(1);
}

static void SoulGold_FillRectClipped(u8 windowId, u8 color, s16 rx, s16 ry, s16 rw, s16 rh, s16 cx, s16 cy, s16 cw, s16 ch)
{
    s16 x1 = (rx > cx) ? rx : cx;
    s16 y1 = (ry > cy) ? ry : cy;
    s16 x2 = ((rx + rw) < (cx + cw)) ? (rx + rw) : (cx + cw);
    s16 y2 = ((ry + rh) < (cy + ch)) ? (ry + rh) : (cy + ch);

    if (x2 > x1 && y2 > y1)
        FillWindowPixelRect(windowId, color, x1, y1, x2 - x1, y2 - y1);
}

static void BlitBitmapToPartyWindow_SoulGold(u8 windowId, u8 x, u8 y, u8 width, u8 height, bool8 hideHP)
{
    s16 cx, cy, cw, ch;
    u8 borderColor = sPartyBoxPalOffsets1[0];
    u8 topColor    = sPartyBoxPalOffsets1[1];
    u8 bottomColor = sPartyBoxPalOffsets1[2];
    u8 tabColor    = sPartyBoxPalOffsets2[0];
    u8 divColor    = sPartyBoxPalOffsets2[1];

    if (width == 0 && height == 0)
    {
        cx = 0;
        cy = 0;
        cw = 128;
        ch = 24;
    }
    else
    {
        cx = x * 8;
        cy = y * 8;
        cw = width * 8;
        ch = height * 8;
        if (cy >= 8 && ch <= 8)
        {
            cy -= 4;
            ch += 4;
        }
        if (cx + cw > 128)
            cw = 128 - cx;
        if (cy + ch > 24)
            ch = 24 - cy;
    }

    // Cantos transparentes (arredondado) e corpo do card
    SoulGold_FillRectClipped(windowId, 0,           0,  0, 128, 24, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, bottomColor, 1,  1, 126, 22, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, topColor,    1,  1, 126, 10, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, tabColor,    1,  1,  44, 22, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, divColor,   45,  1,   1, 22, cx, cy, cw, ch);

    // Bordas e chanfro
    SoulGold_FillRectClipped(windowId, borderColor,   2,  0, 124, 1, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, borderColor,   2, 23, 124, 1, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, borderColor,   0,  2,   1, 20, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, borderColor, 127,  2,   1, 20, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, borderColor,   1,  1,   1,  1, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, borderColor, 126,  1,   1,  1, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, borderColor,   1, 22,   1,  1, cx, cy, cw, ch);
    SoulGold_FillRectClipped(windowId, borderColor, 126, 22,   1,  1, cx, cy, cw, ch);

    if (!hideHP)
    {
        // Trilha da barra alinhada ao apelido (52,11,64)
        SoulGold_FillRectClipped(windowId, divColor,    50, 10, 68, 5, cx, cy, cw, ch);
        SoulGold_FillRectClipped(windowId, bottomColor, 51, 11, 66, 3, cx, cy, cw, ch);
    }
}

static void SoulGold_DrawEmptySlot(u8 windowId)
{
    u8 borderColor = sPartyBoxNoMonPalOffsets[0];

    // Vazio: so a borda fina sobre as listras azuis
    FillWindowPixelRect(windowId, 0,           0,  0, 128, 24);
    FillWindowPixelRect(windowId, borderColor, 2,  0, 124,  1);
    FillWindowPixelRect(windowId, borderColor, 2, 23, 124,  1);
    FillWindowPixelRect(windowId, borderColor, 0,  2,   1, 20);
    FillWindowPixelRect(windowId, borderColor, 127, 2,   1, 20);
    FillWindowPixelRect(windowId, borderColor, 1,  1,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 126, 1,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 1, 22,   1,  1);
    FillWindowPixelRect(windowId, borderColor, 126, 22,  1,  1);
}

// "BULBASAUR" -> "Bulbasaur", "MR. MIME" -> "Mr. Mime",
// "HO-OH" -> "Ho-Oh", "PEROLA" (com acento) -> "Perola" acentuado.
// Siglas com numero (TM01/HM02) ficam em caixa alta.
static u8 SoulGold_LowerChar(u8 c)
{
    if (c >= CHAR_A && c <= CHAR_Z)
        return c + (CHAR_a - CHAR_A);
    switch (c)
    {
    case CHAR_A_GRAVE: return CHAR_a_GRAVE;
    case CHAR_A_ACUTE: return CHAR_a_ACUTE;
    case CHAR_A_CIRCUMFLEX: return CHAR_a_CIRCUMFLEX;
    case CHAR_A_TILDE: return CHAR_a_TILDE;
    case CHAR_C_CEDILLA: return CHAR_c_CEDILLA;
    case CHAR_E_GRAVE: return CHAR_e_GRAVE;
    case CHAR_E_ACUTE: return CHAR_e_ACUTE;
    case CHAR_E_CIRCUMFLEX: return CHAR_e_CIRCUMFLEX;
    case CHAR_I_ACUTE: return CHAR_i_ACUTE;
    case CHAR_I_CIRCUMFLEX: return CHAR_i_CIRCUMFLEX;
    case CHAR_O_GRAVE: return CHAR_o_GRAVE;
    case CHAR_O_ACUTE: return CHAR_o_ACUTE;
    case CHAR_O_CIRCUMFLEX: return CHAR_o_CIRCUMFLEX;
    case CHAR_O_TILDE: return CHAR_o_TILDE;
    case CHAR_U_GRAVE: return CHAR_u_GRAVE;
    case CHAR_U_ACUTE: return CHAR_u_ACUTE;
    case CHAR_U_CIRCUMFLEX: return CHAR_u_CIRCUMFLEX;
    default: return c;
    }
}

static void SoulGold_ToMixedCase(u8 *str)
{
    u8 i;
    bool8 capNext = TRUE;

    for (i = 0; str[i] != EOS; i++)
    {
        u8 c = str[i];
        if (c == CHAR_SPACE || c == CHAR_HYPHEN)
        {
            capNext = TRUE;
            continue;
        }
        // TM01/HM02 e afins: palavra curta seguida de numero
        if ((c == CHAR_T || c == CHAR_H) && str[i + 1] >= CHAR_0 && str[i + 1] <= CHAR_9)
            capNext = FALSE;
        else if (!capNext)
            str[i] = SoulGold_LowerChar(c);
        if (c != CHAR_PERIOD)
            capNext = FALSE;
    }
}

static void SoulGold_HideArrow(void)
{
    if (sSoulGoldArrowSpriteId != SPRITE_NONE)
        gSprites[sSoulGoldArrowSpriteId].invisible = TRUE;
}

static void SoulGold_DestroyPanelSprites(void)
{
    if (sSoulGoldPreviewSpriteId != SPRITE_NONE)
    {
        FreeAndDestroyMonPicSprite(sSoulGoldPreviewSpriteId);
        sSoulGoldPreviewSpriteId = SPRITE_NONE;
    }
    if (sSoulGoldArrowSpriteId != SPRITE_NONE)
    {
        DestroySprite(&gSprites[sSoulGoldArrowSpriteId]);
        FreeSpriteTilesByTag(SOULGOLD_TAG_ARROW);
        FreeSpritePaletteByTag(SOULGOLD_TAG_ARROW);
        sSoulGoldArrowSpriteId = SPRITE_NONE;
    }
    sSoulGoldPanelReady = FALSE;
    sSoulGoldPanelSlot = 0xFF;
    sSoulGoldPreviewSpecies = SPECIES_NONE;
}

static void SoulGold_CreatePanelSprites(void)
{
    u8 slot = (gPartyMenu.slotId < PARTY_SIZE) ? gPartyMenu.slotId : 0;

    LoadSpriteSheet(&sSoulGoldArrowSheet);
    LoadSpritePalette(&sSoulGoldArrowPalette);
    sSoulGoldArrowSpriteId = CreateSprite(&sSoulGoldArrowTemplate, 8, 12, 0);
    sSoulGoldPanelReady = TRUE;
    SoulGold_UpdatePanel(slot);
}

// Painel direito: especie/Lv, sprite grande sobre Pokebola cinza
// e item segurado. Chamado ao mover o cursor (AnimatePartySlot),
// ao trocar de mon e quando o item segurado muda.
static void SoulGold_UpdatePanel(u8 slot)
{
    struct Pokemon *mon;
    u16 species;
    u32 personality;
    u32 otId;
    u8 text[32];
    s32 nameWidth;
    s16 y;

    if (!sSoulGoldPanelReady || gPartyMenu.layout != PARTY_LAYOUT_SINGLE || slot >= PARTY_SIZE)
        return;
    mon = &gPlayerParty[slot];
    if (GetMonData(mon, MON_DATA_SPECIES) == SPECIES_NONE)
        return;
    sSoulGoldPanelSlot = slot;

    // Seta apontando para o card selecionado
    if (sSoulGoldArrowSpriteId != SPRITE_NONE)
    {
        gSprites[sSoulGoldArrowSpriteId].x = 8;
        gSprites[sSoulGoldArrowSpriteId].y = slot * 24 + 12;
        gSprites[sSoulGoldArrowSpriteId].invisible = FALSE;
    }

    // Fundo do painel e bordas
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 8, 0, 0, 96, 144);
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 10, 0, 0, 2, 144);
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 10, 94, 0, 2, 144);

    // Cabecalho: especie (cinza) + Lv (branco)
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 10, 4, 4, 88, 34);
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 9, 5, 5, 86, 19);
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 3, 5, 24, 86, 13);

    if (GetMonData(mon, MON_DATA_IS_EGG))
        StringCopy(text, sSoulGoldTextEgg);
    else
    {
        StringCopy(text, gSpeciesNames[GetMonData(mon, MON_DATA_SPECIES)]);
        SoulGold_ToMixedCase(text);
    }
    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_NORMAL, 8, 6, 0, 0, sSoulGoldTextLight, TEXT_SKIP_DRAW, text);
    nameWidth = GetStringWidth(FONT_NORMAL, text, 0);
    if (IsMonShiny(mon) && !GetMonData(mon, MON_DATA_IS_EGG))
        BlitBitmapToWindow(SOULGOLD_WIN_PANEL, sEduPartyShinyStarTile, 10 + nameWidth, 8, 8, 8);

    ConvertIntToDecimalStringN(gStringVar2, GetMonData(mon, MON_DATA_LEVEL), STR_CONV_MODE_LEFT_ALIGN, 3);
    StringCopy(text, gText_LevelSymbol);
    StringAppend(text, gStringVar2);
    if (!GetMonData(mon, MON_DATA_IS_EGG)
        && GetMonData(mon, MON_DATA_LEVEL) >= GetBadgeLevelCap()
        && GetBadgeLevelCap() < 100)
        StringAppend(text, sSoulGoldTextLimit);
    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_SMALL, 8, 25, 0, 0, sSoulGoldTextDark, TEXT_SKIP_DRAW, text);

    // Pokebola cinza de fundo (circulo por linhas)
    for (y = -32; y <= 32; y++)
    {
        s16 dx = 0;
        while ((dx + 1) * (dx + 1) + y * y <= 32 * 32)
            dx++;
        FillWindowPixelRect(SOULGOLD_WIN_PANEL, (y < -3) ? 11 : 12, 48 - dx, 82 + y, dx * 2 + 1, 1);
    }
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 3, 16, 79, 65, 7);
    for (y = -10; y <= 10; y++)
    {
        s16 dx = 0;
        while ((dx + 1) * (dx + 1) + y * y <= 10 * 10)
            dx++;
        FillWindowPixelRect(SOULGOLD_WIN_PANEL, 10, 48 - dx, 82 + y, dx * 2 + 1, 1);
    }
    for (y = -7; y <= 7; y++)
    {
        s16 dx = 0;
        while ((dx + 1) * (dx + 1) + y * y <= 7 * 7)
            dx++;
        FillWindowPixelRect(SOULGOLD_WIN_PANEL, 3, 48 - dx, 82 + y, dx * 2 + 1, 1);
    }

    // Item segurado
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 10, 4, 116, 88, 24);
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 9, 5, 117, 86, 11);
    FillWindowPixelRect(SOULGOLD_WIN_PANEL, 3, 5, 128, 86, 11);
    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_SMALL, 8, 117, 0, 0, sSoulGoldTextLight, TEXT_SKIP_DRAW, sSoulGoldTextHeldItem);
    if (GetMonData(mon, MON_DATA_HELD_ITEM) == ITEM_NONE)
        StringCopy(text, sSoulGoldTextNone);
    else
    {
        CopyItemName(GetMonData(mon, MON_DATA_HELD_ITEM), text);
        SoulGold_ToMixedCase(text);
    }
    AddTextPrinterParameterized4(SOULGOLD_WIN_PANEL, FONT_SMALL, 8, 129, 0, 0, sSoulGoldTextDark, TEXT_SKIP_DRAW, text);

    PutWindowTilemap(SOULGOLD_WIN_PANEL);
    CopyWindowToVram(SOULGOLD_WIN_PANEL, COPYWIN_GFX);
    ScheduleBgCopyTilemapToVram(0);

    // Sprite grande: so recria quando o mon muda de verdade
    species = GetMonData(mon, MON_DATA_SPECIES_OR_EGG);
    personality = GetMonData(mon, MON_DATA_PERSONALITY);
    otId = GetMonData(mon, MON_DATA_OT_ID);
    if (species != sSoulGoldPreviewSpecies
        || personality != sSoulGoldPreviewPersonality
        || otId != sSoulGoldPreviewOtId
        || sSoulGoldPreviewSpriteId == SPRITE_NONE)
    {
        const struct CompressedSpritePalette *pal;
        u16 spriteId;

        if (sSoulGoldPreviewSpriteId != SPRITE_NONE)
        {
            FreeAndDestroyMonPicSprite(sSoulGoldPreviewSpriteId);
            sSoulGoldPreviewSpriteId = SPRITE_NONE;
        }
        pal = GetMonSpritePalStructFromOtIdPersonality(species, otId, personality);
        spriteId = CreateMonPicSprite_HandleDeoxys(species, otId, personality, TRUE, 192, 82, 0, pal->tag);
        if (spriteId != 0xFFFF)
        {
            sSoulGoldPreviewSpriteId = spriteId;
            // Atras do BG2 (acoes/mensagens), na frente do painel
            gSprites[spriteId].oam.priority = 1;
            gSprites[spriteId].animPaused = TRUE;
            if (!IsMonSpriteNotFlipped(species))
                gSprites[spriteId].hFlip = TRUE;
        }
        sSoulGoldPreviewSpecies = species;
        sSoulGoldPreviewPersonality = personality;
        sSoulGoldPreviewOtId = otId;
    }
}

/* SOULGOLD_PARTY_19_V1_END */'''

# ------------------------------------------------------------------
# Edicoes ancoradas fora do bloco principal.
# Cada par (old, new) precisa ocorrer exatamente 1 vez (salvo nota).
# ------------------------------------------------------------------
EDITS = [
    # Include do sprite grande (front pic com shiny/Deoxys/Mega/ovo)
    (
        '#include "battle_setup.h"\n',
        '#include "battle_setup.h"\n#include "trainer_pokemon_sprites.h" /* SOULGOLD_PARTY_19_V1 */\n',
    ),
    # Reset do estado do painel ao abrir o menu
    (
        "    ResetPartyMenu();\n    sPartyMenuInternal = Alloc(sizeof(struct PartyMenuInternal));",
        "    ResetPartyMenu();\n    SoulGold_ResetPanelState(); /* SOULGOLD_PARTY_19_V1 */\n    sPartyMenuInternal = Alloc(sizeof(struct PartyMenuInternal));",
    ),
    # Fundo listrado depois de descomprimir o tilemap vanilla
    (
        "            LZDecompressWram(gPartyMenuBg_Tilemap, sPartyBgTilemapBuffer);\n            sPartyMenuInternal->data[0]++;",
        "            LZDecompressWram(gPartyMenuBg_Tilemap, sPartyBgTilemapBuffer);\n"
        "            if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n"
        "                SoulGold_DrawBackgroundTilemap(); /* SOULGOLD_PARTY_19_V1 */\n"
        "            sPartyMenuInternal->data[0]++;",
    ),
    (
        "        // GEN16_PARTY_2X3_V1: sem backdrop de Pokebola; fica o fundo verde\n"
        "        // vanilla do grupo (o backdrop deixava o preview preto).",
        "        // SOULGOLD_PARTY_19_V1: fundo listrado/painel ja desenhados\n"
        "        // no tilemap do BG1 (SoulGold_DrawBackgroundTilemap).",
    ),
    # Liberar preview/seta em toda saida (FreePartyPointers)
    (
        "static void FreePartyPointers(void)\n{\n    if (sPartyMenuInternal)",
        "static void FreePartyPointers(void)\n{\n    SoulGold_DestroyPanelSprites(); /* SOULGOLD_PARTY_19_V1 */\n    if (sPartyMenuInternal)",
    ),
    # Criar painel/seta/sprite grande antes do fade (estado 19)
    (
        "    case 19:\n        gMain.state++;\n        break;",
        "    case 19:\n"
        "        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n"
        "            SoulGold_CreatePanelSprites(); /* SOULGOLD_PARTY_19_V1 */\n"
        "        gMain.state++;\n        break;",
    ),
    # Boxes do SINGLE usam rects/coords Soul Gold
    (
        "            sPartyMenuBoxes[i].infoRects = &sGen16PartyBoxInfoRects;\n"
        "            sPartyMenuBoxes[i].spriteCoords = sGen16PartyMenuSpriteCoords[i];",
        "            sPartyMenuBoxes[i].infoRects = &sSoulGoldPartyBoxInfoRects;\n"
        "            sPartyMenuBoxes[i].spriteCoords = sSoulGoldPartyMenuSpriteCoords[i];",
    ),
    # Painel/seta acompanham o cursor (AnimatePartySlot)
    (
        "void AnimatePartySlot(u8 slot, u8 animNum)\n{\n    u8 spriteId;\n",
        "void AnimatePartySlot(u8 slot, u8 animNum)\n{\n    u8 spriteId;\n\n"
        "    /* SOULGOLD_PARTY_19_V1: painel e seta seguem o cursor */\n"
        "    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && animNum == 1)\n"
        "    {\n"
        "        if (slot < PARTY_SIZE)\n"
        "            SoulGold_UpdatePanel(slot);\n"
        "        else\n"
        "            SoulGold_HideArrow();\n"
        "    }\n",
    ),
    # Janelas do SINGLE + paletas Soul Gold + painel limpo
    (
        "        InitWindows(sGen16SinglePartyMenuWindowTemplate);",
        "        InitWindows(sSoulGoldSinglePartyMenuWindowTemplate);",
    ),
    (
        "    if (layout == PARTY_LAYOUT_SINGLE)\n        Gen16_LoadDarkBoxPalettes();",
        "    if (layout == PARTY_LAYOUT_SINGLE)\n"
        "    {\n"
        "        SoulGold_LoadPalettes(); /* SOULGOLD_PARTY_19_V1 */\n"
        "        FillWindowPixelBuffer(SOULGOLD_WIN_PANEL, PIXEL_FILL(8));\n"
        "    }",
    ),
    # Botoes: templates novos + texto em caixa mista no SINGLE
    (
        "            confirmWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sGen16ConfirmButtonWindowTemplate : &sConfirmButtonWindowTemplate);\n"
        "            FillWindowPixelBuffer(confirmWindowId, PIXEL_FILL(0));\n"
        "            mainOffset = GetStringCenterAlignXOffset(FONT_SMALL, gMenuText_Confirm, 48);\n"
        "            AddTextPrinterParameterized4(confirmWindowId, FONT_SMALL, mainOffset, 1, 0, 0, sFontColorTable[0], TEXT_SKIP_DRAW, gMenuText_Confirm);",
        "            confirmWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sSoulGoldConfirmButtonWindowTemplate : &sConfirmButtonWindowTemplate);\n"
        "            FillWindowPixelBuffer(confirmWindowId, PIXEL_FILL(0));\n"
        "            mainOffset = GetStringCenterAlignXOffset(FONT_SMALL, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextConfirm : gMenuText_Confirm, 48);\n"
        "            AddTextPrinterParameterized4(confirmWindowId, FONT_SMALL, mainOffset, 1, 0, 0, sFontColorTable[0], TEXT_SKIP_DRAW, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextConfirm : gMenuText_Confirm);",
    ),
    (
        "            cancelWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sGen16MultiCancelButtonWindowTemplate : &sMultiCancelButtonWindowTemplate);",
        "            cancelWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sSoulGoldMultiCancelButtonWindowTemplate : &sMultiCancelButtonWindowTemplate);",
    ),
    (
        "            cancelWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sGen16CancelButtonWindowTemplate : &sCancelButtonWindowTemplate);",
        "            cancelWindowId = AddWindow(gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? &sSoulGoldCancelButtonWindowTemplate : &sCancelButtonWindowTemplate);",
    ),
    (
        "            mainOffset = GetStringCenterAlignXOffset(FONT_SMALL, gText_Cancel, 48);\n"
        "            AddTextPrinterParameterized3(cancelWindowId, FONT_SMALL, mainOffset + offset, 1, sFontColorTable[0], TEXT_SKIP_DRAW, gText_Cancel);",
        "            mainOffset = GetStringCenterAlignXOffset(FONT_SMALL, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextCancel : gText_Cancel, 48);\n"
        "            AddTextPrinterParameterized3(cancelWindowId, FONT_SMALL, mainOffset + offset, 1, sFontColorTable[0], TEXT_SKIP_DRAW, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? sSoulGoldTextCancel : gText_Cancel);",
    ),
    # Slot vazio Soul Gold
    (
        "    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n        Gen16_DrawEmptySlot(windowId);",
        "    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n        SoulGold_DrawEmptySlot(windowId);",
    ),
    # Apelido padrao (nome da especie) em caixa mista no SINGLE;
    # apelido do jogador fica como ele escreveu.
    (
        "        GetMonNickname(mon, nickname);\n        /* EDU TYPE EFFECTIVENESS PARTY NICKNAME */",
        "        GetMonNickname(mon, nickname);\n"
        "        /* SOULGOLD_PARTY_19_V1: nome em caixa mista */\n"
        "        if (menuBox->infoRects == &sSoulGoldPartyBoxInfoRects\n"
        "            && StringCompare(nickname, gSpeciesNames[GetMonData(mon, MON_DATA_SPECIES)]) == 0)\n"
        "            SoulGold_ToMixedCase(nickname);\n"
        "        /* EDU TYPE EFFECTIVENESS PARTY NICKNAME */",
    ),
    (
        "                eduNickname[2] = colorIndex;\n                GetMonNickname(mon, eduNickname + 3);",
        "                eduNickname[2] = colorIndex;\n                StringCopy(eduNickname + 3, nickname); /* SOULGOLD: ja em caixa mista */",
    ),
    # Estrela shiny no card Soul Gold
    (
        "        // EDU_SHINY_STAR_V165: estrela dourada depois do apelido, so no\n"
        "        // layout Gen16 2x3 (infoRects == &sGen16PartyBoxInfoRects). DOUBLE /",
        "        // EDU_SHINY_STAR_V165: estrela dourada depois do apelido, so no\n"
        "        // layout Soul Gold (infoRects == &sSoulGoldPartyBoxInfoRects). DOUBLE /",
    ),
    (
        "        if (menuBox->infoRects == &sGen16PartyBoxInfoRects && IsMonShiny(mon) && !GetMonData(mon, MON_DATA_IS_EGG))",
        "        if (menuBox->infoRects == &sSoulGoldPartyBoxInfoRects && IsMonShiny(mon) && !GetMonData(mon, MON_DATA_IS_EGG))",
    ),
    # Descricao do card em caixa mista + fonte pequena no SINGLE
    (
        "    if (c != 2)\n        AddTextPrinterParameterized3(menuBox->windowId, FONT_NORMAL, menuBox->infoRects->descTextLeft, menuBox->infoRects->descTextTop, sFontColorTable[0], 0, sDescriptionStringTable[stringID]);",
        "    if (c != 2)\n"
        "    {\n"
        "        if (menuBox->infoRects == &sSoulGoldPartyBoxInfoRects)\n"
        "            AddTextPrinterParameterized3(menuBox->windowId, FONT_SMALL, menuBox->infoRects->descTextLeft, menuBox->infoRects->descTextTop, sFontColorTable[0], 0, sSoulGoldDescriptionTable[stringID]);\n"
        "        else\n"
        "            AddTextPrinterParameterized3(menuBox->windowId, FONT_NORMAL, menuBox->infoRects->descTextLeft, menuBox->infoRects->descTextTop, sFontColorTable[0], 0, sDescriptionStringTable[stringID]);\n"
        "    }",
    ),
    # Pokebola do card escondida no SINGLE (seta marca o cursor);
    # o sprite continua existindo para slide/troca nao quebrarem.
    (
        "static void CreatePartyMonPokeballSprite(struct Pokemon *mon, struct PartyMenuBox *menuBox)\n"
        "{\n"
        "    if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE)\n"
        "        menuBox->pokeballSpriteId = CreateSprite(&sSpriteTemplate_MenuPokeball, menuBox->spriteCoords[6], menuBox->spriteCoords[7], 8);\n"
        "}",
        "static void CreatePartyMonPokeballSprite(struct Pokemon *mon, struct PartyMenuBox *menuBox)\n"
        "{\n"
        "    if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE)\n"
        "    {\n"
        "        menuBox->pokeballSpriteId = CreateSprite(&sSpriteTemplate_MenuPokeball, menuBox->spriteCoords[6], menuBox->spriteCoords[7], 8);\n"
        "        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n"
        "            gSprites[menuBox->pokeballSpriteId].invisible = TRUE; /* SOULGOLD_PARTY_19_V1 */\n"
        "    }\n"
        "}",
    ),
    # Painel atualiza quando o item segurado muda sem mover o cursor
    (
        "static void UpdatePartyMonHeldItemSprite(struct Pokemon *mon, struct PartyMenuBox *menuBox)\n"
        "{\n"
        "    ShowOrHideHeldItemSprite(GetMonData(mon, MON_DATA_HELD_ITEM), menuBox);\n"
        "}",
        "static void UpdatePartyMonHeldItemSprite(struct Pokemon *mon, struct PartyMenuBox *menuBox)\n"
        "{\n"
        "    ShowOrHideHeldItemSprite(GetMonData(mon, MON_DATA_HELD_ITEM), menuBox);\n"
        "    /* SOULGOLD_PARTY_19_V1: item segurado do painel em dia */\n"
        "    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && sSoulGoldPanelSlot < PARTY_SIZE\n"
        "        && mon == &gPlayerParty[sSoulGoldPanelSlot])\n"
        "        SoulGold_UpdatePanel(sSoulGoldPanelSlot);\n"
        "}",
    ),
    # Janelas de selecao/sim-nao/level-up fora da area do painel
    (
        "        SetWindowTemplateFields(&window, 2, 19, 19 - (sPartyMenuInternal->numActions * 2), 10, sPartyMenuInternal->numActions * 2, 14, 0x2E9);",
        "        SetWindowTemplateFields(&window, 2, 19, 19 - (sPartyMenuInternal->numActions * 2), 10, sPartyMenuInternal->numActions * 2, 14, gPartyMenu.layout == PARTY_LAYOUT_SINGLE ? SOULGOLD_SELECTION_BASE_BLOCK : 0x2E9);",
    ),
    (
        "    default: // SELECTWINDOW_MOVES\n        window = sMoveSelectWindowTemplate;\n        break;\n    }\n",
        "    default: // SELECTWINDOW_MOVES\n        window = sMoveSelectWindowTemplate;\n        break;\n    }\n"
        "    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n"
        "        window.baseBlock = SOULGOLD_SELECTION_BASE_BLOCK; /* SOULGOLD_PARTY_19_V1 */\n",
    ),
    (
        "static void PartyMenuDisplayYesNoMenu(void)\n{\n    CreateYesNoMenu(&sPartyMenuYesNoWindowTemplate, 0x4F, 13, 0);\n}",
        "static void PartyMenuDisplayYesNoMenu(void)\n"
        "{\n"
        "    struct WindowTemplate window = sPartyMenuYesNoWindowTemplate;\n"
        "    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n"
        "        window.baseBlock = SOULGOLD_SELECTION_BASE_BLOCK; /* SOULGOLD_PARTY_19_V1 */\n"
        "    CreateYesNoMenu(&window, 0x4F, 13, 0);\n"
        "}",
    ),
    (
        "static u8 CreateLevelUpStatsWindow(void)\n{\n    sPartyMenuInternal->windowId[0] = AddWindow(&sLevelUpStatsWindowTemplate);",
        "static u8 CreateLevelUpStatsWindow(void)\n"
        "{\n"
        "    struct WindowTemplate window = sLevelUpStatsWindowTemplate;\n"
        "    if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)\n"
        "        window.baseBlock = SOULGOLD_SELECTION_BASE_BLOCK; /* SOULGOLD_PARTY_19_V1 */\n"
        "    sPartyMenuInternal->windowId[0] = AddWindow(&window);",
    ),
]

# Navegacao 1 coluna (substitui a grade 2x3)
OLD_CURSOR = r'''static void UpdatePartySelectionSingleLayout(s8 *slotPtr, s8 movementDir)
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
}'''

NEW_CURSOR = r'''static void UpdatePartySelectionSingleLayout(s8 *slotPtr, s8 movementDir)
{
    // SOULGOLD_PARTY_19_V1: lista de 1 coluna (slots 0-5 de cima
    // para baixo). PARTY_SIZE = Confirmar, PARTY_SIZE + 1 = Cancelar.
    switch (movementDir)
    {
    case MENU_DIR_UP:
        if (*slotPtr == 0)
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
            (*slotPtr)--;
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
        else if (*slotPtr + 1 >= gPlayerPartyCount)
        {
            sPartyMenuInternal->lastSelectedSlot = *slotPtr;
            if (sPartyMenuInternal->chooseHalf)
                *slotPtr = PARTY_SIZE;
            else
                *slotPtr = PARTY_SIZE + 1;
        }
        else
        {
            (*slotPtr)++;
        }
        break;
    case MENU_DIR_RIGHT:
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
        break;
    }
}'''

# Mensagem padrao: barra inferior no SINGLE (2 linhas = sobreposta)
OLD_STD_MSG = r'''void DisplayPartyMenuStdMessage(u32 stringId)
{
    u8 *windowPtr = &sPartyMenuInternal->windowId[1];

    if (*windowPtr != WINDOW_NONE)
        PartyMenuRemoveWindow(windowPtr);

    if (stringId != PARTY_MSG_NONE)
    {
        switch (stringId)
        {
        case PARTY_MSG_DO_WHAT_WITH_MON:
            *windowPtr = AddWindow(&sDoWhatWithMonMsgWindowTemplate);
            break;
        case PARTY_MSG_DO_WHAT_WITH_ITEM:
            *windowPtr = AddWindow(&sDoWhatWithItemMsgWindowTemplate);
            break;
        case PARTY_MSG_DO_WHAT_WITH_MAIL:
            *windowPtr = AddWindow(&sDoWhatWithMailMsgWindowTemplate);
            break;
        case PARTY_MSG_RESTORE_WHICH_MOVE:
        case PARTY_MSG_BOOST_PP_WHICH_MOVE:
            *windowPtr = AddWindow(&sWhichMoveMsgWindowTemplate);
            break;
        case PARTY_MSG_ALREADY_HOLDING_ONE:
            *windowPtr = AddWindow(&sAlreadyHoldingOneMsgWindowTemplate);
            break;
        default:
            if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
                *windowPtr = AddWindow(&sGen16DefaultPartyMsgWindowTemplate);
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
        if (gPartyMenu.layout == PARTY_LAYOUT_SINGLE && GetWindowAttribute(*windowPtr, WINDOW_WIDTH) == 28)
            AddTextPrinterParameterized(*windowPtr, FONT_SMALL, gStringVar4, 0, 1, 0, 0);
        else
            AddTextPrinterParameterized(*windowPtr, FONT_NORMAL, gStringVar4, 0, 1, 0, 0);
        ScheduleBgCopyTilemapToVram(2);
    }
}'''

NEW_STD_MSG = r'''void DisplayPartyMenuStdMessage(u32 stringId)
{
    u8 *windowPtr = &sPartyMenuInternal->windowId[1];

    if (*windowPtr != WINDOW_NONE)
        PartyMenuRemoveWindow(windowPtr);

    if (stringId == PARTY_MSG_CHOOSE_MON)
    {
        if (sPartyMenuInternal->chooseHalf)
            stringId = PARTY_MSG_CHOOSE_MON_AND_CONFIRM;
        else if (!ShouldUseChooseMonText())
            stringId = PARTY_MSG_CHOOSE_MON_OR_CANCEL;
    }

    if (stringId != PARTY_MSG_NONE && gPartyMenu.layout == PARTY_LAYOUT_SINGLE)
    {
        /* SOULGOLD_PARTY_19_V1: instrucao na faixa inferior, sem
           moldura (ela cobriria o ultimo card); mensagens de
           2 linhas viram caixa sobreposta temporaria com moldura. */
        bool8 twoLines = (stringId == PARTY_MSG_ALREADY_HOLDING_ONE
            || stringId == PARTY_MSG_X_MONS_ARE_NEEDED
            || stringId == PARTY_MSG_MONS_CANT_BE_SAME
            || stringId == PARTY_MSG_NO_SAME_HOLD_ITEMS
            || stringId == PARTY_MSG_CURRENT_TOO_FAST);

        if (twoLines)
            *windowPtr = AddWindow(sPartyMenuInternal->chooseHalf
                ? &sSoulGoldMsgOverlayHalfWindowTemplate
                : &sSoulGoldMsgOverlayWindowTemplate);
        else
            *windowPtr = AddWindow(sPartyMenuInternal->chooseHalf
                ? &sSoulGoldMsgBarHalfWindowTemplate
                : &sSoulGoldMsgBarWindowTemplate);

        if (stringId == PARTY_MSG_CHOOSE_MON_AND_CONFIRM)
            StringCopy(gStringVar4, sSoulGoldTextChooseConfirm);
        else
            StringExpandPlaceholders(gStringVar4, sActionStringTable[stringId]);

        if (twoLines)
        {
            DrawStdFrameWithCustomTileAndPalette(*windowPtr, FALSE, 0x4F, 13);
            AddTextPrinterParameterized(*windowPtr, FONT_SMALL, gStringVar4, 0, 1, 0, 0);
        }
        else
        {
            FillWindowPixelBuffer(*windowPtr, PIXEL_FILL(3));
            FillWindowPixelRect(*windowPtr, 10, 0, 0,
                GetWindowAttribute(*windowPtr, WINDOW_WIDTH) * 8, 2);
            AddTextPrinterParameterized4(*windowPtr, FONT_SMALL, 4, 2, 0, 0,
                sSoulGoldTextDark, TEXT_SKIP_DRAW, gStringVar4);
            PutWindowTilemap(*windowPtr);
            CopyWindowToVram(*windowPtr, COPYWIN_GFX);
        }
        ScheduleBgCopyTilemapToVram(2);
        return;
    }

    if (stringId != PARTY_MSG_NONE)
    {
        switch (stringId)
        {
        case PARTY_MSG_DO_WHAT_WITH_MON:
            *windowPtr = AddWindow(&sDoWhatWithMonMsgWindowTemplate);
            break;
        case PARTY_MSG_DO_WHAT_WITH_ITEM:
            *windowPtr = AddWindow(&sDoWhatWithItemMsgWindowTemplate);
            break;
        case PARTY_MSG_DO_WHAT_WITH_MAIL:
            *windowPtr = AddWindow(&sDoWhatWithMailMsgWindowTemplate);
            break;
        case PARTY_MSG_RESTORE_WHICH_MOVE:
        case PARTY_MSG_BOOST_PP_WHICH_MOVE:
            *windowPtr = AddWindow(&sWhichMoveMsgWindowTemplate);
            break;
        case PARTY_MSG_ALREADY_HOLDING_ONE:
            *windowPtr = AddWindow(&sAlreadyHoldingOneMsgWindowTemplate);
            break;
        default:
            *windowPtr = AddWindow(&sDefaultPartyMsgWindowTemplate);
            break;
        }

        DrawStdFrameWithCustomTileAndPalette(*windowPtr, FALSE, 0x4F, 13);
        StringExpandPlaceholders(gStringVar4, sActionStringTable[stringId]);
        AddTextPrinterParameterized(*windowPtr, FONT_NORMAL, gStringVar4, 0, 1, 0, 0);
        ScheduleBgCopyTilemapToVram(2);
    }
}'''

EDITS.append((OLD_CURSOR, NEW_CURSOR))
EDITS.append((OLD_STD_MSG, NEW_STD_MSG))

# Guardas: o que nao pode sumir/regredir
GUARDS = [
    "EDU_TE_PARTY_COLOR_SUPER",
    "EDU_TE_PARTY_COLOR_NOT_VERY",
    "EDU_TE_PARTY_COLOR_NO_EFFECT",
    "Edu_PartyMonEffectivenessColorIndex",
    "sEduPartyShinyStarTile",
    "IsMonShiny(mon)",
    "PARTY_LAYOUT_DOUBLE",
    "PARTY_LAYOUT_MULTI_SHOWCASE",
    "BlitBitmapToPartyWindow_LeftColumn",
    "BlitBitmapToPartyWindow_RightColumn",
]

BLOCK_RE = re.compile(
    r"/\* GEN16_PARTY_2X3_V1:.*?/\* GEN16_PARTY_2X3_V1_END \*/",
    re.DOTALL,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    path = Path(args.repo) / REL
    if not path.is_file():
        print("FAIL: nao achei %s" % path)
        return 1
    src = path.read_text(encoding="utf-8", errors="strict")

    if MARKER in src:
        # Ja aplicado: confere as guardas antes de dizer SKIP
        missing = [g for g in GUARDS if g not in src]
        if missing:
            print("FAIL: marcador presente mas guardas ausentes: %s" % missing)
            return 1
        print("SKIP: Party Soul Gold ja aplicada (%s)" % MARKER)
        return 0

    blocks = BLOCK_RE.findall(src)
    if len(blocks) != 1:
        print("FAIL: bloco GEN16_PARTY_2X3_V1 encontrado %d vezes (esperado 1)" % len(blocks))
        return 1
    for old, _new in EDITS:
        n = src.count(old)
        if n != 1:
            print("FAIL: ancora encontrada %d vezes (esperado 1): %r" % (n, old[:90]))
            return 1
    missing = [g for g in GUARDS if g not in src]
    if missing:
        print("FAIL: guardas ausentes antes de aplicar: %s" % missing)
        return 1

    if args.check:
        print("CHECK: mudaria (Party 2x3 escura -> Soul Gold lista+painel)")
        return 1
    if args.dry_run:
        print("DRY-RUN: substituiria o bloco GEN16 (%d bytes) e %d edicoes em %s"
              % (len(blocks[0]), len(EDITS), REL))
        return 0

    out = BLOCK_RE.sub(lambda _m: NEW_BLOCK, src, count=1)
    for old, new in EDITS:
        out = out.replace(old, new, 1)

    # Pos-condicoes
    if MARKER not in out:
        print("FAIL: marcador nao entrou")
        return 1
    leftovers = [t for t in ("sGen16", "Gen16_") if t in out]
    if leftovers:
        print("FAIL: sobrou referencia Gen16: %s" % leftovers)
        return 1
    missing = [g for g in GUARDS + ["GetBadgeLevelCap", "CreateMonPicSprite_HandleDeoxys", "SoulGold_UpdatePanel"] if g not in out]
    if missing:
        print("FAIL: guardas sumiram depois de aplicar: %s" % missing)
        return 1

    path.write_text(out, encoding="utf-8")
    print("OK: Party Soul Gold aplicada em %s (lista+painel, SINGLE; "
          "estrela/efetividade/caixa mista preservadas)" % REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
