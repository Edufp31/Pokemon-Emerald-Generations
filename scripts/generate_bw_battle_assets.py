#!/usr/bin/env python3
"""
Gera os assets binarios (4bpp e gbapal) do visual de batalha estilo Black/White
(caixas de HP e caixa de golpes com cantos roxos) para GBA (240x160, 4bpp).
"""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

# 16 cores RGB555 (espelho de sBwHpBoxStylePalette na Fatia 1)
BW_HPBOX_PAL_16: list[tuple[int, int, int]] = [
    (0, 0, 0),     # 0: transparente / fundo
    (6, 7, 10),    # 1: sombra escura
    (11, 13, 18),  # 2: superficie escura
    (18, 21, 27),  # 3: superficie media
    (29, 30, 24),  # 4: creme claro da caixa de HP
    (24, 27, 29),  # 5: cinza azulado claro
    (15, 26, 17),  # 6: barra de HP verde claro
    (10, 21, 13),  # 7: barra de HP verde escuro
    (28, 22, 9),   # 8: barra de HP amarela / EXP
    (25, 16, 8),   # 9: sombra EXP / ambar
    (26, 9, 12),   # 10: barra de HP vermelha
    (19, 6, 9),    # 11: sombra vermelha
    (14, 10, 22),  # 12: roxo escuro
    (20, 14, 30),  # 13: roxo claro (canto BW)
    (29, 29, 29),  # 14: destaque claro
    (31, 31, 31),  # 15: branco puro
]

# 16 cores RGB555 (espelho de sBwMoveBoxPurpleCornerPalette na Fatia 2)
BW_MOVEBOX_PURPLE_PAL_16: list[tuple[int, int, int]] = [
    (0, 0, 0),     # 0: transparente / fundo
    (10, 6, 18),   # 1: roxo profundo
    (16, 10, 27),  # 2: roxo medio
    (22, 14, 31),  # 3: roxo vibrante (canto BW)
    (27, 19, 31),  # 4: realce roxo claro
    (13, 15, 22),  # 5: painel escuro
    (20, 22, 29),  # 6: painel claro
    (28, 29, 31),  # 7: borda clara
    (8, 9, 14),    # 8: contorno escuro
    (15, 17, 24),  # 9: divisor
    (24, 9, 15),   # 10: destaque tipo
    (31, 13, 20),  # 11: realce tipo
    (6, 7, 11),    # 12: sombra base
    (18, 20, 27),  # 13: texto / icone
    (25, 26, 30),  # 14: realce texto
    (31, 31, 31),  # 15: branco puro
]


def rgb555(r: int, g: int, b: int) -> int:
    return ((b & 0x1F) << 10) | ((g & 0x1F) << 5) | (r & 0x1F)


def build_palette_bytes(colors: list[tuple[int, int, int]]) -> bytes:
    out = bytearray()
    for r, g, b in colors:
        out.extend(struct.pack("<H", rgb555(r, g, b)))
    return bytes(out)


def make_tile_4bpp(pattern: list[list[int]]) -> bytes:
    """Converte matriz 8x8 de indices (0..15) em 32 bytes 4bpp (low nibble = px par)."""
    if len(pattern) != 8 or any(len(row) != 8 for row in pattern):
        raise ValueError("Tile 4bpp deve ter dimensao exata de 8x8.")
    out = bytearray(32)
    for y in range(8):
        for x in range(0, 8, 2):
            c0 = pattern[y][x] & 0x0F
            c1 = pattern[y][x + 1] & 0x0F
            out[y * 4 + (x // 2)] = (c1 << 4) | c0
    return bytes(out)
def build_hpbox_tileset_4bpp() -> bytes:
    """
    Tileset 4bpp (6 tiles = 192 bytes) para acabamento das caixas de HP e M-INFO:
      0: transparente
      1: corpo creme da caixa de HP (cor 4)
      2: contorno/borda da caixa de HP (cor 1 + 14)
      3: barra de EXP / destaque ambar (cor 8 + 9)
      4: acento roxo para canto BW (cor 12 + 13)
      5: badge M-INFO / destaque claro (cor 2 + 15)
    """
    tiles = [
        [[0] * 8 for _ in range(8)],
        [[4] * 8 for _ in range(8)],
        [
            [1, 1, 14, 14, 14, 14, 1, 1],
            [1, 4, 4, 4, 4, 4, 4, 1],
            [14, 4, 4, 4, 4, 4, 4, 14],
            [14, 4, 4, 4, 4, 4, 4, 14],
            [14, 4, 4, 4, 4, 4, 4, 14],
            [14, 4, 4, 4, 4, 4, 4, 14],
            [1, 4, 4, 4, 4, 4, 4, 1],
            [1, 1, 14, 14, 14, 14, 1, 1],
        ],
        [
            [9] * 8,
            [8, 8, 8, 8, 8, 8, 8, 8],
            [8, 15, 8, 15, 8, 15, 8, 15],
            [9] * 8,
            [0] * 8,
            [0] * 8,
            [0] * 8,
            [0] * 8,
        ],
        [
            [12, 12, 13, 13, 13, 13, 12, 12],
            [12, 13, 4, 4, 4, 4, 13, 12],
            [13, 4, 4, 4, 4, 4, 4, 13],
            [13, 4, 4, 4, 4, 4, 4, 13],
            [13, 4, 4, 4, 4, 4, 4, 13],
            [13, 4, 4, 4, 4, 4, 4, 13],
            [12, 13, 4, 4, 4, 4, 13, 12],
            [12, 12, 13, 13, 13, 13, 12, 12],
        ],
        [
            [8, 8, 8, 8, 8, 8, 8, 8],
            [8, 2, 2, 2, 2, 2, 2, 8],
            [8, 2, 15, 2, 15, 15, 2, 8],
            [8, 2, 15, 15, 15, 2, 2, 8],
            [8, 2, 15, 2, 15, 2, 2, 8],
            [8, 2, 2, 2, 2, 2, 2, 8],
            [8, 8, 8, 8, 8, 8, 8, 8],
            [0] * 8,
        ],
    ]
    return b"".join(make_tile_4bpp(t) for t in tiles)


def build_movebox_purple_tileset_4bpp() -> bytes:
    """
    Tileset 4bpp (4 tiles = 128 bytes) para cantos roxos e borda da caixa de golpes:
      0: transparente
      1: canto roxo estilo BW (cor 1, 2, 3, 4)
      2: borda roxa horizontal (cor 3 + 4)
      3: preenchimento interno da caixa de golpes (cor 5 + 9)
    """
    tiles = [
        [[0] * 8 for _ in range(8)],
        [
            [1, 1, 2, 3, 4, 3, 2, 1],
            [1, 2, 3, 4, 4, 4, 3, 2],
            [2, 3, 4, 5, 5, 5, 4, 3],
            [3, 4, 5, 5, 5, 5, 5, 4],
            [4, 4, 5, 5, 5, 5, 5, 4],
            [3, 4, 5, 5, 5, 5, 5, 4],
            [2, 3, 4, 5, 5, 5, 4, 3],
            [1, 2, 3, 4, 4, 4, 3, 2],
        ],
        [
            [1, 1, 1, 1, 1, 1, 1, 1],
            [3, 3, 4, 4, 4, 4, 3, 3],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [3, 3, 4, 4, 4, 4, 3, 3],
            [8, 8, 8, 8, 8, 8, 8, 8],
        ],
        [
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 9, 5, 5, 5, 5, 9, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
            [5, 9, 5, 5, 5, 5, 9, 5],
            [5, 5, 5, 5, 5, 5, 5, 5],
        ],
    ]
    return b"".join(make_tile_4bpp(t) for t in tiles)


def write_binary_assets(out_dir: Path, dry_run: bool = False, force: bool = False) -> list[str]:
    artifacts: dict[str, bytes] = {
        "bw_hpbox_style.4bpp": build_hpbox_tileset_4bpp(),
        "bw_hpbox_style.gbapal": build_palette_bytes(BW_HPBOX_PAL_16),
        "bw_movebox_purple.4bpp": build_movebox_purple_tileset_4bpp(),
        "bw_movebox_purple.gbapal": build_palette_bytes(BW_MOVEBOX_PURPLE_PAL_16),
    }

    report: list[str] = []
    if not dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    for filename, data in artifacts.items():
        dest = out_dir / filename
        if dest.exists() and not force:
            report.append(f"[SKIP] {dest} ({len(data)} bytes) ja existe; use --force para sobrescrever.")
            continue
        if dry_run:
            report.append(f"[DRY-RUN] {dest} ({len(data)} bytes) seria gravado.")
        else:
            dest.write_bytes(data)
            report.append(f"[OK] {dest} ({len(data)} bytes) gravado.")

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera binarios 4bpp/gbapal da batalha estilo BW.")
    parser.add_argument("--out-dir", default="graphics/battle_bw", help="Diretorio de saida")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar arquivos no disco")
    parser.add_argument("--force", action="store_true", help="Sobrescreve arquivos existentes")
    args = parser.parse_args()

    lines = write_binary_assets(Path(args.out_dir), dry_run=args.dry_run, force=args.force)
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())