#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corrige o Treecko invisivel na batalha contra a May (1.9.1).

Causa (Eduardo, teste mGBA 2026-12-12): a tabela de animacao frontal
do Treecko (sAnim_Treecko_1, prototipo de 4 quadros aprovado em
2026-12-08) toca os quadros 0, 1, 2, 3 e termina em ANIMCMD_END --
ou seja, para no quadro 3. Mas o grafico atual (redesenho Soul Gold
da 1.8) so tem 2 quadros na frente (anim_front.png 64x128) e 1 atras
(back.png 64x64): os quadros 2/3 do buffer de batalha ficam zerados
(AllocateMonSpritesGfx aloca 4 quadros com AllocZeroed e o LZ so
preenche os que existem). Resultado: ~18 frames depois de sair da
Pokebola o Treecko some e nao volta (vale para frente E costas --
o traseiro usa a mesma tabela via EDU_TREECKO_ANIM_4FRAMES em
src/pokemon.c). Nao e regressao da 1.9: tabela e graficos sao
identicos na arvore pos-1.8; a May (Rota 103) e so o primeiro
Treecko de batalha do jogo para quem escolhe o Mudkip.

Correcao: gerar os quadros que faltam a partir da arte Soul Gold
atual, seguindo o desenho do prototipo aprovado (base fixa, topo
mexe): frente quadro 2 = quadro 0 achatado 1 px (respiracao),
quadro 3 = quadro 0 esticado 1 px (retorno); costas quadros
1/2/3 = quadro 0 achatado 1/2/1 px. Os quadros existentes (frente
0/1, costas 0) e as paletas ficam pixel a pixel intactos.
anim_front.png e back.png passam a 64x256 (4 quadros), que e o que
a tabela e o buffer ja esperam -- nenhum codigo muda.

Uso: apply_treecko_may_191.py --repo DIR [--dry-run] [--check]
State-aware e idempotente: ja 64x256 com os quadros gerados por
este script = SKIP (exit 0); estado inesperado = FAIL sem escrever.
--check sai 1 se mudaria, 0 se ja aplicado. So stdlib (roda na CI).
"""

import argparse
import struct
import sys
import zlib
from pathlib import Path

FRONT_REL = "graphics/pokemon/treecko/anim_front.png"
BACK_REL = "graphics/pokemon/treecko/back.png"
ANIMS_REL = "src/data/pokemon_graphics/front_pic_anims.h"

# A correcao so faz sentido se a tabela continuar pedindo 4 quadros.
ANIM_ANCHOR = """static const union AnimCmd sAnim_Treecko_1[] =
{
    ANIMCMD_FRAME(0, 6),
    ANIMCMD_FRAME(1, 12),
    ANIMCMD_FRAME(2, 15),
    ANIMCMD_FRAME(3, 6),
    ANIMCMD_END,
};"""


# --- PNG indexado 4bpp, largura 64, leitura/escrita so com stdlib ---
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
    w, h, depth, ctype, _comp, _filt, inter = ihdr
    if (w, depth, ctype, inter) != (64, 4, 3, 0) or h % 64:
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
    ihdr = struct.pack(">IIBBBBB", 64, len(pixels), 4, 3, 0, 0, 0)
    plte_b = b"".join(bytes(c) for c in plte)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"PLTE", plte_b)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def frames_of(pixels):
    return [pixels[i * 64:(i + 1) * 64] for i in range(len(pixels) // 64)]


def bbox(frame):
    rows = [y for y in range(64) if any(frame[y])]
    cols = [x for y in range(64) for x in range(64) if frame[y][x]]
    return min(cols), min(rows), max(cols), max(rows)


def rescale_vertical(frame, delta):
    """Achata (delta>0) ou estica (delta<0) o desenho em |delta| px
    no topo, com a base (ultima linha desenhada) fixa -- o desenho
    do prototipo de 4 quadros aprovado."""
    _x0, top, _x1, bottom = bbox(frame)
    new_top = top + delta
    if new_top < 0 or new_top >= bottom:
        raise ValueError("delta %d fora do quadro (topo %d, base %d)"
                         % (delta, top, bottom))
    out = [[0] * 64 for _ in range(64)]
    height = bottom - top
    new_height = bottom - new_top
    for y in range(new_top, bottom + 1):
        src_y = top + round((y - new_top) * height / new_height)
        out[y] = list(frame[src_y])
    return out


def build_front(pixels):
    frames = frames_of(pixels)
    if len(frames) not in (2, 4):
        raise ValueError("anim_front.png com %d quadros" % len(frames))
    f0, f1 = frames[0], frames[1]
    return [f0, f1, rescale_vertical(f0, 1), rescale_vertical(f0, -1)]


def build_back(pixels):
    frames = frames_of(pixels)
    if len(frames) not in (1, 4):
        raise ValueError("back.png com %d quadros" % len(frames))
    b0 = frames[0]
    return [b0, rescale_vertical(b0, 1), rescale_vertical(b0, 2),
            rescale_vertical(b0, 1)]


def flatten(frames):
    return [row for frame in frames for row in frame]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo)

    paths = {rel: repo / rel for rel in (FRONT_REL, BACK_REL, ANIMS_REL)}
    for rel, p in paths.items():
        if not p.is_file():
            print("FAIL: nao achei %s" % rel)
            return 1

    if ANIM_ANCHOR not in paths[ANIMS_REL].read_text():
        print("FAIL: sAnim_Treecko_1 nao esta no estado esperado "
              "(quadros 0/1/2/3 + END); sem a tabela de 4 quadros "
              "esta correcao nao se aplica")
        return 1

    try:
        front_px, front_plte = read_png_indexed(paths[FRONT_REL].read_bytes())
        back_px, back_plte = read_png_indexed(paths[BACK_REL].read_bytes())
        front_new = flatten(build_front(front_px))
        back_new = flatten(build_back(back_px))
    except (ValueError, zlib.error) as e:
        print("FAIL: %s" % e)
        return 1

    # Conferencias do resultado: 4 quadros nao vazios, base fixa.
    for nome, novo in (("frente", front_new), ("costas", back_new)):
        frames = frames_of(novo)
        bases = [bbox(f)[3] for f in frames]
        if any(not any(any(row) for row in f) for f in frames):
            print("FAIL: quadro vazio gerado (%s)" % nome)
            return 1
        if nome == "costas" and len(set(bases)) != 1:
            print("FAIL: base das costas se moveu: %r" % bases)
            return 1

    if front_px == front_new and back_px == back_new:
        print("SKIP: Treecko ja tem 4 quadros (frente e costas 64x256)")
        return 0
    if args.check:
        print("CHECK: mudaria (anim_front.png %d->256 e back.png %d->256 "
              "de altura; quadros gerados da arte atual)"
              % (len(front_px), len(back_px)))
        return 1
    if args.dry_run:
        print("DRY-RUN: anim_front.png 64x%d -> 64x256 (quadro 2 = "
              "quadro 0 achatado 1px, quadro 3 = esticado 1px); "
              "back.png 64x%d -> 64x256 (quadros 1/2/3 = achatado "
              "1/2/1px); quadros e paletas atuais intactos"
              % (len(front_px), len(back_px)))
        return 0

    for rel, novo, plte in ((FRONT_REL, front_new, front_plte),
                            (BACK_REL, back_new, back_plte)):
        data = write_png_indexed(novo, plte)
        check_px, check_plte = read_png_indexed(data)
        if check_px != novo or check_plte != plte:
            print("FAIL: round-trip do PNG %s nao confere" % rel)
            return 1
        paths[rel].write_bytes(data)
    print("OK: Treecko com 4 quadros (anim_front.png e back.png "
          "64x256); a animacao 0/1/2/3 nao cai mais em quadro vazio")
    return 0


if __name__ == "__main__":
    sys.exit(main())
