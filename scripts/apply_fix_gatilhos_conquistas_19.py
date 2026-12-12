#!/usr/bin/env python3
"""Fix Frente 3 (1.9): dois gatilhos de conquista fora da descricao.

1) "Primeiro Shiny" diz "Encontre um Pokemon shiny SELVAGEM", mas o hook
   em TryShinyAnimation (src/battle_anim_throw.c) dispara para qualquer
   oponente shiny visivel: treinador, Frontier, link. Correcao: so conta
   batalha sem BATTLE_TYPE_TRAINER (selvagem/Safari/roamer; Frontier e
   link carregam TRAINER). O inicial shiny do jogador ja era excluido
   pelo lado (B_SIDE_OPPONENT).
2) O contador de "batalhas contra treinadores VENCIDAS" (C2) incrementa
   em CB2_EndTrainerBattle/CB2_EndRematchBattle sempre que o jogador nao
   foi derrotado -- IsPlayerDefeated so cobre LOST/DREW, entao FORFEITED
   (desistir na Pyramid/Pike) e outros desfechos contam como vitoria.
   Correcao: incrementar so com gBattleOutcome == B_OUTCOME_WON nos
   3 sitios (base secreta, treinador, revanche). O resto do callback
   (Match Call, flags de treinador) nao muda.

State-aware: aplicado -> SKIP; pendente -> aplica; misto -> exit 2.
Uso: apply_fix_gatilhos_conquistas_19.py --repo <tree> [--check|--dry-run]
"""
import argparse, os, sys

EDITS = [
    ("src/battle_anim_throw.c",
     "            if (GetBattlerSide(battler) == B_SIDE_OPPONENT)\n"
     "                Achievements_OnShinyEncounter();",
     "            if (GetBattlerSide(battler) == B_SIDE_OPPONENT\n"
     "             && !(gBattleTypeFlags & BATTLE_TYPE_TRAINER))\n"
     "                Achievements_OnShinyEncounter(); /* so selvagem (descricao da conquista) */"),
    ("src/battle_setup.c",
     "        if (IsPlayerDefeated(gBattleOutcome) == FALSE)\n"
     "            Achievements_OnTrainerBattleWon();\n"
     "    }\n"
     "    else if (IsPlayerDefeated(gBattleOutcome) == TRUE)",
     "        if (gBattleOutcome == B_OUTCOME_WON)\n"
     "            Achievements_OnTrainerBattleWon();\n"
     "    }\n"
     "    else if (IsPlayerDefeated(gBattleOutcome) == TRUE)"),
    ("src/battle_setup.c",
     "        // Conquistas C2 (1.9): vitoria contra treinador.\n"
     "        Achievements_OnTrainerBattleWon();",
     "        // Conquistas C2 (1.9): vitoria contra treinador (so WON;\n"
     "        // FORFEITED e afins nao contam como vitoria).\n"
     "        if (gBattleOutcome == B_OUTCOME_WON)\n"
     "            Achievements_OnTrainerBattleWon();"),
    ("src/battle_setup.c",
     "        // e ficaria de fora).\n"
     "        Achievements_OnTrainerBattleWon();\n"
     "        RegisterTrainerInMatchCall();",
     "        // e ficaria de fora). So WON conta (ver acima).\n"
     "        if (gBattleOutcome == B_OUTCOME_WON)\n"
     "            Achievements_OnTrainerBattleWon();\n"
     "        RegisterTrainerInMatchCall();"),
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    texts = {}
    for rel, _, _ in EDITS:
        if rel not in texts:
            try:
                texts[rel] = open(os.path.join(a.repo, rel), encoding="utf-8").read()
            except OSError as e:
                print(f"ERRO: {e}", file=sys.stderr); return 2
    n_old = n_new = 0
    for rel, old, new in EDITS:
        co, cn = texts[rel].count(old), texts[rel].count(new)
        if co > 1 or cn > 1:
            print(f"ERRO: ancora duplicada em {rel}", file=sys.stderr); return 2
        n_old += co; n_new += cn
    if n_new == len(EDITS) and n_old == 0:
        print("SKIP: gatilhos ja corrigidos"); return 0
    if n_old != len(EDITS) or n_new != 0:
        print(f"ERRO: estado misto old={n_old} new={n_new} de {len(EDITS)}",
              file=sys.stderr); return 2
    if a.check:
        print("PENDENTE: gatilhos nao corrigidos"); return 1
    if a.dry_run:
        print(f"DRY-RUN: {len(EDITS)} edicoes em 2 arquivos"); return 0
    for rel, old, new in EDITS:
        texts[rel] = texts[rel].replace(old, new, 1)
    for rel, text in texts.items():
        open(os.path.join(a.repo, rel), "w", encoding="utf-8", newline="\n").write(text)
    print(f"APLICADO: {len(EDITS)} edicoes (shiny selvagem + contador so-WON)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
