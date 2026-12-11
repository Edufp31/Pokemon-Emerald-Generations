#!/usr/bin/env python3
r"""Correcao D-173-012 (BAIXO) -- rollback do script da faixa cobre qualquer excecao (F1-06).

O que estava errado (dossie F1-06): o rollback de
apply_fix_menu_bg_faixa_173.py (linhas 601-607, except SystemExit no
patch()) so dispara para SystemExit. Depois que os dois scripts ja
foram reescritos e o conversor ja rodou, verify_regenerated() /
verify_report() podem levantar excecoes que NAO sao SystemExit --
ValueError de json.loads se assets_report.json estiver corrompido,
FileNotFoundError se edu_v06_menu_bg.png faltar. Nesse caso o except
SystemExit nao dispara, o backup em tempfile.mkdtemp e apagado no
finally, e a arvore fica com scripts remendados + assets regenerados
+ assets instalados antigos -- e a proxima execucao recusa-se a
continuar ("Partial/corrupt state" em check_state()), exigindo reparo
manual. O gatilho e improvavel (report corrompido), mas o rollback
promete restaurar e nao restaura nesse caminho.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_fix_menu_bg_faixa_173.py, trocar except SystemExit:
por except Exception: (mantendo o raise no fim), no patch(). O
rollback passa a restaurar os dois scripts e o diretorio de assets
para qualquer excecao levantada depois do backup -- inclusive as de
verify_regenerated()/verify_report(). O raise re-levanta a excecao
original, entao o comportamento visivel (mensagem + exit != 0) nao
muda; so o estado deixado para tras fica consistente.

Uso: apply_fix_menu_faixa_rollback_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173012_173"

FAIXA_REL = "scripts/apply_fix_menu_bg_faixa_173.py"

OLD_EXCEPT = (
    "    except SystemExit:\n"
    "        # Roll back the two scripts and the assets directory.\n"
    "        write_text(CONVERTER, conv_text)\n"
    "        write_text(APPLY_TITLE, appl_text)\n"
    "        restore_assets(snapshot_assets_backup(backup), backup)\n"
    "        raise\n"
)

NEW_EXCEPT = (
    "    except Exception:  # %s: o rollback cobria so SystemExit;\n"
    "        # ValueError (JSON do report corrompido) / FileNotFoundError\n"
    "        # (render PNG ausente) em verify_regenerated()/verify_report()\n"
    "        # deixavam estado parcial sem backup. Cobre qualquer excecao\n"
    "        # (o raise no fim re-levanta a original).\n"
    "        # Roll back the two scripts and the assets directory.\n"
    "        write_text(CONVERTER, conv_text)\n"
    "        write_text(APPLY_TITLE, appl_text)\n"
    "        restore_assets(snapshot_assets_backup(backup), backup)\n"
    "        raise\n"
) % MARKER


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
        text.count(MARKER) == 1
        and text.count(NEW_EXCEPT) == 1
        and text.count(OLD_EXCEPT) == 0
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_EXCEPT) == 1
        and text.count(NEW_EXCEPT) == 0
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
            print("SKIP: D-173-012 ja aplicado (rollback cobre Exception)")
            return 0
        if pendente:
            print("CHECK: pendente (rollback cobre so SystemExit)")
            return 1
        fail("estado parcial em %s" % FAIXA_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-012 ja aplicado (rollback cobre Exception)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o bloco except SystemExit 1x em "
             "%s -- nada escrito" % FAIXA_REL)

    print("mudanca: except SystemExit: -> except Exception: no patch() "
          "(rollback da faixa)")
    print("sha256 antes (%s): %s" % (FAIXA_REL, sha256(repo + "/" + FAIXA_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_EXCEPT, NEW_EXCEPT, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(NEW_EXCEPT) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    if OLD_EXCEPT in new_text:
        fail("auto-verificacao: texto antigo restou")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW_EXCEPT, OLD_EXCEPT, 1) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % FAIXA_REL)

    with open(repo + "/" + FAIXA_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (FAIXA_REL, sha256(repo + "/" + FAIXA_REL)))
    print("APLICADO: D-173-012 -- rollback da faixa cobre Exception")
    return 0


if __name__ == "__main__":
    sys.exit(main())
