#!/usr/bin/env python3
r"""Encontros classicos da 1.9: desliga os selvagens visiveis (OWE) e
volta aos encontros aleatorios por passo, com a taxa do Definitivo.

Decisao do Eduardo (2026-12-10 23:40 BRT): o sistema de Pokemon
visivel andando no mato tira a imersao — desligar e deixar igual ao
Definitivo: caminha no mato e o Pokemon aparece por encontro
aleatorio, com a mesma porcentagem deles.

O que muda (2 arquivos, nada mais):

PARTE 1 — o desligamento (opcao (d) do mapeamento, 2 defines):

- ``include/config/wild_encounter.h``:
  ``WE_VANILLA_RANDOM FALSE -> TRUE`` (linha 5) e
  ``WE_OW_ENCOUNTERS TRUE -> FALSE`` (linha 8), + o comentario da
  linha 4. So isso: o encontro classico por passo ja existe inteiro
  e hoje esta apenas suprimido por ``ShouldDisableRandomEncounters()``
  (``field_control_avatar.c:739``); com o flip ele volta a rodar e o
  spawner OWE despawna os gerados e retorna todo frame. A pesca e o
  Rock Smash caem nos fallbacks classicos ja existentes
  (``TrySpawnFishingOWE`` / ``TrySpawnRockSmashOWE`` retornam FALSE
  com OWE off). O codigo OWE continua compilado mas morto pelos
  defines — reversao futura e reverter 2 linhas.

PARTE 2 — a taxa do Definitivo (reescala de ``encounter_rate``):

O numero da tabela NAO e comparavel entre os motores (medicao em
``medicao-taxa-definitivo.md``): o FireRed testa
``Random() % 1600 < 16 * taxa`` (taxa 21 -> 21% por passo), e o
Emerald testa ``Random() % 2880 < 16 * taxa`` (taxa 20 -> 11,1% por
passo). Para a mesma % por passo no motor Emerald, a taxa e
``round(% * 1.8)``. As taxas do Definitivo sao FireRed vanilla em
todas as 132 entradas da tabela (o autor trocou especies/niveis,
mas manteve as taxas).

Regra aplicada em ``src/data/wild_encounters.json`` (so o grupo
``gWildMonHeaders``; Pyramid/Pike nao se mexem):

- land 20 (rotas) -> 38 (21,1% por passo; Definitivo rotas 21%).
- land 15 (Rota 119) -> 27 (15,0%; preserva a moderacao da rota
  longa; sem equivalente direto no Definitivo).
- land 10 (cavernas) -> 13 (7,2%; Definitivo cavernas 7%).
- land 7 (Altering Cave) -> 13 (7,2%).
- land 5 (Navel Rock) -> 9 (5,0%; Definitivo Mt. Moon B1F 5%).
- land 4 (Seafloor/Cave of Origin) -> 7 (3,9%; sem equivalente;
  x1,8 de 4).
- land 25 (Safari) -> 38 (21,1%; Definitivo Safari 21%).
- land 10 na Rota 111 (deserto) -> 18 (10,0%; preserva a raridade
  do deserto — o Definitivo nao tem rota de deserto).
- land 20 em Petalburg Woods -> 25 (13,9%; floresta inicial, como
  Viridian Forest 14%).
- water 4 -> 4 (2,2%; Definitivo surf 2% — sem mudanca).
- water 1 (cidades) -> 2 (1,1%; Definitivo 1%).
- water 9 (Safari) -> 4 (2,2%; Definitivo Safari agua 2%).
- rock 20 -> 90 (50,0% por smash; Definitivo rock 50).
- rock 25 (Safari) -> 45 (25,0%; Definitivo Kindle/Sevault 25).
- fishing: NAO muda. A taxa de pesca nao e usada como
  probabilidade no motor Emerald (``FishingWildEncounter`` nao
  consulta ``fishingMonsInfo->encounterRate``; a mordida tem
  mecanica propria). Mudar o numero seria dado morto.

O que NAO muda (e nao deve mudar junto):

- Os encontros fixos da D4 (Mew/Lugia/Ho-Oh/Deoxys por
  ``seteventmon``, Latios pela balsa, Unown por slot classico na
  Mt. Pyre 5F). O Unown DEPENDE do classico religado: com OWE off
  ele passa a depender 100% do flip da Parte 1.
- O level cap (``sBadgeLevelCaps`` em ``battle_setup.c``, aplicado
  em ``Cmd_getexp``): zero relacao com OWE.
- DexNav (nao usa OWE), Sweet Scent, roamers/outbreak (voltam com
  o classico), Feebas classico, os levels do R2, as taxas de pesca,
  os grupos Pyramid/Pike, e o R2 (a calibragem de densidade 3-4
  vira inerte com OWE off — sem conflito, sem precisar reverter).
- Os ``encounter_rates`` (pesos por slot 20/20/10/.../1/1) do JSON:
  so muda ``encounter_rate`` por mapa; os pesos nao se mexem.

Precondicoes (fail-high, exit 2, nada escrito):

- Os 2 arquivos existem, sao UTF-8, LF.
- Cada ancora do config aparece exatamente 1x OU o texto novo ja
  aparece 1x (estado aplicado). Qualquer outro estado e invalido.
- O JSON faz round-trip byte-identico com
  ``json.dumps(indent=2, ensure_ascii=False) + "\\n"`` (como o R2).
- Cada taxa (land/water/rock) do grupo ``gWildMonHeaders`` esta no
  estado "antes" esperado OU no estado "depois" esperado; qualquer
  outro valor e invalido (deriva da re-base).

Uso: apply_encontros_classicos_definitivo_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o resumo antes/depois e sai 0 sem modificar nada.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, depois do R2 (que edita o mesmo JSON) e
  antes do Compile; o numero exato do passo e atribuido na
  reconstrucao do workflow na re-base sobre a 1.7.4. Nao gera BPS,
  nao sobe nada.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

CONFIG_REL = "include/config/wild_encounter.h"
WILD_REL = "src/data/wild_encounters.json"

# (id, arquivo, ancora antiga, texto novo, ocorrencias esperadas)
CONFIG_EDITS = [
    ("WE-VANILLA-RANDOM", CONFIG_REL,
     "#define WE_VANILLA_RANDOM                   FALSE",
     "#define WE_VANILLA_RANDOM                   TRUE", 1),
    ("WE-OW-ENCOUNTERS", CONFIG_REL,
     "#define WE_OW_ENCOUNTERS                    TRUE",
     "#define WE_OW_ENCOUNTERS                    FALSE", 1),
    ("WE-COMMENT", CONFIG_REL,
     "// Vanilla random encounters \u2014 keep TRUE to have both random + OWE encounters",
     "// Vanilla random encounters \u2014 TRUE: classic random encounters (OWE off, 1.9)", 1),
]

# (tipo de area, taxa atual) -> taxa nova. Taxa nova = round(% * 1.8).
RATE_MAP = {
    ("land_mons", 20): 38,
    ("land_mons", 15): 27,
    ("land_mons", 10): 13,
    ("land_mons", 7): 13,
    ("land_mons", 5): 9,
    ("land_mons", 4): 7,
    ("land_mons", 25): 38,
    ("water_mons", 4): 4,
    ("water_mons", 1): 2,
    ("water_mons", 9): 4,
    ("rock_smash_mons", 20): 90,
    ("rock_smash_mons", 25): 45,
}

# (mapa, tipo) -> (taxa antes, taxa depois). Regras por mapa; sobrepoem
# RATE_MAP. Existem porque o valor "depois" de um mapa pode coincidir
# com o valor "antes" de outro: land 7 e o "depois" de Seafloor/Cave
# of Origin e o "antes" de Altering Cave; land 25 e o "depois" de
# Petalburg Woods e o "antes" do Safari. Sem a regra por mapa, o
# estado aplicado seria lido como pendente (e uma re-execucao
# reescreveria a taxa errada).
MAP_RULES = {
    ("MAP_ROUTE111", "land_mons"): (10, 18),
    ("MAP_PETALBURG_WOODS", "land_mons"): (20, 25),
    ("MAP_ALTERING_CAVE", "land_mons"): (7, 13),
}

# Mapas de land 4 -> 7 (Seafloor Cavern + Cave of Origin).
LAND_4_TO_7 = {
    "MAP_CAVE_OF_ORIGIN_1F",
    "MAP_CAVE_OF_ORIGIN_ENTRANCE",
    "MAP_CAVE_OF_ORIGIN_UNUSED_RUBY_SAPPHIRE_MAP1",
    "MAP_CAVE_OF_ORIGIN_UNUSED_RUBY_SAPPHIRE_MAP2",
    "MAP_CAVE_OF_ORIGIN_UNUSED_RUBY_SAPPHIRE_MAP3",
    "MAP_SEAFLOOR_CAVERN_ROOM1",
    "MAP_SEAFLOOR_CAVERN_ROOM2",
    "MAP_SEAFLOOR_CAVERN_ROOM3",
    "MAP_SEAFLOOR_CAVERN_ROOM4",
    "MAP_SEAFLOOR_CAVERN_ROOM5",
    "MAP_SEAFLOOR_CAVERN_ROOM6",
    "MAP_SEAFLOOR_CAVERN_ROOM7",
    "MAP_SEAFLOOR_CAVERN_ROOM8",
}

# Valores de "depois" validos por tipo (para detectar estado aplicado
# na re-execucao). Nenhum deles coincide com um valor de "antes".
AFTER_VALUES = {
    "land_mons": {38, 27, 13, 9, 7, 18, 25},
    "water_mons": {4, 2},
    "rock_smash_mons": {90, 45},
}

AREA_TYPES = ("land_mons", "water_mons", "rock_smash_mons")
GROUP_LABEL = "gWildMonHeaders"


def fail(msg):
    print(f"encontros-classicos: FAIL — {msg}", file=sys.stderr)
    sys.exit(2)


def load(repo):
    files = {}
    for rel in (CONFIG_REL, WILD_REL):
        p = Path(repo) / rel
        if not p.is_file():
            fail(f"arquivo ausente: {rel}")
        data = p.read_bytes()
        if b"\r\n" in data:
            fail(f"CRLF em {rel}")
        try:
            files[rel] = data.decode("utf-8")
        except UnicodeDecodeError:
            fail(f"nao UTF-8: {rel}")
    return files


def config_state(text):
    """Retorna (pendentes, aplicados, invalidos) dos edits do config."""
    pending, applied, invalid = [], [], []
    for edit_id, _rel, old, new, count in CONFIG_EDITS:
        n_old, n_new = text.count(old), text.count(new)
        if n_old == count and n_new == 0:
            pending.append(edit_id)
        elif n_old == 0 and n_new == count:
            applied.append(edit_id)
        else:
            invalid.append((edit_id, n_old, n_new, count))
    return pending, applied, invalid


def json_group(data):
    for group in data.get("wild_encounter_groups", []):
        if group.get("label") == GROUP_LABEL:
            return group
    fail(f"grupo {GROUP_LABEL} ausente no JSON")


def json_expected(map_name, area_type, current):
    """Retorna (antes, depois) esperados, ou None se o valor atual
    nao e nem 'antes' nem 'depois' conhecido (deriva -> invalido)."""
    key = (map_name, area_type)
    if key in MAP_RULES:
        before, after = MAP_RULES[key]
        if current == before:
            return (before, after)
        if current == after:
            return (after, after)
        return None
    if area_type == "land_mons" and map_name in LAND_4_TO_7:
        if current in (4, 7):
            return (4, 7)
        return None
    if (area_type, current) in RATE_MAP:
        return (current, RATE_MAP[(area_type, current)])
    if current in AFTER_VALUES[area_type]:
        return (current, current)
    return None


def json_state(data):
    """Retorna (pendentes, aplicados, invalidos) do JSON.
    Pendente: (mapa, tipo, antes, depois)."""
    group = json_group(data)
    pending, applied, invalid = [], [], []
    for entry in group.get("encounters", []):
        map_name = entry.get("map", "?")
        for area_type in AREA_TYPES:
            area = entry.get(area_type)
            if not isinstance(area, dict) or "encounter_rate" not in area:
                continue
            current = area["encounter_rate"]
            expected = json_expected(map_name, area_type, current)
            if expected is None:
                invalid.append((map_name, area_type, current))
                continue
            before, after = expected
            if current == after:
                applied.append((map_name, area_type, before, after))
            else:
                pending.append((map_name, area_type, before, after))
    return pending, applied, invalid


def apply_json(data):
    """Aplica o reescale no grupo gWildMonHeaders; retorna o numero
    de taxas alteradas. Assume state() sem pendentes invalidos."""
    group = json_group(data)
    changed = 0
    for entry in group.get("encounters", []):
        map_name = entry.get("map", "?")
        for area_type in AREA_TYPES:
            area = entry.get(area_type)
            if not isinstance(area, dict) or "encounter_rate" not in area:
                continue
            current = area["encounter_rate"]
            expected = json_expected(map_name, area_type, current)
            if expected is None:
                fail(f"taxa inesperada ao aplicar: {map_name} {area_type}={current}")
            _before, after = expected
            if current != after:
                area["encounter_rate"] = after
                changed += 1
    return changed


def dump_json(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def check_json_roundtrip(raw_text, data):
    if dump_json(data) != raw_text:
        fail("o JSON nao faz round-trip byte-identico (indent=2)")


def summarize_json_changes(pending):
    counts = Counter((typ, before, after) for _m, typ, before, after in pending)
    lines = []
    for (typ, before, after), n in sorted(counts.items()):
        pct = 16 * after / 2880 * 100
        lines.append(f"  {typ:16s} {before:3d} -> {after:3d}  ({pct:4.1f}% por passo)  x{n}")
    return lines


def main():
    ap = argparse.ArgumentParser(
        description="1.9: desliga OWE e volta aos encontros classicos com a taxa do Definitivo.")
    ap.add_argument("--repo", required=True, help="caminho da arvore (copia 19c)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo)
    files = load(repo)
    config_text = files[CONFIG_REL]
    wild_text = files[WILD_REL]

    try:
        wild_data = json.loads(wild_text)
    except json.JSONDecodeError as exc:
        fail(f"JSON invalido: {exc}")
    check_json_roundtrip(wild_text, wild_data)

    c_pending, c_applied, c_invalid = config_state(config_text)
    j_pending, j_applied, j_invalid = json_state(wild_data)

    if c_invalid:
        for edit_id, n_old, n_new, count in c_invalid:
            print(f"encontros-classicos: ESTADO INVALIDO {edit_id}: "
                  f"old={n_old} new={n_new} esperado={count}", file=sys.stderr)
        print("encontros-classicos: FAIL-high — nada foi escrito.", file=sys.stderr)
        return 2
    if j_invalid:
        for map_name, area_type, current in j_invalid:
            print(f"encontros-classicos: TAXA INVALIDA {map_name} {area_type}={current} "
                  f"(nem 'antes' nem 'depois' esperado)", file=sys.stderr)
        print("encontros-classicos: FAIL-high — nada foi escrito.", file=sys.stderr)
        return 2

    total_pending = len(c_pending) + len(j_pending)
    total_applied = len(c_applied) + len(j_applied)

    if args.check:
        if total_pending:
            print(f"encontros-classicos: PENDENTE (config {len(c_pending)}/{len(CONFIG_EDITS)}, "
                  f"JSON {len(j_pending)} taxas)")
            return 1
        print(f"encontros-classicos: APLICADO (config {len(c_applied)}/{len(CONFIG_EDITS)}, "
              f"JSON {len(j_applied)} taxas)")
        return 0

    if args.dry_run:
        print(f"encontros-classicos: dry-run — {len(c_pending)} edits de config pendentes, "
              f"{len(j_pending)} taxas pendentes; nada escrito.")
        for edit_id in c_pending:
            print(f"  + config {edit_id}")
        for line in summarize_json_changes(j_pending):
            print(line)
        return 0

    if total_pending == 0:
        print(f"encontros-classicos: SKIP — ja aplicado "
              f"(config {len(c_applied)}/{len(CONFIG_EDITS)}, JSON {len(j_applied)} taxas); "
              f"nada mudou.")
        return 0

    # --- aplicar config (validar em memoria antes de escrever) ---
    new_config = config_text
    for edit_id, _rel, old, new, _count in CONFIG_EDITS:
        if edit_id not in c_pending:
            continue
        assert new_config.count(old) == 1 and new_config.count(new) == 0, edit_id
        new_config = new_config.replace(old, new, 1)
        print(f"encontros-classicos: aplicado config {edit_id}")
    c_pending_new, _c_applied_new, c_invalid_new = config_state(new_config)
    if c_pending_new or c_invalid_new:
        fail(f"config pos-aplicacao invalido em memoria: pendentes={c_pending_new} "
             f"invalidos={c_invalid_new} — nada foi escrito")
    (Path(repo) / CONFIG_REL).write_text(new_config, encoding="utf-8")

    # --- aplicar JSON (validar em memoria antes de escrever) ---
    changed = apply_json(wild_data)
    j_pending_new, _j_applied_new, j_invalid_new = json_state(wild_data)
    if j_pending_new or j_invalid_new:
        fail(f"JSON pos-aplicacao invalido em memoria: pendentes={len(j_pending_new)} "
             f"invalidos={j_invalid_new} — nada foi escrito")
    (Path(repo) / WILD_REL).write_text(dump_json(wild_data), encoding="utf-8")
    print(f"encontros-classicos: aplicado JSON ({changed} taxas alteradas)")

    # --- round-trip: re-ler e conferir o estado final ---
    files2 = load(repo)
    try:
        wild_data2 = json.loads(files2[WILD_REL])
    except json.JSONDecodeError as exc:
        fail(f"JSON invalido pos-aplicacao: {exc}")
    check_json_roundtrip(files2[WILD_REL], wild_data2)
    c_pending2, c_applied2, c_invalid2 = config_state(files2[CONFIG_REL])
    j_pending2, j_applied2, j_invalid2 = json_state(wild_data2)
    if c_invalid2 or j_invalid2 or c_pending2 or j_pending2:
        print(f"encontros-classicos: FAIL pos-aplicacao — config pendentes={c_pending2} "
              f"invalidos={c_invalid2}; JSON pendentes={len(j_pending2)} "
              f"invalidos={j_invalid2}", file=sys.stderr)
        return 2
    print(f"encontros-classicos: OK — config {len(c_applied2)}/{len(CONFIG_EDITS)} edits, "
          f"JSON {len(j_applied2)} taxas no estado final.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
