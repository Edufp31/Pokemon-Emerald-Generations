#!/usr/bin/env python3
r"""Correcao D-19-025 (BAIXO) -- statics da tela de conquistas para EWRAM.

O que estava errado (dossie D-19-025, SM-06): 4 statics sem
inicializador em escopo de arquivo em src/achievements_screen.c --
sAchievementsTitleBuffer[24] (24 B), sAchievementsListTaskId (1 B),
sAchievementsListScroll (2 B), sAchievementsListRow (2 B) = 29 B de
.bss, que cai na IWRAM (32 KB, 1.332 B livres -> 1.303 B). O proprio
script comenta que ".bss cai na IWRAM (32 KB, ja no limite)" e usou
EWRAM_DATA para os arrays grandes, mas deixou estes 4 em .bss.

O que faz (correcao no script gerador): em
scripts/apply_conquistas_tela_19.py, prefixa cada uma das 4
declaracoes com EWRAM_DATA (mesmo padrao dos arrays da mesma tela).
Custo: 0 B de IWRAM, +29 B de EWRAM (256 KB, folga ampla).

Uso: apply_fix_ewram_tela_conquistas_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

REL = "scripts/apply_conquistas_tela_19.py"

EDITS = [
    ("static u8 sAchievementsTitleBuffer[24];",
     "EWRAM_DATA static u8 sAchievementsTitleBuffer[24];"),
    ("static u8 sAchievementsListTaskId;",
     "EWRAM_DATA static u8 sAchievementsListTaskId;"),
    ("static u16 sAchievementsListScroll;",
     "EWRAM_DATA static u16 sAchievementsListScroll;"),
    ("static u16 sAchievementsListRow;",
     "EWRAM_DATA static u16 sAchievementsListRow;"),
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


def line_count(text, line):
    """Quantas linhas sao exatamente `line` (sem indentacao extra).
    Nao basta `text.count(old)`: `old` ("static u8 ...") e substring
    de `new` ("EWRAM_DATA static u8 ...") e contaria sempre."""
    return sum(1 for l in text.splitlines() if l == line)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    aplicado = all(line_count(text, new) == 1 and line_count(text, old) == 0
                   for old, new in EDITS)
    pendente = all(line_count(text, old) == 1 and line_count(text, new) == 0
                   for old, new in EDITS)

    if args.check:
        if aplicado:
            print("SKIP: D-19-025 ja aplicado (4 statics em EWRAM)")
            return 0
        if pendente:
            print("CHECK: pendente (4 statics em .bss/IWRAM)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-025 ja aplicado (4 statics em EWRAM)")
        return 0
    if not pendente:
        fail("estado parcial: os statics nao estao no estado esperado "
             "-- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: EWRAM_DATA nos 4 statics da tela de conquistas (29 B)")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text
    for old, new in EDITS:
        if line_count(new_text, old) != 1:
            fail("auto-verificacao: ancora %r ocorre %d vezes (esperava 1)"
                 % (old[:40], line_count(new_text, old)))
        new_text = new_text.replace(old, new, 1)

    for old, new in EDITS:
        if line_count(new_text, new) != 1 or line_count(new_text, old) != 0:
            fail("auto-verificacao: static fora do esperado apos a edicao")
    rt = new_text
    for old, new in EDITS:
        rt = rt.replace(new, old, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-025 -- 4 statics da tela de conquistas em EWRAM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
