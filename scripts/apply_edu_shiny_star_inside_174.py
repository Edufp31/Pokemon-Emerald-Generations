#!/usr/bin/env python3
"""Move a estrela shiny do jogador para DENTRO da placa (1.7.4, corrige 1.7.3).

Bug achado pelo Eduardo testando a 1.7.3 no mGBA (2026-12-10 21:50 BRT,
captura image-a3f20c80.png, Torchic shiny): "a estrela fora". A estrela
ficava a esquerda da placa do jogador, encostada na borda, lendo-se como
fora dela. Decisao do Eduardo (2026-12-10 16:25 BRT): estrelinha EMBAIXO
DO NOME, AO LADO DO HP, DO LADO ESQUERDO, DENTRO DA PLACA.

Causa medida (ver VERIFICACAO-ESTRELA-174.md): o fix da 1.7.3
(apply_edu_shiny_star_inside_173.py) moveu a estrela para o TILE 17, mas
o tile 17 e o tile da BORDA esquerda da placa (col 0 transparente, col 1
borda escura, cols 2-3 sombreamento, cols 4-7 creme). A estrela de 8 px
ocupa o tile inteiro, entao o braco horizontal cruza a borda e a estrela
fica centrada NA borda, nao dentro. Na captura, a estrela mede x 134..141
GBA e a borda da placa esta em x ~= 135-136. O fix 173 APLICOU (a estrela
saiu do tile 0, x 126..133); o problema e a escolha do tile, nao a
aplicacao. A verificacao do 173 errou ao afirmar "1 px fora, nao
bloqueante": tratou a borda da placa como se fosse a borda do tile
(x=134) e errou o canto do sprite ((126,56) em vez de (126,72) --
subtraiu 32 em vez de 16 na altura), deslocando as coordenadas Y citadas.

Nova posicao (so src/battle_interface.c, ramo do JOGADOR em
UpdateNickInHealthbox):
  * SIMPLES: estrela cheia de 8 px (24 px dourados) no TILE 18, creme
    puro, totalmente dentro da placa. Tela GBA: x 142..149, y 88..95
    (centro (158,88) -> canto (126,72); tile 18 = lin 2, col 2). A borda
    da placa esta em x ~= 135-136, entao a estrela fica 6-7 px para
    dentro. Abaixo do nome (linhas 0-1), ao lado da barra de HP (comeca
    na col 4), lado esquerdo. O tile 18 e livre em simples: o nome ocupa
    os tiles 2-7 e 10-15; o icone de status, 26-28; o texto de HP, o tile
    31; o Lv vai para o sprite direito; a barra de HP e sprite separado
    a partir da col 4. Nada escreve no tile 18.
  * DUPLAS: tile 18 NAO pode ser usado -- o icone de status e escrito
    nos tiles 18-20 em toda atualizacao (UpdateStatusIconInHealthbox,
    tileNumAdder 0x12), o que apagaria a estrela ou seria apagado por
    ela. Nas duplas a estrela vai para o TILE 17 com um glifo REDUZIDO
    de 6 px (22 px dourados) nas cols 2..7, totalmente dentro: tela GBA
    x 137..142, y 76..83 (centro (159,76) -> canto (127,60)). Nas duplas
    a borda ocupa as cols 0-1 do tile 17 (a borda desce em diagonal), e
    o interior comeca na col 2.
  * O tile 17 volta ao original em toda atualizacao (limpa qualquer
    estrela residual do 173); o tile 0 volta a vazio; o nao-shiny
    restaura o tile 18 (simples, creme) / tile 17 (duplas).
  * Oponente NAO mexe: a estrela dele ja esta dentro da placa (canto,
    tile 0, mesclada) e o tile 17 la e o lugar do icone de status
    (tiles 17-19). O ramo do oponente fica byte-identico.

Base exigida (fail-high): estrela v165 aplicada (marcador
EDU_SHINY_STAR_V165 2x) + fix 173 aplicado (marcador
EDU_SHINY_STAR_INSIDE_173 2x) sobre as placas ORIGINAIS (tile 0 do
jogador vazio, tile 17 igual as constantes, tile 18 creme puro, dourado
indice 9 = (255, 230, 0)). Recusa: pin pristino sem v165/173, placas L2
da 1.7 (tile 17 ou 18 diferentes), estrela ja movida (marcador 174).

Nada de arte nova, nada de save, nada na Party. Idempotente.
"""

import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

MARKER = "EDU_SHINY_STAR_INSIDE_174"
V173_MARKER = "EDU_SHINY_STAR_INSIDE_173"
V165_MARKER = "EDU_SHINY_STAR_V165"
GOLD_RGB = (255, 230, 0)

# Tile 17 original do jogador, medido nos PNGs pristinos do pin ff218fc
# (graphics/battle_interface/healthbox_*_player.png), em bytes 4bpp do GBA
# (byte = (px_dir << 4) | px_esq; 32 bytes por tile, 8 linhas x 4 bytes).
# Simples: linhas 06732222 x8. Duplas: 06732222 / 56732222 / 66732222 x5 /
# 66742222. Conferido pelo preflight; o script gera os u32 do C a partir
# destes bytes (c_u32s), sem transcricao manual.
ORIG_PLAYER_SINGLES_17 = bytes([0x60, 0x37, 0x22, 0x22] * 8)
ORIG_PLAYER_DOUBLES_17 = bytes([
    0x60, 0x37, 0x22, 0x22,
    0x65, 0x37, 0x22, 0x22,
    0x66, 0x37, 0x22, 0x22,
    0x66, 0x37, 0x22, 0x22,
    0x66, 0x37, 0x22, 0x22,
    0x66, 0x37, 0x22, 0x22,
    0x66, 0x37, 0x22, 0x22,
    0x66, 0x47, 0x22, 0x22,
])
# Tile 18 original do jogador em simples: creme puro (22222222 x8). Nas
# duplas o tile 18 tambem e creme no PNG, mas o icone de status o
# reescreve em runtime -- por isso o script nunca toca no tile 18 em
# duplas. O preflight confere o creme nos dois PNGs.
ORIG_PLAYER_SINGLES_18 = bytes([0x22, 0x22, 0x22, 0x22] * 8)

# Estrela reduzida de 6 px para as duplas (22 px dourados), desenhada nas
# cols 2..7 do tile (a col 0-1 e a borda da placa nas duplas). Glifo:
#   ......   ..99..   ..99..   .9999.   999999   .9999.   ..99..   ..99..
# Os bytes do tile sao gerados a partir das linhas (glyph_tile_bytes),
# sem transcricao manual.
SMALL_STAR_ROWS = [
    "......",
    "..99..",
    "..99..",
    ".9999.",
    "999999",
    ".9999.",
    "..99..",
    "..99..",
]
SMALL_STAR_X_OFFSET = 2


def glyph_tile_bytes(rows, x_offset):
    """Glifo de `len(rows[0])` cols, colocado a partir da coluna x_offset
    de um tile 8x8; resto transparente (0). '9' = dourado."""
    out = bytearray()
    for row in rows:
        px = [0] * 8
        for i, ch in enumerate(row):
            px[x_offset + i] = 9 if ch == "9" else 0
        for x in range(0, 8, 2):
            out.append((px[x + 1] << 4) | px[x])
    return bytes(out)


SMALL_STAR_BYTES = glyph_tile_bytes(SMALL_STAR_ROWS, SMALL_STAR_X_OFFSET)

# Estrela pura da v165 (sEduShinyStarTile, 24 px dourados), em bytes.
# O preflight confere que o array na arvore e exatamente este; se a estrela
# mudar um dia, este script falha em vez de mesclar a estrela errada.
EXPECTED_STAR_BYTES = bytes([
    0x00, 0x00, 0x00, 0x00,
    0x00, 0x90, 0x09, 0x00,
    0x00, 0x90, 0x09, 0x00,
    0x00, 0x99, 0x99, 0x00,
    0x99, 0x99, 0x99, 0x99,
    0x00, 0x99, 0x99, 0x00,
    0x00, 0x90, 0x09, 0x00,
    0x00, 0x90, 0x09, 0x00,
])

BATTLE_FILE = "src/battle_interface.c"


def fail(msg):
    raise SystemExit(f"FAIL: {msg}")


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        fail(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int,
                  label: str) -> str:
    found = content.count(old)
    if found != expected:
        fail(f"Patch safety check failed for {label}: expected {expected} "
             f"occurrence(s), found {found}")
    return content.replace(old, new)


def c_u32s(data: bytes) -> str:
    """32 bytes como 8 literais u32 little-endian (mesmos bytes na memoria).
    Os tiles da batalha sao u32 (nao u8): CpuCopy32 exige fonte com
    alinhamento >= 4 e um array u8 tem _Alignof 1."""
    lines = []
    for i in range(0, 32, 4):
        value = int.from_bytes(data[i:i + 4], "little")
        lines.append(f"    0x{value:08X},")
    return "\n".join(lines)


# --- PNG 4bpp indexado, Python puro (sem PIL) ------------------------------
# Copiado do script da v165 (mesmo decodificador): IHDR/PLTE/IDAT, filtros
# 0-4, sem entrelacamento. Testado byte a byte contra o PIL nos PNGs.

def read_png_indexed(path: Path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail(f"Not a PNG file: {path}")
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
        fail(f"{path}: unsupported PNG (colortype {colortype}, bitdepth "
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
            fail(f"{path}: bad PNG filter {filt} on row {y}")
        for x in range(width):
            byte = line[x // 2]
            pixels[y * width + x] = (byte >> 4) if x % 2 == 0 else (byte & 0xF)
        prev = line
    return width, height, pixels, palette


def png_tile_bytes(width: int, pixels: bytearray, tile_index: int) -> bytes:
    """Tile 8x8 por indice (8 tiles por linha), na ordem 4bpp do GBA."""
    tx, ty = tile_index % 8, tile_index // 8
    out = bytearray()
    for y in range(ty * 8, ty * 8 + 8):
        for x in range(tx * 8, tx * 8 + 8, 2):
            out.append((pixels[y * width + x + 1] << 4) | pixels[y * width + x])
    return bytes(out)


def check_plate_pngs(root: Path) -> None:
    """Preflight: placas do jogador sao as ORIGINAIS (tile 0 vazio, tile 17
    igual as constantes, tile 18 creme puro) e o indice 9 da paleta e o
    dourado."""
    gfx = root / "graphics" / "battle_interface"
    for name, orig17 in (
        ("healthbox_singles_player", ORIG_PLAYER_SINGLES_17),
        ("healthbox_doubles_player", ORIG_PLAYER_DOUBLES_17),
    ):
        path = gfx / f"{name}.png"
        if not path.is_file():
            fail(f"Required plate art not found: {path}")
        width, _height, pixels, _palette = read_png_indexed(path)
        if width != 64:
            fail(f"{path}: largura {width}, esperada 64 (8 tiles por linha)")
        blank = png_tile_bytes(width, pixels, 0)
        if blank != bytes(32):
            fail(f"{path}: tile 0 do jogador nao esta vazio. A base nao e "
                 f"a placa original da 1.7.2 -- revisar o desenho.")
        got17 = png_tile_bytes(width, pixels, 17)
        if got17 != orig17:
            fail(f"{path}: tile 17 mudou. O tile embutido em "
                 f"sEduShinyStarOrigPlayer*17 nao vale mais para esta placa "
                 f"-- medir de novo e atualizar o script, nao aplicar com "
                 f"o tile desatualizado.")
        got18 = png_tile_bytes(width, pixels, 18)
        if got18 != ORIG_PLAYER_SINGLES_18:
            fail(f"{path}: tile 18 nao e creme puro. A estrela de simples "
                 f"precisa do tile 18 livre (creme) -- revisar o desenho.")
    pal_path = gfx / "ball_status_bar.png"
    if not pal_path.is_file():
        fail(f"Required palette art not found: {pal_path}")
    _w, _h, _px, palette = read_png_indexed(pal_path)
    if palette is None or len(palette) < 30:
        fail(f"{pal_path}: sem PLTE com ao menos 10 cores")
    gold = tuple(palette[9 * 3:9 * 3 + 3])
    if gold != GOLD_RGB:
        fail(f"{pal_path}: indice 9 da paleta e {gold}, esperado {GOLD_RGB} "
             f"(dourado). A estrela da batalha usaria a cor errada.")


def parse_u32_array(content: str, name: str) -> bytes:
    """Le um `static const u32 <name>[8] = { ... };` e devolve os 32 bytes."""
    m = re.search(re.escape(name) + r"\[8\]\s*=\s*\{([^}]*)\};",
                  content, re.S)
    if not m:
        fail(f"Array {name} nao encontrado em {BATTLE_FILE}")
    values = re.findall(r"0x([0-9A-Fa-f]{8})", m.group(1))
    if len(values) != 8:
        fail(f"Array {name} tem {len(values)} valores, esperados 8")
    out = bytearray()
    for v in values:
        out += int(v, 16).to_bytes(4, "little")
    return bytes(out)


# --- Blocos de codigo novos -------------------------------------------------

NEW_DATA = """// EDU_SHINY_STAR_INSIDE_174: estrela DENTRO da placa do JOGADOR.
// Corrige o 173: o tile 17 e o tile da BORDA esquerda da placa, e a
// estrela de 8 px ficava centrada na borda, lendo-se como fora dela
// (captura image-a3f20c80.png). Nova posicao:
//  * SIMPLES: estrela cheia (sEduShinyStarTile, 24 px) no TILE 18, creme
//    puro, 6-7 px para dentro da borda (tela x 142..149, y 88..95).
//  * DUPLAS: estrela reduzida de 6 px (sEduShinyStarTileSmall, 22 px) no
//    TILE 17, cols 2..7 (tela x 137..142, y 76..83) -- o tile 18 nao pode
//    ser usado nas duplas porque o icone de status ocupa os tiles 18-20
//    (UpdateStatusIconInHealthbox, tileNumAdder 0x12) em toda atualizacao.
// A estrela e MESCLADA por cima do tile original em runtime (mesmo padrao
// byte a byte de EduBuildShinyStarCornerTile da v165): onde a estrela tem
// pixel vence o dourado (9); onde e transparente (0) fica o original.
// O tile 17 volta ao original em toda atualizacao (limpa a estrela do
// 173); o tile 0 volta a vazio; o nao-shiny restaura o tile 18 (simples)
// ou o 17 (duplas). O ramo do oponente nao muda.
static const u32 sEduShinyStarOrigPlayerSingles17[8] =
{
__SINGLES17__
};

static const u32 sEduShinyStarOrigPlayerDoubles17[8] =
{
__DOUBLES17__
};

static const u32 sEduShinyStarOrigPlayerSingles18[8] =
{
__SINGLES18__
};

// Estrela reduzida de 6 px para as duplas (22 px dourados, cols 2..7 do
// tile). Gerada pelo script a partir do glifo, sem transcricao manual.
static const u32 sEduShinyStarTileSmall[8] =
{
__SMALL__
};

// Mescla uma estrela dourada por cima de um tile original qualquer: onde
// a estrela tem pixel, vence o dourado (9); onde e transparente (0),
// fica o tile original.
static void EduBuildShinyStarTile(u32 *dest, const u32 *origTile,
                                  const u32 *starTile)
{
    s32 i;
    u8 *destBytes = (u8 *)dest;
    const u8 *starBytes = (const u8 *)starTile;
    const u8 *origBytes = (const u8 *)origTile;

    for (i = 0; i < 32; i++)
    {
        u8 starByte = starBytes[i];
        u8 origByte = origBytes[i];
        u8 out = 0;

        if ((starByte & 0x0F) != 0)
            out |= (starByte & 0x0F);
        else
            out |= (origByte & 0x0F);
        if ((starByte & 0xF0) != 0)
            out |= (starByte & 0xF0);
        else
            out |= (origByte & 0xF0);
        destBytes[i] = out;
    }
}

""".replace("__SINGLES17__", c_u32s(ORIG_PLAYER_SINGLES_17)
          ).replace("__DOUBLES17__", c_u32s(ORIG_PLAYER_DOUBLES_17)
          ).replace("__SINGLES18__", c_u32s(ORIG_PLAYER_SINGLES_18)
          ).replace("__SMALL__", c_u32s(SMALL_STAR_BYTES))

FUNC_ANCHOR = ("static void UpdateNickInHealthbox(u8 healthboxSpriteId, "
               "struct Pokemon *mon)\n{\n")

# Ramo do jogador do 173 (a ser substituido). Copiado verbatim do script
# apply_edu_shiny_star_inside_173.py.
OLD_PLAYER_BRANCH = """    if (GetBattlerSide(gSprites[healthboxSpriteId].data[6]) == B_SIDE_PLAYER)
    {
        // EDU_SHINY_STAR_INSIDE_173: estrela dentro da placa (tile 17),
        // mesclada com o tile original (simples ou duplas). O tile 0 volta
        // a vazio em toda atualizacao (o tile 0 da placa original e vazio);
        // o nao-shiny restaura o tile 17 original, nunca zera: zerar o
        // tile 17 furaria a placa.
        const u32 *origTile;
        u32 starTile[8];

        if (!IsDoubleBattle())
            origTile = sEduShinyStarOrigPlayerSingles17;
        else
            origTile = sEduShinyStarOrigPlayerDoubles17;
        CpuFill32(0, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        if (IsMonShiny(mon))
        {
            EduBuildShinyStarTile(starTile, origTile);
            CpuCopy32(starTile, (void *)(OBJ_VRAM0 + spriteTileNum + 17 * TILE_SIZE_4BPP), 32);
        }
        else
        {
            CpuCopy32(origTile, (void *)(OBJ_VRAM0 + spriteTileNum + 17 * TILE_SIZE_4BPP), 32);
        }
    }
"""

NEW_PLAYER_BRANCH = """    if (GetBattlerSide(gSprites[healthboxSpriteId].data[6]) == B_SIDE_PLAYER)
    {
        // EDU_SHINY_STAR_INSIDE_174: estrela DENTRO da placa. Simples:
        // estrela cheia no tile 18 (creme puro, 6-7 px para dentro da
        // borda). Duplas: estrela de 6 px no tile 17 (cols 2..7), porque
        // o icone de status ocupa os tiles 18-20 nas duplas. O tile 17
        // volta ao original em toda atualizacao (limpa a estrela do 173)
        // e o tile 0 volta a vazio; o nao-shiny restaura o tile 18
        // (simples) ou o 17 (duplas), nunca zera.
        const u32 *origTile17;
        u32 starTile[8];

        if (!IsDoubleBattle())
            origTile17 = sEduShinyStarOrigPlayerSingles17;
        else
            origTile17 = sEduShinyStarOrigPlayerDoubles17;
        CpuFill32(0, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        CpuCopy32(origTile17, (void *)(OBJ_VRAM0 + spriteTileNum + 17 * TILE_SIZE_4BPP), 32);
        if (!IsDoubleBattle())
        {
            if (IsMonShiny(mon))
            {
                EduBuildShinyStarTile(starTile, sEduShinyStarOrigPlayerSingles18, sEduShinyStarTile);
                CpuCopy32(starTile, (void *)(OBJ_VRAM0 + spriteTileNum + 18 * TILE_SIZE_4BPP), 32);
            }
            else
            {
                CpuCopy32(sEduShinyStarOrigPlayerSingles18, (void *)(OBJ_VRAM0 + spriteTileNum + 18 * TILE_SIZE_4BPP), 32);
            }
        }
        else if (IsMonShiny(mon))
        {
            EduBuildShinyStarTile(starTile, origTile17, sEduShinyStarTileSmall);
            CpuCopy32(starTile, (void *)(OBJ_VRAM0 + spriteTileNum + 17 * TILE_SIZE_4BPP), 32);
        }
    }
"""

# Ramo do oponente (v165): so conferido, nunca tocado. Se ele mudar, a base
# nao e a 1.7.2 esperada e o script falha em vez de aplicar pela metade.
OPPONENT_BRANCH = """    else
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
"""

# Inicio do bloco de dados do 173 (a ser substituido pelo bloco do 174).
OLD_DATA_START = "// EDU_SHINY_STAR_INSIDE_173:"


def preflight(root: Path, content: str) -> None:
    if content.count(V165_MARKER) != 2:
        fail(f"Marcador {V165_MARKER} aparece "
             f"{content.count(V165_MARKER)}x, esperado 2x: a estrela v165 "
             f"nao esta aplicada nesta arvore.")
    if content.count(V173_MARKER) != 2:
        fail(f"Marcador {V173_MARKER} aparece "
             f"{content.count(V173_MARKER)}x, esperado 2x: o fix 173 nao "
             f"esta aplicado nesta arvore. Este script corrige o 173.")
    if "sEduShinyStarTile" not in content:
        fail("sEduShinyStarTile ausente: a estrela v165 nao esta aplicada.")
    if "EduBuildShinyStarCornerTile" not in content:
        fail("EduBuildShinyStarCornerTile ausente: base v165 incompleta.")
    star = parse_u32_array(content, "static const u32 sEduShinyStarTile")
    if star != EXPECTED_STAR_BYTES:
        fail("sEduShinyStarTile mudou: a estrela na arvore nao e a de 24 px "
             "da v165. Revisar o desenho antes de aplicar.")
    if content.count(FUNC_ANCHOR) != 1:
        fail(f"Ancora UpdateNickInHealthbox: esperado 1x, achado "
             f"{content.count(FUNC_ANCHOR)}x.")
    if content.count(OLD_PLAYER_BRANCH) != 1:
        fail(f"Ramo do jogador (173): esperado 1x, achado "
             f"{content.count(OLD_PLAYER_BRANCH)}x.")
    if content.count(OPPONENT_BRANCH) != 1:
        fail(f"Ramo do oponente (v165): esperado 1x, achado "
             f"{content.count(OPPONENT_BRANCH)}x. Base fora do esperado.")
    # O bloco de dados do 173 precisa ser exatamente o esperado: as duas
    # constantes 17 com os bytes medidos e a funcao de merge de 2 params.
    start = content.find(OLD_DATA_START)
    anchor = content.find(FUNC_ANCHOR)
    if start < 0 or anchor < 0 or start > anchor:
        fail("Bloco de dados do 173 nao encontrado antes de "
             "UpdateNickInHealthbox.")
    block = content[start:anchor]
    if "sEduShinyStarOrigPlayerSingles17" not in block:
        fail("Bloco de dados do 173 sem a constante de simples.")
    if "sEduShinyStarOrigPlayerDoubles17" not in block:
        fail("Bloco de dados do 173 sem a constante de duplas.")
    if ("static void EduBuildShinyStarTile(u32 *dest, "
            "const u32 *origTile)") not in block:
        fail("Bloco de dados do 173 sem a funcao de merge de 2 params.")
    if "sEduShinyStarOrigPlayerSingles18" in block:
        fail("Bloco de dados ja tem a constante do tile 18: o fix 174 ja "
             "foi aplicado (ou a base e outra).")
    if "sEduShinyStarTileSmall" in block:
        fail("Bloco de dados ja tem a estrela pequena: o fix 174 ja foi "
             "aplicado.")
    s17 = parse_u32_array(block, "static const u32 sEduShinyStarOrigPlayerSingles17")
    if s17 != ORIG_PLAYER_SINGLES_17:
        fail("Constante do tile 17 (simples) no C nao bate com o PNG "
             "pristino. Revisar antes de aplicar.")
    d17 = parse_u32_array(block, "static const u32 sEduShinyStarOrigPlayerDoubles17")
    if d17 != ORIG_PLAYER_DOUBLES_17:
        fail("Constante do tile 17 (duplas) no C nao bate com o PNG "
             "pristino. Revisar antes de aplicar.")
    check_plate_pngs(root)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Move a estrela shiny do jogador para dentro da placa "
                    "(tile 18 em simples, tile 17 com estrela de 6 px em "
                    "duplas). Corrige o fix 173.")
    parser.add_argument("--repo", default=".",
                        help="Raiz da arvore do jogo (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="So confere, nao escreve nada")
    args = parser.parse_args()
    root = Path(args.repo)

    content = read_text(root, BATTLE_FILE)

    if MARKER in content:
        print("SKIPPED: marker already present, shiny star already inside "
              "the plate (174); no changes made.")
        return 0

    preflight(root, content)

    # 1) Substituir o bloco de dados do 173 pelo bloco do 174.
    start = content.find(OLD_DATA_START)
    anchor = content.find(FUNC_ANCHOR)
    new_content = content[:start] + NEW_DATA + content[anchor:]
    # 2) Substituir o ramo do jogador do 173 pelo ramo do 174.
    new_content = replace_exact(new_content, OLD_PLAYER_BRANCH,
                                NEW_PLAYER_BRANCH, 1, "ramo do jogador")

    # Pos-condicoes: oponente byte-identico, v165 intacta, 173 sumiu.
    if new_content.count(OPPONENT_BRANCH) != 1:
        fail("Pos-condicao: ramo do oponente mudou durante a aplicacao.")
    if new_content.count(V165_MARKER) != 2:
        fail("Pos-condicao: marcador v165 mudou durante a aplicacao.")
    if new_content.count(V173_MARKER) != 0:
        fail("Pos-condicao: marcador 173 ainda presente apos a aplicacao.")
    if new_content.count(OLD_PLAYER_BRANCH) != 0:
        fail("Pos-condicao: ramo antigo do jogador (173) ainda presente.")
    if new_content.count(NEW_PLAYER_BRANCH) != 1:
        fail("Pos-condicao: ramo novo do jogador (174) nao aplicado 1x.")
    if new_content.count(MARKER) != 2:
        fail(f"Pos-condicao: marcador {MARKER} aparece "
             f"{new_content.count(MARKER)}x, esperado 2x.")
    if new_content.count("static const u32 sEduShinyStarOrigPlayerSingles18[8]") != 1:
        fail("Pos-condicao: definicao da constante do tile 18 ausente ou "
             "duplicada.")
    if new_content.count("EduBuildShinyStarTile(starTile, sEduShinyStarOrigPlayerSingles18, sEduShinyStarTile);") != 1:
        fail("Pos-condicao: merge da estrela cheia no tile 18 ausente.")
    if new_content.count("CpuCopy32(sEduShinyStarOrigPlayerSingles18, (void *)(OBJ_VRAM0 + spriteTileNum + 18 * TILE_SIZE_4BPP), 32);") != 1:
        fail("Pos-condicao: restore do tile 18 ausente.")
    if new_content.count("static const u32 sEduShinyStarTileSmall[8]") != 1:
        fail("Pos-condicao: definicao da estrela pequena ausente ou "
             "duplicada.")
    if new_content.count("EduBuildShinyStarTile(starTile, origTile17, sEduShinyStarTileSmall);") != 1:
        fail("Pos-condicao: merge da estrela pequena no tile 17 ausente.")

    if args.dry_run:
        print("DRY RUN: preflight OK; aplicaria 2 edicoes em "
              f"{BATTLE_FILE} (bloco de dados do 174 + ramo do jogador). "
              f"Nenhum arquivo foi escrito.")
        return 0

    write_text(root, BATTLE_FILE, new_content)

    report = (
        "Edu shiny star inside the plate, fix (1.7.4)\n"
        "===========================================\n"
        "Corrige o 173: a estrela estava no tile 17 (borda da placa).\n"
        "Simples: estrela cheia (24 px) no tile 18, creme puro, tela\n"
        "x 142..149, y 88..95 -- 6-7 px para dentro da borda.\n"
        "Duplas: estrela de 6 px (22 px) no tile 17, cols 2..7, tela\n"
        "x 137..142, y 76..83 -- o tile 18 e do icone de status.\n"
        "Tile 17: restaurado ao original em toda atualizacao.\n"
        "Tile 0: restaurado a vazio em toda atualizacao.\n"
        "Nao-shiny: restaura o tile 18 (simples) / 17 (duplas).\n"
        "Ramo do oponente: byte-identico (nao mexido).\n"
        "Estrela: dourado indice 9 = (255, 230, 0).\n"
    )
    build_dir = root / "build"
    build_dir.mkdir(exist_ok=True)
    (build_dir / "estrela_dentro_174_report.txt").write_text(
        report, encoding="utf-8", newline="\n")
    print("OK: estrela do jogador movida para dentro da placa "
          f"(tile 18 simples / tile 17 duplas) em {BATTLE_FILE}.")
    print("Report written to build/estrela_dentro_174_report.txt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
