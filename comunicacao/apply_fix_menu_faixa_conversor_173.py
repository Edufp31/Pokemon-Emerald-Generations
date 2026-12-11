#!/usr/bin/env python3
r"""Correcao D-173-007 (MEDIO) -- metade do conversor da faixa do menu (F1-04).

O que estava errado (dossie F1-04): na main, apply_edu_title_v06.py ja
esta na versao NOVA do fix (espera 30848 bytes), mas
convert_title_v06_assets.py continua totalmente ANTIGO -- ainda
flatten_tile_rows=(4, 5, 6, 7, 8, 9). O Lote 2-B aplicou so a metade
"apply script" do patch do fix. Consequencias: (1) se alguem re-rodar
o conversor, ele regenera a arte ANTIGA (431 tiles) e o
apply_edu_title_v06.py aborta no check de 30848 bytes -- a cadeia
quebra; (2) o proprio script do fix, se rodado na main, recusa-se a
rodar ("Partial state" -- marcador num so dos dois arquivos).

O que faz (correcao no script gerador, nao na arvore): em
scripts/convert_title_v06_assets.py, aplica a metade do conversor do
fix -- exatamente os textos CONVERTER_CALL_NEW + CONVERTER_DOC_NEW que
o proprio apply_fix_menu_bg_faixa_173.py escreveria:
  * a chamada do menu passa a flatten ONLY rows 4, 5, 8, 9 (com o
    comentario explicando por que as linhas 6-7 nunca podem ser
    achatadas);
  * a docstring de convert_background ganha a licao do Bug 1.
Nada mais muda no conversor: TITLE_V06/OUT/inputs sao do D-173-003.

Interacao com o D-173-003: os dois consertos tocam
convert_title_v06_assets.py, mas em ancoras disjuntas (o D-173-003,
as definicoes TITLE_V06/OUT e o cabecalho da docstring; este, a
chamada do menu e a docstring de convert_background). Compoem em
qualquer ordem -- a bateria testa as duas. Depois deste conserto, o
script da faixa nao pode mais rodar: a chamada que ele procura
(CONVERTER_CALL_OLD, linhas 4-9) ja nao existe -- ele falha alto
como desenhado, e o check_state dele tambem abortaria ("Partial
state": o marcador passa a existir no conversor mas nao no apply
script). Isso e o comportamento certo: este conserto E a metade do
conversor do fix, aplicada direto; o script da faixa e um one-shot ja
consumido (a arte corrigida ja esta instalada -- Opcao B).

Uso: apply_fix_menu_faixa_conversor_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_MENU_FAIXA_173"

CONV_REL = "scripts/convert_title_v06_assets.py"

# --- chamada do menu: texto antigo (1.7.2) e novo (fix da faixa) -------
# Copiados verbatim de apply_fix_menu_bg_faixa_173.py (CONVERTER_CALL_OLD
# / CONVERTER_CALL_NEW) -- este script aplica a metade do conversor
# daquele fix, direto no conversor.
OLD_CALL = (
    "    convert_background(\n"
    '        "edu_v06_menu_bg",\n'
    '        TITLE_V06 / "menu" / "menu_principal_fundo_gba_240x160.png",\n'
    "        reserved=set(range(32, 48)) | set(range(240, 256)),\n"
    "        max_tiles=512, report=report,\n"
    "        # Tile rows 4-9, cols 2-27 sit behind the opaque save-info /\n"
    "        # menu-item windows (WIN2 rows 4-9 with a save; WIN0 rows 4-5\n"
    "        # and WIN1 rows 8-9 without one). See convert_background doc.\n"
    "        flatten_tile_rows=(4, 5, 6, 7, 8, 9))\n"
)

NEW_CALL = (
    "    convert_background(\n"
    '        "edu_v06_menu_bg",\n'
    '        TITLE_V06 / "menu" / "menu_principal_fundo_gba_240x160.png",\n'
    "        reserved=set(range(32, 48)) | set(range(240, 256)),\n"
    "        max_tiles=512, report=report,\n"
    "        # [EDU_FIX_MENU_FAIXA_173] Bug 1 (1.7.3): flatten ONLY tile\n"
    "        # rows 4, 5, 8, 9, cols 2-27 -- the rows covered by a menu\n"
    "        # window in BOTH states (WIN0 rows 4-5 + WIN1 rows 8-9\n"
    "        # without a save; WIN2 rows 4-9 with one). Rows 6-7 MUST\n"
    "        # keep their art: they are exposed below OPCOES in the\n"
    "        # menu without a save and visible during the 90-frame fly\n"
    "        # intro, when no window is drawn yet. Flattening 4-9 (the\n"
    "        # 1.7.2 call) put a 6-stripe band behind Rayquaza / PRESS\n"
    "        # START and below OPCOES. 482 tiles, VRAM 0x0000-0x7880.\n"
    "        flatten_tile_rows=(4, 5, 8, 9))\n"
)

OLD_DOC = (
    "    flatten_tile_rows: tile rows (0-19) whose columns 2-27 are replaced\n"
    "    by a flat tile of the row's margin-average colour. Used for the menu\n"
    "    background: those rectangles sit behind the opaque BG0 menu windows\n"
    "    (save info / menu items, MENU_LEFT 2, MENU_WIDTH 26), so their art\n"
    "    is never visible once the menu text is drawn -- flattening them is\n"
    "    what brings the photographic menu art under the 512-tile ceiling\n"
    "    imposed by the BG0 windows at charbase 2 (0x8000). The flat colour\n"
    "    is the row's own margin average, so the bands still read as sky/sea\n"
    "    during the fly intro, when the windows are not drawn yet.\n"
)

NEW_DOC = (
    "    flatten_tile_rows: tile rows (0-19) whose columns 2-27 are replaced\n"
    "    by a flat tile of the row's margin-average colour. Used for the menu\n"
    "    background: those rectangles sit behind the opaque BG0 menu windows\n"
    "    (save info / menu items, MENU_LEFT 2, MENU_WIDTH 26), so their art\n"
    "    is never visible once the menu text is drawn -- flattening them is\n"
    "    what brings the photographic menu art under the 512-tile ceiling\n"
    "    imposed by the BG0 windows at charbase 2 (0x8000).\n"
    "    BUG 1 (1.7.3, EDU_FIX_MENU_FAIXA_173): only rows covered by a\n"
    "    window in EVERY state may be flattened -- rows 4, 5, 8, 9\n"
    "    (WIN0 rows 4-5 + WIN1 rows 8-9 without a save; WIN2 rows 4-9\n"
    "    with one). NEVER flatten rows 6-7: they are exposed below\n"
    "    OPCOES in the menu without a save, and during the 90-frame fly\n"
    "    intro no window is drawn at all, so any flattened row shows\n"
    "    as a stripe behind Rayquaza / PRESS START. Flattening 4-9\n"
    "    (the 1.7.2 call) did exactly that. With rows 4, 5, 8, 9 the\n"
    "    menu art is 482 tiles; unflattened it is 582 and breaks the\n"
    "    ceiling (flip dedup, palette cuts and blurring were all\n"
    "    measured and give no usable saving on this art).\n"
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
    text = read_text(repo + "/" + CONV_REL)
    aplicado = (
        text.count(MARKER) == 2
        and text.count(NEW_CALL) == 1
        and text.count(NEW_DOC) == 1
        and text.count(OLD_CALL) == 0
        and text.count(OLD_DOC) == 0
        and text.count("flatten_tile_rows=(4, 5, 8, 9)") == 1
        and text.count("flatten_tile_rows=(4, 5, 6, 7, 8, 9)") == 0
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_CALL) == 1
        and text.count(OLD_DOC) == 1
        and text.count(NEW_CALL) == 0
        and text.count(NEW_DOC) == 0
        and text.count("flatten_tile_rows=(4, 5, 6, 7, 8, 9)") == 1
        and text.count("flatten_tile_rows=(4, 5, 8, 9)") == 0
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
            print("SKIP: D-173-007 ja aplicado (conversor achata 4, 5, 8, 9)")
            return 0
        if pendente:
            print("CHECK: pendente (conversor ainda achata 4-9)")
            return 1
        fail("estado parcial em %s" % CONV_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-007 ja aplicado (conversor achata 4, 5, 8, 9)")
        return 0
    if not pendente:
        fail("estado parcial: esperava a chamada do menu antiga 1x e a "
             "docstring antiga 1x em %s -- nada escrito" % CONV_REL)

    print("mudanca: chamada do menu flatten (4, 5, 6, 7, 8, 9) -> "
          "(4, 5, 8, 9) + docstring do Bug 1")
    print("sha256 antes (%s): %s" % (CONV_REL, sha256(repo + "/" + CONV_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_CALL, NEW_CALL, 1)
    new_text = new_text.replace(OLD_DOC, NEW_DOC, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 2:
        fail("auto-verificacao: marcador != 2 apos a edicao")
    if new_text.count(NEW_CALL) != 1 or new_text.count(NEW_DOC) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    for bad in (OLD_CALL, OLD_DOC, "flatten_tile_rows=(4, 5, 6, 7, 8, 9)"):
        if bad in new_text:
            fail("auto-verificacao: texto antigo restou: %r" % bad[:40])
    # Round-trip: reverter reproduz o original.
    rt = new_text.replace(NEW_CALL, OLD_CALL, 1)
    rt = rt.replace(NEW_DOC, OLD_DOC, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu em %s" % CONV_REL)

    with open(repo + "/" + CONV_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (CONV_REL, sha256(repo + "/" + CONV_REL)))
    print("APLICADO: D-173-007 -- metade do conversor (flatten 4, 5, 8, 9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
