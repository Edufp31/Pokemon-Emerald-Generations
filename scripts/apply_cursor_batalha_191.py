#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corrige a caixa preta atras da seta do cursor nos menus de batalha (1.9.1).

Causa (Eduardo, teste mGBA 2026-12-12): os tiles do cursor da batalha
(0x01/0x02, e as variantes 0x1C-0x1F da troca de golpes) sao desenhados
em BG0 com a paleta 0 (MoveSelectionCreateCursorAt /
ActionSelectionCreateCursorAt / cursor sim-nao escrevem os tiles 1/2
com palette=0x11, ou seja, entrada como esta = paleta 0). Nesses tiles
o FUNDO e o indice 1, a seta e o indice 9 e a sombra e o indice 7.
Na paleta vanilla/1.8 o indice 1 era branco; na paleta 0 da Soul Gold
(passo apply_caixa_batalha_soulgold_181.py, que portou so os tiles
0x03-0x11 da moldura) o indice 1 virou a cor do texto (24,24,24).
Resultado: fundo do tile do cursor preto = caixa preta 8x16 atras da
seta, no menu de golpes, no menu de acao e no sim/nao.

Correcao: remapear os indices dos 6 tiles do cursor para os papeis
equivalentes na paleta Soul Gold, sem tocar em paleta nem em texto:
  fundo  1 -> 15 (branco, igual ao interior do menu: tile 0x16 pal.1)
  seta   9 ->  1 (preto 24,24,24, cor do texto)
  sombra 7 ->  6 (cinza claro 214,214,206, sombra do texto)
Os tiles da moldura do menu (0x12-0x1A, paleta 1) nao mudam.

Uso: apply_cursor_batalha_191.py --repo DIR [--dry-run] [--check]
State-aware e idempotente: ja corrigido = SKIP (exit 0); exige a
paleta 0 da Soul Gold (indice 1 escuro, 15 branco, 6 claro) e os
tiles do cursor no estado antigo exato; estado inesperado = FAIL
sem escrever nada. --check sai 1 se mudaria, 0 se ja aplicado.
--dry-run nao escreve. So stdlib (roda na CI).
"""

import argparse
import struct
import sys
import zlib
from pathlib import Path

PNG_REL = "graphics/battle_interface/textbox.png"
PAL_REL = "graphics/battle_interface/textbox_0.pal"

# Tiles do cursor no estado antigo (vanilla/1.8/1.9): fundo=1, seta=9,
# sombra=7. 0x01/0x02 = cursor normal; 0x1C/0x1D = variante vazada e
# 0x1E/0x1F = variante cinza, usadas na troca de golpes (SELECT).
TILES_OLD = {
    0x01: ["11111111", "11111111", "11111111", "11111111",
           "19911111", "19991111", "19999111", "19999911"],
    0x02: ["19999971", "19999971", "19999771", "19997711",
           "19977111", "11771111", "11111111", "11111111"],
    0x1C: ["11111111", "11111111", "11111111", "11111111",
           "19911111", "19991111", "19999111", "19999911"],
    0x1D: ["19999911", "19999911", "19999111", "19991111",
           "19911111", "11111111", "11111111", "11111111"],
    0x1E: ["11111111", "11111111", "11111111", "11111111",
           "11111111", "11771111", "11777111", "11777711"],
    0x1F: ["11777771", "11777771", "11777771", "11777711",
           "11777111", "11771111", "11111111", "11111111"],
}
REMAP = {"1": "f", "9": "1", "7": "6"}
TILES_NEW = {n: ["".join(REMAP.get(c, c) for c in row) for row in rows]
             for n, rows in TILES_OLD.items()}

# Paleta 0 da Soul Gold (rahtak): so os indices que o cursor usa.
PAL0_EXPECTED = {1: (24, 24, 24), 6: (214, 214, 206), 15: (255, 255, 255)}


def parse_pal(data):
    lines = data.decode("ascii").replace("\r\n", "\n").split("\n")
    if lines[0] != "JASC-PAL" or lines[1] != "0100" or lines[2] != "16":
        raise ValueError("cabecalho JASC-PAL inesperado: %r" % lines[:3])
    colors = []
    for line in lines[3:19]:
        parts = line.split()
        if len(parts) != 3:
            raise ValueError("linha de cor inesperada: %r" % line)
        colors.append(tuple(int(p) for p in parts))
    return colors


# --- PNG indexado 4bpp (128x128), leitura/escrita so com stdlib ---
def read_png_indexed(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("nao e PNG")
    pos, idat, plte, ihdr = 8, b"", None, None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", chunk)
        elif typ == b"PLTE":
            plte = [tuple(chunk[i:i + 3]) for i in range(0, len(chunk), 3)]
        elif typ == b"IDAT":
            idat += chunk
        pos += 12 + ln
    w, h, depth, ctype, comp, filt, inter = ihdr
    if (w, h, depth, ctype, inter) != (128, 128, 4, 3, 0):
        raise ValueError("PNG inesperado: %r" % (ihdr,))
    raw = zlib.decompress(idat)
    stride = w // 2
    pixels, prev, p = [], bytearray(stride), 0
    for _y in range(h):
        f = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        for i in range(stride):
            a = line[i - 1] if i else 0
            b = prev[i]
            c = prev[i - 1] if i else 0
            if f == 1:
                line[i] = (line[i] + a) & 0xFF
            elif f == 2:
                line[i] = (line[i] + b) & 0xFF
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 0xFF
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
            elif f != 0:
                raise ValueError("filtro PNG %d" % f)
        row = []
        for byte in line:
            row += [byte >> 4, byte & 15]
        pixels.append(row)
        prev = line
    return pixels, plte


def write_png_indexed(pixels, plte):
    def chunk(typ, payload):
        return (struct.pack(">I", len(payload)) + typ + payload
                + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF))

    raw = b""
    for row in pixels:
        packed = bytes((row[i] << 4) | row[i + 1]
                       for i in range(0, len(row), 2))
        raw += b"\x00" + packed
    ihdr = struct.pack(">IIBBBBB", 128, 128, 4, 3, 0, 0, 0)
    plte_b = b"".join(bytes(c) for c in plte)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"PLTE", plte_b)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def get_tiles(pixels, numbers):
    tiles = {}
    for n in numbers:
        x0, y0 = (n % 16) * 8, (n // 16) * 8
        tiles[n] = ["".join("%x" % pixels[y0 + dy][x0 + dx]
                            for dx in range(8)) for dy in range(8)]
    return tiles


def set_tiles(pixels, tiles):
    out = [list(row) for row in pixels]
    for n, rows in tiles.items():
        x0, y0 = (n % 16) * 8, (n // 16) * 8
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                out[y0 + dy][x0 + dx] = int(ch, 16)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo)

    paths = {rel: repo / rel for rel in (PNG_REL, PAL_REL)}
    for p in paths.values():
        if not p.is_file():
            print("FAIL: nao achei %s" % p)
            return 1

    # Guarda: a correcao so faz sentido sobre a paleta 0 da Soul Gold
    # (indice 1 = texto preto). Na paleta antiga o fundo 1 era branco.
    try:
        pal0 = parse_pal(paths[PAL_REL].read_bytes())
    except ValueError as e:
        print("FAIL: %s: %s" % (PAL_REL, e))
        return 1
    for idx, rgb in PAL0_EXPECTED.items():
        if pal0[idx] != rgb:
            print("FAIL: paleta 0 indice %d = %r, esperado Soul Gold %r; "
                  "este passo exige a caixa Soul Gold ja aplicada"
                  % (idx, pal0[idx], rgb))
            return 1

    try:
        pixels, plte = read_png_indexed(paths[PNG_REL].read_bytes())
    except (ValueError, zlib.error) as e:
        print("FAIL: %s: %s" % (PNG_REL, e))
        return 1
    tiles_now = get_tiles(pixels, TILES_OLD)
    if tiles_now == TILES_NEW:
        print("SKIP: cursor da batalha ja corrigido "
              "(tiles 0x01/0x02/0x1C-0x1F fundo=f seta=1 sombra=6)")
        return 0
    if tiles_now != TILES_OLD:
        bad = [hex(n) for n in TILES_OLD if tiles_now[n] != TILES_OLD[n]]
        print("FAIL: tiles do cursor em estado desconhecido: %s" % bad)
        return 1

    if args.check:
        print("CHECK: mudaria (tiles do cursor fundo 1->f, seta 9->1, "
              "sombra 7->6)")
        return 1
    if args.dry_run:
        print("DRY-RUN: tiles 0x01/0x02/0x1C-0x1F do textbox.png: "
              "fundo 1->f (branco), seta 9->1 (preto), sombra 7->6 "
              "(cinza claro); paleta e demais tiles intactos")
        return 0

    new_png = write_png_indexed(set_tiles(pixels, TILES_NEW), plte)
    check_pixels, check_plte = read_png_indexed(new_png)
    if get_tiles(check_pixels, TILES_OLD) != TILES_NEW or check_plte != plte:
        print("FAIL: round-trip do textbox.png nao fecha")
        return 1
    for y in range(128):
        for x in range(128):
            n = (y // 8) * 16 + (x // 8)
            if n not in TILES_NEW and check_pixels[y][x] != pixels[y][x]:
                print("FAIL: pixel fora dos tiles do cursor mudou (%d,%d)"
                      % (x, y))
                return 1

    paths[PNG_REL].write_bytes(new_png)
    print("OK: cursor da batalha corrigido (tiles 0x01/0x02/0x1C-0x1F: "
          "fundo branco, seta preta, sombra cinza claro; sem caixa "
          "preta no menu de golpes/acao/sim-nao)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
