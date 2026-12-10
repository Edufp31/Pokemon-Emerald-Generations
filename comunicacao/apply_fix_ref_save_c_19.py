#!/usr/bin/env python3
r"""Correcao D-19-026 (BAIXO) -- referencia de linha errada no comentario.

O que estava errado (dossie D-19-026, SM-07): o comentario da C2 cita
"src/save.c:78" para o STATIC_ASSERT de SaveBlock2; no pin o assert
esta na linha 146 (a linha 78 e um comentario dentro do bloco de
documentacao do layout de sectores). Erro so documental, mas engana
quem for conferir o assert a mao. Nota: a frente 5 repetiu a mesma
citacao errada (:78) no seu "Verificado e OK" -- a frente 4 esta
certa, com a evidencia da linha 78 ser comentario.

O que faz (correcao no script gerador): em
scripts/apply_conquistas_contadores_19.py, troca "src/save.c:78" por
"src/save.c:146" nas 3 ocorrencias (linhas 19, 137, 154 do script).

Uso: apply_fix_ref_save_c_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

OLD = "src/save.c:78"
NEW = "src/save.c:146"

REL = "scripts/apply_conquistas_contadores_19.py"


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
    aplicado = text.count(NEW) == 3 and text.count(OLD) == 0
    pendente = text.count(OLD) == 3 and text.count(NEW) == 0

    if args.check:
        if aplicado:
            print("SKIP: D-19-026 ja aplicado (src/save.c:146, 3x)")
            return 0
        if pendente:
            print("CHECK: pendente (src/save.c:78, 3x)")
            return 1
        fail("estado parcial em %s (:78=%d, :146=%d)"
             % (REL, text.count(OLD), text.count(NEW)))
        return 1

    if aplicado:
        print("SKIP: D-19-026 ja aplicado (src/save.c:146, 3x)")
        return 0
    if not pendente:
        fail("estado parcial: esperava exatamente 3 ocorrencias de %r "
             "em %s -- nada escrito" % (OLD, REL))

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: src/save.c:78 -> src/save.c:146 (3 ocorrencias)")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW)
    if new_text.count(NEW) != 3 or new_text.count(OLD) != 0:
        fail("auto-verificacao: contagem apos a edicao != 3/0")
    if new_text.replace(NEW, OLD) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-026 -- src/save.c:146 (3 ocorrencias)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
