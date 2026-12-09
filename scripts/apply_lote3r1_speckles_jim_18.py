#!/usr/bin/env python3
"""
apply_lote3r1_speckles_jim_18.py - R1 (1.8): porta o layout de speckles da
base do Jim para o mapa local do anel B_WIN_MSG.

O QUE ESTE SCRIPT FAZ (somente 5 entradas de mapa):
- Move os 3 ultimos speckles da linha 19 (base do anel) do
  `textbox_map.bin` local para as posicoes do Jim, sem arte nova e sem
  tocar em nenhum tile: o tileset `textbox.png` nao muda.
- Layout local (corrida de 26, cols 2-27): speckles nas posicoes
  1, 5, 8, 9, 12, 16, 19 (tiles 43-49).
- Layout do Jim (mesma corrida): speckles nas posicoes
  1, 5, 8, 9, 16, 20, 23 (tiles 35-41) — mantem as distancias dos DOIS
  cantos (4x `bottom-plain` extras no centro).
- Como os tiles sao pixel a pixel identicos em ordem (local 43-49 ==
  Jim 35-41, 0/64 px cada, medido em VERIFICACAO-R1-JIM.md §7), o port
  e so mover os tiles locais 47, 48 e 49:
    tile 47: col 14 -> col 18
    tile 48: col 18 -> col 22
    tile 49: col 21 -> col 25
    cols 14 e 21 voltam a `bottom-plain` (tile 34).
- Entradas que mudam de valor (linha 19, 5 entradas — o "3 entradas" do
  VERIFICACAO-R1-JIM.md §8 contava os 3 speckles movidos, nao as entradas
  alteradas; a col 18 troca de speckle 48 para speckle 47):
    col 14: 47 -> 34
    col 18: 48 -> 47
    col 21: 49 -> 34
    col 22: 34 -> 48
    col 25: 34 -> 49

DECISOES (do Muzi, delegadas pelo Eduardo em 2026-12-09):
- Estilo do prompt: MANTER VANILLA. Este script NAO reestiliza o prompt:
  nao toca nos tiles 3-17 nem nas linhas 34-39/54-59 do mapa; o prompt
  continua 0 px diferente do vanilla (com as paletas novas do lote 3).
- O tileset do Jim nao e adotado (ele muda 2174 px fora do anel);
  so o layout de speckles dele e portado, por edicao de mapa.

O QUE ESTE SCRIPT NAO FAZ (deliberado):
- NAO toca em `textbox.png`, paletas, `b_win_msg_tiles.png`, src/,
  include/ ou *.mk: so 5 entradas u16 do `textbox_map.bin`.
- NAO muda a janela 26x4, o topo, os trilhos nem o interior do anel.

PRE-CONDICAO (fail-high): o mapa atual tem que ser byte-identico ao
mapa R1 local (md5 d778ab4c..., medido no pin ff218fcf); qualquer outro
conteudo (vanilla, mapa do Jim, mapa ja portado de outra forma) aborta
sem escrever nada. Se ja estiver portado, a aplicacao e no-op (exit 0).

Suporta:
  - --dry-run: mostra as 5 entradas que seriam alteradas sem escrever.
  - --check: verifica se o mapa ja esta portado (exit 0) ou lista o que
    falta/difere (exit 1).
  - Aplicacao padrao: pre-valida tudo (md5 do arquivo + os 5 valores de
    origem) ANTES de escrever qualquer coisa, escreve as 5 entradas e
    confere o md5 pos-escrita.
- Idempotente: segunda execucao e no-op (exit 0).
"""

from __future__ import annotations

import argparse
import hashlib
import struct
from pathlib import Path
import sys

MAP_REL = "graphics/battle_interface/textbox_map.bin"

# md5 do mapa R1 local (antes do port) e do mapa portado (depois).
BEFORE_MD5 = "d778ab4c14174d9a7494f0949f1756a2"
AFTER_MD5 = "6116102ab2b40d0e1b6b325c6712ba1a"

# (linha, coluna, valor_antes, valor_depois) — linha 19, base do anel.
# Tile 34 = bottom-plain local; tiles 47/48/49 = speckles 5/6/7 locais.
EDITS: tuple[tuple[int, int, int, int], ...] = (
    (19, 14, 47, 34),
    (19, 18, 48, 47),
    (19, 21, 49, 34),
    (19, 22, 34, 48),
    (19, 25, 34, 49),
)

ROW_LEN = 32  # tiles por linha do mapa BG0 (32x64, u16 LE)


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def read_entries(data: bytes) -> dict[tuple[int, int], int]:
    vals = struct.unpack("<2048H", data)
    return {(r, c): vals[r * ROW_LEN + c] for r, c, _, _ in EDITS}


def cmd_check(root: Path) -> int:
    dest = root / MAP_REL
    if not dest.exists():
        print(f"[FALTANDO] {MAP_REL}", file=sys.stderr)
        return 1
    data = dest.read_bytes()
    actual_md5 = md5_bytes(data)
    if actual_md5 == AFTER_MD5:
        print("[CHECK OK] Mapa com speckles do Jim (port aplicado e byte-identico).")
        return 0
    if actual_md5 == BEFORE_MD5:
        print(
            "[CHECK] Mapa ainda e o R1 local sem o port "
            "(speckles nas posicoes 1, 5, 8, 9, 12, 16, 19).",
            file=sys.stderr,
        )
        return 1
    print(
        f"[DIVERGENTE] {MAP_REL} (atual={actual_md5}, esperado portado={AFTER_MD5} "
        f"ou R1 local={BEFORE_MD5})",
        file=sys.stderr,
    )
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    dest = root / MAP_REL
    if not dest.exists():
        print(f"[ERRO] Arquivo ausente: {MAP_REL}", file=sys.stderr)
        return 1
    data = dest.read_bytes()
    if len(data) != 4096:
        print(f"[ERRO] {MAP_REL} tem {len(data)} bytes (esperado 4096). Abortando.",
              file=sys.stderr)
        return 1

    actual_md5 = md5_bytes(data)
    if actual_md5 == AFTER_MD5:
        print("[OK] Port ja aplicado (no-op, 0 entradas alteradas).")
        return 0
    # Pre-validacao total ANTES de qualquer escrita (fail-high).
    if actual_md5 != BEFORE_MD5:
        print(
            f"[ERRO] Mapa com conteudo inesperado: {MAP_REL} (atual={actual_md5}, "
            f"esperado R1 local={BEFORE_MD5}). Abortando sem escrever nada.",
            file=sys.stderr,
        )
        return 1
    current = read_entries(data)
    for r, c, before, _ in EDITS:
        if current[(r, c)] != before:
            print(
                f"[ERRO] Entrada inesperada em linha {r} col {c}: atual={current[(r, c)]}, "
                f"esperado={before}. Abortando sem escrever nada.",
                file=sys.stderr,
            )
            return 1

    if dry_run:
        for r, c, before, after in EDITS:
            print(f"[DRY-RUN] Linha {r} col {c}: {before} -> {after}")
        print(f"[DRY-RUN OK] {len(EDITS)} entrada(s) seriam alteradas, 0 escritas.")
        return 0

    new_data = bytearray(data)
    for r, c, _, after in EDITS:
        struct.pack_into("<H", new_data, (r * ROW_LEN + c) * 2, after)
    dest.write_bytes(bytes(new_data))
    written_md5 = md5_bytes(dest.read_bytes())
    if written_md5 != AFTER_MD5:
        print(
            f"[ERRO] Falha na verificacao pos-escrita em {dest}: "
            f"md5={written_md5}, esperado={AFTER_MD5}",
            file=sys.stderr,
        )
        return 1
    print(f"[OK] {len(EDITS)} entrada(s) alterada(s) e verificadas (md5={AFTER_MD5}).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="R1 (1.8): porta o layout de speckles da base do Jim "
                    "para o mapa local do anel B_WIN_MSG (5 entradas, so mapa)."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra as entradas que seriam alteradas sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se o mapa ja esta com o port aplicado.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
