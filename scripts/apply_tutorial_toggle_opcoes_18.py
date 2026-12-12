#!/usr/bin/env python3
"""
apply_tutorial_toggle_opcoes_18.py - Toggle "Dicas de objetivo" no menu de
opcoes (item D, Fase 1 do Tutorial, 1.8).

Fase 1 do Tutorial aprovada pelo Eduardo em 2026-12-11 00:53 BRT.
Ver DESIGN-TUTORIAL-SETA.md (grafica-18/scratch-tutorial-seta/), secoes 4
("Para quem ja sabe jogar") e 5 (fase 1: B + C + E + toggle).

O que faz: cria a opcao "Dicas de objetivo" no menu de opcoes, seguindo o
padrao do XP-AL (Exp. All, 1.6) linha por linha:
- Novo id OPT_ID_TUTORIAL_HINTS (nome EXATO - contrato com o agente do
  modulo de objetivos; nao mudar), ultimo do enum (os ids existentes nao
  mudam), com linha no menu na aba Batalha, logo depois de Compartilhar
  EXP, escolhas Ligado/Desligado (sChoices_OnOffMasc).
- Padrao ON em save novo: default ON em Options_InitDefaultsIfNeeded() E
  forcado ON na tela de escolha do novo jogo (Options_LoadToTask, quando
  sNewGameChoiceActive), como o XP-AL.
- SEMPRE ALTERAVEL nas opcoes: OptionIsLocked() devolve FALSE para
  OPT_ID_TUTORIAL_HINTS (excecao a trava de configuracoes, como o XP-AL).
- Getter publico OptionMenu_IsTutorialHintsEnabled(), paralelo exato a
  OptionMenu_IsExpShareEnabled(): le
  OptionMenu_GetOptionValue(OPT_ID_TUTORIAL_HINTS) == OPT_BOOL_ON.
- Sem pergunta de "Quer dicas?" no inicio do jogo (decisao pendente,
  secao 6.4 do design; fora do escopo). So o toggle.

Onde vive a opcao (contrato com o agente do modulo - ler com atencao):
- O valor mora em sExtraOptions.values[OPT_ID_TUTORIAL_HINTS]
  (src/option_menu.c, struct JourneyExtraOptions, 1 byte por opcao).
- E salvo empacotado em gSaveBlock2Ptr->optionsExtraPacked (3 bytes,
  SaveBlock2 filler_90): 11a opcao do pack, 2 bits, indice 10 -> byte 2,
  bits 4-5. sizeof(SaveBlock2) continua 0xF2C; nenhum campo novo de save.
- Leitura: OptionMenu_GetOptionValue(OPT_ID_TUTORIAL_HINTS) devolve o
  byte (0 = OPT_BOOL_ON, 1 = OPT_BOOL_OFF); o getter
  OptionMenu_IsTutorialHintsEnabled() compara com OPT_BOOL_ON, igual a
  OptionMenu_IsExpShareEnabled() faz para OPT_ID_EXP_SHARE.
- Migracao de saves da 1.6: um save antigo tem os bits 4-5 de
  optionsExtraPacked[2] em 0 (o Save antigo zerava os bits 4-7), e 0 =
  OPT_BOOL_ON, entao o toggle nasce LIGADO num save antigo. E o
  comportamento desejado (padrao ON), sem migracao explicita.

Detalhe que o XP-AL nao teve - NUM_TASK_DATA 16 -> 17:
- O menu espelha TODAS as opcoes nos dados da task (tOptBase 2 +
  OPT_ID_COUNT slots). Com 14 opcoes (1.6) os slots 2..15 ja estavam
  cheios; a 15a opcao escreveria em data[16], fora de
  struct Task.data[NUM_TASK_DATA] (include/task.h) - corromperia a
  proxima task. Por isso este script cresce NUM_TASK_DATA para 17
  (struct Task cresce 2 bytes, so EWRAM; o formato de save nao muda) e
  poe um STATIC_ASSERT em option_menu.c travando a invariante
  (OPT_ID_COUNT + 2 <= NUM_TASK_DATA). Os usos de NUM_TASK_DATA no
  resto do codigo sao lacos genericos (i < NUM_TASK_DATA) ou indices
  calculados a partir dele (task.c, followup em NUM_TASK_DATA - 2):
  todos continuam validos com 17.

Contagem da trava ("9 travam" continua 9): o pack tinha 10 opcoes e 1
editavel (EXP_SHARE) -> 9 travam. Agora tem 11 opcoes e 2 editaveis
(EXP_SHARE + TUTORIAL_HINTS) -> 9 travam. So a frase sobre quem fica
editavel muda; o numero nao muda.

Pre-condicoes fail-high (nada e gravado se qualquer uma falhar):
- Arvore composta da 1.6 (menu passo 15 + wiring passo 30 + trava,
  item 10) COM o XP-AL aplicado (marcador EDU_EXP_ALL_DEFAULT_ON).
  A arvore pin d8-verify/pristine NAO serve: ela nao tem o menu
  Journey (nem OPT_ID_EXP_SHARE) nem a trava - o proprio script do
  XP-AL tambem falha nela. Verificacao local: copiar
  v16-mega/build-test/ws16/upstream, aplicar o XP-AL
  (v16-mega/scripts/apply_edu_exp_all_default_on_16.py) e depois este
  script.
- Nao mexer em include/task.h a mao: o script confere NUM_TASK_DATA.

Uso: --repo (padrao "."), --dry-run (simula), --check (so valida).
Idempotente: a 2a execucao detecta o novo texto e pula (SKIPPED).
"""

import argparse
import os
import sys

OPTION_MENU_C = "src/option_menu.c"
OPTION_MENU_H = "include/option_menu.h"
TASK_H = "include/task.h"
GLOBAL_H = "include/global.h"

MARKER = "EDU_TUTORIAL_HINTS_18"
MARKER_EXP_ALL = "EDU_EXP_ALL_DEFAULT_ON"

# ---------------------------------------------------------------------------
# include/option_menu.h
# ---------------------------------------------------------------------------
# H1: novo id, ultimo do enum (ids existentes nao mudam).
OLD_ENUM_TAIL = (
    "    OPT_ID_TEXT_WINDOW_STYLE, /* EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_OPT_ID */\n"
    "    OPT_ID_COUNT\n"
)
NEW_ENUM_TAIL = (
    "    OPT_ID_TEXT_WINDOW_STYLE, /* EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_OPT_ID */\n"
    "    OPT_ID_TUTORIAL_HINTS, /* " + MARKER + " */\n"
    "    OPT_ID_COUNT\n"
)

# H2: declaracao do getter, junto ao do XP-AL.
OLD_GETTER_DECL = "bool8 OptionMenu_IsExpShareEnabled(void);\n"
NEW_GETTER_DECL = (
    "bool8 OptionMenu_IsExpShareEnabled(void);\n"
    "bool8 OptionMenu_IsTutorialHintsEnabled(void);\n"
)

# ---------------------------------------------------------------------------
# src/option_menu.c
# ---------------------------------------------------------------------------
# C0: STATIC_ASSERT da invariante do espelho em task data, depois de tOptBase.
OLD_TOPTBASE = "#define tOptBase       2\n"
NEW_TOPTBASE = (
    "#define tOptBase       2\n"
    "\n"
    "// " + MARKER + ": o menu espelha todas as opcoes nos dados da task\n"
    "// (slots tOptBase .. tOptBase + OPT_ID_COUNT - 1); NUM_TASK_DATA\n"
    "// cresceu 16 -> 17 em task.h para a 15a opcao caber (2 + 15 = 17).\n"
    "STATIC_ASSERT(OPT_ID_COUNT + 2 <= NUM_TASK_DATA, option_menu_task_data_fits);\n"
)

# C1: nome da opcao (coluna do '=' igual as vizinhas: indice 42).
OLD_NAMES_COMMENT = "// Nomes das 13 opcoes (pt-BR sem acento)\n"
NEW_NAMES_COMMENT = "// Nomes das 14 opcoes (pt-BR sem acento)\n"
OLD_NAME_LINE = (
    'static const u8 sOptName_OverworldPoison[] = _("Dano de veneno fora da batalha");\n'
)
NEW_NAME_LINE = (
    'static const u8 sOptName_OverworldPoison[] = _("Dano de veneno fora da batalha");\n'
    'static const u8 sOptName_TutorialHints[]  = _("Dicas de objetivo");\n'
)

# C2: textos de ajuda (coluna do '=' igual as vizinhas: indice 40).
OLD_HELP_LINE = (
    'static const u8 sHelp_CatchCombo2[]      = _("pegar a mesma especie seguida.");\n'
)
NEW_HELP_LINE = (
    'static const u8 sHelp_CatchCombo2[]      = _("pegar a mesma especie seguida.");\n'
    'static const u8 sHelp_TutorialHints1[]  = _("Mostra dicas de para onde ir");\n'
    'static const u8 sHelp_TutorialHints2[]  = _("na jornada: mapa, Guia e inicio.");\n'
)

# C3: linha no menu, aba Batalha, logo depois de Compartilhar EXP.
OLD_BATTLE_ROW = (
    "    { OPT_ID_EXP_SHARE,    2, sOptName_ExpShare,    sChoices_OnOffMasc,   sHelp_ExpShare1,    sHelp_ExpShare2 },\n"
)
NEW_BATTLE_ROW = (
    "    { OPT_ID_EXP_SHARE,    2, sOptName_ExpShare,    sChoices_OnOffMasc,   sHelp_ExpShare1,    sHelp_ExpShare2 },\n"
    "    { OPT_ID_TUTORIAL_HINTS, 2, sOptName_TutorialHints, sChoices_OnOffMasc, sHelp_TutorialHints1, sHelp_TutorialHints2 },\n"
)

# C4: padrao ON em Options_InitDefaultsIfNeeded() (XP-AL, edit 1).
OLD_DEFAULT = (
    "    sExtraOptions.values[OPT_ID_EXP_SHARE]        = OPT_BOOL_ON;\n"
)
NEW_DEFAULT = (
    "    sExtraOptions.values[OPT_ID_EXP_SHARE]        = OPT_BOOL_ON;\n"
    "    sExtraOptions.values[OPT_ID_TUTORIAL_HINTS]   = OPT_BOOL_ON;\n"
)

# C5: novo jogo comeca com as dicas ligadas (XP-AL, edit 2: bloco inserido
# pelo XP-AL em Options_LoadToTask, quando sNewGameChoiceActive).
OLD_LOADTOTASK = (
    "    // " + MARKER_EXP_ALL + " (Eduardo, 2026-12-08): um novo jogo sempre\n"
    "    // comeca com Compartilhar EXP ligado. O jogador ainda pode\n"
    "    // desligar aqui mesmo na tela de escolha, e a opcao continua\n"
    "    // editavel depois (nao entra na trava do OptionIsLocked).\n"
    "    if (sNewGameChoiceActive)\n"
    "    {\n"
    "        sExtraOptions.values[OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
    "        gTasks[taskId].data[tOptBase + OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
    "    }\n"
)
NEW_LOADTOTASK = (
    "    // " + MARKER_EXP_ALL + " (Eduardo, 2026-12-08): um novo jogo sempre\n"
    "    // comeca com Compartilhar EXP ligado. O jogador ainda pode\n"
    "    // desligar aqui mesmo na tela de escolha, e a opcao continua\n"
    "    // editavel depois (nao entra na trava do OptionIsLocked).\n"
    "    // " + MARKER + " (Eduardo, 2026-12-11): o mesmo vale para\n"
    "    // Dicas de objetivo: um novo jogo sempre comeca com as dicas\n"
    "    // ligadas, e a opcao continua editavel depois.\n"
    "    if (sNewGameChoiceActive)\n"
    "    {\n"
    "        sExtraOptions.values[OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
    "        gTasks[taskId].data[tOptBase + OPT_ID_EXP_SHARE] = OPT_BOOL_ON;\n"
    "        sExtraOptions.values[OPT_ID_TUTORIAL_HINTS] = OPT_BOOL_ON;\n"
    "        gTasks[taskId].data[tOptBase + OPT_ID_TUTORIAL_HINTS] = OPT_BOOL_ON;\n"
    "    }\n"
)

# C6: excecao a trava em OptionIsLocked() (XP-AL, edit 3, texto pos-XP-AL).
OLD_LOCKED = (
    "// TRUE for the QoL options that lock after the new-game choice; the 3\n"
    "// native options are never locked, and neither is Compartilhar EXP:\n"
    "// Eduardo's decision (2026-12-08) is that Exp. All stays editable in\n"
    "// the options menu even after the new-game choice.\n"
    "static bool8 OptionIsLocked(u8 optionId)\n"
    "{\n"
    "    if (optionId == OPT_ID_TEXT_SPEED\n"
    "        || optionId == OPT_ID_BATTLE_STYLE\n"
    "        || optionId == OPT_ID_SOUND\n"
    "        || optionId == OPT_ID_EXP_SHARE)\n"
    "        return FALSE;\n"
    "    return OptionMenu_AreExtraOptionsLocked();\n"
    "}\n"
)
NEW_LOCKED = (
    "// TRUE for the QoL options that lock after the new-game choice; the 3\n"
    "// native options are never locked, and neither are Compartilhar EXP\n"
    "// and Dicas de objetivo: Eduardo's decisions (2026-12-08, 2026-12-11)\n"
    "// keep Exp. All and the objective hints editable in the options menu\n"
    "// even after the new-game choice.\n"
    "static bool8 OptionIsLocked(u8 optionId)\n"
    "{\n"
    "    if (optionId == OPT_ID_TEXT_SPEED\n"
    "        || optionId == OPT_ID_BATTLE_STYLE\n"
    "        || optionId == OPT_ID_SOUND\n"
    "        || optionId == OPT_ID_EXP_SHARE\n"
    "        || optionId == OPT_ID_TUTORIAL_HINTS)\n"
    "        return FALSE;\n"
    "    return OptionMenu_AreExtraOptionsLocked();\n"
    "}\n"
)

# C6b: variante pos-1.7.4 do C6. Na base 1.7.4 o Estilo da janela
# (OPT_ID_TEXT_WINDOW_STYLE) tambem ficou sempre editavel
# (EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_UNLOCKED), entao o comentario e a
# lista de excecoes do OptionIsLocked() ganharam uma linha. O script
# aceita os dois estados (pre e pos-1.7.4), fail-high se nenhum dos
# dois casar exatamente 1 vez, e preserva a excecao do Estilo da
# janela no estado novo. Re-checado na base real pos-1.7.4
# (scratch-ci121/upstream, ROM 47e35698...) em 2026-12-11: era a unica
# ancora quebrada deste script.
OLD_LOCKED_174 = (
    "// TRUE for the QoL options that lock after the new-game choice; the 3\n"
    "// native options are never locked, and neither are Compartilhar EXP and Estilo da janela:\n"
    "// Eduardo's decision (2026-12-08) is that Exp. All stays editable in\n"
    "// the options menu even after the new-game choice.\n"
    "static bool8 OptionIsLocked(u8 optionId)\n"
    "{\n"
    "    if (optionId == OPT_ID_TEXT_SPEED\n"
    "        || optionId == OPT_ID_BATTLE_STYLE\n"
    "        || optionId == OPT_ID_SOUND\n"
    "        || optionId == OPT_ID_EXP_SHARE\n"
    "        || optionId == OPT_ID_TEXT_WINDOW_STYLE) /* EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_UNLOCKED */\n"
    "        return FALSE;\n"
    "    return OptionMenu_AreExtraOptionsLocked();\n"
    "}\n"
)
NEW_LOCKED_174 = (
    "// TRUE for the QoL options that lock after the new-game choice; the 3\n"
    "// native options are never locked, and neither are Compartilhar EXP,\n"
    "// Estilo da janela and Dicas de objetivo: Eduardo's decisions\n"
    "// (2026-12-08, 2026-12-11) keep Exp. All, the window style and the\n"
    "// objective hints editable in the options menu even after the\n"
    "// new-game choice.\n"
    "static bool8 OptionIsLocked(u8 optionId)\n"
    "{\n"
    "    if (optionId == OPT_ID_TEXT_SPEED\n"
    "        || optionId == OPT_ID_BATTLE_STYLE\n"
    "        || optionId == OPT_ID_SOUND\n"
    "        || optionId == OPT_ID_EXP_SHARE\n"
    "        || optionId == OPT_ID_TEXT_WINDOW_STYLE /* EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6_UNLOCKED */\n"
    "        || optionId == OPT_ID_TUTORIAL_HINTS)\n"
    "        return FALSE;\n"
    "    return OptionMenu_AreExtraOptionsLocked();\n"
    "}\n"
)

# C7: comentario acima de OptionMenu_BeginNewGameChoice() (XP-AL, edit 4).
# O numero nao muda: 11 opcoes no pack - 2 editaveis = 9 travam (antes
# 10 - 1 = 9). So a frase sobre quem fica editavel muda.
OLD_COMMENT = (
    "// QoL options become locked. Compartilhar EXP stays editable (Eduardo,\n"
    "// 2026-12-08). The 3 native options (text speed, battle style, sound)\n"
)
NEW_COMMENT = (
    "// QoL options become locked. Compartilhar EXP and Dicas de objetivo\n"
    "// stay editable (Eduardo, 2026-12-08 and 2026-12-11). The 3 native\n"
    "// options (text speed, battle style, sound)\n"
)

# C8: pack de save: 10 -> 11 opcoes (indice 10 = byte 2, bits 4-5).
# Bits 6-7 de optionsExtraPacked[2] passam a ser os unicos de sobra.
OLD_PACK_COMMENT = (
    "// GEN_SETTINGS_WIRING_V1: persist the 10 extra QoL options in SaveBlock2 filler_90\n"
)
NEW_PACK_COMMENT = (
    "// GEN_SETTINGS_WIRING_V1: persist the 11 extra QoL options in SaveBlock2 filler_90\n"
)
OLD_PACK_ORDER = "// EXP_SHARE, SHINY_ODDS, CATCH_COMBO.\n"
NEW_PACK_ORDER = "// EXP_SHARE, SHINY_ODDS, CATCH_COMBO, TUTORIAL_HINTS.\n"
OLD_IDS_DECL = "static const u8 sExtraOptionIds[10] =\n"
NEW_IDS_DECL = "static const u8 sExtraOptionIds[11] =\n"
OLD_IDS_TAIL = "    OPT_ID_CATCH_COMBO,\n"
NEW_IDS_TAIL = "    OPT_ID_CATCH_COMBO,\n    OPT_ID_TUTORIAL_HINTS,\n"
OLD_MAX_DECL = "static const u8 sExtraOptionMaxValues[10] =\n"
NEW_MAX_DECL = "static const u8 sExtraOptionMaxValues[11] =\n"
OLD_MAX_TAIL = "    1, // CATCH_COMBO (bool)\n"
NEW_MAX_TAIL = "    1, // CATCH_COMBO (bool)\n    1, // TUTORIAL_HINTS (bool)\n"
OLD_LOOP = "    for (i = 0; i < 10; i++)\n"
NEW_LOOP = "    for (i = 0; i < 11; i++)\n"
OLD_SPARE_MASK = (
    "    gSaveBlock2Ptr->optionsExtraPacked[2] &= 0x0F; // spare bits stay 0\n"
)
NEW_SPARE_MASK = (
    "    gSaveBlock2Ptr->optionsExtraPacked[2] &= 0x3F; // bits 6-7 stay 0 (spare)\n"
)
OLD_SPARE_CHECK = "    if (gSaveBlock2Ptr->optionsExtraPacked[2] & 0xF0)\n"
NEW_SPARE_CHECK = "    if (gSaveBlock2Ptr->optionsExtraPacked[2] & 0xC0)\n"

# C9: getter publico, paralelo exato ao do XP-AL.
OLD_GETTER = (
    "bool8 OptionMenu_IsExpShareEnabled(void)\n"
    "{\n"
    "    return OptionMenu_GetOptionValue(OPT_ID_EXP_SHARE) == OPT_BOOL_ON;\n"
    "}\n"
)
NEW_GETTER = (
    "bool8 OptionMenu_IsExpShareEnabled(void)\n"
    "{\n"
    "    return OptionMenu_GetOptionValue(OPT_ID_EXP_SHARE) == OPT_BOOL_ON;\n"
    "}\n"
    "\n"
    "bool8 OptionMenu_IsTutorialHintsEnabled(void)\n"
    "{\n"
    "    return OptionMenu_GetOptionValue(OPT_ID_TUTORIAL_HINTS) == OPT_BOOL_ON;\n"
    "}\n"
)

# ---------------------------------------------------------------------------
# include/task.h - T1: NUM_TASK_DATA 16 -> 17 (ver docstring).
# ---------------------------------------------------------------------------
OLD_NUM_TASK_DATA = "#define NUM_TASK_DATA 16\n"
NEW_NUM_TASK_DATA = (
    "// " + MARKER + " (1.8): 16 -> 17. O menu de opcoes espelha uma opcao\n"
    "// por slot de task data a partir de tOptBase 2; com 15 opcoes\n"
    "// (OPT_ID_COUNT) ele precisa dos slots 2..16. struct Task cresce\n"
    "// 2 bytes (so EWRAM); o formato de save nao muda.\n"
    "#define NUM_TASK_DATA 17\n"
)

# ---------------------------------------------------------------------------
# include/global.h - G1: so o comentario (o array continua [3]).
# ---------------------------------------------------------------------------
OLD_PACKED_COMMENT = (
    "             u8 optionsExtraPacked[3]; // 10 extra QoL options, 2 bits each, in OPT_ID order (see option_menu.h)\n"
)
NEW_PACKED_COMMENT = (
    "             u8 optionsExtraPacked[3]; // 11 extra QoL options, 2 bits each, in OPT_ID order (see option_menu.h)\n"
)


def read_text(path):
    if not os.path.exists(path):
        raise RuntimeError(f"Ficheiro obrigatorio nao encontrado: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def require_count(src, needle, expected, where):
    found = src.count(needle)
    if found != expected:
        raise RuntimeError(
            f"Ancora em {where}: esperava {expected} ocorrencia(s) de "
            f"{needle!r}, achou {found}"
        )


def _replace(src, old, new, where, label, changed, skip_if_present):
    """Troca old -> new (1x, ou todas se old==NEW_LOOP). Idempotente."""
    if skip_if_present in src:
        changed.append(f"{label}: ja aplicado (SKIPPED)")
        return src
    require_count(src, old, 1 if old != OLD_LOOP else 3, where)
    src = src.replace(old, new)
    changed.append(label)
    return src


def patch_option_menu_h(src):
    changed = []
    if "OPT_ID_TUTORIAL_HINTS" in src:
        changed.append("enum: OPT_ID_TUTORIAL_HINTS ja presente (SKIPPED)")
    else:
        require_count(src, OLD_ENUM_TAIL, 1, OPTION_MENU_H)
        src = src.replace(OLD_ENUM_TAIL, NEW_ENUM_TAIL, 1)
        changed.append("enum: OPT_ID_TUTORIAL_HINTS adicionado (ultimo)")
    if "OptionMenu_IsTutorialHintsEnabled" in src:
        changed.append("getter decl: ja presente (SKIPPED)")
    else:
        require_count(src, OLD_GETTER_DECL, 1, OPTION_MENU_H)
        src = src.replace(OLD_GETTER_DECL, NEW_GETTER_DECL, 1)
        changed.append("getter decl: OptionMenu_IsTutorialHintsEnabled")
    return src, changed


def patch_option_menu_c(src):
    changed = []

    # Pre-condicoes: XP-AL aplicado + wiring da trava presente.
    if MARKER_EXP_ALL not in src:
        raise RuntimeError(
            "Pre-requisito nao encontrado em src/option_menu.c: XP-AL "
            "(1.6) nao aplicado (marcador " + MARKER_EXP_ALL + " ausente). "
            "Rode apply_edu_exp_all_default_on_16.py antes deste script."
        )
    if "EWRAM_DATA static bool8 sNewGameChoiceActive = FALSE;" not in src:
        raise RuntimeError(
            "Pre-requisito nao encontrado em src/option_menu.c: "
            "sNewGameChoiceActive (wiring passo 30) ausente."
        )
    if "static bool8 OptionIsLocked(u8 optionId)" not in src:
        raise RuntimeError(
            "Pre-requisito nao encontrado em src/option_menu.c: "
            "OptionIsLocked() (trava, item 10) ausente."
        )

    src = _replace(src, OLD_TOPTBASE, NEW_TOPTBASE, OPTION_MENU_C,
                   "assert: STATIC_ASSERT task-data", changed,
                   "option_menu_task_data_fits")
    src = _replace(src, OLD_NAMES_COMMENT, NEW_NAMES_COMMENT, OPTION_MENU_C,
                   "comentario: 13 -> 14 nomes", changed,
                   NEW_NAMES_COMMENT)
    src = _replace(src, OLD_NAME_LINE, NEW_NAME_LINE, OPTION_MENU_C,
                   "nome: sOptName_TutorialHints", changed,
                   "sOptName_TutorialHints")
    src = _replace(src, OLD_HELP_LINE, NEW_HELP_LINE, OPTION_MENU_C,
                   "ajuda: sHelp_TutorialHints1/2", changed,
                   "sHelp_TutorialHints1")
    src = _replace(src, OLD_BATTLE_ROW, NEW_BATTLE_ROW, OPTION_MENU_C,
                   "menu: linha na aba Batalha apos EXP_SHARE", changed,
                   "OPT_ID_TUTORIAL_HINTS, 2, sOptName_TutorialHints")
    src = _replace(src, OLD_DEFAULT, NEW_DEFAULT, OPTION_MENU_C,
                   "default: OPT_ID_TUTORIAL_HINTS = OPT_BOOL_ON", changed,
                   "sExtraOptions.values[OPT_ID_TUTORIAL_HINTS]")
    src = _replace(src, OLD_LOADTOTASK, NEW_LOADTOTASK, OPTION_MENU_C,
                   "novo jogo: forca ON em Options_LoadToTask", changed,
                   "gTasks[taskId].data[tOptBase + OPT_ID_TUTORIAL_HINTS] = OPT_BOOL_ON;")
    # C6 state-aware: aceita o estado pre-1.7.4 (OLD_LOCKED) e o
    # pos-1.7.4 (OLD_LOCKED_174, com Estilo da janela destravado).
    if "|| optionId == OPT_ID_TUTORIAL_HINTS)" in src:
        changed.append("trava: OptionIsLocked() exclui "
                       "OPT_ID_TUTORIAL_HINTS: ja aplicado (SKIPPED)")
    else:
        n_old = src.count(OLD_LOCKED)
        n_174 = src.count(OLD_LOCKED_174)
        if (n_old, n_174) == (1, 0):
            src = src.replace(OLD_LOCKED, NEW_LOCKED, 1)
        elif (n_old, n_174) == (0, 1):
            src = src.replace(OLD_LOCKED_174, NEW_LOCKED_174, 1)
        else:
            raise RuntimeError(
                f"Ancora em {OPTION_MENU_C}: OptionIsLocked() esperava "
                f"1 ocorrencia de exatamente uma variante (pre-1.7.4 ou "
                f"pos-1.7.4), achou pre={n_old} pos174={n_174}"
            )
        changed.append("trava: OptionIsLocked() exclui OPT_ID_TUTORIAL_HINTS")
    src = _replace(src, OLD_COMMENT, NEW_COMMENT, OPTION_MENU_C,
                   "comentario: EXP + dicas editaveis (9 travam)", changed,
                   "Compartilhar EXP and Dicas de objetivo")
    src = _replace(src, OLD_PACK_COMMENT, NEW_PACK_COMMENT, OPTION_MENU_C,
                   "pack: comentario 10 -> 11 opcoes", changed,
                   NEW_PACK_COMMENT)
    src = _replace(src, OLD_PACK_ORDER, NEW_PACK_ORDER, OPTION_MENU_C,
                   "pack: ordem inclui TUTORIAL_HINTS", changed,
                   NEW_PACK_ORDER)
    src = _replace(src, OLD_IDS_DECL, NEW_IDS_DECL, OPTION_MENU_C,
                   "pack: sExtraOptionIds[10] -> [11]", changed,
                   NEW_IDS_DECL)
    src = _replace(src, OLD_IDS_TAIL, NEW_IDS_TAIL, OPTION_MENU_C,
                   "pack: OPT_ID_TUTORIAL_HINTS no fim da lista", changed,
                   "    OPT_ID_TUTORIAL_HINTS,\n")
    src = _replace(src, OLD_MAX_DECL, NEW_MAX_DECL, OPTION_MENU_C,
                   "pack: sExtraOptionMaxValues[10] -> [11]", changed,
                   NEW_MAX_DECL)
    src = _replace(src, OLD_MAX_TAIL, NEW_MAX_TAIL, OPTION_MENU_C,
                   "pack: max 1 (bool) para TUTORIAL_HINTS", changed,
                   "    1, // TUTORIAL_HINTS (bool)\n")
    if NEW_LOOP in src and "for (i = 0; i < 11; i++)" in src:
        changed.append("pack: lacos ja em 11 (SKIPPED)")
    else:
        require_count(src, OLD_LOOP, 3, OPTION_MENU_C)
        src = src.replace(OLD_LOOP, NEW_LOOP)
        changed.append("pack: 3 lacos i < 10 -> i < 11")
    src = _replace(src, OLD_SPARE_MASK, NEW_SPARE_MASK, OPTION_MENU_C,
                   "pack: mascara de sobra 0x0F -> 0x3F", changed,
                   NEW_SPARE_MASK)
    src = _replace(src, OLD_SPARE_CHECK, NEW_SPARE_CHECK, OPTION_MENU_C,
                   "pack: validacao de sobra 0xF0 -> 0xC0", changed,
                   NEW_SPARE_CHECK)
    src = _replace(src, OLD_GETTER, NEW_GETTER, OPTION_MENU_C,
                   "getter: OptionMenu_IsTutorialHintsEnabled", changed,
                   "bool8 OptionMenu_IsTutorialHintsEnabled(void)")
    return src, changed


def patch_task_h(src):
    changed = []
    if "NUM_TASK_DATA 17" in src:
        changed.append("NUM_TASK_DATA: ja 17 (SKIPPED)")
    else:
        require_count(src, OLD_NUM_TASK_DATA, 1, TASK_H)
        src = src.replace(OLD_NUM_TASK_DATA, NEW_NUM_TASK_DATA, 1)
        changed.append("NUM_TASK_DATA: 16 -> 17")
    return src, changed


def patch_global_h(src):
    changed = []
    if NEW_PACKED_COMMENT in src:
        changed.append("global.h: comentario ja 11 (SKIPPED)")
    else:
        require_count(src, OLD_PACKED_COMMENT, 1, GLOBAL_H)
        src = src.replace(OLD_PACKED_COMMENT, NEW_PACKED_COMMENT, 1)
        changed.append("global.h: comentario 10 -> 11 opcoes (array segue [3])")
    return src, changed


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Toggle 'Dicas de objetivo' no menu de opcoes (1.8)."
    )
    parser.add_argument("--repo", default=".",
                        help="caminho da raiz da arvore do jogo")
    parser.add_argument("--dry-run", action="store_true",
                        help="so confere as ancoras, nao escreve nada")
    parser.add_argument("--check", action="store_true",
                        help="so valida as pre-condicoes e ancoras, sem gravar")
    args = parser.parse_args(argv)

    os.chdir(args.repo)

    # Pre-voo em memoria: se qualquer ancora falhar, nada e gravado.
    try:
        new_h, changed_h = patch_option_menu_h(
            read_text(OPTION_MENU_H))
        new_c, changed_c = patch_option_menu_c(
            read_text(OPTION_MENU_C))
        new_task, changed_task = patch_task_h(read_text(TASK_H))
        new_global, changed_global = patch_global_h(read_text(GLOBAL_H))
    except RuntimeError as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1

    changed = [(OPTION_MENU_H, changed_h), (OPTION_MENU_C, changed_c),
               (TASK_H, changed_task), (GLOBAL_H, changed_global)]

    if args.dry_run or args.check:
        mode = "dry-run" if args.dry_run else "check"
        print(f"[{mode}] ancoras ok, mudancas previstas:")
        for path, items in changed:
            for c in items:
                print(f"  - {path}: {c}")
        return 0

    old = {OPTION_MENU_H: read_text(OPTION_MENU_H),
           OPTION_MENU_C: read_text(OPTION_MENU_C),
           TASK_H: read_text(TASK_H),
           GLOBAL_H: read_text(GLOBAL_H)}
    new = {OPTION_MENU_H: new_h, OPTION_MENU_C: new_c,
           TASK_H: new_task, GLOBAL_H: new_global}
    wrote_any = False
    for path in (OPTION_MENU_H, OPTION_MENU_C, TASK_H, GLOBAL_H):
        if new[path] != old[path]:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new[path])
            wrote_any = True
    if not wrote_any:
        print("SKIPPED (tudo ja aplicado)")
        return 0
    for path, items in changed:
        for c in items:
            print(f"{path}: {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
