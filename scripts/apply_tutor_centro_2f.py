#!/usr/bin/env python3
"""
apply_tutor_centro_2f.py - Tutor de golpes no 2o andar dos 16 Centros Pokemon.

Pedido do Eduardo (2026-12-10 21:48 BRT): um tutor numa das cabines do 2o andar
dos Centros Pokemon, igual ao vendedor de pedras Mega, para ensinar os golpes
que os Pokemons ja esqueceram ou podem aprender.

Desenho (ver DESIGN.md nesta pasta):
- NPC TUTOR na cabine da esquerda, (2,2), sprite OBJ_EVENT_GFX_FAT_MAN (o
  mesmo do Move Reminder vanilla de Fallarbor), MOVEMENT_TYPE_FACE_DOWN.
  O balconista da Mega fica em (6,2); as cabines (1,2) e (10,2) ficam livres.
- Motor: zero codigo novo. Reusa o Move Reminder vanilla:
  ChooseMonForMoveRelearner + IsSelectedMonEgg + TeachMoveRelearnerMove
  (src/move_relearner.c), cuja lista e GetMoveRelearnerMoves() (src/pokemon.c):
  todos os golpes de level-up com nivel <= nivel do Pokemon que ele nao
  conhece — esquecidos E nunca aprendidos. E a mesma lista do reaprender pelo
  Summary (1.6) e da senhora de Fallarbor.
- Preco: TUTOR_PRICE_HEART_SCALES = 0 (RECOMENDADO: gratis, igual ao Summary;
  cobrar pelo mesmo servico que o Summary da de graca faria do NPC uma
  armadilha). Com = 1, o gerador emite o fluxo de pagamento de Fallarbor
  (checkitem ITEM_HEART_SCALE -> YESNO -> removeitem). Decisao do Eduardo.
- Sem campo de save novo, sem flag nova (usa FLAG_TEMP_1 como Fallarbor),
  sem item novo, sem .c novo. Um golpe por conversa (padrao vanilla).
- Pre-condicao fail-high: Fatia 3 aplicada nos 16 mapas (balconista presente,
  sem eventos Cable Club, sem warps de troca). NPCs extras preservados
  (Youngster de Mauville em (8,8), Woman 5 de Mossdeep em (11,7)) — o script
  so ADICIONA o tutor, nao remove nada.
- --dry-run real, --check so valida, fail-high em ancoras, idempotente.
"""

import argparse
import json
import os
import sys

# Recomendacao: gratis (0). Alternativa documentada: 1 ESC. CORACAO por golpe
# (paridade com Fallarbor) — trocar esta constante gera o fluxo de pagamento.
TUTOR_PRICE_HEART_SCALES = 0

TUTOR_X = 2
TUTOR_Y = 2
TUTOR_GFX = "OBJ_EVENT_GFX_FAT_MAN"

MAPS_2F = [
    "BattleFrontier_PokemonCenter_2F",
    "DewfordTown_PokemonCenter_2F",
    "EverGrandeCity_PokemonCenter_2F",
    "FallarborTown_PokemonCenter_2F",
    "FortreeCity_PokemonCenter_2F",
    "LavaridgeTown_PokemonCenter_2F",
    "LilycoveCity_PokemonCenter_2F",
    "MauvilleCity_PokemonCenter_2F",
    "MossdeepCity_PokemonCenter_2F",
    "OldaleTown_PokemonCenter_2F",
    "PacifidlogTown_PokemonCenter_2F",
    "PetalburgCity_PokemonCenter_2F",
    "RustboroCity_PokemonCenter_2F",
    "SlateportCity_PokemonCenter_2F",
    "SootopolisCity_PokemonCenter_2F",
    "VerdanturfTown_PokemonCenter_2F",
]

CABLE_CLUB_SCRIPTS = {
    "Common_EventScript_UnionRoomAttendant",
    "Common_EventScript_WirelessClubAttendant",
    "Common_EventScript_DirectCornerAttendant",
    "CableClub_EventScript_MysteryGiftMan",
}

TRADE_WARP_DESTS = {
    "MAP_UNION_ROOM",
    "MAP_TRADE_CENTER",
}

PRESERVED_EXTRA_NPCS = {
    "MauvilleCity_PokemonCenter_2F": {
        "graphics_id": "OBJ_EVENT_GFX_YOUNGSTER",
        "x": 8,
        "y": 8,
        "script": "MauvilleCity_PokemonCenter_2F_EventScript_Youngster",
    },
    "MossdeepCity_PokemonCenter_2F": {
        "graphics_id": "OBJ_EVENT_GFX_WOMAN_5",
        "x": 11,
        "y": 7,
        "script": "MossdeepCity_PokemonCenter_2F_EventScript_Woman5",
    },
}


def tutor_script_name(map_name):
    return f"{map_name}_EventScript_MoveTutor"


def tutor_text_prefix(map_name):
    return f"{map_name}_Text_MoveTutor"


def build_tutor_block(map_name, price=TUTOR_PRICE_HEART_SCALES):
    """Bloco .inc do tutor. price=0 -> gratis; price>=1 -> cobra price ESCs."""
    script = tutor_script_name(map_name)
    txt = tutor_text_prefix(map_name)

    if price >= 1:
        ask_teach = f"""{script}_AskTeachMove::
\tcheckitem ITEM_HEART_SCALE
\tgoto_if_eq VAR_RESULT, FALSE, {script}_NoHeartScale
\tmsgbox {txt}_PriceAsk, MSGBOX_YESNO
\tswitch VAR_RESULT
\tcase NO, {script}_ComeBack
\tgoto {script}_ChooseMon
\tend

{script}_NoHeartScale::
\tmsgbox {txt}_ComeBackWithHeartScale, MSGBOX_DEFAULT
\trelease
\tend
"""
        after_teach = f"""\tmsgbox {txt}_HandedOverHeartScale, MSGBOX_DEFAULT
\tremoveitem ITEM_HEART_SCALE
"""
        price_texts = f"""
{txt}_PriceAsk:
\t.string "Ensinar um golpe custa {price}\\n"
\t.string "ESC. CORACAO. Quer\\n"
\t.string "continuar?$"

{txt}_ComeBackWithHeartScale:
\t.string "Se o seu POKEMON quer\\n"
\t.string "aprender um golpe, volte\\n"
\t.string "com um ESC. CORACAO.$"

{txt}_HandedOverHeartScale:
\t.string "{{PLAYER}} entregou um ESC.\\n"
\t.string "CORACAO\\n"
\t.string "em troca.$"
"""
    else:
        ask_teach = f"""{script}_AskTeachMove::
\tmsgbox {txt}_Ask, MSGBOX_YESNO
\tswitch VAR_RESULT
\tcase NO, {script}_ComeBack
\tgoto {script}_ChooseMon
\tend
"""
        after_teach = ""
        price_texts = f"""
{txt}_Ask:
\t.string "Quer que eu ensine um golpe\\n"
\t.string "para o seu POKEMON?$"
"""

    return f"""
{script}::
\tlock
\tfaceplayer
\tgoto_if_set FLAG_TEMP_1, {script}_AskTeachMove
\tmsgbox {txt}_Intro, MSGBOX_DEFAULT
\tsetflag FLAG_TEMP_1
\tgoto {script}_AskTeachMove
\tend

{ask_teach}
{script}_ChooseMon::
\tmsgbox {txt}_WhichMon, MSGBOX_DEFAULT
\tspecial ChooseMonForMoveRelearner
\twaitstate
\tgoto_if_eq VAR_0x8004, PARTY_NOTHING_CHOSEN, {script}_ComeBack
\tspecial IsSelectedMonEgg
\tgoto_if_eq VAR_RESULT, TRUE, {script}_CantTeachEgg
\tgoto_if_eq VAR_0x8005, 0, {script}_NoMoveToTeachMon
\tgoto {script}_ChooseMove
\tend

{script}_ChooseMove::
\tmsgbox {txt}_WhichMove, MSGBOX_DEFAULT
\tspecial TeachMoveRelearnerMove
\twaitstate
\tgoto_if_eq VAR_0x8004, 0, {script}_ChooseMon
{after_teach}\tmsgbox {txt}_Taught, MSGBOX_DEFAULT
\tgoto {script}_ComeBack
\tend

{script}_NoMoveToTeachMon::
\tmsgbox {txt}_NoMove, MSGBOX_DEFAULT
\tgoto {script}_ChooseMon
\tend

{script}_CantTeachEgg::
\tmsgbox {txt}_Egg, MSGBOX_DEFAULT
\tgoto {script}_ChooseMon
\tend

{script}_ComeBack::
\tmsgbox {txt}_ComeBack, MSGBOX_DEFAULT
\trelease
\tend

{txt}_Intro:
\t.string "Eu sou o TUTOR de golpes.\\p"
\t.string "Eu ensino qualquer golpe que\\n"
\t.string "seu POKEMON ja aprendeu\\n"
\t.string "ou pode aprender.$"
{price_texts}
{txt}_WhichMon:
\t.string "Qual POKEMON vai aprender?$"

{txt}_WhichMove:
\t.string "Qual golpe devo ensinar?$"

{txt}_NoMove:
\t.string "Desculpe...\\p"
\t.string "Nao ha nenhum golpe que eu\\n"
\t.string "possa ensinar a esse POKEMON.$"

{txt}_Egg:
\t.string "Um OVO nao pode aprender\\n"
\t.string "golpes.$"

{txt}_Taught:
\t.string "Pronto! Seu POKEMON aprendeu\\n"
\t.string "o golpe!$"

{txt}_ComeBack:
\t.string "Volte quando quiser ensinar\\n"
\t.string "outro golpe!$"
"""


def _fail(msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def is_trade_warp(w):
    return w.get("dest_map") in TRADE_WARP_DESTS


def verify_map_2f_json(map_name):
    """Pre-condicao: Fatia 3 aplicada; tutor ainda nao instalado."""
    path = f"data/maps/{map_name}/map.json"
    if not os.path.exists(path):
        return f"[FAIL] Arquivo ausente: {path}"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    objs = data.get("object_events", [])
    warps = data.get("warp_events", [])
    clerk_script = f"{map_name}_EventScript_MegaMartClerk"
    tutor_script = tutor_script_name(map_name)
    if not any(o.get("script") == clerk_script for o in objs):
        return f"[FAIL] Balconista da Mega ausente em {path} (Fatia 3 nao aplicada?)"
    if any(o.get("script") in CABLE_CLUB_SCRIPTS for o in objs):
        return f"[FAIL] Eventos Cable Club ainda presentes em {path}"
    if any(is_trade_warp(w) for w in warps):
        return f"[FAIL] Warps de troca ainda presentes em {path}"
    if any(o.get("script") == tutor_script for o in objs):
        return None  # ja aplicado: ok, idempotente
    extra = PRESERVED_EXTRA_NPCS.get(map_name)
    if extra is not None and not any(
        o.get("script") == extra["script"]
        and o.get("graphics_id") == extra["graphics_id"]
        and o.get("x") == extra["x"]
        and o.get("y") == extra["y"]
        for o in objs
    ):
        return f"[FAIL] NPC extra ausente em {path}: {extra['script']}"
    return None


def verify_scripts_inc(map_name):
    """Ancora: script do balconista presente no scripts.inc."""
    path = f"data/maps/{map_name}/scripts.inc"
    if not os.path.exists(path):
        return f"[FAIL] Arquivo ausente: {path}"
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    clerk_script = f"{map_name}_EventScript_MegaMartClerk"
    if clerk_script not in text:
        return f"[FAIL] Ancora ausente em {path}: {clerk_script}"
    return None


def patch_map_2f_json(map_name, dry_run=False):
    path = f"data/maps/{map_name}/map.json"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    objs = data.get("object_events", [])
    tutor_script = tutor_script_name(map_name)
    if any(o.get("script") == tutor_script for o in objs):
        print(f"[SKIP] {path} (tutor ja instalado)")
        return False
    if any(o.get("x") == TUTOR_X and o.get("y") == TUTOR_Y for o in objs):
        _fail(f"Cabine ({TUTOR_X},{TUTOR_Y}) ocupada em {path}")
    tutor_obj = {
        "graphics_id": TUTOR_GFX,
        "x": TUTOR_X,
        "y": TUTOR_Y,
        "elevation": 3,
        "movement_type": "MOVEMENT_TYPE_FACE_DOWN",
        "movement_range_x": 0,
        "movement_range_y": 0,
        "trainer_type": "TRAINER_TYPE_NONE",
        "trainer_sight_or_berry_tree_id": "0",
        "script": tutor_script,
        "flag": "0",
    }
    objs.append(tutor_obj)
    data["object_events"] = objs
    dumped = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if dry_run:
        print(f"[DRY-RUN] {path}: adicionaria tutor em ({TUTOR_X},{TUTOR_Y})")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(dumped)
        print(f"[OK] {path}: tutor instalado em ({TUTOR_X},{TUTOR_Y})")
    return True


def patch_scripts_inc(map_name, dry_run=False):
    path = f"data/maps/{map_name}/scripts.inc"
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    tutor_script = tutor_script_name(map_name)
    if tutor_script in text:
        print(f"[SKIP] {path} (bloco do tutor ja presente)")
        return False
    clerk_script = f"{map_name}_EventScript_MegaMartClerk"
    if clerk_script not in text:
        _fail(f"Ancora ausente em {path}: {clerk_script}")
    block = build_tutor_block(map_name)
    if dry_run:
        print(f"[DRY-RUN] {path}: adicionaria bloco {tutor_script}")
    else:
        with open(path, "a", encoding="utf-8") as f:
            f.write(block)
        print(f"[OK] {path}: bloco {tutor_script} adicionado")
    return True


def build_all_checks():
    errors = []
    for m in MAPS_2F:
        for check in (verify_map_2f_json(m), verify_scripts_inc(m)):
            if check is not None:
                errors.append(check)
    return errors


def main():
    parser = argparse.ArgumentParser(
        description="Instala o Tutor de golpes no 2o andar dos 16 Centros Pokemon."
    )
    parser.add_argument("--repo", default=".", help="Raiz da arvore do jogo.")
    parser.add_argument("--dry-run", action="store_true", help="Simula alteracoes sem gravar arquivos.")
    parser.add_argument("--check", action="store_true", help="So roda a pre-validacao, sem gravar nada.")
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

    for m in MAPS_2F:
        patch_map_2f_json(m, dry_run=args.dry_run)
        patch_scripts_inc(m, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
