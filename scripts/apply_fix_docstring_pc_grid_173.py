#!/usr/bin/env python3
r"""Correcao D-173-017 (BAIXO) -- docstring do fix do PC cita a funcao certa (F3-03).

O que estava errado (dossie F3-03): em apply_fix_pc_grid_vanilla_173.py,
linha 27, a docstring diz que "box-change scroll, GetCursorPosition,
held-item icons" passam pelos helpers. A funcao que a Slice 2 converteu
para SwSh_GetBoxSlotX/Y e GetCursorCoordsByPos (pin, l. 5819; caso
CURSOR_AREA_IN_BOX, l. 5823-5826). GetCursorPosition existe, mas e outra
funcao (devolve o indice do cursor). So docstring -- o codigo, as
ancoras e os valores estao certos.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_fix_pc_grid_vanilla_173.py, trocar GetCursorPosition por
GetCursorCoordsByPos na linha 27 da docstring.

Uso: apply_fix_docstring_pc_grid_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

PC_REL = "scripts/apply_fix_pc_grid_vanilla_173.py"

# Sem marcador proprio: a deteccao e pela linha da docstring (1x).

OLD_LINE = (
    "box-change scroll, GetCursorPosition, held-item icons) goes through\n"
)

NEW_LINE = (
    "box-change scroll, GetCursorCoordsByPos, held-item icons) goes through\n"
)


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


def state(repo):
    text = read_text(repo + "/" + PC_REL)
    aplicado = (
        text.count(NEW_LINE) == 1
        and text.count(OLD_LINE) == 0
    )
    pendente = (
        text.count(OLD_LINE) == 1
        and text.count(NEW_LINE) == 0
    )
    return aplicado, pendente, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, text = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-173-017 ja aplicado (GetCursorCoordsByPos na docstring)")
            return 0
        if pendente:
            print("CHECK: pendente (docstring cita GetCursorPosition)")
            return 1
        fail("estado parcial em %s" % PC_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-017 ja aplicado (GetCursorCoordsByPos na docstring)")
        return 0
    if not pendente:
        fail("estado parcial: esperava a linha da docstring 1x em %s -- "
             "nada escrito" % PC_REL)

    print("mudanca: docstring GetCursorPosition -> GetCursorCoordsByPos")
    print("sha256 antes (%s): %s" % (PC_REL, sha256(repo + "/" + PC_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_LINE, NEW_LINE, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(NEW_LINE) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    if OLD_LINE in new_text:
        fail("auto-verificacao: texto antigo restou")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW_LINE, OLD_LINE, 1) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % PC_REL)

    with open(repo + "/" + PC_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (PC_REL, sha256(repo + "/" + PC_REL)))
    print("APLICADO: D-173-017 -- docstring do PC cita GetCursorCoordsByPos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
