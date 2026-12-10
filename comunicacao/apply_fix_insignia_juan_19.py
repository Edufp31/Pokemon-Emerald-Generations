#!/usr/bin/env python3
r"""Correcao D-19-004 (ALTO) -- 8a insignia nomeia o lider errado.

O que estava errado (dossie D-19-004, CQ-01): em Emerald o 8o lider
de ginasio de Sootopolis e o JUAN e o Campeao e o WALLACE. A condicao
da conquista esta certa (e a flag da 8a insignia), mas o texto que o
jogador le diz para vencer o Wallace em Sootopolis. Re-medicao da
linha nova: "Venca Juan, lider" = 88 px (orcamento 190 px).

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_conquistas_nucleo_19.py, troca "Venca Wallace, lider"
por "Venca Juan, lider" nos 2 sitios -- a tabela Python ACHIEVEMENTS
(L108) e a tabela C embutida (L363). A geracao seguinte da cadeia ja
escreve o texto certo em src/achievements.c.

Uso: apply_fix_insignia_juan_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (as 2 ocorrencias tem de existir 1x cada),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

OLD = "Venca Wallace, lider"
NEW = "Venca Juan, lider"

REL = "scripts/apply_conquistas_nucleo_19.py"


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
    aplicado = text.count(NEW) == 2 and text.count(OLD) == 0
    pendente = text.count(OLD) == 2 and text.count(NEW) == 0

    if args.check:
        if aplicado:
            print("SKIP: D-19-004 ja aplicado (Oitava Insignia: Juan)")
            return 0
        if pendente:
            print("CHECK: pendente (Oitava Insignia: Wallace)")
            return 1
        fail("estado parcial em %s (Wallace=%d, Juan=%d)"
             % (REL, text.count(OLD), text.count(NEW)))
        return 1

    if aplicado:
        print("SKIP: D-19-004 ja aplicado (Oitava Insignia: Juan)")
        return 0
    if not pendente:
        fail("estado parcial: esperava exatamente 2 ocorrencias de "
             "%r em %s -- nada escrito" % (OLD, REL))

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print('mudanca: "Venca Wallace, lider" -> "Venca Juan, lider" (2 sitios)')
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW)
    if new_text.count(NEW) != 2 or new_text.count(OLD) != 0:
        fail("auto-verificacao: contagem apos a edicao != 2/0")
    if new_text.replace(NEW, OLD) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-004 -- Oitava Insignia: Venca Juan, lider")
    return 0


if __name__ == "__main__":
    sys.exit(main())
