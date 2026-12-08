#!/usr/bin/env python3
"""
Aplica a Fatia 1 (Cartao de Treinador estilo Sword/Shield - Hoenn expandido)
em src/trainer_card.c de forma idempotente, com suporte a --dry-run real.

Correcao build #70: os blocos SwSh (textos e helpers) eram inseridos antes
de suas dependencias serem declaradas (helper antes de sTrainerCardTextColors
e dos textos; textos depois de PrintTimeOnCard), gerando "undeclared" no
compilador. Agora textos vao antes de sTrainerCardTextColors e o helper vai
antes da definicao de PrintAllOnCardFront, depois das cores e dos textos.

Correcao v1.6 (item 6 - trainer card torto): reposicionamento dos textos
SwSh, sem mudar o visual. Causa raiz: os textos eram impressos por cima de
elementos fixos do tilemap vanilla (front.bin), que o script nao levava em
conta. Coordenadas de tela = coordenada do script + 8 (janela WIN_CARD_TEXT
em tilemapLeft=1, tilemapTop=1). Elementos fixos do tilemap (tela):
banner "TRAINER CARD" y 16-31, sublinhado do nome y 60-61, rotulo "BADGES"
y 112-119, molduras das insignias y 120-135. Por isso: tag "SWSH // HOENN"
em y=18 caia sobre a borda inferior do banner; "POKEMON VISTOS" em y=95
colidia com o "BADGES" do tilemap; "POKEMON CAPTURADOS" em y=115 e a
contagem em y=113 caiam DENTRO da fileira das molduras (a contagem vermelha
"0" cobria o "5" gravado na caixa 5). Novo layout (script): tag 22,
NOME 35, TEMPO 53, INSIGNIAS 71, VISTOS 81, CAPTURADOS 92; contagens
alinhadas na mesma coluna (71/83/95). Detalhes em
correcoes-minhas-v16/findings-trainercard.md.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

MARKER_BEGIN = "/* === SWSH_HOENN_TRAINER_CARD_BEGIN === */"
MARKER_END = "/* === SWSH_HOENN_TRAINER_CARD_END === */"

SWSH_STRINGS_BLOCK = f"""{MARKER_BEGIN}
// Textos sem acento para o estilo Sword/Shield (regiao unica: Hoenn expandido)
static const u8 sSwShText_NameLabel[]   = _("NOME");
static const u8 sSwShText_TimeLabel[]   = _("TEMPO");
static const u8 sSwShText_BadgesLabel[] = _("INSIGNIAS");
static const u8 sSwShText_SeenLabel[]   = _("POKEMON VISTOS");
static const u8 sSwShText_CaughtLabel[] = _("POKEMON CAPTURADOS");
static const u8 sSwShText_Slash[]       = _("/");
static const u8 sSwShText_SwShTag[]     = _("SWSH // HOENN");
{MARKER_END}"""


def _extract_marked_block(source: str, begin: str, end: str):
    """Retorna (bloco, inicio, fim) do bloco marcado, ou (None, -1, -1)."""
    pattern = re.compile(
        re.escape(begin) + r".*?" + re.escape(end),
        flags=re.DOTALL,
    )
    m = pattern.search(source)
    if not m:
        return None, -1, -1
    return m.group(0), m.start(), m.end()


def _ensure_swsh_strings(source: str) -> tuple[str, bool]:
    # Correcao build #70: os textos sSwShText_* precisam estar definidos ANTES
    # de qualquer uso (SwSh_PrintFrontSwShStats e PrintTimeOnCard). A versao
    # antiga inseria o bloco antes de sText_HofTime (linha ~1198 no vanilla),
    # ou seja, DEPOIS de PrintTimeOnCard (~1113) e depois do helper. Agora o
    # bloco vai antes de sTrainerCardTextColors (~286), antes de tudo que usa.
    if MARKER_BEGIN in source and MARKER_END in source:
        _, b_start, b_end = _extract_marked_block(source, MARKER_BEGIN, MARKER_END)
        colors_idx = source.find("static const u8 sTrainerCardTextColors[]")
        if colors_idx >= 0 and b_start > colors_idx:
            # Bloco no lugar errado (bug da #70): remove e reinsere antes das cores.
            source = source[:b_start] + source[b_end:]
            # Remove linhas em branco duplas deixadas para tras, sem quebrar nada.
            source = source.replace("\n\n\n", "\n\n")
            anchor = "static const u8 sTrainerCardTextColors[]"
            return source.replace(anchor, SWSH_STRINGS_BLOCK + "\n\n" + anchor, 1), True
        pattern = re.compile(
            re.escape(MARKER_BEGIN) + r".*?" + re.escape(MARKER_END),
            flags=re.DOTALL,
        )
        updated, count = pattern.subn(SWSH_STRINGS_BLOCK, source, count=1)
        return updated, (count > 0 and updated != source)

    anchor = "static const u8 sTrainerCardTextColors[]"
    if anchor in source:
        return source.replace(anchor, SWSH_STRINGS_BLOCK + "\n\n" + anchor, 1), True

    anchor_alt = "static const u8 sText_HofTime[]"
    if anchor_alt in source:
        return source.replace(anchor_alt, SWSH_STRINGS_BLOCK + "\n\n" + anchor_alt, 1), True

    return source + "\n\n" + SWSH_STRINGS_BLOCK + "\n", True


def _ensure_card_type_hoenn_only(source: str) -> tuple[str, bool]:
    changed = False

    # Garante regiao unica (Hoenn expandido) na selecao de tipo do cartao
    old_get_set = """static u8 GetSetCardType(void)
{
    if (sData == NULL)
    {
        if (gGameVersion == VERSION_FIRE_RED || gGameVersion == VERSION_LEAF_GREEN)
            return CARD_TYPE_FRLG;
        else if (gGameVersion == VERSION_EMERALD)
            return CARD_TYPE_EMERALD;
        else
            return CARD_TYPE_RS;
    }
    else
    {
        if (sData->trainerCard.version == VERSION_FIRE_RED || sData->trainerCard.version == VERSION_LEAF_GREEN)
        {
            sData->isHoenn = FALSE;
            return CARD_TYPE_FRLG;
        }
        else if (sData->trainerCard.version == VERSION_EMERALD)
        {
            sData->isHoenn = TRUE;
            return CARD_TYPE_EMERALD;
        }
        else
        {
            sData->isHoenn = TRUE;
            return CARD_TYPE_RS;
        }
    }
}"""

    new_get_set = """static u8 GetSetCardType(void)
{
    // Regiao unica: Hoenn expandido (sem alternancia Kanto/FRLG)
    if (sData != NULL)
        sData->isHoenn = TRUE;
    return CARD_TYPE_EMERALD;
}"""

    if old_get_set in source:
        source = source.replace(old_get_set, new_get_set, 1)
        changed = True

    old_ver_to_type = """static u8 VersionToCardType(u8 version)
{
    if (version == VERSION_FIRE_RED || version == VERSION_LEAF_GREEN)
        return CARD_TYPE_FRLG;
    else if (version == VERSION_EMERALD)
        return CARD_TYPE_EMERALD;
    else
        return CARD_TYPE_RS;
}"""

    new_ver_to_type = """static u8 VersionToCardType(u8 version)
{
    (void)version;
    return CARD_TYPE_EMERALD;
}"""

    if old_ver_to_type in source:
        source = source.replace(old_ver_to_type, new_ver_to_type, 1)
        changed = True

    return source, changed


def _ensure_seen_and_badges_helpers(source: str) -> tuple[str, bool]:
    helper_begin = "/* === SWSH_HOENN_STATS_HELPERS_BEGIN === */"
    helper_end = "/* === SWSH_HOENN_STATS_HELPERS_END === */"

    helper_block = f"""{helper_begin}
static u16 SwSh_GetSeenMonsCount(void)
{{
    if (IsNationalPokedexEnabled())
        return GetNationalPokedexCount(FLAG_GET_SEEN);
    return GetHoennPokedexCount(FLAG_GET_SEEN);
}}

static u16 SwSh_GetCaughtMonsCount(void)
{{
    return GetCaughtMonsCount();
}}

static u8 SwSh_GetEarnedBadgesCount(void)
{{
    u8 i;
    u8 count = 0;

    if (sData == NULL)
        return 0;
    for (i = 0; i < NUM_BADGES; i++)
    {{
        if (sData->badgeCount[i])
            count++;
    }}
    return count;
}}

static void SwSh_PrintFrontSwShStats(void)
{{
    u8 numBuf[16];
    u8 badgeBuf[16];
    s32 xRight;

    // Cabecalho estilo Sword/Shield (regiao Hoenn)
    // v1.6: y=22 (era 18). O banner "TRAINER CARD" do tilemap ocupa a tela
    // y 16-31; em y=18 a tag era impressa sobre a borda inferior do banner.
    // Em y=22 a tag fica entre o banner (termina 31) e NOME (tela y 43).
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_SMALL, 16, 22, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_SwShTag);

    // NOME (v1.6: y=35, era 33 — desce 2px para abrir espaco para a tag)
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 35, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_NameLabel);
    StringCopy(numBuf, sData->trainerCard.playerName);
    ConvertInternationalString(numBuf, sData->language);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 68, 35, sTrainerCardTextColors, TEXT_SKIP_DRAW, numBuf);

    // TEMPO (mantem colon blink via PrintTimeOnCard; imprime rotulo TEMPO)
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 53, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_TimeLabel);

    // INSIGNIAS (v1.6: y=71, era 73 — sobe 2px para abrir espaco abaixo)
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 71, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_BadgesLabel);
    ConvertIntToDecimalStringN(badgeBuf, SwSh_GetEarnedBadgesCount(), STR_CONV_MODE_RIGHT_ALIGN, 2);
    xRight = GetStringRightAlignXOffset(FONT_NORMAL, badgeBuf, 136);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, xRight, 71, sTrainerCardStatColors, TEXT_SKIP_DRAW, badgeBuf);

    // POKEMON VISTOS (v1.6: rotulo y=81, era 95; contagem y=83, era 93).
    // O rotulo "BADGES" do tilemap ocupa a tela y 112-119; em y=95 o rotulo
    // VISTOS (tela y 103-111 + sombra) colidia com ele. Em y=81/83 as duas
    // linhas ficam acima do "BADGES", com folga de 1-2px.
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_SMALL, 16, 81, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_SeenLabel);
    ConvertIntToDecimalStringN(numBuf, SwSh_GetSeenMonsCount(), STR_CONV_MODE_RIGHT_ALIGN, 3);
    xRight = GetStringRightAlignXOffset(FONT_NORMAL, numBuf, 136);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, xRight, 83, sTrainerCardTextColors, TEXT_SKIP_DRAW, numBuf);

    // POKEMON CAPTURADOS (v1.6: rotulo y=92, era 115; contagem y=95, era 113).
    // As molduras das insignias do tilemap ocupam a tela y 120-135; em
    // y=115/113 o rotulo e a contagem caiam DENTRO das molduras (a contagem
    // vermelha "0" cobria o "5" gravado na caixa 5). Em y=92/95 ficam acima
    // das molduras e abaixo do "BADGES" do tilemap, com folga de 1px.
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_SMALL, 16, 92, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_CaughtLabel);
    ConvertIntToDecimalStringN(numBuf, sData->trainerCard.caughtMonsCount, STR_CONV_MODE_RIGHT_ALIGN, 3);
    xRight = GetStringRightAlignXOffset(FONT_NORMAL, numBuf, 136);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, xRight, 95, sTrainerCardStatColors, TEXT_SKIP_DRAW, numBuf);
}}
{helper_end}"""

    # Correcao build #70: o helper SwSh_PrintFrontSwShStats usa
    # sTrainerCardTextColors, sTrainerCardStatColors e sSwShText_*.
    # A versao antiga procurava "static void PrintNameOnCardFront(void)" com
    # replace(..., 1), que casa PRIMEIRO com o prototipo (linha ~130 no
    # vanilla), ANTES das cores (~286) e dos textos SwSh. Por isso o
    # compilador dizia "undeclared" na linha 165. Agora o helper vai antes
    # da DEFINICAO de PrintAllOnCardFront (~936), que e quem chama o helper
    # e fica DEPOIS das cores e dos textos. Inserir antes da definicao de
    # PrintNameOnCardFront tambem seria tarde demais para PrintAllOnCardFront.
    if helper_begin in source and helper_end in source:
        _, b_start, b_end = _extract_marked_block(source, helper_begin, helper_end)
        colors_idx = source.find("static const u8 sTrainerCardTextColors[]")
        strings_idx = source.find(MARKER_BEGIN)
        print_front_def = "static bool8 PrintAllOnCardFront(void)\n{"
        pf_idx = source.find(print_front_def)
        misplaced = (
            (colors_idx >= 0 and b_start < colors_idx)
            or (strings_idx >= 0 and b_start < strings_idx)
            or (pf_idx >= 0 and b_start > pf_idx)
        )
        if misplaced:
            # Bloco no lugar errado (bug da #70): remove e reinsere no lugar certo.
            source = source[:b_start] + source[b_end:]
            source = source.replace("\n\n\n", "\n\n")
            if print_front_def in source:
                return source.replace(print_front_def, helper_block + "\n\n" + print_front_def, 1), True
            return source + "\n\n" + helper_block + "\n", True
        pattern = re.compile(
            re.escape(helper_begin) + r".*?" + re.escape(helper_end),
            flags=re.DOTALL,
        )
        updated, count = pattern.subn(helper_block, source, count=1)
        return updated, (count > 0 and updated != source)

    target_def = "static bool8 PrintAllOnCardFront(void)\n{"
    if target_def in source:
        return source.replace(target_def, helper_block + "\n\n" + target_def, 1), True

    target_name_def = "static void PrintNameOnCardFront(void)\n{"
    if target_name_def in source:
        return source.replace(target_name_def, helper_block + "\n\n" + target_name_def, 1), True

    target = "static void PrintNameOnCardFront(void)"
    if target in source:
        # Ultima ocorrencia (definicao), nunca o prototipo do topo.
        idx = source.rfind(target)
        return source[:idx] + helper_block + "\n\n" + source[idx:], True

    return source + "\n\n" + helper_block + "\n", True
def _wire_into_print_flow(source: str) -> tuple[str, bool]:
    changed = False

    old_print_front = """static bool8 PrintAllOnCardFront(void)
{
    switch (sData->printState)
    {
    case 0:
        PrintNameOnCardFront();
        break;
    case 1:
        PrintIdOnCard();
        break;
    case 2:
        PrintMoneyOnCard();
        break;
    case 3:
        PrintPokedexOnCard();
        break;
    case 4:
        PrintTimeOnCard();
        break;
    case 5:
        PrintProfilePhraseOnCard();
        break;
    default:
        sData->printState = 0;
        return TRUE;
    }
    sData->printState++;
    return FALSE;
}"""

    new_print_front = """static bool8 PrintAllOnCardFront(void)
{
    switch (sData->printState)
    {
    case 0:
        SwSh_PrintFrontSwShStats();
        PrintIdOnCard();
        break;
    case 1:
        PrintTimeOnCard();
        break;
    default:
        sData->printState = 0;
        return TRUE;
    }
    sData->printState++;
    return FALSE;
}"""

    if old_print_front in source:
        source = source.replace(old_print_front, new_print_front, 1)
        changed = True

    # Ajusta rotulo de tempo na frente para usar sSwShText_TimeLabel sem duplicar em reexecucao
    old_time_label_line = (
        "        AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 89, "
        "sTrainerCardTextColors, TEXT_SKIP_DRAW, gText_TrainerCardTime);"
    )
    new_time_label_line = (
        "        AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 53, "
        "sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_TimeLabel);"
    )
    if old_time_label_line in source:
        source = source.replace(old_time_label_line, new_time_label_line, 1)
        changed = True

    old_time_xy = """    if (!sData->isHoenn)
    {
        x = 144;
        y = 88;
    }
    else
    {
        x = 128;
        y = 89;
    }"""

    new_time_xy = """    // Posicao alinhada ao estilo Sword/Shield (Hoenn expandido)
    x = 136;
    y = 53;"""

    if old_time_xy in source:
        source = source.replace(old_time_xy, new_time_xy, 1)
        changed = True

    return source, changed


def apply_changes(source: str) -> tuple[str, bool]:
    s1, c1 = _ensure_swsh_strings(source)
    s2, c2 = _ensure_card_type_hoenn_only(s1)
    s3, c3 = _ensure_seen_and_badges_helpers(s2)
    s4, c4 = _wire_into_print_flow(s3)
    return s4, (c1 or c2 or c3 or c4)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica Fatia 1 (Cartao de Treinador Sword/Shield - Hoenn) em trainer_card.c."
    )
    parser.add_argument(
        "--file",
        default="src/trainer_card.c",
        help="Caminho do arquivo C alvo (padrao: src/trainer_card.c)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula e exibe o diff sem alterar o arquivo no disco",
    )
    args = parser.parse_args()

    target_path = Path(args.file)
    if not target_path.exists():
        print(f"[ERRO] Arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")
    updated, changed = apply_changes(original)

    if not changed:
        print(f"[OK] Nenhuma mudanca necessaria em {target_path} (ja aplicado / idempotente).")
        return 0

    if args.dry_run:
        diff = difflib.unified_diff(
            original.splitlines(keepends=True),
            updated.splitlines(keepends=True),
            fromfile=f"a/{target_path}",
            tofile=f"b/{target_path}",
        )
        sys.stdout.writelines(diff)
        print(f"[DRY-RUN] Simulacao concluida para {target_path}; disco nao foi alterado.")
        return 0

    target_path.write_text(updated, encoding="utf-8")
    print(f"[OK] Alteracoes aplicadas com sucesso em {target_path}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())