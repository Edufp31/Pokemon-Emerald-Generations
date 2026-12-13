#!/usr/bin/env python3
"""Rematches de lideres (garimpo) 3/3: 2 conquistas novas (30 -> 32).
Revanches de Elite (prata, 8 lideres no tier 3) e Lendas de Hoenn
(ouro, 8 lideres no tier final), flags 0x2B0/0x2B1 (livres), antes
da Platina na enum (a checagem da Platina varre i < ACHV_PLATINUM).
Idempotente: 2a execucao = SKIPPED.
"""
PATCHES = [('include/constants/flags.h', '#define FLAG_UNUSED_0x2B0  0x2B0 // Unused Flag\n#define FLAG_UNUSED_0x2B1  0x2B1 // Unused Flag', '#define FLAG_ACHV_REMATCH_TIER3 0x2B0 // Rematches garimpo: 8 lideres no tier 3 (pos-Liga)\n#define FLAG_ACHV_REMATCH_TIER5 0x2B1 // Rematches garimpo: 8 lideres no tier final'), ('include/achievements.h', '#define ACHV_COUNT 30', '#define ACHV_COUNT 32'), ('include/achievements.h', '    ACHV_SHINY_5,\n    ACHV_PLATINUM,', '    ACHV_SHINY_5,\n    ACHV_REMATCH_TIER3,\n    ACHV_REMATCH_TIER5,\n    ACHV_PLATINUM,'), ('src/achievements.c', '    [ACHV_PLATINUM]        = { _("Mestre POKÉMON"),', '    [ACHV_REMATCH_TIER3]   = { _("Revanches de Elite"),    _("Vença os 8 líderes na"),    _("revanche pós-Liga."),      ACHV_TIER_SILVER },\n    [ACHV_REMATCH_TIER5]   = { _("Lendas de Hoenn"),       _("Vença os 8 líderes no"),    _("tier final de revanche."), ACHV_TIER_GOLD },\n    [ACHV_PLATINUM]        = { _("Mestre POKÉMON"),'), ('src/achievements.c', '    FLAG_ACHV_SHINY_5,\n    FLAG_ACHV_PLATINUM,', '    FLAG_ACHV_SHINY_5,\n    FLAG_ACHV_REMATCH_TIER3,\n    FLAG_ACHV_REMATCH_TIER5,\n    FLAG_ACHV_PLATINUM,'), ('src/achievements_screen.c', 'static const u8 sAchievementsTitleSuffix[] = _(" / 30");', 'static const u8 sAchievementsTitleSuffix[] = _(" / 32");'), ('src/gym_leader_rematch.c', '#include "gym_leader_rematch.h"', '#include "gym_leader_rematch.h"\n#include "achievements.h" // EDU_REMATCHES_GARIMPO'), ('src/gym_leader_rematch.c', '    TryReleaseBirds();\n};', '    TryReleaseBirds();\n    TryGrantRematchAchievements();\n};\n\n// EDU_REMATCHES_GARIMPO: conquistas dos tiers. _3/_4 tem flag\n// persistente de treinador (concede retroativo no passo); o _5 e\n// limpo pelo script do ginasio apos a batalha (revanche repetivel),\n// entao a concessao do tier final acontece aqui, chamado tambem no\n// fim da batalha (TryUpdateGymLeaderRematchFromTrainer), antes da\n// limpeza. Save antigo que ja venceu todos os _5 nao tem registro:\n// vence um tier 5 de novo e concede.\nstatic void TryGrantRematchAchievements(void)\n{\n    if (HasTrainerBeenFought(TRAINER_ROXANNE_3) &&\n        HasTrainerBeenFought(TRAINER_BRAWLY_3) &&\n        HasTrainerBeenFought(TRAINER_WATTSON_3) &&\n        HasTrainerBeenFought(TRAINER_FLANNERY_3) &&\n        HasTrainerBeenFought(TRAINER_NORMAN_3) &&\n        HasTrainerBeenFought(TRAINER_WINONA_3) &&\n        HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_3) &&\n        HasTrainerBeenFought(TRAINER_JUAN_3))\n        Achievements_Grant(ACHV_REMATCH_TIER3);\n    if (HasTrainerBeenFought(TRAINER_ROXANNE_5) &&\n        HasTrainerBeenFought(TRAINER_BRAWLY_5) &&\n        HasTrainerBeenFought(TRAINER_WATTSON_5) &&\n        HasTrainerBeenFought(TRAINER_FLANNERY_5) &&\n        HasTrainerBeenFought(TRAINER_NORMAN_5) &&\n        HasTrainerBeenFought(TRAINER_WINONA_5) &&\n        HasTrainerBeenFought(TRAINER_TATE_AND_LIZA_5) &&\n        HasTrainerBeenFought(TRAINER_JUAN_5))\n        Achievements_Grant(ACHV_REMATCH_TIER5);\n}'), ('src/gym_leader_rematch.c', 'static void TryReleaseBirds(void);', 'static void TryReleaseBirds(void);\nstatic void TryGrantRematchAchievements(void); // EDU_REMATCHES_GARIMPO')]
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
