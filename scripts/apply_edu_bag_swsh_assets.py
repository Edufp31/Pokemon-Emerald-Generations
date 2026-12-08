#!/usr/bin/env python3
"""Gera os assets graficos estilo Sword/Shield da Bolsa (240x160, <=256 cores)
e conecta em src/graphics.c sem alterar os arquivos originais graphics/bag/menu.*.

Escopo estrito: graphics/bag/swsh_menu* e src/graphics.c (linhas da Bolsa).
Requer Python 3 stdlib apenas (sem Pillow).
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import struct
import sys
import zlib


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Gera os assets SwSh da Bolsa e atualiza src/graphics.c."
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Caminho raiz do repositorio (padrao: diretorio atual)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes sem gravar arquivos no disco",
    )
    args, remaining = parser.parse_known_args(argv)
    repo_arg = args.repo_path
    for item in remaining:
        if not item.startswith("-") and repo_arg is None:
            repo_arg = item
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run)


def png_chunk(tag: bytes, data: bytes) -> bytes:
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    )


def build_indexed_4bpp_png(
    width: int, height: int, tiles: dict[int, list[list[int]]], pal16: list[tuple[int, int, int]]
) -> bytes:
    canvas = [[0] * width for _ in range(height)]
    tiles_per_row = width // 8
    for tile_idx, grid in tiles.items():
        tx = (tile_idx % tiles_per_row) * 8
        ty = (tile_idx // tiles_per_row) * 8
        for y in range(8):
            for x in range(8):
                canvas[ty + y][tx + x] = grid[y][x] & 0x0F

    raw_rows = bytearray()
    for row in canvas:
        raw_rows.append(0)
        for x in range(0, width, 2):
            raw_rows.append(((row[x] & 0x0F) << 4) | (row[x + 1] & 0x0F))

    ihdr = struct.pack(">IIBBBBB", width, height, 4, 3, 0, 0, 0)
    plte = b"".join(struct.pack("BBB", r, g, b) for r, g, b in pal16[:16])
    idat = zlib.compress(bytes(raw_rows), level=9)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"PLTE", plte)
        + png_chunk(b"IDAT", idat)
        + png_chunk(b"IEND", b"")
    )


def blank_tile(color: int = 0) -> list[list[int]]:
    return [[color] * 8 for _ in range(8)]


def make_tileset() -> dict[int, list[list[int]]]:
    t: dict[int, list[list[int]]] = {i: blank_tile(0) for i in range(48)}

    # 1: topo cabecalho | 2: base cabecalho com faixa accent
    t[1] = blank_tile(1)
    t[2] = [[1] * 8 for _ in range(6)] + [[7] * 8, [8] * 8]

    # 3: barra indicadora das 5 abas
    t[3] = [[2] * 8 for _ in range(7)] + [[3] * 8]

    # 4: fundo palco esquerda | 5: detalhe sutil diagonal
    t[4] = blank_tile(2)
    t5 = blank_tile(2)
    for i in range(8):
        t5[i][7 - i] = 9
    t[5] = t5

    # 6,7,8: sombra eliptica sob a mochila 64x64 em (40, 68)
    for idx, x0, x1 in ((6, 3, 8), (7, 0, 8), (8, 0, 5)):
        g = blank_tile(2)
        for y in range(4, 7):
            for x in range(x0, x1):
                g[y][x] = 10
        t[idx] = g

    # 11 (0x0B): tile de limpeza da troca de aba | 17 (0x11): linha normal da lista
    t[11] = blank_tile(2)
    t[17] = [[2] * 8 for _ in range(7)] + [[11] * 8]

    # 12..21: moldura inferior clara da descricao (WIN_DESCRIPTION em 1,15 width 24 height 4)
    g12 = blank_tile(6)
    g13 = blank_tile(6)
    g14 = blank_tile(6)
    g15 = blank_tile(6)
    g16 = blank_tile(6)
    g18 = blank_tile(6)
    g19 = blank_tile(6)
    g20 = blank_tile(6)
    for i in range(8):
        g13[0][i] = 5
        g19[7][i] = 5
        g15[i][0] = 5
        g16[i][7] = 5
        g12[0][i] = 5
        g12[i][0] = 5
        g14[0][i] = 5
        g14[i][7] = 5
        g18[7][i] = 5
        g18[i][0] = 5
        g20[7][i] = 5
        g20[i][7] = 5
    t[12], t[13], t[14], t[15], t[16] = g12, g13, g14, g15, g16
    t[18], t[19], t[20], t[21] = g18, g19, g20, blank_tile(6)

    # 22: trilho vertical de scroll na coluna 29
    g22 = blank_tile(12)
    for y in range(8):
        g22[y][3] = 13
        g22[y][4] = 13
    t[22] = g22

    # 23 (0x17): indicador de aba INATIVA (DrawPocketIndicatorSquare pal 1)
    g23 = blank_tile(0)
    for y in range(2, 6):
        for x in range(2, 6):
            g23[y][x] = 5 if (y in (2, 5) or x in (2, 5)) else 4
    t[23] = g23

    # 43 (0x2B): indicador de aba ATIVA (DrawPocketIndicatorSquare pal 1)
    g43 = blank_tile(0)
    for y in range(1, 7):
        for x in range(1, 7):
            g43[y][x] = 7 if (y in (1, 6) or x in (1, 6)) else 6
    t[43] = g43

    # 24..32: pedestal do icone do item selecionado em (220, 136)
    for idx in range(24, 33):
        t[idx] = blank_tile(14)
    for i in range(8):
        t[25][0][i] = 15
        t[31][7][i] = 15
        t[27][i][0] = 15
        t[29][i][7] = 15
        t[24][0][i] = 15
        t[24][i][0] = 15
        t[26][0][i] = 15
        t[26][i][7] = 15
        t[30][7][i] = 15
        t[30][i][0] = 15
        t[32][7][i] = 15
        t[32][i][7] = 15

    # 33: divisor vertical coluna 9 entre palco da mochila e lista de itens
    g33 = blank_tile(2)
    for y in range(8):
        g33[y][6] = 3
        g33[y][7] = 4
    t[33] = g33

    return t


def build_tilemap_bytes() -> bytes:
    grid = [[0] * 32 for _ in range(32)]

    for x in range(30):
        grid[0][x] = 1
        grid[1][x] = 2
        grid[2][x] = 3

    for y in range(3, 15):
        for x in range(9):
            grid[y][x] = 5 if (x == 0 and y in (3, 4)) else 4
        grid[y][9] = 33
        for x in range(10, 29):
            grid[y][x] = 17
        grid[y][29] = 22

    # Sombra sob o sprite da mochila
    grid[11][3] = 6
    grid[11][4] = 7
    grid[11][5] = 8

    # Caixa de descricao inferior (0..24, 15..19)
    grid[15][0] = 12
    grid[15][24] = 14
    grid[19][0] = 18
    grid[19][24] = 20
    for x in range(1, 24):
        grid[15][x] = 13
        grid[19][x] = 19
    for y in range(16, 19):
        grid[y][0] = 15
        grid[y][24] = 16
        for x in range(1, 24):
            grid[y][x] = 21

    # Pedestal do icone do item (25..29, 15..19)
    grid[15][25], grid[15][29] = 24, 26
    grid[19][25], grid[19][29] = 30, 32
    for x in range(26, 29):
        grid[15][x] = 25
        grid[19][x] = 31
    for y in range(16, 19):
        grid[y][25] = 27
        grid[y][29] = 29
        for x in range(26, 29):
            grid[y][x] = 28

    flat = [entry & 0xFFFF for row in grid for entry in row]
    return struct.pack("<1024H", *flat)


def make_jasc_pal(male: bool) -> str:
    if male:
        pal0 = [
            (28, 34, 46), (26, 32, 44), (37, 45, 61), (52, 62, 82),
            (78, 91, 117), (210, 218, 232), (248, 250, 252), (45, 140, 255),
            (112, 181, 255), (45, 54, 72), (21, 26, 36), (45, 54, 74),
            (25, 30, 40), (61, 72, 94), (46, 55, 74), (138, 150, 176),
        ]
        pal1 = [
            (28, 34, 46), (248, 250, 252), (24, 28, 36), (122, 133, 158),
            (69, 80, 104), (108, 120, 148), (248, 250, 252), (45, 140, 255),
            (37, 45, 61), (52, 62, 82), (78, 91, 117), (112, 181, 255),
            (150, 162, 188), (200, 210, 226), (232, 238, 246), (24, 28, 36),
        ]
    else:
        pal0 = [
            (41, 28, 40), (38, 25, 37), (53, 35, 51), (71, 49, 69),
            (99, 72, 97), (236, 222, 234), (252, 248, 252), (236, 72, 153),
            (249, 168, 212), (62, 42, 60), (30, 19, 29), (62, 43, 60),
            (34, 22, 33), (94, 68, 91), (64, 44, 62), (176, 144, 172),
        ]
        pal1 = [
            (41, 28, 40), (252, 248, 252), (30, 20, 28), (156, 128, 152),
            (89, 64, 87), (128, 96, 125), (252, 248, 252), (236, 72, 153),
            (53, 35, 51), (71, 49, 69), (99, 72, 97), (249, 168, 212),
            (184, 154, 180), (222, 204, 220), (244, 232, 242), (30, 20, 28),
        ]

    colors = pal0 + pal1 + pal0
    lines = ["JASC-PAL", "0100", str(len(colors))]
    lines.extend(f"{r} {g} {b}" for r, g, b in colors)
    return "\n".join(lines) + "\n"


def write_bytes(root: Path, rel: str, data: bytes, dry_run: bool) -> None:
    if dry_run:
        return
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_text(root: Path, rel: str, text: str, dry_run: bool) -> None:
    if dry_run:
        return
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def patch_graphics_c(root: Path, dry_run: bool, report: list[str]) -> None:
    rel = "src/graphics.c"
    path = root / rel
    if not path.is_file():
        raise SystemExit(f"Arquivo obrigatorio nao encontrado: {path}")
    src = path.read_text(encoding="utf-8")

    marker = "/* === SWSH BAG ASSETS START === */"
    if marker in src:
        report.append(f"[IGNORADO] {rel}: assets SwSh da Bolsa ja conectados.")
        return

    old_block = (
        'const u32 gBagScreenMale_Pal[] = INCBIN_U32("graphics/bag/menu_male.gbapal.lz");\n'
        'const u32 gBagScreenFemale_Pal[] = INCBIN_U32("graphics/bag/menu_female.gbapal.lz");\n\n'
        'const u32 gBagScreen_Gfx[] = INCBIN_U32("graphics/bag/menu.4bpp.lz");\n'
        'const u32 gBagScreen_GfxTileMap[] = INCBIN_U32("graphics/bag/menu.bin.lz");'
    )
    new_block = (
        f"{marker}\n"
        'const u32 gBagScreenMale_Pal[] = INCBIN_U32("graphics/bag/swsh_menu_male.gbapal.lz");\n'
        'const u32 gBagScreenFemale_Pal[] = INCBIN_U32("graphics/bag/swsh_menu_female.gbapal.lz");\n\n'
        'const u32 gBagScreen_Gfx[] = INCBIN_U32("graphics/bag/swsh_menu.4bpp.lz");\n'
        'const u32 gBagScreen_GfxTileMap[] = INCBIN_U32("graphics/bag/swsh_menu.bin.lz");\n'
        "/* === SWSH BAG ASSETS END === */"
    )
    count = src.count(old_block)
    if count != 1:
        raise SystemExit(f"Falha de seguranca em {rel}: esperado 1 ocorrencia, encontrado {count}.")

    write_text(root, rel, src.replace(old_block, new_block), dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report.append(f"[{tag}] {rel}: gBagScreen* conectado aos assets graphics/bag/swsh_menu*.")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report: list[str] = []

    tiles = make_tileset()
    male_pal_str = make_jasc_pal(male=True)
    female_pal_str = make_jasc_pal(male=False)
    male_pal16 = [tuple(map(int, line.split())) for line in male_pal_str.splitlines()[3:19]]
    png_bytes = build_indexed_4bpp_png(128, 24, tiles, male_pal16)
    tilemap_bytes = build_tilemap_bytes()

    write_bytes(root, "graphics/bag/swsh_menu.png", png_bytes, dry_run)
    write_bytes(root, "graphics/bag/swsh_menu.bin", tilemap_bytes, dry_run)
    write_text(root, "graphics/bag/swsh_menu_male.pal", male_pal_str, dry_run)
    write_text(root, "graphics/bag/swsh_menu_female.pal", female_pal_str, dry_run)

    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report.append(
        f"[{tag}] graphics/bag/swsh_menu.*: PNG 4bpp, tilemap 32x32 (2048B) e paletas male/female (48 cores) gerados."
    )

    patch_graphics_c(root, dry_run, report)

    header = [
        "RELATORIO DE ALTERACOES - ASSETS BOLSA SWSH (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN' if dry_run else 'APLICADO'}",
        "=" * 78,
    ]
    write_text(root, "build/bag_swsh_assets_report.txt", "\n".join(header + report) + "\n", dry_run)
    print("\n".join(report))


if __name__ == "__main__":
    main()