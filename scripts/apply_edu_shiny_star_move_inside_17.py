#!/usr/bin/env python3
"""Move a estrela shiny da batalha para DENTRO da placa de HP (1.7).

Decisao do Eduardo (2026-12-09, "Pode mover a estrela pra ai"): a estrela
dourada do shiny sai de fora da placa (tile 0, a esquerda) e vai para o
espaco vazio embaixo do nome, antes do HP. Vale so para o PROXIMO build
(1.7); o BPS 1.6.5 que o Eduardo esta testando nao muda.

O QUE ESTE SCRIPT FAZ (somente src/battle_interface.c):
- Move a estrela do tile 0 para um tile DENTRO da placa, por placa:
    jogador simples: tile 25 (linha 3, col 1) — embaixo do "T", acima da barra
    jogador duplas:  tile 17 (linha 2, col 1) — embaixo do "T"
    oponente simples: tile 25 (linha 3, col 1) — embaixo do "T"
    oponente duplas:  tile 16 (linha 2, col 0) — a esquerda do "T"
  Os 4 tiles sao livres em todas as configuracoes: nao sao nome (jogador
  2-7/10-15, oponente 1-7/9-15), nao sao icone de status (oponente 17-19,
  jogador simples 26-28, jogador duplas 18-20), nao sao numeros de HP
  (jogador simples 31, oponente simples 20-22; nas duplas os numeros vao
  para o sprite da barra) e nao ficam sob a barra de HP (jogador x>=32,
  oponente x>=24). O tile 25 do oponente simples tem a ponta inferior 2 px
  abaixo da borda inferior da placa (4 px sobre o fundo); nas duplas o
  tile 25 e quase todo fora da placa, por isso o oponente usa o tile 16 e
  o jogador o tile 17 nas duplas.
- Restaura o tile 0 em toda atualizacao (a estrela nao mora mais la), com
  o canto CERTO por placa. Isto corrige dois bugs latentes da cadeia 1.7:
  (a) a placa L2 moveu o canto do jogador para o tile 0 (na 1.6.5 o tile 0
  era vazio e o canto era o tile 1); o codigo antigo apagava o canto do
  jogador simples a cada nick (CpuFill32(0, ...) no nao-shiny) e o trocava
  pela estrela no shiny. (b) o canto embutido sEduHealthboxCornerTile era
  o da 1.6.5 (34 px); a L2 redesenhou o canto (27 px). O canto antigo
  continua certo so nas placas de duplas (nao redesenhadas pela L2).
- A tela do grupo (Party) NAO muda: so as placas de batalha.

PRE-CONDICOES (fail-high, sem escrever nada se falhar):
- A arvore tem que ser a cadeia 1.7 com a estrela 1.6.5 ja aplicada
  (marcador EDU_SHINY_STAR_V165 2x em src/battle_interface.c) e as
  placas L2 (cantos e tiles medidos nos PNGs). Numa arvore 1.6.5 (placa
  clara, canto antigo, tile 0 do jogador vazio) o preflight dos PNGs
  aborta: os bytes embutidos aqui sao os da placa L2 escura.
- Os PNGs das 4 placas tem que ter exatamente os tiles medidos (o
  preflight decodifica os PNGs e compara byte a byte) e o dourado tem
  que ser o indice 9 (255, 230, 0) da paleta da healthbox.

Suporta:
  - --dry-run: mostra as mudancas planejadas sem escrever.
  - Aplicacao padrao: pre-valida tudo (ancoras de codigo + PNGs) ANTES
    de escrever qualquer coisa, aplica e confere o marcador.
- Idempotente: segunda execucao e no-op (exit 0, "SKIPPED").
- Nao toca em party_menu.c, nos PNGs, em workflow nem em GitHub/CI.
"""

from __future__ import annotations

import argparse
import struct
import sys
import zlib
from pathlib import Path

MARKER = "EDU_SHINY_STAR_V165"
NEW_MARKER = "EDU_SHINY_STAR_MOVE_INSIDE_17"
REPORT_NAME = "RELATORIO-ESTRELA-MOVE-DENTRO-17.md"
BATTLE_PATH = "src/battle_interface.c"

# Tiles medidos nos PNGs da cadeia 1.7 (placas L2), ordem 4bpp do GBA,
# 32 bytes cada. Verificados pelo preflight (decodifica os PNGs).
TILES = {
    # Canto L2 (simples, jogador e oponente, tile 0): 27 px.
    "corner_singles": bytes.fromhex(
        "0000000000000000000000880000806600006822008026aa0068223a8026223a"),
    # Canto antigo (duplas do oponente, tile 0): 34 px. E o valor ja
    # embutido em sEduHealthboxCornerTile (cadeia 1.6.5).
    "corner_doubles_opp": bytes.fromhex(
        "0000000000000000000050660050867700858734007624225088222260472222"),
    # Jogador simples, tile 25: preenchimento uniforme (indice 3).
    "orig_player_singles_25": bytes.fromhex(
        "3333333333333333333333333333333333333333333333333333333333333333"),
    # Jogador duplas, tile 17: borda esquerda + preenchimento.
    "orig_player_doubles_17": bytes.fromhex(
        "6037222265372222663722226637222266372222663722226637222266472222"),
    # Oponente simples, tile 25: preenchimento + borda inferior.
    "orig_opp_singles_25": bytes.fromhex(
        "3333333333333333222222225522222266556666888888880000000000000000"),
    # Oponente duplas, tile 16: borda esquerda + preenchimento.
    "orig_opp_doubles_16": bytes.fromhex(
        "6037222260372222603722226037222260372222603722226037222260472222"),
}
ZERO_TILE = bytes(32)
GOLD_RGB = (255, 230, 0)

# (arquivo PNG, tile, bytes esperados) — o preflight compara cada um.
PNG_CHECKS = (
    ("graphics/battle_interface/healthbox_singles_player.png", 0,
     "corner_singles"),
    ("graphics/battle_interface/healthbox_singles_player.png", 25,
     "orig_player_singles_25"),
    ("graphics/battle_interface/healthbox_singles_opponent.png", 0,
     "corner_singles"),
    ("graphics/battle_interface/healthbox_singles_opponent.png", 25,
     "orig_opp_singles_25"),
    ("graphics/battle_interface/healthbox_doubles_player.png", 0, None),
    ("graphics/battle_interface/healthbox_doubles_player.png", 17,
     "orig_player_doubles_17"),
    ("graphics/battle_interface/healthbox_doubles_opponent.png", 0,
     "corner_doubles_opp"),
    ("graphics/battle_interface/healthbox_doubles_opponent.png", 16,
     "orig_opp_doubles_16"),
)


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
# entrelacamento).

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
    if colortype != 3 or bitdepth not in (4, 8) or interlace != 0:
        raise SystemExit(
            f"{path}: unsupported PNG (colortype {colortype}, bitdepth "
            f"{bitdepth}, interlace {interlace}); expected indexed 4bpp or "
            f"8bpp, not interlaced")
    raw = zlib.decompress(idat)
    # 4bpp: 2 pixels por byte; 8bpp: 1 pixel por byte. As placas L2 de
    # simples foram salvas como 8bpp (as de duplas e as da 1.6.5 sao 4bpp);
    # os indices de paleta sao os mesmos (0-15).
    stride = (width + 1) // 2 if bitdepth == 4 else width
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
            if bitdepth == 4:
                byte = line[x // 2]
                pixels[y * width + x] = (byte >> 4) if x % 2 == 0 else (byte & 0xF)
            else:
                pixels[y * width + x] = line[x]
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
    for rel, tile, key in PNG_CHECKS:
        path = root / rel
        width, height, pixels, _palette = read_png_indexed(path)
        got = png_tile_bytes(width, pixels, tile % 8, tile // 8)
        expected = ZERO_TILE if key is None else TILES[key]
        if got != expected:
            raise SystemExit(
                f"{rel}: tile {tile} difere do medido "
                f"(esperado {expected.hex()}, obtido {got.hex()}). "
                f"Este script so aplica sobre as placas L2 da cadeia 1.7.")
    ball_path = root / "graphics/battle_interface/ball_status_bar.png"
    _w, _h, _px, palette = read_png_indexed(ball_path)
    gold = tuple(palette[9 * 3:9 * 3 + 3])
    if gold != GOLD_RGB:
        raise SystemExit(
            f"{ball_path}: indice 9 da paleta nao e o dourado "
            f"(esperado {GOLD_RGB}, obtido {gold}).")


# --- Blocos de codigo -------------------------------------------------------
# OLD_BLOCK_1 e OLD_HOOK sao o texto exato atual de battle_interface.c
# (cadeia 1.7 com a estrela 1.6.5). Preenchidos na criacao do script a
# partir do arquivo; replace_exact falha se o arquivo diferir em 1 byte.

OLD_BLOCK_1 = """// EDU_SHINY_STAR_V165: estrela dourada persistente do shiny na healthbox.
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
{
    0x00000000,
    0x00099000,
    0x00099000,
    0x00999900,
    0x99999999,
    0x00999900,
    0x00099000,
    0x00099000,
};

static const u32 sEduHealthboxCornerTile[8] =
{
    0x00000000,
    0x00000000,
    0x66500000,
    0x77865000,
    0x34878500,
    0x22247600,
    0x22228850,
    0x22224760,
};

// Mescla a estrela dourada por cima do canto original da placa: onde a
// estrela tem pixel, vence o dourado (9); onde e transparente (0), fica o
// canto. Preserva o arco arredondado da placa do oponente. O destino e
// u32 (alinhado a 4, como CpuCopy32 exige); a mescla escreve byte a byte.
static void EduBuildShinyStarCornerTile(u32 *dest)
{
    s32 i;
    u8 *destBytes = (u8 *)dest;
    const u8 *starBytes = (const u8 *)sEduShinyStarTile;
    const u8 *cornerBytes = (const u8 *)sEduHealthboxCornerTile;

    for (i = 0; i < 32; i++)
    {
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
    }
}"""

OLD_HOOK = """    // EDU_SHINY_STAR_V165: estrela dourada persistente no tile 0 do sprite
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
    }"""


def build_new_block_1() -> str:
    parts = []
    parts.append(
        "// EDU_SHINY_STAR_V165: estrela dourada persistente do shiny na healthbox.\n"
        "// Decisao do Eduardo (2026-12-08): dourada, batalha + Party, patch 1.6.5.\n"
        "// EDU_SHINY_STAR_MOVE_INSIDE_17: a estrela saiu de fora da placa e foi\n"
        "// para DENTRO, no espaco vazio embaixo do nome, antes do HP (decisao do\n"
        "// Eduardo, 2026-12-09; vale para o proximo build, nao para o BPS 1.6.5).\n"
        "// A estrela fica no sprite esquerdo da healthbox, em posicao fixa por\n"
        "// placa (o nome pode ter ate 55 px e 45 das 415 especies passam de 48 px,\n"
        "// entao a estrela depois do nome nao caberia):\n"
        "//   jogador simples: tile 25 (linha 3, col 1) — embaixo do \"T\", acima da barra\n"
        "//   jogador duplas:  tile 17 (linha 2, col 1) — embaixo do \"T\"\n"
        "//   oponente simples: tile 25 (linha 3, col 1) — embaixo do \"T\"\n"
        "//   oponente duplas:  tile 16 (linha 2, col 0) — a esquerda do \"T\"\n"
        "// Os 4 tiles sao livres em todas as configuracoes: nao sao nome (jogador\n"
        "// 2-7/10-15, oponente 1-7/9-15), nao sao icone de status (oponente 17-19,\n"
        "// jogador simples 26-28, jogador duplas 18-20), nao sao numeros de HP\n"
        "// (jogador simples 31, oponente simples 20-22; nas duplas os numeros vao\n"
        "// para o sprite da barra) e nao ficam sob a barra de HP (jogador x>=32,\n"
        "// oponente x>=24). O tile 25 do oponente simples tem a ponta inferior 2 px\n"
        "// abaixo da borda inferior da placa (4 px sobre o fundo); o tile 16 do\n"
        "// oponente duplas tem 1 px da estrela sobre a reentrancia da borda\n"
        "// esquerda (irrelevante). Nas duplas o tile 25 e quase todo fora da\n"
        "// placa, por isso o oponente usa o tile 16 e o jogador o tile 17 nas duplas.\n"
        "// O tile 0 volta ao original em toda atualizacao (a estrela nao mora mais\n"
        "// la): canto L2 no simples (jogador e oponente), canto antigo nas duplas\n"
        "// do oponente, vazio nas duplas do jogador. ATENCAO: a placa L2 (1.7)\n"
        "// moveu o canto do jogador para o tile 0 (na 1.6.5 o tile 0 era vazio e o\n"
        "// canto era o tile 1); sem este restore, o codigo antigo apagava o canto\n"
        "// do jogador simples a cada nick. As placas de duplas nao foram\n"
        "// redesenhadas pela L2 e mantem o canto antigo.\n"
        "// Cor: indice 9 da paleta OBJ da healthbox (gBattleInterface_BallStatusBarPal\n"
        "// = (255, 230, 0), medido em graphics/battle_interface/ball_status_bar.png\n"
        "// e conferido pelo preflight dos PNGs).\n"
        "// static const: vai para .rodata, nao para .data (padrao da #72).\n"
        "// Os tiles sao u32[8] (nao u8[32]): CpuCopy32 exige fonte alinhada a 4\n"
        "// (_Static_assert em include/gba/macro.h:32) e um array u8 tem _Alignof 1.\n"
        "static const u32 sEduShinyStarTile[8] =\n"
        "{\n"
        "    0x00000000,\n"
        "    0x00099000,\n"
        "    0x00099000,\n"
        "    0x00999900,\n"
        "    0x99999999,\n"
        "    0x00999900,\n"
        "    0x00099000,\n"
        "    0x00099000,\n"
        "};\n"
        "\n"
        "// Canto antigo da placa (1.6.5, 34 px): tile 0 do oponente nas placas\n"
        "// de duplas, que a L2 nao redesenhou. Continua sendo o canto certo ali.\n"
        "static const u32 sEduHealthboxCornerTile[8] =\n"
        "{\n"
        + c_u32s(TILES["corner_doubles_opp"]) + "\n"
        "};\n"
        "\n"
        "// Canto L2 da placa (1.7, 27 px): tile 0 das placas de simples, jogador\n"
        "// e oponente. A L2 moveu o canto do jogador para o tile 0.\n"
        "static const u32 sEduHealthboxCornerTileSingles[8] =\n"
        "{\n"
        + c_u32s(TILES["corner_singles"]) + "\n"
        "};\n"
        "\n"
        "// Tiles originais sob a estrela (medidos nos PNGs, conferidos pelo\n"
        "// preflight): a mescla preserva o desenho da placa onde a estrela e\n"
        "// transparente, e o nao-shiny reescreve o tile original.\n"
        "static const u32 sEduShinyStarOrigPlayerSingles25[8] =\n"
        "{\n"
        + c_u32s(TILES["orig_player_singles_25"]) + "\n"
        "};\n"
        "\n"
        "static const u32 sEduShinyStarOrigPlayerDoubles17[8] =\n"
        "{\n"
        + c_u32s(TILES["orig_player_doubles_17"]) + "\n"
        "};\n"
        "\n"
        "static const u32 sEduShinyStarOrigOppSingles25[8] =\n"
        "{\n"
        + c_u32s(TILES["orig_opp_singles_25"]) + "\n"
        "};\n"
        "\n"
        "static const u32 sEduShinyStarOrigOppDoubles16[8] =\n"
        "{\n"
        + c_u32s(TILES["orig_opp_doubles_16"]) + "\n"
        "};\n"
        "\n"
        "// Mescla a estrela dourada por cima do tile original da placa: onde a\n"
        "// estrela tem pixel, vence o dourado (9); onde e transparente (0), fica o\n"
        "// tile original. Preserva o desenho da placa (borda, preenchimento). O\n"
        "// destino e u32 (alinhado a 4, como CpuCopy32 exige); a mescla escreve\n"
        "// byte a byte.\n"
        "static void EduBuildShinyStarTile(u32 *dest, const u32 *origTile)\n"
        "{\n"
        "    s32 i;\n"
        "    u8 *destBytes = (u8 *)dest;\n"
        "    const u8 *starBytes = (const u8 *)sEduShinyStarTile;\n"
        "    const u8 *origBytes = (const u8 *)origTile;\n"
        "\n"
        "    for (i = 0; i < 32; i++)\n"
        "    {\n"
        "        u8 starByte = starBytes[i];\n"
        "        u8 origByte = origBytes[i];\n"
        "        u8 out = 0;\n"
        "\n"
        "        if ((starByte & 0x0F) != 0)\n"
        "            out |= (starByte & 0x0F);\n"
        "        else\n"
        "            out |= (origByte & 0x0F);\n"
        "        if ((starByte & 0xF0) != 0)\n"
        "            out |= (starByte & 0xF0);\n"
        "        else\n"
        "            out |= (origByte & 0xF0);\n"
        "        destBytes[i] = out;\n"
        "    }\n"
        "}"
    )
    return "\n".join(parts)


NEW_HOOK = """    // EDU_SHINY_STAR_MOVE_INSIDE_17: estrela dourada DENTRO da placa,
    // embaixo do nome, antes do HP (decisao do Eduardo, 2026-12-09).
    // O tile depende do lado e de simples/duplas (ver comentario acima das
    // constantes). O tile 0 e restaurado em toda atualizacao, porque a
    // estrela nao mora mais la. O mon nao-shiny reescreve o tile original,
    // entao a estrela some na troca.
    if (GetBattlerSide(gSprites[healthboxSpriteId].data[6]) == B_SIDE_PLAYER)
    {
        const u32 *origTile;
        u32 targetTile;
        u32 starTile[8];

        if (!IsDoubleBattle())
        {
            targetTile = 25;
            origTile = sEduShinyStarOrigPlayerSingles25;
            CpuCopy32(sEduHealthboxCornerTileSingles, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        }
        else
        {
            targetTile = 17;
            origTile = sEduShinyStarOrigPlayerDoubles17;
            CpuFill32(0, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        }
        if (IsMonShiny(mon))
        {
            EduBuildShinyStarTile(starTile, origTile);
            CpuCopy32(starTile, (void *)(OBJ_VRAM0 + spriteTileNum + targetTile * TILE_SIZE_4BPP), 32);
        }
        else
        {
            CpuCopy32(origTile, (void *)(OBJ_VRAM0 + spriteTileNum + targetTile * TILE_SIZE_4BPP), 32);
        }
    }
    else
    {
        const u32 *origTile;
        u32 targetTile;
        u32 starTile[8];

        if (!IsDoubleBattle())
        {
            targetTile = 25;
            origTile = sEduShinyStarOrigOppSingles25;
            CpuCopy32(sEduHealthboxCornerTileSingles, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        }
        else
        {
            targetTile = 16;
            origTile = sEduShinyStarOrigOppDoubles16;
            CpuCopy32(sEduHealthboxCornerTile, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        }
        if (IsMonShiny(mon))
        {
            EduBuildShinyStarTile(starTile, origTile);
            CpuCopy32(starTile, (void *)(OBJ_VRAM0 + spriteTileNum + targetTile * TILE_SIZE_4BPP), 32);
        }
        else
        {
            CpuCopy32(origTile, (void *)(OBJ_VRAM0 + spriteTileNum + targetTile * TILE_SIZE_4BPP), 32);
        }
    }"""


def build_report(changes: list[str]) -> str:
    lines = [
        "Pokemon Emerald: Generations - Estrela shiny DENTRO da placa (1.7)",
        "",
        "Decisao do Eduardo (2026-12-09): a estrela dourada sai de fora da",
        "placa e vai para dentro, no espaco vazio embaixo do nome, antes do",
        "HP. Vale so para o PROXIMO build (1.7); o BPS 1.6.5 em teste nao muda.",
        "",
        "Coordenadas novas (tile do sprite esquerdo; tela = canto do sprite + tile):",
        "  jogador simples: tile 25 (linha 3, col 1) — tela x 134..141, y 80..87",
        "  jogador duplas:  tile 17 (linha 2, col 1) — tela x 135..142, y 76..83 (esq.)",
        "  oponente simples: tile 25 (linha 3, col 1) — tela x 20..27, y 38..45",
        "  oponente duplas:  tile 16 (linha 2, col 0) — tela x 12..19, y 19..26 (esq.)",
        "",
        "Mudancas aplicadas:",
    ]
    for change in changes:
        lines.append(f"- {change}")
    lines.append("")
    lines.append(
        "Ressalva: o tile 25 do oponente simples tem a ponta inferior 2 px "
        "abaixo da borda inferior da placa (4 px sobre o fundo); o tile 16 "
        "do oponente duplas tem 1 px da estrela sobre a reentrancia da "
        "borda esquerda (irrelevante). Jogador simples e duplas: 24/24 px "
        "dentro da placa.")
    return "\n".join(lines) + "\n"


def patch_star_move(root: Path, dry_run: bool) -> str:
    battle = read_text(root, BATTLE_PATH)

    if NEW_MARKER in battle:
        return ("SKIPPED: marker already present, star already moved inside "
                "the plate; no changes made.")
    if battle.count(MARKER) != 2:
        raise SystemExit(
            f"{BATTLE_PATH}: marcador {MARKER} esperado 2x (estrela 1.6.5 "
            f"aplicada), encontrado {battle.count(MARKER)}x. Rodar a cadeia "
            f"1.7 com a inclusao da 1.6.5 primeiro.")
    if "EduBuildShinyStarCornerTile" not in battle:
        raise SystemExit(
            f"{BATTLE_PATH}: EduBuildShinyStarCornerTile nao encontrado "
            f"(a estrela 1.6.5 nao esta aplicada como esperado).")
    if "static void UpdateNickInHealthbox(u8 healthboxSpriteId, struct Pokemon *mon)" not in battle:
        raise SystemExit(
            f"{BATTLE_PATH}: UpdateNickInHealthbox nao encontrado.")

    # Preflight: os PNGs das placas e a paleta sao os medidos (L2).
    check_plate_pngs(root)

    changes: list[str] = []

    new_block_1 = build_new_block_1()
    battle = replace_exact(battle, OLD_BLOCK_1, new_block_1, 1,
                           "star data before UpdateNickInHealthbox")
    changes.append(
        "src/battle_interface.c: comentario atualizado (posicao por placa); "
        "sEduHealthboxCornerTileSingles (canto L2, 27 px) e os 4 tiles "
        "originais sob a estrela (jogador simples 25, jogador duplas 17, "
        "oponente simples 25, oponente duplas 16); EduBuildShinyStarCornerTile "
        "generalizado para EduBuildShinyStarTile(dest, origTile).")

    battle = replace_exact(battle, OLD_HOOK, NEW_HOOK, 1,
                           "shiny star write in UpdateNickInHealthbox")
    changes.append(
        "src/battle_interface.c: UpdateNickInHealthbox escreve a estrela "
        "mesclada no tile da placa (25/17/16 por lado e simples/duplas) "
        "quando IsMonShiny(mon), reescreve o tile original quando nao e "
        "shiny, e restaura o tile 0 (canto L2 no simples, canto antigo nas "
        "duplas do oponente, vazio nas duplas do jogador) em toda atualizacao.")

    if battle.count(NEW_MARKER) < 2:
        raise SystemExit(
            f"{BATTLE_PATH}: marker {NEW_MARKER} missing after patch -- the "
            f"patch is incomplete, refusing to write.")

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(root, BATTLE_PATH, battle)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8",
                                         newline="\n")
    print(f"Applied shiny star move (inside plate, 1.7) to {BATTLE_PATH}.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Move the gold shiny star inside the battle healthbox "
                    "plate (under the name, before HP), 1.7.")
    parser.add_argument("--repo", default=".",
                        help="Repository root (default: current directory).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    result = patch_star_move(root, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        build_dir = root / "build"
        build_dir.mkdir(parents=True, exist_ok=True)
        report_path = build_dir / REPORT_NAME
        if not report_path.exists():
            report_path.write_text(
                "Pokemon Emerald: Generations - Estrela shiny DENTRO da placa (1.7)\n"
                "SKIPPED: marker already present, star already moved inside "
                "the plate; no changes made.\n",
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
