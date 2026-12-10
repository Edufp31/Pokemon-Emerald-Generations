#!/usr/bin/env python3
r"""Correcao D-19-018 (BAIXO) -- "um golpe Fada" em caixa alta.

O que estava errado (dossie D-19-018, FN-05): todas as outras
entradas usam o nome do tipo em caixa alta ("um golpe LUTADOR", "um
golpe FOGO", "um golpe PLANTA"...) e gTypeNames usa "FADA"; a F1
escreveu "um golpe Fada".

O que faz (script de cadeia novo, corre DEPOIS da F1): em
src/battle_message.c, [TYPE_FAIRY] = _("um golpe Fada") passa a
_("um golpe FADA").

Uso: apply_fix_texto_golpe_fada_19.py [--repo DIR] [--check] [--dry-run]
Posicao na cadeia: 1.9, logo depois da F1. Disciplina: fail-high,
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D19018_19"

OLD = '    [TYPE_FAIRY]  = _("um golpe Fada"), /* EDU_FADA_F1_19: F1 da 1.9 */'
NEW = '    [TYPE_FAIRY]  = _("um golpe FADA"), /* EDU_FADA_F1_19: F1 da 1.9 */ /* %s: D-19-018 - caixa alta como os outros tipos. */' % MARKER

REL = "src/battle_message.c"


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
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    aplicado = text.count(NEW) == 1 and text.count(OLD) == 0
    pendente = text.count(OLD) == 1 and text.count(MARKER) == 0

    if args.check:
        if aplicado:
            print("SKIP: D-19-018 ja aplicado (um golpe FADA)")
            return 0
        if pendente:
            print("CHECK: pendente (um golpe Fada)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-018 ja aplicado (um golpe FADA)")
        return 0
    if not pendente:
        fail("estado parcial: a linha da F1 nao esta no estado esperado "
             "-- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print('mudanca: "um golpe Fada" -> "um golpe FADA"')
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW, 1)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.replace(NEW, OLD, 1) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-018 -- um golpe FADA")
    return 0


if __name__ == "__main__":
    sys.exit(main())
