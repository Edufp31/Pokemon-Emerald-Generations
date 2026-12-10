#!/usr/bin/env python3
r"""Correcao D-19-015 (MEDIO) -- pre-condicao da Q10.

O que estava errado (dossie D-19-015, SM-04): no pin, o predicado de
shiny e literal (1/8192, SHINY_ODDS 8). Nao existe
GetShinyOddsThreshold no pin. Os scripts afirmam que o predicado e
dinamico via GetShinyOddsThreshold, static em src/pokemon.c, do
wiring de settings da 1.5 (GEN_SETTINGS_WIRING_V1). Essa reescrita
vive na arvore encadeada, nao no pin, e nao foi verificada nesta
frente. Se o wiring nao estiver como descrito (ou se a Q10 for
aplicada numa arvore sem ele), Q10 e C2 usam o literal 8 e o desenho
falha em silencio: shinies de combo e shinies forcados pelo limiar
dinamico nao sao contados como o esperado.

O que faz (correcao no script gerador): em
scripts/apply_q10_shiny_threshold_19.py, acrescenta uma checagem de
pre-condicao no inicio de main(): le src/pokemon.c e aborta
(fail-high, sem escrever nada) se GetShinyOddsThreshold nao existir
na arvore. Nao propoe edicao no jogo aqui: e dependencia externa.

Uso: apply_fix_precondicao_q10_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

REL = "scripts/apply_q10_shiny_threshold_19.py"

OLD = (
    "    args = ap.parse_args()\n"
    "    repo = args.repo\n"
    "\n"
    "    aplicado, pendente, detail = state(repo)\n"
)
NEW = (
    "    args = ap.parse_args()\n"
    "    repo = args.repo\n"
    "\n"
    "    # D-19-015 (pre-condicao): a Q10 depende de GetShinyOddsThreshold\n"
    "    # (static em src/pokemon.c, do wiring de settings da 1.5). No pin\n"
    "    # o predicado e literal (SHINY_ODDS 8) e a funcao nao existe; sem\n"
    "    # ela a Q10 e a C2 falham em silencio. Abortar se ausente.\n"
    "    _pokemon_c = read_bytes(os.path.join(repo, \"src/pokemon.c\")).decode(\"utf-8\")\n"
    "    if \"GetShinyOddsThreshold\" not in _pokemon_c:\n"
    "        fail(\"pre-condicao D-19-015: GetShinyOddsThreshold nao existe em \"\n"
    "             \"src/pokemon.c (wiring de settings 1.5 ausente) -- a Q10 \"\n"
    "             \"depende do limiar dinamico; abortar\")\n"
    "\n"
    "    aplicado, pendente, detail = state(repo)\n"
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    aplicado = text.count(NEW) == 1 and text.count(OLD) == 0
    pendente = text.count(OLD) == 1 and text.count(NEW) == 0

    if args.check:
        if aplicado:
            print("SKIP: D-19-015 ja aplicado (pre-condicao na Q10)")
            return 0
        if pendente:
            print("CHECK: pendente (Q10 sem pre-condicao)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-015 ja aplicado (pre-condicao na Q10)")
        return 0
    if not pendente:
        fail("estado parcial: o main() da Q10 nao esta no estado esperado "
             "-- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: Q10 aborta se GetShinyOddsThreshold nao existir em src/pokemon.c")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW, 1)
    if new_text.count(NEW) != 1 or new_text.count(OLD) != 0:
        fail("auto-verificacao: pre-condicao fora do esperado apos a edicao")
    if new_text.replace(NEW, OLD, 1) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-015 -- pre-condicao GetShinyOddsThreshold na Q10")
    return 0


if __name__ == "__main__":
    sys.exit(main())
