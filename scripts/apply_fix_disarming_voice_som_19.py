#!/usr/bin/env python3
r"""Correcao D-19-009 (MEDIO) -- Disarming Voice fora da tabela de sons.

O que estava errado (dossie D-19-009, FG-01): Disarming Voice e
oficialmente um golpe de som (usa a animacao Move_HYPER_VOICE e
EFFECT_ALWAYS_HIT), mas nao foi incluido em sSoundMovesTable. Nao
existe FLAG_SOUND neste motor -- a unica forma de um golpe ser "de
som" e estar nessa tabela. Resultado: Pokemon com Soundproof (Mr.
Mime, Exploud, Voltorb/Electrode, Loudred) sofrem o golpe, quando
deviam ser imunes. (O bypass de Substitute para golpes de som nao
foi conferido -- ver "Nao verificado" do relatorio.)

O que faz (script de cadeia novo, corre DEPOIS da F4, que cria
MOVE_DISARMING_VOICE): em src/battle_util.c, na tabela
sSoundMovesTable, insere MOVE_DISARMING_VOICE antes de
SOUND_MOVES_END. Ancora verificada no pin ff218fc (L1319-1327):
a tabela tem 2 linhas (Growl..Snore / Uproar..Hyper Voice + END).

Uso: apply_fix_disarming_voice_som_19.py [--repo DIR] [--check] [--dry-run]
Posicao na cadeia: 1.9, logo depois da F4 (MOVE_DISARMING_VOICE so
existe depois dela). Disciplina: fail-high, idempotente (2a = SKIP),
--dry-run de verdade, round-trip antes de escrever. Nao gera BPS,
nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D19009_19"

OLD = (
    "    MOVE_UPROAR, MOVE_METAL_SOUND, MOVE_GRASS_WHISTLE, MOVE_HYPER_VOICE, SOUND_MOVES_END\n"
)
NEW = (
    "    MOVE_UPROAR, MOVE_METAL_SOUND, MOVE_GRASS_WHISTLE, MOVE_HYPER_VOICE,\n"
    "    MOVE_DISARMING_VOICE, SOUND_MOVES_END /* %s: D-19-009 - Disarming Voice e golpe de som (Soundproof bloqueia). */\n" % MARKER
)

REL = "src/battle_util.c"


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
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    aplicado = text.count(NEW) == 1 and text.count("MOVE_DISARMING_VOICE, SOUND_MOVES_END") == 1
    pendente = (text.count(OLD) == 1 and text.count(MARKER) == 0
                and text.count("MOVE_DISARMING_VOICE") == 0)

    if args.check:
        if aplicado:
            print("SKIP: D-19-009 ja aplicado (Disarming Voice na tabela de sons)")
            return 0
        if pendente:
            print("CHECK: pendente (sSoundMovesTable sem Disarming Voice)")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-009 ja aplicado (Disarming Voice na tabela de sons)")
        return 0
    if not pendente:
        fail("estado parcial: sSoundMovesTable nao esta no estado esperado "
             "(MOVE_DISARMING_VOICE ja existe ou a ancora divergiu) -- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: MOVE_DISARMING_VOICE em sSoundMovesTable, antes de SOUND_MOVES_END")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD, NEW, 1)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if new_text.count("MOVE_DISARMING_VOICE") != 1:
        fail("auto-verificacao: MOVE_DISARMING_VOICE != 1 apos a edicao")
    if new_text.replace(NEW, OLD, 1) != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-009 -- Disarming Voice na tabela de sons")
    return 0


if __name__ == "__main__":
    sys.exit(main())
