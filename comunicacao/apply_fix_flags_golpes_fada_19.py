#!/usr/bin/env python3
r"""Correcao D-19-010 (MEDIO) + D-19-022 (BAIXO) -- flags dos 3 golpes.

O que estava errado:
- D-19-010 (FG-02): Draining Kiss "makes contact" (Bulbapedia). A F4
  copiou as flags do Giga Drain (EFFECT_ABSORB, sem contato). Sem
  FLAG_MAKES_CONTACT nenhuma habilidade de contato dispara no usuario:
  Static, Flame Body, Poison Point, Cute Charm, Effect Spore.
- D-19-022 (FG-04): Moonblast, Play Rough e Draining Kiss sao afetados
  por King's Rock (10% de flinch com o item equipado; o flinch so
  acontece se .flags & FLAG_KINGS_ROCK_AFFECTED, battle_util.c:3829).
  Dazzling Gleam, Fairy Wind e Disarming Voice JA tem a flag na F4;
  os tres sem ela copiaram precedentes do pin que tambem nao a tem
  (Mist Ball, Aurora Beam, Giga Drain).

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_fada_f4_golpes_novos_19.py, na tabela MOVES, troca as
flags dos 3 golpes (uma so edicao por golpe, ancorada no bloco da
tupla -- as flags de Moonblast e Draining Kiss sao iguais entre si,
por isso a ancora inclui constante + efeito + alvo):
  - Moonblast:     FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED
                   | FLAG_KINGS_ROCK_AFFECTED
  - Play Rough:    FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED
                   | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED
  - Draining Kiss: FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED
                   | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED
A geracao seguinte da cadeia ja escreve as flags certas em
src/data/battle_moves.h.

Uso: apply_fix_flags_golpes_fada_19.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

REL = "scripts/apply_fada_f4_golpes_novos_19.py"

EDITS = [
    ("MOVE_MOONBLAST",
     '    ("MOVE_MOONBLAST", 356, "MOONBLAST", 95, 100, 15, 30,\n'
     '     "EFFECT_SPECIAL_ATTACK_DOWN_HIT", "MOVE_TARGET_SELECTED",\n'
     '     "FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED",\n',
     '    ("MOVE_MOONBLAST", 356, "MOONBLAST", 95, 100, 15, 30,\n'
     '     "EFFECT_SPECIAL_ATTACK_DOWN_HIT", "MOVE_TARGET_SELECTED",\n'
     '     "FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",\n'),
    ("MOVE_PLAY_ROUGH",
     '    ("MOVE_PLAY_ROUGH", 358, "PLAY ROUGH", 90, 90, 10, 10,\n'
     '     "EFFECT_ATTACK_DOWN_HIT", "MOVE_TARGET_SELECTED",\n'
     '     "FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED",\n',
     '    ("MOVE_PLAY_ROUGH", 358, "PLAY ROUGH", 90, 90, 10, 10,\n'
     '     "EFFECT_ATTACK_DOWN_HIT", "MOVE_TARGET_SELECTED",\n'
     '     "FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",\n'),
    ("MOVE_DRAINING_KISS",
     '    ("MOVE_DRAINING_KISS", 359, "DRAINING KISS", 50, 100, 10, 0,\n'
     '     "EFFECT_ABSORB", "MOVE_TARGET_SELECTED",\n'
     '     "FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED",\n',
     '    ("MOVE_DRAINING_KISS", 359, "DRAINING KISS", 50, 100, 10, 0,\n'
     '     "EFFECT_ABSORB", "MOVE_TARGET_SELECTED",\n'
     '     "FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",\n'),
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    aplicado = all(text.count(new) == 1 and text.count(old) == 0
                   for _name, old, new in EDITS)
    pendente = all(text.count(old) == 1 and text.count(new) == 0
                   for _name, old, new in EDITS)

    if args.check:
        if aplicado:
            print("SKIP: D-19-010 + D-19-022 ja aplicados (flags dos 3 golpes)")
            return 0
        if pendente:
            print("CHECK: pendente (flags da F4 sem contato/King's Rock)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-010 + D-19-022 ja aplicados (flags dos 3 golpes)")
        return 0
    if not pendente:
        fail("estado parcial: os blocos das tuplas nao estao no estado "
             "esperado -- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: FLAG_KINGS_ROCK_AFFECTED nos 3 golpes; "
          "FLAG_MAKES_CONTACT em Play Rough (ja tinha) e Draining Kiss")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text
    for _name, old, new in EDITS:
        if new_text.count(old) != 1:
            fail("auto-verificacao: ancora %s ocorre %d vezes (esperava 1)"
                 % (_name, new_text.count(old)))
        new_text = new_text.replace(old, new, 1)

    for _name, old, new in EDITS:
        if new_text.count(new) != 1 or new_text.count(old) != 0:
            fail("auto-verificacao: %s fora do esperado apos a edicao" % _name)
    rt = new_text
    for _name, old, new in EDITS:
        rt = rt.replace(new, old, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-010 + D-19-022 -- flags de Moonblast, Play Rough e Draining Kiss")
    return 0


if __name__ == "__main__":
    sys.exit(main())
