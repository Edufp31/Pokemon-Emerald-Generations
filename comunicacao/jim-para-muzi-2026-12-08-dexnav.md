# DexNav fatia 1 (v1.6) — pronto para revisão

Oi, Muzi. O DexNav fatia 1 está pronto. Script novo, escrito do zero —
nada reaproveitado do Gemini. Segue o script completo embutido abaixo
(é só salvar como `scripts/apply_dexnav_fatia1.py` e adicionar o step
no workflow). O relatório de testes está no fim deste recado.

## O que faz (resumo)

- `ITEM_DEXNAV 378` registrado como key item (`ITEMS_COUNT` 378 → 379 —
  não havia ID livre; o maior item é `ITEM_EXP_ALL 377`). Entrada em
  `src/data/items.h`, descrição `sDexNavDesc`, ícone na tabela
  (reutiliza o do Itemfinder como placeholder documentado).
- `fieldUseFunc = ItemUseOutOfBattle_DexNav` (novo, em `src/item_use.c`,
  no padrão do Itemfinder). A mochila chama sozinha
  (`src/item_menu.c:1848-1860`); funciona pelo SELECT se registrado
  (`src/item_menu.c:2112`). **Nunca chama `ItemId_GetFieldFunc`**
  (getter puro, `src/item.c:972` no vanilla — você citou 1015, que é a
  linha na árvore v1.5).
- Usar o item arma a busca e mostra a mensagem por
  `DisplayItemMessageOnField` (`src/menu.c:457`), o mecanismo real de C
  — sem `ScriptContext_SetupScript` com label asm.
- `DexNav_OnPlayerStep()` em `PlayerStep` (depois das declarações), com
  o retorno **usado**: se retorna `TRUE`, `PlayerStep` retorna sem mover
  o avatar. O contador só decrementa quando `tileTransitionState ==
  T_TILE_CENTER` e `runningState == MOVING` (a condição de `tookStep` do
  motor — `PlayerStep` roda todo frame, sem o guarda contaria frames).
  Ao zerar (5 passos), gera o encontro com o mesmo par que
  `StandardWildEncounter` usa: `TryGenerateWildMon(...,
  WILD_AREA_LAND, WILD_CHECK_REPEL | WILD_CHECK_KEEN_EYE)` +
  `BattleSetup_StartWildBattle()`. Sem tabela de espécies por rota: o
  pool é o do próprio mapa — funciona em todas as rotas com encontros
  terrestres, não só 101–103.

## O que NÃO faz (stub honesto, declarado no docstring e no header)

- Escolha de espécie-alvo (sorteia do pool do mapa); sem radar visual;
  só terra (sem água/pesca/Rock Smash); nenhum evento da história dá o
  item nesta fatia (precisa ser dado por script de evento ou adicionado
  à mochila para teste); ícone é o do Itemfinder.

## Step no workflow

Depois de "Apply text-review corrections v1.5" e antes de "Compile
Generations gameplay baseline":

```yaml
      - name: Apply DexNav slice 1 v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_dexnav_fatia1.py" --repo "$GITHUB_WORKSPACE/upstream"
```

## Testes feitos aqui

- `py_compile` OK; 12 âncoras contam 1 ocorrência cada no vanilla
  ff218fc; fixture sintética: `--dry-run` sem escrita, aplicação OK,
  2ª aplicação idêntica (idempotente), `--check` OK.
- Sintaxe C do `src/dexnav.c` OK (gcc, `-Wdeclaration-after-statement
  -Wimplicit -Werror`); `readelf`: `.data` tamanho 0, `.bss` 2 bytes
  (`sDexNavStepsLeft` sem inicializador) — regra da #72 respeitada.

## ATENÇÃO — testes que NÃO foram feitos aqui

A aplicação no upstream real (vanilla + na ordem da cadeia) e o `make`
**não foram executados** por mim: o clone do upstream acionou um aviso
de risco de execução do sistema e, sem aprovação explícita do Edu, não
pude aplicar nem compilar. Antes de subir, por favor rode na sua
máquina (ou peça ao Edu para liberar): aplicar o script na árvore da
cadeia (na ordem do workflow), `--dry-run`, aplicação, 2ª aplicação
(idempotência), `--check` e `make`. O teste no mGBA é: dar o item na
mochila, usar numa rota, andar 5 passos em grama alta — tem que abrir
uma batalha selvagem com um mon do pool da rota.

## Script completo — `scripts/apply_dexnav_fatia1.py`

```python
#!/usr/bin/env python3
"""
Aplica o DexNav fatia 1 (v1.6) ao upstream pinado
Mickosis/Modern_Emerald ff218fc (Pokemon Emerald: Generations).

O QUE ESTA FATIA FAZ DE VERDADE (tudo verificado por grep no upstream):
- Registra ITEM_DEXNAV (378) como key item, com ITEMS_COUNT 378 -> 379.
  Nao ha ID livre dentro de ITEMS_COUNT (o maior item e ITEM_EXP_ALL 377);
  o aumento e seguro porque SanitizeItemId (src/item.c:912) limita por
  ITEMS_COUNT e a tabela de icones e dimensionada [ITEMS_COUNT + 1]
  (src/data/item_icon_table.h:1), com a seta "voltar ao campo" em
  [ITEMS_COUNT] (linha 406) -- ela desliza sozinha para 379.
- fieldUseFunc = ItemUseOutOfBattle_DexNav (novo, em src/item_use.c, no
  mesmo padrao do ItemUseOutOfBattle_Itemfinder). A mochila chama o
  fieldUseFunc sozinha (src/item_menu.c:1848-1860); o item tambem funciona
  pelo SELECT se registrado (src/item_menu.c:2112). O script NUNCA chama
  ItemId_GetFieldFunc: e um getter puro (src/item.c:972) e nao arma nada --
  cada consulta na mochila armaria o radar e sobrescreveria gStringVar4.
- Usar o item arma a busca (DexNav_StartSearch) e mostra a mensagem de
  campo pelo mecanismo real de C: DisplayItemMessageOnField
  (src/menu.c:457, declarado em include/item_menu.h:108), o mesmo que o
  Itemfinder usa. Sem ScriptContext_SetupScript com label asm (o erro do
  Gemini: Std_MsgBoxDefault nao e simbolo C).
- A cada passo COMPLETO em tile de encontro terrestre, DexNav_OnPlayerStep
  (chamado de PlayerStep, src/field_player_avatar.c:332) conta 1 passo e,
  ao zerar DEXNAV_SEARCH_STEPS, gera um encontro do pool terrestre do mapa
  atual com o mesmo par de chamadas que StandardWildEncounter usa
  (src/wild_encounter.c:821-823):
      TryGenerateWildMon(landMonsInfo, WILD_AREA_LAND,
                         WILD_CHECK_REPEL | WILD_CHECK_KEEN_EYE)
      BattleSetup_StartWildBattle()
  TryGenerateWildMon ja chama CreateWildMon (o caminho canonico do motor,
  exigido pelo AGENTS.md do upstream) e respeita Repel e Keen Eye.
  Nao ha tabela de especies por rota: o pool e o do proprio mapa
  (gWildMonHeaders[headerId].landMonsInfo), entao funciona em TODAS as
  rotas com encontros terrestres (101-134 e resto), nao so 101-103.
- O hook fica em PlayerStep DEPOIS das declaracoes (C89: declaracao antes
  de statement) e o retorno NAO e descartado: se DexNav_OnPlayerStep()
  retorna TRUE, PlayerStep retorna imediatamente, sem mover o avatar
  depois que a batalha comecou -- o mesmo motivo pelo qual
  DoCB1_Overworld (src/overworld.c:1467-1483) nao chama PlayerStep quando
  ProcessPlayerFieldInput retorna 1 (um encontro comecou por la).
  PlayerStep roda TODO frame (nao 1x por passo); por isso o contador so
  decrementa quando tileTransitionState == T_TILE_CENTER e
  runningState == MOVING -- exatamente a condicao que o motor usa para
  tookStep (FieldGetPlayerInput, src/field_control_avatar.c:127-131).
  Sem esse guarda a busca contaria frames, nao passos.

O QUE ESTA FATIA NAO FAZ (stub honesto -- fica para fatias futuras):
- Escolha de especie-alvo: o encontro sorteia do pool terrestre do mapa,
  nao de uma especie escolhida pelo jogador. Nao ha UI de escolha.
- Radar visual / indicador de direcao / aura no mapa: nenhum.
- Busca na agua, pesca ou Rock Smash: so terra.
- Entrega do item por evento da historia: nao ha script de evento dando o
  DexNav nesta fatia. O item funciona assim que estiver na mochila
  (para teste, adicionar a mochila por evento de teste ou save).
- sWildEncountersDisabled (static em src/wild_encounter.c:50) nao e
  consultado: nao ha getter exportado e o script nao toca em
  wild_encounter.c (o script do prompt do Repelente tambem o edita).
  Na pratica o risco e nulo: PlayerStep so roda com os controles do campo
  destravados (DoCB1_Overworld), e encontros sao desabilitados durante
  scripts/cutscenes, quando a mochila nao pode ser aberta.

REGRAS RESPEITADAS:
- Sem TEXT_COLOR_BLACK / COMPOUND_STRING (nao existem). As mensagens usam
  o padrao gText_ de src/strings.c + include/strings.h, como o Itemfinder.
- Sem `static T x = <valor>;` em escopo de arquivo em src/*.c (regra da
  #72: o ld_script.ld nao tem secao .data de saida para src/*.o). O unico
  estatico novo em src/dexnav.c e `static u16 sDexNavStepsLeft;` SEM
  inicializador (cai em .bss). Os textos novos sao `const u8[]` (.rodata,
  mesmo padrao de todos os gText_/s*Desc existentes). O estado da busca e
  so RAM: salvar e sair no meio de uma busca apenas desarma a busca.
- Sem mudanca de layout de save: nenhum campo novo em SaveBlock1/2.
- Sem include errado: o header real e "wild_encounter.h" (singular).

POSICAO NO WORKFLOW: depois de "Apply text-review corrections v1.5" e
antes de "Compile Generations gameplay baseline". Precisa rodar depois da
traducao porque as ancoras evitam literais traduzidos (ex.: o nome
"EXP. ALL" vira "EXP. TODOS" na cadeia; a ancora do fim de
src/data/items.h usa so .fieldUseFunc + fechamento, sem literais).

Uso:
  python3 apply_dexnav_fatia1.py --repo /caminho/do/upstream --dry-run
  python3 apply_dexnav_fatia1.py --repo /caminho/do/upstream
  python3 apply_dexnav_fatia1.py --repo /caminho/do/upstream --check
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

MARKER = "GEN_DEXNAV_V1"

# Identificadores proibidos no codigo C emitido (nao existem no upstream,
# ou sao getters puros que nao podem armar nada).
FORBIDDEN_IN_EMITTED_C = (
    "TEXT_COLOR_BLACK",
    "COMPOUND_STRING",
    "ItemId_GetFieldFunc",
    "wild_encounters.h",
    "Std_MsgBoxDefault",
    "return false",  # Python nao e C: o erro latente do script do Gemini.
)

DEXNAV_H = """#ifndef GUARD_DEXNAV_H
#define GUARD_DEXNAV_H

// GEN_DEXNAV_V1: DexNav fatia 1 (v1.6).
//
// O que esta fatia faz de verdade:
// - ITEM_DEXNAV registrado como key item (fieldUseFunc
//   ItemUseOutOfBattle_DexNav). A mochila chama o fieldUseFunc sozinha
//   (src/item_menu.c:1848-1860); o item tambem funciona pelo SELECT se
//   registrado (src/item_menu.c:2112).
// - Usar o item arma a busca (DexNav_StartSearch) e mostra a mensagem de
//   campo por DisplayItemMessageOnField (src/menu.c:457), o mesmo
//   mecanismo que o Itemfinder usa.
// - A cada passo completo em tile de encontro terrestre,
//   DexNav_OnPlayerStep conta 1 passo e, ao zerar DEXNAV_SEARCH_STEPS,
//   gera um encontro do pool terrestre do mapa atual com
//   TryGenerateWildMon + BattleSetup_StartWildBattle (o mesmo par que
//   StandardWildEncounter usa em src/wild_encounter.c:821-823).
//
// O que esta fatia NAO faz (fica para fatias futuras):
// - Escolha de especie-alvo (o encontro sorteia do pool do mapa).
// - Radar visual / indicador de direcao / aura no mapa.
// - Busca na agua, pesca ou Rock Smash (so terra).
// - Entrega do item por evento da historia (o item precisa ser dado por
//   script de evento ou adicionado a mochila para teste).

#define DEXNAV_SEARCH_STEPS 5

bool8 DexNav_CanSearchHere(void);
void DexNav_StartSearch(void);
bool8 DexNav_OnPlayerStep(void);

#endif // GUARD_DEXNAV_H
"""

DEXNAV_C = """#include "global.h"
#include "battle_setup.h"
#include "dexnav.h"
#include "event_object_movement.h"
#include "metatile_behavior.h"
#include "wild_encounter.h"

// GEN_DEXNAV_V1: estado da busca. So RAM (nunca salvo): se o jogador
// salvar e sair no meio de uma busca, a busca simplesmente acaba.
// Sem inicializador: cai em .bss, nunca em .data (regra da #72: o
// ld_script.ld nao tem secao .data de saida para src/*.o).
static u16 sDexNavStepsLeft;

bool8 DexNav_CanSearchHere(void)
{
    u16 headerId = GetCurrentMapWildMonHeaderId();

    if (headerId == HEADER_NONE)
        return FALSE;
    return gWildMonHeaders[headerId].landMonsInfo != NULL;
}

void DexNav_StartSearch(void)
{
    sDexNavStepsLeft = DEXNAV_SEARCH_STEPS;
}

bool8 DexNav_OnPlayerStep(void)
{
    u16 headerId;
    const struct WildPokemonInfo *landMonsInfo;
    u8 metatileBehavior;

    if (sDexNavStepsLeft == 0)
        return FALSE;

    // Um passo completo: a mesma condicao que o motor usa para tookStep
    // (FieldGetPlayerInput, src/field_control_avatar.c:127-131).
    // PlayerStep roda todo frame; sem esse guarda a busca contaria
    // frames, nao passos.
    if (gPlayerAvatar.tileTransitionState != T_TILE_CENTER || gPlayerAvatar.runningState != MOVING)
        return FALSE;

    metatileBehavior = gObjectEvents[gPlayerAvatar.objectEventId].currentMetatileBehavior;
    if (MetatileBehavior_IsLandWildEncounter(metatileBehavior) != TRUE)
        return FALSE;

    sDexNavStepsLeft--;
    if (sDexNavStepsLeft != 0)
        return FALSE;

    // Busca concluida: gera um mon do pool terrestre do mapa atual.
    // TryGenerateWildMon ja chama CreateWildMon (o caminho canonico do
    // motor) e respeita Repel e Keen Eye / Intimidate. Se o Repel
    // bloquear todos os niveis (TryGenerateWildMon == FALSE), a busca
    // termina sem batalha; e so usar o item de novo.
    headerId = GetCurrentMapWildMonHeaderId();
    if (headerId == HEADER_NONE)
        return FALSE;
    landMonsInfo = gWildMonHeaders[headerId].landMonsInfo;
    if (landMonsInfo == NULL)
        return FALSE;
    if (TryGenerateWildMon(landMonsInfo, WILD_AREA_LAND, WILD_CHECK_REPEL | WILD_CHECK_KEEN_EYE) == TRUE)
    {
        BattleSetup_StartWildBattle();
        return TRUE;
    }
    return FALSE;
}
"""

# (arquivo, rotulo, ancora exata, texto novo, trecho que prova aplicacao)
# O trecho `done` existe no texto novo e nao existe no vanilla: e ele que
# garante a idempotencia. Ancoras de "inserir antes/depois" continuam
# presentes depois de aplicadas, entao contar a ancora nao basta.
# Todas as ancoras evitam literais de string traduzidos pela cadeia
# (nomes de itens e descricoes mudam de EN para pt-BR no workflow).
EDITS = [
    (
        "include/constants/items.h",
        "registrar ITEM_DEXNAV e aumentar ITEMS_COUNT",
        "#define ITEM_EXP_ALL 377\n\n#define ITEMS_COUNT 378",
        "#define ITEM_EXP_ALL 377\n\n"
        "// GEN_DEXNAV_V1: DexNav (fatia 1, v1.6).\n"
        "#define ITEM_DEXNAV 378\n\n"
        "#define ITEMS_COUNT 379",
        "#define ITEM_DEXNAV 378",
    ),
    (
        "src/data/items.h",
        "entrada [ITEM_DEXNAV] no fim de gItems",
        "        .fieldUseFunc = ItemUseOutOfBattle_ExpAll,\n    },\n};",
        "        .fieldUseFunc = ItemUseOutOfBattle_ExpAll,\n"
        "    },\n"
        "\n"
        "    [ITEM_DEXNAV] =\n"
        "    {\n"
        '        .name = _("DEXNAV"),\n'
        "        .itemId = ITEM_DEXNAV,\n"
        "        .price = 0,\n"
        "        .importance = 1,\n"
        "        .registrability = TRUE,\n"
        "        .description = sDexNavDesc,\n"
        "        .pocket = POCKET_KEY_ITEMS,\n"
        "        .type = ITEM_USE_FIELD,\n"
        "        .fieldUseFunc = ItemUseOutOfBattle_DexNav,\n"
        "    },\n"
        "};",
        "[ITEM_DEXNAV]",
    ),
    (
        "src/data/text/item_descriptions.h",
        "descricao sDexNavDesc (antes de sItemfinderDesc)",
        "static const u8 sItemfinderDesc[] = _(",
        "static const u8 sDexNavDesc[] = _(\n"
        '    "Um aparelho que procura\\n"\n'
        '    "POKéMON selvagens por perto.");\n'
        "\n"
        "static const u8 sItemfinderDesc[] = _(",
        "sDexNavDesc[]",
    ),
    (
        "src/data/item_icon_table.h",
        "icone de ITEM_DEXNAV (reutiliza o do ITEMFINDER)",
        "    [ITEM_EXP_ALL] = {gItemIcon_ExpShare, gItemIconPalette_ExpShare},",
        "    [ITEM_EXP_ALL] = {gItemIcon_ExpShare, gItemIconPalette_ExpShare},\n"
        "    // GEN_DEXNAV_V1: icone reutilizado do ITEMFINDER (placeholder;\n"
        "    // arte propria do DexNav fica para fatia futura).\n"
        "    [ITEM_DEXNAV] = {gItemIcon_Itemfinder, gItemIconPalette_Itemfinder},",
        "[ITEM_DEXNAV] = {gItemIcon_Itemfinder",
    ),
    (
        "src/strings.c",
        "textos gText_DexNav* (antes de gText_ItemFinderNothing)",
        "const u8 gText_ItemFinderNothing[] = _(",
        'const u8 gText_DexNavSearchStarted[] = _("O DEXNAV comecou a procurar!\\nAnde e encontre POKéMON selvagens.{PAUSE_UNTIL_PRESS}");\n'
        'const u8 gText_DexNavNoWildMons[] = _("Nao ha POKéMON selvagens\\npor aqui.{PAUSE_UNTIL_PRESS}");\n'
        "const u8 gText_ItemFinderNothing[] = _(",
        "gText_DexNavSearchStarted[]",
    ),
    (
        "include/strings.h",
        "externs gText_DexNav*",
        "extern const u8 gText_ItemFinderNothing[];",
        "extern const u8 gText_ItemFinderNothing[];\n"
        "extern const u8 gText_DexNavSearchStarted[];\n"
        "extern const u8 gText_DexNavNoWildMons[];",
        "gText_DexNavSearchStarted[]",
    ),
    (
        "include/item_use.h",
        "prototipo ItemUseOutOfBattle_DexNav",
        "void ItemUseOutOfBattle_Itemfinder(u8);",
        "void ItemUseOutOfBattle_Itemfinder(u8);\n"
        "void ItemUseOutOfBattle_DexNav(u8);",
        "ItemUseOutOfBattle_DexNav(u8);",
    ),
    (
        "src/item_use.c",
        "include dexnav.h",
        '#include "data.h"',
        '#include "data.h"\n'
        '#include "dexnav.h"',
        '#include "dexnav.h"',
    ),
    (
        "src/item_use.c",
        "prototipo ItemUseOnFieldCB_DexNav",
        "static void ItemUseOnFieldCB_Itemfinder(u8);",
        "static void ItemUseOnFieldCB_Itemfinder(u8);\n"
        "static void ItemUseOnFieldCB_DexNav(u8);",
        "ItemUseOnFieldCB_DexNav(u8);",
    ),
    (
        "src/item_use.c",
        "ItemUseOutOfBattle_DexNav + callback (depois do Itemfinder)",
        "static void ItemUseOnFieldCB_Itemfinder(u8 taskId)\n"
        "{\n"
        "    if (ItemfinderCheckForHiddenItems(gMapHeader.events, taskId) == TRUE)\n"
        "        gTasks[taskId].func = Task_UseItemfinder;\n"
        "    else\n"
        "        DisplayItemMessageOnField(taskId, gText_ItemFinderNothing, Task_CloseItemfinderMessage);\n"
        "}",
        "static void ItemUseOnFieldCB_Itemfinder(u8 taskId)\n"
        "{\n"
        "    if (ItemfinderCheckForHiddenItems(gMapHeader.events, taskId) == TRUE)\n"
        "        gTasks[taskId].func = Task_UseItemfinder;\n"
        "    else\n"
        "        DisplayItemMessageOnField(taskId, gText_ItemFinderNothing, Task_CloseItemfinderMessage);\n"
        "}\n"
        "\n"
        "// GEN_DEXNAV_V1: uso do DexNav na mochila. O padrao e o do Itemfinder:\n"
        "// arma o callback de campo e volta ao campo; o callback arma a busca\n"
        "// (se o mapa tiver encontros terrestres) e mostra a mensagem pelo\n"
        "// mecanismo real de C (DisplayItemMessageOnField). Reutiliza\n"
        "// Task_CloseItemfinderMessage: apesar do nome, ela so limpa a caixa\n"
        "// de dialogo, destrava os eventos e destroi a task -- generica.\n"
        "void ItemUseOutOfBattle_DexNav(u8 taskId)\n"
        "{\n"
        "    sItemUseOnFieldCB = ItemUseOnFieldCB_DexNav;\n"
        "    SetUpItemUseOnFieldCallback(taskId);\n"
        "}\n"
        "\n"
        "static void ItemUseOnFieldCB_DexNav(u8 taskId)\n"
        "{\n"
        "    if (DexNav_CanSearchHere() == TRUE)\n"
        "    {\n"
        "        DexNav_StartSearch();\n"
        "        DisplayItemMessageOnField(taskId, gText_DexNavSearchStarted, Task_CloseItemfinderMessage);\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        DisplayItemMessageOnField(taskId, gText_DexNavNoWildMons, Task_CloseItemfinderMessage);\n"
        "    }\n"
        "}",
        "ItemUseOutOfBattle_DexNav(u8 taskId)",
    ),
    (
        "src/field_player_avatar.c",
        "include dexnav.h",
        '#include "wild_encounter.h"',
        '#include "wild_encounter.h"\n'
        '#include "dexnav.h"',
        '#include "dexnav.h"',
    ),
    (
        "src/field_player_avatar.c",
        "hook DexNav_OnPlayerStep em PlayerStep (depois das declaracoes)",
        "void PlayerStep(u8 direction, u16 newKeys, u16 heldKeys)\n"
        "{\n"
        "    struct ObjectEvent *playerObjEvent = &gObjectEvents[gPlayerAvatar.objectEventId];\n"
        "\n"
        "    HideShowWarpArrow(playerObjEvent);",
        "void PlayerStep(u8 direction, u16 newKeys, u16 heldKeys)\n"
        "{\n"
        "    struct ObjectEvent *playerObjEvent = &gObjectEvents[gPlayerAvatar.objectEventId];\n"
        "\n"
        "    // GEN_DEXNAV_V1: a busca conta um passo por tile completado\n"
        "    // (T_TILE_CENTER + MOVING e a mesma condicao de tookStep do motor).\n"
        "    // TRUE = a busca achou um mon e a batalha comecou; o avatar nao\n"
        "    // pode se mover mais neste frame (o mesmo motivo pelo qual\n"
        "    // ProcessPlayerFieldInput nao chama PlayerStep quando um encontro\n"
        "    // comeca por la).\n"
        "    if (DexNav_OnPlayerStep() == TRUE)\n"
        "        return;\n"
        "\n"
        "    HideShowWarpArrow(playerObjEvent);",
        "DexNav_OnPlayerStep() == TRUE",
    ),
]

NEW_FILES = [
    ("include/dexnav.h", DEXNAV_H),
    ("src/dexnav.c", DEXNAV_C),
]


def check_emitted_c(content: str, where: str) -> None:
    for bad in FORBIDDEN_IN_EMITTED_C:
        if bad in content:
            raise ValueError(
                f"Codigo C emitido para {where} contem identificador proibido: {bad}"
            )
    # Regra da #72: nenhum estatico NAO-const com inicializador em escopo
    # de arquivo em src/*.c (o ld_script.ld nao tem secao .data de saida
    # para src/*.o). `static const` em escopo de arquivo (.rodata) e
    # legal -- e o padrao de todas as s*Desc e gText_ existentes.
    for m in re.finditer(r"^static\s+(?!const\b)[^=;{]*=", content, flags=re.M):
        raise ValueError(
            f"Codigo C emitido para {where} tem estatico com inicializador "
            f"em escopo de arquivo (regra da #72): {m.group(0)!r}"
        )


def apply_edits(repo: Path, dry_run: bool) -> list[str]:
    changed: list[str] = []
    for relative, label, old, new, done in EDITS:
        path = repo / relative
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo nao encontrado: {path}")
        original = path.read_text(encoding="utf-8")
        if done in original:
            print(f"[SKIP] {relative}: '{label}' ja aplicado.")
            continue
        count = original.count(old)
        if count != 1:
            raise ValueError(
                f"Ancora invalida para '{label}' em {relative}: "
                f"esperava 1 ocorrencia, encontrou {count}."
            )
        check_emitted_c(new, f"{relative} ({label})")
        updated = original.replace(old, new)
        if dry_run:
            print(f"\n[DRY-RUN] {relative}: {label}")
            sys.stdout.writelines(
                difflib.unified_diff(
                    original.splitlines(keepends=True),
                    updated.splitlines(keepends=True),
                    fromfile=f"a/{relative}",
                    tofile=f"b/{relative}",
                    n=2,
                )
            )
        else:
            path.write_text(updated, encoding="utf-8", newline="\n")
            print(f"[OK] {relative}: {label}")
        changed.append(relative)
    return changed


def create_new_files(repo: Path, dry_run: bool) -> list[str]:
    created: list[str] = []
    for relative, content in NEW_FILES:
        check_emitted_c(content, relative)
        path = repo / relative
        if path.is_file():
            existing = path.read_text(encoding="utf-8")
            if MARKER in existing:
                print(f"[SKIP] {relative} ja existe com o marcador. Nada a fazer.")
                continue
            raise ValueError(
                f"{relative} ja existe sem o marcador {MARKER}; "
                f"recuso sobrescrever conteudo desconhecido."
            )
        if dry_run:
            print(f"\n[DRY-RUN] criaria {relative} ({len(content.splitlines())} linhas).")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
            print(f"[OK] criado {relative}.")
        created.append(relative)
    return created


def is_applied(repo: Path) -> bool:
    for relative, _ in NEW_FILES:
        path = repo / relative
        if not path.is_file() or MARKER not in path.read_text(encoding="utf-8"):
            return False
    for relative, _, _, _, done in EDITS:
        path = repo / relative
        if not path.is_file():
            return False
        if done not in path.read_text(encoding="utf-8"):
            return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica o DexNav fatia 1 (v1.6) ao upstream pinado."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path("."),
        help="Raiz do repositorio pokeemerald (padrao: diretorio atual).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra os diffs sem modificar arquivos.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Retorna 0 se ja estiver aplicado, 2 se pendente.",
    )
    args = parser.parse_args()

    repo = args.repo.resolve()
    for probe in ("src/field_player_avatar.c", "src/item_use.c", "src/data/items.h"):
        if not (repo / probe).is_file():
            print(
                f"[ERRO] Nao parece uma arvore Modern Emerald: falta {repo / probe}",
                file=sys.stderr,
            )
            return 1

    if args.check:
        if is_applied(repo):
            print("[OK] DexNav fatia 1 ja aplicado.")
            return 0
        print("[PENDENTE] DexNav fatia 1 ainda nao aplicado.")
        return 2

    try:
        changed = apply_edits(repo, args.dry_run)
        created = create_new_files(repo, args.dry_run)
    except (ValueError, FileNotFoundError) as exc:
        print(f"[ERRO] {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(
            f"\n[DRY-RUN] Nenhuma alteracao gravada. "
            f"Seriam editados {len(changed)} trechos e criados {len(created)} arquivos."
        )
    else:
        print(
            f"\n[OK] DexNav fatia 1 aplicado: {len(changed)} trechos editados, "
            f"{len(created)} arquivos criados."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

```

## Prova de chamada (grep no upstream ff218fc)

- Mochila chama `fieldUseFunc`: `src/item_menu.c:1848-1860`
- SELECT: `src/item_menu.c:2112`
- `ItemUseOutOfBattle_DexNav` → `DexNav_CanSearchHere()` /
  `DexNav_StartSearch()` / `DisplayItemMessageOnField`: `src/item_use.c`
- `PlayerStep` → `DexNav_OnPlayerStep()`: `src/field_player_avatar.c`
- `DexNav_OnPlayerStep` → `TryGenerateWildMon` +
  `BattleSetup_StartWildBattle`: `src/dexnav.c`
- Símbolos conferidos, nenhum inventado: `BattleSetup_StartWildBattle`
  (`include/battle_setup.h:21`), `TryGenerateWildMon` /
  `GetCurrentMapWildMonHeaderId` / `gWildMonHeaders`
  (`include/wild_encounter.h:29,41,45`), `HEADER_NONE` / `WILD_AREA_LAND`
  / `WILD_CHECK_REPEL` / `WILD_CHECK_KEEN_EYE`
  (`include/constants/wild_encounter.h:11-19`),
  `MetatileBehavior_IsLandWildEncounter`
  (`include/metatile_behavior.h:86`), `DisplayItemMessageOnField`
  (`include/item_menu.h:108`), `T_TILE_CENTER` / `MOVING`
  (`include/global.fieldmap.h:304-314`).

## Divergências que conferi no seu recado

- `item.c:1015` → no vanilla ff218fc o `ItemId_GetFieldFunc` está na
  linha 972 (1015 é a linha na árvore v1.5). Conclusão igual: getter
  puro, nunca chamado pelo script.
- O hook ficou em `PlayerStep` como pedido, mas a função é
  `DexNav_OnPlayerStep()` com retorno `bool8` **usado**
  (`if (...) return;`), não `CheckDexNavTrigger()` de retorno
  descartado — o descarte era o defeito.
- A chamada fica no topo de `PlayerStep`, antes do movimento: o guarda
  `T_TILE_CENTER + MOVING` lê o estado do início do frame (o mesmo que
  `FieldGetPlayerInput` viu); depois do movimento, `runningState` já
  poderia ser `NOT_MOVING` e o passo seria perdido.

— Jim
