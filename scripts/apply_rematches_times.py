#!/usr/bin/env python3
"""Rematches de lideres (garimpo) 2/3: times dos tiers altos.
Mega presente em todo tier 3/4/5 (Roxanne/Brawly/Norman/Juan nao
tinham no tier 3; Norman nao tinha em nenhum; Juan so no 5), ace
sempre presente (ace sem Mega ganha parceiro Mega), Juan 2 com
moveset de revanche e 2x Full Restore nos tiers 3/4/5 (antes
Potion/Super/Hyper em Lv 55-65). Idempotente: 2a = SKIPPED.
"""
PATCHES = [('src/data/trainer_parties.h', '.species = SPECIES_RHYDON,\n    .heldItem = ITEM_SOFT_SAND,\n    .moves = {MOVE_ROCK_SLIDE, MOVE_EARTHQUAKE, MOVE_SANDSTORM, MOVE_BRICK_BREAK}', '.species = SPECIES_STEELIX,\n    .heldItem = ITEM_STEELIXITE,\n    .moves = {MOVE_ROCK_SLIDE, MOVE_EARTHQUAKE, MOVE_SANDSTORM, MOVE_BRICK_BREAK}'), ('src/data/trainer_parties.h', '.species = SPECIES_PRIMEAPE,\n    .heldItem = ITEM_HARD_STONE,\n    .moves = {MOVE_CROSS_CHOP, MOVE_BULK_UP, MOVE_ROCK_SLIDE, MOVE_FAINT_ATTACK}', '.species = SPECIES_HERACROSS,\n    .heldItem = ITEM_HERACRONITE,\n    .moves = {MOVE_MEGAHORN, MOVE_BRICK_BREAK, MOVE_ROCK_SLIDE, MOVE_SWORDS_DANCE}'), ('src/data/trainer_parties.h', '.species = SPECIES_STANTLER,\n    .heldItem = ITEM_SILK_SCARF,\n    .moves = {MOVE_DREAM_EATER, MOVE_HYPNOSIS, MOVE_REFLECT, MOVE_DOUBLE_EDGE}', '.species = SPECIES_KANGASKHAN,\n    .heldItem = ITEM_KANGASKHANITE,\n    .moves = {MOVE_FAKE_OUT, MOVE_RETURN, MOVE_EARTHQUAKE, MOVE_SHADOW_BALL}'), ('src/data/trainer_parties.h', '.species = SPECIES_GRANBULL,\n    .heldItem = ITEM_QUICK_CLAW,\n    .moves = {MOVE_HEAL_BELL, MOVE_PROTECT, MOVE_CRUNCH, MOVE_BODY_SLAM}', '.species = SPECIES_KANGASKHAN,\n    .heldItem = ITEM_KANGASKHANITE,\n    .moves = {MOVE_FAKE_OUT, MOVE_RETURN, MOVE_EARTHQUAKE, MOVE_BRICK_BREAK}'), ('src/data/trainer_parties.h', '.species = SPECIES_ZANGOOSE,\n    .heldItem = ITEM_CHOICE_BAND,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_BRICK_BREAK, MOVE_IRON_TAIL, MOVE_RETURN, MOVE_AERIAL_ACE}', '.species = SPECIES_KANGASKHAN,\n    .heldItem = ITEM_KANGASKHANITE,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_FAKE_OUT, MOVE_RETURN, MOVE_EARTHQUAKE, MOVE_BRICK_BREAK}'), ('src/data/trainer_parties.h', '.species = SPECIES_SLAKING,\n    .heldItem = ITEM_LEFTOVERS,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_BLIZZARD, MOVE_THUNDER, MOVE_CRUSH_CLAW, MOVE_ROCK_SLIDE}', '.species = SPECIES_SLAKING,\n    .heldItem = ITEM_LEFTOVERS,\n    .evs = {0, 252, 0, 252, 0, 0},\n    .moves = {MOVE_RETURN, MOVE_EARTHQUAKE, MOVE_SHADOW_BALL, MOVE_HYPER_BEAM}'), ('src/data/trainer_parties.h', '.species = SPECIES_RELICANTH,\n    .heldItem = ITEM_HARD_STONE,\n    .moves = {MOVE_EARTHQUAKE, MOVE_ROCK_SLIDE, MOVE_DOUBLE_EDGE, MOVE_RAIN_DANCE}', '.species = SPECIES_GYARADOS,\n    .heldItem = ITEM_GYARADOSITE,\n    .moves = {MOVE_DRAGON_DANCE, MOVE_HYDRO_PUMP, MOVE_EARTHQUAKE, MOVE_ICE_BEAM}'), ('src/data/trainer_parties.h', '.species = SPECIES_AZUMARILL,\n    .heldItem = ITEM_WHITE_HERB,\n    .moves = {MOVE_SUPERPOWER, MOVE_DOUBLE_EDGE, MOVE_IRON_TAIL, MOVE_HYDRO_PUMP}', '.species = SPECIES_GYARADOS,\n    .heldItem = ITEM_GYARADOSITE,\n    .moves = {MOVE_DRAGON_DANCE, MOVE_HYDRO_PUMP, MOVE_EARTHQUAKE, MOVE_ICE_BEAM}'), ('src/data/trainer_parties.h', '.lvl = 50,\n    .species = SPECIES_WALREIN,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_ENCORE, MOVE_BODY_SLAM, MOVE_AURORA_BEAM, MOVE_WATER_PULSE}', '.lvl = 50,\n    .species = SPECIES_WALREIN,\n    .heldItem = ITEM_LEFTOVERS,\n    .moves = {MOVE_SURF, MOVE_ICE_BEAM, MOVE_BODY_SLAM, MOVE_ENCORE}'), ('src/data/trainer_parties.h', '.lvl = 50,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_NONE,\n    .moves = {MOVE_WATER_PULSE, MOVE_CRABHAMMER, MOVE_TAUNT, MOVE_SLUDGE_BOMB}', '.lvl = 50,\n    .species = SPECIES_CRAWDAUNT,\n    .heldItem = ITEM_SITRUS_BERRY,\n    .moves = {MOVE_CRABHAMMER, MOVE_SURF, MOVE_SLUDGE_BOMB, MOVE_TAUNT}'), ('src/data/trainer_parties.h', '.lvl = 50,\n    .species = SPECIES_KINGDRA,\n    .heldItem = ITEM_CHESTO_BERRY,\n    .moves = {MOVE_WATER_PULSE, MOVE_DOUBLE_TEAM, MOVE_ICE_BEAM, MOVE_REST}', '.lvl = 50,\n    .species = SPECIES_KINGDRA,\n    .heldItem = ITEM_CHESTO_BERRY,\n    .moves = {MOVE_SURF, MOVE_ICE_BEAM, MOVE_RAIN_DANCE, MOVE_REST}')]

CUSTOM_PATH = "src/data/trainers.h"
def _full_restores(text):
    # Tiers 3/4/5 dos 8 lideres: Potion/Super/Hyper -> 2x Full Restore.
    if text is None:
        return (CUSTOM_PATH, 'unknown', None)
    names = ["ROXANNE","BRAWLY","WATTSON","FLANNERY","NORMAN","WINONA","TATE_AND_LIZA","JUAN"]
    changed = 0; already = 0
    for name in names:
        for tier in (3, 4, 5):
            pat = re.compile(r"(\[TRAINER_" + name + "_" + str(tier) + r"\]\s*=\s*\{.*?\.items = \{)([^}]*)(\})", re.S)
            m = pat.search(text)
            if not m:
                return (CUSTOM_PATH, 'unknown', None)
            if "ITEM_FULL_RESTORE" in m.group(2):
                already += 1
            else:
                text = text[:m.start(2)] + "ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_NONE, ITEM_NONE" + text[m.end(2):]
                changed += 1
    if changed == 0 and already == 24:
        return (CUSTOM_PATH, 'done', None)
    if changed + already == 24:
        return (CUSTOM_PATH, 'todo', text)
    return (CUSTOM_PATH, 'unknown', None)
CUSTOM = [_full_restores]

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
