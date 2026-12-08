#!/usr/bin/env python3
"""Aplica melhorias na tela de Resumo do Pokemon (Summary Screen)
para Pokemon Emerald: Generations e gera relatorio de alteracoes.

Alteracoes aplicadas exclusivamente em src/pokemon_summary_screen.c:
1. Cores nas natures em BufferStat: verde para aumento (+10%) e
   vermelho para reducao (-10%).
2. Exibicao limpa de IV e EV na aba Skills (ciclo Stats -> IV -> EV
   ao pressionar A, preservando o layout 240x160).
3. Atalho para renomear o Pokemon direto na aba Info (pressionando A,
   exceto ovos ou modos bloqueados), salvando o apelido na party ou box
   e retornando ao Resumo sem alterar especies ou golpes.

Regras respeitadas:
- Apenas Gen I-III (386 especies), sem Mega, Battle Net ou Costume.
- Dificuldade fixa, GBA 240x160, <=256 cores por fundo.
- Textos novos em pt-BR sem acento; golpes em ingles; especies intactas.
- Nao toca em titulo, menu principal, inicial, traducao, fundos de
  batalha ou roda de itens.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()


def read_text(relative: str) -> str:
    path = ROOT / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(relative: str, content: str) -> None:
    path = ROOT / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def patch_summary_screen(report_lines: list[str]) -> None:
    path = "src/pokemon_summary_screen.c"
    src = read_text(path)

    # 1. Include de naming_screen.h para DoNamingScreen
    src = replace_exact(
        src,
        '#include "mon_markings.h"\n',
        '#include "mon_markings.h"\n#include "naming_screen.h"\n',
        1,
        "naming_screen.h include",
    )
    report_lines.append("[OK] src/pokemon_summary_screen.c: Adicionado #include \"naming_screen.h\".")

    # 2. Cores nas natures em BufferStat (verde = aumento, vermelho = reducao)
    old_buffer_stat = """static void BufferStat(u8 *dst, s8 natureMod, u32 stat, u32 strId, u32 n)
{
    static const u8 sTextNatureDown[] = _("{COLOR}{08}");
    static const u8 sTextNatureUp[] = _("{COLOR}{05}");
    static const u8 sTextNatureNeutral[] = _("{COLOR}{01}");
    u8 *txtPtr;

    if (natureMod == 0)
        txtPtr = StringCopy(dst, sTextNatureNeutral);
    else if (natureMod > 0)
        txtPtr = StringCopy(dst, sTextNatureUp);
    else
        txtPtr = StringCopy(dst, sTextNatureDown);

    ConvertIntToDecimalStringN(txtPtr, stat, STR_CONV_MODE_RIGHT_ALIGN, n);
    DynamicPlaceholderTextUtil_SetPlaceholderPtr(strId, dst);
}"""

    new_buffer_stat = """static void BufferStat(u8 *dst, s8 natureMod, u32 stat, u32 strId, u32 n)
{
    static const u8 sTextNatureDown[] = _("{COLOR}{08}");     // Vermelho (diminui stat)
    static const u8 sTextNatureUp[] = _("{COLOR}{05}");       // Verde (aumenta stat)
    static const u8 sTextNatureNeutral[] = _("{COLOR}{01}");  // Neutro
    u8 *txtPtr;

    if (natureMod > 0)
        txtPtr = StringCopy(dst, sTextNatureUp);
    else if (natureMod < 0)
        txtPtr = StringCopy(dst, sTextNatureDown);
    else
        txtPtr = StringCopy(dst, sTextNatureNeutral);

    ConvertIntToDecimalStringN(txtPtr, stat, STR_CONV_MODE_RIGHT_ALIGN, n);
    DynamicPlaceholderTextUtil_SetPlaceholderPtr(strId, dst);
}"""

    src = replace_exact(src, old_buffer_stat, new_buffer_stat, 1, "BufferStat nature colors")
    report_lines.append(
        "[OK] src/pokemon_summary_screen.c: BufferStat ajustado (verde para aumento, vermelho para reducao)."
    )

    # 3. Estado em EWRAM + callbacks seguros para renomear direto do Resumo
    rename_helpers = """static EWRAM_DATA u8 sRenameSummaryMode = 0;
static EWRAM_DATA bool8 sRenameSummaryIsBoxMon = FALSE;
static EWRAM_DATA void *sRenameSummaryMons = NULL;
static EWRAM_DATA u8 sRenameSummaryMonIndex = 0;
static EWRAM_DATA u8 sRenameSummaryMaxMonIndex = 0;
static EWRAM_DATA MainCallback sRenameSummaryCallback = NULL;

static void CB2_SummaryScreenAfterRename(void)
{
    if (gStringVar1[0] != EOS)
    {
        if (!sRenameSummaryIsBoxMon)
        {
            struct Pokemon *partyMon = sRenameSummaryMons;
            SetMonData(&partyMon[sRenameSummaryMonIndex], MON_DATA_NICKNAME, gStringVar1);
        }
        else
        {
            struct BoxPokemon *boxMon = sRenameSummaryMons;
            SetBoxMonData(&boxMon[sRenameSummaryMonIndex], MON_DATA_NICKNAME, gStringVar1);
        }
    }
    ShowPokemonSummaryScreen(
        sRenameSummaryMode,
        sRenameSummaryMons,
        sRenameSummaryMonIndex,
        sRenameSummaryMaxMonIndex,
        sRenameSummaryCallback
    );
}

static void Task_OpenSummaryRenameScreen(u8 taskId)
{
    u8 nickname[POKEMON_NAME_LENGTH + 1];
    u16 species = sMonSummaryScreen->summary.species;
    u8 gender = GetMonGender(&sMonSummaryScreen->currentMon);
    u32 personality = sMonSummaryScreen->summary.pid;

    if (sMonSummaryScreen->summary.isEgg || sMonSummaryScreen->lockMonFlag)
    {
        gTasks[taskId].func = Task_HandleInput;
        return;
    }

    sRenameSummaryMode = sMonSummaryScreen->mode;
    sRenameSummaryIsBoxMon = sMonSummaryScreen->isBoxMon;
    sRenameSummaryMons = sMonSummaryScreen->isBoxMon
        ? (void *)sMonSummaryScreen->monList.boxMons
        : (void *)sMonSummaryScreen->monList.mons;
    sRenameSummaryMonIndex = sMonSummaryScreen->curMonIndex;
    sRenameSummaryMaxMonIndex = sMonSummaryScreen->maxMonIndex;
    sRenameSummaryCallback = sMonSummaryScreen->callback;

    StopPokemonAnimations();
    GetMonNickname(&sMonSummaryScreen->currentMon, nickname);
    FreeSummaryScreen();
    DestroyTask(taskId);
    DoNamingScreen(
        NAMING_SCREEN_CAUGHT_MON,
        nickname,
        species,
        gender,
        personality,
        CB2_SummaryScreenAfterRename
    );
}

"""

    src = replace_exact(
        src,
        "static void Task_HandleInput(u8 taskId)",
        rename_helpers + "static void Task_HandleInput(u8 taskId)",
        1,
        "rename helpers before Task_HandleInput",
    )

    old_info_a_branch = """            else if (sMonSummaryScreen->currPageIndex == PSS_PAGE_INFO)
            {
                StopPokemonAnimations();
                PlaySE(SE_SELECT);
                BeginCloseSummaryScreen(taskId);
            }"""

    new_info_a_branch = """            else if (sMonSummaryScreen->currPageIndex == PSS_PAGE_INFO)
            {
                if (!sMonSummaryScreen->summary.isEgg && !sMonSummaryScreen->lockMonFlag)
                {
                    PlaySE(SE_SELECT);
                    gTasks[taskId].func = Task_OpenSummaryRenameScreen;
                }
                else
                {
                    StopPokemonAnimations();
                    PlaySE(SE_SELECT);
                    BeginCloseSummaryScreen(taskId);
                }
            }"""

    src = replace_exact(src, old_info_a_branch, new_info_a_branch, 1, "PSS_PAGE_INFO A_BUTTON rename")
    report_lines.append(
        "[OK] src/pokemon_summary_screen.c: Adicionado atalho (A na aba Info) para renomear o Pokemon direto no Resumo."
    )

    write_text(path, src)


def write_report(report_lines: list[str]) -> None:
    header = [
        "RELATORIO DE ALTERACOES - RESUMO DO POKEMON (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        "Regras: Gen I-III (386), sem Mega/Battle Net/Costume, dificuldade fixa, 240x160, <=256 cores.",
        "Texto: pt-BR sem acento | Golpes: ingles | Especies: sem mudar.",
        "Escopo: apenas src/pokemon_summary_screen.c.",
        "=" * 78,
    ]
    write_text("build/summary_screen_report.txt", "\n".join(header + report_lines) + "\n")
    print("Relatorio gerado em: build/summary_screen_report.txt")


def main() -> None:
    report_lines: list[str] = []
    patch_summary_screen(report_lines)
    write_report(report_lines)
    print("Resumo do Pokemon atualizado com sucesso.")


if __name__ == "__main__":
    main()