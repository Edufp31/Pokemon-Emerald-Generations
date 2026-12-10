#!/usr/bin/env python3
r"""Correcao D-19-019 (BAIXO) -- FADA na posicao numerica na busca HGSS.

O que estava errado (dossie D-19-019, FN-06): no HGSS -- o dex ATIVO
(HGSS_DEX TRUE) -- a entrada FADA fica por ultimo, depois de DARK,
porque a F1 so desembrulha a entrada #ifdef que ja la estava no fim;
em src/pokedex.c (inativo) a F1 insere FADA entre STEEL e FIRE
(posicao numerica 9). As duas listas do HGSS continuam paralelas
entre si (options e ids com FADA no fim), por isso a busca funciona
-- e so inconsistencia visual entre as duas UIs.

O que faz (script de cadeia novo, corre DEPOIS da F1): em
src/pokedex_plus_hgss.c, move a entrada FADA de depois de DARK para
entre STEEL e FIRE nas duas tabelas (sDexSearchTypeOptions e
sDexSearchTypeIds), mantendo os tamanhos que a F1 ja ajustou (+2 e
+1). Verificacao propria: depois de aplicado, a sequencia de tipos
das duas tabelas tem de ser identica e FADA tem de estar logo a
seguir a STEEL nas duas.

Ancora verificada no pin ff218fc (L3630-3748): nas duas tabelas a
ordem e ... STEEL, FIRE, WATER, GRASS, ELECTRIC, PSYCHIC, ICE,
DRAGON, DARK, #ifdef BATTLE_ENGINE FADA #endif.

Uso: apply_fix_ordem_busca_dex_fada_19.py [--repo DIR] [--check] [--dry-run]
Posicao na cadeia: 1.9, logo depois da F1. Disciplina: fail-high,
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_FIX_D19019_19"

OLD_OPT_PAIR = (
    "    {gText_DexEmptyString, gTypeNames[TYPE_STEEL]},\n"
    "    {gText_DexEmptyString, gTypeNames[TYPE_FIRE]},\n"
)
NEW_OPT_PAIR = (
    "    {gText_DexEmptyString, gTypeNames[TYPE_STEEL]},\n"
    "    {gText_DexEmptyString, gTypeNames[TYPE_FAIRY]}, /* %s: D-19-019 - posicao numerica (9), entre STEEL e FIRE. */\n"
    "    {gText_DexEmptyString, gTypeNames[TYPE_FIRE]},\n" % MARKER
)
OLD_OPT_TAIL = (
    "    {gText_DexEmptyString, gTypeNames[TYPE_DARK]},\n"
    "    {gText_DexEmptyString, gTypeNames[TYPE_FAIRY]},\n"
)
NEW_OPT_TAIL = (
    "    {gText_DexEmptyString, gTypeNames[TYPE_DARK]},\n"
)
OLD_IDS_PAIR = "    TYPE_STEEL,\n    TYPE_FIRE,\n"
NEW_IDS_PAIR = "    TYPE_STEEL,\n    TYPE_FAIRY,\n    TYPE_FIRE,\n"
OLD_IDS_TAIL = "    TYPE_DARK,\n    TYPE_FAIRY,\n"
NEW_IDS_TAIL = "    TYPE_DARK,\n"

REL = "src/pokedex_plus_hgss.c"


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


def table_seq(text, start_marker, end_marker, pattern):
    """Sequencia de tipos de uma tabela (entre os marcadores)."""
    a = text.find(start_marker)
    if a < 0:
        fail("tabela %r nao encontrada em %s" % (start_marker[:40], REL))
    b = text.find(end_marker, a)
    if b < 0:
        fail("fim da tabela %r nao encontrado" % start_marker[:40])
    return re.findall(pattern, text[a:b], re.MULTILINE)


def check_parallel(text):
    opts = table_seq(text, "sDexSearchTypeOptions[",
                     "static const u8 sPokedexModes",
                     r"gTypeNames\[(TYPE_[A-Z]+)\]")
    ids = table_seq(text, "sDexSearchTypeIds[",
                    "};", r"^\s+(TYPE_[A-Z]+),$", )
    ids = [t for t in ids if t != "TYPE_NONE"]
    return opts, ids


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    opts, ids = check_parallel(text)

    aplicado = (
        text.count(NEW_OPT_PAIR) == 1 and text.count(OLD_OPT_TAIL) == 0
        and text.count(NEW_IDS_PAIR) == 1 and text.count(OLD_IDS_TAIL) == 0
        and text.count(MARKER) == 1 and opts == ids
        and opts.index("TYPE_FAIRY") == opts.index("TYPE_STEEL") + 1
    )
    pendente = (
        text.count(OLD_OPT_PAIR) == 1 and text.count(OLD_OPT_TAIL) == 1
        and text.count(OLD_IDS_PAIR) == 1 and text.count(OLD_IDS_TAIL) == 1
        and text.count(MARKER) == 0 and opts == ids
        and opts[-1] == "TYPE_FAIRY"
    )

    if args.check:
        if aplicado:
            print("SKIP: D-19-019 ja aplicado (FADA entre STEEL e FIRE)")
            return 0
        if pendente:
            print("CHECK: pendente (FADA por ultimo, depois de DARK)")
            return 1
        fail("estado parcial em %s (tabelas fora do esperado ou nao "
             "paralelas: options=%s ids=%s)" % (REL, opts, ids))
        return 1

    if aplicado:
        print("SKIP: D-19-019 ja aplicado (FADA entre STEEL e FIRE)")
        return 0
    if not pendente:
        fail("estado parcial: as tabelas de busca nao estao no estado "
             "esperado (FADA no fim, paralelas) -- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: FADA de depois de DARK para entre STEEL e FIRE "
          "(2 tabelas)")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_OPT_PAIR, NEW_OPT_PAIR, 1)
    new_text = new_text.replace(OLD_OPT_TAIL, NEW_OPT_TAIL, 1)
    new_text = new_text.replace(OLD_IDS_PAIR, NEW_IDS_PAIR, 1)
    new_text = new_text.replace(OLD_IDS_TAIL, NEW_IDS_TAIL, 1)

    opts2, ids2 = check_parallel(new_text)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if opts2 != ids2 or opts2.index("TYPE_FAIRY") != opts2.index("TYPE_STEEL") + 1:
        fail("auto-verificacao: tabelas nao paralelas apos a edicao "
             "(options=%s ids=%s)" % (opts2, ids2))
    if len(opts2) != len(opts):
        fail("auto-verificacao: tamanho das tabelas mudou (%d -> %d)"
             % (len(opts), len(opts2)))
    rt = new_text.replace(NEW_OPT_PAIR, OLD_OPT_PAIR, 1)
    rt = rt.replace(NEW_OPT_TAIL, OLD_OPT_TAIL, 1)
    rt = rt.replace(NEW_IDS_PAIR, OLD_IDS_PAIR, 1)
    rt = rt.replace(NEW_IDS_TAIL, OLD_IDS_TAIL, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-019 -- FADA entre STEEL e FIRE na busca HGSS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
