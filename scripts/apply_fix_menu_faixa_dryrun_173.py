#!/usr/bin/env python3
r"""Correcao D-173-013 (BAIXO) -- check_state sem report + dry-run honesto (F1-07).

O que estava errado (dossie F1-07), em apply_fix_menu_bg_faixa_173.py:
(a) check_state() (linha 293) faz (ASSETS_DIR / "assets_report.json")
.read_text() direto: se o marcador estiver presente nos dois scripts
mas o report nao existir, levanta FileNotFoundError (traceback) em vez
do SystemExit com mensagem que o resto do script usa.
(b) O --dry-run promete "write nothing", mas measure_dry_run() chama
ensure_gbagfx(), que pode compilar o gbagfx com make e instala-lo em
/tmp/gbagfx-build/gbagfx, alem de criar um diretorio temporario dentro
de SCRIPT_DIR (mkdtemp(..., dir=SCRIPT_DIR), removido no finally -- mas
fica se o processo morrer no meio).
(c) Se /tmp/gbagfx-build/gbagfx for um diretorio, a linha 345 faz
shutil.rmtree("/tmp/gbagfx-build") -- apaga um caminho compartilhado
em /tmp que outro processo pode estar usando.

O que faz (correcao no script gerador, nao na arvore):
(a) check_state() passa a ler o report com o read_text() do proprio
script, que da SystemExit "Required file not found" -- o mesmo
padrao do resto do script -- em vez do traceback de FileNotFoundError.
(b) A docstring do --dry-run passa a dizer que nada e escrito NO REPO
NEM NOS ASSETS, mas o gbagfx pode ser compilado/instalado em /tmp.
(c) Em ensure_gbagfx(), remover so o caminho exato esperado
(/tmp/gbagfx-build/gbagfx, o diretorio-confusao do fallback do
conversor), sem rmtree do diretorio compartilhado /tmp/gbagfx-build.

Uso: apply_fix_menu_faixa_dryrun_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173013_173"

FAIXA_REL = "scripts/apply_fix_menu_bg_faixa_173.py"

# --- (a) check_state(): ler o report com o read_text() do script -------
OLD_REPORT_READ = (
    '    report_path = ASSETS_DIR / "assets_report.json"\n'
    '    report = json.loads(report_path.read_text(encoding="utf-8"))\n'
)

NEW_REPORT_READ = (
    '    report_path = ASSETS_DIR / "assets_report.json"\n'
    '    # %s: ler com o read_text() do proprio script -- report ausente\n'
    '    # da SystemExit ("Required file not found") em vez do traceback\n'
    '    # de FileNotFoundError que o .read_text() direto levantava.\n'
    '    report = json.loads(read_text(report_path))\n'
) % MARKER

# --- (b) docstring do --dry-run: nada no repo/assets, mas /tmp sim -----
OLD_DRYRUN_DOC = (
    "  --dry-run: verify anchors and measure the fixed tile count (482)\n"
    "  in a temp dir; write nothing.\n"
)

NEW_DRYRUN_DOC = (
    "  --dry-run: verify anchors and measure the fixed tile count (482)\n"
    "  in a temp dir; nothing is written in the repo or the assets --\n"
    "  but gbagfx may still be compiled/installed under /tmp (see\n"
    "  ensure_gbagfx()), and a temp dir is created inside scripts/\n"
    "  and removed afterwards. %s\n"
) % MARKER

# --- (c) ensure_gbagfx(): remover so o caminho exato --------------------
OLD_RMTREE = (
    "        if gbagfx.is_dir():\n"
    '            shutil.rmtree("/tmp/gbagfx-build")\n'
)

NEW_RMTREE = (
    "        if gbagfx.is_dir():\n"
    "            # %s: remover so o caminho exato esperado -- o diretorio\n"
    "            # /tmp/gbagfx-build e compartilhado e outro processo pode\n"
    "            # estar usando-o; nunca rmtree nele.\n"
    "            shutil.rmtree(gbagfx)\n"
) % MARKER

EDITS = [
    (OLD_REPORT_READ, NEW_REPORT_READ),
    (OLD_DRYRUN_DOC, NEW_DRYRUN_DOC),
    (OLD_RMTREE, NEW_RMTREE),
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
    text = read_text(repo + "/" + FAIXA_REL)
    aplicado = (
        text.count(MARKER) == 3
        and all(text.count(new) == 1 for _, new in EDITS)
        and all(text.count(old) == 0 for old, _ in EDITS)
    )
    pendente = (
        text.count(MARKER) == 0
        and all(text.count(old) == 1 for old, _ in EDITS)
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
            print("SKIP: D-173-013 ja aplicado (check_state + dry-run + rmtree)")
            return 0
        if pendente:
            print("CHECK: pendente (report sem tratar; dry-run promete demais; rmtree /tmp)")
            return 1
        fail("estado parcial em %s" % FAIXA_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-013 ja aplicado (check_state + dry-run + rmtree)")
        return 0
    if not pendente:
        fail("estado parcial: esperava as 3 ancoras antigas 1x cada em "
             "%s -- nada escrito" % FAIXA_REL)

    print("mudanca: check_state le report com read_text(); docstring do "
          "--dry-run honesta; rmtree so do caminho exato")
    print("sha256 antes (%s): %s" % (FAIXA_REL, sha256(repo + "/" + FAIXA_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text
    for old, new in EDITS:
        new_text = new_text.replace(old, new, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 3:
        fail("auto-verificacao: marcador != 3 apos a edicao")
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
        fail("auto-verificacao: round-trip divergiu em %s" % FAIXA_REL)

    with open(repo + "/" + FAIXA_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (FAIXA_REL, sha256(repo + "/" + FAIXA_REL)))
    print("APLICADO: D-173-013 -- check_state + dry-run + rmtree da faixa")
    return 0


if __name__ == "__main__":
    sys.exit(main())
