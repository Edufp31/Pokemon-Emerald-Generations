#!/usr/bin/env python3
r"""Correcao D-173-003 (ALTO) -- caminhos do script da faixa do menu (F1-02).

O que estava errado (dossie F1-02): apply_fix_menu_bg_faixa_173.py nao
roda a partir do layout commitado. O script vive em <root>/scripts/,
mas PROJECT_ROOT resolvia um nivel ACIMA da raiz do repo
(SCRIPT_DIR.parent.parent) e os caminhos apontavam para um diretorio
title-v06/ que nao existe (so existe assets/title-v06/, com os assets,
sem scripts/ nem menu/). O proprio conversor tinha o mesmo defeito
(TITLE_V06 = parent.parent). Qualquer tentativa de rodar o script
(inclusive --dry-run) morria em check_preconditions ("Menu source art
not found"), sem escrever nada.

O que faz (correcao nos dois scripts geradores, nao na arvore):
1. scripts/apply_fix_menu_bg_faixa_173.py:
   - PROJECT_ROOT = SCRIPT_DIR.parent.parent -> SCRIPT_DIR.parent;
   - title-v06/scripts/... -> scripts/... (CONVERTER e APPLY_TITLE);
   - title-v06/assets -> assets/title-v06 (ASSETS_DIR);
   - MENU_SRC_PNG -> assets/title-v06/menu/menu_principal_fundo_gba_240x160.png;
   - as 4 mencoes de caminho na docstring e o print de rollback passam
     para os caminhos novos; nota nas precondicoes sobre o PNG-fonte.
2. scripts/convert_title_v06_assets.py (mesmos caminhos, alinhados):
   - TITLE_V06 = parent.parent -> parent / "assets" / "title-v06"
     (o nome e mantido: TITLE_V06 passa a SER o diretorio title-v06);
   - OUT = TITLE_V06 / "assets" -> OUT = TITLE_V06 (os outputs ja vao
     para assets/title-v06); com isso TODOS os inputs do conversor
     (title_screen_gba_240x160.png, menu/..., press-start.png, logo.png)
     resolvem para assets/title-v06/... sem tocar nenhuma linha de
     input -- e o texto da chamada do menu (CONVERTER_CALL_OLD/NEW do
     script da faixa) continua byte-identico, ou seja, as ancoras do
     script da faixa e do conserto D-173-007 continuam valendo;
   - as 2 linhas do cabecalho da docstring (Inputs/Outputs) passam
     para assets/title-v06/.

Ressalva honesta: o PNG-fonte menu_principal_fundo_gba_240x160.png
NAO existe no repo (busca em 795ff46, na main e no workspace inteiro)
-- so existe o render edu_v06_menu_bg.png. O script da faixa continua
fail-high se ele faltar (check_preconditions ja faz isso); este
conserto so conserta os caminhos, nao cria o PNG. Sem o PNG-fonte, nem
o script corrigido consegue regenerar a arte -- e preciso commita-lo
(ou documentar o worktree title-v06/ onde vive). O caminho de
fallback do gbagfx (PROJECT_ROOT / "title-fix-256color" / ...) tambem
passa a resolver dentro do repo (antes resolvia um nivel acima).

Interacao com o D-173-007: os dois consertos tocam
convert_title_v06_assets.py, mas em ancoras disjuntas (este, as
definicoes TITLE_V06/OUT e o cabecalho; o D-173-007, a chamada do
menu e a docstring de convert_background). Compoem em qualquer ordem.
Depois do D-173-007, a chamada do menu ja tem as linhas novas
(4, 5, 8, 9): o script da faixa, que espera a chamada antiga, falha
alto como desenhado (o D-173-007 e a metade do conversor do proprio
fix, aplicada direto) -- ver RELATORIO-CORRECOES.md.

Uso: apply_fix_menu_faixa_caminhos_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173003_173"

FAIXA_REL = "scripts/apply_fix_menu_bg_faixa_173.py"
CONV_REL = "scripts/convert_title_v06_assets.py"

# --- script da faixa: bloco de constantes de caminho -------------------
OLD_PATHS = (
    "SCRIPT_DIR = Path(__file__).resolve().parent\n"
    "PROJECT_ROOT = SCRIPT_DIR.parent.parent\n"
    'CONVERTER = PROJECT_ROOT / "title-v06" / "scripts" / "convert_title_v06_assets.py"\n'
    'APPLY_TITLE = PROJECT_ROOT / "title-v06" / "scripts" / "apply_edu_title_v06.py"\n'
    'ASSETS_DIR = PROJECT_ROOT / "title-v06" / "assets"\n'
    'MENU_SRC_PNG = (PROJECT_ROOT / "title-v06" / "menu"\n'
    '                / "menu_principal_fundo_gba_240x160.png")\n'
)

NEW_PATHS = (
    "SCRIPT_DIR = Path(__file__).resolve().parent\n"
    "PROJECT_ROOT = SCRIPT_DIR.parent  # %s: o script vive em <root>/scripts\n"
    'CONVERTER = PROJECT_ROOT / "scripts" / "convert_title_v06_assets.py"\n'
    'APPLY_TITLE = PROJECT_ROOT / "scripts" / "apply_edu_title_v06.py"\n'
    'ASSETS_DIR = PROJECT_ROOT / "assets" / "title-v06"\n'
    'MENU_SRC_PNG = (PROJECT_ROOT / "assets" / "title-v06" / "menu"\n'
    '                / "menu_principal_fundo_gba_240x160.png")\n'
) % MARKER

# --- script da faixa: mencoes de caminho na docstring / prints --------
DOC_EDITS = [
    ("(``title-v06/scripts/convert_title_v06_assets.py``) flattened tile rows",
     "(``scripts/convert_title_v06_assets.py``) flattened tile rows"),
    ("1. ``title-v06/scripts/convert_title_v06_assets.py`` -- the menu call",
     "1. ``scripts/convert_title_v06_assets.py`` -- the menu call"),
    ("2. Regenerates ``title-v06/assets/`` with the converter. Measured",
     "2. Regenerates ``assets/title-v06/`` with the converter. Measured"),
    ("3. ``title-v06/scripts/apply_edu_title_v06.py`` -- the expected",
     "3. ``scripts/apply_edu_title_v06.py`` -- the expected"),
    ('"[ROLLBACK] title-v06/assets restored from backup"',
     '"[ROLLBACK] assets/title-v06 restored from backup"'),
]

# Nota sobre o PNG-fonte ausente, inserida nas precondicoes da docstring.
OLD_PRECOND_TAIL = (
    "  * All replacements are computed first; the assets directory is\n"
    "    backed up before regeneration and restored on failure.\n"
)

NEW_PRECOND_TAIL = (
    "  * All replacements are computed first; the assets directory is\n"
    "    backed up before regeneration and restored on failure.\n"
    "  * %s: the menu source PNG (menu_principal_fundo_gba_240x160.png)\n"
    "    is NOT in the repo -- only the render edu_v06_menu_bg.png is.\n"
    "    Until it is committed under assets/title-v06/menu/,\n"
    "    check_preconditions still fails high (\"Menu source art not\n"
    "    found\") and regeneration from the repo is impossible; the\n"
    "    corrected art in assets/ stays the installed one (Option B).\n"
) % MARKER

# --- conversor: TITLE_V06 / OUT / cabecalho -----------------------------
OLD_TITLE = 'TITLE_V06 = Path(__file__).resolve().parent.parent\n'
NEW_TITLE = (
    'TITLE_V06 = Path(__file__).resolve().parent / "assets" / "title-v06"  # %s\n'
    % MARKER
)
OLD_OUT = 'OUT = TITLE_V06 / "assets"\n'
NEW_OUT = 'OUT = TITLE_V06  # %s: TITLE_V06 ja e assets/title-v06\n' % MARKER

CONV_DOC_EDITS = [
    ("Inputs (workspace/pokemon-emerald-generations/title-v06/):",
     "Inputs (assets/title-v06/ in the repo):"),
    ("Outputs (title-v06/assets/, raw + LZ77-compressed",
     "Outputs (assets/title-v06/, raw + LZ77-compressed"),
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
    faixa = read_text(repo + "/" + FAIXA_REL)
    conv = read_text(repo + "/" + CONV_REL)

    aplicado = (
        # O marcador aparece 2x na faixa (constantes + nota da docstring)
        # e 2x no conversor (TITLE_V06 + OUT).
        faixa.count(MARKER) == 2
        and conv.count(MARKER) == 2
        and faixa.count(NEW_PATHS) == 1
        and faixa.count(OLD_PATHS) == 0
        and conv.count(NEW_TITLE) == 1
        and conv.count(OLD_TITLE) == 0
        and conv.count(NEW_OUT) == 1
        and conv.count(OLD_OUT) == 0
        # NEW_PRECOND_TAIL comeca com OLD_PRECOND_TAIL: detectar pela
        # linha da nota (o marcador sozinho nao basta, ele esta tambem
        # no bloco de constantes).
        and faixa.count("is NOT in the repo -- only the render edu_v06_menu_bg.png is.") == 1
        and all(faixa.count(new) == 1 and faixa.count(old) == 0
                for old, new in DOC_EDITS)
        and all(conv.count(new) == 1 and conv.count(old) == 0
                for old, new in CONV_DOC_EDITS)
    )
    pendente = (
        faixa.count(MARKER) == 0
        and conv.count(MARKER) == 0
        and faixa.count(OLD_PATHS) == 1
        and faixa.count(NEW_PATHS) == 0
        and conv.count(OLD_TITLE) == 1
        and conv.count(NEW_TITLE) == 0
        and conv.count(OLD_OUT) == 1
        and conv.count(NEW_OUT) == 0
        and faixa.count(OLD_PRECOND_TAIL) == 1
        and faixa.count("is NOT in the repo -- only the render edu_v06_menu_bg.png is.") == 0
        and all(faixa.count(old) == 1 and faixa.count(new) == 0
                for old, new in DOC_EDITS)
        and all(conv.count(old) == 1 and conv.count(new) == 0
                for old, new in CONV_DOC_EDITS)
    )
    return aplicado, pendente, faixa, conv


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, faixa, conv = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-173-003 ja aplicado (caminhos da faixa + conversor)")
            return 0
        if pendente:
            print("CHECK: pendente (PROJECT_ROOT um nivel acima; title-v06/ inexistente)")
            return 1
        fail("estado parcial em %s / %s" % (FAIXA_REL, CONV_REL))
        return 1

    if aplicado:
        print("SKIP: D-173-003 ja aplicado (caminhos da faixa + conversor)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o bloco de caminhos antigo 1x em "
             "%s e TITLE_V06/OUT antigos 1x em %s -- nada escrito"
             % (FAIXA_REL, CONV_REL))

    print("mudanca: PROJECT_ROOT parent.parent -> parent; title-v06/scripts "
          "-> scripts/; title-v06/assets -> assets/title-v06; TITLE_V06 -> "
          "parent/assets/title-v06; OUT -> TITLE_V06")
    print("sha256 antes (%s): %s" % (FAIXA_REL, sha256(repo + "/" + FAIXA_REL)))
    print("sha256 antes (%s): %s" % (CONV_REL, sha256(repo + "/" + CONV_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_faixa = faixa.replace(OLD_PATHS, NEW_PATHS, 1)
    new_faixa = new_faixa.replace(OLD_PRECOND_TAIL, NEW_PRECOND_TAIL, 1)
    for old, new in DOC_EDITS:
        new_faixa = new_faixa.replace(old, new, 1)
    new_conv = conv.replace(OLD_TITLE, NEW_TITLE, 1)
    new_conv = new_conv.replace(OLD_OUT, NEW_OUT, 1)
    for old, new in CONV_DOC_EDITS:
        new_conv = new_conv.replace(old, new, 1)

    # Auto-verificacao antes de escrever.
    # O marcador aparece 2x na faixa (constantes + nota) e 2x no conversor.
    if new_faixa.count(MARKER) != 2 or new_conv.count(MARKER) != 2:
        fail("auto-verificacao: marcador != 2/2 apos a edicao")
    if new_faixa.count(NEW_PATHS) != 1 or new_conv.count(NEW_TITLE) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    for bad in (OLD_PATHS, OLD_TITLE, OLD_OUT, "title-v06/scripts",
                'PROJECT_ROOT / "title-v06"'):
        if bad in new_faixa or bad in new_conv:
            fail("auto-verificacao: texto antigo restou: %r" % bad[:40])
    # Round-trip: reverter reproduz os originais.
    rt_faixa = new_faixa.replace(NEW_PATHS, OLD_PATHS, 1)
    rt_faixa = rt_faixa.replace(NEW_PRECOND_TAIL, OLD_PRECOND_TAIL, 1)
    for old, new in DOC_EDITS:
        rt_faixa = rt_faixa.replace(new, old, 1)
    if rt_faixa != faixa:
        fail("auto-verificacao: round-trip divergiu em %s" % FAIXA_REL)
    rt_conv = new_conv.replace(NEW_TITLE, OLD_TITLE, 1)
    rt_conv = rt_conv.replace(NEW_OUT, OLD_OUT, 1)
    for old, new in CONV_DOC_EDITS:
        rt_conv = rt_conv.replace(new, old, 1)
    if rt_conv != conv:
        fail("auto-verificacao: round-trip divergiu em %s" % CONV_REL)

    with open(repo + "/" + FAIXA_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_faixa)
    with open(repo + "/" + CONV_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_conv)
    print("sha256 depois (%s): %s" % (FAIXA_REL, sha256(repo + "/" + FAIXA_REL)))
    print("sha256 depois (%s): %s" % (CONV_REL, sha256(repo + "/" + CONV_REL)))
    print("APLICADO: D-173-003 -- caminhos da faixa + conversor "
          "(PNG-fonte continua ausente do repo; fail-high mantido)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
