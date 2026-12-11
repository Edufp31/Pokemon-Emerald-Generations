#!/usr/bin/env python3
r"""Correcao D-173-024 (BAIXO) -- cabecalho do workflow cita o passo certo (F5-05).

O que estava errado (dossie F5-05): o cabecalho de
.github/workflows/build-reference.yml, linha 8, diz "o passo 59
instala direto" -- o passo "Apply title + menu animation v0.6" e o
61 nas duas versoes (contado por parse YAML). Os demais numeros do
mesmo cabecalho estao certos (Bag 19, PC 34, Bugs 2-5 62-65, estrela
76, pergunta Mega 93 na 7e8392e / 124 na v3, dinheiro Adm 131). So
documentacao; nao afeta a build.

O que faz (correcao no workflow, nao na arvore): trocar "o passo 59
instala direto" por "o passo 61 instala direto" no cabecalho.

Uso: apply_fix_workflow_passo59_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem
  .github/workflows/build-reference.yml).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

WORKFLOW_REL = ".github/workflows/build-reference.yml"

OLD = "o passo 59 instala direto"
NEW = "o passo 61 instala direto"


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
    text = read_text(repo + "/" + WORKFLOW_REL)
    aplicado = text.count(NEW) == 1 and text.count(OLD) == 0
    pendente = text.count(OLD) == 1 and text.count(NEW) == 0
    return aplicado, pendente, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem .github/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, text = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-173-024 ja aplicado (cabecalho cita o passo 61)")
            return 0
        if pendente:
            print("CHECK: pendente (cabecalho cita o passo 59)")
            return 1
        fail("estado parcial em %s (passo 59=%d, passo 61=%d)"
             % (WORKFLOW_REL, text.count(OLD), text.count(NEW)))
        return 1

    if aplicado:
        print("SKIP: D-173-024 ja aplicado (cabecalho cita o passo 61)")
        return 0
    if not pendente:
        fail("estado parcial: esperava exatamente 1 ocorrencia de %r "
             "em %s -- nada escrito" % (OLD, WORKFLOW_REL))

    print("mudanca: cabecalho 'o passo 59 instala direto' -> 'o passo 61 instala direto'")
    print("sha256 antes (%s): %s" % (WORKFLOW_REL, sha256(repo + "/" + WORKFLOW_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(NEW) != 1 or new_text.count(OLD) != 0:
        fail("auto-verificacao: contagem apos a edicao != 1/0")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW, OLD, 1) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % WORKFLOW_REL)

    with open(repo + "/" + WORKFLOW_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (WORKFLOW_REL, sha256(repo + "/" + WORKFLOW_REL)))
    print("APLICADO: D-173-024 -- cabecalho cita o passo 61")
    return 0


if __name__ == "__main__":
    sys.exit(main())
