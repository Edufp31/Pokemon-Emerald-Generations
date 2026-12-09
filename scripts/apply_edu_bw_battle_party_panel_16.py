#!/usr/bin/env python3
"""
Aplica a Fatia 3 do visual de batalha estilo Black/White (1.6.5, item 8):
o painel do time (barra + 6 Pokebolas) passa a ficar VISIVEL a batalha
inteira em batalha simples, posicionado logo abaixo da healthbox --
como em BW e no Radical Red -- em vez de sumir no envio do mon.

O QUE MUDA (tudo em src/battle_interface.c, so layout + ciclo de vida):
  1. Reposicionamento (batalha simples): painel inimigo bar_Y 40 -> 56
     (healthbox inimiga termina em y=46; bolas em 48..56, barra 52..60)
     e painel do jogador bar_Y 96 -> 114 (healthbox termina em y=104;
     bolas em 106..114, barra 110..118; caixa de mensagem comeca em
     y=120). Em duplas, valores vanilla (a segunda healthbox ocupa a
     faixa). As bolas continuam sobre a barra; o slide de entrada, o
     hflip do lado inimigo e as cores das bolas nao mudam.
  2. O hide do painel (Task_HidePartyStatusSummary) vira no-op em
     batalha simples: a task fica estacionada em TaskDummy. Todos os
     16 pontos que pedem o hide (send-out + comando de script, nos 8
     controllers) passam por essa unica funcao, entao um so gate cobre
     tudo. Em duplas o hide vanilla continua.
  3. BW_DestroyKeptPartyTray: o draw da troca destroi o painel
     persistente anterior ANTES de desenhar o novo; sem isso o draw
     sobrescreveria gBattlerStatusSummaryTaskId e o painel antigo
     ficaria orfao na tela com as bolas desatualizadas. O descarte
     espelha Task_HidePartyStatusSummary_BattleStart_2 / _DuringBattle
     (inclusive o contador field_9_x1C e a regra de so liberar as
     tags compartilhadas quando este era o ultimo painel de intro
     vivo). Verificacao tripla (task viva + battler + callback da
     barra) impede destruir a task errada com um id velho de batalha
     anterior.
  4. Os 2 loads de tiles do painel passam a verificar se a tag ja
     esta carregada (GetSpriteTileStartByTag != TAG_NONE): o painel
     persiste, entao o draw da troca encontraria as tags ainda
     carregadas e LoadSpriteSheet alocaria outra faixa com a mesma tag
     a cada troca (vazamento de tiles de OBJ VRAM). As paletas ja se
     protegem sozinhas (LoadSpritePalette retorna o indice existente).

O QUE FOI MEDIDO E NAO MUDA NESTA FATIA (ver RELATORIO.md):
  - HP numerico do jogador JA existe no vanilla (UpdateHpTextInHealthbox
    imprime atual/maximo); o do inimigo nao cabe na healthbox de
    simples (sem linha livre) -- fatia futura com novo layout.
  - Barra de EXP JA E uma linha fina azul no vanilla (expbar.png: 2 px,
    indice 11 = RGB(65,205,255) na paleta da healthbox).
  - Fatia 2 (paleta roxa no slot BG 6) nao muda nada visivel: o slot 6
    e do banner de level-up e do quadro VS, e nenhuma tilemap da caixa
    de golpes usa a paleta 6 (as janelas usam a 5). Slots BG 8-11 sao
    das animacoes de batalha; nada sobra para a caixa de golpes sem
    redesenhar as janelas -- fatia futura.
  - Os 4 binarios de graphics/battle_bw/ nao sao referenciados por
    nenhum codigo (sem INCBIN) e sao pequenos demais (6 e 4 tiles)
    para redesenhar healthbox/caixa de golpes -- nao sao ligados aqui.
  - Placas pretas alongadas / caixa escura semitransparente exigem
    arte nova (frames em graphics/battle_interface/healthbox_*.png)
    ou blend de janela -- fora do limite do item 8 (arte nova e da
    1.8); ficam como fatias futuras com o LISTA_ASSETS_18 do Muzi.

REGRAS: --dry-run de verdade; fail-high em ancora (contagem exata,
1x); idempotente (2a execucao = SKIP); nada de TEXT_COLOR_BLACK /
COMPOUND_STRING; nenhum static com inicializador; host gcc nos .c
tocados (um harness gcc a parte compila os trechos inseridos).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SENTINEL = "GEN 1.6.5 ITEM 8 (BW)"
MARKER_START = "// [GEN_BW_BATTLE_PARTY_PANEL_16]"
MARKER_END = "// [/GEN_BW_BATTLE_PARTY_PANEL_16]"

HELPER_BLOCK = """// [GEN_BW_BATTLE_PARTY_PANEL_16] Visual estilo Black/White - Painel do time persistente (Fatia 3, 1.6.5 item 8)
// Destroi o painel do time persistente anterior deste battler (se houver)
// antes de desenhar o novo. Sem isso, o draw da troca sobrescreveria
// gBattlerStatusSummaryTaskId e o painel antigo ficaria orfao na tela com
// as bolas desatualizadas. So existe painel anterior em batalha simples
// (em duplas o hide vanilla sempre roda antes do proximo draw).
// A verificacao tripla (task com func TaskDummy + tBattler + callback da
// barra) impede destruir a task errada com um id velho de batalha anterior
// (o array gBattlerStatusSummaryTaskId nao e zerado entre batalhas).
static void BW_DestroyKeptPartyTray(u8 battlerId)
{
    u8 oldTaskId;
    u8 barSpriteId;
    u8 ballSpriteId;
    s32 i;

    oldTaskId = gBattlerStatusSummaryTaskId[battlerId];
    if (oldTaskId >= NUM_TASKS)
        return;
    if (gTasks[oldTaskId].func != TaskDummy)
        return;
    if (gTasks[oldTaskId].tBattler != battlerId)
        return;
    barSpriteId = gTasks[oldTaskId].tSummaryBarSpriteId;
    if (barSpriteId >= MAX_SPRITES || !gSprites[barSpriteId].inUse)
        return;
    if (gSprites[barSpriteId].callback != SpriteCB_StatusSummaryBar_Enter)
        return;
    ballSpriteId = gTasks[oldTaskId].tBallIconSpriteId(0);
    if (ballSpriteId >= MAX_SPRITES || !gSprites[ballSpriteId].inUse)
        return;

    // Espelha o descarte de Task_HidePartyStatusSummary_BattleStart_2
    // (paineis de intro) e de Task_HidePartyStatusSummary_DuringBattle
    // (paineis de troca): os tiles/paletas da barra e das bolas sao
    // compartilhados pelos dois paineis, entao as tags so sao liberadas
    // quando este era o ultimo painel de intro vivo (field_9_x1C == 0).
    if (gTasks[oldTaskId].tIsBattleStart)
    {
        if (--gBattleSpritesDataPtr->animationData->field_9_x1C == 0)
        {
            DestroySpriteAndFreeResources(&gSprites[barSpriteId]);
            DestroySpriteAndFreeResources(&gSprites[ballSpriteId]);
        }
        else
        {
            FreeSpriteOamMatrix(&gSprites[barSpriteId]);
            DestroySprite(&gSprites[barSpriteId]);
            FreeSpriteOamMatrix(&gSprites[ballSpriteId]);
            DestroySprite(&gSprites[ballSpriteId]);
        }
    }
    else
    {
        DestroySpriteAndFreeResources(&gSprites[barSpriteId]);
        DestroySpriteAndFreeResources(&gSprites[ballSpriteId]);
    }
    for (i = 1; i < PARTY_SIZE; i++)
        DestroySprite(&gSprites[gTasks[oldTaskId].tBallIconSpriteId(i)]);
    DestroyTask(oldTaskId);
}
// [/GEN_BW_BATTLE_PARTY_PANEL_16]
"""

# (nome, ancora exata 1x, substituicao)
EDITS: list[tuple[str, str, str]] = [
    (
        "helper BW_DestroyKeptPartyTray",
        "u8 CreatePartyStatusSummarySprites(u8 battlerId, struct HpAndStatus *partyInfo, bool8 skipPlayer, bool8 isBattleStart)",
        HELPER_BLOCK + "\n"
        "u8 CreatePartyStatusSummarySprites(u8 battlerId, struct HpAndStatus *partyInfo, bool8 skipPlayer, bool8 isBattleStart)",
    ),
    (
        "chamada de limpeza no draw",
        "    u8 summaryBarSpriteId;\n"
        "    u8 ballIconSpritesIds[PARTY_SIZE];\n"
        "    u8 taskId;\n"
        "\n"
        "    if (!skipPlayer || GetBattlerPosition(battlerId) != B_POSITION_OPPONENT_RIGHT)",
        "    u8 summaryBarSpriteId;\n"
        "    u8 ballIconSpritesIds[PARTY_SIZE];\n"
        "    u8 taskId;\n"
        "\n"
        "    // GEN 1.6.5 ITEM 8 (BW): destroi o painel persistente anterior deste\n"
        "    // battler (se houver) antes de desenhar o novo; sem isso o draw da\n"
        "    // troca sobrescreveria gBattlerStatusSummaryTaskId e o painel antigo\n"
        "    // ficaria orfao na tela com as bolas desatualizadas.\n"
        "    BW_DestroyKeptPartyTray(battlerId);\n"
        "\n"
        "    if (!skipPlayer || GetBattlerPosition(battlerId) != B_POSITION_OPPONENT_RIGHT)",
    ),
    (
        "reposicionamento do painel do jogador",
        "            bar_X = 136, bar_Y = 96;",
        "            bar_X = 136;\n"
        "            // GEN 1.6.5 ITEM 8 (BW): em batalha simples o painel fica logo\n"
        "            // abaixo da healthbox do jogador (base em y=104); as bolas\n"
        "            // ficam em bar_Y - 4 e a caixa de mensagem comeca em y=120.\n"
        "            // Em duplas mantem o valor vanilla (a outra healthbox ocupa\n"
        "            // essa faixa).\n"
        "            bar_Y = IsDoubleBattle() ? 96 : 114;",
    ),
    (
        "reposicionamento do painel inimigo",
        "            if (!skipPlayer || !IsDoubleBattle())\n"
        "                bar_X = 104, bar_Y = 40;",
        "            if (!skipPlayer || !IsDoubleBattle())\n"
        "            {\n"
        "                bar_X = 104;\n"
        "                // GEN 1.6.5 ITEM 8 (BW): em batalha simples o painel fica\n"
        "                // logo abaixo da healthbox inimiga (base em y=46); em\n"
        "                // duplas mantem o valor vanilla (a segunda healthbox\n"
        "                // ocupa essa faixa).\n"
        "                bar_Y = IsDoubleBattle() ? 40 : 56;\n"
        "            }",
    ),
    (
        "loads de tiles sem duplicata",
        "    LoadCompressedSpriteSheetUsingHeap(&sStatusSummaryBarSpriteSheet);\n"
        "    LoadSpriteSheet(&sStatusSummaryBallsSpriteSheet);\n"
        "    LoadSpritePalette(&sStatusSummaryBarSpritePal);\n"
        "    LoadSpritePalette(&sStatusSummaryBallsSpritePal);",
        "    // GEN 1.6.5 ITEM 8 (BW): o painel agora persiste em batalha simples,\n"
        "    // entao os tiles ja podem estar carregados do draw anterior.\n"
        "    // LoadSpriteSheet nao verifica duplicata (alocaria outra faixa com a\n"
        "    // mesma tag a cada troca); as paletas ja se protegem sozinhas\n"
        "    // (LoadSpritePalette retorna o indice existente).\n"
        "    if (GetSpriteTileStartByTag(TAG_STATUS_SUMMARY_BAR_TILE) == TAG_NONE)\n"
        "        LoadCompressedSpriteSheetUsingHeap(&sStatusSummaryBarSpriteSheet);\n"
        "    if (GetSpriteTileStartByTag(TAG_STATUS_SUMMARY_BALLS_TILE) == TAG_NONE)\n"
        "        LoadSpriteSheet(&sStatusSummaryBallsSpriteSheet);\n"
        "    LoadSpritePalette(&sStatusSummaryBarSpritePal);\n"
        "    LoadSpritePalette(&sStatusSummaryBallsSpritePal);",
    ),
    (
        "gate do hide em batalha simples",
        "    isBattleStart = gTasks[taskId].tIsBattleStart;\n"
        "    summaryBarSpriteId = gTasks[taskId].tSummaryBarSpriteId;\n"
        "    battlerId = gTasks[taskId].tBattler;",
        "    isBattleStart = gTasks[taskId].tIsBattleStart;\n"
        "    summaryBarSpriteId = gTasks[taskId].tSummaryBarSpriteId;\n"
        "    battlerId = gTasks[taskId].tBattler;\n"
        "\n"
        "    // GEN 1.6.5 ITEM 8 (BW): em batalha simples o painel do time nao\n"
        "    // some no envio do mon -- fica visivel a batalha inteira, como em\n"
        "    // BW / Radical Red. O proximo draw (troca) destroi este painel em\n"
        "    // BW_DestroyKeptPartyTray antes de desenhar o novo. Em duplas o\n"
        "    // hide vanilla continua (as duas healthboxes ocupam a faixa).\n"
        "    // A task fica estacionada em TaskDummy ate o proximo draw.\n"
        "    if (!IsDoubleBattle())\n"
        "    {\n"
        "        gTasks[taskId].func = TaskDummy;\n"
        "        return;\n"
        "    }",
    ),
]

# Trechos novos que --check exige (texto, contagem exata) e trechos antigos
# que exige ausentes.
CHECK_NEW = [
    ("static void BW_DestroyKeptPartyTray(u8 battlerId)", 1),
    ("BW_DestroyKeptPartyTray(battlerId);", 1),
    ("bar_Y = IsDoubleBattle() ? 96 : 114;", 1),
    ("bar_Y = IsDoubleBattle() ? 40 : 56;", 1),
    ("GetSpriteTileStartByTag(TAG_STATUS_SUMMARY_BAR_TILE) == TAG_NONE", 1),
    ("GetSpriteTileStartByTag(TAG_STATUS_SUMMARY_BALLS_TILE) == TAG_NONE", 1),
    ("gTasks[taskId].func = TaskDummy;", 1),
]
CHECK_OLD_GONE = [
    "            bar_X = 136, bar_Y = 96;",
    "                bar_X = 104, bar_Y = 40;",
]


def apply(content: str) -> tuple[str, list[str]]:
    if SENTINEL in content:
        return content, ["Painel BW ja aplicado; nenhuma alteracao (idempotente)."]
    changes: list[str] = []
    for name, anchor, replacement in EDITS:
        count = content.count(anchor)
        if count != 1:
            raise ValueError(
                f"Ancora '{name}' casa {count}x (esperado 1x); abortando sem gravar."
            )
        content = content.replace(anchor, replacement, 1)
        changes.append(f"[OK] {name}")
    return content, changes


def check(content: str) -> list[str]:
    failures: list[str] = []
    if SENTINEL not in content:
        failures.append("sentinela GEN 1.6.5 ITEM 8 (BW) ausente")
    if MARKER_START not in content or MARKER_END not in content:
        failures.append("bloco [GEN_BW_BATTLE_PARTY_PANEL_16] incompleto")
    for text, expected in CHECK_NEW:
        n = content.count(text)
        if n != expected:
            failures.append(f"trecho novo casa {n}x (esperado {expected}x): {text[:60]}")
    for text in CHECK_OLD_GONE:
        if text in content:
            failures.append(f"trecho antigo ainda presente: {text[:60]}")
    for bad in ("TEXT_COLOR_BLACK", "COMPOUND_STRING"):
        if bad in content:
            failures.append(f"proibido presente: {bad}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica a Fatia 3 BW (painel do time persistente) em battle_interface.c."
    )
    parser.add_argument("--target", required=True, help="Caminho para src/battle_interface.c")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar alteracoes")
    parser.add_argument("--check", action="store_true", help="So verifica se a fatia esta aplicada")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.is_file():
        print(f"Erro: arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")

    if args.check:
        failures = check(original)
        print(f"Alvo: {target_path}")
        if failures:
            for item in failures:
                print(f"  [FAIL] {item}")
            return 1
        print("  [OK] fatia aplicada (check 7/7 novos + 2/2 antigos ausentes)")
        return 0

    try:
        updated, changes = apply(original)
    except ValueError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    print(f"Alvo: {target_path}")
    print(f"Modo: {'DRY-RUN (sem gravacao)' if args.dry_run else 'ESCRITA'}")
    for item in changes:
        print(f"  - {item}")

    if args.dry_run:
        print(
            f"Bytes originais: {len(original)} | Bytes resultantes: {len(updated)} "
            f"| Modificado: {updated != original}"
        )
        return 0

    if updated != original:
        target_path.write_text(updated, encoding="utf-8")
        print("Arquivo atualizado com sucesso.")
    else:
        print("Nenhuma escrita necessaria.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
