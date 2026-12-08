#!/usr/bin/env python3
"""
Gera os assets binarios da Fatia 3 do PC Sword/Shield para GBA (4bpp, gbapal, bin)
em graphics/pokemon_storage/, sem alterar save nem struct PokemonStorage.
"""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

MAP_WIDTH = 32
MAP_HEIGHT = 20
PAL_SLOT_PARTY = 2

# 16 cores RGB555 (espelho de sSwShSidePanelAndPartyPal na Fatia 3)
SWSH_PAL_16: list[tuple[int, int, int]] = [
    (4, 6, 11),    # 0: transparente / fundo base
    (7, 10, 18),   # 1: sombra escura
    (11, 16, 26),  # 2: superficie lateral
    (16, 22, 31),  # 3: destaque azul-aco
    (0, 22, 28),   # 4: ciano medio (borda/foco)
    (0, 28, 31),   # 5: ciano claro
    (24, 9, 15),   # 6: magenta/rosa medio
    (31, 13, 20),  # 7: magenta/rosa claro
    (19, 24, 30),  # 8: cinza claro
    (26, 29, 31),  # 9: quase branco
    (8, 12, 20),   # 10: moldura card
    (14, 19, 29),  # 11: interior card
    (3, 4, 8),     # 12: contorno profundo
    (20, 25, 31),  # 13: realce superior
    (12, 17, 27),  # 14: detalhe divisor
    (31, 31, 31),  # 15: branco puro
]


def rgb555(r: int, g: int, b: int) -> int:
    return ((b & 0x1F) << 10) | ((g & 0x1F) << 5) | (r & 0x1F)


def build_palette_bytes() -> bytes:
    out = bytearray()
    for r, g, b in SWSH_PAL_16:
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
def build_tileset_4bpp() -> bytes:
    """
    Tileset compacto (8 tiles = 256 bytes):
      0: vazio (cor 0)
      1: painel lateral solido (cor 2)
      2: borda superior/inferior com destaque ciano (4) e contorno (12)
      3: borda lateral com destaque azul-aco (3) e divisor (14)
      4: cabecalho de card (cor 10 + linha 4)
      5: corpo de card da equipe (cor 11 + borda 10)
      6: detalhe de acento magenta/ciano para slot ativo (6/7/5)
      7: separador horizontal sutil (cor 14)
    """
    tiles = [
        [[0] * 8 for _ in range(8)],
        [[2] * 8 for _ in range(8)],
        [
            [12] * 8,
            [4] * 8,
            [2] * 8,
            [2] * 8,
            [2] * 8,
            [2] * 8,
            [14] * 8,
            [12] * 8,
        ],
        [
            [12, 3, 2, 2, 2, 2, 14, 12],
            [12, 3, 2, 2, 2, 2, 14, 12],
            [12, 3, 2, 2, 2, 2, 14, 12],
            [12, 3, 2, 2, 2, 2, 14, 12],
            [12, 3, 2, 2, 2, 2, 14, 12],
            [12, 3, 2, 2, 2, 2, 14, 12],
            [12, 3, 2, 2, 2, 2, 14, 12],
            [12, 3, 2, 2, 2, 2, 14, 12],
        ],
        [
            [10, 10, 10, 10, 10, 10, 10, 10],
            [10, 4, 4, 4, 4, 4, 4, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 10, 10, 10, 10, 10, 10, 10],
        ],
        [
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 13, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 11, 11, 11, 11, 11, 11, 10],
            [10, 10, 10, 10, 10, 10, 10, 10],
        ],
        [
            [6, 6, 7, 7, 5, 5, 15, 6],
            [6, 11, 11, 11, 11, 11, 11, 7],
            [7, 11, 11, 11, 11, 11, 11, 5],
            [5, 11, 11, 11, 11, 11, 11, 15],
            [5, 11, 11, 11, 11, 11, 11, 15],
            [7, 11, 11, 11, 11, 11, 11, 5],
            [6, 11, 11, 11, 11, 11, 11, 7],
            [6, 6, 7, 7, 5, 5, 15, 6],
        ],
        [
            [2] * 8,
            [2] * 8,
            [2] * 8,
            [14] * 8,
            [13] * 8,
            [2] * 8,
            [2] * 8,
            [2] * 8,
        ],
    ]
    return b"".join(make_tile_4bpp(t) for t in tiles)


def map_entry(tile_id: int, pal_id: int = PAL_SLOT_PARTY, hflip: bool = False, vflip: bool = False) -> int:
    val = (tile_id & 0x03FF) | ((pal_id & 0x0F) << 12)
    if hflip:
        val |= 1 << 10
    if vflip:
        val |= 1 << 11
    return val


def build_side_panel_tilemap() -> bytes:
    """Tilemap 32x20 para faixa lateral direita (colunas 22..31)."""
    out = bytearray()
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            if x < 22:
                entry = map_entry(0, PAL_SLOT_PARTY)
            elif x == 22:
                entry = map_entry(3, PAL_SLOT_PARTY)
            elif x == MAP_WIDTH - 1:
                entry = map_entry(3, PAL_SLOT_PARTY, hflip=True)
            elif y in (0, MAP_HEIGHT - 1):
                entry = map_entry(2, PAL_SLOT_PARTY)
            elif y == 10:
                entry = map_entry(7, PAL_SLOT_PARTY)
            else:
                entry = map_entry(1, PAL_SLOT_PARTY)
            out.extend(struct.pack("<H", entry))
    return bytes(out)


def build_party_menu_tilemap() -> bytes:
    """Tilemap 32x20 para 6 cards de equipe (linhas 1..18, colunas 1..19)."""
    out = bytearray()
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            if x == 0 or x >= 20 or y == 0 or y == MAP_HEIGHT - 1:
                entry = map_entry(0, PAL_SLOT_PARTY)
            else:
                slot_idx = (y - 1) // 3
                row_in_slot = (y - 1) % 3
                if slot_idx >= 6:
                    entry = map_entry(0, PAL_SLOT_PARTY)
                elif row_in_slot == 0:
                    entry = map_entry(6 if (x == 1 and slot_idx == 0) else 4, PAL_SLOT_PARTY)
                elif row_in_slot == 1:
                    entry = map_entry(5, PAL_SLOT_PARTY)
                else:
                    entry = map_entry(2, PAL_SLOT_PARTY)
            out.extend(struct.pack("<H", entry))
    return bytes(out)


def write_binary_assets(out_dir: Path, dry_run: bool = False, force: bool = False) -> list[str]:
    artifacts: dict[str, bytes] = {
        "swsh_side_panel_party.4bpp": build_tileset_4bpp(),
        "swsh_side_panel_party.gbapal": build_palette_bytes(),
        "swsh_side_panel.bin": build_side_panel_tilemap(),
        "swsh_party_menu.bin": build_party_menu_tilemap(),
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
    parser = argparse.ArgumentParser(description="Gera binarios da Fatia 3 do PC Sword/Shield.")
    parser.add_argument("--out-dir", default="graphics/pokemon_storage", help="Diretorio de saida")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar arquivos no disco")
    parser.add_argument("--force", action="store_true", help="Sobrescreve arquivos existentes")
    args = parser.parse_args()

    lines = write_binary_assets(Path(args.out_dir), dry_run=args.dry_run, force=args.force)
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())