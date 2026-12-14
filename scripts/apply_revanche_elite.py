#!/usr/bin/env python3
"""Revanche Elite Four + Campeao pos-jogo (adicoes aprovadas 2026-12-13).

Auditoria: a base pos-2.0.2 ja tinha a revanche completa -- apos
FLAG_IS_CHAMPION, Sidney/Phoebe/Glacia/Drake lutam com os times _2
(Lv 67-75, 6 mons, IV 255, EVs, 1 Mega tematica cada, 2x Full
Restore, IA forte) e o Wallace desafia com o time _2 (Lv 75-78,
Mega Gyarados); vencer registra no Hall da Fama e reseta as flags
da Elite (repetivel). Alem disso existem os HARD (Lv 63-65),
oferecidos antes ao falar com cada membro.

Delta deste script (so o que faltava):
1. Escada de niveis 70-80 (acima do tier final de lider, Lv 65+EV):
   Sidney 70-72, Phoebe 71-73, Glacia 73-75, Drake 75-77,
   Wallace 77-80. Especies/golpes/EVs/Megas nao mudam.
2. Wallace com 3x Full Restore (chefao final; Elite mantem 2x).
3. Conquista nova "Defesa do Titulo" (ouro, 32 -> 33, flag livre
   0x2B2), concedida passivamente a quem ja venceu o TRAINER_WALLACE_2
   (so lutavel pos-campeao; flag de treinador so grava em vitoria,
   entao save antigo que ja defendeu o titulo recebe retroativo).
   A fila de toast era u32 (1 bit/conquista) e a Platina viraria o
   id 32 (1u << 32 = UB): fila alargada para u32[2].

Formato mantido como esta (Sidney/Phoebe em dupla com fallback
simples, Glacia/Drake/Wallace simples) -- decisao registrada em
NOTAS-ELITE.md. Save compativel: so a flag livre 0x2B2.
Idempotente: 2a execucao = SKIPPED.
"""
PATCHES = [
    ('include/constants/flags.h',
     '#define FLAG_UNUSED_0x2B2  0x2B2 // Unused Flag',
     '#define FLAG_ACHV_ELITE_REMATCH 0x2B2 // Revanche Elite pos-jogo: defesa do titulo (Wallace _2)'),
    ('include/achievements.h',
     '#define ACHV_COUNT 32',
     '#define ACHV_COUNT 33'),
    ('include/achievements.h',
     '    ACHV_REMATCH_TIER5,\n    ACHV_PLATINUM,',
     '    ACHV_REMATCH_TIER5,\n    ACHV_ELITE_REMATCH,\n    ACHV_PLATINUM,'),
    ('src/achievements.c',
     '#include "constants/songs.h"',
     '#include "constants/songs.h"\n#include "battle_setup.h" // EDU_REVANCHE_ELITE: HasTrainerBeenFought\n#include "constants/opponents.h" // EDU_REVANCHE_ELITE: TRAINER_WALLACE_2'),
    ('src/achievements.c',
     '    [ACHV_PLATINUM]        = { _("Mestre POKÉMON"),',
     '    [ACHV_ELITE_REMATCH]   = { _("Defesa do Título"),    _("Vença a revanche da"),    _("Elite Four e o Wallace."), ACHV_TIER_GOLD },\n    [ACHV_PLATINUM]        = { _("Mestre POKÉMON"),'),
    ('src/achievements.c',
     '    FLAG_ACHV_REMATCH_TIER5,\n    FLAG_ACHV_PLATINUM,',
     '    FLAG_ACHV_REMATCH_TIER5,\n    FLAG_ACHV_ELITE_REMATCH,\n    FLAG_ACHV_PLATINUM,'),
    ('src/achievements.c',
     'EWRAM_DATA static u32 sPendingToastFlags = 0;',
     'EWRAM_DATA static u32 sPendingToastFlags[2] = {0, 0}; // EDU_REVANCHE_ELITE: 33 conquistas nao cabem em 32 bits'),
    ('src/achievements.c',
     '        sPendingToastFlags |= (1u << id);',
     '        sPendingToastFlags[id >> 5] |= (1u << (id & 31));'),
    ('src/achievements.c',
     '    if (FlagGet(FLAG_SYS_GAME_CLEAR))\n        Achievements_GrantInternal(ACHV_CHAMPION, silent);',
     '    if (FlagGet(FLAG_SYS_GAME_CLEAR))\n        Achievements_GrantInternal(ACHV_CHAMPION, silent);\n\n    // EDU_REVANCHE_ELITE: defesa do titulo. O TRAINER_WALLACE_2 so\n    // e lutavel pos-campeao (sala do campeao com FLAG_IS_CHAMPION) e\n    // a flag de treinador so grava em vitoria (SetBattledTrainersFlags\n    // fora do ramo de derrota), entao isto concede tambem retroativo\n    // a quem ja venceu a revanche antes desta conquista existir.\n    if (HasTrainerBeenFought(TRAINER_WALLACE_2))\n        Achievements_GrantInternal(ACHV_ELITE_REMATCH, silent);'),
    ('src/achievements.c',
     '    if (sPendingToastFlags == 0)',
     '    if (sPendingToastFlags[0] == 0 && sPendingToastFlags[1] == 0)'),
    ('src/achievements.c',
     '        if (sPendingToastFlags & (1u << id))\n        {\n            sPendingToastFlags &= ~(1u << id);',
     '        if (sPendingToastFlags[id >> 5] & (1u << (id & 31)))\n        {\n            sPendingToastFlags[id >> 5] &= ~(1u << (id & 31));'),
    ('src/achievements_screen.c',
     'static const u8 sAchievementsTitleSuffix[] = _(" / 32");',
     'static const u8 sAchievementsTitleSuffix[] = _(" / 33");'),
    ('src/data/trainers.h',
     '        .trainerName = _("WALLACE"),\n        .items = {ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_NONE, ITEM_NONE},\n        .doubleBattle = FALSE,\n        .aiFlags = AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN,\n        .party = TRAINER_MON(sParty_Wallace2),',
     '        .trainerName = _("WALLACE"),\n        .items = {ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_FULL_RESTORE, ITEM_NONE},\n        .doubleBattle = FALSE,\n        .aiFlags = AI_SCRIPT_CHECK_BAD_MOVE | AI_SCRIPT_TRY_TO_FAINT | AI_SCRIPT_CHECK_VIABILITY | AI_SCRIPT_HP_AWARE | AI_SCRIPT_SETUP_FIRST_TURN,\n        .party = TRAINER_MON(sParty_Wallace2),'),
]

# Niveis: (antes, depois) por time, na ordem dos mons no arquivo.
LEVELS = {
    'sParty_Sidney2':  ([67, 68, 68, 68, 67, 69], [70, 71, 71, 71, 70, 72]),
    'sParty_Phoebe2':  ([68, 68, 69, 69, 70, 70], [71, 71, 72, 72, 73, 73]),
    'sParty_Glacia2':  ([72, 72, 71, 72, 71, 72], [74, 74, 74, 74, 73, 75]),
    'sParty_Drake2':   ([72, 73, 72, 72, 73, 75], [75, 76, 75, 75, 76, 77]),
    'sParty_Wallace2': ([77, 75, 76, 76, 76, 78], [78, 77, 78, 78, 79, 80]),
}
PARTIES_PATH = 'src/data/trainer_parties.h'

import argparse, os, re, sys

def apply_levels(text):
    """Retorna (status, novo_texto): todo/done/unknown."""
    if text is None:
        return 'unknown', None
    out = text
    states = []
    for name, (before, after) in LEVELS.items():
        m = re.search(r'(static const struct TrainerMon ' + name + r'\[\] = \{.*?\n\};)', out, re.S)
        if not m:
            return 'unknown', None
        block = m.group(1)
        lvls = [int(x) for x in re.findall(r'\.lvl = (\d+)', block)]
        if lvls == after:
            states.append('done')
            continue
        if lvls != before:
            return 'unknown', None
        it = iter(after)
        new_block = re.sub(r'\.lvl = \d+', lambda _: '.lvl = %d' % next(it), block)
        out = out[:m.start(1)] + new_block + out[m.end(1):]
        states.append('todo')
    if all(s == 'done' for s in states):
        return 'done', text
    return 'todo', out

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
    status, new_text = apply_levels(planned.get(PARTIES_PATH, load(PARTIES_PATH)))
    if status == 'todo':
        planned[PARTIES_PATH] = new_text; todo.append(PARTIES_PATH)
    elif status == 'done':
        done.append(PARTIES_PATH)
    else:
        unknown.append(PARTIES_PATH + ' (niveis em estado desconhecido)')
    for u in unknown:
        print('ERRO estado desconhecido:', u)
    if unknown:
        print(f'{len(unknown)} item(ns) em estado desconhecido; nada escrito.')
        return 1
    if args.check:
        print(f'check: {len(done)} ja aplicados, {len(todo)} pendentes')
        return 0 if not todo else 2
    if not todo:
        print(f'SKIPPED: {len(done)} item(ns) ja no estado revanche-elite')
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
