#!/usr/bin/env python3
r"""Fatia F4 da 1.9: 7 golpes novos do tipo Fada (Gen VI).

Cria, apos MOVE_DRAGON_ASCENT = 355, os 7 golpes Fada decididos em
D1/D2 (``fada-19/DECISOES-FADA-19.md``), na ordem do contrato tecnico:

- 356 MOVE_MOONBLAST, 357 MOVE_DAZZLING_GLEAM, 358 MOVE_PLAY_ROUGH,
  359 MOVE_DRAINING_KISS, 360 MOVE_FAIRY_WIND, 361 MOVE_DISARMING_VOICE,
  362 MOVE_MISTY_TERRAIN. ``MOVES_COUNT`` 356 -> 363. Todos Especiais
  neste motor (D2: Play Rough como Especial); ``.type = TYPE_FAIRY``
  em todos (``TYPE_FAIRY = 9`` vem da F1, nao deste script).

Dados oficiais (ESTUDO-FADA-19.md §3.2), power/acc/PP/efeito:

================= ======== ===== ========= ==============================
Golpe             power    acc   PP        efeito no motor
================= ======== ===== ========= ==============================
Moonblast         95       100   15        30% baixa Sp. Atk
Dazzling Gleam    80       100   10        atinge os dois oponentes
Play Rough        90       90    10        10% baixa Atk
Draining Kiss     50       100   10        drena HP
Fairy Wind        40       100   30        sem efeito extra
Disarming Voice   40       -     15        nunca erra
Misty Terrain     -        -     10        terreno
================= ======== ===== ========= ==============================

Mapeamento efeito -> EFFECT_* existente (medido na arvore 1.7.2):

- Moonblast -> EFFECT_SPECIAL_ATTACK_DOWN_HIT (o mesmo do Mist Ball,
  50% baixa Sp. Atk; aqui 30%). Script de efeito ja existe
  (``BattleScript_EffectSpecialAttackDownHit``).
- Dazzling Gleam -> EFFECT_HIT, ``.target = MOVE_TARGET_BOTH``
  (o mesmo alvo do Surf).
- Play Rough -> EFFECT_ATTACK_DOWN_HIT (o mesmo do Aurora Beam,
  10% baixa Atk); ``FLAG_MAKES_CONTACT`` porque o oficial faz
  contato (o Aurora Beam nao tem a flag; desvio documentado).
- Draining Kiss -> EFFECT_ABSORB (o mesmo do Giga Drain).
  LIMITACAO (D-19-011, Q6): EFFECT_ABSORB cura 50% do dano; o oficial Gen VI cura 75% -- efeito novo fora do escopo desta fatia.
- Fairy Wind -> EFFECT_HIT, sem efeito secundario; flags como as
  do Gust (analogo), incluindo FLAG_KINGS_ROCK_AFFECTED
  (correcao 2026-12-10: a versao anterior nao tinha a flag).
- Disarming Voice -> EFFECT_ALWAYS_HIT, ``.accuracy = 0``,
  ``.target = MOVE_TARGET_BOTH`` (o mesmo do Swift).
- Misty Terrain -> EFFECT_MIST (o mais proximo existente).
  LIMITACAO: nao existe sistema de terreno neste motor (Gen III).
  O golpe se comporta como o Mist: protege o time do usuario
  contra quedas de atributo por 5 turnos. NAO protege contra
  condicoes de status e NAO reduz dano de Dragao, como o Misty
  Terrain oficial. O terreno de verdade e sub-tarefa (ver
  VERIFICACAO-F4.md). A descricao pt-BR descreve o comportamento
  real no jogo, nao o oficial.

Animacoes de batalha (reuso de scripts existentes em
``data/battle_anim_scripts.s``; nenhuma animacao nova):

- Moonblast -> Move_MIST_BALL (orbe de energia sobre o alvo)
- Dazzling Gleam -> Move_FLASH (clarão sobre os oponentes)
- Play Rough -> Move_TACKLE (investida com contato)
- Draining Kiss -> Move_SWEET_KISS (coracoes sobre o alvo)
- Fairy Wind -> Move_GUST (rajada de vento)
- Disarming Voice -> Move_HYPER_VOICE (onda sonora)
- Misty Terrain -> Move_MIST (nevoa sobre o proprio time)

A tabela ``gBattleAnims_Moves`` tem 356 entradas (0..355); o indice
355 e ``Move_COUNT``, o fallback generico que o Dragon Ascent ja
usa hoje (nao existe script ``Move_DRAGON_ASCENT`` nesta arvore).
As 7 entradas novas vao DEPOIS da linha ``Move_COUNT``, nos indices
356..362, sem tocar o indice 355.

Nomes (``MOVE_NAME_LENGTH`` = 13 nesta arvore): "DAZZLING GLEAM"
(14) e "DISARMING VOICE" (15) nao cabem e entram truncados como
"DAZZLE GLEAM" (12) e "DISARM VOICE" (12). Subir ``MOVE_NAME_LENGTH``
para 15 e decisao pendente (ver VERIFICACAO-F4.md).

Descricoes: textos NOVOS em pt-BR acentuados (padrao da base 1.8),
redigidos aqui no padrao das existentes (max. 4 linhas, ~20
caracteres por linha; linha mais larga = 112 px em FONT_NORMAL,
medida com charmap/fonts da base -- acento nao muda a largura).

Contest: categoria e efeito atribuidos por este script (o estudo
nao traz os dados oficiais de contest): Moonblast/Dazzling Gleam/
Fairy Wind/Misty Terrain = BEAUTY; Play Rough/Draining Kiss/
Disarming Voice = CUTE; todos CONTEST_EFFECT_HIGHLY_APPEALING,
sem combos. A confirmar contra o oficial (ver VERIFICACAO-F4.md).

O que muda (6 arquivos, nada mais):
- ``include/constants/moves.h``: 7 defines + ``MOVES_COUNT`` 356->363.
- ``src/data/battle_moves.h``: 7 entradas em ``gBattleMoves``.
- ``src/data/text/move_names.h``: 7 nomes em ``gMoveNames``.
- ``src/data/text/move_descriptions.h``: 7 descricoes novas +
  7 entradas em ``gMoveDescriptionPointers``.
- ``src/data/contest_moves.h``: 7 entradas em ``gContestMoves``.
- ``data/battle_anim_scripts.s``: 7 entradas em ``gBattleAnims_Moves``.

NAO muda: ``include/constants/pokemon.h`` (``TYPE_FAIRY`` e da F1);
nenhum learnset (F5); nenhuma lista de IA (F6 cobre as 3 listas de
``battle_ai_scripts.s``); ``sValidApprenticeMoves``,
``sMindRatings`` e ``sBattleStyleMovePoints`` (arrays com tamanho
``MOVES_COUNT`` e inicializadores designados: os 7 indices novos
inicializam em 0, o mesmo precedente do Dragon Ascent, que tambem
nao tem entrada nesses 3 arrays).

Precondicoes (tudo verificado antes de escrever qualquer byte):
- Os 6 arquivos existem, sao UTF-8, LF (sem CRLF).
- ``MOVES_COUNT`` e 356 e ``MOVE_DRAGON_ASCENT`` e 355.
- Nenhum ``MOVE_MOONBLAST`` (etc.) existe em lugar nenhum.
- As ancoras (bloco do Dragon Ascent em ``battle_moves.h``, linhas
  (a de ``sDragonAscentDescription`` aceita ``usuário.`` da 1.8 e
  ``usuario.`` pre-1.8, preservando a forma encontrada), linhas
  do Dragon Ascent nos demais arquivos, bloco do Psycho Boost em
  ``contest_moves.h``, linhas do Psycho Boost/Move_COUNT na tabela
  de anims) estao exatamente no estado da cadeia 1.7.2.
- ``TYPE_FAIRY`` NAO precisa existir para aplicar (so para compilar).

Uso: apply_fada_f4_golpes_novos_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o resumo antes/depois e sai 0 sem modificar nada.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, fatia F4, depois da F1 (TYPE_FAIRY).
  Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FADA_F4_19"

MOVES_H_REL = "include/constants/moves.h"
BATTLE_MOVES_REL = "src/data/battle_moves.h"
MOVE_NAMES_REL = "src/data/text/move_names.h"
MOVE_DESCS_REL = "src/data/text/move_descriptions.h"
CONTEST_MOVES_REL = "src/data/contest_moves.h"
BATTLE_ANIM_REL = "data/battle_anim_scripts.s"

FILES = [MOVES_H_REL, BATTLE_MOVES_REL, MOVE_NAMES_REL,
         MOVE_DESCS_REL, CONTEST_MOVES_REL, BATTLE_ANIM_REL]

# (constante, id, nome em gMoveNames, power, acc, pp, sec, effect,
#  target, flags, anim, contest_category, descricao pt-BR)
MOVES = [
    ("MOVE_MOONBLAST", 356, "MOONBLAST", 95, 100, 15, 30,
     "EFFECT_SPECIAL_ATTACK_DOWN_HIT", "MOVE_TARGET_SELECTED",
     "FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",
     "Move_MIST_BALL", "CONTEST_CATEGORY_BEAUTY",
     ("Uma explosão de luz", "lunar que pode baixar",
      "o ATQ. ESP. do alvo.")),
    ("MOVE_DAZZLING_GLEAM", 357, "DAZZLE GLEAM", 80, 100, 10, 0,
     "EFFECT_HIT", "MOVE_TARGET_BOTH",
     "FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",
     "Move_FLASH", "CONTEST_CATEGORY_BEAUTY",
     ("Um brilho forte que", "atinge os dois",
      "oponentes de uma", "só vez.")),
    ("MOVE_PLAY_ROUGH", 358, "PLAY ROUGH", 90, 90, 10, 10,
     "EFFECT_ATTACK_DOWN_HIT", "MOVE_TARGET_SELECTED",
     "FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",
     "Move_TACKLE", "CONTEST_CATEGORY_CUTE",
     ("Brinca de forma bruta", "com o alvo. Pode",
      "baixar o Ataque", "do alvo.")),
    ("MOVE_DRAINING_KISS", 359, "DRAINING KISS", 50, 100, 10, 0,
     "EFFECT_ABSORB", "MOVE_TARGET_SELECTED",
     "FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",
     "Move_SWEET_KISS", "CONTEST_CATEGORY_CUTE",
     ("Um beijo que rouba", "PS do alvo e cura",
      "o usuário.")),
    ("MOVE_FAIRY_WIND", 360, "FAIRY WIND", 40, 100, 30, 0,
     "EFFECT_HIT", "MOVE_TARGET_SELECTED",
     "FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",
     "Move_GUST", "CONTEST_CATEGORY_BEAUTY",
     ("Uma brisa mágica", "que atinge o alvo.")),
    ("MOVE_DISARMING_VOICE", 361, "DISARM VOICE", 40, 0, 15, 0,
     "EFFECT_ALWAYS_HIT", "MOVE_TARGET_BOTH",
     "FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED",
     "Move_HYPER_VOICE", "CONTEST_CATEGORY_CUTE",
     ("Um canto que nunca", "erra o alvo.")),
    ("MOVE_MISTY_TERRAIN", 362, "MISTY TERRAIN", 0, 0, 10, 0,
     "EFFECT_MIST", "MOVE_TARGET_USER",
     "FLAG_SNATCH_AFFECTED",
     "Move_MIST", "CONTEST_CATEGORY_BEAUTY",
     ("Cobre o time com", "névoa e protege",
      "contra quedas de", "atributo.")),
]

# --- ancoras exatas (estado da cadeia 1.7.2) ---

MOVES_H_ANCHOR = "#define MOVE_DRAGON_ASCENT 355\n\n#define MOVES_COUNT 356\n"

BATTLE_MOVES_ANCHOR = (
    "    [MOVE_DRAGON_ASCENT] =\n"
    "    {\n"
    "        .effect = EFFECT_DRAGON_ASCENT,\n"
    "        .power = 120,\n"
    "        .type = TYPE_FLYING,\n"
    "        .accuracy = 100,\n"
    "        .pp = 5,\n"
    "        .secondaryEffectChance = 0,\n"
    "        .target = MOVE_TARGET_SELECTED,\n"
    "        .priority = 0,\n"
    "        .flags = FLAG_MAKES_CONTACT | FLAG_PROTECT_AFFECTED | FLAG_MIRROR_MOVE_AFFECTED | FLAG_KINGS_ROCK_AFFECTED,\n"
    "    },\n"
    "};\n"
)

MOVE_NAMES_ANCHOR = '    [MOVE_DRAGON_ASCENT] = _("DRAGON ASCENT"),\n};\n'

# State-aware (base 1.8 acentuou as strings): a ancora aceita
# "usuário." (1.8) e "usuario." (pre-1.8), exatamente UMA das duas;
# a substituicao preserva a forma encontrada. Nenhuma ou as duas
# juntas = FAIL (estado inesperado).
DESCS_DEF_ANCHORS = (
    'static const u8 sDragonAscentDescription[] = _(\n'
    '    "Mergulha com tudo\\n"\n'
    '    "contra o alvo. Cai\\n"\n'
    '    "a Defesa e a Defesa\\n"\n'
    '    "Especial do usuário.");\n',
    'static const u8 sDragonAscentDescription[] = _(\n'
    '    "Mergulha com tudo\\n"\n'
    '    "contra o alvo. Cai\\n"\n'
    '    "a Defesa e a Defesa\\n"\n'
    '    "Especial do usuario.");\n',
)

DESCS_TABLE_ANCHOR = (
    "    [MOVE_DRAGON_ASCENT - 1] = sDragonAscentDescription,\n"
    "};\n"
)

CONTEST_ANCHOR = (
    "    [MOVE_PSYCHO_BOOST] =\n"
    "    {\n"
    "        .effect = CONTEST_EFFECT_USER_MORE_EASILY_STARTLED,\n"
    "        .contestCategory = CONTEST_CATEGORY_SMART,\n"
    "        .comboStarterId = 0,\n"
    "        .comboMoves = {COMBO_STARTER_CALM_MIND},\n"
    "    },\n"
    "};\n"
)

ANIM_ANCHOR = (
    "\t.4byte Move_PSYCHO_BOOST\n"
    "\t.4byte Move_COUNT @ cannot be reached, because last move is Psycho Boost\n"
)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def desc_var_name(const):
    # MOVE_MOONBLAST -> sMoonblastDescription
    name = const[len("MOVE_"):].lower().replace("_", " ").title().replace(" ", "")
    return "s%sDescription" % name


def battle_move_block(m):
    (const, _id, _name, power, acc, pp, sec, effect, target, flags,
     _anim, _cat, _desc) = m
    return (
        "    [%s] =\n"
        "    {\n"
        "        .effect = %s,\n"
        "        .power = %d,\n"
        "        .type = TYPE_FAIRY,\n"
        "        .accuracy = %d,\n"
        "        .pp = %d,\n"
        "        .secondaryEffectChance = %d,\n"
        "        .target = %s,\n"
        "        .priority = 0,\n"
        "        .flags = %s,\n"
        "    },\n"
        % (const, effect, power, acc, pp, sec, target, flags)
    )


def contest_block(m):
    (const, _id, _name, _power, _acc, _pp, _sec, _effect, _target,
     _flags, _anim, cat, _desc) = m
    return (
        "    [%s] =\n"
        "    {\n"
        "        .effect = CONTEST_EFFECT_HIGHLY_APPEALING,\n"
        "        .contestCategory = %s,\n"
        "        .comboStarterId = 0,\n"
        "        .comboMoves = {0},\n"
        "    },\n"
        % (const, cat)
    )


def desc_def(m):
    (const, _id, _name, _power, _acc, _pp, _sec, _effect, _target,
     _flags, _anim, _cat, desc) = m
    # A ultima linha ja traz o ponto final nos dados; nao duplicar
    # (a versao anterior gerava "do alvo.." nas 7 descricoes).
    last = desc[-1] if desc[-1].endswith(".") else desc[-1] + "."
    lines = "".join(
        '    "%s\\n"\n' % line if i < len(desc) - 1
        else '    "%s");\n' % last
        for i, line in enumerate(desc)
    )
    return "static const u8 %s[] = _(\n%s\n" % (desc_var_name(const), lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    texts = {}
    raws = {}
    for rel in FILES:
        path = repo + "/" + rel
        try:
            raw = read_bytes(path)
        except OSError:
            fail("arquivo nao existe: %s" % path)
        if b"\r\n" in raw:
            fail("%s tem CRLF; esperava LF" % rel)
        try:
            texts[rel] = raw.decode("utf-8")
        except UnicodeDecodeError:
            fail("%s nao e UTF-8" % rel)
        raws[rel] = raw

    # --- estado atual: marcador, constantes novas, MOVES_COUNT ---
    marker_total = sum(texts[rel].count(MARKER) for rel in FILES)
    if marker_total > 6:
        fail("marcador %s ocorre %d vezes no total (esperava <= 6)"
             % (MARKER, marker_total))
    for rel in FILES:
        if texts[rel].count(MARKER) > 1:
            fail("marcador %s ocorre %d vezes em %s (esperava <= 1)"
                 % (MARKER, texts[rel].count(MARKER), rel))

    moves_h = texts[MOVES_H_REL]
    if moves_h.count("#define MOVES_COUNT 356") != 1:
        if moves_h.count("#define MOVES_COUNT 363") == 1 and marker_total == 6:
            pass  # ja aplicado; confirmado abaixo
        else:
            fail("MOVES_COUNT nao e 356 nem 363 aplicado em %s"
                 % MOVES_H_REL)
    if moves_h.count("#define MOVE_DRAGON_ASCENT 355") != 1:
        fail("MOVE_DRAGON_ASCENT != 355 em %s" % MOVES_H_REL)

    # Nenhuma constante nova pode existir com outro id.
    for (const, mid, _n, _p, _a, _pp, _s, _e, _t, _f, _an, _c, _d) in MOVES:
        n = moves_h.count("#define %s %d" % (const, mid))
        any_def = moves_h.count("#define %s " % const)
        if marker_total == 6:
            if n != 1 or any_def != 1:
                fail("estado parcial: %s com %d definicoes (esperava 1)"
                     % (const, any_def))
        else:
            if any_def != 0:
                fail("estado parcial: %s ja definido antes da F4 "
                     "(outro id?) em %s" % (const, MOVES_H_REL))

    # --- aplicado? (marcador 1x em cada um dos 6 arquivos) ---
    if marker_total == 6:
        for rel in FILES:
            if texts[rel].count(MARKER) != 1:
                fail("estado parcial: marcador em %d/6 arquivos" % marker_total)
        if moves_h.count("#define MOVES_COUNT 363") != 1:
            fail("estado parcial: marcador presente mas MOVES_COUNT != 363")
        for _m in MOVES:
            (const, mid, name, _p, _a, _pp, _s, _e, _t, _f, _an, _c, _d) = _m
            if texts[MOVE_NAMES_REL].count(
                    '    [%s] = _("%s"),' % (const, name)) != 1:
                fail("estado parcial: nome de %s ausente/divergente" % const)
            if texts[BATTLE_MOVES_REL].count(
                    "    [%s] =\n" % const) != 1:
                fail("estado parcial: entrada de %s ausente em gBattleMoves"
                     % const)
            if texts[DESCS_TABLE_ANCHOR and MOVE_DESCS_REL].count(
                    "    [%s - 1] = %s," % (const, desc_var_name(const))) != 1:
                fail("estado parcial: descricao de %s ausente na tabela"
                     % const)
            if texts[CONTEST_MOVES_REL].count(
                    "    [%s] =\n" % const) != 1:
                fail("estado parcial: entrada de %s ausente em gContestMoves"
                     % const)
            if texts[MOVE_DESCS_REL].count(desc_def(_m)) != 1:
                fail("estado parcial: descricao acentuada de %s ausente/"
                     "divergente (F4 antiga sem acentos aplicada?)"
                     % const)
        print("SKIP: F4 ja aplicada (marcador %s em 6/6 arquivos, "
              "MOVES_COUNT 363)" % MARKER)
        return 0

    if marker_total != 0:
        fail("estado parcial: marcador em %d/6 arquivos, sem estar "
             "completo" % marker_total)

    # --- pendente: ancoras tem que estar exatamente no estado 1.7.2 ---
    if texts[MOVES_H_REL].count(MOVES_H_ANCHOR) != 1:
        fail("ancora de %s difere do esperado (MOVE_DRAGON_ASCENT 355 + "
             "MOVES_COUNT 356)" % MOVES_H_REL)
    if texts[BATTLE_MOVES_REL].count(BATTLE_MOVES_ANCHOR) != 1:
        fail("ancora de %s difere do esperado (bloco MOVE_DRAGON_ASCENT)"
             % BATTLE_MOVES_REL)
    if texts[MOVE_NAMES_REL].count(MOVE_NAMES_ANCHOR) != 1:
        fail("ancora de %s difere do esperado (linha MOVE_DRAGON_ASCENT)"
             % MOVE_NAMES_REL)
    _descs_present = [a for a in DESCS_DEF_ANCHORS
                      if texts[MOVE_DESCS_REL].count(a) == 1]
    if len(_descs_present) != 1 or sum(
            texts[MOVE_DESCS_REL].count(a) for a in DESCS_DEF_ANCHORS) != 1:
        fail("ancora de %s difere do esperado (sDragonAscentDescription; "
             "esperava exatamente 1 entre 'usuário.'/'usuario.', achou %s)"
             % (MOVE_DESCS_REL,
                [texts[MOVE_DESCS_REL].count(a) for a in DESCS_DEF_ANCHORS]))
    descs_def_anchor = _descs_present[0]
    if texts[MOVE_DESCS_REL].count(DESCS_TABLE_ANCHOR) != 1:
        fail("ancora de %s difere do esperado (tabela de descricoes)"
             % MOVE_DESCS_REL)
    if texts[CONTEST_MOVES_REL].count(CONTEST_ANCHOR) != 1:
        fail("ancora de %s difere do esperado (bloco MOVE_PSYCHO_BOOST)"
             % CONTEST_MOVES_REL)
    if texts[BATTLE_ANIM_REL].count(ANIM_ANCHOR) != 1:
        fail("ancora de %s difere do esperado (Move_PSYCHO_BOOST + "
             "Move_COUNT)" % BATTLE_ANIM_REL)
    # Nenhum nome/descricao/efeito novo pode ja existir em outro lugar.
    for (const, _mid, name, _p, _a, _pp, _s, _e, _t, _f, _an, _c, _d) in MOVES:
        for rel in (BATTLE_MOVES_REL, CONTEST_MOVES_REL):
            if texts[rel].count("    [%s] =\n" % const) != 0:
                fail("estado parcial: %s ja existe em %s" % (const, rel))
        if texts[MOVE_NAMES_REL].count("[%s] = _(" % const) != 0:
            fail("estado parcial: %s ja existe em %s" % (const, MOVE_NAMES_REL))
        if texts[MOVE_DESCS_REL].count("[%s - 1]" % const) != 0:
            fail("estado parcial: %s ja existe na tabela de descricoes"
                 % const)
        if texts[MOVE_NAMES_REL].count('"%s"' % name) != 0:
            fail("estado parcial: nome %r ja existe em %s" % (name, MOVE_NAMES_REL))
    # A tabela de anims tem que terminar no Move_COUNT: nada pode ja
    # ter sido acrescentado depois dele (senao os indices 356+ mudam).
    if texts[BATTLE_ANIM_REL].count(ANIM_ANCHOR + "\n\t.align 2") != 1:
        fail("ancora de %s: ha conteudo apos a linha Move_COUNT "
             "(a tabela ja foi estendida de outro jeito?)"
             % BATTLE_ANIM_REL)

    # --- resumo antes/depois ---
    print("golpes novos: 7 (356-362: " +
          ", ".join(c for (c, *_r) in MOVES) + ")")
    print("MOVES_COUNT: 356 -> 363")
    print("arquivos: 6 (%s)" % ", ".join(FILES))
    for rel in FILES:
        print("sha256 antes %s: %s" % (rel, sha256_bytes(raws[rel])))

    if args.check:
        print("CHECK: pendente (marcador ausente, 7 golpes a criar)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao ---
    new_texts = dict(texts)

    # 1. moves.h: 7 defines + MOVES_COUNT.
    defines = "".join("#define %s %d\n" % (c, mid) for (c, mid, *_r) in MOVES)
    new_moves_h = (
        "#define MOVE_DRAGON_ASCENT 355\n"
        "/* %s: 7 golpes Fada da 1.9 (D1/D2), ids 356-362, apos "
        "MOVE_DRAGON_ASCENT. */\n" % MARKER
        + defines +
        "\n#define MOVES_COUNT 363\n"
    )
    new_texts[MOVES_H_REL] = texts[MOVES_H_REL].replace(
        MOVES_H_ANCHOR, new_moves_h, 1)

    # 2. battle_moves.h: 7 blocos antes do "};".
    blocks = "".join(battle_move_block(m) for m in MOVES)
    marker_c = ("    /* %s: 7 golpes Fada da 1.9 (D1/D2). */\n" % MARKER)
    new_texts[BATTLE_MOVES_REL] = texts[BATTLE_MOVES_REL].replace(
        BATTLE_MOVES_ANCHOR,
        BATTLE_MOVES_ANCHOR[:-3] + "\n" + marker_c + blocks + "};\n", 1)

    # 3. move_names.h: 7 nomes antes do "};".
    names = "".join(
        '    [%s] = _("%s"),\n' % (c, name)
        for (c, _mid, name, *_r) in MOVES)
    new_texts[MOVE_NAMES_REL] = texts[MOVE_NAMES_REL].replace(
        MOVE_NAMES_ANCHOR,
        '    [%s] = _("DRAGON ASCENT"),\n' % "MOVE_DRAGON_ASCENT"
        + "    /* %s: 7 golpes Fada da 1.9 (D1/D2). "
          "\"DAZZLE GLEAM\" e \"DISARM VOICE\" sao truncados: "
          "MOVE_NAME_LENGTH = 13. */\n" % MARKER
        + names + "};\n", 1)

    # 4a. move_descriptions.h: 7 definicoes apos sDragonAscentDescription.
    defs = "".join(desc_def(m) for m in MOVES)
    new_texts[MOVE_DESCS_REL] = texts[MOVE_DESCS_REL].replace(
        descs_def_anchor,
        descs_def_anchor + "\n/* %s: descricoes novas da F4, pt-BR "
        "acentuadas, redigidas neste script. */\n" % MARKER + defs, 1)
    # 4b. tabela de descricoes: 7 entradas antes do "};".
    table = "".join(
        "    [%s - 1] = %s,\n" % (c, desc_var_name(c))
        for (c, *_r) in MOVES)
    new_texts[MOVE_DESCS_REL] = new_texts[MOVE_DESCS_REL].replace(
        DESCS_TABLE_ANCHOR,
        DESCS_TABLE_ANCHOR[:-3] + table + "};\n", 1)

    # 5. contest_moves.h: 7 blocos antes do "};".
    cblocks = "".join(contest_block(m) for m in MOVES)
    new_texts[CONTEST_MOVES_REL] = texts[CONTEST_MOVES_REL].replace(
        CONTEST_ANCHOR,
        CONTEST_ANCHOR[:-3] + "\n"
        + "    /* %s: 7 golpes Fada da 1.9 (D1/D2); categoria de contest "
          "atribuida por este script. */\n" % MARKER
        + cblocks + "};\n", 1)

    # 6. battle_anim_scripts.s: 7 entradas apos a linha Move_COUNT.
    anims = "".join(
        "\t.4byte %s @ %s (%d)\n" % (anim, const, mid)
        for (const, mid, _n, _p, _a, _pp, _s, _e, _t, _f, anim, _c, _d)
        in MOVES)
    new_texts[BATTLE_ANIM_REL] = texts[BATTLE_ANIM_REL].replace(
        ANIM_ANCHOR,
        ANIM_ANCHOR
        + "\t@ %s: 7 golpes Fada da 1.9 (D1/D2); indice 355 continua "
          "Move_COUNT (fallback do Dragon Ascent); anims reutilizam "
          "scripts existentes.\n" % MARKER
        + anims, 1)

    # --- auto-verificacao antes de escrever ---
    for rel in FILES:
        if new_texts[rel].count(MARKER) != 1:
            fail("auto-verificacao: marcador != 1 em %s" % rel)
    if new_texts[MOVES_H_REL].count("#define MOVES_COUNT 363") != 1:
        fail("auto-verificacao: MOVES_COUNT != 363")
    if new_texts[MOVES_H_REL].count("#define MOVES_COUNT 356") != 0:
        fail("auto-verificacao: MOVES_COUNT 356 restante")
    for (const, mid, name, _p, _a, _pp, _s, _e, _t, _f, _an, _c, _d) in MOVES:
        if new_texts[MOVES_H_REL].count("#define %s %d" % (const, mid)) != 1:
            fail("auto-verificacao: define de %s" % const)
        if new_texts[BATTLE_MOVES_REL].count("    [%s] =\n" % const) != 1:
            fail("auto-verificacao: gBattleMoves %s" % const)
        if new_texts[MOVE_NAMES_REL].count(
                '    [%s] = _("%s"),' % (const, name)) != 1:
            fail("auto-verificacao: nome %s" % const)
        if new_texts[MOVE_DESCS_REL].count(
                "    [%s - 1] = %s," % (const, desc_var_name(const))) != 1:
            fail("auto-verificacao: descricao %s" % const)
        if new_texts[CONTEST_MOVES_REL].count("    [%s] =\n" % const) != 1:
            fail("auto-verificacao: contest %s" % const)
    # Round-trip: remover o que foi inserido reproduz o original.
    roundtrip = dict(new_texts)
    roundtrip[MOVES_H_REL] = roundtrip[MOVES_H_REL].replace(
        new_moves_h, MOVES_H_ANCHOR, 1)
    roundtrip[BATTLE_MOVES_REL] = roundtrip[BATTLE_MOVES_REL].replace(
        "\n" + marker_c + blocks, "", 1)
    roundtrip[MOVE_NAMES_REL] = roundtrip[MOVE_NAMES_REL].replace(
        "    /* %s: 7 golpes Fada da 1.9 (D1/D2). "
        "\"DAZZLE GLEAM\" e \"DISARM VOICE\" sao truncados: "
        "MOVE_NAME_LENGTH = 13. */\n" % MARKER + names, "", 1)
    roundtrip[MOVE_DESCS_REL] = roundtrip[MOVE_DESCS_REL].replace(
        "\n/* %s: descricoes novas da F4, pt-BR acentuadas, redigidas "
        "neste script. */\n" % MARKER + defs, "", 1)
    roundtrip[MOVE_DESCS_REL] = roundtrip[MOVE_DESCS_REL].replace(
        table, "", 1)
    roundtrip[CONTEST_MOVES_REL] = roundtrip[CONTEST_MOVES_REL].replace(
        "\n    /* %s: 7 golpes Fada da 1.9 (D1/D2); categoria de contest "
        "atribuida por este script. */\n" % MARKER + cblocks, "", 1)
    roundtrip[BATTLE_ANIM_REL] = roundtrip[BATTLE_ANIM_REL].replace(
        "\t@ %s: 7 golpes Fada da 1.9 (D1/D2); indice 355 continua "
        "Move_COUNT (fallback do Dragon Ascent); anims reutilizam "
        "scripts existentes.\n" % MARKER + anims, "", 1)
    for rel in FILES:
        if roundtrip[rel] != texts[rel]:
            fail("auto-verificacao: round-trip difere do original em %s"
                 % rel)

    for rel in FILES:
        path = repo + "/" + rel
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new_texts[rel])
        print("sha256 depois %s: %s"
              % (rel, sha256_bytes(new_texts[rel].encode("utf-8"))))
    print("APLICADO: F4 (7 golpes Fada, ids 356-362, MOVES_COUNT 363)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
