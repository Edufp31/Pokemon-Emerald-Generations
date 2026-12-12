#!/usr/bin/env python3
"""
apply_mega_sprites_soulgold.py
==============================
Instala os 164 assets de Mega da Soul Gold (gerados por
convert_mega_sprites_soulgold.py) na arvore do jogo, em
graphics/pokemon/<slug>_mega/{anim_front.png, back.png, normal.pal,
shiny.pal}.

Uso:
    python3 apply_mega_sprites_soulgold.py --root <raiz-da-arvore>
        [--assets <pasta-assets>] [--dry-run] [--check]

- --root: raiz da COPIA da arvore (nunca aplicar direto na arvore do
  jogo; a 1.8 e montada pela cadeia/CI depois da 1.7.4).
- --assets: pasta com graphics/pokemon/... (padrao: assets/ ao lado
  deste script).
- --dry-run: mostra o que faria, sem escrever nada.
- --check: exit 1 se algum arquivo seria escrito/substituido (gate);
  exit 0 se tudo ja esta instalado (tudo SKIP).
- Sem flags: aplica.

Comportamento por arquivo: SKIP (byte-identico ao novo), WRITE
(ausente) ou REPLACE (presente com bytes diferentes; o md5 antigo vai
para o log). Idempotente: rodar 2x da tudo SKIP na segunda vez.

Pre-checagens (fail-high, licao da CI #117 da 1.7.4: nao confiar so
no pin): a arvore precisa parecer Modern Emerald E ja ter a fiacao
Mega das Fatias 1-4 + Rayquaza (a instalacao de sprites nao cria
especies; ela so troca a arte das 41 ja fiadas). Se faltar um
marcador, o script aborta sem escrever nada e diz o que falta.
"""

import argparse
import hashlib
import json
import os
import sys

# Marcadores da fiacao Mega que precisam existir na arvore-alvo.
# (Fatias 1-4 + script do Rayquaza, cadeia 1.7.2.)
# NOTA (re-check na base real pos-1.7.4, 2026-12-11): o marcador de
# grafico era gMonFrontPic_BlazikenMega, mas na 1.7.4 o Mega Blaziken
# e a UNICA das 41 formas que reaproveita o grafico do Blaziken normal
# (front/back/paleta apontam para gMonFrontPic_Blaziken etc.; a pasta
# graphics/pokemon/blaziken_mega/ existe mas nao e referenciada).
# Por isso o marcador de grafico usa o SceptileMega (presente nos dois
# arquivos na base real); a fiacao do grafico do Mega Blaziken e
# pendencia do sistema Mega, nao deste pacote de sprites. O fail-high
# continua: sem a cadeia Mega (pin puro) nenhum marcador casa.
REQUIRED_MARKERS = [
    ("include/constants/species.h", "SPECIES_BLAZIKEN_MEGA"),
    ("include/constants/species.h", "SPECIES_RAYQUAZA_MEGA"),
    ("include/constants/species.h", "SPECIES_TYRANITAR_MEGA"),
    ("src/pokemon.c", "gMegaEvolutionTable"),
    ("src/anim_mon_front_pics.c", "gMonFrontPic_SceptileMega"),
    ("src/data/pokemon_graphics/front_pic_table.h", "BLAZIKEN_MEGA"),
    ("include/graphics.h", "gMonFrontPic_SceptileMega"),
]

MODERN_EMERALD_MARKERS = [
    ("Makefile", "pokeemerald"),
    ("include/constants/species.h", "SPECIES_BULBASAUR"),
    ("src/data/pokemon_graphics/front_pic_table.h", "SPECIES_SPRITE"),
]


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def fail(msg):
    sys.exit("ERRO: " + msg)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True,
                    help="raiz da COPIA da arvore do jogo")
    ap.add_argument("--assets", default=os.path.join(here, "assets"),
                    help="pasta de assets gerados (padrao: assets/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    root = args.root
    if not os.path.isdir(root):
        fail("raiz nao existe: %s" % root)
    manifest_path = os.path.join(here, "manifesto.json")
    if not os.path.isfile(manifest_path):
        fail("manifesto.json nao encontrado ao lado deste script; rode "
             "convert_mega_sprites_soulgold.py primeiro")
    manifest = json.load(open(manifest_path))

    # --- pre-checagens: arvore Modern Emerald + fiacao Mega ---
    for rel, marker in MODERN_EMERALD_MARKERS:
        p = os.path.join(root, rel)
        if not os.path.isfile(p) or marker not in open(p, errors="ignore").read():
            fail("a arvore em %s nao parece Modern Emerald (falta %s em %s)"
                 % (root, marker, rel))
    missing = []
    for rel, marker in REQUIRED_MARKERS:
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            missing.append("%s (arquivo ausente)" % rel)
        elif marker not in open(p, errors="ignore").read():
            missing.append("%s (sem %s)" % (rel, marker))
    if missing:
        fail("fiacao Mega (Fatias 1-4 + Rayquaza) incompleta na arvore:\n"
             "  - " + "\n  - ".join(missing) +
             "\nAplique a cadeia Mega antes deste script.")

    counts = {"SKIP": 0, "WRITE": 0, "REPLACE": 0}
    would_change = False
    for form in manifest["formas"]:
        for fname, want_md5 in form["arquivos"].items():
            src = os.path.join(args.assets, form["pasta"], fname)
            dst = os.path.join(root, form["pasta"], fname)
            if not os.path.isfile(src):
                fail("asset ausente no pacote: %s" % src)
            if md5_of(src) != want_md5:
                fail("asset %s diverge do manifesto (md5 %s != %s); "
                     "regenere com convert_mega_sprites_soulgold.py"
                     % (src, md5_of(src), want_md5))
            if not os.path.exists(dst):
                action = "WRITE"
            elif md5_of(dst) == want_md5:
                action = "SKIP"
            else:
                action = "REPLACE"
            counts[action] += 1
            if action != "SKIP":
                would_change = True
            rel = os.path.join(form["pasta"], fname)
            if action == "REPLACE":
                print("%-8s %s (antigo md5 %s)" % (action, rel, md5_of(dst)))
            else:
                print("%-8s %s" % (action, rel))
            if action != "SKIP" and not args.dry_run and not args.check:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(src, "rb") as fsrc, open(dst, "wb") as fdst:
                    fdst.write(fsrc.read())

    print("SKIP %d | WRITE %d | REPLACE %d" % (
        counts["SKIP"], counts["WRITE"], counts["REPLACE"]))
    if args.check and would_change:
        print("CHECK: a arvore difere do pacote (ha WRITE/REPLACE).")
        sys.exit(1)
    if args.dry_run:
        print("DRY-RUN: nada foi escrito.")
    elif not would_change:
        print("Nada a fazer: pacote ja instalado (idempotente).")
    else:
        print("Aplicado em %s" % root)


if __name__ == "__main__":
    main()
