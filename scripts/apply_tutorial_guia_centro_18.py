#!/usr/bin/env python3
"""
apply_tutorial_guia_centro_18.py - NPC "Guia" no 1o andar dos 16 Centros Pokemon.

Fase 1 do Tutorial (item C) da 1.8, aprovada pelo Eduardo em 2026-12-11 00:53 BRT.
Ver DESIGN-TUTORIAL-SETA.md (grafica-18/scratch-tutorial-seta/), secao 4
(tabela de 13 marcos) e secao 5 (fase 1: B + C + E + toggle).

O que faz:
- Adiciona um NPC Guia no 1F de cada um dos 16 Centros Pokemon, sempre no
  mesmo tile (2,4), sprite OBJ_EVENT_GFX_MAN_2, MOVEMENT_TYPE_FACE_RIGHT.
  Ao falar com ele, o Guia diz para onde ir agora, conforme o objetivo atual.
- O dialogo usa o special CONTRATADO com o agente do modulo de objetivos
  (nome fixo, nao mudar): `special Special_TutorialGetObjective`, que poe o id do
  objetivo (0..12, ou 0xFF = nenhum) em VAR_RESULT (0x800D). O script
  ramifica com `compare VAR_RESULT, N` / `goto_if_eq` para 13 textos
  (um por marco, pt-BR SEM acentos) e uma fala generica para 0xFF.
- O NPC SO fala: nao toca em motor, nao da item, nao teleporta.

Posicao (2,4) — verificada na arvore pin (d8-verify/pristine/):
- Metatile de piso 0x3202 nos dois layouts de 1F (LAYOUT_POKEMON_CENTER_1F
  e LAYOUT_LAVARIDGE_TOWN_POKEMON_CENTER_1F); o script confere isso no
  map.bin de cada mapa antes de gravar (fail-high).
- Tile livre nos 16 mapas (uniao de ocupacao medida: nenhum object/warp/bg
  em (2,4)); nao bloqueia portas (6,8)/(7,8), escada do 2F (1,6), balcao
  (fileira y=2) nem o PC. O jogador chega por (2,5), (3,4) ou (1,4),
  todos piso livre. O NPC de (2,3) — presente em 8 mapas — fica logo
  acima; o Guia fica abaixo dele, sem sobrepor ninguem.
- Nenhum Centro 1F ficou sem slot/posicao: 16/16 receberam o Guia.

Sprite OBJ_EVENT_GFX_MAN_2 — justificativa: homem adulto de bone verde e
camisa vermelha, visual simpatico e proximo do NPC da rota no video de
referencia da Soul Gold que o Eduardo mandou (rapaz de bone que avisa o
novato no caminho, em tom de conversa). Nao e usado em NENHUM dos 16
mapas 1F, entao o Guia nao se confunde com nenhum NPC existente.

Tom das falas (referencia: video da Soul Gold, 2026-12-11 00:56 BRT):
NPC simpatico que avisa o jogador novato no caminho, em tom de conversa,
nao de manual — curto, direto ("Oi! ... Vai la!", "Cuidado por la!").
Cada texto tem no maximo 2 linhas de caixa de mensagem, sem \\p.

Larguras medidas na arvore (gFontNormalLatinGlyphWidths em src/fonts.c +
charmap.txt, letterSpacing 0, limite 216 px/linha). Pior linha: 175 px
(id 12, linha 2). Tabela completa (id: linha1/linha2 em px):
  0: 142/144   1: 133/148   2: 154/150   3: 145/148   4: 136/151
  5: 135/168   6: 122/167   7: 167/142   8: 156/161   9: 133/131
  10: 140/144  11: 146/150  12: 131/175  generica: 134/159
O teste (test_tutorial_guia_centro_18.py, mesma pasta) remede tudo a
partir da arvore e falha se alguma linha passar de 216 px ou de 2 linhas.

Toggle (dependencia do modulo de objetivos — ler com atencao):
- O NPC existe sempre, mas a dica so aparece com o toggle de dicas ON.
- CONTRATO: quando o toggle esta OFF (ou nao ha objetivo), o special
  TutorialGetObjective poe 0xFF em VAR_RESULT, e o script cai na fala
  generica. Este script DEPENDE disso do agente do modulo de objetivos.
- Se o special dele nao fizer isso, o script continua funcionando do
  mesmo jeito: 0xFF (ou qualquer id fora de 0..12) cai na fala generica.
  Nao foi inventado nenhum outro mecanismo de leitura do toggle aqui.

Pre-condicoes fail-high (nada e gravado se qualquer uma falhar):
- Ancora: script da enfermeira `{Mapa}_EventScript_Nurse` presente no
  scripts.inc e como object event no map.json de cada mapa.
- Tile (2,4) livre (sem object/warp/bg) e piso 0x3202 no layout do mapa.
- Nenhum NPC extra e removido: o script so ADICIONA o Guia.
- Idempotente: se Guia (object + bloco) ja existir, pula o mapa; se so
  um dos dois existir (estado parcial), aborta sem gravar.

Uso: --repo (padrao "."), --dry-run (simula), --check (so valida).
Modelo: grafica-18/upload-174/scripts/apply_tutor_centro_2f.py.
"""

import argparse
import json
import os
import struct
import sys

GUIDE_X = 2
GUIDE_Y = 4
GUIDE_GFX = "OBJ_EVENT_GFX_MAN_2"
GUIDE_MOVEMENT = "MOVEMENT_TYPE_FACE_RIGHT"
# Metatile de piso livre do interior do Centro (layouts PokemonCenter_1F
# e LavaridgeTown_PokemonCenter_1F, 14x9). Verificado no map.bin.
FLOOR_METATILE = 0x3202
LAYOUT_WIDTH = 14

MAPS_1F = [
    "BattleFrontier_PokemonCenter_1F",
    "DewfordTown_PokemonCenter_1F",
    "EverGrandeCity_PokemonCenter_1F",
    "FallarborTown_PokemonCenter_1F",
    "FortreeCity_PokemonCenter_1F",
    "LavaridgeTown_PokemonCenter_1F",
    "LilycoveCity_PokemonCenter_1F",
    "MauvilleCity_PokemonCenter_1F",
    "MossdeepCity_PokemonCenter_1F",
    "OldaleTown_PokemonCenter_1F",
    "PacifidlogTown_PokemonCenter_1F",
    "PetalburgCity_PokemonCenter_1F",
    "RustboroCity_PokemonCenter_1F",
    "SlateportCity_PokemonCenter_1F",
    "SootopolisCity_PokemonCenter_1F",
    "VerdanturfTown_PokemonCenter_1F",
]

# Textos do Guia (pt-BR SEM acentos, tom de conversa — ref. Soul Gold).
# Cada objetivo tem exatamente 2 linhas; a generica tambem. Larguras em px
# medidas na arvore, ver docstring (limite 216 px/linha).
# Ordem = tabela de marcos do DESIGN-TUTORIAL-SETA.md, secao 4.
OBJECTIVE_TEXTS = [
    # 0 — sem inicial: Rota 101 / Lab. do Birch
    ("Oi! O Prof. BIRCH precisa de",
     "ajuda la na Rota 101. Vai la!"),
    # 1 — sem Potion de Oldale
    ("Oi! Passa em Oldale e pega",
     "uma Potion com o rapaz de la."),
    # 2 — Devon Goods nao entregue: Petalburg Woods -> Rustboro
    ("Oi! Leva as Mercadorias Devon",
     "para o Sr. Stone em Rustboro."),
    # 3 — carta do Steven nao entregue: Dewford
    ("Oi! O Steven esta esperando",
     "uma carta em Dewford. Vai la!"),
    # 4 — ins. 2: Slateport -> Mauville
    ("Oi! Segue para Slateport e",
     "depois para Mauville, beleza?"),
    # 5 — ins. 3: Monte Chimney
    ("Oi! Sobe o Monte Chimney e",
     "ve o que a Equipe Magma apronta."),
    # 6 — ins. 4: ginasio de Petalburg (Norman)
    ("Oi! Seu pai te espera no",
     "Ginasio de Petalburg. Boa sorte!"),
    # 7 — ins. 5: esconderijo em Lilycove
    ("Oi! Da uma olhada no esconderijo",
     "em Lilycove. Cuidado por la!"),
    # 8 — ins. 6-7: Mossdeep -> Caverna Submarina
    ("Oi! Vai para Mossdeep e depois",
     "mergulha na Caverna Submarina."),
    # 9 — Orbe recebido: Sootopolis
    ("Oi! Corre para Sootopolis.",
     "A cidade precisa de voce!"),
    # 10 — Sootopolis resolvida: Pilar do Ceu
    ("Oi! Acorda o Rayquaza la no",
     "Pilar do Ceu. So ele resolve!"),
    # 11 — sem entrar na Liga: Ever Grande
    ("Oi! A Liga Pokemon te espera",
     "em Ever Grande. Vai com tudo!"),
    # 12 — campeao (pos-jogo): Fronteira / Pokedex
    ("Oi! Que tal a Fronteira de",
     "Batalha? Ou completar a Pokedex?"),
]

# Fala generica: sem objetivo (id 0xFF) ou dicas desligadas em OPCOES
# (o special poe 0xFF quando o toggle esta OFF — ver docstring).
GENERIC_TEXT = (
    "Oi! Aqui a gente cura seus",
    "POKEMON de graca. Pode voltar!",
)

# Larguras medidas na arvore (px, FONT_NORMAL, letterSpacing 0).
# (id, linha1, linha2). O teste remede tudo a partir de src/fonts.c.
MEASURED_WIDTHS = {
    0: (142, 144), 1: (133, 148), 2: (154, 150), 3: (145, 148),
    4: (136, 151), 5: (135, 168), 6: (122, 167), 7: (167, 142),
    8: (156, 161), 9: (133, 131), 10: (140, 144), 11: (146, 150),
    12: (131, 175), "generic": (134, 159),
}
MAX_LINE_WIDTH_PX = 216


def guide_script_name(map_name):
    return f"{map_name}_EventScript_TutorialGuide"


def guide_text_prefix(map_name):
    return f"{map_name}_Text_TutorialGuide"


def build_guide_block(map_name):
    """Bloco .inc do Guia: special -> ramificacao por id -> texto."""
    script = guide_script_name(map_name)
    txt = guide_text_prefix(map_name)

    branches = []
    for i in range(len(OBJECTIVE_TEXTS)):
        branches.append(f"\tcompare VAR_RESULT, {i}\n\tgoto_if_eq {script}_Obj{i}")
    branches_txt = "".join(b + "\n" for b in branches)

    obj_labels = []
    for i in range(len(OBJECTIVE_TEXTS)):
        obj_labels.append(
            f"{script}_Obj{i}::\n"
            f"\tmsgbox {txt}_Obj{i}, MSGBOX_DEFAULT\n"
            f"\trelease\n"
            f"\tend\n\n"
        )
    obj_labels_txt = "".join(obj_labels)

    texts = []
    for i, (line1, line2) in enumerate(OBJECTIVE_TEXTS):
        texts.append(
            f"{txt}_Obj{i}:\n"
            f"\t.string \"{line1}\\n\"\n"
            f"\t.string \"{line2}$\"\n\n"
        )
    texts.append(
        f"{txt}_Generic:\n"
        f"\t.string \"{GENERIC_TEXT[0]}\\n\"\n"
        f"\t.string \"{GENERIC_TEXT[1]}$\"\n"
    )
    texts_txt = "".join(texts)

    return f"""
{script}::
\tlock
\tfaceplayer
\tspecial Special_TutorialGetObjective
\tcompare VAR_RESULT, 0xFF
\tgoto_if_eq {script}_Generic
{branches_txt}\tgoto {script}_Generic
\tend

{obj_labels_txt}{script}_Generic::
\tmsgbox {txt}_Generic, MSGBOX_DEFAULT
\trelease
\tend

{texts_txt}"""


def _fail(msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def _load_layouts():
    """Retorna {layout_id: (width, map.bin path)} a partir de layouts.json."""
    with open("data/layouts/layouts.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    layouts = {}
    for entry in data["layouts"]:
        layouts[entry["id"]] = (
            entry["width"],
            entry["blockdata_filepath"],
        )
    return layouts


def _tile_is_floor(layouts, layout_id, x, y):
    """Confere no map.bin se o tile (x,y) do layout e piso livre 0x3202."""
    if layout_id not in layouts:
        return f"layout desconhecido: {layout_id}"
    width, bin_path = layouts[layout_id]
    if not os.path.exists(bin_path):
        return f"map.bin ausente: {bin_path}"
    with open(bin_path, "rb") as f:
        raw = f.read()
    n = len(raw) // 2
    idx = y * width + x
    if idx >= n:
        return f"tile ({x},{y}) fora do layout {layout_id}"
    val = struct.unpack(f"<{n}H", raw)[idx]
    if val != FLOOR_METATILE:
        return (
            f"tile ({x},{y}) do layout {layout_id} nao e piso livre "
            f"(metatile 0x{val:04X}, esperado 0x{FLOOR_METATILE:04X})"
        )
    return None


def verify_map_1f_json(map_name, layouts):
    """Pre-condicao: enfermeira presente, tile (2,4) livre e piso, Guia ausente."""
    path = f"data/maps/{map_name}/map.json"
    if not os.path.exists(path):
        return f"[FAIL] Arquivo ausente: {path}"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    objs = data.get("object_events", [])
    warps = data.get("warp_events", [])
    bg_events = data.get("bg_events", [])
    coord_events = data.get("coord_events", [])
    nurse_script = f"{map_name}_EventScript_Nurse"
    guide_script = guide_script_name(map_name)
    if not any(o.get("script") == nurse_script for o in objs):
        return f"[FAIL] Enfermeira ausente em {path} (ancora nao bate)"
    guide_present = any(o.get("script") == guide_script for o in objs)
    if guide_present:
        return None  # ja aplicado: ok, idempotente
    for ev_list, kind in (
        (objs, "object event"),
        (warps, "warp"),
        (bg_events, "bg event"),
        (coord_events, "coord event"),
    ):
        if any(e.get("x") == GUIDE_X and e.get("y") == GUIDE_Y for e in ev_list):
            return (
                f"[FAIL] Tile ({GUIDE_X},{GUIDE_Y}) ocupado por {kind} em {path}"
            )
    floor_err = _tile_is_floor(layouts, data.get("layout"), GUIDE_X, GUIDE_Y)
    if floor_err is not None:
        return f"[FAIL] {floor_err} (mapa {map_name})"
    return None


def verify_scripts_inc(map_name):
    """Ancora: script da enfermeira presente no scripts.inc."""
    path = f"data/maps/{map_name}/scripts.inc"
    if not os.path.exists(path):
        return f"[FAIL] Arquivo ausente: {path}"
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    nurse_script = f"{map_name}_EventScript_Nurse"
    if nurse_script not in text:
        return f"[FAIL] Ancora ausente em {path}: {nurse_script}"
    return None


def verify_partial_state(map_name):
    """Estado parcial (Guia so num dos dois arquivos) e erro, nao idempotencia."""
    map_path = f"data/maps/{map_name}/map.json"
    inc_path = f"data/maps/{map_name}/scripts.inc"
    guide_script = guide_script_name(map_name)
    obj_present = False
    if os.path.exists(map_path):
        with open(map_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        obj_present = any(
            o.get("script") == guide_script for o in data.get("object_events", [])
        )
    inc_present = False
    if os.path.exists(inc_path):
        with open(inc_path, "r", encoding="utf-8") as f:
            inc_present = guide_script in f.read()
    if obj_present != inc_present:
        return (
            f"[FAIL] Estado parcial em {map_name}: Guia "
            f"{'presente' if obj_present else 'ausente'} no map.json e "
            f"{'presente' if inc_present else 'ausente'} no scripts.inc"
        )
    return None


def patch_map_1f_json(map_name, dry_run=False):
    path = f"data/maps/{map_name}/map.json"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    objs = data.get("object_events", [])
    guide_script = guide_script_name(map_name)
    if any(o.get("script") == guide_script for o in objs):
        print(f"[SKIP] {path} (Guia ja instalado)")
        return False
    if any(o.get("x") == GUIDE_X and o.get("y") == GUIDE_Y for o in objs):
        _fail(f"Tile ({GUIDE_X},{GUIDE_Y}) ocupado em {path}")
    guide_obj = {
        "graphics_id": GUIDE_GFX,
        "x": GUIDE_X,
        "y": GUIDE_Y,
        "elevation": 3,
        "movement_type": GUIDE_MOVEMENT,
        "movement_range_x": 0,
        "movement_range_y": 0,
        "trainer_type": "TRAINER_TYPE_NONE",
        "trainer_sight_or_berry_tree_id": "0",
        "script": guide_script,
        "flag": "0",
    }
    objs.append(guide_obj)
    data["object_events"] = objs
    dumped = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if dry_run:
        print(f"[DRY-RUN] {path}: adicionaria Guia em ({GUIDE_X},{GUIDE_Y})")
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(dumped)
        print(f"[OK] {path}: Guia instalado em ({GUIDE_X},{GUIDE_Y})")
    return True


def patch_scripts_inc(map_name, dry_run=False):
    path = f"data/maps/{map_name}/scripts.inc"
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    guide_script = guide_script_name(map_name)
    if guide_script in text:
        print(f"[SKIP] {path} (bloco do Guia ja presente)")
        return False
    nurse_script = f"{map_name}_EventScript_Nurse"
    if nurse_script not in text:
        _fail(f"Ancora ausente em {path}: {nurse_script}")
    block = build_guide_block(map_name)
    if dry_run:
        print(f"[DRY-RUN] {path}: adicionaria bloco {guide_script}")
    else:
        with open(path, "a", encoding="utf-8") as f:
            f.write(block)
        print(f"[OK] {path}: bloco {guide_script} adicionado")
    return True


def build_all_checks():
    errors = []
    try:
        layouts = _load_layouts()
    except (OSError, KeyError, json.JSONDecodeError) as e:
        return [f"[FAIL] Nao consegui ler data/layouts/layouts.json: {e}"]
    for m in MAPS_1F:
        for check in (
            verify_partial_state(m),
            verify_map_1f_json(m, layouts),
            verify_scripts_inc(m),
        ):
            if check is not None:
                errors.append(check)
    return errors


def main():
    parser = argparse.ArgumentParser(
        description="Instala o NPC Guia no 1o andar dos 16 Centros Pokemon."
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

    for m in MAPS_1F:
        patch_map_1f_json(m, dry_run=args.dry_run)
        patch_scripts_inc(m, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
