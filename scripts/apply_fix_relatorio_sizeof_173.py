#!/usr/bin/env python3
r"""Correcao D-173-022 (BAIXO) -- relatorio de build com o sizeof certo (F5-03).

O que estava errado (dossie F5-03): dois bullets do relatorio gerado
pelo workflow (.github/workflows/build-reference.yml, passo "Write
build report", linhas 669 e 689 da v2) afirmam
"sizeof(SaveBlock2) still 0xF2C" (v1.5: options + combo no filler_90
de SaveBlock2; v1.6: opcao de estilo de janela de texto). O Muzi mediu
0xF54 (3924) no ELF -- nem 0xF1C nem 0xF2C (recado da divisao; D-19-006
e D-19-026 viraram falsos positivos por isso). O artefato
build-report.txt sai com o numero errado. Nao quebra a build (e so
texto).

O que faz (correcao no workflow, nao na arvore): trocar as 2
ocorrencias de "sizeof(SaveBlock2) still 0xF2C" por
"sizeof(SaveBlock2) still 0xF54", mantendo o resto de cada frase. Se o
numero voltar a mudar, medir no ELF/.map em vez de copiar de versao
anterior.

Uso: apply_fix_relatorio_sizeof_173.py [--repo DIR] [--check] [--dry-run]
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

OLD = "sizeof(SaveBlock2) still 0xF2C"
NEW = "sizeof(SaveBlock2) still 0xF54"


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
    aplicado = text.count(NEW) == 2 and text.count(OLD) == 0
    pendente = text.count(OLD) == 2 and text.count(NEW) == 0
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
            print("SKIP: D-173-022 ja aplicado (sizeof 0xF54 no relatorio)")
            return 0
        if pendente:
            print("CHECK: pendente (relatorio afirma sizeof 0xF2C)")
            return 1
        fail("estado parcial em %s (0xF2C=%d, 0xF54=%d)"
             % (WORKFLOW_REL, text.count(OLD), text.count(NEW)))
        return 1

    if aplicado:
        print("SKIP: D-173-022 ja aplicado (sizeof 0xF54 no relatorio)")
        return 0
    if not pendente:
        fail("estado parcial: esperava exatamente 2 ocorrencias de %r "
             "em %s -- nada escrito" % (OLD, WORKFLOW_REL))

    print("mudanca: 2x sizeof(SaveBlock2) still 0xF2C -> 0xF54")
    print("sha256 antes (%s): %s" % (WORKFLOW_REL, sha256(repo + "/" + WORKFLOW_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW)

    # Auto-verificacao antes de escrever.
    if new_text.count(NEW) != 2 or new_text.count(OLD) != 0:
        fail("auto-verificacao: contagem apos a edicao != 2/0")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW, OLD) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % WORKFLOW_REL)

    with open(repo + "/" + WORKFLOW_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (WORKFLOW_REL, sha256(repo + "/" + WORKFLOW_REL)))
    print("APLICADO: D-173-022 -- sizeof(SaveBlock2) 0xF54 no relatorio")
    return 0


if __name__ == "__main__":
    sys.exit(main())
