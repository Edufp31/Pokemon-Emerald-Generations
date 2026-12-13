#!/usr/bin/env python3
"""Rematches de lideres (garimpo) 1/3: gates dos tiers.
Fecha o bypass pos-tier-2 (ShouldTryRematchBattle + Norman), libera o
Juan 2 (cadeia travada) e entrega recompensa do tier 3 pendente ao
falar com o lider. Idempotente: 2a execucao = SKIPPED; estado
desconhecido = ERRO sem escrever. Padrao da cadeia (--repo/--check).
"""
PATCHES = [('src/battle_setup.c', 'bool8 ShouldTryRematchBattle(void)\n{\n    if (IsFirstTrainerIdReadyForRematch(gRematchTable, gTrainerBattleOpponent_A))\n        return TRUE;\n\n    return WasSecondRematchWon(gRematchTable, gTrainerBattleOpponent_A);\n}', 'bool8 ShouldTryRematchBattle(void)\n{\n    // EDU_REMATCHES_GARIMPO: so luta quem o UpdateGymLeaderRematch\n    // liberou (trainerRematches != 0). O fallback antigo\n    // (WasSecondRematchWon) deixava falar com o lider depois do\n    // tier 2 e cair direto no tier 3/4/5 (Lv 55/60/65) durante a\n    // campanha, furando os marcos pos-Liga / simbolos de prata /\n    // todos os tier 4 e o level cap da epoca.\n    return IsFirstTrainerIdReadyForRematch(gRematchTable, gTrainerBattleOpponent_A);\n}'), ('src/battle_setup.c', 'static bool8 WasSecondRematchWon(const struct RematchTrainer *table, u16 firstBattleTrainerId)\n{\n    s32 tableId = FirstBattleTrainerIdToRematchTableId(table, firstBattleTrainerId);\n\n    if (tableId == -1)\n        return FALSE;\n    if (!HasTrainerBeenFought(table[tableId].trainerIds[1]))\n        return FALSE;\n\n    return TRUE;\n}\n\n', '// EDU_REMATCHES_GARIMPO: WasSecondRematchWon removido (ver ShouldTryRematchBattle).\n\n'), ('src/gym_leader_rematch.c', "                // else if (trainerIdx == REMATCH_JUAN && FlagGet(FLAG_REMATCH_READY_JUAN) && !HasTrainerBeenFought(TRAINER_JUAN_2)) Juan 2 isn't accessible\n                //     gSaveBlock1Ptr->trainerRematches[tableId] = 1;", '                // EDU_REMATCHES_GARIMPO: Juan 2 liberado (flag pos-Liga,\n                // hall_of_fame.inc). Sem isto a cadeia do Juan travava:\n                // o tier 3 exige o _2 vencido e o _2 nunca era liberado.\n                else if (trainerIdx == REMATCH_JUAN && FlagGet(FLAG_REMATCH_READY_JUAN) && !HasTrainerBeenFought(TRAINER_JUAN_2))\n                    gSaveBlock1Ptr->trainerRematches[tableId] = 1;'), ('data/maps/RustboroCity_Gym/scripts.inc', 'RustboroCity_Gym_EventScript_RoxanneHardContinue::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n', 'RustboroCity_Gym_EventScript_RoxanneHardContinue::\n\t@ EDU_REMATCHES_GARIMPO: recompensa do tier 3 pendente (ex. bolsa cheia)\n\t@ e entregue ao falar com o lider, sem depender do proximo tier.\n\tgoto_if_set FLAG_GOT_ROXANNE_REMATCH_REWARD, RustboroCity_Gym_EventScript_RoxanneHardContinueCheck\n\tsetvar 0x8005, TRAINER_ROXANNE_3\n\tspecial HasRematchBeenFought\n\tgoto_if_eq VAR_RESULT, TRUE, RustboroCity_Gym_EventScript_GiveRematchReward\nRustboroCity_Gym_EventScript_RoxanneHardContinueCheck::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'), ('data/maps/DewfordTown_Gym/scripts.inc', 'DewfordTown_Gym_EventScript_BrawlyHardContinue::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n', 'DewfordTown_Gym_EventScript_BrawlyHardContinue::\n\t@ EDU_REMATCHES_GARIMPO: recompensa do tier 3 pendente (ex. bolsa cheia)\n\t@ e entregue ao falar com o lider, sem depender do proximo tier.\n\tgoto_if_set FLAG_GOT_BRAWLY_REMATCH_REWARD, DewfordTown_Gym_EventScript_BrawlyHardContinueCheck\n\tsetvar 0x8005, TRAINER_BRAWLY_3\n\tspecial HasRematchBeenFought\n\tgoto_if_eq VAR_RESULT, TRUE, DewfordTown_Gym_EventScript_GiveRematchReward\nDewfordTown_Gym_EventScript_BrawlyHardContinueCheck::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'), ('data/maps/MauvilleCity_Gym/scripts.inc', 'MauvilleCity_Gym_EventScript_WattsonHardContinue::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n', 'MauvilleCity_Gym_EventScript_WattsonHardContinue::\n\t@ EDU_REMATCHES_GARIMPO: recompensa do tier 3 pendente (ex. bolsa cheia)\n\t@ e entregue ao falar com o lider, sem depender do proximo tier.\n\tgoto_if_set FLAG_GOT_WATTSON_REMATCH_REWARD, MauvilleCity_Gym_EventScript_WattsonHardContinueCheck\n\tsetvar 0x8005, TRAINER_WATTSON_3\n\tspecial HasRematchBeenFought\n\tgoto_if_eq VAR_RESULT, TRUE, MauvilleCity_Gym_EventScript_GiveRematchReward\nMauvilleCity_Gym_EventScript_WattsonHardContinueCheck::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'), ('data/maps/LavaridgeTown_Gym_1F/scripts.inc', 'LavaridgeTown_Gym_1F_EventScript_FlanneryHardContinue::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n', 'LavaridgeTown_Gym_1F_EventScript_FlanneryHardContinue::\n\t@ EDU_REMATCHES_GARIMPO: recompensa do tier 3 pendente (ex. bolsa cheia)\n\t@ e entregue ao falar com o lider, sem depender do proximo tier.\n\tgoto_if_set FLAG_GOT_FLANNERY_REMATCH_REWARD, LavaridgeTown_Gym_1F_EventScript_FlanneryHardContinueCheck\n\tsetvar 0x8005, TRAINER_FLANNERY_3\n\tspecial HasRematchBeenFought\n\tgoto_if_eq VAR_RESULT, TRUE, LavaridgeTown_Gym_1F_EventScript_GiveRematchReward\nLavaridgeTown_Gym_1F_EventScript_FlanneryHardContinueCheck::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'), ('data/maps/FortreeCity_Gym/scripts.inc', 'FortreeCity_Gym_EventScript_WinonaHardContinue::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n', 'FortreeCity_Gym_EventScript_WinonaHardContinue::\n\t@ EDU_REMATCHES_GARIMPO: recompensa do tier 3 pendente (ex. bolsa cheia)\n\t@ e entregue ao falar com o lider, sem depender do proximo tier.\n\tgoto_if_set FLAG_GOT_WINONA_REMATCH_REWARD, FortreeCity_Gym_EventScript_WinonaHardContinueCheck\n\tsetvar 0x8005, TRAINER_WINONA_3\n\tspecial HasRematchBeenFought\n\tgoto_if_eq VAR_RESULT, TRUE, FortreeCity_Gym_EventScript_GiveRematchReward\nFortreeCity_Gym_EventScript_WinonaHardContinueCheck::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'), ('data/maps/MossdeepCity_Gym/scripts.inc', 'MossdeepCity_Gym_EventScript_TateAndLizaHardContinue::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n', 'MossdeepCity_Gym_EventScript_TateAndLizaHardContinue::\n\t@ EDU_REMATCHES_GARIMPO: recompensa do tier 3 pendente (ex. bolsa cheia)\n\t@ e entregue ao falar com o lider, sem depender do proximo tier.\n\tgoto_if_set FLAG_GOT_TATEANDLIZA_REMATCH_REWARD, MossdeepCity_Gym_EventScript_TateAndLizaHardContinueCheck\n\tsetvar 0x8005, TRAINER_TATE_AND_LIZA_3\n\tspecial HasRematchBeenFought\n\tgoto_if_eq VAR_RESULT, TRUE, MossdeepCity_Gym_EventScript_GiveRematchReward\nMossdeepCity_Gym_EventScript_TateAndLizaHardContinueCheck::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'), ('data/maps/SootopolisCity_Gym_1F/scripts.inc', 'SootopolisCity_Gym_1F_EventScript_JuanHardContinue::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n', 'SootopolisCity_Gym_1F_EventScript_JuanHardContinue::\n\t@ EDU_REMATCHES_GARIMPO: recompensa do tier 3 pendente (ex. bolsa cheia)\n\t@ e entregue ao falar com o lider, sem depender do proximo tier.\n\tgoto_if_set FLAG_GOT_JUAN_REMATCH_REWARD, SootopolisCity_Gym_1F_EventScript_JuanHardContinueCheck\n\tsetvar 0x8005, TRAINER_JUAN_3\n\tspecial HasRematchBeenFought\n\tgoto_if_eq VAR_RESULT, TRUE, SootopolisCity_Gym_1F_EventScript_GiveRematchReward\nSootopolisCity_Gym_1F_EventScript_JuanHardContinueCheck::\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n'), ('data/maps/PetalburgCity_Gym/scripts.inc', 'PetalburgCity_Gym_EventScript_NormanRematchContinue::\n\tsetvar VAR_TEMP_1, 1', 'PetalburgCity_Gym_EventScript_NormanRematchContinue::\n\t@ EDU_REMATCHES_GARIMPO: Norman nao passava pelo gate (estado 8 ia\n\t@ direto pra revanche); sem tier liberado, conversa normal.\n\tsetorcopyvar VAR_TRAINER_BATTLE_OPPONENT_A, TRAINER_NORMAN_1\n\tspecialvar VAR_RESULT, ShouldTryRematchBattle\n\tgoto_if_eq VAR_RESULT, FALSE, PetalburgCity_Gym_EventScript_NormanPostBattle\n\tsetvar VAR_TEMP_1, 1')]
CUSTOM = []
CUSTOM_PATH = None

import argparse, os, re, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    texts = {}
    def load(path):
        if path not in texts:
            full = os.path.join(args.repo, path)
            texts[path] = open(full, encoding='utf-8', errors='surrogateescape').read() if os.path.exists(full) else None
        return texts[path]
    todo, done, unknown = [], [], []
    planned = {}
    for path, old, new in PATCHES:
        cur = planned.get(path, load(path))
        if cur is None:
            unknown.append(path + ' (ausente)')
        elif new in cur and cur.count(old) <= new.count(old):
            done.append(path)
        elif old in cur and cur.count(old) == 1:
            planned[path] = cur.replace(old, new)
            todo.append(path)
        else:
            unknown.append(path + ' (ancora nao encontrada ou duplicada)')
    for fn in CUSTOM:
        path, status, new_text = fn(planned.get(CUSTOM_PATH, load(CUSTOM_PATH)))
        if status == 'todo':
            planned[CUSTOM_PATH] = new_text; todo.append(path)
        elif status == 'done':
            done.append(path)
        else:
            unknown.append(path + ' (custom desconhecido)')
    for u in unknown:
        print('ERRO estado desconhecido:', u)
    if unknown:
        print(f'{len(unknown)} item(ns) em estado desconhecido; nada escrito.')
        return 1
    if args.check:
        print(f'check: {len(done)} ja aplicados, {len(todo)} pendentes')
        return 0 if not todo else 2
    if not todo:
        print(f'SKIPPED: {len(done)} item(ns) ja no estado rematches-garimpo')
        return 0
    for path in sorted(set(todo)):
        print(('dry-run ' if args.dry_run else '') + 'aplicando', path)
        if not args.dry_run:
            with open(os.path.join(args.repo, path), 'w', encoding='utf-8', errors='surrogateescape', newline='') as fh:
                fh.write(planned[path])
    print(f'OK: {len(todo)} item(ns) aplicado(s) em {len(set(todo))} arquivo(s), {len(done)} ja estavam')
    return 0

if __name__ == '__main__':
    sys.exit(main())
