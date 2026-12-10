#!/usr/bin/env python3
"""Desenha os 9 icones 32x32 do Start menu (1.6.5 item 9; v2 corrige o Bug 01 da 1.7).

Os PNGs ja estao instalados (install_start_menu_icons.py, passo 49) em
graphics/start_menu_swsh/icon_*_32x32.png e o manifesto
include/task4_start_menu_icons.h ja existe (passo 46) -- mas NADA
desenhava os icones: o menu mostrava so os rotulos. Este script faz o
"wiring": carrega os icones como sprites OBJ 32x32 e os desenha um por
celula, acima do rotulo.

GEOMETRIA (medida no pin, cadeia 01-58):
- A grade continua 4 colunas x 3 linhas (HISTORIA e a 9a acao); a
  navegacao +-4/+-1 NAO muda. Celula 38x40 px (icone 32 + rotulo).
- Janela 21x16 tiles = 336 tiles na base 0x02C (v2, Bug 01 da
  1.7), tilemap (4, 2): tela (32, 16)-(200, 144). A base 0x21D
  da v1 CORROMPIA o mapa: os 336 tiles (0x2A00 bytes) iam para
  a VRAM 0xC3A0-0xEDA0 e sobrescreviam o tilemap do BG2
  (0xE000-0xE7FF) e parte do BG1 (0xE800-0xEDA0) -- o mapa sumia
  (fundo magenta/listrado) ate o jogador andar. A base 0x02C poe
  os 336 tiles em 0x8580-0xAF80, dentro do charblock 2 e abaixo
  dos tilemaps (0xE000), sem tocar na moldura (0x200/0x214), na
  caixa de dialogo (0x194-0x1FF) nem na janela de bolas do Safari
  (0x008-0x02B). A base 0x139 NAO comporta (0x139 + 336 passa
  de 0x200, a moldura).
- Icone: sprite OBJ 32x32 centrado na celula, em (3+col*38,
  4+row*40) rel. a janela. Rotulo FONT_SMALL centralizado abaixo do
  icone (37+row*40). Larguras reais medidas na fonte: DEX 14, PKMN
  23, BOLSA 23, POKENAV 36, TREIN. 35, SALVAR 29, OPCOES 23, SAIR 15,
  HISTORIA 36 -- todas cabem na celula de 38 px (max. 36).
- HISTORIA TEM arte na v2 (livro aberto, indice 8). As acoes de
  Safari/Link/Fronteira NAO tem arte: ficam so com o rotulo. DEX/POKENAV bloqueados (sem a flag)
  mostram o icone normal e o rotulo apagado (o cinza continua sendo
  o sinal de bloqueio, como hoje).

SPRITES (precedente: src/naming_screen.c e src/item_icon.c):
- INCBIN_U8("graphics/start_menu_swsh/icon_*_32x32.4bpp") (512 bytes
  = 16 tiles) e INCBIN_U16("...gbapal") (16 cores). O build gera
  .4bpp/.gbapal dos PNGs pelas regras genericas do Makefile
  (%.4bpp: %.png, %.gbapal: %.png). static const em escopo de
  arquivo -> .rodata (start_menu.o(.rodata) e coletado no
  ld_script.ld; nada de static com inicializador em src/*.c).
- Cada icone tem paleta OBJ propria de 16 cores (a uniao dos 9 PNGs
  tem 132 cores distintas -- nao cabe uma paleta compartilhada) e
  tag propria 0x5E00+i (auditado: nenhuma tag de sprite nessa faixa
  no pin; 0x5E08 livre). 9 icones = 9 slots de paleta OBJ + 144 tiles OBJ.
- Falha com graca: sem slot de paleta/tile/sprite livre, o icone
  some e fica so o rotulo -- nunca quebra o menu nem o jogo.
- Ciclo de vida: criados por StartMenu_EnsureGridIcons a cada
  redesenho da grade (recria se uma tela aberta pelo menu resetou
  os sprites) e destruidos por StartMenu_DestroyGridIcons ao sair
  do menu (A numa acao, B/START, SAIR). Sem isso os icones ficariam
  flutuando sobre o campo ou o submenu.
- Prioridade OAM 0 (acima do BG0 da janela, prioridade 0).

TILEMAP (a janela grande sobrepoe as extras no BG0):
- A janela 21x16 cobre as janelas de bolas do Safari (9x4 em (1,1))
  e de andar da Piramide (10x4/12x4 em (1,1)) no tilemap. A ordem
  de escrita (menu no caso 2, extras no caso 3) deixa as extras por
  cima na abertura, mas a limpeza do menu no fechamento apaga as
  celulas sobrepostas -- sem restaurar, a janela de bolas/andares
  fica com um buraco. StartMenu_RestoreExtraWindowsTilemap
  reescreve o retangulo E a moldura das extras (PutWindowTilemap so
  cobre o retangulo) no caso 5, a cada redesenho e no fechamento.
- O popup de nome do mapa (10x3 em (1,1)) tambem sobrepoe a janela
  e tem vida propria (task com temporizador): se ele se esconder
  com o menu aberto, apaga um pedaco do topo do menu ate o proximo
  redesenho (mover o cursor). Limitacao conhecida, documentada no
  RELATORIO.md -- nao ha gancho para restaurar no instante do
  apagamento sem reescrever o tilemap todo frame.

MANIFESTO (decisao documentada):
- include/task4_start_menu_icons.h NAO e incluido aqui. Ele guarda
  caminhos .png (nao simbolos INCBIN -- nao da para derivar .4bpp
  em C) e a tabela dele ficaria sem uso (static const sem uso =
  -Wunused-const-variable com -Werror, o mesmo defeito #3 do
  script do menu). O manifesto continua como especificacao; o
  desenho usa os INCBIN abaixo. O header compila (verificado no
  harness gcc), so nao e usado por este script.

Posicao sugerida no workflow: passo 61, depois dos defeitos (60)
e do install dos icones (49) e da Historia (50). O Muzi atribui
os numeros finais.

v2 (Bug 01 da 1.7, 2026-12-09): (a) baseBlock 0x21D -> 0x02C -- a v1
sobrescrevia os tilemaps do mapa na VRAM (magenta/listrado); (b) 9o
icone, HISTORIA (livro aberto, 12 cores, 11 novas; uniao 132).
A v2 aplica sobre o estado pristino (mesmas ancoras da v1) e da SKIP
numa arvore onde a v1 ja rodou -- comportamento correto para a CI,
que parte do pin pristino. O workflow da 1.7.2 chama a v2 no lugar
da v1 (mesmo passo). Nao usar a v1 e a v2 em sequencia na mesma arvore.

Uso:
  python3 apply_edu_start_menu_icons_16_v2.py [--repo <upstream>] [--dry-run] [--check]

CORRECAO 1.6.5-fix1 (2026-12-09): move a declaracao de `rowColors`
para antes do `if (x < 0)` (C89/agbcc -- ver DRAW_LOOP_OLD/NEW).
Repara tambem arvores ja aplicadas pela versao anterior (estado
DRAW_LOOP_BROKEN). Sem mudanca de comportamento.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Bloco novo: dados dos icones + ensure/destroy/restore (inserido no bloco
# da grade, antes de StartMenu_DrawGridIconsAndFollower).
# ---------------------------------------------------------------------------

ICONS_MARKER_START = "/* === SWSH START MENU GRID ICONS START === */"
ICONS_MARKER_END = "/* === SWSH START MENU GRID ICONS END === */"

ICON_NAMES = [
    ("dex", "Dex"),
    ("pkmn", "Pkmn"),
    ("bag", "Bag"),
    ("pokenav", "Pokenav"),
    ("trainer", "Trainer"),
    ("save", "Save"),
    ("options", "Options"),
    ("exit", "Exit"),
    ("story", "Story"),
]


def icon_block_text() -> str:
    gfx = "\n".join(
        f'static const u8 sStartMenuIcon{label}_Gfx[] = INCBIN_U8("graphics/start_menu_swsh/icon_{name}_32x32.4bpp");'
        for name, label in ICON_NAMES
    )
    pal = "\n".join(
        f'static const u16 sStartMenuIcon{label}_Pal[] = INCBIN_U16("graphics/start_menu_swsh/icon_{name}_32x32.gbapal");'
        for name, label in ICON_NAMES
    )
    sheets = "\n".join(
        f'    {{ sStartMenuIcon{label}_Gfx, START_MENU_GRID_ICON_GFX_SIZE, START_MENU_GRID_ICON_TAG_BASE + {i} }},'
        for i, (name, label) in enumerate(ICON_NAMES)
    )
    palettes = "\n".join(
        f'    {{ sStartMenuIcon{label}_Pal, START_MENU_GRID_ICON_TAG_BASE + {i} }},'
        for i, (name, label) in enumerate(ICON_NAMES)
    )
    templates = "\n".join(
        f'    {{ START_MENU_GRID_ICON_TAG_BASE + {i}, START_MENU_GRID_ICON_TAG_BASE + {i}, &sOamData_StartMenuGridIcon, sSpriteAnimTable_StartMenuGridIcon, NULL, gDummySpriteAffineAnimTable, SpriteCallbackDummy }},'
        for i in range(len(ICON_NAMES))
    )
    block = f"""{ICONS_MARKER_START}
// Icones 32x32 do Start menu (1.6.5 item 9) -- sprites OBJ.
// Arte: graphics/start_menu_swsh/icon_*_32x32.png (passo 49); o build
// gera .4bpp/.gbapal pelas regras genericas do Makefile. Cada icone
// tem paleta OBJ propria de 16 cores (a uniao dos 9 PNGs tem 132
// cores distintas -- nao cabe uma paleta compartilhada) e ocupa 16
// tiles OBJ (32x32 4bpp = 512 bytes = 0x200). 9 icones = 9 slots de
// paleta OBJ + 144 tiles OBJ; sem slot livre a carga falha com graca
// (fica so o rotulo). Tags 0x5E00+i (auditado: nenhuma tag de sprite
// nessa faixa no pin). Prioridade OAM 0 (acima do BG0 da janela).
// Posicao: sprite centrado na celula (oam.x/y sao o CENTRO do sprite).
// Celula 38x40: icone em (3+col*38, 4+row*40) rel. a janela; rotulo
// centralizado abaixo (37+row*40). HISTORIA tem arte na v2 (livro
// aberto, indice 8); as acoes de Safari/Link/Fronteira nao tem
// arte e ficam so com o rotulo.
// Ciclo de vida: criados por StartMenu_EnsureGridIcons a cada
// redesenho da grade e destruidos por StartMenu_DestroyGridIcons ao
// sair do menu. Nao usar o manifesto task4_start_menu_icons.h (veja
// o docstring deste script): ele guarda caminhos .png, nao simbolos
// INCBIN, e a tabela dele ficaria sem uso (-Werror).
{gfx}

{pal}

#define START_MENU_GRID_ICON_COUNT 9
#define START_MENU_GRID_ICON_TAG_BASE 0x5E00
#define START_MENU_GRID_ICON_GFX_SIZE 0x200

static const struct SpriteSheet sStartMenuIconSheets[START_MENU_GRID_ICON_COUNT] =
{{
{sheets}
}};

static const struct SpritePalette sStartMenuIconPalettes[START_MENU_GRID_ICON_COUNT] =
{{
{palettes}
}};

static const struct OamData sOamData_StartMenuGridIcon =
{{
    .y = 0,
    .affineMode = ST_OAM_AFFINE_OFF,
    .objMode = ST_OAM_OBJ_NORMAL,
    .mosaic = FALSE,
    .bpp = ST_OAM_4BPP,
    .shape = SPRITE_SHAPE(32x32),
    .x = 0,
    .matrixNum = 0,
    .size = SPRITE_SIZE(32x32),
    .tileNum = 0,
    .priority = 0,
    .paletteNum = 0,
    .affineParam = 0
}};

static const union AnimCmd sSpriteAnim_StartMenuGridIcon[] =
{{
    ANIMCMD_FRAME(0, 0),
    ANIMCMD_END
}};

static const union AnimCmd *const sSpriteAnimTable_StartMenuGridIcon[] =
{{
    sSpriteAnim_StartMenuGridIcon
}};

// Campos do template: tileTag, paletteTag, oam, anims, images,
// affineAnims, callback. Um template por icone (senao o teste de
// identidade em Ensure/Destroy nao distingue os sprites).
static const struct SpriteTemplate sStartMenuIconTemplates[START_MENU_GRID_ICON_COUNT] =
{{
{templates}
}};

// Acao -> indice do icone (0..8); 0xFF = sem icone (acoes de
// Safari/Link/Fronteira). A ordem dos 9 icones e a mesma da grade
// (DEX, PKMN, BOLSA, POKENAV, TREIN., SALVAR, OPCOES, SAIR,
// HISTORIA) e coincide com MENU_ACTION_POKEDEX..MENU_ACTION_EXIT
// (0..7) + MENU_ACTION_STORY (8).
static const u8 sStartMenuGridIconByAction[] =
{{
    0,    // MENU_ACTION_POKEDEX
    1,    // MENU_ACTION_POKEMON
    2,    // MENU_ACTION_BAG
    3,    // MENU_ACTION_POKENAV
    4,    // MENU_ACTION_PLAYER
    5,    // MENU_ACTION_SAVE
    6,    // MENU_ACTION_OPTION
    7,    // MENU_ACTION_EXIT
    0xFF, // MENU_ACTION_RETIRE_SAFARI
    0xFF, // MENU_ACTION_PLAYER_LINK
    0xFF, // MENU_ACTION_REST_FRONTIER
    0xFF, // MENU_ACTION_RETIRE_FRONTIER
    0xFF, // MENU_ACTION_PYRAMID_BAG
    8,    // MENU_ACTION_STORY
}};

EWRAM_DATA static u8 sStartMenuIconSpriteIds[START_MENU_GRID_ICON_COUNT];

static void StartMenu_DestroyGridIcons(void)
{{
    u8 i;

    for (i = 0; i < START_MENU_GRID_ICON_COUNT; i++)
    {{
        u16 tag = START_MENU_GRID_ICON_TAG_BASE + i;

        if (sStartMenuIconSpriteIds[i] < MAX_SPRITES
            && gSprites[sStartMenuIconSpriteIds[i]].inUse
            && gSprites[sStartMenuIconSpriteIds[i]].template == &sStartMenuIconTemplates[i])
            DestroySprite(&gSprites[sStartMenuIconSpriteIds[i]]);
        sStartMenuIconSpriteIds[i] = MAX_SPRITES;
        FreeSpriteTilesByTag(tag);
        FreeSpritePaletteByTag(tag);
    }}
}}

static void StartMenu_EnsureGridIcons(u8 windowId)
{{
    u8 i;
    u16 winX = (u16)GetWindowAttribute(windowId, WINDOW_TILEMAP_LEFT) * 8;
    u16 winY = (u16)GetWindowAttribute(windowId, WINDOW_TILEMAP_TOP) * 8;

    for (i = 0; i < sNumStartMenuActions && i < ARRAY_COUNT(sStartMenuGridLabels); i++)
    {{
        u8 action = sCurrentStartMenuActions[i];
        u8 iconIndex;
        u16 tag;
        u8 spriteId;
        s16 x, y;

        if (action >= ARRAY_COUNT(sStartMenuGridIconByAction))
            continue;
        iconIndex = sStartMenuGridIconByAction[action];
        if (iconIndex >= START_MENU_GRID_ICON_COUNT)
            continue; // sem icone (Safari, Link, Fronteira)
        tag = START_MENU_GRID_ICON_TAG_BASE + iconIndex;

        if (sStartMenuIconSpriteIds[iconIndex] < MAX_SPRITES
            && gSprites[sStartMenuIconSpriteIds[iconIndex]].inUse
            && gSprites[sStartMenuIconSpriteIds[iconIndex]].template == &sStartMenuIconTemplates[iconIndex])
            continue; // icone ja vivo; nada a fazer

        if (GetSpriteTileStartByTag(tag) == TAG_NONE)
        {{
            LoadSpriteSheet(&sStartMenuIconSheets[iconIndex]);
            if (GetSpriteTileStartByTag(tag) == TAG_NONE)
                continue; // sem tile OBJ livre: fica so o rotulo
        }}
        if (LoadSpritePalette(&sStartMenuIconPalettes[iconIndex]) == 0xFF)
            continue; // sem paleta OBJ livre: fica so o rotulo

        x = (s16)(winX + 3 + (i % 4) * 38 + 16);
        y = (s16)(winY + 4 + (i / 4) * 40 + 16);
        spriteId = CreateSprite(&sStartMenuIconTemplates[iconIndex], x, y, 0);
        if (spriteId >= MAX_SPRITES)
            continue; // sem slot de sprite livre: fica so o rotulo
        sStartMenuIconSpriteIds[iconIndex] = spriteId;
    }}
}}

// A janela grande (21x16) sobrepoe no tilemap do BG0 as janelas
// extras (bolas do Safari, andar da Piramide): o retangulo e a
// moldura delas ficam dentro do retangulo da janela do menu. A
// ordem de escrita (menu no caso 2, extras no caso 3) deixa as
// extras por cima na abertura, mas a limpeza do menu no fechamento
// apaga as celulas sobrepostas -- sem restaurar, a janela de bolas/
// andares fica com um buraco (retangulo e moldura). Reescreve o
// retangulo E a moldura das extras (PutWindowTilemap so cobre o
// retangulo; a moldura vai por RedrawStdWindowFrameOnly, em menu.c).
static void StartMenu_RestoreExtraWindowsTilemap(void)
{{
    if (GetSafariZoneFlag() && sSafariBallsWindowId != WINDOW_NONE)
    {{
        PutWindowTilemap(sSafariBallsWindowId);
        RedrawStdWindowFrameOnly(sSafariBallsWindowId);
    }}
    if (InBattlePyramid() && sBattlePyramidFloorWindowId != WINDOW_NONE)
    {{
        PutWindowTilemap(sBattlePyramidFloorWindowId);
        RedrawStdWindowFrameOnly(sBattlePyramidFloorWindowId);
    }}
}}
{ICONS_MARKER_END}"""
    return block


# ---------------------------------------------------------------------------
# Edicoes (cada uma: arquivo, marcador de "ja aplicado", ancara(s), novo).
# ---------------------------------------------------------------------------

# Comentario da grade sobre a janela: duas candidatas (pos-cadeia 21x7
# com HISTORIA; pre-Historia 21x6).
GRID_WINDOW_COMMENT_POST = (
    "// Janela 21x7 tiles = 147 tiles (a vertical original tinha 126;\n"
    "// +21 tiles para a 3a linha, onde fica HISTORIA). A base 0x139\n"
    "// continua livre ate 0x200 (moldura da caixa de mensagem)."
)
GRID_WINDOW_COMMENT_PRE = (
    "// Janela 21x6 tiles = 126 tiles, mesmo custo de VRAM da janela\n"
    "// vertical original, entao a alocacao em campo nao muda."
)
GRID_WINDOW_COMMENT_NEW = (
    "// Janela 21x16 tiles = 336 tiles na base 0x02C (v2, Bug 01):\n"
    "// cabem 3 linhas de 40 px (icone 32x32 + rotulo). A base 0x21D\n"
    "// da v1 sobrescrevia os tilemaps do mapa na VRAM (0xE000+) e\n"
    "// deixava o fundo magenta/listrado. A base 0x02C poe os 336\n"
    "// tiles em 0x8580-0xAF80 (charblock 2, abaixo dos tilemaps).\n"
    "// A base 0x139 nao comporta (0x139 + 336 passa de 0x200)."
)

ICON_COMMENT_OLD = (
    "// Icones 32x32 ainda nao tem arte entregue: os rotulos ocupam o\n"
    "// lugar dos icones ate os sprites chegarem."
)
ICON_COMMENT_NEW = (
    "// Icones 32x32 desenhados como sprites OBJ (1.6.5 item 9): um por\n"
    "// celula, acima do rotulo; HISTORIA tem icone na v2 (livro\n"
    "// aberto). As acoes de Safari/Link/Fronteira nao tem arte e\n"
    "// ficam so com o rotulo."
)

FWD_DECL_OLD = (
    "/* === SWSH START MENU GRID FWD DECL START === */\n"
    "// Grade estilo Sword/Shield: declaracoes antecipadas de\n"
    "// StartMenu_MoveGridCursor e StartMenu_IsGridActionLocked\n"
    "// (definidos no bloco da grade, depois de HandleStartMenuInput,\n"
    "// que ja os chama).\n"
    "static u8 StartMenu_MoveGridCursor(s8 delta);\n"
    "static bool8 StartMenu_IsGridActionLocked(u8 action);\n"
    "/* === SWSH START MENU GRID FWD DECL END === */"
)
FWD_DECL_NEW = (
    "/* === SWSH START MENU GRID FWD DECL START === */\n"
    "// Grade estilo Sword/Shield: declaracoes antecipadas de\n"
    "// StartMenu_MoveGridCursor e StartMenu_IsGridActionLocked\n"
    "// (definidos no bloco da grade, depois de HandleStartMenuInput,\n"
    "// que ja os chama) e dos icones 32x32 (1.6.5 item 9, definidos\n"
    "// no bloco dos icones, usados antes dele em HandleStartMenuInput,\n"
    "// HideStartMenuWindow e InitStartMenuStep).\n"
    "static u8 StartMenu_MoveGridCursor(s8 delta);\n"
    "static bool8 StartMenu_IsGridActionLocked(u8 action);\n"
    "static void StartMenu_EnsureGridIcons(u8 windowId);\n"
    "static void StartMenu_DestroyGridIcons(void);\n"
    "static void StartMenu_RestoreExtraWindowsTilemap(void);\n"
    "/* === SWSH START MENU GRID FWD DECL END === */"
)

ROW_COLORS_LINE = (
    "        u8 rowColors[3] = { TEXT_COLOR_TRANSPARENT, (i == selectedIndex) ? TEXT_COLOR_BLUE : (StartMenu_IsGridActionLocked(action) ? TEXT_COLOR_LIGHT_GRAY : TEXT_COLOR_DARK_GRAY), TEXT_COLOR_LIGHT_GRAY };"
)

# C89 (agbcc, sem -std= no Makefile): declaracao depois de comando e
# erro de sintaxe. O DRAW_LOOP_NEW original inseria `if (x < 0)
# x = 0;` imediatamente antes da declaracao pre-existente de
# `rowColors` (que vem de apply_edu_start_menu.py) -- a CI 1.6.5
# falhou em src/start_menu.c:1786 ("syntax error before `rowColors'",
# run 48236843111, passo 82). A correcao move a declaracao de
# `rowColors` para junto das demais declaracoes do bloco, antes do
# `if`; o inicializador so usa `i`, `selectedIndex` e `action`,
# todos ja declarados ali, entao o comportamento nao muda.
DRAW_LOOP_OLD = (
    "        u8 col = i % 4;\n"
    "        u8 row = i / 4;\n"
    "        s16 x = 9 + col * 38;\n"
    "        s16 y = 10 + row * 16;\n"
    + ROW_COLORS_LINE
)
DRAW_LOOP_NEW = (
    "        u8 col = i % 4;\n"
    "        u8 row = i / 4;\n"
    + ROW_COLORS_LINE + "\n"
    "        s32 labelWidth = GetStringWidth(FONT_SMALL, label, 0);\n"
    "        s16 x = (s16)(3 + col * 38 + (32 - labelWidth) / 2);\n"
    "        s16 y = 37 + row * 40;\n"
    "        if (x < 0)\n"
    "            x = 0;"
)
# Estado quebrado gerado pela versao anterior deste script (ja
# aplicado na arvore): o `if` antes de `rowColors`. A versao
# corrigida repara esse estado tambem, para o mesmo DRAW_LOOP_NEW.
DRAW_LOOP_BROKEN = (
    "        u8 col = i % 4;\n"
    "        u8 row = i / 4;\n"
    "        s32 labelWidth = GetStringWidth(FONT_SMALL, label, 0);\n"
    "        s16 x = (s16)(3 + col * 38 + (32 - labelWidth) / 2);\n"
    "        s16 y = 37 + row * 40;\n"
    "        if (x < 0)\n"
    "            x = 0;\n"
    + ROW_COLORS_LINE
)
# Marcador de aplicado: so existe no estado corrigido (rowColors
# imediatamente antes de labelWidth). O marcador antigo
# ("GetStringWidth(FONT_SMALL, label, 0)") tambem estava presente
# no estado quebrado e faria o script pular sem reparar.
DRAW_LOOP_FIXED_MARKER = ROW_COLORS_LINE + "\n        s32 labelWidth = GetStringWidth(FONT_SMALL, label, 0);"

DRAW_ENSURE_OLD = (
    "    if (windowId == WINDOW_NONE)\n"
    "        return;\n"
    "\n"
    "    for (i = 0; i < sNumStartMenuActions && i < ARRAY_COUNT(sStartMenuGridLabels); i++)"
)
DRAW_ENSURE_NEW = (
    "    if (windowId == WINDOW_NONE)\n"
    "        return;\n"
    "\n"
    "    StartMenu_EnsureGridIcons(windowId);\n"
    "\n"
    "    for (i = 0; i < sNumStartMenuActions && i < ARRAY_COUNT(sStartMenuGridLabels); i++)"
)

DRAW_TILEMAP_OLD = "    CopyWindowToVram(windowId, COPYWIN_GFX);\n}"
DRAW_TILEMAP_NEW = (
    "    CopyWindowToVram(windowId, COPYWIN_GFX);\n"
    "    // Reafirma o tilemap da janela + extras: a janela grande\n"
    "    // sobrepoe as extras no BG0, e o popup de nome do mapa pode\n"
    "    // apagar um pedaco do topo do menu ao se esconder (task com\n"
    "    // temporizador) -- o proximo redesenho (mover o cursor) cura.\n"
    "    PutWindowTilemap(windowId);\n"
    "    StartMenu_RestoreExtraWindowsTilemap();\n"
    "    CopyWindowToVram(windowId, COPYWIN_MAP);\n"
    "}"
)

INPUT_DESTROY_OLD = (
    "        gMenuCallback = sStartMenuItems[sCurrentStartMenuActions[sStartMenuCursorPos]].func.u8_void;"
)
INPUT_DESTROY_NEW = (
    "        // Sair do menu (abrir a acao escolhida): destroi os icones\n"
    "        // para nao flutuarem sobre o submenu (a tela dele reseta\n"
    "        // os sprites ou nao -- aqui e deterministico). O menu\n"
    "        // recria os icones ao reabrir (Ensure a cada redesenho).\n"
    "        StartMenu_DestroyGridIcons();\n"
    "        gMenuCallback = sStartMenuItems[sCurrentStartMenuActions[sStartMenuCursorPos]].func.u8_void;"
)

HIDE_WINDOW_OLD = (
    "static void HideStartMenuWindow(void)\n"
    "{\n"
    "    ClearStdWindowAndFrame(GetStartMenuWindowId(), TRUE);\n"
    "    RemoveStartMenuWindow();"
)
HIDE_WINDOW_NEW = (
    "static void HideStartMenuWindow(void)\n"
    "{\n"
    "    ClearStdWindowAndFrame(GetStartMenuWindowId(), TRUE);\n"
    "    StartMenu_DestroyGridIcons();\n"
    "    // A limpeza acima apaga no tilemap as celulas das janelas\n"
    "    // extras (Safari/Piramide) sobrepostas pela janela grande:\n"
    "    // restaura antes de copiar o tilemap para a VRAM.\n"
    "    StartMenu_RestoreExtraWindowsTilemap();\n"
    "    CopyWindowToVram(GetStartMenuWindowId(), COPYWIN_MAP);\n"
    "    RemoveStartMenuWindow();"
)

REMOVE_EXTRA_OLD = (
    "static void RemoveExtraStartMenuWindows(void)\n"
    "{\n"
    "    if (GetSafariZoneFlag())\n"
    "    {\n"
    "        ClearStdWindowAndFrameToTransparent(sSafariBallsWindowId, FALSE);\n"
    "        CopyWindowToVram(sSafariBallsWindowId, COPYWIN_GFX);\n"
    "        RemoveWindow(sSafariBallsWindowId);\n"
    "    }\n"
    "    if (InBattlePyramid())\n"
    "    {\n"
    "        ClearStdWindowAndFrameToTransparent(sBattlePyramidFloorWindowId, FALSE);\n"
    "        RemoveWindow(sBattlePyramidFloorWindowId);\n"
    "    }\n"
    "}"
)
REMOVE_EXTRA_NEW = (
    "static void RemoveExtraStartMenuWindows(void)\n"
    "{\n"
    "    // Guarda com WINDOW_NONE: depois de remover, o id fica NONE\n"
    "    // (antes ficava obsoleto -- uma segunda chamada tocaria um\n"
    "    // slot de janela reaproveitado). A restauracao do tilemap\n"
    "    // depende desse id (StartMenu_RestoreExtraWindowsTilemap).\n"
    "    if (GetSafariZoneFlag() && sSafariBallsWindowId != WINDOW_NONE)\n"
    "    {\n"
    "        ClearStdWindowAndFrameToTransparent(sSafariBallsWindowId, FALSE);\n"
    "        CopyWindowToVram(sSafariBallsWindowId, COPYWIN_GFX);\n"
    "        RemoveWindow(sSafariBallsWindowId);\n"
    "        sSafariBallsWindowId = WINDOW_NONE;\n"
    "    }\n"
    "    if (InBattlePyramid() && sBattlePyramidFloorWindowId != WINDOW_NONE)\n"
    "    {\n"
    "        ClearStdWindowAndFrameToTransparent(sBattlePyramidFloorWindowId, FALSE);\n"
    "        RemoveWindow(sBattlePyramidFloorWindowId);\n"
    "        sBattlePyramidFloorWindowId = WINDOW_NONE;\n"
    "    }\n"
    "}"
)

CASE5_OLD = (
    "            sStartMenuCursorPos = 0;\n"
    "            StartMenu_DrawGridIconsAndFollower(GetStartMenuWindowId(), sStartMenuCursorPos, 0);\n"
    "        }\n"
    "        CopyWindowToVram(GetStartMenuWindowId(), COPYWIN_MAP);\n"
    "        return TRUE;"
)
CASE5_NEW = (
    "            sStartMenuCursorPos = 0;\n"
    "            StartMenu_DrawGridIconsAndFollower(GetStartMenuWindowId(), sStartMenuCursorPos, 0);\n"
    "        }\n"
    "        // A janela grande sobrepoe as extras no tilemap (a moldura\n"
    "        // da extra na linha 5 fica dentro do retangulo do menu):\n"
    "        // restaura as extras antes de copiar o tilemap para a VRAM.\n"
    "        StartMenu_RestoreExtraWindowsTilemap();\n"
    "        CopyWindowToVram(GetStartMenuWindowId(), COPYWIN_MAP);\n"
    "        return TRUE;"
)

INCLUDE_OLD = '#include "sound.h"\n#include "start_menu.h"'
INCLUDE_NEW = '#include "sound.h"\n#include "sprite.h"\n#include "start_menu.h"'

# Janela do menu (menu.c): duas candidatas (pos-cadeia 21x7 com
# HISTORIA; pre-Historia 21x6).
WINDOW_FUNC_POST = (
    "/* === SWSH START MENU GRID WINDOW START === */\n"
    "// Grade 4x2 (4x3 com HISTORIA): janela 21x7 tiles (147 tiles, +21\n"
    "// para a 3a linha) centralizada na tela; cabem os 9 rotulos.\n"
    "/* === SWSH START MENU GRID WINDOW END === */\n"
    "u8 AddStartMenuWindow(u8 numActions)\n"
    "{\n"
    "    (void)numActions;\n"
    "    if (sStartMenuWindowId == WINDOW_NONE)\n"
    "        sStartMenuWindowId = AddWindowParameterized(0, 4, 7, 21, 7, 15, 0x139);\n"
    "    return sStartMenuWindowId;\n"
    "}"
)
WINDOW_FUNC_PRE = (
    "/* === SWSH START MENU GRID WINDOW START === */\n"
    "// Grade 4x2: janela 21x6 tiles (126 tiles, mesmo custo da janela\n"
    "// vertical original) centralizada na tela; cabem os 8 rotulos.\n"
    "/* === SWSH START MENU GRID WINDOW END === */\n"
    "u8 AddStartMenuWindow(u8 numActions)\n"
    "{\n"
    "    (void)numActions;\n"
    "    if (sStartMenuWindowId == WINDOW_NONE)\n"
    "        sStartMenuWindowId = AddWindowParameterized(0, 4, 7, 21, 6, 15, 0x139);\n"
    "    return sStartMenuWindowId;\n"
    "}"
)
WINDOW_FUNC_NEW = (
    "/* === SWSH START MENU GRID WINDOW START === */\n"
    "// Grade 4x3 com icones 32x32 (1.6.5 item 9): janela 21x16 tiles\n"
    "// (336 tiles) na base 0x02C (v2, Bug 01 da 1.7). Celula 38x40 px\n"
    "// (icone 32 + rotulo); 3 linhas de 40 px = 120 px + margens.\n"
    "// A base 0x21D da v1 punha os 336 tiles na VRAM 0xC3A0-0xEDA0,\n"
    "// sobrescrevendo o tilemap do BG2 (0xE000) e parte do BG1\n"
    "// (0xE800): o mapa sumia (magenta/listrado) ate o jogador\n"
    "// andar. A base 0x02C poe os tiles em 0x8580-0xAF80, dentro\n"
    "// do charblock 2 e abaixo dos tilemaps (0xE000). A base 0x139\n"
    "// nao comporta (0x139 + 336 passa de 0x200, a moldura).\n"
    "// A janela sobrepoe as extras (Safari/Piramide) no tilemap: elas\n"
    "// sao restauradas em StartMenu_RestoreExtraWindowsTilemap.\n"
    "/* === SWSH START MENU GRID WINDOW END === */\n"
    "u8 AddStartMenuWindow(u8 numActions)\n"
    "{\n"
    "    (void)numActions;\n"
    "    if (sStartMenuWindowId == WINDOW_NONE)\n"
    "        sStartMenuWindowId = AddWindowParameterized(0, 4, 2, 21, 16, 15, 0x02C);\n"
    "    return sStartMenuWindowId;\n"
    "}"
)

DRAW_FRAME_FUNC_OLD = (
    "void DrawStdWindowFrame(u8 windowId, bool8 copyToVram)\n"
    "{\n"
    "    CallWindowFunction(windowId, WindowFunc_DrawStandardFrame);\n"
    "    FillWindowPixelBuffer(windowId, PIXEL_FILL(1));\n"
    "    PutWindowTilemap(windowId);\n"
    "    if (copyToVram == TRUE)\n"
    "        CopyWindowToVram(windowId, COPYWIN_FULL);\n"
    "}"
)
DRAW_FRAME_FUNC_NEW = DRAW_FRAME_FUNC_OLD + "\n\n" + (
    "// Redesenha SO a moldura padrao de uma janela (anel do tilemap),\n"
    "// sem tocar no conteudo (pixel buffer). Usado pelo Start menu\n"
    "// (1.6.5 item 9) para restaurar a moldura das janelas extras\n"
    "// (bolas do Safari / andar da Piramide) depois que a janela\n"
    "// grande do menu, que as sobrepoe no tilemap do BG0, e desenhada\n"
    "// ou limpa. DrawStdWindowFrame nao serve: ele apaga o pixel\n"
    "// buffer da janela (o texto da contagem de bolas sumiria).\n"
    "void RedrawStdWindowFrameOnly(u8 windowId)\n"
    "{\n"
    "    CallWindowFunction(windowId, WindowFunc_DrawStandardFrame);\n"
    "}"
)

MENU_H_DECL_OLD = "void DrawStdWindowFrame(u8 windowId, bool8 CopyToVram);"
MENU_H_DECL_NEW = (
    "void DrawStdWindowFrame(u8 windowId, bool8 CopyToVram);\n"
    "void RedrawStdWindowFrameOnly(u8 windowId);"
)


class Edit:
    """Uma edicao: arquivo, marcador de aplicado, candidatas, novo texto."""

    def __init__(self, path, marker, olds, new, label):
        self.path = path
        self.marker = marker
        if isinstance(olds, str):
            olds = [olds]
        self.olds = olds
        self.new = new
        self.label = label


EDITS = [
    Edit("src/start_menu.c", '#include "sprite.h"', INCLUDE_OLD, INCLUDE_NEW,
         "start_menu.c: include sprite.h"),
    Edit("src/start_menu.c", "21x16 tiles", [GRID_WINDOW_COMMENT_POST, GRID_WINDOW_COMMENT_PRE],
         GRID_WINDOW_COMMENT_NEW, "start_menu.c: comentario da janela 21x16"),
    Edit("src/start_menu.c", "Icones 32x32 desenhados como sprites OBJ", ICON_COMMENT_OLD,
         ICON_COMMENT_NEW, "start_menu.c: comentario dos icones"),
    Edit("src/start_menu.c", ICONS_MARKER_START,
         "void StartMenu_DrawGridIconsAndFollower(u8 windowId, u8 selectedIndex, u16 followerSpecies)",
         None, "start_menu.c: bloco dos icones (insercao)"),
    Edit("src/start_menu.c", "    StartMenu_EnsureGridIcons(windowId);", DRAW_ENSURE_OLD,
         DRAW_ENSURE_NEW, "start_menu.c: Ensure no desenho da grade"),
    Edit("src/start_menu.c", DRAW_LOOP_FIXED_MARKER, [DRAW_LOOP_OLD, DRAW_LOOP_BROKEN],
         DRAW_LOOP_NEW, "start_menu.c: rotulos centralizados + linhas 40 px"),
    Edit("src/start_menu.c", "    CopyWindowToVram(windowId, COPYWIN_MAP);", DRAW_TILEMAP_OLD,
         DRAW_TILEMAP_NEW, "start_menu.c: reafirma tilemap no desenho"),
    Edit("src/start_menu.c", "static void StartMenu_EnsureGridIcons(u8 windowId);", FWD_DECL_OLD,
         FWD_DECL_NEW, "start_menu.c: declaracoes antecipadas dos icones"),
    Edit("src/start_menu.c", "        StartMenu_DestroyGridIcons();\n        gMenuCallback = sStartMenuItems",
         INPUT_DESTROY_OLD, INPUT_DESTROY_NEW, "start_menu.c: destroy ao despachar acao (A)"),
    Edit("src/start_menu.c",
         "    StartMenu_DestroyGridIcons();\n    // A limpeza acima apaga",
         HIDE_WINDOW_OLD, HIDE_WINDOW_NEW, "start_menu.c: destroy + restore no fechamento"),
    Edit("src/start_menu.c", "sSafariBallsWindowId = WINDOW_NONE;", REMOVE_EXTRA_OLD,
         REMOVE_EXTRA_NEW, "start_menu.c: ids das extras viram NONE ao remover"),
    Edit("src/start_menu.c", "        // A janela grande sobrepoe as extras no tilemap",
         CASE5_OLD, CASE5_NEW, "start_menu.c: restore no caso 5"),
    Edit("src/menu.c", "AddWindowParameterized(0, 4, 2, 21, 16, 15, 0x02C)",
         [WINDOW_FUNC_POST, WINDOW_FUNC_PRE], WINDOW_FUNC_NEW,
         "menu.c: janela 21x16 base 0x02C (Bug 01)"),
    Edit("src/menu.c", "void RedrawStdWindowFrameOnly(u8 windowId)", DRAW_FRAME_FUNC_OLD,
         DRAW_FRAME_FUNC_NEW, "menu.c: RedrawStdWindowFrameOnly"),
    Edit("include/menu.h", "void RedrawStdWindowFrameOnly(u8 windowId);", MENU_H_DECL_OLD,
         MENU_H_DECL_NEW, "menu.h: declara RedrawStdWindowFrameOnly"),
]


def apply_edit(content, edit):
    """Aplica uma edicao ao conteudo em memoria. Retorna (novo, status).

    status: 'applied' (trocou), 'skip' (marcador ja presente),
    'fail' (nenhuma ancora casou 1x).
    """
    if edit.marker in content:
        return content, "skip"
    if edit.new is None:
        # Insercao: ancora e o ponto de insercao; insere o bloco antes.
        anchor = edit.olds[0]
        count = content.count(anchor)
        if count != 1:
            return content, "fail"
        block = icon_block_text()
        return content.replace(anchor, block + "\n\n" + anchor, 1), "applied"
    for old in edit.olds:
        if content.count(old) == 1:
            return content.replace(old, edit.new, 1), "applied"
    return content, "fail"


def read_text(root, rel):
    path = root / rel
    if not path.is_file():
        raise SystemExit(f"[ERRO] arquivo nao encontrado: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root, rel, content):
    path = root / rel
    path.write_text(content, encoding="utf-8", newline="\n")


def load_all(root):
    paths = sorted({e.path for e in EDITS})
    return {p: read_text(root, p) for p in paths}


def run_edits(contents, dry_run=False):
    """Roda todas as edicoes sobre o dict path->conteudo. Retorna lista
    de (label, status). Falha alto na primeira ancora sem 1x."""
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        new_content, status = apply_edit(content, edit)
        if status == "fail":
            raise SystemExit(
                f"[ERRO] fail-high em '{edit.label}': nenhuma ancora casou "
                f"exatamente 1x em {edit.path} (nem o marcador de aplicado "
                f"estava presente). Arvore em estado desconhecido -- nada "
                f"foi escrito."
            )
        contents[edit.path] = new_content
        results.append((edit.label, status))
    return results


def check_all(contents):
    """Verifica cada edicao sem escrever. Retorna (ok, [(label, estado)]).

    estado: 'applied' (marcador presente), 'appliable' (ancora casa 1x,
    falta aplicar), 'fail' (nenhum dos dois).
    ok e True so se TODAS estao 'applied' (convencao dos itens 3 e
    defeitos: --check confirma o aplicado, nao o aplicavel; o
    pre-flight e o --dry-run, que falha alto se a ancora nao casar).
    """
    ok = True
    results = []
    for edit in EDITS:
        content = contents[edit.path]
        if edit.marker in content:
            results.append((edit.label, "applied"))
            continue
        ok = False
        appliable = False
        if edit.new is None:
            appliable = content.count(edit.olds[0]) == 1
        else:
            appliable = any(content.count(old) == 1 for old in edit.olds)
        if appliable:
            results.append((edit.label, "appliable"))
        else:
            results.append((edit.label, "fail"))
    return ok, results


def main():
    ap = argparse.ArgumentParser(
        description="Desenha os 9 icones 32x32 do Start menu (1.6.5 item 9; v2: Bug 01 da 1.7)."
    )
    ap.add_argument("--repo", type=Path, default=Path("."),
                    help="Raiz do upstream pokeemerald (default: diretorio atual).")
    ap.add_argument("--dry-run", action="store_true",
                    help="Mostra o diff sem escrever nada.")
    ap.add_argument("--check", action="store_true",
                    help="Verifica se tudo ja esta aplicado, sem escrever (exit 0 = aplicado; 1 = pendente ou ancora ausente).")
    args = ap.parse_args()

    root = args.repo.resolve()
    contents = load_all(root)

    if args.check:
        ok, results = check_all(contents)
        for label, state in results:
            print(f"[{state.upper():9}] {label}")
        n_applied = sum(1 for _, s in results if s == "applied")
        print(f"[{'OK' if ok else 'FAIL'}] check: {n_applied}/{len(results)} edicoes aplicadas.")
        return 0 if ok else 1

    originals = dict(contents)
    try:
        results = run_edits(contents)
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 1

    changed = [p for p in contents if contents[p] != originals[p]]
    if args.dry_run:
        for path in changed:
            diff = "".join(difflib.unified_diff(
                originals[path].splitlines(keepends=True),
                contents[path].splitlines(keepends=True),
                fromfile=f"a/{path}", tofile=f"b/{path}",
            ))
            print(diff)
        for label, status in results:
            print(f"[{status.upper()}] {label}")
        print(f"[DRY-RUN] {len(changed)} arquivo(s) mudariam; nada escrito.")
        return 0

    for path in changed:
        write_text(root, path, contents[path])
    for label, status in results:
        print(f"[{status.upper()}] {label}")
    print(f"[OK] {len(changed)} arquivo(s) escritos: {', '.join(changed) if changed else 'nenhum (tudo ja aplicado)'}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
