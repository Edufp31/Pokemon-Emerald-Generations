#!/usr/bin/env python3
"""Move a estrela shiny do jogador para DENTRO da placa original (1.7.3).

Pedido do Eduardo (2026-12-10, captura image-9769023b.png): a estrela
dourada do shiny ficava 8 px a esquerda da placa do jogador (tile 0 do
sprite esquerdo e vazio na placa original) e ele quer ela de volta
"embaixo do nome, ao lado do HP, do lado esquerdo, dentro da placa".

O que muda (so src/battle_interface.c, ramo do JOGADOR em
UpdateNickInHealthbox):
  * A estrela sai do tile 0 e vai para o TILE 17 do sprite esquerdo do
    jogador (linha 2, coluna 1: linha da barra de HP, primeiro tile da
    placa). Medido nos PNGs pristinos do pin ff218fc:
      - jogador simples: tile 17 = 06732222 x8 (creme com bordinha
        esquerda); jogador duplas: 06732222 / 56732222 / 66732222 x5 /
        66742222 (a borda desce em diagonal). Por isso ha DUAS constantes
        originais -- o tile 17 de simples e de duplas NAO e o mesmo.
      - tile 17 esta livre nos dois modos: o nome ocupa as linhas 0-1
        (tiles 2-7 e 10-15); o icone de status do jogador fica nos tiles
        26-28 (simples) e 18-20 (duplas); os numeros de HP ficam no tile
        31 (+ sprite direito); a barra de HP e sprite separado, a partir
        da coluna 4. Nada escreve no tile 17.
  * O tile 17 NAO pode receber a estrela por copia direta: ele e creme
    com bordinha esquerda, e a copia apagaria a borda e abriria buraco
    na placa. A estrela e MESCLADA por cima do tile original em runtime
    (EduBuildShinyStarTile, mesmo padrao byte a byte de
    EduBuildShinyStarCornerTile da v165): onde a estrela tem pixel vence
    o dourado (9); onde e transparente (0) fica o tile original.
  * O ramo nao-shiny do jogador RESTAURA o tile 17 original -- hoje ele
    zera o tile 0, o que era seguro porque o tile 0 era vazio; zerar o
    tile 17 furaria a placa. O tile 0 volta a vazio em toda atualizacao.
  * Oponente NAO mexe: a estrela dele ja esta dentro da placa (canto,
    tile 0, mesclada) e o tile 17 la e o lugar do icone de status
    (tiles 17-19). O ramo do oponente fica byte-identico (o verificador
    independente confere).

Geometria na tela (InitBattlerHealthboxCoords, centro do sprite esquerdo):
  * simples: centro (158, 88) -> canto (126, 56); tile 17 -> x 134..141,
    y 72..79.
  * duplas (esquerda): centro (159, 76) -> canto (127, 60); tile 17 ->
    x 135..142, y 76..83.

Ressalva medida (nao bloqueante): a estrela tem 24 px dourados; no
simples, 1 deles (linha 4, coluna 0 -- a ponta esquerda do braco
horizontal) cai sobre um pixel transparente do tile 17, ou seja, 1 px
fica 1 px para fora da borda esquerda da placa, sobre o fundo da
batalha. Nas duplas sao 0 px fora (a borda ocupa a coluna 0). E o mesmo
para qualquer tile da borda esquerda; 1 px dourado colado na placa le-se
como parte da estrela, nao como defeito. O verificador independente
re-mede isso nos PNGs.

Base exigida (fail-high): estrela v165 aplicada (marcador
EDU_SHINY_STAR_V165 2x) sobre as placas ORIGINAIS (tile 0 do jogador
vazio, tile 17 igual as constantes abaixo, dourado indice 9 =
(255, 230, 0)). Recusa: pin pristino sem v165, placas L2 da 1.7
(tile 17 diferente), move-inside antigo aplicado, estrela ja movida.

Nada de arte nova, nada de save, nada na Party. Idempotente.
"""

import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

MARKER = "EDU_SHINY_STAR_INSIDE_173"
V165_MARKER = "EDU_SHINY_STAR_V165"
OLD_MOVE_INSIDE_MARKER = "EDU_SHINY_STAR_MOVE_INSIDE_17"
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
    igual as constantes) e o indice 9 da paleta e o dourado."""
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

NEW_DATA = """// EDU_SHINY_STAR_INSIDE_173: estrela dentro da placa do JOGADOR, tile 17
// do sprite esquerdo (linha da barra de HP, primeiro tile da placa).
// O tile 17 e creme com bordinha esquerda, entao a estrela e MESCLADA por
// cima dele (mesmo padrao byte a byte de EduBuildShinyStarCornerTile),
// nunca copiada direta: copiar direto apagaria a borda e abriria buraco
// na placa. O tile 17 difere entre simples e duplas (a borda desce em
// diagonal nas duplas), por isso ha DUAS constantes originais, conferidas
// pelo preflight nos PNGs pristinos
// (graphics/battle_interface/healthbox_*_player.png). O ramo do oponente
// nao muda: a estrela dele ja esta dentro da placa (canto, tile 0).
static const u32 sEduShinyStarOrigPlayerSingles17[8] =
{
__SINGLES__
};

static const u32 sEduShinyStarOrigPlayerDoubles17[8] =
{
__DOUBLES__
};

// Mescla a estrela dourada (sEduShinyStarTile, da v165) por cima de um tile
// original qualquer: onde a estrela tem pixel, vence o dourado (9); onde e
// transparente (0), fica o tile original. Mesmo padrao de
// EduBuildShinyStarCornerTile, so que o tile original vem por parametro.
static void EduBuildShinyStarTile(u32 *dest, const u32 *origTile)
{
    s32 i;
    u8 *destBytes = (u8 *)dest;
    const u8 *starBytes = (const u8 *)sEduShinyStarTile;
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

""".replace("__SINGLES__", c_u32s(ORIG_PLAYER_SINGLES_17)
          ).replace("__DOUBLES__", c_u32s(ORIG_PLAYER_DOUBLES_17))

FUNC_ANCHOR = ("static void UpdateNickInHealthbox(u8 healthboxSpriteId, "
               "struct Pokemon *mon)\n{\n")

OLD_PLAYER_BRANCH = """    if (GetBattlerSide(gSprites[healthboxSpriteId].data[6]) == B_SIDE_PLAYER)
    {
        if (IsMonShiny(mon))
            CpuCopy32(sEduShinyStarTile, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
        else
            CpuFill32(0, (void *)(OBJ_VRAM0 + spriteTileNum), 32);
    }
"""

NEW_PLAYER_BRANCH = """    if (GetBattlerSide(gSprites[healthboxSpriteId].data[6]) == B_SIDE_PLAYER)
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


def preflight(root: Path, content: str) -> None:
    if content.count(V165_MARKER) != 2:
        fail(f"Marcador {V165_MARKER} aparece "
             f"{content.count(V165_MARKER)}x, esperado 2x: a estrela v165 "
             f"nao esta aplicada nesta arvore.")
    if OLD_MOVE_INSIDE_MARKER in content:
        fail(f"Marcador {OLD_MOVE_INSIDE_MARKER} presente: esta arvore ja "
             f"tem o move-inside antigo (placas L2 da 1.7). Este script so "
             f"aplica sobre as placas originais da 1.7.2.")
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
        fail(f"Ramo do jogador (v165): esperado 1x, achado "
             f"{content.count(OLD_PLAYER_BRANCH)}x.")
    if content.count(OPPONENT_BRANCH) != 1:
        fail(f"Ramo do oponente (v165): esperado 1x, achado "
             f"{content.count(OPPONENT_BRANCH)}x. Base fora do esperado.")
    check_plate_pngs(root)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Move a estrela shiny do jogador para o tile 17 "
                    "(dentro da placa original).")
    parser.add_argument("--repo", default=".",
                        help="Raiz da arvore do jogo (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="So confere, nao escreve nada")
    args = parser.parse_args()
    root = Path(args.repo)

    content = read_text(root, BATTLE_FILE)

    if MARKER in content:
        print("SKIPPED: marker already present, shiny star already inside "
              "the plate; no changes made.")
        return 0

    preflight(root, content)

    new_content = replace_exact(content, FUNC_ANCHOR,
                                NEW_DATA + FUNC_ANCHOR, 1, "dados (tile 17)")
    new_content = replace_exact(new_content, OLD_PLAYER_BRANCH,
                                NEW_PLAYER_BRANCH, 1, "ramo do jogador")

    # Pos-condicoes: oponente byte-identico, v165 intacta, sem resto do velho.
    if new_content.count(OPPONENT_BRANCH) != 1:
        fail("Pos-condicao: ramo do oponente mudou durante a aplicacao.")
    if new_content.count(V165_MARKER) != 2:
        fail("Pos-condicao: marcador v165 mudou durante a aplicacao.")
    if new_content.count(OLD_PLAYER_BRANCH) != 0:
        fail("Pos-condicao: ramo antigo do jogador ainda presente.")
    if new_content.count(NEW_PLAYER_BRANCH) != 1:
        fail("Pos-condicao: ramo novo do jogador nao aplicado 1x.")
    if new_content.count(MARKER) != 2:
        fail(f"Pos-condicao: marcador {MARKER} aparece "
             f"{new_content.count(MARKER)}x, esperado 2x.")

    if args.dry_run:
        print("DRY RUN: preflight OK; aplicaria 2 edicoes em "
              f"{BATTLE_FILE} (dados do tile 17 + ramo do jogador). "
              f"Nenhum arquivo foi escrito.")
        return 0

    write_text(root, BATTLE_FILE, new_content)

    report = (
        "Edu shiny star inside the plate (1.7.3)\n"
        "=======================================\n"
        "Estrela do jogador: tile 0 -> tile 17 do sprite esquerdo, mesclada\n"
        "com o tile original (simples e duplas, constantes distintas).\n"
        "Ramo do oponente: byte-identico (nao mexido).\n"
        "Tile 0: restaurado a vazio em toda atualizacao.\n"
        "Nao-shiny: restaura o tile 17 original (nunca zera).\n"
        "Estrela: 24 px dourados (indice 9 = 255,230,0).\n"
        "Tela GBA: simples x 134..141, y 72..79; duplas x 135..142, y 76..83.\n"
        "Ressalva: simples tem 1/24 px fora da placa (linha 4, coluna 0);\n"
        "duplas tem 0/24 px fora.\n"
    )
    build_dir = root / "build"
    build_dir.mkdir(exist_ok=True)
    (build_dir / "estrela_dentro_173_report.txt").write_text(
        report, encoding="utf-8", newline="\n")
    print("OK: estrela do jogador movida para o tile 17 "
          f"(dentro da placa) em {BATTLE_FILE}.")
    print("Report written to build/estrela_dentro_173_report.txt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
