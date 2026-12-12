#!/usr/bin/env python3
"""
apply_minimapa_tutorial_181.py - Minimapa do tutorial no PADRAO VISUAL DO
JOGO (Town Map/PokeNav do Emerald), com destino piscando devagar (1.8.1).

Pedidos do Eduardo:
  - 2026-12-11 22:44 BRT: tirar a seta flutuante e "deixar o minimapa, o
    local que a gente tem que ir, piscando devagarzinho".
  - 2026-12-11 23:03 BRT: o design novo foi REJEITADO ("eu quero o mini
    mapa padrao" / "quero mesmo do jogo mesmo, nao quero que mude nao").
    Nada de estilo inventado: o minimapa e o Town Map do jogo em miniatura.
  - 2026-12-11 23:03 BRT (regra do toggle): as dicas sao nas configuracoes;
    se nao ativar, NAO aparece nada mostrando para onde ir. Minimapa so
    com o toggle de dicas (OPT_ID_TUTORIAL_HINTS) LIGADO; desligado =
    nenhum indicador (nem minimapa, nem marcador), sem residuo visual.

VISUAL PADRAO (tudo derivado dos arquivos do jogo na arvore, sem cor nova):
  - Cores EXATAS de graphics/pokenav/region_map/map.pal (a paleta do
    Town Map): mar azul-claro com grade, rotas terrestres amarelas,
    rotas maritimas azuis, terra verde-viva com contorno verde-escuro
    na costa, areas especiais verde-medio, cidades vermelhas e vilas
    azuis com brilho branco (como os marcadores do mapa padrao).
    O script le a .pal, confere cada cor esperada e falha alto se mudar.
  - Moldura de janela padrao: chanfro cinza-claro/cinza (cores 27/28 da
    mesma map.pal, as da frame/info window do mapa).
  - Destino: cursor padrao do Town Map em miniatura (cantos brancos de
    cursor_small.png) com centro vermelho de cidade, pulsando devagar
    (~1 Hz: grande 36f -> pequeno 12f -> ponto 12f, nunca some de vez).
  - Jogador: cabecinha em miniatura do icone padrao do mapa
    (brendan_icon/may_icon.png: chapeu branco/faixa verde/pele), uma
    variante por personagem. Pele/cabelo das .pal dos personagens.
  - Silhueta/grade: layout real da arvore (region_map_layout.h, 28x15,
    2 px por celula), flood-fill do mar igual ao prototipo anterior.

CUSTO DO VISUAL PADRAO (quantificado; mecanica igual a anterior):
  - 3 sprites, 37 tiles OBJ (1.184 B de VRAM; era 36 tiles/1.152 B:
    +1 tile = a segunda cabecinha, May).
  - 1 slot de paleta OBJ proprio (era 0, reusando a paleta do jogador -
    mas as cores dela NAO sao as do Town Map, e o Eduardo pediu o padrao
    do jogo). Mitigacao: o slot so e carregado se houver um LIVRE
    (IndexOfSpritePaletteTag(TAG_NONE) != 0xFF antes do LoadSpritePalette),
    entao nunca desespawna selvagem visivel para abrir vaga; criacao
    tardia (30f) e retry a cada 60f, igual aos tiles. Sem vaga = sem
    minimapa naquele mapa, nunca rouba recurso. O slot e LIBERADO
    (sprites destruidos + tiles/paleta livres) quando o toggle desliga
    ou nao ha objetivo.
  - 0 B de EWRAM/IWRAM novos (estado nos dados da tarefa).

MECANICA (mantida): le GetCurrentObjective() (mesmo destino do Town Map),
some em batalha/menu/dialogo, criacao defensiva tardia, tarefa recriada a
cada troca de mapa. Gate do toggle EXPLICITO e duplo: a tarefa testa
TutorialHintsEnabled() (le OPT_ID_TUTORIAL_HINTS em OPCOES) antes de
criar/mostrar qualquer coisa - OFF destroi os sprites e libera
tiles/paleta, sem residuo - e GetCurrentObjective() ja devolve NULL com
o toggle OFF. O marcador do Town Map (region_map.c) ja era gated igual.

PRE-CONDICOES (fail-high antes de gravar):
  - Fase 1 aplicada (tutorial_objective.h/.c com EDU_TUTORIAL_OBJECTIVE_18).
  - Layout 15x28 parseavel; cores padrao conferidas nas .pal; ancoras
    unicas em field_tasks.c e region_map.c.
  - --dry-run nao grava; --check so valida; idempotente (marcador
    EDU_MINIMAPA_TUTORIAL_181). Se a arvore tiver a versao anterior
    (design rejeitado, mesmo marcador), os arquivos gerados sao
    ATUALIZADOS para o visual padrao (state-aware); rodar de novo = SKIPPED.
  - NAO sobe nada, NAO dispara CI. Makefile descobre src/*.c sozinho.
"""

import argparse
import os
import re
import sys

MARKER = "EDU_MINIMAPA_TUTORIAL_181"
PHASE1_MARKER = "EDU_TUTORIAL_OBJECTIVE_18"

HEADER_PATH = "include/tutorial_minimap.h"
SOURCE_PATH = "src/tutorial_minimap.c"
FIELD_TASKS_C = "src/field_tasks.c"
REGION_MAP_C = "src/region_map.c"
OBJECTIVE_H = "include/tutorial_objective.h"
LAYOUT_H = "src/data/region_map/region_map_layout.h"
MAP_PAL = "graphics/pokenav/region_map/map.pal"
PAL_BRENDAN = "graphics/object_events/palettes/brendan.pal"
PAL_MAY = "graphics/object_events/palettes/may.pal"

MAP_W, MAP_H = 28, 15
SEA_ROUTES = {105, 106, 107, 108, 109} | set(range(124, 135))

# Indices na paleta PROPRIA do minimapa (1 slot OBJ). Cada cor vem de um
# arquivo padrao do jogo (ver PALETTE_SOURCES) e e conferida na aplicacao.
IDX_SEA, IDX_GRID, IDX_SEA_ROUTE, IDX_SEA_DEEP = 1, 2, 3, 4
IDX_LAND, IDX_LAND_MID, IDX_LAND_DARK, IDX_ROUTE = 5, 6, 7, 8
IDX_CITY, IDX_TOWN, IDX_WHITE = 9, 10, 11
IDX_FRAME_LIGHT, IDX_FRAME_DARK, IDX_SKIN, IDX_BROWN = 12, 13, 14, 15

# (indice no minimapa, arquivo .pal, indice na .pal, RGB esperado, papel)
# map.pal e a paleta 8bpp do Town Map (32 cores); os indices abaixo sao
# os dela. Pele/cabelo: .pal do Brendan (icone do jogador no mapa).
PALETTE_SOURCES = [
    (IDX_SEA,         MAP_PAL, 1,  (156, 213, 255), "mar do Town Map"),
    (IDX_GRID,        MAP_PAL, 2,  (164, 180, 255), "grade do mar"),
    (IDX_SEA_ROUTE,   MAP_PAL, 4,  (74, 156, 230),  "rota maritima"),
    (IDX_SEA_DEEP,    MAP_PAL, 5,  (41, 131, 230),  "grade da rota maritima"),
    (IDX_LAND,        MAP_PAL, 12, (98, 213, 0),    "terra"),
    (IDX_LAND_MID,    MAP_PAL, 13, (57, 172, 8),    "area especial/faixa"),
    (IDX_LAND_DARK,   MAP_PAL, 14, (0, 115, 0),     "contorno da costa"),
    (IDX_ROUTE,       MAP_PAL, 20, (238, 189, 57),  "rota terrestre amarela"),
    (IDX_CITY,        MAP_PAL, 24, (255, 57, 16),   "cidade vermelha"),
    (IDX_TOWN,        MAP_PAL, 6,  (65, 106, 205),  "vila azul"),
    (IDX_WHITE,       MAP_PAL, 17, (255, 255, 255), "brilho/cursor/moldura"),
    (IDX_FRAME_LIGHT, MAP_PAL, 27, (205, 205, 205), "moldura (luz)"),
    (IDX_FRAME_DARK,  MAP_PAL, 28, (98, 98, 98),    "moldura (sombra)"),
    (IDX_SKIN,        PAL_BRENDAN, 1, (255, 213, 180), "pele (icone jogador)"),
    (IDX_BROWN,       PAL_BRENDAN, 4, (123, 65, 65),   "cabelo/olhos (icone)"),
]


def fail(msg):
    print(f"[ERRO] {msg}", file=sys.stderr)
    sys.exit(1)


def read(path):
    if not os.path.isfile(path):
        fail(f"arquivo nao encontrado: {path} (rode a partir da raiz da arvore)")
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def parse_pal(path):
    lines = read(path).splitlines()
    if len(lines) < 3 or lines[0].strip() != "JASC-PAL":
        fail(f"{path}: nao e JASC-PAL")
    count = int(lines[2])
    rgb = [tuple(map(int, l.split()[:3])) for l in lines[3:3 + count]]
    if len(rgb) != count:
        fail(f"{path}: paleta com {len(rgb)} cores, esperava {count}")
    return rgb


def build_palette():
    """Paleta 16 cores do minimapa, so com cores padrao conferidas."""
    pals = {}
    entries = [(0, 0, 0)] * 16  # indice 0 = transparente
    for idx, path, src_idx, expected, role in PALETTE_SOURCES:
        if path not in pals:
            pals[path] = parse_pal(path)
        got = pals[path][src_idx]
        if got != expected:
            fail(f"{path}[{src_idx}] ({role}): esperava {expected}, "
                 f"achei {got} - cor padrao do Town Map mudou, revisar")
        entries[idx] = expected
    return entries


def parse_layout():
    text = read(LAYOUT_H)
    rows = re.findall(r"\{((?:MAPSEC_\w+,?\s*){28})\}", text)
    if len(rows) != MAP_H:
        fail(f"layout: esperava {MAP_H} linhas de {MAP_W}, achei {len(rows)}")
    grid = [[c.strip() for c in r.split(",") if c.strip()] for r in rows]
    for row in grid:
        if len(row) != MAP_W:
            fail("layout: linha com largura errada")
    return grid


def cell_class(sec):
    """Classe visual da celula, como no Town Map padrao."""
    if sec == "MAPSEC_NONE" or "UNDERWATER" in sec:
        return "sea"
    m = re.match(r"MAPSEC_ROUTE_(\d+)$", sec)
    if m:
        return "sea_route" if int(m.group(1)) in SEA_ROUTES else "route"
    if sec.endswith("_CITY") or sec == "MAPSEC_BATTLE_FRONTIER":
        return "city"
    if sec.endswith("_TOWN"):
        return "town"
    return "special"  # floresta, monte, caverna... verde-medio no padrao


def build_panel_pixels(grid):
    """64x32: moldura de janela 1px + grade 28x15 a 2px/celula (58x32).

    Celulas MAPSEC_NONE dentro do continente sao terra sem rota (o layout
    so marca secoes nomeadas): flood-fill do mar a partir das bordas -
    NONE alcancavel = agua, NONE cercado por terra = terra."""
    cells = [[cell_class(grid[y][x]) for x in range(MAP_W)]
             for y in range(MAP_H)]
    sea = [[cells[y][x] == "sea" for x in range(MAP_W)] for y in range(MAP_H)]
    reached = [[False] * MAP_W for _ in range(MAP_H)]
    stack = [(x, y) for x in range(MAP_W) for y in (0, MAP_H - 1)] + \
            [(x, y) for y in range(MAP_H) for x in (0, MAP_W - 1)]
    while stack:
        x, y = stack.pop()
        if reached[y][x] or not sea[y][x]:
            continue
        reached[y][x] = True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < MAP_W and 0 <= ny < MAP_H:
                stack.append((nx, ny))
    for y in range(MAP_H):
        for x in range(MAP_W):
            if cells[y][x] == "sea" and not reached[y][x]:
                cells[y][x] = "land"

    def is_sea(x, y):
        return 0 <= x < MAP_W and 0 <= y < MAP_H and \
            cells[y][x] in ("sea", "sea_route")

    base = {"sea": IDX_SEA, "sea_route": IDX_SEA_ROUTE, "route": IDX_ROUTE,
            "land": IDX_LAND, "special": IDX_LAND_MID,
            "city": IDX_CITY, "town": IDX_TOWN}
    px = [[0] * 64 for _ in range(32)]
    # Moldura de janela padrao: luz em cima/esquerda, sombra embaixo/direita.
    for y in range(32):
        for x in range(58):
            if x in (0, 57) or y in (0, 31):
                px[y][x] = IDX_FRAME_LIGHT if (y == 0 or x == 0) \
                    else IDX_FRAME_DARK
    for cy in range(MAP_H):
        for cx in range(MAP_W):
            kind = cells[cy][cx]
            for dy in range(2):
                for dx in range(2):
                    idx = base[kind]
                    # Grade do mar (ponto no canto da celula, como o
                    # quadriculado do Town Map em miniatura).
                    if kind == "sea" and dx == 1 and dy == 1:
                        idx = IDX_GRID
                    if kind == "sea_route" and dx == 1 and dy == 1:
                        idx = IDX_SEA_DEEP
                    # Marcador de cidade/vila com brilho branco.
                    if kind in ("city", "town") and dx == 0 and dy == 0:
                        idx = IDX_WHITE
                    # Contorno verde-escuro da costa (padrao do mapa).
                    if kind in ("land", "special", "route"):
                        if (dx == 0 and is_sea(cx - 1, cy)) or \
                           (dx == 1 and is_sea(cx + 1, cy)) or \
                           (dy == 0 and is_sea(cx, cy - 1)) or \
                           (dy == 1 and is_sea(cx, cy + 1)):
                            idx = IDX_LAND_DARK
                    px[1 + cy * 2 + dy][1 + cx * 2 + dx] = idx
    return px


def cursor_pixels(size, arm):
    """Tile 8x8: cursor padrao do Town Map em miniatura (cantos brancos
    de cursor_small.png, sombra cinza da moldura) + centro vermelho de
    cidade. size=0 -> so o ponto vermelho (vale do pulso)."""
    px = [[0] * 8 for _ in range(8)]
    if size:
        o = (8 - size) // 2
        corners = [(o, o, 1, 1), (o + size - 1, o, -1, 1),
                   (o, o + size - 1, 1, -1), (o + size - 1, o + size - 1, -1, -1)]
        for shadow in (True, False):
            off = 1 if shadow else 0
            idx = IDX_FRAME_DARK if shadow else IDX_WHITE
            for cx, cy, sx, sy in corners:
                for i in range(arm):
                    for x, y in ((cx + sx * i + off, cy + off),
                                 (cx + off, cy + sy * i + off)):
                        if 0 <= x < 8 and 0 <= y < 8:
                            px[y][x] = idx
    for dy in (3, 4):
        for dx in (3, 4):
            px[dy][dx] = IDX_CITY
    return px


def player_pixels(may):
    """Tile 8x8: cabecinha do icone padrao do jogador no mapa
    (brendan_icon/may_icon.png em miniatura)."""
    if may:
        rows = [".GGGGGG.", "GBBBBBBG", "BBSSSSBB", "BSSSSSSB",
                "BSBSSBSB", ".SSSSSS.", "..BBBB..", "........"]
    else:
        rows = [".WWWWWW.", "WGGGGGGW", "GSSSSSSG", "BSSSSSSB",
                "BSBSSBSB", ".SSSSSS.", "..BBBB..", "........"]
    pal = {"W": IDX_WHITE, "G": IDX_LAND_MID, "S": IDX_SKIN, "B": IDX_BROWN}
    return [[pal.get(ch, 0) for ch in row] for row in rows]


def to_tiles(px, w, h):
    """Pixels indexados -> bytes 4bpp, tiles 8x8 em ordem de linha."""
    out = []
    for ty in range(h // 8):
        for tx in range(w // 8):
            for y in range(8):
                for x in range(0, 8, 2):
                    lo = px[ty * 8 + y][tx * 8 + x]
                    hi = px[ty * 8 + y][tx * 8 + x + 1]
                    out.append(lo | (hi << 4))
    return out


def build_sheet(grid):
    panel = to_tiles(build_panel_pixels(grid), 64, 32)      # tiles 0..31
    big = to_tiles(cursor_pixels(8, 3), 8, 8)               # tile 32
    mid = to_tiles(cursor_pixels(6, 2), 8, 8)               # tile 33
    dot = to_tiles(cursor_pixels(0, 0), 8, 8)               # tile 34
    brendan = to_tiles(player_pixels(False), 8, 8)          # tile 35
    may = to_tiles(player_pixels(True), 8, 8)               # tile 36
    sheet = panel + big + mid + dot + brendan + may
    assert len(sheet) == 37 * 32, len(sheet)
    return sheet


HEADER_CONTENT = f"""// tutorial_minimap.h - Minimapa do tutorial (1.8.1, padrao do jogo).
// {MARKER}
#ifndef GUARD_TUTORIAL_MINIMAP_H
#define GUARD_TUTORIAL_MINIMAP_H

#include "global.h"

// Tarefa de campo do minimapa (criada em SetUpFieldTasks, field_tasks.c).
// Mostra o Town Map padrao em miniatura no canto superior direito, com o
// destino do objetivo atual pulsando devagar (~1 Hz) e a cabecinha do
// jogador. SO com o toggle de dicas LIGADO em OPCOES: desligado, nenhum
// indicador aparece (sprites destruidos, sem residuo). Some tambem sem
// objetivo, fora do overworld, em script ou com os controles travados.
// Ver apply_minimapa_tutorial_181.py.
void Task_TutorialMinimap(u8 taskId);

#endif // GUARD_TUTORIAL_MINIMAP_H
"""


def source_content(sheet, palette):
    rows = []
    for i in range(0, len(sheet), 16):
        rows.append("    " + ", ".join(f"0x{b:02X}" for b in sheet[i:i + 16]) + ",")
    sheet_c = "\n".join(rows)
    pal_rows = []
    roles = {idx: role for idx, _, _, _, role in PALETTE_SOURCES}
    for idx, (r, g, b) in enumerate(palette):
        role = roles.get(idx, "transparente")
        pal_rows.append(f"    RGB({r >> 3}, {g >> 3}, {b >> 3}),"
                        f" // {idx}: {role}")
    pal_c = "\n".join(pal_rows)
    return f"""// tutorial_minimap.c - Minimapa do tutorial no padrao do jogo (1.8.1).
// {MARKER}
// Substituto da seta flutuante (pedido do Eduardo, 2026-12-11): o Town
// Map padrao do Emerald em miniatura no canto superior direito - mesmas
// cores (paleta de graphics/pokenav/region_map/map.pal, conferida pelo
// script de aplicacao), grade do mar, rotas amarelas/azuis, costa com
// contorno verde-escuro, cidades vermelhas, vilas azuis, moldura de
// janela cinza, cursor de cantos brancos no destino pulsando devagar
// (~1 Hz) e cabecinha do jogador (icone padrao do mapa). Nenhum estilo
// novo: e o mapa do jogo, pequeno. O destino vem do modulo da fase 1
// (GetCurrentObjective() -> mapSection), o mesmo do marcador do Town Map.
//
// TOGGLE DE DICAS (regra do Eduardo, 2026-12-11): so aparece com as
// dicas LIGADAS em OPCOES (TutorialHintsEnabled() le OPT_ID_TUTORIAL_HINTS).
// Desligado = nenhum indicador: a tarefa destroi os sprites e libera
// tiles/paleta, sem residuo visual nem recurso preso.
//
// Custo: 3 sprites + 37 tiles OBJ (1.184 B de VRAM) + 1 slot de paleta
// OBJ proprio (as cores padrao nao existem na paleta do jogador) +
// zero EWRAM/IWRAM (estado nos dados da tarefa). A arte abaixo e GERADA
// na aplicacao a partir de src/data/region_map/region_map_layout.h.
//
// Criacao defensiva: espera 30 frames apos a troca de mapa (NPCs e
// seguidor nascem primeiro) e so cria com 37 tiles contiguos livres E
// um slot de paleta LIVRE (nunca desespawna selvagem visivel para abrir
// vaga - ver LoadSpritePalette em gflib/sprite.c); senao tenta de novo
// a cada 60 frames. Sem folga, sem minimapa naquele mapa.
#include "global.h"
#include "main.h"
#include "overworld.h"
#include "region_map.h"
#include "script.h"
#include "sprite.h"
#include "task.h"
#include "tutorial_minimap.h"
#include "tutorial_objective.h"
#include "constants/global.h"
#include "constants/region_map_sections.h"
#include "constants/rgb.h"

#define TAG_TUTORIAL_MINIMAP 0x9010
#define TAG_TUTORIAL_MINIMAP_PAL 0x9011
#define MINIMAP_TILE_COUNT 37
#define MINIMAP_PANEL_X 210 // centro do sprite 64x32 (painel util 58x32)
#define MINIMAP_PANEL_Y 20  // canto superior direito, margem de 4 px
#define MINIMAP_ORIGIN_X 180 // centro da celula (0,0): 178 + 1 moldura + 1
#define MINIMAP_ORIGIN_Y 6   // 4 + 1 moldura + 1

#define tPanelId  data[0]
#define tMarkerId data[1]
#define tPlayerId data[2]
#define tInit     data[3]
#define tFrames   data[4]
#define tCreated  data[5]

// Tiles 0..31: painel 64x32. 32/33/34: cursor grande/pequeno/ponto.
// 35/36: cabecinha Brendan/May.
static const u8 sTutorialMinimapGfx[MINIMAP_TILE_COUNT * TILE_SIZE_4BPP] =
{{
{sheet_c}
}};

// Cores padrao do Town Map (map.pal) + pele/cabelo do icone do jogador.
static const u16 sTutorialMinimapPal[16] =
{{
{pal_c}
}};

static const struct OamData sMinimapPanelOam =
{{
    .shape = SPRITE_SHAPE(64x32),
    .size = SPRITE_SIZE(64x32),
    .priority = 0
}};

static const struct OamData sMinimapDotOam =
{{
    .shape = SPRITE_SHAPE(8x8),
    .size = SPRITE_SIZE(8x8),
    .priority = 0
}};

// Pulso lento: cursor grande 36f, pequeno 12f, ponto 12f = 60 frames
// (~1 Hz). Nunca some de vez: o destino continua visivel no vale.
static const union AnimCmd sMinimapMarkerAnim[] =
{{
    ANIMCMD_FRAME(32, 36),
    ANIMCMD_FRAME(33, 12),
    ANIMCMD_FRAME(34, 12),
    ANIMCMD_JUMP(0)
}};

static const union AnimCmd *const sMinimapMarkerAnimTable[] =
{{
    sMinimapMarkerAnim
}};

static const union AnimCmd sMinimapPlayerBrendanAnim[] =
{{
    ANIMCMD_FRAME(35, 60),
    ANIMCMD_JUMP(0)
}};

static const union AnimCmd *const sMinimapPlayerBrendanAnimTable[] =
{{
    sMinimapPlayerBrendanAnim
}};

static const union AnimCmd sMinimapPlayerMayAnim[] =
{{
    ANIMCMD_FRAME(36, 60),
    ANIMCMD_JUMP(0)
}};

static const union AnimCmd *const sMinimapPlayerMayAnimTable[] =
{{
    sMinimapPlayerMayAnim
}};

static void TutorialMinimap_Hide(u8 taskId)
{{
    if (gTasks[taskId].tCreated)
    {{
        gSprites[gTasks[taskId].tPanelId].invisible = TRUE;
        gSprites[gTasks[taskId].tMarkerId].invisible = TRUE;
        gSprites[gTasks[taskId].tPlayerId].invisible = TRUE;
    }}
}}

// Toggle OFF / sem objetivo: destroi tudo e libera tiles + paleta.
// Nenhum residuo visual e nenhum recurso preso enquanto nao ha dica.
static void TutorialMinimap_Destroy(u8 taskId)
{{
    if (!gTasks[taskId].tCreated)
        return;
    DestroySprite(&gSprites[gTasks[taskId].tPanelId]);
    DestroySprite(&gSprites[gTasks[taskId].tMarkerId]);
    DestroySprite(&gSprites[gTasks[taskId].tPlayerId]);
    FreeSpriteTilesByTag(TAG_TUTORIAL_MINIMAP);
    FreeSpritePaletteByTag(TAG_TUTORIAL_MINIMAP_PAL);
    gTasks[taskId].tPanelId = MAX_SPRITES;
    gTasks[taskId].tMarkerId = MAX_SPRITES;
    gTasks[taskId].tPlayerId = MAX_SPRITES;
    gTasks[taskId].tCreated = FALSE;
    gTasks[taskId].tFrames = 0; // recria 30f depois de religar a dica
}}

static bool8 TutorialMinimap_TryCreate(u8 taskId)
{{
    struct SpriteSheet sheet;
    struct SpritePalette palette;
    struct SpriteTemplate panelTemplate;
    struct SpriteTemplate markerTemplate;
    struct SpriteTemplate playerTemplate;
    u8 panelId, markerId, playerId;

    // So com vaga de verdade: 37 tiles contiguos e um slot de paleta
    // livre. Sem isso espera - nunca forca LoadSpritePalette com os 16
    // slots cheios (isso desespawnaria selvagens visiveis).
    if (!CanAllocSpriteTiles(MINIMAP_TILE_COUNT))
        return FALSE;
    if (IndexOfSpritePaletteTag(TAG_NONE) == 0xFF)
        return FALSE;

    sheet.data = sTutorialMinimapGfx;
    sheet.size = sizeof(sTutorialMinimapGfx);
    sheet.tag = TAG_TUTORIAL_MINIMAP;
    LoadSpriteSheet(&sheet);

    palette.data = sTutorialMinimapPal;
    palette.tag = TAG_TUTORIAL_MINIMAP_PAL;
    if (LoadSpritePalette(&palette) == 0xFF)
    {{
        FreeSpriteTilesByTag(TAG_TUTORIAL_MINIMAP);
        return FALSE;
    }}

    panelTemplate.tileTag = TAG_TUTORIAL_MINIMAP;
    panelTemplate.paletteTag = TAG_TUTORIAL_MINIMAP_PAL;
    panelTemplate.oam = &sMinimapPanelOam;
    panelTemplate.anims = gDummySpriteAnimTable;
    panelTemplate.images = NULL;
    panelTemplate.affineAnims = gDummySpriteAffineAnimTable;
    panelTemplate.callback = SpriteCallbackDummy;
    markerTemplate = panelTemplate;
    markerTemplate.oam = &sMinimapDotOam;
    markerTemplate.anims = sMinimapMarkerAnimTable;
    playerTemplate = panelTemplate;
    playerTemplate.oam = &sMinimapDotOam;
    playerTemplate.anims = (gSaveBlock2Ptr->playerGender == FEMALE)
        ? sMinimapPlayerMayAnimTable : sMinimapPlayerBrendanAnimTable;

    panelId = CreateSprite(&panelTemplate, MINIMAP_PANEL_X, MINIMAP_PANEL_Y, 10);
    markerId = CreateSprite(&markerTemplate, MINIMAP_ORIGIN_X, MINIMAP_ORIGIN_Y, 8);
    playerId = CreateSprite(&playerTemplate, MINIMAP_ORIGIN_X, MINIMAP_ORIGIN_Y, 9);
    if (panelId == MAX_SPRITES || markerId == MAX_SPRITES || playerId == MAX_SPRITES)
    {{
        if (panelId != MAX_SPRITES)
            DestroySprite(&gSprites[panelId]);
        if (markerId != MAX_SPRITES)
            DestroySprite(&gSprites[markerId]);
        if (playerId != MAX_SPRITES)
            DestroySprite(&gSprites[playerId]);
        FreeSpriteTilesByTag(TAG_TUTORIAL_MINIMAP);
        FreeSpritePaletteByTag(TAG_TUTORIAL_MINIMAP_PAL);
        return FALSE;
    }}
    gTasks[taskId].tPanelId = panelId;
    gTasks[taskId].tMarkerId = markerId;
    gTasks[taskId].tPlayerId = playerId;
    gTasks[taskId].tCreated = TRUE;
    return TRUE;
}}

// Centro da secao na grade 28x15 -> pixel no painel. FALSE se a secao
// nao tem lugar no mapa (MAPSEC_NONE, dinamicas, fora da grade).
static bool8 TutorialMinimap_SectionPos(u16 mapSection, s16 *x, s16 *y)
{{
    s16 cellX, cellY;

    if (mapSection >= MAPSEC_NONE)
        return FALSE;
    cellX = gRegionMapEntries[mapSection].x + gRegionMapEntries[mapSection].width / 2;
    cellY = gRegionMapEntries[mapSection].y + gRegionMapEntries[mapSection].height / 2;
    if (cellX >= 28 || cellY >= 15)
        return FALSE;
    *x = MINIMAP_ORIGIN_X + cellX * 2;
    *y = MINIMAP_ORIGIN_Y + cellY * 2;
    // O cursor grande tem 8 px: nas celulas da borda (Ever Grande,
    // Dewford) ele vazaria do painel sem o clamp.
    if (*x < 182)
        *x = 182;
    if (*x > 232)
        *x = 232;
    if (*y < 8)
        *y = 8;
    if (*y > 32)
        *y = 32;
    return TRUE;
}}

void Task_TutorialMinimap(u8 taskId)
{{
    const struct TutorialObjective *objective;
    s16 destX, destY, playerX, playerY;

    // A tarefa nasce zerada a cada troca de mapa (ResetTasks em
    // ResumeMap, que tambem reseta sprites e paletas): nada do mapa
    // anterior sobrevive.
    if (gTasks[taskId].tInit == 0)
    {{
        gTasks[taskId].tPanelId = MAX_SPRITES;
        gTasks[taskId].tMarkerId = MAX_SPRITES;
        gTasks[taskId].tPlayerId = MAX_SPRITES;
        gTasks[taskId].tFrames = 0;
        gTasks[taskId].tCreated = FALSE;
        gTasks[taskId].tInit = 1;
    }}
    if (gTasks[taskId].tFrames < 0x3FFF)
        gTasks[taskId].tFrames++;

    // REGRA DO TOGGLE (Eduardo): dicas desligadas em OPCOES = nenhum
    // indicador para onde ir. Gate explicito, antes de criar ou mostrar
    // qualquer coisa: destroi os sprites e libera tiles/paleta.
    // (GetCurrentObjective() tambem devolve NULL com o toggle OFF, mas
    // a regra fica garantida aqui, sem depender so disso.)
    if (!TutorialHintsEnabled())
    {{
        TutorialMinimap_Destroy(taskId);
        return;
    }}

    // Fora do overworld (batalha, menus de tela cheia), durante scripts
    // (dialogo, retrato) ou com controles travados (Start, Bag): some.
    // O menu Start abre no canto superior direito - sem isto o minimapa
    // ficaria por cima dele.
    if (gMain.callback2 != CB2_Overworld || ScriptContext_IsEnabled()
        || ArePlayerFieldControlsLocked())
    {{
        TutorialMinimap_Hide(taskId);
        return;
    }}

    // Sem objetivo (inclui as lacunas da tabela e o fim do tutorial):
    // destroi e libera os recursos, igual ao toggle OFF.
    objective = GetCurrentObjective();
    if (objective == NULL
        || !TutorialMinimap_SectionPos(objective->mapSection, &destX, &destY))
    {{
        TutorialMinimap_Destroy(taskId);
        return;
    }}

    if (!gTasks[taskId].tCreated)
    {{
        // Espera os object events/seguidor nascerem e tenta a cada 60f.
        if (gTasks[taskId].tFrames < 30 || (gTasks[taskId].tFrames % 60) != 0)
            return;
        if (!TutorialMinimap_TryCreate(taskId))
            return;
    }}

    gSprites[gTasks[taskId].tPanelId].invisible = FALSE;
    gSprites[gTasks[taskId].tMarkerId].invisible = FALSE;
    gSprites[gTasks[taskId].tMarkerId].x = destX;
    gSprites[gTasks[taskId].tMarkerId].y = destY;

    if (TutorialMinimap_SectionPos(GetCurrentRegionMapSectionId(), &playerX, &playerY))
    {{
        gSprites[gTasks[taskId].tPlayerId].invisible = FALSE;
        gSprites[gTasks[taskId].tPlayerId].x = playerX;
        gSprites[gTasks[taskId].tPlayerId].y = playerY;
    }}
    else
    {{
        gSprites[gTasks[taskId].tPlayerId].invisible = TRUE;
    }}
}}
"""


FIELD_TASKS_OLD_INCLUDE = '#include "field_tasks.h"\n'
FIELD_TASKS_NEW_INCLUDE = (
    '#include "field_tasks.h"\n'
    f'#include "tutorial_minimap.h" // {MARKER}\n'
)
FIELD_TASKS_OLD_CREATE = """    if (!FuncIsActiveTask(Task_RunTimeBasedEvents))
        CreateTask(Task_RunTimeBasedEvents, 80);
"""
FIELD_TASKS_NEW_CREATE = FIELD_TASKS_OLD_CREATE + f"""
    // {MARKER}: minimapa do tutorial (padrao do jogo, destino piscando).
    if (!FuncIsActiveTask(Task_TutorialMinimap))
        CreateTask(Task_TutorialMinimap, 80);
"""

REGION_OLD = "    template.anims = sRegionMapCursorAnimTable;\n"
REGION_NEW = f"""    // {MARKER}: piscar lento proprio (~1 Hz), sem mudar o cursor.
    template.anims = sRegionMapObjectiveMarkerAnimTable;
"""
REGION_ANCHOR = "static void SpriteCB_ObjectiveMarker(struct Sprite *sprite)\n"
REGION_TABLE = f"""// {MARKER} (rota B): o marcador de destino pisca devagarzinho
// (36f + 24f = ~1 Hz), mais lento que o cursor do jogador (20f + 20f).
static const union AnimCmd sRegionMapObjectiveMarkerAnim[] =
{{
    ANIMCMD_FRAME(0, 36),
    ANIMCMD_FRAME(4, 24),
    ANIMCMD_JUMP(0)
}};

static const union AnimCmd *const sRegionMapObjectiveMarkerAnimTable[] =
{{
    sRegionMapObjectiveMarkerAnim
}};

"""


def plan():
    """Valida tudo e devolve {path: novo_conteudo} (sem gravar)."""
    objective_h = read(OBJECTIVE_H)
    if PHASE1_MARKER not in objective_h:
        fail("fase 1 nao aplicada (tutorial_objective.h sem o marcador)")
    if "TutorialHintsEnabled" not in objective_h:
        fail("tutorial_objective.h sem TutorialHintsEnabled (gate do toggle)")
    grid = parse_layout()
    palette = build_palette()
    sheet = build_sheet(grid)

    changes = {}
    for path, content in ((HEADER_PATH, HEADER_CONTENT),
                          (SOURCE_PATH, source_content(sheet, palette))):
        if os.path.isfile(path):
            existing = read(path)
            if MARKER not in existing:
                fail(f"{path} ja existe sem o marcador - nao sobrescrevo")
            if existing != content:
                # Versao anterior (design rejeitado) -> visual padrao.
                changes[path] = content
        else:
            changes[path] = content

    ft = read(FIELD_TASKS_C)
    if MARKER not in ft:
        for old in (FIELD_TASKS_OLD_INCLUDE, FIELD_TASKS_OLD_CREATE):
            if ft.count(old) != 1:
                fail(f"ancora em field_tasks.c nao unica: {old!r} "
                     f"({ft.count(old)}x)")
        changes[FIELD_TASKS_C] = ft.replace(
            FIELD_TASKS_OLD_INCLUDE, FIELD_TASKS_NEW_INCLUDE).replace(
            FIELD_TASKS_OLD_CREATE, FIELD_TASKS_NEW_CREATE)

    rm = read(REGION_MAP_C)
    if MARKER not in rm:
        if rm.count(REGION_OLD) != 1 or rm.count(REGION_ANCHOR) != 1:
            fail("ancoras em region_map.c nao unicas "
                 f"(anims {rm.count(REGION_OLD)}x, cb {rm.count(REGION_ANCHOR)}x)")
        changes[REGION_MAP_C] = rm.replace(
            REGION_ANCHOR, REGION_TABLE + REGION_ANCHOR).replace(
            REGION_OLD, REGION_NEW)
    return changes


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--dry-run", action="store_true", help="valida, nao grava")
    ap.add_argument("--check", action="store_true", help="so valida")
    args = ap.parse_args()

    changes = plan()
    if not changes:
        print(f"[OK] ja aplicado ({MARKER}) - nada a fazer (SKIPPED)")
        return
    for path in sorted(changes):
        verb = "criaria/editaria" if (args.dry_run or args.check) else "gravado"
        print(f"[{'DRY-RUN' if args.dry_run else 'CHECK' if args.check else 'OK'}] "
              f"{verb}: {path}")
    if args.dry_run or args.check:
        return
    for path, content in changes.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    print(f"[OK] minimapa padrao aplicado ({MARKER}): {len(changes)} arquivo(s)")


if __name__ == "__main__":
    main()
