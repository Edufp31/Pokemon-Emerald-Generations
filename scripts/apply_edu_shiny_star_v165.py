#!/usr/bin/env python3
"""Estrela dourada persistente do shiny -- batalha + tela do grupo (patch 1.6.5).

Decisao do Eduardo (2026-12-08 20:52 BRT): estrela DOURADA. Tambem na tela
do grupo (decisao 19:28 BRT), nao so na batalha.

O que muda
----------
src/battle_interface.c (UpdateNickInHealthbox):
  * Estrela 8x8 dourada (indice 9 da paleta OBJ da healthbox,
    gBattleInterface_BallStatusBarPal = (255, 230, 0)) no tile 0 do sprite
    esquerdo da healthbox, ANTES do nome, em posicao fixa. O mon nao-shiny
    reescreve o tile original, entao a estrela some na troca por um mon
    normal. Cobre intro, troca e batalha dupla, dos dois lados, porque
    UpdateNickInHealthbox e chamada por UpdateHealthboxAttribute em
    HEALTHBOX_NICK / HEALTHBOX_ALL.
  * Jogador: tile 0 e vazio na placa (medido: 0 px), copia direta do tile.
  * Oponente: tile 0 e o canto arredondado da placa; a estrela e mesclada
    por cima do canto (dourado onde a estrela tem pixel, canto onde ela e
    transparente), preservando o arco.

src/party_menu.c (DisplayPartyPokemonNickname + LoadPartyBoxPalette):
  * Estrela 8x8 dourada DEPOIS do apelido (x = 40 + largura do nome), so no
    layout Gen16 2x3 (infoRects == &sGen16PartyBoxInfoRects). DOUBLE / MULTI /
    SHOWCASE usam os rects vanilla e nao sao tocados. Ovo nao ganha estrela.
  * O dourado (RGB(31, 28, 0) = (255, 230, 0)) e carregado no indice 13 da
    paleta da janela da caixa em LoadPartyBoxPalette, em todos os estados --
    o indice 13 nao e usado pela moldura (1/4/5/6/7/8), pelo texto (2/3),
    pela barra de PS (9/10) nem pelo sexo (11/12).

Por que a estrela fica ANTES do nome na batalha (e nao depois, como o design
original sugeria)
---------------------------------------------------------------
Medido com o pin (src/fonts.c gFontSmallLatinGlyphWidths + charmap.txt +
src/data/text/species_names.h, 415 especies): nome + sexo chega a 55 px
(KANGASKHAN, CHARMELEON, CHARMANDER, apelido de 10x 'A'). A area visivel do
nome tem 7 tiles = 56 px e a estrela precisa de 8 px, entao o texto teria que
ter no maximo 48 px -- 45 das 415 especies passam disso. A estrela depois do
nome nao cabe para elas. Antes do nome, no tile do canto, cabe sempre, nao
desloca o texto e nao corta nada. Na Party o nome tem no maximo 50 px (sem o
sexo na string) e a estrela depois dele termina em no maximo 98 px, antes do
simbolo de sexo (x 100) -- la a estrela depois do nome cabe sempre.

Provas medidas (nao assumidas)
------------------------------
  * Paleta: graphics/battle_interface/ball_status_bar.png, indice 9 =
    (255, 230, 0); src/graphics.c:353 (gBattleInterface_BallStatusBarPal e a
    paleta OBJ da healthbox). O script confere o PLTE do PNG antes de aplicar.
  * Placas: graphics/battle_interface/healthbox_{singles,doubles}_{opponent,
    player}.png. Tile 0 do oponente = canto (34 px); tile 0 do jogador = 0 px
    (vazio); tile 1 do jogador = canto (34 px). O canto e byte-identico nas
    4 placas. O script decodifica os PNGs (Python puro, sem PIL) e confere os
    tiles antes de aplicar; se a arte da placa mudar, o script falha alto em
    vez de escrever um canto desatualizado.
  * Nome: UpdateNickInHealthbox copia o nome para os tiles 1-7 e 9-15
    (oponente) e 2-7 e 10-15 (jogador) do sprite esquerdo -- o tile 0 nunca e
    tocado pela copia do nome. TextIntoHealthboxObject (:2589) copia a linha
    1 da janela inteira + so os bytes 20-31 da linha 0.
  * Safari: a caixa do jogador no Safari (caixa de bolas) so e atualizada com
    HEALTHBOX_SAFARI_ALL_TEXT (battle_controller_safari.c:632,
    reshow_battle_screen.c:296), nunca com HEALTHBOX_NICK/ALL -- o hook nao
    e chamado para ela e nao precisa de gate. O mon selvagem no Safari usa o
    controller do oponente e ganha a estrela normalmente.
  * Party: sGen16PartyBoxInfoRects (party_menu.c:584) -- Nickname (40,2,56,8),
    Gender (100,2,8,8). O nome e impresso por DisplayPartyPokemonBarDetail em
    (40,2) FONT_SMALL, e a janela e copiada para a VRAM no fim de
    DisplayPartyPokemonData (DisplayPartyPokemonHPBar -> CopyWindowToVram),
    depois do carimbo da estrela. O blitFunc da caixa redesenha a caixa
    inteira antes do apelido, entao um mon nao-shiny limpa a estrela.

O que NAO muda
--------------
  * Nenhum .c novo; nenhum `static` com inicializador (tudo `static const`,
    vai para .rodata, nao para .data -- padrao da #72).
  * Os tiles da batalha sao `u32[8]`, nao `u8[32]`: `CpuCopy32` exige fonte
    alinhada a 4 (`_Static_assert` em `include/gba/macro.h:32`) e um array
    `u8` tem `_Alignof` 1 -- com `u8` o host gcc ja falha e o CI quebraria
    (mesma classe de erro da build #77; o host gcc pegou antes de subir).
    O tile da Party continua `u8[32]` (`BlitBitmapToWindow` recebe
    `const u8 *`, sem assert de alinhamento).
  * Nenhum save: nao toca SaveBlock2.
  * A arte do tile nao vai para a tabela GetHealthboxElementGfxPtr (sugestao
    do design): o tile entra como `static const` no proprio .c, sem tocar o
    pipeline de graficos (PNG novo + regra de build + enum). Mesmos bytes,
    menos partes moveis.
  * Nenhum TEXT_COLOR_BLACK / COMPOUND_STRING (proibidos no projeto).

Precondicoes (falha alta, nada escrito)
----------------------------------------
  * O redesenho da Party 2x3 ja aplicado (sGen16PartyBoxInfoRects em
    src/party_menu.c). Num pristino o script sai 1 sem escrever nada
    (controle negativo): a estrela da Party so existe por cima do arquivo
    redesenhado, na ordem da cadeia.
  * As 4 placas healthbox_* e a paleta ball_status_bar.png com os bytes
    medidos (verificacao dos PNGs).
  * UpdateNickInHealthbox presente em src/battle_interface.c.

Uso: apply_edu_shiny_star_v165.py [--dry-run] --repo <repo>
  --dry-run: verifica todas as ancoras e os PNGs, mostra o que mudaria,
  sai 0 sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na workflow: depois de "Wire SwSh text-window style option v1.6"
  (ultimo passo de script da 1.6), antes de "Compile Generations gameplay
  baseline". Cadeia: passos 59-61 (dry-run / apply / 2a execucao).
"""
from __future__ import annotations

import argparse
import struct
import sys
import zlib
from pathlib import Path

MARKER = "EDU_SHINY_STAR_V165"
REPORT_NAME = "shiny_star_v165_report.txt"

# Tile da estrela 8x8 (4bpp, GBA: nibble baixo = pixel da esquerda).
# Desenho: estrela de 4 pontas (faísca), 7 px de altura, centrada no tile.
# Batalha: indice 9 (dourado da paleta OBJ da healthbox). Party: indice 13
# (dourado carregado no indice 13 da paleta da janela da caixa).
STAR_TILE_BATTLE = bytes([
    0x00, 0x00, 0x00, 0x00,
    0x00, 0x90, 0x09, 0x00,
    0x00, 0x90, 0x09, 0x00,
    0x00, 0x99, 0x99, 0x00,
    0x99, 0x99, 0x99, 0x99,
    0x00, 0x99, 0x99, 0x00,
    0x00, 0x90, 0x09, 0x00,
    0x00, 0x90, 0x09, 0x00,
])
STAR_TILE_PARTY = bytes([
    0x00, 0x00, 0x00, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
    0x00, 0xDD, 0xDD, 0x00,
    0xDD, 0xDD, 0xDD, 0xDD,
    0x00, 0xDD, 0xDD, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
    0x00, 0xD0, 0x0D, 0x00,
])
# Tile 0 original da placa da healthbox (canto arredondado), medido em
# graphics/battle_interface/healthbox_singles_opponent.png -- byte-identico
# em healthbox_{singles,doubles}_{opponent,player}.png (tile 0 do oponente,
# tile 1 do jogador). Verificado pelo preflight dos PNGs abaixo.
CORNER_TILE = bytes([
    0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x50, 0x66,
    0x00, 0x50, 0x86, 0x77,
    0x00, 0x85, 0x87, 0x34,
    0x00, 0x76, 0x24, 0x22,
    0x50, 0x88, 0x22, 0x22,
    0x60, 0x47, 0x22, 0x22,
])
GOLD_RGB = (255, 230, 0)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int,
                  label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} "
            f"occurrence(s), found {found}")
    return content.replace(old, new)


def c_bytes(data: bytes) -> str:
    """32 bytes como 8 linhas de 4 literais hex, no estilo do codigo."""
    lines = []
    for i in range(0, 32, 4):
        lines.append("    " + ", ".join(f"0x{b:02X}" for b in data[i:i + 4]) + ",")
    return "\n".join(lines)


def c_u32s(data: bytes) -> str:
    """32 bytes como 8 literais u32 little-endian (mesmos bytes na memoria).
    Os tiles da batalha sao u32 (nao u8): CpuCopy32 exige fonte com
    alinhamento >= 4 (_Static_assert em include/gba/macro.h:32) e um array
    u8 tem _Alignof 1 -- com u8 o CI quebraria (o host gcc pegou isso)."""
    lines = []
    for i in range(0, 32, 4):
        value = int.from_bytes(data[i:i + 4], "little")
        lines.append(f"    0x{value:08X},")
    return "\n".join(lines)


# --- PNG 4bpp indexado, Python puro (sem PIL) ------------------------------
# So para o preflight: confere que os tiles da placa e a paleta dourada sao
# os medidos. Decodificador minimo (IHDR/PLTE/IDAT, filtros 0-4, sem
# entrelacamento). Testado byte a byte contra o PIL nos 4 PNGs das placas.

def read_png_indexed(path: Path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"Not a PNG file: {path}")
    pos = 8
    width = height = bitdepth = colortype = interlace = None
    palette = None
    idat = b""
    while pos < len(data):
        length, chunk_type = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        if chunk_type == b"IHDR":
            (width, height, bitdepth, colortype, _comp, _filt,
             interlace) = struct.unpack(">IIBBBBB", chunk)
        elif chunk_type == b"PLTE":
            palette = chunk
        elif chunk_type == b"IDAT":
            idat += chunk
        elif chunk_type == b"IEND":
            break
        pos += 12 + length
    if colortype != 3 or bitdepth != 4 or interlace != 0:
        raise SystemExit(
            f"{path}: unsupported PNG (colortype {colortype}, bitdepth "
            f"{bitdepth}, interlace {interlace}); expected indexed 4bpp, "
            f"not interlaced")
    raw = zlib.decompress(idat)
    stride = (width + 1) // 2  # 4bpp: 2 pixels por byte
    pixels = bytearray(width * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 0:
            pass
        elif filt == 1:
            for i in range(1, stride):
                line[i] = (line[i] + line[i - 1]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - 1] if i else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - 1] if i else 0
                b = prev[i]
                c = prev[i - 1] if i else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pred = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pred) & 0xFF
        else:
            raise SystemExit(f"{path}: bad PNG filter {filt} on row {y}")
        for x in range(width):
            byte = line[x // 2]
            pixels[y * width + x] = (byte >> 4) if x % 2 == 0 else (byte & 0xF)
        prev = line
    return width, height, pixels, palette


def png_tile_bytes(width: int, pixels: bytearray, tx: int, ty: int) -> bytes:
    """Tile 8x8 em coordenadas de tile, na ordem 4bpp do GBA."""
    out = bytearray()
    for y in range(ty * 8, ty * 8 + 8):
        for x in range(tx * 8, tx * 8 + 8, 2):
            out.append((pixels[y * width + x + 1] << 4) | pixels[y * width + x])
    return bytes(out)


def check_plate_pngs(root: Path) -> None:
    """Preflight: canto da placa e tile vazio do jogador sao os medidos,
    e o indice 9 da paleta da healthbox e o dourado (255, 230, 0)."""
    gfx = root / "graphics" / "battle_interface"
    for name, corner_tile, blank_tile in (
        ("healthbox_singles_opponent", 0, None),
        ("healthbox_doubles_opponent", 0, None),
        ("healthbox_singles_player", 1, 0),
        ("healthbox_doubles_player", 1, 0),
    ):
        path = gfx / f"{name}.png"
        if not path.is_file():
            raise SystemExit(f"Required plate art not found: {path}")
        width, _height, pixels, _palette = read_png_indexed(path)
        got = png_tile_bytes(width, pixels, corner_tile, 0)
        if got != CORNER_TILE:
            raise SystemExit(
                f"{path}: tile do canto mudou (tile {corner_tile}). O tile "
                f"embutido em sEduHealthboxCornerTile nao vale mais para "
                f"esta placa -- medir de novo e atualizar o script, nao "
                f"aplicar com o canto desatualizado.")
        if blank_tile is not None:
            blank = png_tile_bytes(width, pixels, blank_tile, 0)
            if blank != bytes(32):
                raise SystemExit(
                    f"{path}: tile {blank_tile} (jogador) nao esta vazio. "
                    f"O carimbo direto da estrela no tile 0 do jogador "
                    f"apagaria pixels da placa -- revisar o desenho.")
    pal_path = gfx / "ball_status_bar.png"
    if not pal_path.is_file():
        raise SystemExit(f"Required palette art not found: {pal_path}")
    _w, _h, _px, palette = read_png_indexed(pal_path)
    if palette is None or len(palette) < 30:
        raise SystemExit(f"{pal_path}: sem PLTE com ao menos 10 cores")
    gold = tuple(palette[9 * 3:9 * 3 + 3])
    if gold != GOLD_RGB:
        raise SystemExit(
            f"{pal_path}: indice 9 da paleta e {gold}, esperado "
            f"{GOLD_RGB} (dourado). A estrela da batalha usaria a cor "
            f"errada -- revisar a paleta.")


# --- Blocos de codigo novos -------------------------------------------------

BATTLE_DATA = f"""// EDU_SHINY_STAR_V165: estrela dourada persistente do shiny na healthbox.
// Decisao do Eduardo (2026-12-08): dourada, batalha + Party, patch 1.6.5.
// A estrela fica no tile 0 do sprite esquerdo da healthbox, ANTES do nome,
// em posicao fixa: o nome pode ter ate 55 px (10 chars + sexo) e 45 das 415
// especies passam de 48 px, entao a estrela depois do nome nao caberia.
// O tile 0 nunca e tocado pela copia do nome (oponente: tiles 1-7 e 9-15;
// jogador: tiles 2-7 e 10-15), entao a estrela nao corta o nome e o nome
// nao apaga a estrela. O mon nao-shiny reescreve o tile original, entao a
// estrela some na troca por um mon normal.
// Cor: indice 9 da paleta OBJ da healthbox (gBattleInterface_BallStatusBarPal
// = (255, 230, 0), medido em graphics/battle_interface/ball_status_bar.png
// e conferido pelo preflight dos PNGs). O canto da placa (tile 0 do
// oponente) e o mesmo nas 4 placas (medido nos PNGs de
// graphics/battle_interface/healthbox_*_opponent/player.png).
// static const: vai para .rodata, nao para .data (padrao da #72).
// Os tiles sao u32[8] (nao u8[32]): CpuCopy32 exige fonte alinhada a 4
// (_Static_assert em include/gba/macro.h:32) e um array u8 tem _Alignof 1.
static const u32 sEduShinyStarTile[8] =
{{
{c_u32s(STAR_TILE_BATTLE)}
}};

static const u32 sEduHealthboxCornerTile[8] =
{{
{c_u32s(CORNER_TILE)}
}};

// Mescla a estrela dourada por cima do canto original da placa: onde a
// estrela tem pixel, vence o dourado (9); onde e transparente (0), fica o
// canto. Preserva o arco arredondado da placa do oponente. O destino e
// u32 (alinhado a 4, como CpuCopy32 exige); a mescla escreve byte a byte.
static void EduBuildShinyStarCornerTile(u32 *dest)
{{
    s32 i;
    u8 *destBytes = (u8 *)dest;
    const u8 *starBytes = (const u8 *)sEduShinyStarTile;
    const u8 *cornerBytes = (const u8 *)sEduHealthboxCornerTile;

    for (i = 0; i < 32; i++)
    {{
        u8 starByte = starBytes[i];
        u8 cornerByte = cornerBytes[i];
        u8 out = 0;

        if ((starByte & 0x0F) != 0)
            out |= (starByte & 0x0F);
        else
            out |= (cornerByte & 0x0F);
        if ((starByte & 0xF0) != 0)
            out |= (starByte & 0xF0);
        else
            out |= (cornerByte & 0xF0);
        destBytes[i] = out;
    }}
}}

"""

BATTLE_FUNC_OLD = """static void UpdateNickInHealthbox(u8 healthboxSpriteId, struct Pokemon *mon)
{"""

BATTLE_HOOK_OLD = """    else
    {
        TextIntoHealthboxObject((void *)(OBJ_VRAM0 + 0x20 + spriteTileNum), windowTileData, 7);
    }

    RemoveWindowOnHealthbox(windowId);
}"""

BATTLE_HOOK_NEW = """    else
    {
        TextIntoHealthboxObject((void *)(OBJ_VRAM0 + 0x20 + spriteTileNum), windowTileData, 7);
    }

    // EDU_SHINY_STAR_V165: estrela dourada persistente no tile 0 do sprite
    // esquerdo (antes do nome, posicao fixa). O tile 0 nao e tocado pela
    // copia do nome acima, entao a estrela nunca corta o nome. O mon
    // nao-shiny reescreve o tile original, entao a estrela some na troca.
    if (GetBattlerSide(gSprites[healthboxSpriteId].data[6]) == B_SIDE_PLAYER)
    {
        if (IsMonShiny(mon))
            CpuCopy32(sEduShinyStarTile, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        else
            CpuFill32(0, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
    }
    else
    {
        if (IsMonShiny(mon))
        {
            u32 starTile[8];

            EduBuildShinyStarCornerTile(starTile);
            CpuCopy32(starTile, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        }
        else
        {
            CpuCopy32(sEduHealthboxCornerTile, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        }
    }

    RemoveWindowOnHealthbox(windowId);
}"""

PARTY_DATA = f"""// EDU_SHINY_STAR_V165: estrela dourada da Party (decisao do Eduardo
// 2026-12-08: dourada, tambem na tela do grupo, patch 1.6.5). O tile usa o
// indice 13 da paleta da janela da caixa, que nao e usado por nada da caixa
// (texto 2/3, moldura 1/4/5/6/7/8, barra de PS 9/10, sexo 11/12) -- o
// dourado e carregado em LoadPartyBoxPalette, em todos os estados, para nao
// depender do estado da caixa. A estrela vai DEPOIS do apelido
// (x = 40 + largura do nome): o nome tem no maximo 50 px (medido em
// FONT_SMALL sobre os 415 nomes + apelido de 10 chars), entao a estrela
// termina em no maximo 98 px, antes do simbolo de sexo (x 100).
// static const: vai para .rodata, nao para .data (padrao da #72).
static const u8 sEduPartyShinyStarTile[32] =
{{
{c_bytes(STAR_TILE_PARTY)}
}};

static const u16 sEduPartyShinyStarGold = RGB(31, 28, 0); // (255, 230, 0), o mesmo dourado da healthbox
"""

PARTY_OVERRIDES_OLD = """    // Slot vazio (sem mon)
    { 17, RGB(10, 10, 11)}, { 27, RGB( 5,  5,  6)}, { 28, RGB( 5,  5,  6)},
};"""

PARTY_PAL_OLD = """    else
    {
        LOAD_PARTY_BOX_PAL(sPartyBoxEmptySlotPalIds1, sPartyBoxPalOffsets1);
        LOAD_PARTY_BOX_PAL(sPartyBoxEmptySlotPalIds2, sPartyBoxPalOffsets2);
    }
}"""

PARTY_PAL_NEW = """    else
    {
        LOAD_PARTY_BOX_PAL(sPartyBoxEmptySlotPalIds1, sPartyBoxPalOffsets1);
        LOAD_PARTY_BOX_PAL(sPartyBoxEmptySlotPalIds2, sPartyBoxPalOffsets2);
    }

    // EDU_SHINY_STAR_V165: dourado da estrela shiny no indice 13 da paleta
    // da janela da caixa, em todos os estados (o indice 13 nao e usado pela
    // moldura, pelo texto, pela barra de PS nem pelo sexo).
    LoadPalette(&sEduPartyShinyStarGold, palOffset + 13, PLTT_SIZEOF(1));
}"""

PARTY_NICK_OLD = """static void DisplayPartyPokemonNickname(struct Pokemon *mon, struct PartyMenuBox *menuBox, u8 c)
{
    u8 nickname[POKEMON_NAME_LENGTH + 1];

    if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE)
    {
        if (c == 1)
            menuBox->infoRects->blitFunc(menuBox->windowId, menuBox->infoRects->dimensions[0] >> 3, menuBox->infoRects->dimensions[1] >> 3, menuBox->infoRects->dimensions[2] >> 3, menuBox->infoRects->dimensions[3] >> 3, FALSE);
        GetMonNickname(mon, nickname);
        DisplayPartyPokemonBarDetail(menuBox->windowId, nickname, 0, menuBox->infoRects->dimensions);
    }
}"""

PARTY_NICK_NEW = """static void DisplayPartyPokemonNickname(struct Pokemon *mon, struct PartyMenuBox *menuBox, u8 c)
{
    u8 nickname[POKEMON_NAME_LENGTH + 1];

    if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE)
    {
        if (c == 1)
            menuBox->infoRects->blitFunc(menuBox->windowId, menuBox->infoRects->dimensions[0] >> 3, menuBox->infoRects->dimensions[1] >> 3, menuBox->infoRects->dimensions[2] >> 3, menuBox->infoRects->dimensions[3] >> 3, FALSE);
        GetMonNickname(mon, nickname);
        DisplayPartyPokemonBarDetail(menuBox->windowId, nickname, 0, menuBox->infoRects->dimensions);
        // EDU_SHINY_STAR_V165: estrela dourada depois do apelido, so no
        // layout Gen16 2x3 (infoRects == &sGen16PartyBoxInfoRects). DOUBLE /
        // MULTI / SHOWCASE usam os rects vanilla e nao sao tocados. Ovo nao
        // ganha estrela (o shiny do ovo fica escondido ate chocar). O blitFunc
        // da caixa redesenha a caixa inteira antes do apelido, entao um mon
        // nao-shiny limpa a estrela; a janela e copiada para a VRAM no fim
        // de DisplayPartyPokemonData (DisplayPartyPokemonHPBar).
        if (menuBox->infoRects == &sGen16PartyBoxInfoRects && IsMonShiny(mon) && !GetMonData(mon, MON_DATA_IS_EGG))
        {
            s32 nameWidth = GetStringWidth(FONT_SMALL, nickname, 0);
            u16 starX = menuBox->infoRects->dimensions[0] + (u16)nameWidth;

            BlitBitmapToWindow(menuBox->windowId, sEduPartyShinyStarTile, starX, menuBox->infoRects->dimensions[1], 8, 8);
        }
    }
}"""

FORBIDDEN = ("TEXT_COLOR_BLACK", "COMPOUND_STRING")


def build_report(changes: list[str]) -> str:
    lines = [
        "Pokemon Emerald: Generations - Estrela dourada do shiny (patch 1.6.5)",
        "Script: scripts/apply_edu_shiny_star_v165.py",
        "Files patched: src/battle_interface.c, src/party_menu.c",
        "",
        "Decisao do Eduardo (2026-12-08): estrela DOURADA, na batalha e na",
        "tela do grupo. Persistente (nao so o brilho de ~1s da entrada).",
        "",
        "Batalha (UpdateNickInHealthbox): estrela 8x8 dourada (indice 9 da",
        "paleta OBJ da healthbox, (255, 230, 0)) no tile 0 do sprite esquerdo,",
        "antes do nome, posicao fixa. O nome pode ter ate 55 px e 45 das 415",
        "especies passam de 48 px, entao a estrela depois do nome nao caberia",
        "-- antes do nome cabe sempre e nao corta nada. Jogador: tile 0 vazio,",
        "copia direta. Oponente: estrela mesclada por cima do canto",
        "arredondado da placa (o canto fica onde a estrela e transparente).",
        "Mon nao-shiny reescreve o tile original (a estrela some na troca).",
        "",
        "Party (DisplayPartyPokemonNickname, layout Gen16 2x3): estrela 8x8",
        "dourada depois do apelido (x = 40 + largura do nome, no maximo 98 px,",
        "antes do sexo em x 100). Dourado carregado no indice 13 da paleta da",
        "janela em LoadPartyBoxPalette, em todos os estados. Ovo sem estrela.",
        "",
        "Changes applied:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend([
        "",
        "Verify in mGBA: batalha com shiny do jogador e shiny do oponente",
        "(simples e dupla), apelido curto e apelido de 10 caracteres; a",
        "estrela aparece antes do nome, dourada, sem cortar o nome; na troca",
        "por um mon normal a estrela some. Party: estrela dourada depois do",
        "nome do shiny, antes do sexo; ovo sem estrela; DOUBLE/MULTI sem",
        "mudanca. Safari: mon selvagem shiny com estrela; caixa de bolas",
        "sem estrela (certo).",
    ])
    return "\n".join(lines) + "\n"


def patch_shiny_star(root: Path, dry_run: bool) -> str:
    battle_path = "src/battle_interface.c"
    party_path = "src/party_menu.c"
    battle = read_text(root, battle_path)
    party = read_text(root, party_path)

    battle_has = MARKER in battle
    party_has = MARKER in party
    if battle_has and party_has:
        return ("SKIPPED: marker already present in both files, shiny star "
                "already applied; no changes made.")
    if battle_has != party_has:
        raise SystemExit(
            "Partial state: marker present in only one of "
            f"{battle_path} / {party_path}. Refusing to half-apply -- "
            "inspect the tree before running again.")

    # Preflight 1: a Party redesenhada (cadeia) tem que estar aplicada.
    # Num pristino ela nao existe: o script sai 1 sem escrever nada.
    if "sGen16PartyBoxInfoRects" not in party:
        raise SystemExit(
            f"{party_path}: layout Gen16 2x3 da Party nao encontrado "
            f"(sGen16PartyBoxInfoRects). Este script escreve por cima do "
            f"arquivo redesenhado -- rodar a cadeia ate o passo da Party "
            f"primeiro.")
    if "static void UpdateNickInHealthbox(u8 healthboxSpriteId, struct Pokemon *mon)" not in battle:
        raise SystemExit(
            f"{battle_path}: UpdateNickInHealthbox nao encontrado.")

    # Preflight 2: os PNGs das placas e a paleta sao os medidos.
    check_plate_pngs(root)

    changes: list[str] = []

    # --- Batalha ---
    battle = replace_exact(battle, BATTLE_FUNC_OLD, BATTLE_DATA + BATTLE_FUNC_OLD, 1,
                           "battle data before UpdateNickInHealthbox")
    changes.append("src/battle_interface.c: sEduShinyStarTile (u32[8], indice 9), sEduHealthboxCornerTile (u32[8], canto original da placa) e EduBuildShinyStarCornerTile antes de UpdateNickInHealthbox. Os tiles sao u32 porque CpuCopy32 exige fonte alinhada a 4 (um array u8 tem _Alignof 1 e quebra o build).")

    battle = replace_exact(battle, BATTLE_HOOK_OLD, BATTLE_HOOK_NEW, 1,
                           "shiny star write in UpdateNickInHealthbox")
    changes.append("src/battle_interface.c: UpdateNickInHealthbox escreve a estrela no tile 0 do sprite esquerdo (jogador: copia direta; oponente: mescla por cima do canto) quando IsMonShiny(mon), e reescreve o tile original quando nao e shiny.")

    # --- Party ---
    party = replace_exact(party, PARTY_OVERRIDES_OLD,
                          PARTY_OVERRIDES_OLD + "\n\n" + PARTY_DATA.rstrip("\n"), 1,
                          "party star data after sGen16DarkBoxPalOverrides")
    changes.append("src/party_menu.c: sEduPartyShinyStarTile (32 bytes, indice 13) e sEduPartyShinyStarGold (RGB(31, 28, 0)) depois de sGen16DarkBoxPalOverrides.")

    party = replace_exact(party, PARTY_PAL_OLD, PARTY_PAL_NEW, 1,
                          "shiny star gold in LoadPartyBoxPalette")
    changes.append("src/party_menu.c: LoadPartyBoxPalette carrega o dourado no indice 13 da paleta da janela da caixa, em todos os estados.")

    party = replace_exact(party, PARTY_NICK_OLD, PARTY_NICK_NEW, 1,
                          "shiny star stamp in DisplayPartyPokemonNickname")
    changes.append("src/party_menu.c: DisplayPartyPokemonNickname carimba a estrela depois do apelido (x = 40 + GetStringWidth) quando o layout e o Gen16 2x3, o mon e shiny e nao e ovo.")

    for label, content in ((battle_path, battle), (party_path, party)):
        for bad in FORBIDDEN:
            if bad in content and bad not in read_text(root, label):
                raise SystemExit(
                    f"{label}: forbidden identifier {bad} introduced by "
                    f"the patch -- refusing to write.")
        if content.count(MARKER) < 2:
            raise SystemExit(
                f"{label}: marker {MARKER} missing after patch -- the "
                f"patch is incomplete, refusing to write.")

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, battle_path, battle)
    write_text(root, party_path, party)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8",
                                         newline="\n")
    print(f"Applied shiny star (1.6.5) to {battle_path} and {party_path}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Add the persistent gold shiny star in battle (healthbox) "
                    "and in the Party (Gen16 2x3 layout), patch 1.6.5.")
    parser.add_argument("--repo", default=".",
                        help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_shiny_star(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        # Leave a report documenting the skip, but never overwrite the
        # full report from the original apply.
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - Estrela dourada do shiny (patch 1.6.5)\n"
                "SKIPPED: marker already present, shiny star already applied; no changes made.\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"Report written to build/{REPORT_NAME}.")
        return
    if result.startswith("DRY-RUN"):
        print(result)
        return
    print(result)


if __name__ == "__main__":
    main()
