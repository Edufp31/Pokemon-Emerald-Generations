#!/usr/bin/env python3
r"""Correcao D-173-023 (BAIXO) -- docstring do gate Frontier com numeros certos (F5-04).

O que estava errado (dossie F5-04): a docstring de
apply_frontier_matchcall_translation.py diz "expect: 0 APPLIED / 1926
SKIPPED, 24 protected, 5 excluded" e "111 SKIP rows" com reflow de \n.
Medido nos TSVs do commit 795ff46 (simulacao estatica da logica do
gate): 0 APPLIED / 2122 SKIP / 24 protected / 5 excluded, 107 linhas
com reflow (contado de todas as formas: so-\n e qualquer hard-code,
so-SKIP e todas as linhas -- da 107 em todos os casos). 1926 era a
contagem ANTES de aplicar as 196 linhas Frontier (1926 + 196 = 2122);
o comentario do workflow ja traz 2122 (certo) e o script traz 1926
(defasado). O gate em si nao falha por isso (nao valida os totais),
mas quem le o script espera os numeros errados.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_frontier_matchcall_translation.py, na docstring:
  * "expect: 0 APPLIED / 1926 SKIPPED," -> "0 APPLIED / 2122 SKIPPED,";
  * "the 112 rows where PT reflows \\n vs EN split into 111 SKIP rows
    (pre-existing v1.2 text, already in the ROM since v1.2 -- counted
    and reported, not failed on) and 1 APPLY row (in
    EXCLUDED_GUARD_FAIL below)" -> "the 107 rows where PT reflows \\n
    vs EN -- all 107 SKIP rows (pre-existing v1.2 text, already in
    the ROM since v1.2 -- counted and reported, not failed on)".
    A clausula do "1 APPLY row" cai: com 0 APPLIED no gate, as 107
    sao todas SKIP (a contagem "so-SKIP" e "todas as linhas" dao o
    mesmo 107).
A secao "Outcome on the v1.5 TSV" (1926 rows already equal + 196
applied) NAO muda: ela descreve a corrida historica da v1.5, nao o
gate -- os numeros de la continuam certos para aquela corrida.

Uso: apply_fix_docstring_gate_frontier_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

FRONTIER_REL = "scripts/apply_frontier_matchcall_translation.py"

# A docstring usa \\n literal (backslash-backslash-n) no texto; as
# constantes sao raw strings para nao confundir com quebra de linha.
OLD_GATE = (
    "script as a verification gate (expect: 0 APPLIED / 1926 SKIPPED,\n"
    "24 protected, 5 excluded)."
)

NEW_GATE = (
    "script as a verification gate (expect: 0 APPLIED / 2122 SKIPPED,\n"
    "24 protected, 5 excluded)."
)

OLD_REFLOW = (
    r"  the 4 excluded $-rows below, and the 112 rows where PT reflows \\n" + "\n"
    r"  vs EN split into 111 SKIP rows (pre-existing v1.2 text, already in" + "\n"
    "  the ROM since v1.2 \u2014 counted and reported, not failed on) and 1\n"
    "  APPLY row (in EXCLUDED_GUARD_FAIL below). The v1.4/v1.5 review\n"
)

NEW_REFLOW = (
    r"  the 4 excluded $-rows below, and the 107 rows where PT reflows \\n" + "\n"
    r"  vs EN -- all 107 SKIP rows (pre-existing v1.2 text, already in" + "\n"
    "  the ROM since v1.2 \u2014 counted and reported, not failed on). The\n"
    "  v1.4/v1.5 review\n"
)

EDITS = [
    (OLD_GATE, NEW_GATE),
    (OLD_REFLOW, NEW_REFLOW),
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


def state(repo):
    text = read_text(repo + "/" + FRONTIER_REL)
    aplicado = (
        all(text.count(new) == 1 for _, new in EDITS)
        and all(text.count(old) == 0 for old, _ in EDITS)
    )
    pendente = (
        all(text.count(old) == 1 for old, _ in EDITS)
        and all(text.count(new) == 0 for _, new in EDITS)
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
            print("SKIP: D-173-023 ja aplicado (gate 2122 SKIP / 107 reflow)")
            return 0
        if pendente:
            print("CHECK: pendente (gate 1926 SKIP / 111+1 reflow)")
            return 1
        fail("estado parcial em %s" % FRONTIER_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-023 ja aplicado (gate 2122 SKIP / 107 reflow)")
        return 0
    if not pendente:
        fail("estado parcial: esperava as 2 ancoras antigas 1x cada em "
             "%s -- nada escrito" % FRONTIER_REL)

    print("mudanca: gate 1926 -> 2122 SKIP; reflow 112 (111+1) -> 107 (todas SKIP)")
    print("sha256 antes (%s): %s" % (FRONTIER_REL, sha256(repo + "/" + FRONTIER_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text
    for old, new in EDITS:
        new_text = new_text.replace(old, new, 1)

    # Auto-verificacao antes de escrever.
    for _, new in EDITS:
        if new_text.count(new) != 1:
            fail("auto-verificacao: texto novo != 1 apos a edicao: %r"
                 % new[:40])
    for old, _ in EDITS:
        if old in new_text:
            fail("auto-verificacao: texto antigo restou: %r" % old[:40])
    # Round-trip: reverter reproduz o original.
    rt = new_text
    for old, new in EDITS:
        rt = rt.replace(new, old, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu em %s" % FRONTIER_REL)

    with open(repo + "/" + FRONTIER_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (FRONTIER_REL, sha256(repo + "/" + FRONTIER_REL)))
    print("APLICADO: D-173-023 -- docstring do gate Frontier (2122 / 107)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
