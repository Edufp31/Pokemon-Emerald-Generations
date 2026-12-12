#!/usr/bin/env python3
"""
apply_mega_dragon_ascent_levelup_18.py
=======================================
Fecha o D01 (comunicacao/D01-dragon-ascent-tutor.md): o golpe Dragon
Ascent existe nos dados (golpe 355, efeito 216, tutor 30), mas nao ha
caminho legitimo para aprende-lo (tutores da Frontier tem listas fixas
de 10; sem level-up nem TM).

Mescla com a Soul Gold: la o Rayquaza aprende Dragon Ascent por
LEVEL-UP, no nivel 1 (docs/data/species-details/rayquaza.json, tag
1.2.1). Este script faz o mesmo aqui: adiciona

    LEVEL_UP_MOVE( 1, MOVE_DRAGON_ASCENT),

no inicio de sRayquazaLevelUpLearnset (src/data/pokemon/
level_up_learnsets.h).

Com o golpe no nivel 1, qualquer Rayquaza pode reaprende-lo pelo Move
Relearner que JA existe no jogo (tutor gratuito do 2F dos Centros e
reaprender pelo Summary, 1.6) - sem NPC novo, sem mexer na lista dos
tutores da Frontier. O Rayquaza selvagem (Lv 70, Sky Pillar) nao muda:
os 4 golpes de um mon selvagem sao os de maior nivel <= 70, e o nivel
1 nao entra neles. A entrada de tutor TUTOR_MOVE_DRAGON_ASCENT (script
do Rayquaza) continua existindo, sem uso ate que um tutor a liste.

Uso:
    python3 apply_mega_dragon_ascent_levelup_18.py --root <raiz-da-copia>
        [--dry-run] [--check]

Pre-checagens (fail-high): MOVE_DRAGON_ASCENT em
include/constants/moves.h (script do Rayquaza); learnset do Rayquaza
com a primeira linha exata LEVEL_UP_MOVE( 1, MOVE_TWISTER); golpe
ainda ausente do learnset. Idempotente.
"""

import argparse
import os
import re
import sys

LEARNSET_PATH = "src/data/pokemon/level_up_learnsets.h"
MOVES_PATH = "include/constants/moves.h"
ANCHOR = "static const u16 sRayquazaLevelUpLearnset[] = {\n    LEVEL_UP_MOVE( 1, MOVE_TWISTER),"
NEW_ROW = "    LEVEL_UP_MOVE( 1, MOVE_DRAGON_ASCENT),"


def fail(msg):
    sys.exit("ERRO: " + msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True,
                    help="raiz da COPIA da arvore do jogo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = args.root
    if not os.path.isdir(root):
        fail("raiz nao existe: %s" % root)

    moves_p = os.path.join(root, MOVES_PATH)
    if not os.path.isfile(moves_p) or "MOVE_DRAGON_ASCENT" not in open(moves_p).read():
        fail("MOVE_DRAGON_ASCENT nao existe em %s (aplique o script do "
             "Rayquaza antes)" % MOVES_PATH)
    lp = os.path.join(root, LEARNSET_PATH)
    if not os.path.isfile(lp):
        fail("arquivo ausente: %s" % LEARNSET_PATH)
    text = open(lp).read()
    if "MOVE_DRAGON_ASCENT" in text:
        # pode ja estar no learnset do Rayquaza (ou de outra especie)
        block = re.search(
            r"sRayquazaLevelUpLearnset\[\] = \{(.*?)\n    LEVEL_UP_END",
            text, re.S)
        if block and "MOVE_DRAGON_ASCENT" in block.group(1):
            print("SKIP: Dragon Ascent ja esta no learnset do Rayquaza.")
            return
        fail("MOVE_DRAGON_ASCENT aparece em level_up_learnsets.h fora do "
             "learnset do Rayquaza; revisar manualmente")
    if ANCHOR not in text:
        fail("ancora nao encontrada em %s (esperado o learnset do Rayquaza "
             "comecando com LEVEL_UP_MOVE( 1, MOVE_TWISTER))" % LEARNSET_PATH)
    new_text = text.replace(
        ANCHOR,
        "static const u16 sRayquazaLevelUpLearnset[] = {\n" + NEW_ROW +
        "\n    LEVEL_UP_MOVE( 1, MOVE_TWISTER),", 1)
    print("WRITE: %s" % NEW_ROW)
    if args.check:
        print("CHECK: a arvore mudaria (1 linha nova).")
        sys.exit(1)
    if args.dry_run:
        print("DRY-RUN: nada foi escrito.")
        return
    with open(lp, "w") as f:
        f.write(new_text)
    print("Aplicado em %s" % root)


if __name__ == "__main__":
    main()
