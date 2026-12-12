#!/usr/bin/env python3
r"""F5 da 1.9: reescrever os level-up learnsets das 18 especies Fada
para o oficial Gen VI (D3, decidida: opcao (b)).

Fonte canonica: Bulbapedia, paginas "<Especie> (Pokémon)/Generation VI
learnset", secao "By leveling up", coluna ORAS (Omega Ruby / Alpha
Sapphire) — a revisao mais recente da Gen VI e o remake de Hoenn.
As divergencias XY x ORAS estao tabeladas em VERIFICACAO-F5.md; a
escolha ORAS x XY e pergunta aberta para o Eduardo (o script aplica
ORAS).

Regras aplicadas na transcricao (documentadas, nao decididas aqui):
1. So level-up learnsets. TM/HM/tutor/egg moves ficam fora (outras
   fatias; D2 cuida dos learnsets do Definitivo).
2. Filtro de motor: entradas cujo golpe NAO existe nesta arvore
   (sem constante MOVE_*) sao descartadas — o motor Gen III nao tem
   o golpe. Sao 26 golpes distintos (After You, Bestow, Stored
   Power, Wake-Up Slap, Lucky Chant, Gravity, Healing Wish,
   Captivate, Play Nice, Round, Gyro Ball, Quick Guard, Wide Guard,
   Power Swap, Guard Swap, Copycat, Heal Pulse, Aqua Tail, Aqua
   Ring, Ice Fang, Fire Fang, Thunder Fang, Payback, Iron Head,
   Feint Attack*, Sucker Punch, Last Resort). *Feint Attack (Gen VI)
   = MOVE_FAINT_ATTACK (nome Gen III), mantido.
   Lista completa por especie em VERIFICACAO-F5.md.
3. Heranca de pre-evolucao: o motor Gen III nao tem o mecanismo
   "By a prior Evolution" da Gen VI nem o Move Reminder com
   heranca; e a propria convencao vanilla desta arvore e duplicar a
   lista da pre-evolucao na forma evoluida (ex.: Clefable hoje e
   identica a Clefairy; Granbull identica a Snubbull). Por isso a
   lista-alvo de cada forma evoluida = sua lista propria Gen VI
   (ORAS) + as entradas da cadeia de pre-evolucoes que NAO estao na
   lista propria, nos niveis da pre-evolucao. Quando o golpe esta
   nas duas, vale o nivel da lista propria. Sem isso, Charm,
   Sweet Kiss e Magical Leaf (da Cleffa) seriam inobtiveis por
   level-up na Clefairy/Clefable, e outras entradas de
   pre-evolucao se perderiam. (Correcao 2026-12-10: a versao
   anterior dizia que Moonblast seria inobtivel na Clefable —
   impreciso, pois a lista propria ORAS da Clefable ja tem
   Moonblast 46.)
4. Os 7 golpes novos da F4 entram nos niveis oficiais (contrato
   D1/F4): Moonblast 356, Dazzling Gleam 357, Play Rough 358,
   Draining Kiss 359, Fairy Wind 360, Disarming Voice 361,
   Misty Terrain 362. Dazzling Gleam nao e aprendido por level-up
   por nenhuma das 18 (TM99 na Gen VI) — nao aparece em nenhuma
   lista. Fairy Wind aparece (Togetic 14, Mawile 1), contra o que
   dizia o estudo (§3.3) — ver VERIFICACAO-F5.md.
5. Niveis acima de 58 so existem no pos-jogo por causa do level
   cap (58 pre-E4) — anotados, nao "corrigidos": Gardevoir
   Moonblast 62; Granbull Crunch 59, Outrage 67.
6. As 3 Megas Fada (Gardevoir, Altaria, Mawile) usam os learnsets
   da base via level_up_learnset_pointers.h — o script verifica
   os 3 ponteiros como precondicao e nao os altera.

Precondicoes (tudo fail-high, sem escrever nada quando falha):
- O arquivo existe, e UTF-8, LF (sem CRLF).
- As 18 listas atuais sao EXATAMENTE as medidas na cadeia 1.7.2
  (ancoras em EXPECTED_CURRENT); qualquer diferenca aborta.
- As 7 constantes MOVE_* novas existem em include/constants/
  moves.h com os IDs do contrato (pre-requisito: F4 aplicada).
- MAX_LEVEL_UP_MOVES (include/constants/pokemon.h) >= maior
  lista nova (21, Gardevoir); medido 32 nesta arvore.
- Os 3 ponteiros Mega->base estao como esperado.
- Marcador proprio ausente (ou: presente + 18 listas novas;
  segunda execucao imprime SKIP e sai 0).

Uso: apply_fada_f5_learnsets_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime a tabela antes/depois por especie e sai 0
    sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, depois de F4 (golpes novos) e F3.
    Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_FADA_F5_LEARNSETS_19"
LEARNSETS_REL = "src/data/pokemon/level_up_learnsets.h"
POINTERS_REL = "src/data/pokemon/level_up_learnset_pointers.h"
MOVES_REL = "include/constants/moves.h"
POKEMON_CONST_REL = "include/constants/pokemon.h"

# Contrato F4 (DECISOES-FADA-19.md): IDs dos 7 golpes novos.
NEW_MOVES = {
    "MOVE_MOONBLAST": 356,
    "MOVE_DAZZLING_GLEAM": 357,
    "MOVE_PLAY_ROUGH": 358,
    "MOVE_DRAINING_KISS": 359,
    "MOVE_FAIRY_WIND": 360,
    "MOVE_DISARMING_VOICE": 361,
    "MOVE_MISTY_TERRAIN": 362,
}

# Ponteiros Mega -> base (premissa (d) da tarefa).
MEGA_POINTERS = [
    "[SPECIES_GARDEVOIR_MEGA] = sGardevoirLevelUpLearnset,",
    "[SPECIES_MAWILE_MEGA] = sMawileLevelUpLearnset,",
    "[SPECIES_ALTARIA_MEGA] = sAltariaLevelUpLearnset,",
]

# (nivel, golpe) — listas ATUAIS medidas na copia da composicao 1.7.2.
EXPECTED_CURRENT = {
    "Clefairy": [(1, "POUND"), (1, "GROWL"), (1, "CHARM"), (5, "ENCORE"),
                 (9, "SING"), (13, "DOUBLE_SLAP"), (13, "SWEET_KISS"),
                 (17, "FOLLOW_ME"), (21, "MINIMIZE"), (25, "DEFENSE_CURL"),
                 (29, "METRONOME"), (33, "COSMIC_POWER"), (37, "MOONLIGHT"),
                 (41, "LIGHT_SCREEN"), (45, "METEOR_MASH")],
    "Clefable": [(1, "POUND"), (1, "GROWL"), (1, "CHARM"), (5, "ENCORE"),
                 (9, "SING"), (13, "DOUBLE_SLAP"), (13, "SWEET_KISS"),
                 (17, "FOLLOW_ME"), (21, "MINIMIZE"), (25, "DEFENSE_CURL"),
                 (29, "METRONOME"), (33, "COSMIC_POWER"), (37, "MOONLIGHT"),
                 (41, "LIGHT_SCREEN"), (45, "METEOR_MASH")],
    "Jigglypuff": [(1, "SING"), (1, "POUND"), (4, "DEFENSE_CURL"),
                   (7, "CHARM"), (10, "DISABLE"), (11, "SWEET_KISS"),
                   (13, "DOUBLE_SLAP"), (16, "ROLLOUT"), (19, "FAKE_TEARS"),
                   (22, "LOVELY_KISS"), (26, "BODY_SLAM"), (29, "REST"),
                   (33, "ENCORE"), (36, "HYPER_VOICE"), (39, "MIMIC"),
                   (41, "DOUBLE_EDGE")],
    "Wigglytuff": [(1, "SING"), (1, "DISABLE"), (1, "DEFENSE_CURL"),
                   (1, "DOUBLE_SLAP"), (1, "POUND"), (4, "DEFENSE_CURL"),
                   (7, "CHARM"), (10, "DISABLE"), (11, "SWEET_KISS"),
                   (13, "DOUBLE_SLAP"), (16, "ROLLOUT"), (19, "FAKE_TEARS"),
                   (22, "LOVELY_KISS"), (26, "BODY_SLAM"), (29, "REST"),
                   (33, "ENCORE"), (36, "HYPER_VOICE"), (39, "MIMIC"),
                   (41, "DOUBLE_EDGE")],
    "MrMime": [(1, "BARRIER"), (5, "CONFUSION"), (9, "SUBSTITUTE"),
               (13, "MEDITATE"), (17, "DOUBLE_SLAP"), (21, "LIGHT_SCREEN"),
               (21, "REFLECT"), (25, "ENCORE"), (29, "PSYBEAM"),
               (33, "RECYCLE"), (37, "TRICK"), (41, "ROLE_PLAY"),
               (45, "PSYCHIC"), (49, "BATON_PASS"), (53, "SAFEGUARD")],
    "Cleffa": [(1, "POUND"), (1, "CHARM"), (4, "ENCORE"), (8, "SING"),
               (13, "SWEET_KISS")],
    "Igglybuff": [(1, "SING"), (1, "CHARM"), (4, "DEFENSE_CURL"),
                  (8, "POUND"), (11, "SWEET_KISS"), (14, "DOUBLE_SLAP")],
    "Togepi": [(1, "GROWL"), (1, "CHARM"), (1, "HELPING_HAND"),
               (6, "METRONOME"), (11, "SWEET_KISS"), (16, "YAWN"),
               (21, "ENCORE"), (26, "FOLLOW_ME"), (31, "WISH"),
               (36, "SAFEGUARD"), (41, "DOUBLE_EDGE")],
    "Togetic": [(1, "GROWL"), (1, "CHARM"), (1, "HELPING_HAND"),
                (6, "METRONOME"), (11, "SWEET_KISS"), (16, "YAWN"),
                (21, "ENCORE"), (24, "WING_ATTACK"), (26, "FOLLOW_ME"),
                (31, "WISH"), (36, "SAFEGUARD"), (39, "TRI_ATTACK"),
                (44, "DOUBLE_EDGE")],
    "Marill": [(1, "TACKLE"), (1, "SPLASH"), (3, "DEFENSE_CURL"),
               (3, "CHARM"), (6, "TAIL_WHIP"), (10, "WATER_GUN"),
               (10, "BUBBLE"), (15, "ROLLOUT"), (15, "SLAM"),
               (22, "BUBBLE_BEAM"), (26, "TAKE_DOWN"), (33, "RAIN_DANCE"),
               (36, "DOUBLE_EDGE"), (39, "SUPERPOWER"), (42, "HYDRO_PUMP"),
               (45, "BELLY_DRUM")],
    "Azumarill": [(1, "TACKLE"), (1, "DEFENSE_CURL"), (1, "TAIL_WHIP"),
                  (1, "WATER_GUN"), (1, "SPLASH"), (3, "DEFENSE_CURL"),
                  (3, "CHARM"), (6, "TAIL_WHIP"), (10, "WATER_GUN"),
                  (10, "BUBBLE"), (15, "ROLLOUT"), (15, "SLAM"),
                  (22, "BUBBLE_BEAM"), (26, "TAKE_DOWN"), (33, "RAIN_DANCE"),
                  (36, "DOUBLE_EDGE"), (39, "SUPERPOWER"), (42, "HYDRO_PUMP"),
                  (45, "BELLY_DRUM")],
    "Snubbull": [(1, "TACKLE"), (1, "SCARY_FACE"), (4, "TAIL_WHIP"),
                 (8, "CHARM"), (13, "BITE"), (19, "LICK"), (22, "ROAR"),
                 (26, "RAGE"), (32, "TAKE_DOWN"), (40, "CRUNCH"),
                 (48, "DOUBLE_EDGE")],
    "Granbull": [(1, "TACKLE"), (1, "SCARY_FACE"), (4, "TAIL_WHIP"),
                 (8, "CHARM"), (13, "BITE"), (19, "LICK"), (22, "ROAR"),
                 (26, "RAGE"), (32, "TAKE_DOWN"), (40, "CRUNCH"),
                 (48, "DOUBLE_EDGE")],
    "Ralts": [(1, "GROWL"), (6, "CONFUSION"), (11, "DOUBLE_TEAM"),
              (16, "TELEPORT"), (21, "CALM_MIND"), (26, "PSYCHIC"),
              (33, "IMPRISON"), (36, "PSYCHIC"), (40, "FUTURE_SIGHT"),
              (47, "HYPNOSIS"), (50, "DREAM_EATER")],
    "Kirlia": [(1, "MAGICAL_LEAF"), (1, "GROWL"), (1, "CONFUSION"),
               (1, "DOUBLE_TEAM"), (1, "TELEPORT"), (6, "CONFUSION"),
               (11, "DOUBLE_TEAM"), (16, "CHARM"), (20, "PSYBEAM"),
               (26, "CALM_MIND"), (33, "IMPRISON"), (36, "PSYCHIC"),
               (40, "FUTURE_SIGHT"), (47, "HYPNOSIS"), (50, "DREAM_EATER")],
    "Gardevoir": [(1, "MAGICAL_LEAF"), (1, "GROWL"), (1, "CONFUSION"),
                  (1, "DOUBLE_TEAM"), (1, "TELEPORT"), (6, "CONFUSION"),
                  (11, "DOUBLE_TEAM"), (16, "CHARM"), (20, "PSYBEAM"),
                  (26, "CALM_MIND"), (33, "IMPRISON"), (36, "PSYCHIC"),
                  (40, "FUTURE_SIGHT"), (47, "HYPNOSIS"), (50, "DREAM_EATER")],
    "Azurill": [(1, "SPLASH"), (3, "CHARM"), (6, "TAIL_WHIP"), (10, "BUBBLE"),
                (15, "SLAM"), (21, "WATER_GUN")],
    "Mawile": [(1, "SWALLOW"), (1, "SPIT_UP"), (1, "ASTONISH"),
               (1, "SWEET_SCENT"), (6, "FAKE_TEARS"), (11, "BITE"),
               (16, "VICE_GRIP"), (20, "METAL_CLAW"), (24, "FAINT_ATTACK"),
               (28, "IRON_DEFENSE"), (31, "BATON_PASS"), (36, "CRUNCH"),
               (41, "STOCKPILE"), (45, "METEOR_MASH"), (53, "SWORDS_DANCE")],
}

# (nivel, golpe) — listas NOVAS: oficial Gen VI (ORAS), filtradas para
# os golpes existentes no motor + 7 novos da F4, com heranca de
# pre-evolucao (regra 3 do cabecalho).
EXPECTED_NEW = {
    "Cleffa": [(1, "CHARM"), (1, "POUND"), (4, "ENCORE"), (7, "SING"),
               (10, "SWEET_KISS"), (16, "MAGICAL_LEAF")],
    "Clefairy": [(1, "DISARMING_VOICE"), (1, "ENCORE"), (1, "GROWL"),
                 (1, "POUND"), (1, "CHARM"), (7, "SING"),
                 (10, "DOUBLE_SLAP"), (10, "SWEET_KISS"),
                 (13, "DEFENSE_CURL"), (16, "FOLLOW_ME"),
                 (16, "MAGICAL_LEAF"), (25, "MINIMIZE"),
                 (31, "METRONOME"), (34, "COSMIC_POWER"), (40, "BODY_SLAM"),
                 (43, "MOONLIGHT"), (46, "MOONBLAST"), (50, "METEOR_MASH")],
    "Clefable": [(1, "DISARMING_VOICE"), (1, "DOUBLE_SLAP"),
                 (1, "METRONOME"), (1, "MINIMIZE"), (1, "SING"),
                 (1, "ENCORE"), (1, "GROWL"), (1, "POUND"),
                 (1, "CHARM"), (10, "SWEET_KISS"),
                 (13, "DEFENSE_CURL"), (16, "FOLLOW_ME"),
                 (16, "MAGICAL_LEAF"), (34, "COSMIC_POWER"),
                 (40, "BODY_SLAM"), (43, "MOONLIGHT"),
                 (46, "MOONBLAST"), (50, "METEOR_MASH")],
    "Igglybuff": [(1, "SING"), (1, "CHARM"), (3, "DEFENSE_CURL"),
                  (5, "POUND"), (9, "SWEET_KISS")],
    "Jigglypuff": [(1, "SING"), (1, "CHARM"), (3, "DEFENSE_CURL"),
                   (5, "POUND"), (9, "SWEET_KISS"), (11, "DISARMING_VOICE"),
                   (15, "DISABLE"), (18, "DOUBLE_SLAP"), (21, "ROLLOUT"),
                   (32, "REST"), (35, "BODY_SLAM"), (37, "MIMIC"),
                   (44, "HYPER_VOICE"), (49, "DOUBLE_EDGE")],
    "Wigglytuff": [(1, "DOUBLE_EDGE"), (1, "PLAY_ROUGH"), (1, "SING"),
                   (1, "DISABLE"), (1, "DEFENSE_CURL"), (1, "DOUBLE_SLAP"),
                   (1, "CHARM"), (5, "POUND"), (9, "SWEET_KISS"),
                   (11, "DISARMING_VOICE"), (21, "ROLLOUT"), (32, "REST"),
                   (35, "BODY_SLAM"), (37, "MIMIC"), (44, "HYPER_VOICE")],
    "MrMime": [(1, "MISTY_TERRAIN"), (1, "MAGICAL_LEAF"), (1, "BARRIER"),
               (1, "CONFUSION"), (8, "MEDITATE"), (11, "DOUBLE_SLAP"),
               (15, "MIMIC"), (15, "PSYWAVE"), (18, "ENCORE"),
               (22, "LIGHT_SCREEN"), (22, "REFLECT"), (25, "PSYBEAM"),
               (29, "SUBSTITUTE"), (32, "RECYCLE"), (36, "TRICK"),
               (39, "PSYCHIC"), (43, "ROLE_PLAY"), (46, "BATON_PASS"),
               (50, "SAFEGUARD")],
    "Togepi": [(1, "GROWL"), (1, "CHARM"), (5, "METRONOME"),
               (9, "SWEET_KISS"), (13, "YAWN"), (17, "ENCORE"),
               (21, "FOLLOW_ME"), (29, "WISH"), (33, "ANCIENT_POWER"),
               (37, "SAFEGUARD"), (41, "BATON_PASS"), (45, "DOUBLE_EDGE")],
    "Togetic": [(1, "MAGICAL_LEAF"), (1, "GROWL"), (1, "CHARM"),
                (1, "METRONOME"), (1, "SWEET_KISS"), (5, "METRONOME"),
                (9, "SWEET_KISS"), (13, "YAWN"), (14, "FAIRY_WIND"),
                (17, "ENCORE"), (21, "FOLLOW_ME"), (29, "WISH"),
                (33, "ANCIENT_POWER"), (37, "SAFEGUARD"), (41, "BATON_PASS"),
                (45, "DOUBLE_EDGE")],
    "Azurill": [(1, "SPLASH"), (1, "WATER_GUN"), (2, "TAIL_WHIP"),
                (5, "WATER_SPORT"), (7, "BUBBLE"), (10, "CHARM"),
                (13, "BUBBLE_BEAM"), (16, "HELPING_HAND"), (20, "SLAM"),
                (23, "BOUNCE")],
    "Marill": [(1, "TACKLE"), (1, "WATER_GUN"), (1, "SPLASH"),
               (2, "TAIL_WHIP"), (5, "WATER_SPORT"), (7, "BUBBLE"),
               (10, "DEFENSE_CURL"), (10, "ROLLOUT"), (10, "CHARM"),
               (13, "BUBBLE_BEAM"), (16, "HELPING_HAND"), (20, "SLAM"),
               (23, "PLAY_ROUGH"), (23, "BOUNCE"), (31, "RAIN_DANCE"),
               (37, "DOUBLE_EDGE"), (40, "SUPERPOWER"), (47, "HYDRO_PUMP")],
    "Azumarill": [(1, "TACKLE"), (1, "TAIL_WHIP"), (1, "WATER_SPORT"),
                  (1, "WATER_GUN"), (1, "SPLASH"), (2, "TAIL_WHIP"),
                  (5, "WATER_SPORT"), (7, "BUBBLE"), (10, "DEFENSE_CURL"),
                  (10, "ROLLOUT"), (10, "CHARM"), (13, "BUBBLE_BEAM"),
                  (16, "HELPING_HAND"), (20, "SLAM"), (23, "BOUNCE"),
                  (25, "PLAY_ROUGH"), (35, "RAIN_DANCE"), (42, "DOUBLE_EDGE"),
                  (46, "SUPERPOWER"), (55, "HYDRO_PUMP")],
    "Snubbull": [(1, "TACKLE"), (1, "SCARY_FACE"), (1, "TAIL_WHIP"),
                 (1, "CHARM"), (7, "BITE"), (13, "LICK"), (19, "HEADBUTT"),
                 (25, "ROAR"), (31, "RAGE"), (37, "PLAY_ROUGH"),
                 (49, "CRUNCH")],
    "Granbull": [(1, "OUTRAGE"), (1, "TACKLE"), (1, "SCARY_FACE"),
                 (1, "TAIL_WHIP"), (1, "CHARM"), (7, "BITE"), (13, "LICK"),
                 (19, "HEADBUTT"), (27, "ROAR"), (35, "RAGE"),
                 (43, "PLAY_ROUGH"), (59, "CRUNCH"), (67, "OUTRAGE")],
    "Ralts": [(1, "GROWL"), (4, "CONFUSION"), (6, "DOUBLE_TEAM"),
              (9, "TELEPORT"), (11, "DISARMING_VOICE"), (17, "MAGICAL_LEAF"),
              (22, "DRAINING_KISS"), (24, "CALM_MIND"), (27, "PSYCHIC"),
              (29, "IMPRISON"), (32, "FUTURE_SIGHT"), (34, "CHARM"),
              (37, "HYPNOSIS"), (39, "DREAM_EATER")],
    "Kirlia": [(1, "GROWL"), (1, "CONFUSION"), (1, "DOUBLE_TEAM"),
               (1, "TELEPORT"), (4, "CONFUSION"), (6, "DOUBLE_TEAM"),
               (9, "TELEPORT"), (11, "DISARMING_VOICE"), (17, "MAGICAL_LEAF"),
               (23, "DRAINING_KISS"), (26, "CALM_MIND"), (30, "PSYCHIC"),
               (33, "IMPRISON"), (37, "FUTURE_SIGHT"), (40, "CHARM"),
               (44, "HYPNOSIS"), (47, "DREAM_EATER")],
    "Gardevoir": [(1, "MOONBLAST"), (1, "MISTY_TERRAIN"), (1, "GROWL"),
                  (1, "CONFUSION"), (1, "DOUBLE_TEAM"), (1, "TELEPORT"),
                  (4, "CONFUSION"), (6, "DOUBLE_TEAM"), (9, "TELEPORT"),
                  (11, "DISARMING_VOICE"), (14, "WISH"), (17, "MAGICAL_LEAF"),
                  (23, "DRAINING_KISS"), (26, "CALM_MIND"), (31, "PSYCHIC"),
                  (35, "IMPRISON"), (40, "FUTURE_SIGHT"), (40, "CHARM"),
                  (49, "HYPNOSIS"), (53, "DREAM_EATER"), (62, "MOONBLAST")],
    "Mawile": [(1, "PLAY_ROUGH"), (1, "TAUNT"), (1, "GROWL"),
               (1, "FAIRY_WIND"), (1, "ASTONISH"), (5, "FAKE_TEARS"),
               (9, "BITE"), (13, "SWEET_SCENT"), (17, "VICE_GRIP"),
               (21, "FAINT_ATTACK"), (25, "BATON_PASS"), (29, "CRUNCH"),
               (33, "IRON_DEFENSE"), (41, "STOCKPILE"), (41, "SWALLOW"),
               (41, "SPIT_UP"), (49, "PLAY_ROUGH")],
}

SPECIES = sorted(EXPECTED_CURRENT.keys())
BLOCK_RE = re.compile(
    r"static const u16 (s\w+LevelUpLearnset)\[\] = \{(.*?)\n\};", re.S)
ENTRY_RE = re.compile(r"LEVEL_UP_MOVE\(\s*(\d+),\s*MOVE_(\w+)\)")
MOVE_DEF_RE = re.compile(r"#define (MOVE_\w+)\s+(\d+)")
MAX_RE = re.compile(r"#define MAX_LEVEL_UP_MOVES\s+(\d+)")


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def render_block(array_name, entries):
    lines = ["static const u16 %s[] = {" % array_name]
    for lvl, move in entries:
        lines.append("    LEVEL_UP_MOVE(%2d, MOVE_%s)," % (lvl, move))
    lines.append("    LEVEL_UP_END")
    lines.append("};")
    return "\n".join(lines)


def parse_arrays(text):
    """Devolve {array_name: (entries, span)}; falha se houver
    duplicata ou entrada fora do padrao."""
    found = {}
    for m in BLOCK_RE.finditer(text):
        name = m.group(1)
        if name in found:
            fail("array %s ocorre mais de 1 vez em %s" % (name, LEARNSETS_REL))
        body = m.group(2)
        entries = [(int(lvl), mv) for lvl, mv in ENTRY_RE.findall(body)]
        # O corpo so pode conter entradas LEVEL_UP_MOVE e LEVEL_UP_END.
        stripped = re.sub(r"LEVEL_UP_MOVE\(\s*\d+,\s*MOVE_\w+\)\s*,?", "", body)
        stripped = stripped.replace("LEVEL_UP_END", "").strip()
        if stripped:
            fail("array %s tem conteudo fora do padrao: %r" % (name, stripped[:80]))
        found[name] = (entries, m.span())
    return found


def check_tables(moves):
    """Auto-verificacao das tabelas embutidas (transcricao)."""
    if set(EXPECTED_CURRENT) != set(EXPECTED_NEW):
        fail("tabelas com especies diferentes")
    for sp in SPECIES:
        for table, label in ((EXPECTED_CURRENT, "atual"), (EXPECTED_NEW, "nova")):
            entries = table[sp]
            if not entries:
                fail("lista %s de %s vazia" % (label, sp))
            levels = [lvl for lvl, _mv in entries]
            if levels != sorted(levels):
                fail("lista %s de %s fora de ordem de nivel" % (label, sp))
            if len(set(entries)) != len(entries):
                fail("lista %s de %s tem (nivel, golpe) duplicado"
                     % (label, sp))
            for lvl, mv in entries:
                if not 1 <= lvl <= 100:
                    fail("lista %s de %s tem nivel invalido: %d"
                         % (label, sp, lvl))
                if ("MOVE_" + mv) not in moves:
                    fail("lista %s de %s usa golpe sem constante: MOVE_%s"
                         % (label, sp, mv))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    learn_path = repo + "/" + LEARNSETS_REL
    try:
        raw = read_bytes(learn_path)
    except OSError:
        fail("arquivo nao existe: %s" % learn_path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % LEARNSETS_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % LEARNSETS_REL)

    # --- precondicao: constantes MOVE_* (F4) ---
    try:
        moves_text = read_bytes(repo + "/" + MOVES_REL).decode("utf-8")
    except OSError:
        fail("arquivo nao existe: %s" % MOVES_REL)
    moves = {name: int(val) for name, val in MOVE_DEF_RE.findall(moves_text)}
    for name, want in NEW_MOVES.items():
        if name not in moves:
            fail("%s ausente em %s — a F4 (golpes novos) nao esta "
                 "aplicada nesta arvore?" % (name, MOVES_REL))
        if moves[name] != want:
            fail("%s = %d (esperava %d, contrato F4)"
                 % (name, moves[name], want))

    # --- precondicao: teto MAX_LEVEL_UP_MOVES ---
    try:
        pkm_text = read_bytes(repo + "/" + POKEMON_CONST_REL).decode("utf-8")
    except OSError:
        fail("arquivo nao existe: %s" % POKEMON_CONST_REL)
    m = MAX_RE.search(pkm_text)
    if not m:
        fail("MAX_LEVEL_UP_MOVES nao encontrado em %s" % POKEMON_CONST_REL)
    max_moves = int(m.group(1))
    biggest = max(len(v) for v in EXPECTED_NEW.values())
    biggest_sp = max(EXPECTED_NEW, key=lambda s: len(EXPECTED_NEW[s]))
    if biggest > max_moves:
        fail("maior lista nova (%s, %d entradas) estoura "
             "MAX_LEVEL_UP_MOVES = %d"
             % (biggest_sp, biggest, max_moves))

    # --- precondicao: ponteiros Mega -> base ---
    try:
        ptr_text = read_bytes(repo + "/" + POINTERS_REL).decode("utf-8")
    except OSError:
        fail("arquivo nao existe: %s" % POINTERS_REL)
    for line in MEGA_POINTERS:
        if ptr_text.count(line) != 1:
            fail("ponteiro Mega fora do esperado (%d ocorrencias): %s"
                 % (ptr_text.count(line), line))

    # --- auto-verificacao das tabelas embutidas ---
    check_tables(moves)

    # --- estado atual das 18 listas ---
    arrays = parse_arrays(text)
    marker_count = text.count(MARKER)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER, marker_count))

    current = {}
    for sp in SPECIES:
        name = "s%sLevelUpLearnset" % sp
        if name not in arrays:
            fail("array %s nao encontrado em %s" % (name, LEARNSETS_REL))
        current[sp] = arrays[name][0]

    if marker_count == 1:
        bad = [sp for sp in SPECIES if current[sp] != EXPECTED_NEW[sp]]
        # Frente1: a D2 (passo posterior da 1.9) so ADICIONA entradas
        # aos learnsets; se a lista F5 e sub-sequencia da atual e o
        # marcador da D2 esta presente, e o estado sucessor legitimo.
        def _subseq(needle, hay):
            it = iter(hay)
            return all(any(x == y for y in it) for x in needle)
        if bad and "EDU_DEFINITIVO_D2_LEARNSETS_19" in text and all(
                _subseq(EXPECTED_NEW[sp], current[sp]) for sp in SPECIES):
            print("SKIP: F5 ja aplicada (marcador presente; %d lista(s) "
                  "com adicoes posteriores da D2)" % len(bad))
            return 0
        if bad:
            fail("estado parcial: marcador presente mas %d lista(s) "
                 "diferem da nova (%s) — nao escrevo nada"
                 % (len(bad), ", ".join(bad)))
        print("SKIP: F5 ja aplicada (marcador presente, 18 listas "
              "conferidas contra a tabela nova)")
        return 0

    # Marcador ausente: as 18 listas tem que ser exatamente as atuais.
    bad = [sp for sp in SPECIES if current[sp] != EXPECTED_CURRENT[sp]]
    if bad:
        fail("estado diferente da cadeia 1.7.2 em %d especie(s) (%s) — "
             "o alvo ja foi alterado de outro jeito; nao escrevo nada"
             % (len(bad), ", ".join(bad)))

    # --- tabela antes/depois ---
    print("MAX_LEVEL_UP_MOVES = %d (maior lista nova: %s, %d entradas)"
          % (max_moves, biggest_sp, biggest))
    print("golpes novos F4 conferidos: " +
          ", ".join("%s=%d" % kv for kv in sorted(NEW_MOVES.items(),
                                                 key=lambda kv: kv[1])))
    print("ponteiros Mega->base conferidos: Gardevoir, Mawile, Altaria")
    print("")
    print("%-12s %6s %6s  golpes Fada novos" % ("especie", "antes", "depois"))
    total_before = 0
    total_after = 0
    for sp in SPECIES:
        before = len(EXPECTED_CURRENT[sp])
        after = len(EXPECTED_NEW[sp])
        total_before += before
        total_after += after
        new_fairy = sorted({mv for lvl, mv in EXPECTED_NEW[sp]
                            if ("MOVE_" + mv) in NEW_MOVES})
        print("%-12s %6d %6d  %s"
              % (sp, before, after, ", ".join(new_fairy) or "-"))
    print("%-12s %6d %6d" % ("TOTAL", total_before, total_after))
    print("sha256 antes: %s" % sha256_bytes(raw))

    if args.check:
        print("CHECK: pendente (marcador ausente, 18 listas atuais)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (troca exata dos 18 blocos + marcador) ---
    orig_text = text
    new_text = text
    for sp in SPECIES:
        name = "s%sLevelUpLearnset" % sp
        entries, (start, end) = arrays[name]
        old_block = text[start:end]
        if render_block(name, entries) != old_block:
            fail("auto-verificacao: bloco atual de %s nao bate com o "
                 "renderizado (formatacao inesperada)" % sp)
        new_block = render_block(name, EXPECTED_NEW[sp])
        new_text = new_text[:start] + new_block + new_text[end:]
        # Recomputa os spans seguintes (os blocos mudam de tamanho).
        arrays = parse_arrays(new_text)
        text = new_text

    first_decl = "static const u16 sClefairyLevelUpLearnset[] = {"
    if new_text.count(first_decl) != 1:
        fail("auto-verificacao: declaracao da Clefairy != 1")
    marker_line = ("/* %s: learnsets das 18 especies Fada reescritos para "
                   "o oficial Gen VI (ORAS), com heranca de pre-evolucao "
                   "e filtro dos golpes sem constante MOVE_* no motor; "
                   "ver apply_fada_f5_learnsets_19.py. */\n" % MARKER)
    new_text = new_text.replace(first_decl, marker_line + first_decl, 1)

    # --- auto-verificacao antes de escrever ---
    after = parse_arrays(new_text)
    for sp in SPECIES:
        name = "s%sLevelUpLearnset" % sp
        if after[name][0] != EXPECTED_NEW[sp]:
            fail("auto-verificacao: lista nova de %s diverge" % sp)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a reescrita")
    # Round-trip: tirar o marcador e voltar os 18 blocos ao texto
    # antigo tem que reproduzir o original byte a byte.
    roundtrip = new_text.replace(marker_line, "", 1)
    rt_arrays = parse_arrays(roundtrip)
    for sp in SPECIES:
        name = "s%sLevelUpLearnset" % sp
        entries, (start, end) = rt_arrays[name]
        if entries != EXPECTED_NEW[sp]:
            fail("auto-verificacao: bloco novo de %s != 1 no round-trip" % sp)
        roundtrip = (roundtrip[:start]
                     + render_block(name, EXPECTED_CURRENT[sp])
                     + roundtrip[end:])
        rt_arrays = parse_arrays(roundtrip)
    if roundtrip != orig_text:
        fail("auto-verificacao: round-trip nao reproduz o original")
    # Nenhum outro array pode ter mudado.
    orig_arrays = parse_arrays(orig_text)
    final_arrays = parse_arrays(new_text)
    if set(orig_arrays) != set(final_arrays):
        fail("auto-verificacao: conjunto de arrays mudou")
    for name in orig_arrays:
        if name not in {"s%sLevelUpLearnset" % sp for sp in SPECIES}:
            if orig_arrays[name][0] != final_arrays[name][0]:
                fail("auto-verificacao: array fora do escopo mudou: %s" % name)

    with open(learn_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (18 learnsets reescritos + 1 linha de marcador)"
          % LEARNSETS_REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
