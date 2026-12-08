#!/usr/bin/env python3
"""Reaprender golpes a partir da tela de Resumo (v1.6) — Pokemon Emerald: Generations.

Base: Modern Emerald, pin ff218fcf18679e87e61a2b2523c83aa9e3f0df69.
Alvo: v1.6 (a rodada 3 do Gemini para este item foi REJEITADA; este
script reimplementa o item do zero, sem reaproveitar o script da v3).

O problema (verificacao da rodada 3, secao 4 de
gemini-v16-retorno-2026-12-08-v3/VERIFICACAO.md):
- A v3 nunca inseriu a opcao no Summary (a ancora
  "Cb2_InitPokemonSummaryScreen" nao existe; o callback real e
  CB2_InitSummaryScreen, pokemon_summary_screen.c:1166).
- O .c gerado nao compilava: EGG_MOVES_COUNT nao existe em lugar
  nenhum (o certo seria um buffer de ate MAX_LEVEL_UP_MOVES = 20;
  o vanilla usa MAX_RELEARNER_MOVES = 25).
- Nao voltava ao Summary: TeachMoveRelearnerMove() e assincrono
  (cria Task_WaitForFadeOut e instala CB2_InitLearnMove depois do
  fade), entao o SetMainCallback2 sincrono logo depois era
  sobrescrito; o estado terminal seguia MENU_STATE_RETURN_TO_FIELD
  -> CB2_ReturnToField (caia no campo).

O desenho deste script (nada de novo inventado; so liga pecas que
ja existem no vanilla):
1. Linha visivel "REAPRENDER" como 5a linha da pagina de golpes do
   Summary, no modo de selecao de golpe — o mesmo lugar onde o
   vanilla mostra "CANCEL". A maquinaria do cursor ja suporta a 5a
   linha (indice MAX_MON_MOVES): ChangeSelectedMove circula 0..4,
   PrintMoveDetails(MOVE_NONE) limpa a descricao, e o botao B
   continua saindo do modo de selecao. A linha so aparece quando o
   mon tem golpes reaprendiveis (modo NORMAL, mon do time, nao ovo,
   sem lockMovesFlag); senao, continua "CANCEL" como no vanilla.
2. Apertar A na linha REAPRENDER salva o contexto de retorno
   (indice do time + callback de saida do Summary + gFieldCallback),
   troca o callback de saida do Summary por
   SummaryMoveRelearner_CB2_Start e fecha o Summary do jeito normal
   (BeginCloseSummaryScreen). E o mesmo padrao do rename do Summary
   (Task_OpenSummaryRenameScreen / CB2_SummaryScreenAfterRename,
   passo 08 da cadeia): fechar limpo e reabrir depois.
3. O Relearner vanilla roda inteiro (TeachMoveRelearnerMove):
   lista de golpes, confirmacao, esquecer golpe antigo pela tela de
   Summary em modo SELECT_MOVE, fanfarra. Nenhuma logica de ensino
   nova — o Relearner vanilla ja faz tudo.
4. No estado terminal do Relearner (MENU_STATE_RETURN_TO_FIELD),
   se a viagem comecou no Summary, reabre o Summary no mesmo mon
   (SUMMARY_MODE_NORMAL, callback original salvo) em vez de voltar
   ao campo. Desistir no Relearner volta ao Summary do mesmo jeito
   (o caminho GIVE_UP -> FADE_AND_RETURN cai no mesmo estado).

O que este script NAO faz (limitacoes honestas):
- Nao cria tela nova de Relearner nem lista nova de golpes: reusa
  o Relearner vanilla. A unica tela nova e a linha REAPRENDER.
- A linha so aparece dentro do modo de selecao de golpe (apos
  apertar A na pagina de golpes), como o CANCEL vanilla — nao na
  pagina impressa antes de entrar na selecao.
- So vale para mon do time em modo NORMAL. Mon de caixa (PC),
  ovo, modo LOCK_MOVES (batalha/troca) e modo SELECT_MOVE
  (deleter de golpes, Relearner escolhendo o que esquecer) nao
  mostram a linha e nao mudam de comportamento.
- Sem compilacao ARM local (nao ha arm-none-eabi-gcc neste
  ambiente): a checagem de identificadores e feita com grep
  ficheiro:linha; a compilacao de verdade fica para o CI e o
  teste no mGBA fica para o Eduardo.

Uso:
    python3 apply_edu_relearn_summary_v16.py --repo <raiz-do-repo>
    python3 apply_edu_relearn_summary_v16.py --repo <raiz> --dry-run
Idempotente: segunda execucao nao muda nada (marca
EDU_V16_SUMMARY_RELEARN nos arquivos patchados; arquivos novos
comparados por conteudo). Ancora com contagem exata: qualquer
divergencia aborta antes de escrever qualquer arquivo.
"""

import argparse
import sys
from pathlib import Path

MARKER = "EDU_V16_SUMMARY_RELEARN"

SUMMARY_C = "src/pokemon_summary_screen.c"
RELEARNER_C = "src/move_relearner.c"
NEW_H = "include/summary_move_relearner.h"
NEW_C = "src/summary_move_relearner.c"

NEW_H_CONTENT = """#ifndef GUARD_SUMMARY_MOVE_RELEARNER_H
#define GUARD_SUMMARY_MOVE_RELEARNER_H

#include "global.h"
#include "main.h"
#include "pokemon.h"

/*
 * Reaprender golpes a partir da tela de Resumo (v1.6).
 *
 * Este modulo nao cria tela nova de Relearner: reusa o Relearner
 * vanilla (TeachMoveRelearnerMove) e volta para o Resumo quando ele
 * termina. O estado da viagem (indice do time, callback de saida do
 * Resumo, gFieldCallback) vive aqui, em EWRAM, fora do
 * sMoveRelearnerStruct (que o Relearner libera no fim).
 */

extern const u8 gText_SummaryRelearn[];

/* TRUE se o mon tem algum golpe reaprendivel (level-up nao aprendido
 * ainda, ou egg move quando FLAG_EGG_MOVES_TUTOR esta ligada). */
bool8 SummaryMoveRelearner_CanOpenFromSummary(struct Pokemon *mon);

/* Salva o contexto de retorno antes de fechar o Summary. */
void SummaryMoveRelearner_SaveReturnContext(u8 partyIndex, MainCallback returnCallback);

/* Callback de saida do Summary: abre o Relearner vanilla. */
void SummaryMoveRelearner_CB2_Start(void);

/* TRUE enquanto uma viagem Resumo -> Relearner -> Resumo esta ativa. */
bool8 SummaryMoveRelearner_ShouldReturnToSummary(void);

/* Reabre o Summary no mesmo mon, com o callback original. */
void SummaryMoveRelearner_ReturnToSummary(void);

#endif // GUARD_SUMMARY_MOVE_RELEARNER_H
"""

NEW_C_CONTENT = """#include "global.h"
#include "main.h"
#include "event_data.h"
#include "move_relearner.h"
#include "overworld.h"
#include "pokemon.h"
#include "pokemon_summary_screen.h"
#include "summary_move_relearner.h"

/*
 * Reaprender golpes a partir da tela de Resumo (v1.6).
 *
 * Fluxo:
 *   Resumo (pagina de golpes, modo de selecao) --A na linha REAPRENDER-->
 *   SummaryScreen_OpenMoveRelearner (pokemon_summary_screen.c):
 *   salva o contexto, troca o callback de saida do Summary por
 *   SummaryMoveRelearner_CB2_Start e fecha o Summary do jeito normal.
 *   SummaryMoveRelearner_CB2_Start abre o Relearner vanilla
 *   (TeachMoveRelearnerMove, com gSpecialVar_0x8004 = indice do time).
 *   No estado terminal do Relearner (MENU_STATE_RETURN_TO_FIELD),
 *   SummaryMoveRelearner_ReturnToSummary reabre o Summary no mesmo
 *   mon com o callback original salvo.
 *
 * O que este modulo NAO faz: nao cria tela nem lista nova de golpes
 * (o Relearner vanilla ja lista, confirma e ensina); nao toca em
 * SaveBlock (nenhum campo novo, sizeof(struct SaveBlock2) intocado);
 * nao muda o comportamento do Relearner quando ele e aberto por
 * script/NPC (o flag "active" so existe na viagem via Summary).
 */

const u8 gText_SummaryRelearn[] = _("REAPRENDER");

static EWRAM_DATA struct
{
    u8 partyIndex;
    MainCallback returnCallback;
    void (*fieldCallback)(void);
    bool8 active;
} sSummaryRelearner = {0};

bool8 SummaryMoveRelearner_CanOpenFromSummary(struct Pokemon *mon)
{
    if (mon == NULL)
        return FALSE;
    if (GetMonData(mon, MON_DATA_SPECIES, NULL) == SPECIES_NONE)
        return FALSE;
    if (GetMonData(mon, MON_DATA_IS_EGG, NULL))
        return FALSE;
    /* GetNumberOfRelearnableMoves ja devolve 0 para ovo e respeita
     * FLAG_EGG_MOVES_TUTOR (egg moves no lugar de level-up), igual
     * ao que o Relearner vai listar em CreateLearnableMovesList. */
    return GetNumberOfRelearnableMoves(mon) != 0;
}

void SummaryMoveRelearner_SaveReturnContext(u8 partyIndex, MainCallback returnCallback)
{
    sSummaryRelearner.partyIndex = partyIndex;
    sSummaryRelearner.returnCallback = returnCallback;
    sSummaryRelearner.fieldCallback = gFieldCallback;
    sSummaryRelearner.active = TRUE;
}

void SummaryMoveRelearner_CB2_Start(void)
{
    gSpecialVar_0x8004 = sSummaryRelearner.partyIndex;
    TeachMoveRelearnerMove();
}

bool8 SummaryMoveRelearner_ShouldReturnToSummary(void)
{
    return sSummaryRelearner.active;
}

void SummaryMoveRelearner_ReturnToSummary(void)
{
    u8 partyIndex = sSummaryRelearner.partyIndex;
    MainCallback returnCallback = sSummaryRelearner.returnCallback;

    sSummaryRelearner.active = FALSE;
    gFieldCallback = sSummaryRelearner.fieldCallback;
    ShowPokemonSummaryScreen(SUMMARY_MODE_NORMAL, gPlayerParty, partyIndex, gPlayerPartyCount - 1, returnCallback);
}
"""

# --- Patches em src/pokemon_summary_screen.c ---

SUMMARY_INCLUDE_OLD = '#include "pokemon_summary_screen.h"'
SUMMARY_INCLUDE_NEW = (
    '#include "pokemon_summary_screen.h"\n'
    '#include "summary_move_relearner.h" /* ' + MARKER + ' */'
)

SUMMARY_HELPERS_ANCHOR = "static void Task_HandleInput_MoveSelect(u8 taskId)\n{"
SUMMARY_HELPERS_NEW = """/* """ + MARKER + """: opcao REAPRENDER na 5a linha da pagina de golpes.
 * So aparece no modo NORMAL, para mon do time (nao box/ovo), com
 * golpes reaprendiveis; a linha so existe no modo de selecao de
 * golpe, como o CANCEL vanilla. */
static bool8 SummaryScreen_RelearnAvailable(void)
{
    if (sMonSummaryScreen->mode != SUMMARY_MODE_NORMAL)
        return FALSE;
    if (sMonSummaryScreen->isBoxMon)
        return FALSE;
    if (sMonSummaryScreen->lockMovesFlag)
        return FALSE;
    if (sMonSummaryScreen->summary.isEgg)
        return FALSE;
    return SummaryMoveRelearner_CanOpenFromSummary(&sMonSummaryScreen->monList.mons[sMonSummaryScreen->curMonIndex]);
}

static void SummaryScreen_OpenMoveRelearner(u8 taskId)
{
    SummaryMoveRelearner_SaveReturnContext(sMonSummaryScreen->curMonIndex, sMonSummaryScreen->callback);
    sMonSummaryScreen->callback = SummaryMoveRelearner_CB2_Start;
    BeginCloseSummaryScreen(taskId);
}

static void Task_HandleInput_MoveSelect(u8 taskId)
{"""

SUMMARY_CANCEL_OLD = """    if (sMonSummaryScreen->newMove == MOVE_NONE)
    {
        PrintTextOnWindow(windowId1, gText_Cancel, 0, 65, 0, 1);
    }"""
SUMMARY_CANCEL_NEW = """    if (sMonSummaryScreen->newMove == MOVE_NONE)
    {
        if (SummaryScreen_RelearnAvailable()) /* """ + MARKER + """ */
            PrintTextOnWindow(windowId1, gText_SummaryRelearn, 0, 65, 0, 1);
        else
            PrintTextOnWindow(windowId1, gText_Cancel, 0, 65, 0, 1);
    }"""

SUMMARY_ABUTTON_OLD = """            if (sMonSummaryScreen->lockMovesFlag == TRUE
             || (sMonSummaryScreen->newMove == MOVE_NONE && sMonSummaryScreen->firstMoveIndex == MAX_MON_MOVES))
            {
                PlaySE(SE_SELECT);
                CloseMoveSelectMode(taskId);
            }"""
SUMMARY_ABUTTON_NEW = """            if (sMonSummaryScreen->lockMovesFlag == TRUE
             || (sMonSummaryScreen->newMove == MOVE_NONE && sMonSummaryScreen->firstMoveIndex == MAX_MON_MOVES))
            {
                PlaySE(SE_SELECT);
                if (sMonSummaryScreen->newMove == MOVE_NONE
                 && sMonSummaryScreen->firstMoveIndex == MAX_MON_MOVES
                 && SummaryScreen_RelearnAvailable()) /* """ + MARKER + """ */
                    SummaryScreen_OpenMoveRelearner(taskId);
                else
                    CloseMoveSelectMode(taskId);
            }"""

# --- Patches em src/move_relearner.c ---

RELEARNER_INCLUDE_OLD = '#include "move_relearner.h"'
RELEARNER_INCLUDE_NEW = (
    '#include "move_relearner.h"\n'
    '#include "summary_move_relearner.h" /* ' + MARKER + ' */'
)

RELEARNER_RETURN_OLD = """    case MENU_STATE_RETURN_TO_FIELD:
        if (!gPaletteFade.active)
        {
            FreeMoveRelearnerResources();
            SetMainCallback2(CB2_ReturnToField);
        }
        break;"""
RELEARNER_RETURN_NEW = """    case MENU_STATE_RETURN_TO_FIELD:
        if (!gPaletteFade.active)
        {
            if (SummaryMoveRelearner_ShouldReturnToSummary()) /* """ + MARKER + """ */
            {
                FreeMoveRelearnerResources();
                SummaryMoveRelearner_ReturnToSummary();
            }
            else
            {
                FreeMoveRelearnerResources();
                SetMainCallback2(CB2_ReturnToField);
            }
        }
        break;"""

# (arquivo, texto-antigo, texto-novo, ocorrencias-esperadas, rotulo)
SUMMARY_PATCHES = [
    (SUMMARY_C, SUMMARY_INCLUDE_OLD, SUMMARY_INCLUDE_NEW, 1, "summary include"),
    (SUMMARY_C, SUMMARY_HELPERS_ANCHOR, SUMMARY_HELPERS_NEW, 1, "summary helpers"),
    (SUMMARY_C, SUMMARY_CANCEL_OLD, SUMMARY_CANCEL_NEW, 1, "summary 5a linha"),
    (SUMMARY_C, SUMMARY_ABUTTON_OLD, SUMMARY_ABUTTON_NEW, 1, "summary botao A"),
]
RELEARNER_PATCHES = [
    (RELEARNER_C, RELEARNER_INCLUDE_OLD, RELEARNER_INCLUDE_NEW, 1, "relearner include"),
    (RELEARNER_C, RELEARNER_RETURN_OLD, RELEARNER_RETURN_NEW, 1, "relearner retorno"),
]


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Arquivo obrigatorio ausente na base: {relative}")
    return path.read_text(encoding="utf-8")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise RuntimeError(
            f"Ancora '{label}': esperado {expected} ocorrencia(s), encontrado {found}."
        )
    return content.replace(old, new, 1)


def check_new_file(root: Path, relative: str, content: str) -> str:
    """'criar' se ausente, 'igual' se o conteudo ja bate, 'diferente' se mudou."""
    path = root / relative
    if not path.is_file():
        return "criar"
    if path.read_text(encoding="utf-8") == content:
        return "igual"
    return "diferente"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Adiciona reaprender golpes na tela de Resumo (v1.6)."
    )
    parser.add_argument("--repo", default=".", help="Raiz do repositorio (padrao: diretorio atual).")
    parser.add_argument("--dry-run", action="store_true", help="Mostra as mudancas sem gravar nada.")
    args = parser.parse_args()
    root = Path(args.repo)
    dry = args.dry_run
    tag = "[DRY-RUN] " if dry else ""

    # 1. Le tudo e valida TODAS as ancoras antes de escrever qualquer arquivo.
    summary_src = read_text(root, SUMMARY_C)
    relearner_src = read_text(root, RELEARNER_C)

    summary_marker_count = summary_src.count(MARKER)
    relearner_marker_count = relearner_src.count(MARKER)
    summary_done = summary_marker_count == 4
    relearner_done = relearner_marker_count == 2
    if not summary_done and summary_marker_count != 0:
        raise RuntimeError(
            f"{SUMMARY_C} em estado parcial: marcador {MARKER} aparece "
            f"{summary_marker_count}x (esperado 0 ou 4). Recuse aplicar."
        )
    if not relearner_done and relearner_marker_count != 0:
        raise RuntimeError(
            f"{RELEARNER_C} em estado parcial: marcador {MARKER} aparece "
            f"{relearner_marker_count}x (esperado 0 ou 2). Recuse aplicar."
        )

    new_summary = summary_src
    if not summary_done:
        for _path, old, new, expected, label in SUMMARY_PATCHES:
            new_summary = replace_exact(new_summary, old, new, expected, label)

    new_relearner = relearner_src
    if not relearner_done:
        for _path, old, new, expected, label in RELEARNER_PATCHES:
            new_relearner = replace_exact(new_relearner, old, new, expected, label)

    h_state = check_new_file(root, NEW_H, NEW_H_CONTENT)
    c_state = check_new_file(root, NEW_C, NEW_C_CONTENT)
    if h_state == "diferente":
        raise RuntimeError(f"{NEW_H} ja existe com conteudo diferente. Recuse sobrescrever.")
    if c_state == "diferente":
        raise RuntimeError(f"{NEW_C} ja existe com conteudo diferente. Recuse sobrescrever.")

    # 2. So agora escreve.
    if summary_done:
        print(f"[IGNORADO] {SUMMARY_C} ja contem a correcao.")
    else:
        print(f"{tag}[ATUALIZAR] {SUMMARY_C} (4 edicoes)")
        if not dry:
            (root / SUMMARY_C).write_text(new_summary, encoding="utf-8")

    if relearner_done:
        print(f"[IGNORADO] {RELEARNER_C} ja contem a correcao.")
    else:
        print(f"{tag}[ATUALIZAR] {RELEARNER_C} (2 edicoes)")
        if not dry:
            (root / RELEARNER_C).write_text(new_relearner, encoding="utf-8")

    if h_state == "igual":
        print(f"[IGNORADO] {NEW_H} ja esta atualizado.")
    else:
        print(f"{tag}[CRIAR] {NEW_H}")
        if not dry:
            (root / NEW_H).write_text(NEW_H_CONTENT, encoding="utf-8")

    if c_state == "igual":
        print(f"[IGNORADO] {NEW_C} ja esta atualizado.")
    else:
        print(f"{tag}[CRIAR] {NEW_C}")
        if not dry:
            (root / NEW_C).write_text(NEW_C_CONTENT, encoding="utf-8")

    print("Reaprender golpes no Summary (v1.6) concluido.")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        print(f"[ERRO FATAL] {exc}", file=sys.stderr)
        sys.exit(1)
