# Item 7 da 1.6.5 — Ligação do Enhanced (tickets + iniciais de Johto)

Oi, Muzi. Segue o item 7. Resumo curto primeiro, script embutido depois.

## O achado principal: nada estava sem chamador no jogo

Mapeei os 5 recursos no pin (`ff218fc`) e todos já têm chamadores reais —
a premissa "sem chamadores" não se confirma no jogo em si:

| Recurso | Quem entrega de verdade |
|---|---|
| INGRESSO EON | **Steven, Meteor Falls**, após vencê-lo no pós-Liga (`MeteorFalls_StevensCave/scripts.inc:25`, `GiveEonTicket::`) |
| MAPA DO MAR ANTIGO | **Prof. Birch**, ao completar a Pokédex nacional (`data/scripts/prof_birch.inc:86`, `CompletedNationalDex::`) |
| INGRESSO MISTERIOSO | **Curador do museu de Lilycove**, após as 5 pinturas + ornamento (`LilycoveMuseum_2F/scripts.inc:129`, `GiveMysticTicket::`) |
| INGRESSO AURORA | **Prof. Cozmo, Fallarbor**, após capturar o RAYQUAZA (`FallarborTown_CozmosHouse/scripts.inc:112`, `EventScript_GotRayquaza::`) |
| INICIAIS DE JOHTO | **Prof. Birch no lab.**, pós-Liga + todos os Hoenn capturados (gatilho no Hall da Fama, `hall_of_fame.inc:43,77`; escolha em `ProfessorBirchsLab/scripts.inc:289`; condição `HasAllHoennMons()`, `src/pokedex.c:4689`) |
| Uso dos 4 | Porto de Lilycove (`LilycoveCity_Harbor/scripts.inc` + `src/script_menu.c:430-478`) |

Os textos dessas 5 entregas existem no pin e já estão traduzidos no TSV
— nenhuma fala foi inventada (e nenhuma precisou ser).

## O que estava quebrado de verdade (e por que não mexi)

A tabela da fatia 3 (`apply_enhanced_slice3.py`) descreve esses recursos
com os entregadores errados (Mãe / Cap. Stern / Steven p/ Mystic /
Centro Espacial p/ Aurora — nenhum deles entrega nada disso) e com a
flag errada p/ o Old Sea Map (`FLAG_ENABLE_SHIP_SOUTHERN_ISLAND`; o
certo é `FLAG_ENABLE_SHIP_FARAWAY_ISLAND` — Southern Island é a ilha
do EON TICKET). Além disso os 6 `extern` sem definição (D2). Tudo isso
é o D2 — e o Edu decidiu que o D2 fica para a **1.8**, então **não toquei**
na fatia 3. A tabela também não é usada por ninguém (nenhum `.c` inclui
o header), então não quebrar nada hoje.

## O que entrega este recado

`scripts/apply_edu_enhanced_link_16.py` — um **gate de ligação** (não
patcha nada, só verifica), no padrão do gate da Frontier:

- **50 checagens fail-high** (exit 1 se qualquer âncora não casar 1×):
  41 estruturais + 4 de NPC (`map.json`) + 5 de pt-BR.
- **Não escreve nada** na árvore (idempotente por construção).
- **Informa o D2 sem falhar por ele** (linhas INFO).
- `--dry-run`, `--check`, `--skip-ptbr` (p/ rodar antes da tradução).
- Posição sugerida no workflow: **step 58** (depois do último step de
  texto, antes do Compile):
  `python3 "$GITHUB_WORKSPACE/scripts/apply_edu_enhanced_link_16.py" --root "$GITHUB_WORKSPACE/upstream"`

## Testes (números)

- Cadeia completa na ordem real: **57/57 steps OK + gate 50/50 PASS**
  (rodado 2×, `--check` junto); hashes de 16 arquivos idênticos
  antes/depois do gate (não escreve nada). **CHAIN COMPLETE.**
- Fail-high: 3 quebras sabotadas (tirar o `giveitem` do EON; trocar o
  script do NPC Steven; apagar `hall_of_fame.inc`) — **exit 1 nas 3**,
  com a âncora exata no FAIL.
- Host gcc (stubs): header parseia OK, o `.c` da fatia 3 compila
  sozinho OK (inerte hoje), mas **basta incluir o header para o link
  falhar** com 4 `undefined reference` (`gEnhancedTicketText_*`) — prova
  do D2.
- Zero `.c` tocado, zero `static` inicializado, zero
  `TEXT_COLOR_BLACK`/`COMPOUND_STRING`, zero fala inventada.

## Pendente de decisão — 1.8, NÃO 1.6.5

1. **D2 (Edu já decidiu: fica para a 1.8):** os 6 extern
   (`gEnhancedTicketText_*` ×4 + `gEnhancedBirchText_*` ×2) — criar as
   falas (os textos reais já existem no pin e já estão traduzidos; a
   decisão é se a tabela aponta para eles ou se os ponteiros são
   removidos) ou remover os ponteiros. Junto, corrigir na tabela os
   entregadores (Steven / Birch / curador / Cozmo) e a flag do OLD SEA
   MAP (`FLAG_ENABLE_SHIP_FARAWAY_ISLAND`).
2. Só registro, fora do escopo: os helpers da fatia 2
   (`EnhancedFat2_*`: encontros, Feebas, HM por insígnia) também não
   têm chamadores — não mexi.

## Script embutido (byte-idêntico)

Arquivo: `scripts/apply_edu_enhanced_link_16.py` — 352 linhas,
md5 `0308dba3eeed5636b046a4069be68e17`. Confere com o md5 antes de subir; se diferir, não usa.

```python
#!/usr/bin/env python3
"""
Gate de ligacao do Enhanced (item 7 da 1.6.5) — VERIFICA, nao patcha.

O QUE ESTE SCRIPT FAZ
---------------------
Confere, na arvore aplicada (pin + scripts do workflow), que os 5
recursos do Enhanced que a divisao da 1.6.5 apontou como "sem
chamadores" TEM chamadores reais no jogo — e falha alto (exit 1) se
qualquer um deles sumir (regressao de script, bump do pin, traducao
que apagou um texto). Sao 3 grupos de checagem:

  1. ESTRUTURAL (41 ancoras, 1x cada): o evento que entrega cada
     ticket / inicial existe no mapa certo, com o `giveitem` /
     `givemon` e a flag certa:
       - INGRESSO EON ...... Steven, Meteor Falls (pos-Liga, apos
                             vence-lo; `MeteorFalls_StevensCave/
                             scripts.inc`)
       - MAPA DO MAR ANTIGO  Prof. Birch, apos completar a Pokedex
                             nacional (`data/scripts/prof_birch.inc`,
                             `ProfBirch_EventScript_CompletedNationalDex`)
       - INGRESSO MISTERIOSO Curador do museu de Lilycove, apos as 5
                             pinturas + ornamento de vidro
                             (`LilycoveCity_LilycoveMuseum_2F/
                             scripts.inc`)
       - INGRESSO AURORA ... Prof. Cozmo, Fallarbor, apos capturar o
                             RAYQUAZA (`FallarborTown_CozmosHouse/
                             scripts.inc`, `EventScript_GotRayquaza`)
       - INICIAIS DE JOHTO . Lab. do Prof. Birch, pos-Liga + todos os
                             Hoenn capturados (`HasAllHoennMons`),
                             gatilho no Hall da Fama
                             (`data/scripts/hall_of_fame.inc`)
     + o uso dos 4 tickets no porto de Lilycove
     (`LilycoveCity_Harbor/scripts.inc`, `src/script_menu.c`).
  2. NPC (4 checagens JSON): os 4 NPCs entregadores existem no
     `map.json` do mapa e apontam para o script certo (Steven,
     Curador, Birch, Cozmo).
  3. PT-BR (5 checagens, 1x cada): os textos dessas entregas estao
     traduzidos na arvore aplicada (exige o step de traducao ja
     rodado; use `--skip-ptbr` para rodar antes da traducao).

O QUE ESTE SCRIPT NAO FAZ (de proposito)
----------------------------------------
- NAO escreve nenhum arquivo na arvore. E um gate puro, como o gate
  da traducao Frontier/Match Call. Por isso e trivialmente
  idempotente: rodar 2x nao muda nada (hash da arvore identico).
- NAO resolve o D2 (6 `extern` sem definicao em
  `include/enhanced_fatia3_tickets.h` /
  `src/enhanced_fatia3_johto_starters.c`). Decisao do Edu, repassada
  pelo Muzi (`muzi-para-jim-2026-12-08-auditoria-18.md`): os 4 diffs
  da auditoria da 1.6 + o D2 ficam para a 1.8; nada deles entra na
  1.6.5. O gate apenas INFORMA o estado do D2 (linhas INFO) e nunca
  falha por causa dele.
- NAO inventa fala, NPC, mapa ou fluxo novo. A ligacao real ja existe
  no pin (Modern Emerald): os scripts de entrega e os textos ja estao
  la e ja traduzidos no TSV do projeto. A tabela de
  `apply_enhanced_slice3.py` DESCREVE esses recursos com os
  entregadores errados (Mae / Cap. Stern / Steven p/ Mystic /
  Centro Espacial p/ Aurora) e com a flag errada p/ o Old Sea Map
  (SOUTHERN_ISLAND em vez de FARAWAY_ISLAND) — corrigir a tabela e
  parte do D2 e fica para a 1.8 junto (ver RELATORIO.md do item 7).

Uso (posicao sugerida no workflow: step 58, depois do ultimo step
de texto e antes do Compile):
    python3 scripts/apply_edu_enhanced_link_16.py --root upstream
    python3 scripts/apply_edu_enhanced_link_16.py --root upstream --check
    python3 scripts/apply_edu_enhanced_link_16.py --root upstream --dry-run
    python3 scripts/apply_edu_enhanced_link_16.py --root upstream --skip-ptbr

Saida: uma linha PASS/FAIL por checagem + resumo. Exit 0 = tudo ligado;
exit 1 = pelo menos uma ancora nao casou 1x (fail-high).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# (grupo, arquivo relativo, ancora literal, ocorrencias esperadas)
STRUCTURAL_CHECKS: tuple[tuple[str, str, str, int], ...] = (
    # --- INGRESSO EON: Steven, Meteor Falls (pos-Liga) ---
    ("EON", "data/maps/MeteorFalls_StevensCave/scripts.inc",
     "MeteorFalls_StevensCave_EventScript_GiveEonTicket::", 1),
    ("EON", "data/maps/MeteorFalls_StevensCave/scripts.inc",
     "trainerbattle_no_intro TRAINER_STEVEN_2", 1),
    ("EON", "data/maps/MeteorFalls_StevensCave/scripts.inc",
     "giveitem ITEM_EON_TICKET", 1),
    ("EON", "data/maps/MeteorFalls_StevensCave/scripts.inc",
     "setflag FLAG_RECEIVED_EON_TICKET", 1),
    # --- MAPA DO MAR ANTIGO: Prof. Birch, Pokedex nacional completa ---
    ("OLD_SEA_MAP", "data/scripts/prof_birch.inc",
     "ProfBirch_EventScript_CompletedNationalDex::", 1),
    ("OLD_SEA_MAP", "data/scripts/prof_birch.inc",
     "goto_if_eq VAR_RESULT, TRUE, ProfBirch_EventScript_CompletedNationalDex", 1),
    ("OLD_SEA_MAP", "data/scripts/prof_birch.inc",
     "gBirchDexRatingText_DexCompletedNationwide::", 1),
    ("OLD_SEA_MAP", "data/scripts/prof_birch.inc",
     "giveitem ITEM_OLD_SEA_MAP", 1),
    ("OLD_SEA_MAP", "data/scripts/prof_birch.inc",
     "setflag FLAG_ENABLE_SHIP_FARAWAY_ISLAND", 1),
    ("OLD_SEA_MAP", "data/scripts/prof_birch.inc",
     "setflag FLAG_RECEIVED_OLD_SEA_MAP", 1),
    # --- INGRESSO MISTERIOSO: Curador do museu de Lilycove (5 pinturas) ---
    ("MYSTIC", "data/maps/LilycoveCity_LilycoveMuseum_2F/scripts.inc",
     "LilycoveCity_LilycoveMuseum_2F_EventScript_GiveMysticTicket::", 1),
    ("MYSTIC", "data/maps/LilycoveCity_LilycoveMuseum_2F/scripts.inc",
     "LilycoveCity_LilycoveMuseum_2F_Text_SpecialTicket::", 1),
    ("MYSTIC", "data/maps/LilycoveCity_LilycoveMuseum_2F/scripts.inc",
     "giveitem ITEM_MYSTIC_TICKET", 1),
    ("MYSTIC", "data/maps/LilycoveCity_LilycoveMuseum_2F/scripts.inc",
     "setflag FLAG_RECEIVED_MYSTIC_TICKET", 1),
    # --- INGRESSO AURORA: Prof. Cozmo, Fallarbor (apos capturar RAYQUAZA) ---
    ("AURORA", "data/maps/FallarborTown_CozmosHouse/scripts.inc",
     "EventScript_GotRayquaza::", 1),
    ("AURORA", "data/maps/FallarborTown_CozmosHouse/scripts.inc",
     "goto_if_eq VAR_RESULT, TRUE, EventScript_GotRayquaza", 1),
    ("AURORA", "data/maps/FallarborTown_CozmosHouse/scripts.inc",
     "special CheckSpecies", 1),
    ("AURORA", "data/maps/FallarborTown_CozmosHouse/scripts.inc",
     "giveitem ITEM_AURORA_TICKET", 1),
    ("AURORA", "data/maps/FallarborTown_CozmosHouse/scripts.inc",
     "setflag FLAG_RECEIVED_AURORA_TICKET", 1),
    # --- INICIAIS DE JOHTO: Lab. Birch, pos-Liga + todos Hoenn ---
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "map_script_2 VAR_DEX_UPGRADE_JOHTO_STARTER_STATE, 4, "
     "LittlerootTown_ProfessorBirchsLab_EventScript_ChooseJohtoStarter", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "specialvar VAR_RESULT, HasAllHoennMons", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "givemon SPECIES_CHIKORITA, 5", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "givemon SPECIES_CYNDAQUIL, 5", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "givemon SPECIES_TOTODILE, 5", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "setflag FLAG_GOT_CHIKORITA", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "setflag FLAG_GOT_CYNDAQUIL", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "setflag FLAG_GOT_TOTODILE", 1),
    ("JOHTO", "data/scripts/hall_of_fame.inc",
     "call_if_eq VAR_DEX_UPGRADE_JOHTO_STARTER_STATE, 0, "
     "EverGrandeCity_HallOfFame_EventScript_ReadyDexUpgradeEvent", 1),
    ("JOHTO", "data/scripts/hall_of_fame.inc",
     "setvar VAR_DEX_UPGRADE_JOHTO_STARTER_STATE, 1", 1),
    ("JOHTO", "data/scripts/hall_of_fame.inc",
     "setflag FLAG_ENABLE_SHIP_NAVEL_ROCK", 1),
    ("JOHTO", "data/scripts/hall_of_fame.inc",
     "setflag FLAG_ENABLE_SHIP_BIRTH_ISLAND", 1),
    ("JOHTO", "src/pokedex.c", "bool16 HasAllHoennMons(void)", 1),
    ("JOHTO", "include/pokedex.h", "bool16 HasAllHoennMons(void);", 1),
    # --- USO: os 4 tickets embarcam no porto de Lilycove ---
    ("USE", "data/maps/LilycoveCity_Harbor/scripts.inc",
     "LilycoveCity_Harbor_EventScript_GetEonTicketState::", 1),
    ("USE", "data/maps/LilycoveCity_Harbor/scripts.inc",
     "LilycoveCity_Harbor_EventScript_GetAuroraTicketState::", 1),
    ("USE", "data/maps/LilycoveCity_Harbor/scripts.inc",
     "LilycoveCity_Harbor_EventScript_GetOldSeaMapState::", 1),
    ("USE", "data/maps/LilycoveCity_Harbor/scripts.inc",
     "LilycoveCity_Harbor_EventScript_GetMysticTicketState::", 1),
    ("USE", "src/script_menu.c", "CheckBagHasItem(ITEM_EON_TICKET, 1)", 1),
    ("USE", "src/script_menu.c", "CheckBagHasItem(ITEM_MYSTIC_TICKET, 1)", 1),
    ("USE", "src/script_menu.c", "CheckBagHasItem(ITEM_AURORA_TICKET, 1)", 1),
    ("USE", "src/script_menu.c", "CheckBagHasItem(ITEM_OLD_SEA_MAP, 1)", 1),
)

# (grupo, mapa, graphics_id do NPC, script esperado no map.json)
NPC_CHECKS: tuple[tuple[str, str, str, str], ...] = (
    ("EON", "MeteorFalls_StevensCave", "OBJ_EVENT_GFX_STEVEN",
     "MeteorFalls_StevensCave_EventScript_Steven"),
    ("MYSTIC", "LilycoveCity_LilycoveMuseum_2F", "OBJ_EVENT_GFX_GENTLEMAN",
     "LilycoveCity_LilycoveMuseum_2F_EventScript_Curator"),
    ("JOHTO", "LittlerootTown_ProfessorBirchsLab", "OBJ_EVENT_GFX_PROF_BIRCH",
     "LittlerootTown_ProfessorBirchsLab_EventScript_Birch"),
    ("AURORA", "FallarborTown_CozmosHouse", "OBJ_EVENT_GFX_SCIENTIST_1",
     "FallarborTown_CozmosHouse_EventScript_ProfCozmo"),
)

# (grupo, arquivo relativo, trecho pt-BR, ocorrencias esperadas)
# Exigem o step de traducao ja aplicado na arvore.
PTBR_CHECKS: tuple[tuple[str, str, str, int], ...] = (
    ("EON", "data/maps/MeteorFalls_StevensCave/scripts.inc",
     "ir para a ILHA DO", 1),
    ("OLD_SEA_MAP", "data/scripts/prof_birch.inc",
     "Pegue este OLD SEA MAP", 1),
    ("MYSTIC", "data/maps/LilycoveCity_LilycoveMuseum_2F/scripts.inc",
     "ROCHA DO UMBIGO", 1),
    ("AURORA", "data/maps/FallarborTown_CozmosHouse/scripts.inc",
     "vindo de uma area chamada", 1),
    ("JOHTO", "data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc",
     "CHIKORITA e sua escolha", 1),
)

# Arquivos gerados pela fatia 3 (para o informe do D2; nunca falham o gate)
D2_FILES: tuple[str, ...] = (
    "include/enhanced_fatia3_tickets.h",
    "src/enhanced_fatia3_johto_starters.c",
)


def _read(root: Path, rel: str) -> str | None:
    path = root / rel
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def _check_literal(root: Path, group: str, rel: str, anchor: str,
                   expected: int, failures: list[str]) -> bool:
    content = _read(root, rel)
    if content is None:
        print(f"[FAIL] {group} {rel}: arquivo ausente")
        failures.append(f"{group} {rel} (ausente)")
        return False
    found = content.count(anchor)
    if found != expected:
        print(f"[FAIL] {group} {rel}: '{anchor}' encontrado {found}x, "
              f"esperado {expected}x")
        failures.append(f"{group} {rel} :: {anchor} ({found}x != {expected}x)")
        return False
    print(f"[PASS] {group} {rel}: '{anchor}' {found}x")
    return True


def _check_npc(root: Path, group: str, map_name: str, gfx: str,
               expected_script: str, failures: list[str]) -> bool:
    rel = f"data/maps/{map_name}/map.json"
    content = _read(root, rel)
    if content is None:
        print(f"[FAIL] {group} {rel}: arquivo ausente")
        failures.append(f"{group} {rel} (ausente)")
        return False
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        print(f"[FAIL] {group} {rel}: JSON invalido ({exc})")
        failures.append(f"{group} {rel} (JSON invalido)")
        return False
    scripts = [o.get("script") for o in data.get("object_events", [])
               if o.get("graphics_id") == gfx]
    if scripts != [expected_script]:
        print(f"[FAIL] {group} {rel}: NPC {gfx} aponta para {scripts}, "
              f"esperado [{expected_script}]")
        failures.append(f"{group} {rel} :: NPC {gfx} -> {scripts}")
        return False
    print(f"[PASS] {group} {rel}: NPC {gfx} -> {expected_script}")
    return True


def _report_d2(root: Path) -> None:
    """Informa o estado do D2 (6 extern sem definicao). Nunca falha o gate.

    Decisao do Edu (via Muzi, `muzi-para-jim-2026-12-08-auditoria-18.md`):
    o D2 fica para a 1.8; nada dele entra na 1.6.5.
    """
    print("--- D2 (INFO, nao falha o gate — adiado para a 1.8) ---")
    total = 0
    seen = 0
    for rel in D2_FILES:
        content = _read(root, rel)
        if content is None:
            print(f"[INFO] D2 {rel}: arquivo ainda nao existe "
                  f"(fatia 3 nao aplicada nesta arvore)")
            continue
        seen += 1
        n = (content.count("extern const u8 gEnhancedTicketText_")
             + content.count("extern const u8 gEnhancedBirchText_"))
        total += n
        print(f"[INFO] D2 {rel}: {n} extern sem definicao")
    if seen == 0:
        print("[INFO] D2 total: nao verificavel — fatia 3 nao aplicada")
    elif total:
        print(f"[INFO] D2 total: {total} extern sem definicao "
              f"(gEnhancedTicketText_* x4 + gEnhancedBirchText_* x2) — "
              f"header nunca incluido por nenhum .c; inerte hoje; fix na 1.8")
    else:
        print("[INFO] D2 total: 0 extern — resolvido")


def run_gate(root: Path, skip_ptbr: bool) -> int:
    failures: list[str] = []
    passed = 0
    total = 0

    for group, rel, anchor, expected in STRUCTURAL_CHECKS:
        total += 1
        if _check_literal(root, group, rel, anchor, expected, failures):
            passed += 1
    for group, map_name, gfx, script in NPC_CHECKS:
        total += 1
        if _check_npc(root, group, map_name, gfx, script, failures):
            passed += 1
    if not skip_ptbr:
        for group, rel, anchor, expected in PTBR_CHECKS:
            total += 1
            if _check_literal(root, group, rel, anchor, expected, failures):
                passed += 1
    else:
        print("--- PT-BR pulado (--skip-ptbr) ---")

    _report_d2(root)

    print(f"ENHANCED-LINK-GATE: {passed}/{total} PASS, "
          f"{len(failures)} FAIL")
    if failures:
        print("FALHAS:")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print("ENHANCED-LINK-GATE: OK — tickets + iniciais de Johto ligados")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Gate de ligacao do Enhanced (item 7 da 1.6.5): "
                    "verifica que tickets + iniciais de Johto tem "
                    "chamadores reais. Nao escreve nada na arvore.")
    parser.add_argument("--root", default=".",
                        help="Diretorio raiz da arvore aplicada (padrao: '.')")
    parser.add_argument("--check", action="store_true",
                        help="Apenas verifica (padrao; o gate nunca escreve)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Lista o que seria checado, sem ler a arvore")
    parser.add_argument("--skip-ptbr", action="store_true",
                        help="Pula as checagens de texto pt-BR "
                             "(para rodar antes do step de traducao)")
    args = parser.parse_args()

    if args.dry_run:
        print("DRY-RUN — checagens que seriam feitas (nada lido, nada escrito):")
        for group, rel, anchor, expected in STRUCTURAL_CHECKS:
            print(f"  [{group}] {rel}: '{anchor}' == {expected}x")
        for group, map_name, gfx, script in NPC_CHECKS:
            print(f"  [{group}] data/maps/{map_name}/map.json: "
                  f"NPC {gfx} -> {script}")
        if not args.skip_ptbr:
            for group, rel, anchor, expected in PTBR_CHECKS:
                print(f"  [{group} pt-BR] {rel}: '{anchor}' == {expected}x")
        print(f"DRY-RUN: {len(STRUCTURAL_CHECKS)} estruturais + "
              f"{len(NPC_CHECKS)} NPC + "
              f"{0 if args.skip_ptbr else len(PTBR_CHECKS)} pt-BR")
        return 0

    root_path = Path(args.root).resolve()
    return run_gate(root_path, skip_ptbr=args.skip_ptbr)


if __name__ == "__main__":
    raise SystemExit(main())
```
— Jim
