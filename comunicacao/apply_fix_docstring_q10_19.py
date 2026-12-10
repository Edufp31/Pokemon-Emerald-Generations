#!/usr/bin/env python3
r"""Correcao D-19-021 (BAIXO) -- docstring da Q10 com citacoes imprecisas.

O que estava errado (dossie D-19-021, FN-08): 4 citacoes erradas na
docstring de apply_q10_shiny_threshold_19.py (so docs, o codigo da
Q10 nao muda):
  - "src/main_menu.c:1987" -- o sitio e src/main_menu.c:1759 nesta arvore;
  - "include/global.h:588" -- o #include "pokemon.h" e include/global.h:587;
  - "wild_encounter_ow.c ja usa IsMonShiny (pokemon.h:6920, ...)" --
    include/pokemon.h nao tem 6920 linhas; IsMonShiny e definido em
    src/pokemon.c:6803 e usado em src/wild_encounter_ow.c:2279/2340;
  - "src/starter_choose.c (shiny forcado, valor 0)" -- o sitio e o
    preview (starter_choose.c:1026, otId 8, personality 0), forcado
    NAO-shiny sob o limiar fixo, nao "shiny forcado". Esta imprecisao
    esconde o D-19-002.
(Em compensacao, "include/pokemon.h:534" para IsShinyOtIdPersonality
esta exato, e "src/pokedex.c:5051" tambem.)

Uso: apply_fix_docstring_q10_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

REL = "scripts/apply_q10_shiny_threshold_19.py"

EDITS = [
    ("``src/main_menu.c:1987``", "``src/main_menu.c:1759``"),
    ("``include/global.h:588``", "``include/global.h:587``"),
    ("usa ``IsMonShiny`` (pokemon.h:6920, chama o predicado).",
     "usa ``IsMonShiny`` (definido em src/pokemon.c:6803; usado em "
     "src/wild_encounter_ow.c:2279/2340)."),
    ("``src/starter_choose.c`` (shiny\nforcado, valor 0)",
     "``src/starter_choose.c:1026`` (preview, otId 8, personality 0,\n"
     "forcado nao-shiny sob o limiar fixo)"),
]


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    aplicado = all(text.count(new) == 1 and text.count(old) == 0
                   for old, new in EDITS)
    pendente = all(text.count(old) == 1 and text.count(new) == 0
                   for old, new in EDITS)

    if args.check:
        if aplicado:
            print("SKIP: D-19-021 ja aplicado (4 citacoes da Q10 corrigidas)")
            return 0
        if pendente:
            print("CHECK: pendente (docstring da Q10 com citacoes erradas)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-021 ja aplicado (4 citacoes da Q10 corrigidas)")
        return 0
    if not pendente:
        fail("estado parcial: as citacoes nao estao no estado esperado "
             "-- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: 4 citacoes da docstring da Q10 corrigidas")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text
    for old, new in EDITS:
        if new_text.count(old) != 1:
            fail("auto-verificacao: ancora %r ocorre %d vezes (esperava 1)"
                 % (old[:40], new_text.count(old)))
        new_text = new_text.replace(old, new, 1)

    for old, new in EDITS:
        if new_text.count(new) != 1 or new_text.count(old) != 0:
            fail("auto-verificacao: citacao fora do esperado apos a edicao")
    rt = new_text
    for old, new in EDITS:
        rt = rt.replace(new, old, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-021 -- 4 citacoes da docstring da Q10 corrigidas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
