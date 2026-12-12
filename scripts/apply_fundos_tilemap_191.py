#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_fundos_tilemap_191.py - Reordena os tilemaps dos fundos
de batalha para ordem de screenblock (fix 1.9.1).

BUG (Eduardo, teste da 1.9, 2026-12-12 00:29 BRT): o fundo do
Definitivo entra em algumas batalhas mas bugado - faixas
horizontais azuis fatiando a imagem (Poochyena na grama).

CAUSA: o gerador dos fundos da 1.9 escreveu map.bin em ordem
row-major 64x32 (linha inteira de 64 tiles, depois a proxima).
O hardware le o tilemap do BG2 (64x32) em screenblocks: bloco
esquerdo 32x32 (1024 entradas) e depois o direito 32x32. O
map.bin vanilla ja vem em ordem de screenblock. Com o arquivo
row-major, cada linha da tela alterna metade esquerda/direita
da cena - faixas horizontais fatiadas, exatamente a foto.
Os renders da preparacao leram row-major e pareciam certos.

CORRECAO: reordenar as 2048 entradas de cada map.bin afetado
(6 fundos do Definitivo + long_grass/plain, que receberam a
cena de grama em apply_fundos_grama_plain_191.py) de row-major
para screenblock: [metade esquerda de cada linha, 32 linhas]
+ [metade direita de cada linha, 32 linhas]. Tiles, paletas e
animacao de entrada nao mudam.

ORDEM NA CADEIA: depois de apply_fundos_definitivo_19.py e de
apply_fundos_grama_plain_191.py.

STATE-AWARE / IDEMPOTENTE: hash de cada map.bin conferido -
forma row-major (aplica), forma screenblock (SKIPPED) ou
desconhecida (ERRO, nada e escrito).
Uso: --repo (padrao "."), --dry-run, --check.
"""

import argparse
import hashlib
import os
import struct
import sys

# terreno -> (sha row-major atual, sha screenblock corrigido)
HASHES = {
    "tall_grass": ("8971e34aad7a4a98b40685e7caa1fbc4f8850f78368d0b21c795ce13c0f8f5d5",
                   "e244a87651d09f4bed114462474f7417f54527769df89e3ad7b4467c99f5dc72"),
    "long_grass": ("8971e34aad7a4a98b40685e7caa1fbc4f8850f78368d0b21c795ce13c0f8f5d5",
                   "e244a87651d09f4bed114462474f7417f54527769df89e3ad7b4467c99f5dc72"),
    "plain": ("8971e34aad7a4a98b40685e7caa1fbc4f8850f78368d0b21c795ce13c0f8f5d5",
              "e244a87651d09f4bed114462474f7417f54527769df89e3ad7b4467c99f5dc72"),
    "sand": ("9b0053fc7cf5d77758a9e553c687a59a6f6279f0e8df17615e1bff1eef484bcd",
             "acfb0f246401960c8584118a5e7f9ef5eb7ad53dd63603098511d7d6899a47be"),
    "water": ("3c219a7d18fd70d8723e2cc9009a529ddaecfb849002f803f8a646e34b4c82e7",
              "e889fcb7cbf9669c5f5a06305a9ace13c01cbe3ee4680a8088cd16b6afc91565"),
    "pond_water": ("7fb848ba0d2d7768ece23898122091a3d1af21df3f7c27444fd00ed3310ac5e2",
                   "1cc84ab24c3abeeefb2cd39ad0738ef04805969109669892e2e301a3f581416c"),
    "cave": ("0214ec3858ddf2d7a3e6e8214e57af4d6d329c379c5d108b7f3efb5ba777ddc8",
             "d3a7af49feb4e139bd3b5cdd5b1b0bb913031ec179835947d95442b5d3316d24"),
    "building": ("2bc45a1db76a139d80c96586670e8f35de0eec089240e1fe0a5c41dd1a1bfa01",
                 "bac7c0c601dfd9fcdaae2fbfb56bbee77b8c4335e355a8e451621d7a73d8944a"),
}


def to_screenblock(data):
    e = struct.unpack("<%dH" % (len(data) // 2), data)
    if len(e) != 2048:
        raise ValueError("map.bin com %d entradas (esperado 2048)"
                         % len(e))
    out = []
    for blk in (0, 1):
        for y in range(32):
            out.extend(e[y * 64 + blk * 32:y * 64 + blk * 32 + 32])
    return struct.pack("<%dH" % len(out), *out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    dry = args.dry_run or args.check

    plan = []
    for terrain, (sha_old, sha_new) in HASHES.items():
        path = os.path.join(args.repo, "graphics", "battle_terrain",
                            terrain, "map.bin")
        if not os.path.isfile(path):
            print("ERRO: %s nao existe" % path)
            return 1
        with open(path, "rb") as fh:
            cur = fh.read()
        h = hashlib.sha256(cur).hexdigest()
        if h == sha_new:
            continue
        if h != sha_old:
            print("ERRO: %s em estado desconhecido (sha %s)"
                  % (path, h[:12]))
            return 1
        new = to_screenblock(cur)
        if hashlib.sha256(new).hexdigest() != sha_new:
            print("ERRO: transformacao de %s nao bate o hash" % path)
            return 1
        plan.append((path, new))

    if not plan:
        print("SKIPPED: tilemaps ja em ordem de screenblock (8)")
        return 0
    for path, data in plan:
        print("%s: %s" % ("DRY-RUN" if dry else "APLICADO", path))
        if not dry:
            with open(path, "wb") as fh:
                fh.write(data)
    print("%d map.bin reordenado(s)" % len(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
