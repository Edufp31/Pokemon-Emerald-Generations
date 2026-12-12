#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_fundos_grama_plain_191.py - Fundo de grama do Definitivo
tambem em long_grass e plain (fix 1.9.1).

BUG (Eduardo, teste da 1.9, 2026-12-12 00:26 BRT): batalha na
grama (Zigzagoon Lv2) sem o fundo novo - fundo verde-claro
listrado liso, "cade o fundo".

DIAGNOSTICO: o fundo novo ENTROU em tall_grass (passo 223 da
cadeia, assets conferidos na arvore pos-1.9 e na ROM compilada;
behavior da grama da Rota 101 e MB_TALL_GRASS, terreno GRASS).
O listrado que ele viu e o fundo vanilla de long_grass/plain,
que o fechamento da 1.9 deixou de fora de proposito ("ficam
Vanilla+"): qualquer batalha que resolva para LONG_GRASS ou
PLAIN (grama longa, caminho/rota, treinador em rota) continua
com o fundo listrado antigo, destoando dos 6 novos.

CORRECAO: long_grass e plain passam a usar a mesma cena de
grama do Definitivo ja aplicada em tall_grass (tiles.png,
palette.pal, map.bin copiados byte a byte de tall_grass na
propria arvore - credito CraftMC, mesma autorizacao). Animacao
de entrada (anim_tiles/anim_map) nao muda, igual aos 6.
Rock/montanha, underwater, stadium e sky ficam como estao
(fora do relato; decisao separada se o Eduardo quiser).

ORDEM NA CADEIA: DEPOIS de apply_fundos_definitivo_19.py
(tall_grass ja com a cena nova; o script confere o hash).

STATE-AWARE / IDEMPOTENTE: fonte tall_grass precisa estar no
hash da cena nova; cada destino ou esta no hash vanilla
pos-1.8 (aplica), ou ja igual a fonte (SKIPPED), ou em estado
desconhecido (ERRO, nada e escrito).
Uso: --repo (padrao "."), --dry-run, --check.
"""

import argparse
import hashlib
import os
import sys

SRC_DIR = os.path.join("graphics", "battle_terrain", "tall_grass")
FILES = ["tiles.png", "palette.pal", "map.bin"]
SRC_SHA = {
    "tiles.png": "80090fc45c2c52d48d45ff4733084ce70d6e7230aaec8c8582821219a3f45126",
    "palette.pal": "2763b7ca730e408fca4ccd2d06133207c19a6b069b6c0ddbaad876c99c084fd7",
    "map.bin": "8971e34aad7a4a98b40685e7caa1fbc4f8850f78368d0b21c795ce13c0f8f5d5",
}
OLD_SHA = {
    "long_grass": {
        "tiles.png": "4f7cb03636821c3b9fcdefb7c4d89ce1c989f03f7041c3d5d95389e53049a1c5",
        "palette.pal": "713679211ce4456d9fa65a4742694201b4156e6f0d5cf13307ab53f1b07b9499",
        "map.bin": "7d198a6ce14d101c69fc022724fc10becc978e6ce542ae414bb693af72386e14",
    },
    "plain": {
        "tiles.png": "42d59e679bf4ba06a68e51a5fa6f4cbd1064934c471af95a19974cf37caeee42",
        "palette.pal": "293da152165853f3c429939c9bc7617369345086cb54694414034a81a3b47cf1",
        "map.bin": "8232fed98bf8c271aba1da8ce084d1215406475dceac60c246d8884329bc543e",
    },
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    dry = args.dry_run or args.check

    # Fonte: cena nova em tall_grass, hash conferido.
    src = {}
    for name in FILES:
        path = os.path.join(args.repo, SRC_DIR, name)
        if not os.path.isfile(path):
            print("ERRO: %s nao existe" % path)
            return 1
        with open(path, "rb") as fh:
            src[name] = fh.read()
        # map.bin pode ja estar reordenado p/ screenblock
        # (apply_fundos_tilemap_191.py rodou depois): idempotencia
        alt = {"map.bin": "e244a87651d09f4bed114462474f7417f54527769df89e3ad7b4467c99f5dc72"}
        if sha256(src[name]) != SRC_SHA[name] and sha256(src[name]) != alt.get(name):
            print("ERRO: %s nao esta na cena nova do Definitivo "
                  "(rode apply_fundos_definitivo_19.py antes)" % path)
            return 1

    plan = []
    for terrain, olds in OLD_SHA.items():
        for name in FILES:
            path = os.path.join(args.repo, "graphics",
                                "battle_terrain", terrain, name)
            if not os.path.isfile(path):
                print("ERRO: %s nao existe" % path)
                return 1
            with open(path, "rb") as fh:
                cur = fh.read()
            h = sha256(cur)
            if h == SRC_SHA[name] or h == alt.get(name):
                continue  # ja aplicado (row-major ou screenblock)
            if h != olds[name]:
                print("ERRO: %s em estado desconhecido (sha %s)"
                      % (path, h[:12]))
                return 1
            plan.append((path, src[name]))

    if not plan:
        print("SKIPPED: long_grass e plain ja com a cena de grama")
        return 0
    for path, data in plan:
        print("%s: %s" % ("DRY-RUN" if dry else "APLICADO", path))
        if not dry:
            with open(path, "wb") as fh:
                fh.write(data)
    print("%d arquivo(s)" % len(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
