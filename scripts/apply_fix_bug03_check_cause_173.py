#!/usr/bin/env python3
r"""Correcao D-173-015 (BAIXO) -- check_cause delimitado a DoMonFrontSpriteAnimation (F2-03).

O que estava errado (dossie F2-03): em apply_fix_bug03_charmander_loop_173.py,
a funcao check_cause testa if "StartSpriteAnim(sprite, 1);" not in pokemon
-- uma busca por substring no arquivo inteiro. A string ocorre 2x em
src/pokemon.c no pin: DoMonFrontSpriteAnimation (pin:6884) e
PokemonSummaryDoMonAnimation (pin:6905). Se uma arvore futura mudasse o
DoMonFrontSpriteAnimation (ex.: passar a usar sempre SKIP_FRONT_ANIM, ou
nao chamar StartSpriteAnim para o mon da intro) mas mantivesse a mesma
linha no PokemonSummaryDoMonAnimation, a pre-condicao passaria e o fix
seria aplicado sem efeito -- a guarda animNum == 1 do helper nunca
dispararia e o Charmander continuaria parado, sem nenhum erro.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_fix_bug03_charmander_loop_173.py, em check_cause, extrair
o corpo de DoMonFrontSpriteAnimation (da assinatura ate o } de
fechamento) e exigir "StartSpriteAnim(sprite, 1);" dentro dele, com a
mesma mensagem de erro de antes. A assinatura ausente tambem falha
alto, com mensagem propria.

Uso: apply_fix_bug03_check_cause_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173015_173"

BUG03_REL = "scripts/apply_fix_bug03_charmander_loop_173.py"

OLD_CHECK = (
    '    pokemon = read_text(root, POKEMON_REL)\n'
    '    if "StartSpriteAnim(sprite, 1);" not in pokemon:\n'
    '        fail("DoMonFrontSpriteAnimation nao da StartSpriteAnim(sprite, "\n'
    '             "1) em %s" % POKEMON_REL)\n'
)

NEW_CHECK = (
    '    pokemon = read_text(root, POKEMON_REL)\n'
    '    # @@MARKER@@: delimitar o teste ao corpo de DoMonFrontSpriteAnimation --\n'
    '    # a linha tambem ocorre em PokemonSummaryDoMonAnimation e um teste\n'
    '    # no arquivo inteiro aceitaria uma arvore em que a intro nao chama\n'
    '    # StartSpriteAnim(sprite, 1) (o fix aplicaria sem efeito).\n'
    '    if "void DoMonFrontSpriteAnimation(" not in pokemon:\n'
    '        fail("DoMonFrontSpriteAnimation ausente em %s" % POKEMON_REL)\n'
    '    _do_mon_body = pokemon.split("void DoMonFrontSpriteAnimation(", 1)[1].split("\\n}\\n", 1)[0]\n'
    '    if "StartSpriteAnim(sprite, 1);" not in _do_mon_body:\n'
    '        fail("DoMonFrontSpriteAnimation nao da StartSpriteAnim(sprite, "\n'
    '             "1) em %s" % POKEMON_REL)\n'
).replace("@@MARKER@@", MARKER)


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
    text = read_text(repo + "/" + BUG03_REL)
    aplicado = (
        text.count(MARKER) == 1
        and text.count(NEW_CHECK) == 1
        and text.count(OLD_CHECK) == 0
    )
    pendente = (
        text.count(MARKER) == 0
        and text.count(OLD_CHECK) == 1
        and text.count(NEW_CHECK) == 0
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
            print("SKIP: D-173-015 ja aplicado (check_cause delimitado)")
            return 0
        if pendente:
            print("CHECK: pendente (check_cause testa o arquivo inteiro)")
            return 1
        fail("estado parcial em %s" % BUG03_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-015 ja aplicado (check_cause delimitado)")
        return 0
    if not pendente:
        fail("estado parcial: esperava o teste de StartSpriteAnim 1x em "
             "%s -- nada escrito" % BUG03_REL)

    print("mudanca: check_cause extrai o corpo de DoMonFrontSpriteAnimation "
          "e testa dentro dele")
    print("sha256 antes (%s): %s" % (BUG03_REL, sha256(repo + "/" + BUG03_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_CHECK, NEW_CHECK, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count(NEW_CHECK) != 1:
        fail("auto-verificacao: texto novo != 1 apos a edicao")
    if OLD_CHECK in new_text:
        fail("auto-verificacao: texto antigo restou")
    # Round-trip: reverter reproduz o original.
    if new_text.replace(NEW_CHECK, OLD_CHECK, 1) != text:
        fail("auto-verificacao: round-trip divergiu em %s" % BUG03_REL)

    with open(repo + "/" + BUG03_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (BUG03_REL, sha256(repo + "/" + BUG03_REL)))
    print("APLICADO: D-173-015 -- check_cause delimitado a DoMonFrontSpriteAnimation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
