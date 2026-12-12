#!/usr/bin/env python3
r"""Correcao D-19-023 (BAIXO) -- contador de shiny na captura em dupla selvagem.

O que estava errado (dossie D-19-023, CQ-05): em
Cmd_trysetcaughtmondexflags (src/battle_script_commands.c), o hook
Achievements_OnCatch recebia especie/personalidade lidas de
gEnemyParty[0]. Numa batalha dupla selvagem, se o mon capturado for
o da posicao 1 (gEnemyParty[1]), o OnCatch recebia os dados do OUTRO
mon: um shiny capturado em 2o lugar nao incrementava
achvShiniesCaught (e, no caso extremo inverso, um nao-shiny poderia
incrementar se o 1o mon fosse shiny). Batalhas selvagens simples
(a imensa maioria das capturas) estavam certas; "Pescador" nao e
afetado (independe da especie) e os lendarios nunca estao em dupla
selvagem.

Verificacao (arvore encadeada grafica-18/scratch-composicao-19/tree,
F1-F6 + C1+C2 + Q10): CONFIRMADO que gBattlerTarget ainda e o mon
capturado quando o hook corre:
  1. HandleAction_UseItem (src/battle_util.c:400) poe
     gBattlerAttacker = gBattlerTarget = o battler que usa a bola e
     despacha BattleScript_BallThrow (src/battle_util.c:408).
  2. Cmd_handleballthrow (src/battle_script_commands.c:9989) poe
     gBattlerTarget = BATTLE_OPPOSITE(gBattlerAttacker) (:9997); toda
     a matematica de captura le gBattleMons[gBattlerTarget] e, no
     sucesso, a bola e gravada em
     gEnemyParty[gBattlerPartyIndexes[gBattlerTarget]] (:10105/:10130)
     e o script vai para BattleScript_SuccessBallThrow.
  3. BattleScript_SuccessBallThrow (data/battle_scripts_2.s:65-72)
     executa, nesta ordem, jumpifhalfword, incrementgamestat e
     printstring, e so depois trysetcaughtmondexflags. Nenhuma das
     45 atribuicoes a gBattlerTarget em battle_script_commands.c
     esta em Cmd_jumpifhalfword, Cmd_incrementgamestat ou
     Cmd_printstring; as outras (SetMoveTarget em battle_util.c,
     escolha de alvo da IA em battle_controller_opponent.c:1574-1579,
     init em battle_main.c:3136) nao correm neste trecho do script.
  4. Corroboracao no mesmo fluxo: Cmd_displaydexinfo
     (:10237, ramo #ifndef BATTLE_ENGINE -- BATTLE_ENGINE nao e
     definido nesta arvore) usa gBattleMons[gBattlerTarget] (:10253);
     Cmd_givecaughtmon (:10148-10172) e Cmd_trygivecaughtmonnick
     (:10410-10418) usam
     gEnemyParty[gBattlerPartyIndexes[BATTLE_OPPOSITE(gBattlerAttacker)]],
     que e o mesmo battler (gBattlerAttacker nao muda no trecho).
O que faz: troca so os argumentos do hook para os dados do battler
capturado, no padrao ja usado no mesmo fluxo
(gEnemyParty[gBattlerPartyIndexes[gBattlerTarget]]). As leituras
originais de species/personality em gEnemyParty[0] sao MANTIDAS:
o bloco do Unown logo abaixo do hook usa as duas variaveis
(GetUnownLetterByPersonality(personality), :10195-10218).
GetMonData aceita 2 argumentos nesta arvore (macro variadica,
include/pokemon.h:449-452; o mesmo ficheiro ja usa a forma de
2 args, ex. :10414).

Uso: apply_fix_shiny_dupla_19.py --repo DIR [--check] [--dry-run]
  --repo: raiz da arvore encadeada (a que contem
          src/battle_script_commands.c).
Disciplina: fail-high, idempotente (2a = SKIP), --dry-run de verdade,
round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

REL = "src/battle_script_commands.c"

ANCHOR_FN = "static void Cmd_trysetcaughtmondexflags(void)\n{"
ANCHOR_READ = (
    "    u16 species = GetMonData(&gEnemyParty[0], MON_DATA_SPECIES, NULL);\n"
    "    u32 personality = GetMonData(&gEnemyParty[0], MON_DATA_PERSONALITY, NULL);"
)

OLD_HOOK = "    Achievements_OnCatch(species, personality);"
NEW_HOOK = (
    "    Achievements_OnCatch(GetMonData(&gEnemyParty[gBattlerPartyIndexes[gBattlerTarget]], MON_DATA_SPECIES),\n"
    "                         GetMonData(&gEnemyParty[gBattlerPartyIndexes[gBattlerTarget]], MON_DATA_PERSONALITY));"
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz da arvore encadeada (contem src/battle_script_commands.c)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    text = read_text(repo + "/" + REL)
    if text.count(ANCHOR_FN) != 1 or text.count(ANCHOR_READ) != 1:
        fail("ancora de Cmd_trysetcaughtmondexflags nao encontrada 1x em %s "
             "-- a funcao mudou de forma; nada escrito" % REL)
    aplicado = text.count(NEW_HOOK) == 1 and text.count(OLD_HOOK) == 0
    pendente = text.count(OLD_HOOK) == 1 and text.count(NEW_HOOK) == 0

    if args.check:
        if aplicado:
            print("SKIP: D-19-023 ja aplicado (OnCatch le o battler capturado)")
            return 0
        if pendente:
            print("CHECK: pendente (OnCatch le gEnemyParty[0])")
            return 1
        fail("estado parcial em %s" % REL)
        return 1

    if aplicado:
        print("SKIP: D-19-023 ja aplicado (OnCatch le o battler capturado)")
        return 0
    if not pendente:
        fail("estado parcial: o hook nao esta no estado esperado -- nada escrito")

    print("sha256 antes (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("mudanca: Achievements_OnCatch passa a ler "
          "gEnemyParty[gBattlerPartyIndexes[gBattlerTarget]]")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text.replace(OLD_HOOK, NEW_HOOK, 1)
    if new_text.count(NEW_HOOK) != 1 or new_text.count(OLD_HOOK) != 0:
        fail("auto-verificacao: hook fora do esperado apos a edicao")
    rt = new_text.replace(NEW_HOOK, OLD_HOOK, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu")

    with open(repo + "/" + REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (REL, sha256(repo + "/" + REL)))
    print("APLICADO: D-19-023 -- OnCatch le o mon capturado (gBattlerTarget)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
