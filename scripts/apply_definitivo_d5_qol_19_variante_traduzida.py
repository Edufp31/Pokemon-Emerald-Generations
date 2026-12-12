#!/usr/bin/env python3
r"""Fatia D5 da 1.9: QoL do video Definitivo (D20) -- lote unico do Resumo.
VARIANTE COM ANCORAS TRADUZIDAS (pt-BR) -- para a arvore composta 19b.
Identica ao script original apply_definitivo_d5_qol_19.py
(SHA e3fb78f8be751af85104563157785e7ea209b5c96144f45de6594df80420885b)
em 17 das 19 edicoes (ancoras byte-identicas na 19b, conferidas 1 a 1);
muda SOMENTE as 2 ancoras traduzidas:
  E10 (src/strings.c): ancora "C0NTEST MOVES" -> "GOLPES DE CONCURSO"
    (linha traduzida da 19b) e as 4 strings novas das abas ja saem em
    pt-BR -- INFO / ATRIBUTOS / GOLPES / CONCURSO -- exatamente o
    TAB_PTBR que o proprio script original media (140 px em FONT_SMALL,
    limite 152 px; medido de novo com charmap/fonts da 19b).
  E12 (src/data/text/abilities.h): ancora "Stops freeze, resists
    water." -> o bloco traduzido da 19b ("Evita congelamento, resiste
    a\nagua.", 1a linha 155 px > 144 px) e o texto novo e "Nao congela,
    resiste agua." = 136 px, sugestao medida em
    VERIFICACAO-D5-INDEPENDENTE-2.md SS3.1 (a sugestao anterior, "Nao
    congela, resiste a agua.", mede 145 px e NAO serve); mantem os dois
    fatos (nao congela + resiste a agua), como o original em ingles.
Medidas re-meditas com o medidor do proprio script sobre a 19b antes
de escrever a variante (ver relatorio da composicao 19b).

Atualizacao base 1.7.4+1.8 (2026-12-11, state-aware, fail-high):
  E13 (PrintMonInfo): a estrela shiny do Resumo da 1.7.4
    (EDU_SHINY_STAR_SUMMARY_174) inseriu 4 linhas no bloco (comentario
    + LoadPalette da paleta dourada). A ancora aceita o bloco COM e
    SEM essas linhas (exatamente um dos dois) e a substituicao
    preserva as linhas da estrela quando presentes.
  E12 (Magma Armor): a base 1.8 acentuou "agua." -> "água."; a
    ancora aceita as duas formas e o texto novo sai acentuado:
    "Não congela, resiste água." (136 px, mesma largura da forma sem
    acento -- medido com charmap/fonts da base).

Decisoes (1.9/DECISOES-D12-D22.md, D20 -- fonte; 1.9/inventario-
definitivo-docs.md, itens B2/B4/B5 do video):
- XP ao capturar: NAO ENTRA. Nao implementado (o pin nao tem XP ao
  capturar e a decisao e nao criar).
- IVs E-S no Resumo: ENTRA, escala fixa E=0-5, D=6-10, C=11-15,
  B=16-20, A=21-25, S=26-31.
- Repel com re-uso imediato: ENTRA -- JA EXISTE no pin (e na 1.7.2,
  ja traduzido). Nao se reimplementa: o script so verifica o
  mecanismo e falha se ele sumir (fail-high sobre a premissa).
- Resumo com abas + descricao de habilidade: ENTRA, no MESMO lote
  dos IVs (um unico lote de Resumo, nao tres frentes).

Medicao previa na arvore (pin Modern Emerald ff218fc, medido em
grafica-18/scratch-definitivo-d5/tree/, nao na 1.7.2):
1. O Resumo do pin JA tem modo IV/EV: tecla A na pagina de status
   cicla STATS -> IVS -> EVS (ChangeSummaryState troca o rotulo no
   tilemap para IVS_STATS_BLOCK; BufferIvOrEvStats(mode) imprime os
   numeros crus 0-31). O D5 troca o numero pela NOTA-LETRA no modo
   IV (BufferIvGrade); o numero exato deixa de aparecer no modo IV
   (decisao de desenho: a letra e o recurso decidido; ver
   VERIFICACAO-D5.md § "Decisoes de desenho" para a alternativa
   descartada -- "S (31)" nao cabe na coluna da direita, janela de
   3 tiles = 24 px, sem redesenhar o tilemap da pagina).
2. O Resumo do pin JA tem descricao de habilidade na pagina INFO
   (PrintMonAbilityDescription, janela 18x4 tiles, nome em y=1 e
   descricao em y=17). O D5 nao recria isso; so corrige o UNICO
   caso que nao cabe em 1 linha na janela de 144 px: Magma Armor,
   "Stops freeze, resists water." (148 px, 2a linha cortada) vira
   "No freeze, resists Water." (130 px, mesmos dois fatos -- o motor
   divide o dano de Agua por 8 e impede congelamento,
   src/pokemon.c:3279 e src/battle_util.c:2898).
   Na 1.7.2, 18 descricoes em pt-BR passam de 144 px (ver
   VERIFICACAO-D5.md §7, lista) -- sao strings da camada de
   traducao, fora do pin; ficam para o lote de traducao encurtar.
3. O Resumo do pin JA tem indicador de pagina: os pontos de
   paginacao (DrawPagination, BG3, (11,0), 8x2) + o titulo da pagina
   atual (janela 11x2 em (0,0)). O D5 troca os dois por ABAS: uma
   faixa persistente no topo com os 4 nomes curtos (INFO / SKILLS /
   MOVES / CONTEST), pagina atual em vermelho ({COLOR}{05}, mesmo
   vermelho do "nature up"), inativa em neutro ({COLOR}{01}),
   fora do intervalo [minPageIndex, maxPageIndex] em azul
   ({COLOR}{08}) -- ovo (so INFO, isEgg forca min=max=0) e
   SELECT_MOVE (so as 2 de golpes). PrintSummaryTabs tambem e
   chamada em PrintMonInfo (init caso 11 e troca de mon): o isEgg
   so e conhecido la, e o mon exibido pode mudar de ovo para
   nao-ovo (ou o inverso) sem trocar de pagina.
   As 4 janelas de titulo por pagina viram mortas (templates mantidos
   para nao renumerar os indices das janelas; nunca recebem
   PutWindowTilemap). Os pontos de paginacao saem (a faixa ocupa
   x=0..19; os pontos ficavam em x=11..18 no BG3, por tras dela).
4. Repel: UpdateRepelCounter (src/wild_encounter.c) dispara
   EventScript_RepelWoreOff (data/scripts/repel.inc) quando o
   contador zera: se houver outro repelente igual na bolsa
   (VAR_REPEL_LAST_USED, gravado em Task_UseRepel, src/item_use.c),
   pergunta "Use another?$" (MSGBOX_YESNO) e usa na hora
   (removeitem + VAR_REPEL_STEP_COUNT = efeito do item); senao,
   so avisa que o efeito acabou. Na 1.7.2 o texto ja esta em pt-BR
   ("O efeito do REPEL acabou...\nUsar outro?$").

O que este script faz (tudo em src/pokemon_summary_screen.c, salvo
indicacao):
1.  Abas: nova janela PSS_LABEL_WINDOW_TABS (20, BG0 (0,0) 20x2,
    paleta 6, baseBlock 679 -- primeiro livre: a pagina de golpes
    usa ate 678); DrawPagination vira DrawSummaryTabs (mesmos 3
    call sites: init caso 8 + fim dos 2 scrolls) e imprime a faixa
    em FONT_SMALL (a faixa em pt-BR tem 140 px; em FONT_NORMAL
    teria 171 px e nao caberia nos 160 px da janela); os 4 titulos
    por pagina deixam de ser impressos e de receber PutWindowTilemap;
    a faixa recebe PutWindowTilemap em PutPageWindowTilemaps.
2.  IVs E-S: BufferIvGrade (espelho do BufferStat, com a letra no
    lugar do numero, alinhada a direita na mesma largura) + o
    `case 1` de BufferIvOrEvStats passa a usa-la (o `case 2`, de EV,
    nao muda).
3.  Strings novas (src/strings.c + include/strings.h, em ingles no
    pin -- a traducao para pt-BR fica para a composicao):
    gText_SummaryTabInfo/Skills/Moves/Contest.
4.  Descricao da Magma Armor encurtada (src/data/text/abilities.h).
5.  Repel e descricao de habilidade: so verificacao (pre-condicao
    fail-high). Nenhum byte escrito por eles.

Memoria (medido no log do gate; C1: IWRAM ~1332 B livres, EWRAM
~9,6 KB): a fatia nao cria nenhum buffer novo -- reusa gStringVar4
(0x3E8) para a faixa e gStringVar1-3 para as notas; a janela nova
usa 40 tiles de VRAM (char block 1 do BG0, livre) e nenhuma RAM.
WINDOWS_MAX e 32; a tela passa de 21+5=26 para 22+5=27 janelas.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- Cada arquivo existe, UTF-8, LF (sem CRLF).
- Cada ancora ocorre exatamente o numero esperado de vezes
  (fail-high); qualquer estado diferente da arvore medida aborta
  sem escrever nada.
- Estado pendente: marcadores ausentes + todos os textos antigos
  presentes + strings novas ausentes + Repel e descricao de
  habilidade presentes (pre-condicoes).
- Estado aplicado: marcadores presentes + textos novos presentes +
  textos antigos ausentes.
- Qualquer estado misto aborta (conflito) sem escrever.
- Medidas de largura (charmap.txt + src/fonts.c, mesmo metodo da
  C1): faixa em FONT_SMALL <= 152 px; descricao nova da Magma
  Armor em FONT_NORMAL <= 144 px. Fora disso, aborta.

Uso: apply_definitivo_d5_qol_19.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o plano e as medidas, sai 0 sem modificar nada.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, fatia D5 (Definitivo). Nao gera BPS, nao
    sobe nada.
"""

import argparse
import hashlib
import os
import re
import sys

MARKER = "EDU_DEFINITIVO_D5_19"

SUMMARY_REL = "src/pokemon_summary_screen.c"
STRINGS_REL = "src/strings.c"
STRINGS_H_REL = "include/strings.h"
ABILITIES_REL = "src/data/text/abilities.h"
REPEL_INC_REL = "data/scripts/repel.inc"
WILD_ENC_REL = "src/wild_encounter.c"
ITEM_USE_REL = "src/item_use.c"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"

# --- strings novas (pin, em ingles; pt-BR na composicao) ---
TAB_INFO = "INFO"
TAB_SKILLS = "ATRIBUTOS"
TAB_MOVES = "GOLPES"
TAB_CONTEST = "CONCURSO"
# Nomes em pt-BR (composicao) para medir o pior caso: "INFO ATRIBUTOS
# GOLPES CONCURSO" = 140 px em FONT_SMALL (limite 152 px).
TAB_PTBR = "INFO ATRIBUTOS GOLPES CONCURSO"
TAB_BUDGET_PX = 152  # janela de 20 tiles = 160 px, x=2, margem 6 px
MAGMA_NEW = "Não congela, resiste água."  # 136 px (acento nao muda a largura)
ABILITY_WINDOW_PX = 144  # janela de 18 tiles

# --- corpo novo: DrawSummaryTabs + PrintSummaryTabs (substitui
# DrawPagination por inteiro) ---
NEW_TABS_FUNCS = r"""static void DrawSummaryTabs(void)
{
    PrintSummaryTabs();
}

static void PrintSummaryTabs(void)
{
    static const u8 *const sSummaryTabNames[PSS_PAGE_COUNT] =
    {
        gText_SummaryTabInfo,
        gText_SummaryTabSkills,
        gText_SummaryTabMoves,
        gText_SummaryTabContest,
    };
    u8 *dst;
    u8 i;
    u8 minPage;
    u8 maxPage;

    /* O ovo so mostra a pagina INFO (ChangePage bloqueia a troca);
       minPageIndex/maxPageIndex nao refletem isso, entao o intervalo
       e forcado aqui. isEgg so e conhecido a partir do init caso 11
       (PrintMonInfo) -- por isso PrintSummaryTabs tambem e chamada la. */
    if (sMonSummaryScreen->summary.isEgg)
    {
        minPage = 0;
        maxPage = 0;
    }
    else
    {
        minPage = sMonSummaryScreen->minPageIndex;
        maxPage = sMonSummaryScreen->maxPageIndex;
    }
    FillWindowPixelBuffer(PSS_LABEL_WINDOW_TABS, PIXEL_FILL(0));
    dst = gStringVar4;
    for (i = 0; i < PSS_PAGE_COUNT; i++)
    {
        u8 color;

        if (i < minPage || i > maxPage)
            color = 8;
        else if (i == sMonSummaryScreen->currPageIndex)
            color = 5;
        else
            color = 1;
        dst = WriteColorChangeControlCode(dst, 0, color);
        dst = StringAppend(dst, sSummaryTabNames[i]);
        if (i + 1 < PSS_PAGE_COUNT)
        {
            *dst++ = CHAR_SPACE;
            *dst = EOS;
        }
    }
    AddTextPrinterParameterized4(PSS_LABEL_WINDOW_TABS, FONT_SMALL, 2, 2, 0, 0, sTextColors[1], 0, gStringVar4);
}
"""

# --- corpo novo: BufferIvGrade (logo apos BufferStat) ---
NEW_IV_GRADE_FUNC = r"""
/* %s: nota-letra do IV (E=0-5, D=6-10, C=11-15, B=16-20, A=21-25,
   S=26-31). Mesmo formato do BufferStat (cor neutra + valor alinhado
   a direita na mesma largura), mas com a letra no lugar do numero --
   o modo IV ja existe (tecla A na pagina de status). */
static void BufferIvGrade(u8 *dst, u8 iv, u32 strId, u32 n)
{
    static const u8 sTextNatureNeutral[] = _("{COLOR}{01}");
    static const u8 sIvGradeLetters[] = _("EDCBAS");
    u8 *txtPtr;
    u8 grade;
    u32 i;

    if (iv > 31)
        iv = 31;
    grade = (iv == 0) ? 0 : (iv - 1) / 5;
    if (grade > 5)
        grade = 5;
    txtPtr = StringCopy(dst, sTextNatureNeutral);
    for (i = 1; i < n; i++)
        *txtPtr++ = CHAR_SPACE;
    *txtPtr++ = sIvGradeLetters[grade];
    *txtPtr = EOS;
    DynamicPlaceholderTextUtil_SetPlaceholderPtr(strId, dst);
}
""" % MARKER

# --- corpo antigo de DrawPagination (ancora exata do pin) ---
OLD_PAGINATION_FUNC = r"""static void DrawPagination(void) // Updates the pagination dots at the top of the summary screen
{
    u16 *tilemap = Alloc(8 * PSS_PAGE_COUNT);
    u8 i;

    for (i = 0; i < PSS_PAGE_COUNT; i++)
    {
        u8 j = i * 2;

        if (i < sMonSummaryScreen->minPageIndex)
        {
            tilemap[j + 0] = 0x40;
            tilemap[j + 1] = 0x40;
            tilemap[j + 2 * PSS_PAGE_COUNT] = 0x50;
            tilemap[j + 2 * PSS_PAGE_COUNT + 1] = 0x50;
        }
        else if (i > sMonSummaryScreen->maxPageIndex)
        {
            tilemap[j + 0] = 0x4A;
            tilemap[j + 1] = 0x4A;
            tilemap[j + 2 * PSS_PAGE_COUNT] = 0x5A;
            tilemap[j + 2 * PSS_PAGE_COUNT + 1] = 0x5A;
        }
        else if (i < sMonSummaryScreen->currPageIndex)
        {
            tilemap[j + 0] = 0x46;
            tilemap[j + 1] = 0x47;
            tilemap[j + 2 * PSS_PAGE_COUNT] = 0x56;
            tilemap[j + 2 * PSS_PAGE_COUNT + 1] = 0x57;
        }
        else if (i == sMonSummaryScreen->currPageIndex)
        {
            if (i != sMonSummaryScreen->maxPageIndex)
            {
                tilemap[j + 0] = 0x41;
                tilemap[j + 1] = 0x42;
                tilemap[j + 2 * PSS_PAGE_COUNT] = 0x51;
                tilemap[j + 2 * PSS_PAGE_COUNT + 1] = 0x52;
            }
            else
            {
                tilemap[j + 0] = 0x4B;
                tilemap[j + 1] = 0x4C;
                tilemap[j + 2 * PSS_PAGE_COUNT] = 0x5B;
                tilemap[j + 2 * PSS_PAGE_COUNT + 1] = 0x5C;
            }
        }
        else if (i != sMonSummaryScreen->maxPageIndex)
        {
            tilemap[j + 0] = 0x43;
            tilemap[j + 1] = 0x44;
            tilemap[j + 2 * PSS_PAGE_COUNT] = 0x53;
            tilemap[j + 2 * PSS_PAGE_COUNT + 1] = 0x54;
        }
        else
        {
            tilemap[j + 0] = 0x48;
            tilemap[j + 1] = 0x49;
            tilemap[j + 2 * PSS_PAGE_COUNT] = 0x58;
            tilemap[j + 2 * PSS_PAGE_COUNT + 1] = 0x59;
        }
    }
    CopyToBgTilemapBufferRect_ChangePalette(3, tilemap, 11, 0, PSS_PAGE_COUNT * 2, 2, 16);
    ScheduleBgCopyTilemapToVram(3);
    Free(tilemap);
}"""

# --- E13: PrintMonInfo, com/sem as linhas da estrela shiny da 1.7.4
# (EDU_SHINY_STAR_SUMMARY_174: comentario + LoadPalette dourada).
# State-aware: exatamente UMA variante antiga presente; a nova e a da
# mesma variante, preservando as linhas da estrela. ---
_PRINT_MON_INFO_HEAD = (
    "static void PrintMonInfo(void)\n"
    "{\n"
    "    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_DEX_NUMBER, PIXEL_FILL(0));\n"
    "    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, PIXEL_FILL(0));\n"
    "    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_SPECIES, PIXEL_FILL(0));\n"
)
_PRINT_MON_INFO_STAR = (
    "    // EDU_SHINY_STAR_SUMMARY_174: dourado da estrela shiny no indice 15\n"
    "    // da paleta 6 (o unico livre -- ver o comentario do tile). Carregado\n"
    "    // aqui, em toda troca de mon, como a Party faz em LoadPartyBoxPalette.\n"
    "    LoadPalette(&sEduSummaryShinyStarGold, BG_PLTT_ID(6) + 15, PLTT_SIZEOF(1));\n"
)
_PRINT_MON_INFO_BODY = (
    "    if (!sMonSummaryScreen->summary.isEgg)\n"
    "        PrintNotEggInfo();\n"
    "    else\n"
    "        PrintEggInfo();\n"
)
_PRINT_MON_INFO_TABS = (
    "    /* %s: redesenha as abas -- o ovo (isEgg) so e conhecido\n"
    "       aqui (init caso 11 / troca de mon), e as abas dependem\n"
    "       dele (ovo = so INFO). */\n"
    "    PrintSummaryTabs();\n" % MARKER
)
_PRINT_MON_INFO_TAIL = "    ScheduleBgCopyTilemapToVram(0);\n}\n"
PRINT_MON_INFO_OLD_STAR = (_PRINT_MON_INFO_HEAD + _PRINT_MON_INFO_STAR
                           + _PRINT_MON_INFO_BODY + _PRINT_MON_INFO_TAIL)
PRINT_MON_INFO_OLD_BASE = (_PRINT_MON_INFO_HEAD + _PRINT_MON_INFO_BODY
                           + _PRINT_MON_INFO_TAIL)
PRINT_MON_INFO_NEW_STAR = (_PRINT_MON_INFO_HEAD + _PRINT_MON_INFO_STAR
                           + _PRINT_MON_INFO_BODY + _PRINT_MON_INFO_TABS
                           + _PRINT_MON_INFO_TAIL)
PRINT_MON_INFO_NEW_BASE = (_PRINT_MON_INFO_HEAD + _PRINT_MON_INFO_BODY
                           + _PRINT_MON_INFO_TABS + _PRINT_MON_INFO_TAIL)

# --- edicoes: (arquivo, [(antigo, novo, ocorrencias), ...]) ---
# antigo/novo podem ser tuplas de variantes alternativas (state-aware:
# exatamente uma variante antiga presente; aplica-se a nova da mesma
# posicao). novo str unico vale para todas as variantes antigas.
EDITS = {
    SUMMARY_REL: [
        # E1: indice da janela de abas + fim da lista.
        ("// Above/below the pokemon's portrait (left)\n"
         "#define PSS_LABEL_WINDOW_PORTRAIT_DEX_NUMBER 17\n"
         "#define PSS_LABEL_WINDOW_PORTRAIT_NICKNAME 18 // The upper name\n"
         "#define PSS_LABEL_WINDOW_PORTRAIT_SPECIES 19 // The lower name\n"
         "#define PSS_LABEL_WINDOW_END 20\n",
         "// Above/below the pokemon's portrait (left)\n"
         "#define PSS_LABEL_WINDOW_PORTRAIT_DEX_NUMBER 17\n"
         "#define PSS_LABEL_WINDOW_PORTRAIT_NICKNAME 18 // The upper name\n"
         "#define PSS_LABEL_WINDOW_PORTRAIT_SPECIES 19 // The lower name\n"
         "/* %s: faixa de abas no topo (20), visivel em todas as paginas. */\n"
         "#define PSS_LABEL_WINDOW_TABS 20\n"
         "#define PSS_LABEL_WINDOW_END 21\n" % MARKER, 1),
        # E2: template da janela de abas (baseBlock 679 = primeiro livre;
        # a pagina de golpes usa ate 678).
        ("    [PSS_LABEL_WINDOW_PORTRAIT_SPECIES] = {\n"
         "        .bg = 0,\n"
         "        .tilemapLeft = 1,\n"
         "        .tilemapTop = 14,\n"
         "        .width = 9,\n"
         "        .height = 4,\n"
         "        .paletteNum = 6,\n"
         "        .baseBlock = 413,\n"
         "    },\n"
         "    [PSS_LABEL_WINDOW_END] = DUMMY_WIN_TEMPLATE\n",
         "    [PSS_LABEL_WINDOW_PORTRAIT_SPECIES] = {\n"
         "        .bg = 0,\n"
         "        .tilemapLeft = 1,\n"
         "        .tilemapTop = 14,\n"
         "        .width = 9,\n"
         "        .height = 4,\n"
         "        .paletteNum = 6,\n"
         "        .baseBlock = 413,\n"
         "    },\n"
         "    /* %s: abas -- 20x2 em (0,0), 40 tiles (679..718). */\n"
         "    [PSS_LABEL_WINDOW_TABS] = {\n"
         "        .bg = 0,\n"
         "        .tilemapLeft = 0,\n"
         "        .tilemapTop = 0,\n"
         "        .width = 20,\n"
         "        .height = 2,\n"
         "        .paletteNum = 6,\n"
         "        .baseBlock = 679,\n"
         "    },\n"
         "    [PSS_LABEL_WINDOW_END] = DUMMY_WIN_TEMPLATE\n" % MARKER, 1),
        # E3a: declaracao adiantada (renome).
        ("static void DrawPagination(void);\n",
         "static void DrawSummaryTabs(void);\n"
         "static void PrintSummaryTabs(void);\n", 1),
        # E3b: declaracao adiantada do BufferIvGrade.
        ("static void BufferStat(u8 *dst, s8 natureMod, u32 stat, u32 strId, u32 n);\n",
         "static void BufferStat(u8 *dst, s8 natureMod, u32 stat, u32 strId, u32 n);\n"
         "static void BufferIvGrade(u8 *dst, u8 iv, u32 strId, u32 n);\n", 1),
        # E4: os 4 titulos por pagina deixam de ser impressos (as abas
        # mostram as 4 paginas de uma vez).
        ("    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_INFO_TITLE, gText_PkmnInfo, 2, 1, 0, 1);\n"
         "    PrintTextOnWindow(PSS_LABEL_WINDOW_POKEMON_SKILLS_TITLE, gText_PkmnSkills, 2, 1, 0, 1);\n"
         "    PrintTextOnWindow(PSS_LABEL_WINDOW_BATTLE_MOVES_TITLE, gText_BattleMoves, 2, 1, 0, 1);\n"
         "    PrintTextOnWindow(PSS_LABEL_WINDOW_CONTEST_MOVES_TITLE, gText_ContestMoves, 2, 1, 0, 1);\n",
         "    /* %s: titulos por pagina removidos -- as abas\n"
         "       (PrintSummaryTabs) mostram as 4 paginas de uma vez. */\n" % MARKER, 1),
        # E5a: PutPageWindowTilemaps -- limpezas dos titulos viram o
        # Put da faixa (visivel em todas as paginas).
        ("    ClearWindowTilemap(PSS_LABEL_WINDOW_POKEMON_INFO_TITLE);\n"
         "    ClearWindowTilemap(PSS_LABEL_WINDOW_POKEMON_SKILLS_TITLE);\n"
         "    ClearWindowTilemap(PSS_LABEL_WINDOW_BATTLE_MOVES_TITLE);\n"
         "    ClearWindowTilemap(PSS_LABEL_WINDOW_CONTEST_MOVES_TITLE);\n",
         "    /* %s: abas no topo, visiveis em todas as paginas. */\n"
         "    PutWindowTilemap(PSS_LABEL_WINDOW_TABS);\n" % MARKER, 1),
        # E5b-e: os 4 Puts dos titulos saem (um por pagina).
        ("        PutWindowTilemap(PSS_LABEL_WINDOW_POKEMON_INFO_TITLE);\n",
         "", 1),
        ("        PutWindowTilemap(PSS_LABEL_WINDOW_POKEMON_SKILLS_TITLE);\n",
         "", 1),
        ("        PutWindowTilemap(PSS_LABEL_WINDOW_BATTLE_MOVES_TITLE);\n",
         "", 1),
        ("        PutWindowTilemap(PSS_LABEL_WINDOW_CONTEST_MOVES_TITLE);\n",
         "", 1),
        # E6a: init, caso 8 -- renome do call site.
        ("        DrawPagination();\n"
         "        gMain.state++;\n",
         "        DrawSummaryTabs();\n"
         "        gMain.state++;\n", 1),
        # E6b: fim dos 2 scrolls -- renome dos call sites (2x).
        ("    DrawPagination();\n"
         "    PutPageWindowTilemaps(sMonSummaryScreen->currPageIndex);\n",
         "    DrawSummaryTabs();\n"
         "    PutPageWindowTilemaps(sMonSummaryScreen->currPageIndex);\n", 2),
        # E7: DrawPagination vira DrawSummaryTabs + PrintSummaryTabs.
        (OLD_PAGINATION_FUNC,
         ("/* %s: os pontos de paginacao sairam -- a faixa de abas mostra\n"
          "   as 4 paginas com o nome (atual em vermelho, inativa em neutro,\n"
          "   fora do intervalo em azul). Mesmo 3 call sites de antes. */\n"
          + NEW_TABS_FUNCS) % MARKER, 1),
        # E8: modo IV passa a mostrar a nota-letra (o modo EV nao muda).
        ("    case 1:\n"
         "    case 2:\n"
         "        BufferStat(gStringVar1, 0, hp, 0, 7);\n"
         "        BufferStat(gStringVar2, 0, atk, 1, 7);\n"
         "        BufferStat(gStringVar3, 0, def, 2, 7);\n"
         "        DynamicPlaceholderTextUtil_ExpandPlaceholders(gStringVar4, sStatsLeftColumnLayoutIVEV);\n"
         "        PrintLeftColumnStats();\n"
         "\n"
         "        BufferStat(gStringVar1, 0, spA, 0, 3);\n"
         "        BufferStat(gStringVar2, 0, spD, 1, 3);\n"
         "        BufferStat(gStringVar3, 0, spe, 2, 3);\n"
         "        DynamicPlaceholderTextUtil_ExpandPlaceholders(gStringVar4, sStatsRightColumnLayout);\n"
         "        PrintRightColumnStats();\n"
         "        break;\n",
         "    case 1:\n"
         "        BufferIvGrade(gStringVar1, hp, 0, 7);\n"
         "        BufferIvGrade(gStringVar2, atk, 1, 7);\n"
         "        BufferIvGrade(gStringVar3, def, 2, 7);\n"
         "        DynamicPlaceholderTextUtil_ExpandPlaceholders(gStringVar4, sStatsLeftColumnLayoutIVEV);\n"
         "        PrintLeftColumnStats();\n"
         "\n"
         "        BufferIvGrade(gStringVar1, spA, 0, 3);\n"
         "        BufferIvGrade(gStringVar2, spD, 1, 3);\n"
         "        BufferIvGrade(gStringVar3, spe, 2, 3);\n"
         "        DynamicPlaceholderTextUtil_ExpandPlaceholders(gStringVar4, sStatsRightColumnLayout);\n"
         "        PrintRightColumnStats();\n"
         "        break;\n"
         "    case 2:\n"
         "        BufferStat(gStringVar1, 0, hp, 0, 7);\n"
         "        BufferStat(gStringVar2, 0, atk, 1, 7);\n"
         "        BufferStat(gStringVar3, 0, def, 2, 7);\n"
         "        DynamicPlaceholderTextUtil_ExpandPlaceholders(gStringVar4, sStatsLeftColumnLayoutIVEV);\n"
         "        PrintLeftColumnStats();\n"
         "\n"
         "        BufferStat(gStringVar1, 0, spA, 0, 3);\n"
         "        BufferStat(gStringVar2, 0, spD, 1, 3);\n"
         "        BufferStat(gStringVar3, 0, spe, 2, 3);\n"
         "        DynamicPlaceholderTextUtil_ExpandPlaceholders(gStringVar4, sStatsRightColumnLayout);\n"
         "        PrintRightColumnStats();\n"
         "        break;\n", 1),
        # E9: BufferIvGrade logo apos BufferStat. (BufferStat e a
        # ultima funcao do arquivo e o arquivo termina sem newline
        # apos o `}` final -- a ancora termina em `}`, sem `\n`.)
        ("    ConvertIntToDecimalStringN(txtPtr, stat, STR_CONV_MODE_RIGHT_ALIGN, n);\n"
         "    DynamicPlaceholderTextUtil_SetPlaceholderPtr(strId, dst);\n"
         "}",
         "    ConvertIntToDecimalStringN(txtPtr, stat, STR_CONV_MODE_RIGHT_ALIGN, n);\n"
         "    DynamicPlaceholderTextUtil_SetPlaceholderPtr(strId, dst);\n"
         "}\n"
         + NEW_IV_GRADE_FUNC, 1),
        # E13: redesenhar as abas quando o mon exibido muda (init caso
        # 11 e troca de mon) -- o ovo (isEgg) so e conhecido aqui.
        # Variantes: com as linhas da estrela shiny da 1.7.4
        # (EDU_SHINY_STAR_SUMMARY_174, preservadas) ou sem (pre-1.7.4).
        ((PRINT_MON_INFO_OLD_STAR, PRINT_MON_INFO_OLD_BASE),
         (PRINT_MON_INFO_NEW_STAR, PRINT_MON_INFO_NEW_BASE), 1),
    ],
    STRINGS_REL: [
        # E10: strings novas das abas (ingles no pin).
        ("const u8 gText_ContestMoves[] = _(\"GOLPES DE CONCURSO\");\n",
         "const u8 gText_ContestMoves[] = _(\"GOLPES DE CONCURSO\");\n"
         "/* %s: nomes curtos das abas do Resumo. */\n"
         "const u8 gText_SummaryTabInfo[] = _(\"%s\");\n"
         "const u8 gText_SummaryTabSkills[] = _(\"%s\");\n"
         "const u8 gText_SummaryTabMoves[] = _(\"%s\");\n"
         "const u8 gText_SummaryTabContest[] = _(\"%s\");\n"
         % (MARKER, TAB_INFO, TAB_SKILLS, TAB_MOVES, TAB_CONTEST), 1),
    ],
    STRINGS_H_REL: [
        # E11: externs das strings novas.
        ("extern const u8 gText_ContestMoves[];\n",
         "extern const u8 gText_ContestMoves[];\n"
         "extern const u8 gText_SummaryTabInfo[];\n"
         "extern const u8 gText_SummaryTabSkills[];\n"
         "extern const u8 gText_SummaryTabMoves[];\n"
         "extern const u8 gText_SummaryTabContest[];\n", 1),
    ],
    ABILITIES_REL: [
        # E12: Magma Armor -- unica descricao que nao cabia em 1 linha
        # na janela de 144 px (148 px; a 2a linha era cortada).
        (("static const u8 sMagmaArmorDescription[] = _(\n"
          "    \"Evita congelamento, resiste a\\n\"\n"
          "    \"água.\");\n",
          "static const u8 sMagmaArmorDescription[] = _(\n"
          "    \"Evita congelamento, resiste a\\n\"\n"
          "    \"agua.\");\n"),
         "/* %s: 1 linha (136 px; a anterior tinha 155 px na 1a linha\n"
         "   e a 2a linha era cortada na janela de 144 px da descricao). */\n"
         "static const u8 sMagmaArmorDescription[] = _(\"%s\");\n"
         % (MARKER, MAGMA_NEW), 1),
    ],
}

# --- pre-condicoes de leitura (nao escrevem nada; se faltarem, a
# premissa do D20 esta falsa na arvore e o script aborta) ---
PRECONDITIONS = [
    # Repel com re-uso imediato ja existe no pin.
    (REPEL_INC_REL, "msgbox Text_RepelWoreOff_UseAnother, MSGBOX_YESNO"),
    (REPEL_INC_REL, "checkitem VAR_REPEL_LAST_USED, 1"),
    (REPEL_INC_REL, "removeitem VAR_REPEL_LAST_USED, 1"),
    (WILD_ENC_REL, "ScriptContext_SetupScript(EventScript_RepelWoreOff);"),
    (ITEM_USE_REL, "VarSet(VAR_REPEL_LAST_USED, gSpecialVar_ItemId);"),
    # Descricao de habilidade ja existe no Resumo do pin.
    (SUMMARY_REL, "PrintMonAbilityDescription();"),
    (SUMMARY_REL, "gAbilityDescriptionPointers[ability], 0, 17, 0, 0);"),
]

# Textos antigos que devem sumir no estado aplicado.
OLD_MARKERS = [
    (SUMMARY_REL, "DrawPagination();"),
    (SUMMARY_REL, "static void DrawPagination(void);"),
    (SUMMARY_REL, "PSS_LABEL_WINDOW_POKEMON_INFO_TITLE, gText_PkmnInfo"),
    (SUMMARY_REL, "case 1:\n    case 2:\n        BufferStat(gStringVar1, 0, hp, 0, 7);"),
    (ABILITIES_REL, "Evita congelamento, resiste a"),
]

# Textos novos que devem existir no estado aplicado.
NEW_MARKERS = [
    (SUMMARY_REL, "DrawSummaryTabs();"),
    (SUMMARY_REL, "static void DrawSummaryTabs(void);"),
    (SUMMARY_REL, "static void PrintSummaryTabs(void);"),
    (SUMMARY_REL, "#define PSS_LABEL_WINDOW_TABS 20"),
    (SUMMARY_REL, "#define PSS_LABEL_WINDOW_END 21"),
    (SUMMARY_REL, "static void BufferIvGrade(u8 *dst, u8 iv, u32 strId, u32 n);"),
    (SUMMARY_REL, "BufferIvGrade(gStringVar1, hp, 0, 7);"),
    (SUMMARY_REL, "PutWindowTilemap(PSS_LABEL_WINDOW_TABS);"),
    (STRINGS_REL, "gText_SummaryTabContest[]"),
    (STRINGS_H_REL, "gText_SummaryTabContest[];"),
    (ABILITIES_REL, MAGMA_NEW),
]


def fail(msg):
    print("FAIL: " + msg)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def read_text(repo, rel):
    path = os.path.join(repo, rel)
    if not os.path.isfile(path):
        fail("arquivo ausente: " + rel)
    try:
        return read_bytes(path).decode("utf-8")
    except UnicodeDecodeError:
        fail("arquivo nao e UTF-8: " + rel)


def check_crlf(repo, rel):
    data = read_bytes(os.path.join(repo, rel))
    if b"\r\n" in data:
        fail("arquivo com CRLF (esperava LF): " + rel)


def load_widths(repo):
    """Medidor de largura (charmap.txt + src/fonts.c), metodo da C1.
    Devolve (width_normal, width_small) que ignoram os codigos
    {COLOR}{n} (o jogo tambem ignora na medida)."""
    try:
        charmap_text = read_bytes(os.path.join(repo, CHARMAP_REL)).decode("utf-8")
    except OSError:
        fail("charmap.txt nao existe na arvore")
    charmap = {}
    for line in charmap_text.splitlines():
        m = re.match(r"^'(.)'\s*=\s*([0-9A-Fa-f]+)\s*$", line.strip())
        if m:
            charmap[m.group(1)] = int(m.group(2), 16)
    charmap["'"] = 0xB4  # charmap: '\'' = B4
    charmap["\u2019"] = 0xB4
    try:
        fonts_text = read_bytes(os.path.join(repo, FONTS_REL)).decode("utf-8")
    except OSError:
        fail("src/fonts.c nao existe na arvore")

    def table(regex, name):
        m = regex.search(fonts_text)
        if not m:
            fail("%s nao encontrada em src/fonts.c" % name)
        widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
        if len(widths) < 256:
            fail("tabela %s com %d entradas (esperava >= 256)" % (name, len(widths)))
        return widths

    normal = table(re.compile(r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\}", re.S),
                   "gFontNormalLatinGlyphWidths")
    small = table(re.compile(r"gFontSmallLatinGlyphWidths\[\] = \{([^}]*)\}", re.S),
                  "gFontSmallLatinGlyphWidths")

    def width(widths, s):
        total = 0
        i = 0
        while i < len(s):
            if s.startswith("{COLOR}{", i):
                j = s.find("}", i + 8)
                if j == -1:
                    fail("codigo {COLOR} mal formado em %r" % s)
                i = j + 1
                continue
            ch = s[i]
            if ch not in charmap:
                fail("caractere %r sem entrada no charmap.txt" % ch)
            code = charmap[ch]
            if code >= len(widths):
                fail("codigo %#x fora da tabela de larguras" % code)
            total += widths[code]
            i += 1
        return total

    return (lambda s: width(normal, s)), (lambda s: width(small, s))


def measure(repo):
    """Medidas de largura que decidem se a fatia cabe. Retorna dict."""
    width_normal, width_small = load_widths(repo)
    tab_en = " ".join([TAB_INFO, TAB_SKILLS, TAB_MOVES, TAB_CONTEST])
    res = {
        "tab_en_small": width_small(tab_en),
        "tab_en_normal": width_normal(tab_en),
        "tab_ptbr_small": width_small(TAB_PTBR),
        "tab_ptbr_normal": width_normal(TAB_PTBR),
        "magma_new": width_normal(MAGMA_NEW),
        "magma_old": width_normal("Evita congelamento, resiste a"),
    }
    if res["tab_en_small"] > TAB_BUDGET_PX:
        fail("faixa (pt-BR) em FONT_SMALL com %d px (limite %d)" % (res["tab_en_small"], TAB_BUDGET_PX))
    if res["tab_ptbr_small"] > TAB_BUDGET_PX:
        fail("faixa pt-BR em FONT_SMALL com %d px (limite %d)" % (res["tab_ptbr_small"], TAB_BUDGET_PX))
    if res["magma_new"] > ABILITY_WINDOW_PX:
        fail("descricao nova da Magma Armor com %d px (limite %d)" % (res["magma_new"], ABILITY_WINDOW_PX))
    return res


def check_preconditions(repo):
    for rel, anchor in PRECONDITIONS:
        text = read_text(repo, rel)
        if anchor not in text:
            fail("pre-condicao ausente em %s: %r" % (rel, anchor))


def edit_variants(old, new):
    """Normaliza uma edicao em [(antigo, novo), ...]: tupla = variantes
    alternativas (state-aware); str unico de `new` vale p/ todas."""
    olds = old if isinstance(old, tuple) else (old,)
    news = new if isinstance(new, tuple) else (new,) * len(olds)
    if len(olds) != len(news):
        fail("edicao mal formada: %d variantes antigas, %d novas"
             % (len(olds), len(news)))
    return list(zip(olds, news))


def state(repo):
    """Devolve (status, detalhe): 'pending', 'applied' ou 'partial'.
    Pendente: marcador ausente + cada `old` ocorre exatamente o numero
    esperado + nenhum `new` presente. Aplicado: marcador presente +
    nenhum `old` presente + cada `new` presente. O resto e parcial."""
    for rel in list(EDITS.keys()) + [CHARMAP_REL, FONTS_REL]:
        path = os.path.join(repo, rel)
        if not os.path.isfile(path):
            return ("partial", "arquivo ausente: " + rel)
        check_crlf(repo, rel)
    check_preconditions(repo)
    texts = {}
    for rel in EDITS:
        texts[rel] = read_text(repo, rel)
    marker = sum(texts[rel].count(MARKER) for rel in texts)
    old_exact = []   # (rel, trecho, achado, esperado) -- p/ pendente
    old_left = []    # (rel, trecho) -- `old` alem do que o `new` contem
    new_missing = []
    new_present = 0
    for rel, edits in EDITS.items():
        for old, new, count in edits:
            pairs = edit_variants(old, new)
            found_olds = [texts[rel].count(o) for o, _n in pairs]
            # Pendente: exatamente UMA variante antiga, `count` vezes.
            if sorted(found_olds) != [0] * (len(pairs) - 1) + [count]:
                old_exact.append((rel, pairs[0][0][:48], found_olds, count))
            news = sorted(set(n for _o, n in pairs))
            if news == [""]:
                if any(found_olds):
                    old_left.append((rel, pairs[0][0][:48]))
            else:
                if all(texts[rel].count(n) == 0 for n in news):
                    new_missing.append((rel, news[0][:48]))
                else:
                    new_present += 1
                # O `old` pode ser prefixo do `new` (E3b, E9, E10): nesse
                # caso ele continua presente, mas so dentro do `new`.
                # Por variante: no estado aplicado, cada `old` so pode
                # ocorrer dentro do `new` da MESMA variante (E13 com
                # estrela nao aceita o bloco sem estrela, e vice-versa).
                for (o, n), found_old in zip(pairs, found_olds):
                    if found_old != texts[rel].count(n) * n.count(o):
                        old_left.append((rel, o[:48]))
                # Edicao com variantes: no aplicado, exatamente UMA
                # variante nova, `count` vezes (nem as duas, nem dobrada).
                if len(pairs) > 1 and sorted(
                        texts[rel].count(n) for n in news) != \
                        [0] * (len(news) - 1) + [count]:
                    # So bloqueia o "aplicado"; no pendente todas sao 0
                    # e quem decide e o new_present/old_exact acima.
                    if any(texts[rel].count(n) for n in news):
                        old_left.append((rel, "variante nova duplicada: "
                                         + news[0][:32]))
    new_markers_missing = [(rel, s[:48]) for rel, s in NEW_MARKERS
                           if s not in texts.get(rel, "")]
    old_markers_left = [(rel, s[:48]) for rel, s in OLD_MARKERS
                        if s in texts.get(rel, "")]
    if (marker == 0 and not old_exact and new_present == 0
            and len(new_markers_missing) == len(NEW_MARKERS)):
        return ("pending", "pendente, %d edicoes por aplicar"
                % sum(len(v) for v in EDITS.values()))
    if (marker > 0 and not old_left and not new_missing
            and not new_markers_missing and not old_markers_left):
        return ("applied", "aplicado, marcador=%d" % marker)
    detail = ("marcador=%d old_fora_do_esperado=%s old_restantes=%s "
              "new_faltando=%s marcadores_novos_faltando=%s "
              "marcadores_antigos_restantes=%s"
              % (marker, old_exact[:3], old_left[:3], new_missing[:3],
                 new_markers_missing[:3], old_markers_left[:3]))
    return ("partial", detail)


def apply_edits(repo):
    for rel, edits in EDITS.items():
        path = os.path.join(repo, rel)
        text = read_text(repo, rel)
        new_text = text
        for old, new, count in edits:
            pairs = edit_variants(old, new)
            present = [(o, n) for o, n in pairs
                       if new_text.count(o) == count]
            total = sum(new_text.count(o) for o, _n in pairs)
            if len(present) != 1 or total != count:
                fail("ancora em %s: variantes ocorrem %s vez(es), esperava "
                     "exatamente uma com %d: %r"
                     % (rel, [new_text.count(o) for o, _n in pairs], count,
                        pairs[0][0][:64]))
            new_text = new_text.replace(present[0][0], present[0][1])
        if new_text != text:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(new_text)


def sha256_file(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Fatia D5 da 1.9 (QoL Definitivo).")
    ap.add_argument("--repo", required=True, help="caminho da arvore")
    ap.add_argument("--check", action="store_true", help="exit 0 se aplicado, 1 se pendente")
    ap.add_argument("--dry-run", action="store_true", help="imprime o plano, nao escreve")
    args = ap.parse_args()
    repo = args.repo

    if not os.path.isdir(repo):
        fail("repo nao existe: " + repo)

    st, detail = state(repo)
    measures = measure(repo)

    if args.check:
        if st == "applied":
            print("SKIP: ja aplicado (%s)" % detail)
            return 0
        fail("estado %s: %s" % (st, detail))

    if args.dry_run:
        print("DRY-RUN D5 (nada escrito) -- estado: %s (%s)" % (st, detail))
        print("Medidas: faixa pt-BR FONT_SMALL %d px / pt-BR FONT_SMALL %d px "
              "(limite %d); Magma Armor nova %d px (antiga %d px, limite %d)"
              % (measures["tab_en_small"], measures["tab_ptbr_small"],
                 TAB_BUDGET_PX, measures["magma_new"], measures["magma_old"],
                 ABILITY_WINDOW_PX))
        print("Plano: %d arquivos, %d edicoes"
              % (len(EDITS), sum(len(v) for v in EDITS.values())))
        for rel, edits in EDITS.items():
            print("  %s: %d edicao(oes)" % (rel, len(edits)))
        print("Pre-condicoes (so leitura): Repel com re-uso OK; descricao "
              "de habilidade OK; XP ao capturar nao entra (nada a fazer).")
        return 0

    if st == "applied":
        print("SKIP: ja aplicado (%s)" % detail)
        return 0
    if st != "pending":
        fail("estado parcial: %s (nada escrito)" % detail)

    apply_edits(repo)
    st2, detail2 = state(repo)
    if st2 != "applied":
        fail("pos-aplicacao em estado %s: %s" % (st2, detail2))
    print("OK: D5 aplicada (%s)" % detail2)
    print("Medidas: faixa pt-BR FONT_SMALL %d px / pt-BR FONT_SMALL %d px; "
          "Magma Armor nova %d px"
          % (measures["tab_en_small"], measures["tab_ptbr_small"],
             measures["magma_new"]))
    for rel in EDITS:
        print("  %s sha256 %s" % (rel, sha256_file(os.path.join(repo, rel))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
