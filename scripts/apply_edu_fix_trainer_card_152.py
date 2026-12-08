#!/usr/bin/env python3
"""
Aplica a correcao 1.5.2 do Cartao de Treinador em src/trainer_card.c, de
forma idempotente, com suporte a --dry-run real.

Duas mudancas, aprovadas pelo Eduardo apos o teste da 1.5.1 no mGBA
(captura 2026-12-08 18:32 BRT):

1. Tira os numeros 1-8 das caixas vazias de insignia. Os digitos sao
   gravados no tilemap vanilla (graphics/trainer_card/front.bin): cada
   caixa tem 2x2 tiles e o digito fica no tile inferior direito (linha 16,
   colunas 5/8/11/14/17/20/23/26; tiles 22-25/38-41 — confirmado
   decodificando o front.bin e renderizando o tiles.png). O tile superior
   direito da mesma caixa (linha 15) e o mesmo canto de moldura sem o
   digito: copiar com v-flip (bit 0x0800 do entry do tilemap) apaga o
   numero sem tocar no resto do card. A copia e feita em memoria, logo
   apos o LZ77UnCompWram do front em LoadCardGfx (case 2), entao vale
   para toda abertura do card (frente e verso, que redesenha a frente).
   Guardas: so para o cartao Hoenn sem link — o front de link
   (front_link.bin) nao tem caixas (linhas 15-16 sao so tile 4; copiar
   com flip mudaria a paleta do fundo) e o FRLG tem outro layout.
   Os tiles 22-25/38-41 nao sao usados em nenhum outro lugar do tilemap.

2. Remove a linha "SWSH // HOENN" (tag do estilo Sword/Shield). A string
   e impressa por SwSh_PrintFrontSwShStats (fatia 1) e nao carrega nenhuma
   informacao util: nao e contagem, nome ou estado — e so um rotulo
   decorativo de estilo ("SWSH" = Sword/Shield, jargao de dev que vaza
   para o card do jogador; em fonte pequena o "W" se le como "A", por
   isso o Eduardo le "SASH // HOENN"). A identidade do card ja esta no
   banner "TRAINER CARD" do tilemap e a regiao e Hoenn por decisao de
   projeto (regiao unica). NOME sobe 2px (35 -> 33) para fechar o vao:
   tinta tela y 41-50, 10px abaixo do banner (termina 31) e 10px acima
   do sublinhado (60-61). Detalhes em findings-trainercard-152.md.

Ordem na cadeia: este script roda DEPOIS de apply_edu_trainer_card_slice1.py
(passo 31). A parte 1 funciona tambem sobre o pristine (o case 2 e codigo
vanilla); a parte 2 so existe se a fatia 1 ja foi aplicada — sem ela, a
parte 2 e pulada sem erro.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

# --- Parte 1: apaga os numeros das caixas (LoadCardGfx, case 2) -----------
# Ancora: o bloco else do front de link + break do case 2 (vanilla, unico
# no arquivo — gHoennTrainerCardFrontLink_Tilemap so ocorre 1x).
CASE2_ANCHOR = """        else
        {
            if (sData->cardType != CARD_TYPE_FRLG)
                LZ77UnCompWram(gHoennTrainerCardFrontLink_Tilemap, sData->frontTilemap);
            else
                LZ77UnCompWram(gKantoTrainerCardFrontLink_Tilemap, sData->frontTilemap);
        }
        break;"""

BADGE_STRIP_BLOCK = """        else
        {
            if (sData->cardType != CARD_TYPE_FRLG)
                LZ77UnCompWram(gHoennTrainerCardFrontLink_Tilemap, sData->frontTilemap);
            else
                LZ77UnCompWram(gKantoTrainerCardFrontLink_Tilemap, sData->frontTilemap);
        }
        // 1.5.2: apaga os numeros 1-8 das caixas de insignia. O tilemap
        // vanilla (front.bin) desenha o digito no tile inferior direito de
        // cada caixa (linha 16, colunas 5/8/11/14/17/20/23/26; tiles
        // 22-25/38-41). O tile superior direito da mesma caixa (linha 15)
        // e o mesmo canto sem o digito: copiar com v-flip (bit 0x0800)
        // apaga o numero. So para o cartao Hoenn sem link (o front de link
        // nao tem caixas e o FRLG tem outro layout).
        if (!sData->isLink && sData->cardType != CARD_TYPE_FRLG)
        {
            sData->frontTilemap[16 * 30 + 5]  = sData->frontTilemap[15 * 30 + 5]  | 0x0800;
            sData->frontTilemap[16 * 30 + 8]  = sData->frontTilemap[15 * 30 + 8]  | 0x0800;
            sData->frontTilemap[16 * 30 + 11] = sData->frontTilemap[15 * 30 + 11] | 0x0800;
            sData->frontTilemap[16 * 30 + 14] = sData->frontTilemap[15 * 30 + 14] | 0x0800;
            sData->frontTilemap[16 * 30 + 17] = sData->frontTilemap[15 * 30 + 17] | 0x0800;
            sData->frontTilemap[16 * 30 + 20] = sData->frontTilemap[15 * 30 + 20] | 0x0800;
            sData->frontTilemap[16 * 30 + 23] = sData->frontTilemap[15 * 30 + 23] | 0x0800;
            sData->frontTilemap[16 * 30 + 26] = sData->frontTilemap[15 * 30 + 26] | 0x0800;
        }
        break;"""

BADGE_STRIP_MARKER = "frontTilemap[16 * 30 + 5]"

# --- Parte 2: remove a tag "SWSH // HOENN" (fatia 1) -----------------------
TAG_STRING_LINE = 'static const u8 sSwShText_SwShTag[]     = _("SWSH // HOENN");\n'

TAG_PRINT_BLOCK = """    // Cabecalho estilo Sword/Shield (regiao Hoenn)
    // v1.6: y=22 (era 18). O banner "TRAINER CARD" do tilemap ocupa a tela
    // y 16-31; em y=18 a tag era impressa sobre a borda inferior do banner.
    // Em y=22 a tag fica entre o banner (termina 31) e NOME (tela y 43).
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_SMALL, 16, 22, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_SwShTag);

"""

NOME_OLD = """    // NOME (v1.6: y=35, era 33 — desce 2px para abrir espaco para a tag)
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 35, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_NameLabel);
    StringCopy(numBuf, sData->trainerCard.playerName);
    ConvertInternationalString(numBuf, sData->language);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 68, 35, sTrainerCardTextColors, TEXT_SKIP_DRAW, numBuf);"""

NOME_NEW = """    // NOME (1.5.2: y=33 — a tag "SWSH // HOENN" foi removida; NOME sobe
    // 2px para fechar o vao. Tinta tela y 41-50: 10px abaixo do banner
    // (31), 10px acima do sublinhado (60-61).)
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 16, 33, sTrainerCardTextColors, TEXT_SKIP_DRAW, sSwShText_NameLabel);
    StringCopy(numBuf, sData->trainerCard.playerName);
    ConvertInternationalString(numBuf, sData->language);
    AddTextPrinterParameterized3(WIN_CARD_TEXT, FONT_NORMAL, 68, 33, sTrainerCardTextColors, TEXT_SKIP_DRAW, numBuf);"""


def _strip_badge_numbers(source: str) -> tuple[str, bool, str]:
    """Parte 1: insere o apagamento dos numeros no case 2 de LoadCardGfx."""
    if BADGE_STRIP_MARKER in source:
        return source, False, "numeros: ja aplicado (marcador presente)"
    count = source.count(CASE2_ANCHOR)
    if count != 1:
        raise SystemExit(
            f"[ERRO] Ancora do case 2 (front de link) com {count} ocorrencias; "
            "esperava exatamente 1. Arquivo inesperado — abortando sem alterar."
        )
    return source.replace(CASE2_ANCHOR, BADGE_STRIP_BLOCK, 1), True, "numeros: aplicado"


def _remove_tag(source: str) -> tuple[str, bool, str]:
    """Parte 2: remove a tag SWSH // HOENN (string + impressao) e sobe NOME."""
    changed = False
    notes = []

    if TAG_STRING_LINE in source:
        source = source.replace(TAG_STRING_LINE, "", 1)
        changed = True
        notes.append("string da tag removida")
    else:
        notes.append("string da tag ausente (fatia 1 nao aplicada?)")

    if TAG_PRINT_BLOCK in source:
        source = source.replace(TAG_PRINT_BLOCK, "", 1)
        changed = True
        notes.append("impressao da tag removida")
    elif "sSwShText_SwShTag" in source:
        raise SystemExit(
            "[ERRO] sSwShText_SwShTag ainda referenciado mas o bloco de "
            "impressao nao casa com o esperado. Arquivo inesperado — "
            "abortando sem alterar."
        )
    else:
        notes.append("impressao da tag ausente")

    if NOME_NEW in source:
        notes.append("NOME ja em y=33")
    elif NOME_OLD in source:
        source = source.replace(NOME_OLD, NOME_NEW, 1)
        changed = True
        notes.append("NOME 35 -> 33")
    elif "sSwShText_NameLabel" in source:
        raise SystemExit(
            "[ERRO] Bloco NOME nao casa com o esperado (nem y=35 nem y=33). "
            "Arquivo inesperado — abortando sem alterar."
        )
    else:
        notes.append("bloco NOME ausente (fatia 1 nao aplicada?)")

    # Seguranca: nenhuma referencia a tag pode sobrar (senao o build quebra
    # por simbolo inexistente, ou a string fica sem uso).
    if "sSwShText_SwShTag" in source:
        raise SystemExit(
            "[ERRO] sSwShText_SwShTag ainda presente apos a remocao. "
            "Abortando sem alterar."
        )
    return source, changed, "tag: " + "; ".join(notes)


def apply_changes(source: str) -> tuple[str, bool, list[str]]:
    notes: list[str] = []
    s1, c1, n1 = _strip_badge_numbers(source)
    notes.append(n1)
    s2, c2, n2 = _remove_tag(s1)
    notes.append(n2)
    return s2, (c1 or c2), notes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica a correcao 1.5.2 do Cartao de Treinador (numeros das caixas + tag SWSH // HOENN)."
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
    updated, changed, notes = apply_changes(original)
    for note in notes:
        print(f"  - {note}")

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
