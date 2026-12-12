#!/usr/bin/env python3
"""
apply_tutorial_abertura_18.py - Tutorial de abertura (item E, fase 1) da 1.8.

Cena estilo Soul Gold (o que o Eduardo mostrou em 2026-12-11 00:47 BRT):
ao sair de Littleroot pela primeira vez, um doutor para o jogador, explica
os controles e o proximo passo, e da uma Potion. So roteiro (scripts +
textos, sem codigo novo de motor).

O que faz (4 arquivos, tudo por acrescimo, nada removido):
1. ``include/constants/flags.h``: FLAG_UNUSED_0x04B vira
   FLAG_TUTORIAL_ABERTURA_18 (cena ja feita, uma vez so) e FLAG_UNUSED_0x04C
   vira FLAG_HIDE_LITTLEROOT_TOWN_DOCTOR (esconde o doutor fora da cena).
2. ``data/scripts/new_game.inc`` (EventScript_ResetAllMapFlags): o doutor
   comeca escondido, como o FAT_MAN de Littleroot (setflag no new game).
3. ``data/maps/LittlerootTown/map.json``: objeto do doutor
   (OBJ_EVENT_GFX_SCIENTIST_1, (10,3), LOCALID 9) + 2 coord triggers na
   saida norte (10,1) e (11,1), var VAR_LITTLEROOT_TOWN_STATE == 4.
4. ``data/maps/LittlerootTown/scripts.inc``: ``.set LOCALID_DOCTOR, 9`` +
   bloco do tutorial (triggers, cena, textos em pt-BR sem acentos).

Como a cena funciona (espelho do vanilla):
- Gatilho: os triggers da saida norte ja existem para o Twin
  (NeedPokemonTriggerLeft/Right, VAR_LITTLEROOT_TOWN_STATE == 0, antes do
  resgate). O tutorial reusa o mesmo par de tiles com o estado 4, que e o
  estado depois da mae dar os RUNNING SHOES (SetReceivedRunningShoes) — ou
  seja, o jogador ja tem o inicial, ja passou pelo lab e ja tem os tenis
  quando o doutor aparece. O script ainda confere FLAG_RESCUED_BIRCH.
- O doutor aparece com ``addobject`` (mesmo padrao da mae em
  GoInsideWithMom: o objeto fica escondido pela flag e so aparece na cena),
  anda ate o jogador, fala, e some com ``removeobject`` no fim. A flag de
  esconder nunca e limpa: fora da cena ele nao existe no mapa.
- Pulavel: "Quer uma explicacao rapida sobre como jogar?" (YESNO). Se NAO,
  pula a explicacao e vai direto para a Potion. Se SIM, 2 caixas curtas
  (controles + proximo passo: OLDALE).
- Uma vez so: FLAG_TUTORIAL_ABERTURA_18, setada no fim da cena. O trigger
  continua existindo (o estado 4 e permanente), mas o script termina na
  hora se a flag ja estiver setada — sem lock, sem travar o jogador.
- Sem Potion dupla: se FLAG_RECEIVED_POTION_OLDALE ja estiver setada (o
  jogador ja pegou a de Oldale), a cena pula o ``giveitem``. E se o
  tutorial der a Potion, ele tambem seta FLAG_RECEIVED_POTION_OLDALE, para
  o funcionario de Oldale nao dar uma segunda (ele passa a so explicar o
  Mart, que e o comportamento vanilla de ``goto_if_set`` dele). Decisao
  documentada: uma Potion gratis no comeco, quem quer que a entregue.
- Bolsa cheia: ``giveitem`` retorna FALSE, a cena mostra o aviso e termina
  SEM setar a flag — na proxima saida a cena repete e o jogador pode
  receber a Potion. (Na pratica quase impossivel: a bolsa esta vazia no
  comeco do jogo.)

Pre-condicoes (fail-high: se uma ancora nao bater exatamente, aborta sem
gravar nada):
- Arvore Modern Emerald do pin (d8-verify/pristine), com os scripts de
  Littleroot no estado vanilla: NeedPokemonTriggerLeft/Right, estado 4
  apos os Running Shoes, FAT_MAN em ResetAllMapFlags.
- FLAG_RESCUED_BIRCH tem que continuar sendo setada pelo fluxo do inicial
  (Route101 BirchsBag). A cadeia 1.6/1.7 mexe nesse script (DexNav, 9
  iniciais) sem remover o setflag — conferir na integracao com a arvore
  real; aqui o script NAO toca Route101 (verificacao: byte-identico).
- Textos medidos na arvore (charmap.txt + gFontNormalLatinGlyphWidths):
  max. 2 linhas por caixa, 216 px por linha. Medicao feita pelo teste
  (test_tutorial_abertura_18.py); a linha mais larga tem 158 px
  ("Ola, {PLAYER}! Espera um pouco!", com nome de 7 letras).

O que depende do plano de adaptacao da Soul Gold (AINDA NAO SAIU):
- As falas exatas do doutor. As falas aqui sao provisorias, escritas no
  espirito da cena da captura (doutor explica + da Potion); se o plano
  trouxer as falas da Soul Gold, e so trocar os .string.
- A ordem exata dos beats da cena (parar -> perguntar -> explicar -> dar
  a Potion). A ordem aqui segue a captura do Eduardo e o design
  (DESIGN-TUTORIAL-SETA.md §2 forma E, §3 E, §5).
- O sprite exato do doutor. Aqui: OBJ_EVENT_GFX_SCIENTIST_1 (jaleco
  branco, o "cientista" vanilla usado no pessoal da Devon). Na captura da
  Soul Gold o doutor e um jovem de cabelo castanho, oculos e jaleco — nao
  ha sprite vanilla identico. Se o plano trouxer o sprite da Soul Gold, e
  so trocar o graphics_id no map.json.
- A mensagem de obtencao da Potion e a padrao do motor (a mesma da
  captura: "put away the Potion in the Medicine pocket."), nao e texto
  deste script.

Decisoes documentadas (fora do escopo / pendentes):
- NAO ha pergunta "Quer dicas de para onde ir?" no inicio do jogo: isso
  e a decisao pendente §6.4 do design, fora do escopo aprovado. So o
  toggle em OPCOES (outro agente) controla as dicas.
- O tutorial de abertura dispara INDEPENDENTE do toggle de dicas: e uma
  cena unica de abertura, nao um marcador permanente. (Se o Eduardo
  decidir depois que o toggle tem que desligar ate a cena, e um
  ``goto_if_unset`` a mais no trigger.)
- A explicacao aponta OLDALE como proximo passo. E a dica imediata da
  cena de abertura, nao o sistema de objetivos (tabela de marcos) — que
  continua sendo trabalho dos itens B/C da fase 1.

Flags escolhidas (verificacao de nao-colisao):
- 0x4B (FLAG_TUTORIAL_ABERTURA_18) e 0x4C (FLAG_HIDE_LITTLEROOT_TOWN_DOCTOR),
  do bloco FLAG_UNUSED_0x04B..0x04F, definido como "Unused Flag" no pin.
- Grep na arvore do pin: 0x04B..0x04F nao sao referenciados por nenhum
  script ou .c/.h fora de flags.h. Grep em grafica-18/upload-*/scripts:
  nenhum script do projeto reivindica 0x04B..0x04F. Os blocos vizinhos JA
  reivindicados por outros trabalhos sao 0x28F (perfil ADM, upload-17) e
  0x290..0x2AE (conquistas, 1.9) — por isso nao foram usados.
- Risco residual: um script futuro da 1.9 reivindicar 0x4B/0x4C. Mitigado
  pelo fail-high (a linha exata "Unused Flag" tem que existir) e pelos
  nomes descritivos; se colidir, o script aborta em vez de sobrescrever.
- FLAG_TEMP_* NAO foi usada: temp nao persiste entre mapas e a cena tem
  que acontecer uma vez so, para sempre.

Uso:
  python3 apply_tutorial_abertura_18.py --repo <raiz-da-arvore> [--dry-run | --check]
"""

import argparse
import json
import os
import re
import sys

FLAGS_REL = "include/constants/flags.h"
NEW_GAME_REL = "data/scripts/new_game.inc"
MAP_JSON_REL = "data/maps/LittlerootTown/map.json"
SCRIPTS_REL = "data/maps/LittlerootTown/scripts.inc"

FLAG_DONE = "FLAG_TUTORIAL_ABERTURA_18"
FLAG_DONE_VAL = 0x4B
FLAG_HIDE = "FLAG_HIDE_LITTLEROOT_TOWN_DOCTOR"
FLAG_HIDE_VAL = 0x4C

DOCTOR_GFX = "OBJ_EVENT_GFX_SCIENTIST_1"
DOCTOR_X = 10
DOCTOR_Y = 3
DOCTOR_LOCALID = 9

TUTORIAL_LABELS = [
    "LittlerootTown_EventScript_TutorialAberturaTriggerLeft",
    "LittlerootTown_EventScript_TutorialAberturaTriggerRight",
    "LittlerootTown_EventScript_TutorialAbertura",
    "LittlerootTown_EventScript_TutorialAberturaSkip",
    "LittlerootTown_EventScript_TutorialAberturaGive",
    "LittlerootTown_EventScript_TutorialAberturaBagFull",
    "LittlerootTown_EventScript_TutorialAberturaFinish",
    "LittlerootTown_EventScript_TutorialAberturaDone",
    "LittlerootTown_EventScript_Doctor",
    "LittlerootTown_EventScript_DoctorDone",
    "LittlerootTown_Text_TutorialAberturaIntro",
    "LittlerootTown_Text_TutorialAberturaAsk",
    "LittlerootTown_Text_TutorialAberturaExplain1",
    "LittlerootTown_Text_TutorialAberturaExplain2",
    "LittlerootTown_Text_TutorialAberturaSkip",
    "LittlerootTown_Text_TutorialAberturaPotion",
    "LittlerootTown_Text_TutorialAberturaGoodbye",
    "LittlerootTown_Text_TutorialAberturaBagFull",
    "LittlerootTown_Text_TutorialAberturaTalkWait",
    "LittlerootTown_Text_TutorialAberturaTalkDone",
]

TUTORIAL_BLOCK = """
LittlerootTown_EventScript_TutorialAberturaTriggerLeft::
\tgoto_if_set FLAG_TUTORIAL_ABERTURA_18, LittlerootTown_EventScript_TutorialAberturaDone
\tgoto_if_unset FLAG_RESCUED_BIRCH, LittlerootTown_EventScript_TutorialAberturaDone
\tlockall
\tplayse SE_PIN
\taddobject LOCALID_DOCTOR
\tapplymovement LOCALID_DOCTOR, LittlerootTown_Movement_DoctorApproach
\twaitmovement 0
\tapplymovement LOCALID_DOCTOR, Common_Movement_ExclamationMark
\twaitmovement 0
\tgoto LittlerootTown_EventScript_TutorialAbertura
\tend

LittlerootTown_EventScript_TutorialAberturaTriggerRight::
\tgoto_if_set FLAG_TUTORIAL_ABERTURA_18, LittlerootTown_EventScript_TutorialAberturaDone
\tgoto_if_unset FLAG_RESCUED_BIRCH, LittlerootTown_EventScript_TutorialAberturaDone
\tlockall
\tplayse SE_PIN
\taddobject LOCALID_DOCTOR
\tsetobjectxy LOCALID_DOCTOR, 11, 3
\tapplymovement LOCALID_DOCTOR, LittlerootTown_Movement_DoctorApproach
\twaitmovement 0
\tapplymovement LOCALID_DOCTOR, Common_Movement_ExclamationMark
\twaitmovement 0
\tgoto LittlerootTown_EventScript_TutorialAbertura
\tend

LittlerootTown_Movement_DoctorApproach:
\twalk_up
\twalk_in_place_faster_up
\tstep_end

LittlerootTown_Movement_DoctorLeave:
\twalk_down
\tstep_end

LittlerootTown_EventScript_TutorialAbertura::
\tmsgbox LittlerootTown_Text_TutorialAberturaIntro, MSGBOX_DEFAULT
\tmsgbox LittlerootTown_Text_TutorialAberturaAsk, MSGBOX_YESNO
\tgoto_if_eq VAR_RESULT, NO, LittlerootTown_EventScript_TutorialAberturaSkip
\tmsgbox LittlerootTown_Text_TutorialAberturaExplain1, MSGBOX_DEFAULT
\tmsgbox LittlerootTown_Text_TutorialAberturaExplain2, MSGBOX_DEFAULT
\tgoto LittlerootTown_EventScript_TutorialAberturaGive
\tend

LittlerootTown_EventScript_TutorialAberturaSkip::
\tmsgbox LittlerootTown_Text_TutorialAberturaSkip, MSGBOX_DEFAULT
\tgoto LittlerootTown_EventScript_TutorialAberturaGive
\tend

LittlerootTown_EventScript_TutorialAberturaGive::
\tgoto_if_set FLAG_RECEIVED_POTION_OLDALE, LittlerootTown_EventScript_TutorialAberturaFinish
\tgiveitem ITEM_POTION
\tgoto_if_eq VAR_RESULT, FALSE, LittlerootTown_EventScript_TutorialAberturaBagFull
\tsetflag FLAG_RECEIVED_POTION_OLDALE
\tmsgbox LittlerootTown_Text_TutorialAberturaPotion, MSGBOX_DEFAULT
\tgoto LittlerootTown_EventScript_TutorialAberturaFinish
\tend

LittlerootTown_EventScript_TutorialAberturaBagFull::
\tmsgbox LittlerootTown_Text_TutorialAberturaBagFull, MSGBOX_DEFAULT
\tclosemessage
\tapplymovement LOCALID_DOCTOR, LittlerootTown_Movement_DoctorLeave
\twaitmovement 0
\tremoveobject LOCALID_DOCTOR
\treleaseall
\tend

LittlerootTown_EventScript_TutorialAberturaFinish::
\tmsgbox LittlerootTown_Text_TutorialAberturaGoodbye, MSGBOX_DEFAULT
\tclosemessage
\tsetflag FLAG_TUTORIAL_ABERTURA_18
\tapplymovement LOCALID_DOCTOR, LittlerootTown_Movement_DoctorLeave
\twaitmovement 0
\tremoveobject LOCALID_DOCTOR
\treleaseall
\tend

LittlerootTown_EventScript_TutorialAberturaDone::
\tend

@ Fala direta com o doutor (inalcancavel no fluxo normal: ele so existe
@ durante a cena). Fallback defensivo, nao parte da cena.
LittlerootTown_EventScript_Doctor::
\tlock
\tfaceplayer
\tgoto_if_set FLAG_TUTORIAL_ABERTURA_18, LittlerootTown_EventScript_DoctorDone
\tmsgbox LittlerootTown_Text_TutorialAberturaTalkWait, MSGBOX_DEFAULT
\trelease
\tend

LittlerootTown_EventScript_DoctorDone::
\tmsgbox LittlerootTown_Text_TutorialAberturaTalkDone, MSGBOX_DEFAULT
\trelease
\tend

@ Textos provisorios em pt-BR sem acentos (ver docstring: as falas exatas
@ do doutor dependem do plano de adaptacao da Soul Gold, ainda pendente).
@ Limite medido: max. 2 linhas por caixa, 216 px por linha.
LittlerootTown_Text_TutorialAberturaIntro:
\t.string "Ola, {PLAYER}! Espera um pouco!\\p"
\t.string "Eu sou o DOUTOR. Vi que voce\\n"
\t.string "esta comecando sua jornada!$"

LittlerootTown_Text_TutorialAberturaAsk:
\t.string "Quer uma explicacao rapida\\n"
\t.string "sobre como jogar?$"

LittlerootTown_Text_TutorialAberturaExplain1:
\t.string "Use o direcional para andar.\\n"
\t.string "Aperte A para falar e checar.\\p"
\t.string "Aperte B para correr com os\\n"
\t.string "RUNNING SHOES.$"

LittlerootTown_Text_TutorialAberturaExplain2:
\t.string "Va para OLDALE, ao norte.\\n"
\t.string "La tem CENTRO POKEMON.\\p"
\t.string "Se o seu POKEMON cansar,\\n"
\t.string "cure ele no CENTRO POKEMON.$"

LittlerootTown_Text_TutorialAberturaSkip:
\t.string "Tudo bem! Boa sorte!\\n"
\t.string "Toma isto, vai precisar!$"

LittlerootTown_Text_TutorialAberturaPotion:
\t.string "Uma POTION cura 20 de HP\\n"
\t.string "do seu POKEMON.\\p"
\t.string "Use na BOLSA quando\\n"
\t.string "precisar!$"

LittlerootTown_Text_TutorialAberturaGoodbye:
\t.string "Boa viagem, treinador!\\n"
\t.string "OLDALE fica logo ao norte!$"

LittlerootTown_Text_TutorialAberturaBagFull:
\t.string "Sua BOLSA esta cheia!\\n"
\t.string "Volte quando tiver espaco!$"

LittlerootTown_Text_TutorialAberturaTalkWait:
\t.string "Estou esperando voce\\n"
\t.string "sair da cidade...$"

LittlerootTown_Text_TutorialAberturaTalkDone:
\t.string "Boa viagem! OLDALE fica\\n"
\t.string "logo ao norte!$"
"""


def _fail(msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def _read(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        _fail(f"Arquivo ausente ou ilegivel: {path} ({e})")


def _read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        _fail(f"map.json ausente ou invalido: {path} ({e})")


def _unused_flag_line(text, name, val):
    """Linha exata 'Unused Flag' para a flag (ou None se ja foi renomeada)."""
    pat = re.compile(
        r"^#define %s\s+0x%02X // Unused Flag$" % (re.escape(name), val), re.M
    )
    return pat.search(text)


def verify_flags_h():
    """Ancora: linhas FLAG_UNUSED_0x04B/0x04C exatas, ou ja renomeadas."""
    text = _read(FLAGS_REL)
    for name, val, new in (
        ("FLAG_UNUSED_0x04B", FLAG_DONE_VAL, FLAG_DONE),
        ("FLAG_UNUSED_0x04C", FLAG_HIDE_VAL, FLAG_HIDE),
    ):
        unused = _unused_flag_line(text, name, val)
        renamed = re.search(
            r"^#define %s\s+0x%02X\b" % (re.escape(new), val), text, re.M
        )
        if renamed is not None and unused is None:
            continue  # ja aplicado: ok, idempotente
        if unused is None or renamed is not None:
            return (
                f"[FAIL] {FLAGS_REL}: esperava exatamente uma linha "
                f"'#define {name}  0x{val:02X} // Unused Flag' (ou a renomeada "
                f"'{new}'); outra coisa ocupa 0x{val:02X} — possivel colisao, abortar."
            )
        if len(_unused_flag_line(text, name, val).group(0)) == 0:
            return f"[FAIL] {FLAGS_REL}: linha {name} vazia?"
    return None


def verify_new_game_inc():
    text = _read(NEW_GAME_REL)
    anchor = "\tsetflag FLAG_HIDE_LITTLEROOT_TOWN_FAT_MAN\n"
    if text.count(anchor) != 1:
        return (
            f"[FAIL] {NEW_GAME_REL}: ancora esperada 1x, achada "
            f"{text.count(anchor)}x: {anchor.strip()}"
        )
    return None


def verify_map_json():
    data = _read_json(MAP_JSON_REL)
    objs = data.get("object_events", [])
    triggers = data.get("coord_events", [])
    if any(o.get("script") == "LittlerootTown_EventScript_Doctor" for o in objs):
        return None  # ja aplicado: ok, idempotente
    if len(objs) != 8:
        return (
            f"[FAIL] {MAP_JSON_REL}: esperava 8 object_events (vanilla), "
            f"achei {len(objs)}"
        )
    if any(o.get("x") == DOCTOR_X and o.get("y") == DOCTOR_Y for o in objs):
        return (
            f"[FAIL] {MAP_JSON_REL}: tile ({DOCTOR_X},{DOCTOR_Y}) ocupado — "
            f"o doutor nao cabe ali"
        )
    # Ancora: os triggers vanilla da saida norte (Twin) existem.
    for x, val in ((10, "0"), (11, "0")):
        if not any(
            t.get("type") == "trigger"
            and t.get("x") == x
            and t.get("y") == 1
            and t.get("var") == "VAR_LITTLEROOT_TOWN_STATE"
            and str(t.get("var_value")) == val
            for t in triggers
        ):
            return (
                f"[FAIL] {MAP_JSON_REL}: trigger vanilla ausente em ({x},1) "
                f"com VAR_LITTLEROOT_TOWN_STATE == {val}"
            )
    if any(
        t.get("type") == "trigger"
        and t.get("x") in (10, 11)
        and t.get("y") == 1
        and str(t.get("var_value")) == "4"
        for t in triggers
    ):
        return (
            f"[FAIL] {MAP_JSON_REL}: trigger do tutorial ja existe sem o "
            f"doutor — estado inconsistente, abortar"
        )
    return None


def verify_scripts_inc():
    text = _read(SCRIPTS_REL)
    anchors = [
        "LittlerootTown_EventScript_NeedPokemonTriggerLeft::",
        "LittlerootTown_EventScript_NeedPokemonTriggerRight::",
        ".set LOCALID_BIRCH, 8",
        "\tsetvar VAR_LITTLEROOT_TOWN_STATE, 4",
    ]
    for a in anchors:
        if text.count(a) != 1:
            return (
                f"[FAIL] {SCRIPTS_REL}: ancora esperada 1x, achada "
                f"{text.count(a)}x: {a.strip()}"
            )
    present = [lbl for lbl in TUTORIAL_LABELS if lbl in text]
    if present and len(present) != len(TUTORIAL_LABELS):
        return (
            f"[FAIL] {SCRIPTS_REL}: bloco do tutorial parcial "
            f"({len(present)}/{len(TUTORIAL_LABELS)} rotulos presentes: "
            f"{present[:3]}...) — estado inconsistente, abortar"
        )
    return None


def patch_flags_h(dry_run=False):
    text = _read(FLAGS_REL)
    changed = False
    for name, val, new, comment in (
        (
            "FLAG_UNUSED_0x04B",
            FLAG_DONE_VAL,
            FLAG_DONE,
            "Tutorial de abertura (1.8): cena do doutor em Littleroot",
        ),
        (
            "FLAG_UNUSED_0x04C",
            FLAG_HIDE_VAL,
            FLAG_HIDE,
            "Esconde o doutor do tutorial de abertura em Littleroot",
        ),
    ):
        old_line = _unused_flag_line(text, name, val)
        if old_line is None:
            print(f"[SKIP] {FLAGS_REL} ({new} ja definida)")
            continue
        new_line = f"#define {new}  0x{val:02X} // {comment}"
        text = text[: old_line.start()] + new_line + text[old_line.end() :]
        changed = True
        print(
            f"[{'DRY-RUN' if dry_run else 'OK'}] {FLAGS_REL}: "
            f"{name} -> {new} (0x{val:02X})"
        )
    if changed and not dry_run:
        with open(FLAGS_REL, "w", encoding="utf-8") as f:
            f.write(text)
    return changed


def patch_new_game_inc(dry_run=False):
    text = _read(NEW_GAME_REL)
    anchor = "\tsetflag FLAG_HIDE_LITTLEROOT_TOWN_FAT_MAN\n"
    insert = "\tsetflag FLAG_HIDE_LITTLEROOT_TOWN_DOCTOR\n"
    if insert in text:
        print(f"[SKIP] {NEW_GAME_REL} (doutor ja escondido no new game)")
        return False
    if text.count(anchor) != 1:
        _fail(f"Ancora ausente em {NEW_GAME_REL}: {anchor.strip()}")
    text = text.replace(anchor, anchor + insert, 1)
    if dry_run:
        print(f"[DRY-RUN] {NEW_GAME_REL}: adicionaria {insert.strip()}")
    else:
        with open(NEW_GAME_REL, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"[OK] {NEW_GAME_REL}: {insert.strip()} adicionado")
    return True


def patch_map_json(dry_run=False):
    data = _read_json(MAP_JSON_REL)
    objs = data.get("object_events", [])
    if any(o.get("script") == "LittlerootTown_EventScript_Doctor" for o in objs):
        print(f"[SKIP] {MAP_JSON_REL} (doutor ja instalado)")
        return False
    if any(o.get("x") == DOCTOR_X and o.get("y") == DOCTOR_Y for o in objs):
        _fail(f"Tile ({DOCTOR_X},{DOCTOR_Y}) ocupado em {MAP_JSON_REL}")
    doctor_obj = {
        "graphics_id": DOCTOR_GFX,
        "x": DOCTOR_X,
        "y": DOCTOR_Y,
        "elevation": 3,
        "movement_type": "MOVEMENT_TYPE_FACE_UP",
        "movement_range_x": 0,
        "movement_range_y": 0,
        "trainer_type": "TRAINER_TYPE_NONE",
        "trainer_sight_or_berry_tree_id": "0",
        "script": "LittlerootTown_EventScript_Doctor",
        "flag": FLAG_HIDE,
    }
    objs.append(doctor_obj)
    data["object_events"] = objs
    triggers = data.get("coord_events", [])
    for x, script in (
        (10, "LittlerootTown_EventScript_TutorialAberturaTriggerLeft"),
        (11, "LittlerootTown_EventScript_TutorialAberturaTriggerRight"),
    ):
        triggers.append(
            {
                "type": "trigger",
                "x": x,
                "y": 1,
                "elevation": 3,
                "var": "VAR_LITTLEROOT_TOWN_STATE",
                "var_value": "4",
                "script": script,
            }
        )
    data["coord_events"] = triggers
    dumped = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if dry_run:
        print(
            f"[DRY-RUN] {MAP_JSON_REL}: adicionaria doutor em "
            f"({DOCTOR_X},{DOCTOR_Y}) + 2 triggers de saida"
        )
    else:
        with open(MAP_JSON_REL, "w", encoding="utf-8") as f:
            f.write(dumped)
        print(
            f"[OK] {MAP_JSON_REL}: doutor em ({DOCTOR_X},{DOCTOR_Y}) + "
            f"2 triggers de saida"
        )
    return True


def patch_scripts_inc(dry_run=False):
    text = _read(SCRIPTS_REL)
    if all(lbl in text for lbl in TUTORIAL_LABELS):
        print(f"[SKIP] {SCRIPTS_REL} (bloco do tutorial ja presente)")
        return False
    anchor = ".set LOCALID_BIRCH, 8\n"
    if text.count(anchor) != 1:
        _fail(f"Ancora ausente em {SCRIPTS_REL}: {anchor.strip()}")
    if ".set LOCALID_DOCTOR, 9" not in text:
        text = text.replace(anchor, anchor + ".set LOCALID_DOCTOR, 9\n", 1)
    if not text.endswith("\n"):
        text += "\n"
    text += TUTORIAL_BLOCK
    if dry_run:
        print(f"[DRY-RUN] {SCRIPTS_REL}: adicionaria .set + bloco do tutorial")
    else:
        with open(SCRIPTS_REL, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"[OK] {SCRIPTS_REL}: .set LOCALID_DOCTOR + bloco do tutorial")
    return True


def build_all_checks():
    errors = []
    for check in (
        verify_flags_h,
        verify_new_game_inc,
        verify_map_json,
        verify_scripts_inc,
    ):
        err = check()
        if err is not None:
            errors.append(err)
    return errors


def main():
    parser = argparse.ArgumentParser(
        description="Instala o tutorial de abertura (doutor em Littleroot, 1.8)."
    )
    parser.add_argument("--repo", default=".", help="Raiz da arvore do jogo.")
    parser.add_argument(
        "--dry-run", action="store_true", help="Simula alteracoes sem gravar arquivos."
    )
    parser.add_argument(
        "--check", action="store_true", help="So roda a pre-validacao, sem gravar nada."
    )
    args = parser.parse_args()

    os.chdir(args.repo)

    errors = build_all_checks()
    if args.check:
        if errors:
            for err in errors:
                print(err, file=sys.stderr)
            print("[CHECK-FAIL] Pre-validacao falhou.", file=sys.stderr)
            sys.exit(1)
        print("[CHECK-OK] Todas as ancoras conferem (ou ja aplicadas).")
        sys.exit(0)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        print("[ABORT] Falha na pre-validacao: nenhum arquivo foi gravado.", file=sys.stderr)
        sys.exit(1)

    patch_flags_h(dry_run=args.dry_run)
    patch_new_game_inc(dry_run=args.dry_run)
    patch_map_json(dry_run=args.dry_run)
    patch_scripts_inc(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
