#!/usr/bin/env python3
"""Estrela shiny dourada no Sumario (1.7.4, D-173-018).

Decisao do Eduardo (2026-12-10 22:38 BRT): a estrela dourada do shiny
tambem no Sumario e na Dex, alem da Party e da Box. Este script faz a
metade do Sumario. A metade da Dex NAO cabe num script cirurgico: ver
VERIFICACAO-ESTRELA-SUMMARY-DEX-174.md, secao 4 -- nao ha dado de shiny
por especie no save (struct Pokedex so tem owned[]/seen[]) e o sprite
da Dex nasce com personalidade 0 (nunca shiny). Fazer a Dex exigiria
mudar o formato do save + gancho na captura; e trabalho novo grande,
nao um fix, e precisa de decisao do Eduardo. Nao inventado aqui.

Como a Party desenha a estrela hoje (referencia, v165):
  * src/party_menu.c: tile sEduPartyShinyStarTile (24 px, glifo de 8 px)
    com o dourado no indice 13 da paleta da janela, carregado em
    LoadPartyBoxPalette; blit com BlitBitmapToWindow depois do apelido
    (x = 40 + largura do nome, FONT_SMALL, nome de no maximo 50 px).
  * A batalha (battle_interface.c, v165/173/174) mescla a mesma estrela
    (indice 9 = (255, 230, 0)) no tile da placa.
  * O Box (PC, src/pokemon_storage_system.c) NAO desenha estrela nenhuma
    hoje: 0 ocorrencias de "shiny" no arquivo. A premissa "Party e Box
    desenham a estrela" esta errada para o Box -- la o shiny so aparece
    pela paleta shiny do icone. Se o Eduardo quiser estrela no Box
    tambem, e um terceiro trabalho, fora deste item.

O Sumario (src/pokemon_summary_screen.c) ate aqui:
  * Ja sabe que o mon e shiny: PrintNotEggInfo usa IsMonShiny(mon) para
    pintar o numero da Dex (cor 7) e trocar a paleta do fundo do retrato
    (SetMonPicBackgroundPalette(TRUE) -> paleta 5). Nao ha estrela.
  * O apelido e impresso em PrintNotEggInfo, na janela
    PSS_LABEL_WINDOW_PORTRAIT_NICKNAME: bg 0, tilemap (1,12), 9x2 tiles
    (72x16 px), paletteNum 6, FONT_NORMAL, em (0,1), cor 1.

Onde a estrela vai (so src/pokemon_summary_screen.c, 3 edicoes):
  * Depois do apelido, na mesma janela: x = largura do apelido em
    FONT_NORMAL (GetStringWidth, como a Party faz), y = 1, 8x8 px, com
    BlitBitmapToWindow -- as duas funcoes ja sao usadas neste arquivo.
  * O dourado vai no indice 15 da paleta 6 (BG), carregado em
    PrintMonInfo a cada troca de mon (LoadPalette, como a Party faz em
    LoadPartyBoxPalette). O indice 15 e o UNICO livre da paleta 6 --
    auditoria completa no preflight e na verificacao:
      - As cores de texto do Sumario (sTextColors, 13 linhas) usadas sao
        as de colorId 0, 1, 3, 4, 5, 6, 7 e 9-12 (o 9-12 vem de ppState
        = GetCurrentPpToMaxPpState(...) + 9, que devolve 0..3); juntas
        usam os indices 0-14. A linha 8 ({13, 15, 14}) nunca e usada
        (colorId 8 nao aparece em nenhuma chamada) e a linha 2 ({0, 5, 6})
        tambem nao -- mas 5 e 6 SAO usados pela linha 11 (ppState 11, PP
        baixo), entao nao servem. So o 15 esta livre.
      - Os tilemaps das paginas (page_*.bin) nunca usam a paleta 6
        (so 0, 1, 2, 3, 4); a paleta 6 e so das janelas.
      - O indice 15 hoje e (0, 0, 0), igual ao indice 1; nada o usa.
  * Geometria medida (nao estimada): FONT_NORMAL tem maxLetterWidth 6 e
    letterSpacing 0 (gflib/text.c); o charset de apelido (A-Z, a-z, 0-9,
    espaco e pontuacao) tem no maximo 6 px por glifo, entao um apelido de
    10 caracteres tem no maximo 60 px (o nome de especie mais largo,
    WIGGLYTUFF/WEEPINBELL/VICTREEBEL/TYPHLOSION/TENTACRUEL, tambem mede
    60 px). A estrela termina em no maximo 60 + 8 = 68 px <= 72 px da
    janela. Nunca corta, nunca invade a janela vizinha.
  * Ovo nao ganha estrela (como na Party): o blit vive em
    PrintNotEggInfo, nao em PrintEggInfo; o shiny do ovo fica escondido.
  * Limpeza: PrintMonInfo da FillWindowPixelBuffer na janela do apelido
    antes de imprimir, entao trocar para um mon nao-shiny apaga a
    estrela; o impressor de texto copia a janela para a VRAM depois do
    blit (gflib/text.c copia a janela ao fim da impressao), entao a
    estrela vai junto sem CopyWindowToVram extra.

Base exigida (fail-high): o arquivo tem que estar no estado medido
acima (ancoras exatas, tabela sTextColors exata, janela do apelido
9x2/paleta 6, FONT_NORMAL 6 px/0 spacing, larguras de glifo conferidas).
Recusa: qualquer divergencia, estrela ja aplicada (marcador), ou ovo
com estrela. Idempotente. Nada de arte nova, nada de save, nada na Dex.
"""

import argparse
import re
import sys
from pathlib import Path

MARKER = "EDU_SHINY_STAR_SUMMARY_174"
GOLD_RGB = (255, 230, 0)
GOLD_INDEX = 15  # unico indice livre da paleta 6 do Sumario (ver docstring)
SUMMARY_FILE = "src/pokemon_summary_screen.c"
FONTS_FILE = "src/fonts.c"
TEXT_FILE = "gflib/text.c"
BATTLE_MSG_FILE = "src/battle_message.c"

# Glifo da estrela: o mesmo desenho de 8 px e 24 px dourados da Party
# (sEduPartyShinyStarTile) e da batalha (sEduShinyStarTile), gerado aqui
# a partir das linhas, sem transcricao manual de bytes. 'F' = dourado
# (indice 15 da paleta 6); '.' = transparente.
STAR_ROWS = [
    "........",
    "...FF...",
    "...FF...",
    "..FFFF..",
    "FFFFFFFF",
    "..FFFF..",
    "...FF...",
    "...FF...",
]


def glyph_tile_bytes(rows, gold_nibble):
    """Glifo de 8 linhas em bytes 4bpp do GBA (byte = (px_dir << 4) | px_esq)."""
    out = bytearray()
    for row in rows:
        px = [gold_nibble if ch == "F" else 0 for ch in row]
        for x in range(0, 8, 2):
            out.append((px[x + 1] << 4) | px[x])
    return bytes(out)


STAR_BYTES = glyph_tile_bytes(STAR_ROWS, GOLD_INDEX)


def c_u8s(data: bytes) -> str:
    lines = []
    for i in range(0, len(data), 4):
        lines.append("    " + ", ".join(f"0x{b:02X}" for b in data[i:i + 4]) + ",")
    return "\n".join(lines)


def fail(msg):
    raise SystemExit(f"FAIL: {msg}")


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        fail(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int,
                  label: str) -> str:
    found = content.count(old)
    if found != expected:
        fail(f"Patch safety check failed for {label}: expected {expected} "
             f"occurrence(s), found {found}")
    return content.replace(old, new)


# --- Blocos de codigo novos -------------------------------------------------

NEW_DATA = """// EDU_SHINY_STAR_SUMMARY_174: estrela dourada do shiny no Sumario
// (decisao do Eduardo 2026-12-10: estrela tambem no Sumario e na Dex,
// alem da Party e da batalha). Mesmo glifo de 8 px e 24 px dourados da
// Party (sEduPartyShinyStarTile) e da batalha (sEduShinyStarTile), so
// muda o indice da paleta: aqui o dourado vai no indice 15 da paleta 6
// (BG), o unico indice livre dela -- as cores de texto do Sumario usam
// os indices 0-14 (ver preflight do script). A estrela e desenhada com
// BlitBitmapToWindow depois do apelido, em PrintNotEggInfo.
static const u8 sEduSummaryShinyStarTile[32] =
{
__STAR__
};

static const u16 sEduSummaryShinyStarGold = RGB(31, 28, 0); // (255, 230, 0), o mesmo dourado da Party e da batalha

""".replace("__STAR__", c_u8s(STAR_BYTES))

FUNC_ANCHOR = "static void PrintMonInfo(void)\n{\n"

PRINT_MON_INFO_ANCHOR = """    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_DEX_NUMBER, PIXEL_FILL(0));
    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, PIXEL_FILL(0));
    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_SPECIES, PIXEL_FILL(0));
"""

NEW_PRINT_MON_INFO = """    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_DEX_NUMBER, PIXEL_FILL(0));
    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, PIXEL_FILL(0));
    FillWindowPixelBuffer(PSS_LABEL_WINDOW_PORTRAIT_SPECIES, PIXEL_FILL(0));
    // EDU_SHINY_STAR_SUMMARY_174: dourado da estrela shiny no indice 15
    // da paleta 6 (o unico livre -- ver o comentario do tile). Carregado
    // aqui, em toda troca de mon, como a Party faz em LoadPartyBoxPalette.
    LoadPalette(&sEduSummaryShinyStarGold, BG_PLTT_ID(6) + 15, PLTT_SIZEOF(1));
"""

NICKNAME_PRINT_ANCHOR = """    GetMonNickname(mon, gStringVar1);
    PrintTextOnWindow(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, gStringVar1, 0, 1, 0, 1);
"""

NEW_NICKNAME_PRINT = """    GetMonNickname(mon, gStringVar1);
    PrintTextOnWindow(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, gStringVar1, 0, 1, 0, 1);
    // EDU_SHINY_STAR_SUMMARY_174: estrela dourada depois do apelido, so
    // no layout do Sumario. O apelido tem no maximo 60 px em FONT_NORMAL
    // (10 caracteres x 6 px), entao a estrela (8 px) termina em no maximo
    // 68 px, dentro da janela de 72 px. Ovo nao ganha estrela (este bloco
    // vive em PrintNotEggInfo, nao em PrintEggInfo); trocar para um mon
    // nao-shiny limpa a estrela porque PrintMonInfo zera a janela antes.
    if (IsMonShiny(mon))
    {
        s32 nameWidth = GetStringWidth(FONT_NORMAL, gStringVar1, 0);

        BlitBitmapToWindow(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, sEduSummaryShinyStarTile, (u16)nameWidth, 1, 8, 8);
    }
"""

# Tabela de cores de texto exata do arquivo (13 linhas). Se ela mudar, a
# auditoria do indice livre nao vale mais e o script falha em vez de
# carregar o dourado por cima de uma cor usada.
EXPECTED_TEXT_COLORS = """static const u8 sTextColors[][3] =
{
    {0, 1, 2},
    {0, 3, 4},
    {0, 5, 6},
    {0, 7, 8},
    {0, 9, 10},
    {0, 11, 12},
    {0, 13, 14},
    {0, 7, 8},
    {13, 15, 14},
    {0, 1, 2},
    {0, 3, 4},
    {0, 5, 6},
    {0, 7, 8}
};
"""

NICKNAME_TEMPLATE = """    [PSS_LABEL_WINDOW_PORTRAIT_NICKNAME] = {
        .bg = 0,
        .tilemapLeft = 1,
        .tilemapTop = 12,
        .width = 9,
        .height = 2,
        .paletteNum = 6,
        .baseBlock = 395,
    },
"""


def parse_print_text_color_ids(content: str):
    """Todos os colorIds passados a PrintTextOnWindow no arquivo (chamadas
    literais + a variavel ppState). A definicao da funcao nao conta."""
    ids = []
    i = 0
    while True:
        j = content.find("PrintTextOnWindow(", i)
        if j < 0:
            break
        depth = 1
        k = j + len("PrintTextOnWindow(")
        while depth > 0:
            ch = content[k]
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            k += 1
        args = content[j + len("PrintTextOnWindow("):k - 1]
        # ultimo argumento de nivel superior
        parts, d, cur = [], 0, ""
        for ch in args:
            if ch == "(":
                d += 1
            elif ch == ")":
                d -= 1
            if ch == "," and d == 0:
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        parts.append(cur)
        last = parts[-1].strip()
        if last == "u8 colorId":
            pass  # definicao da funcao
        else:
            ids.append(last)
        i = k
    return ids


def preflight(root: Path, content: str) -> None:
    if content.count(FUNC_ANCHOR) != 1:
        fail(f"Ancora PrintMonInfo: esperado 1x, achado "
             f"{content.count(FUNC_ANCHOR)}x.")
    if content.count("static void PrintNotEggInfo(void)\n{\n") != 1:
        fail("PrintNotEggInfo nao encontrada 1x: a base nao e a esperada.")
    if content.count("static void PrintEggInfo(void)\n{\n") != 1:
        fail("PrintEggInfo nao encontrada 1x: a base nao e a esperada.")
    if content.count("static void PrintGenderSymbol(struct Pokemon *mon, u16 species)\n{") != 1:
        fail("PrintGenderSymbol nao encontrada 1x: a base nao e a esperada.")
    if content.count(PRINT_MON_INFO_ANCHOR) != 1:
        fail(f"Ancora PrintMonInfo (FillWindowPixelBuffer x3): esperado 1x, "
             f"achado {content.count(PRINT_MON_INFO_ANCHOR)}x.")
    if content.count(NICKNAME_PRINT_ANCHOR) != 1:
        fail(f"Ancora do apelido (GetMonNickname + PrintTextOnWindow): "
             f"esperado 1x, achado {content.count(NICKNAME_PRINT_ANCHOR)}x.")
    if content.count(NICKNAME_TEMPLATE) != 1:
        fail("Template da janela do apelido nao e o esperado (9x2, "
             "paleta 6, baseBlock 395). Revisar a geometria antes de aplicar.")
    if content.count(EXPECTED_TEXT_COLORS) != 1:
        fail("Tabela sTextColors mudou: a auditoria do indice livre da "
             "paleta 6 nao vale mais. Revisar antes de aplicar.")
    # Auditoria do indice livre: colorIds usados -> indices usados.
    # Literais: 0, 1, 3, 4, 5, 6, 7, 12. Variavel: ppState, que so pode ser
    # 9, 10, 11 ou 12 (GetCurrentPpToMaxPpState devolve 0..3, + 9).
    ids = parse_print_text_color_ids(content)
    literals = set()
    saw_ppstate = False
    for last in ids:
        if last == "ppState":
            saw_ppstate = True
        elif re.fullmatch(r"\d+", last):
            literals.add(int(last))
        else:
            fail(f"PrintTextOnWindow com colorId inesperado ({last!r}): a "
                 f"auditoria do indice livre nao cobre este caso.")
    if literals != {0, 1, 3, 4, 5, 6, 7, 12}:
        fail(f"colorIds literais {sorted(literals)}, esperados "
             f"[0, 1, 3, 4, 5, 6, 7, 12]: a auditoria do indice livre nao "
             f"vale mais.")
    if not saw_ppstate:
        fail("Chamada com ppState nao encontrada: a auditoria do indice "
             "livre nao vale mais.")
    if "ppState = GetCurrentPpToMaxPpState(summary->pp[moveIndex], pp) + 9;" not in content:
        fail("Atribuicao de ppState mudou: ppState pode nao estar em 9..12.")
    if "ppState = 12;" not in content:
        fail("Atribuicao ppState = 12 ausente: ppState pode nao estar em 9..12.")
    rows = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (0, 7, 8), (0, 9, 10),
            (0, 11, 12), (0, 13, 14), (0, 7, 8), (13, 15, 14), (0, 1, 2),
            (0, 3, 4), (0, 5, 6), (0, 7, 8)]
    used = set()
    for cid in sorted(literals | ({9, 10, 11, 12} if saw_ppstate else set())):
        used.update(rows[cid])
    if used != set(range(15)):
        fail(f"Indices da paleta 6 usados pelo texto: {sorted(used)}, "
             f"esperado 0..14. O indice 15 nao e o unico livre.")
    # O shiny ja e conhecido aqui (o Sumario pinta o numero da Dex e o
    # fundo do retrato quando o mon e shiny); sem isso nao haveria onde
    # pendurar a estrela.
    if content.count("if (!IsMonShiny(mon))") != 2:
        fail("IsMonShiny nao aparece 2x em PrintNotEggInfo (numero da Dex "
             "com/sem numero): a base nao e a esperada.")
    # As tres funcoes usadas ja existem neste arquivo (nada de include novo).
    for fn in ("BlitBitmapToWindow(", "GetStringWidth(", "LoadPalette("):
        if fn not in content:
            fail(f"{fn} nao e usada neste arquivo: faltaria include ou a "
                 f"base nao e a esperada.")
    # FONT_NORMAL: no maximo 6 px por glifo, sem letterSpacing -- e o que
    # garante que apelido (<= 60 px) + estrela (8 px) cabem em 72 px.
    text_c = read_text(root, TEXT_FILE)
    m = re.search(r"\[FONT_NORMAL\] = \{\s*\.fontFunction = FontFunc_Normal,\s*\.maxLetterWidth = (\d+),\s*\.maxLetterHeight = \d+,\s*\.letterSpacing = (\d+),",
                  text_c, re.S)
    if not m or int(m.group(1)) != 6 or int(m.group(2)) != 0:
        fail("FONT_NORMAL nao tem maxLetterWidth 6 e letterSpacing 0: a "
             "conta de largura do apelido nao vale mais.")
    # Larguras de glifo medidas no arquivo: nenhum caractere de apelido
    # passa de 6 px (o pior apelido de 10 caracteres mede 60 px).
    fonts_c = read_text(root, FONTS_FILE)
    m = re.search(r"gFontNormalLatinGlyphWidths\[\] = \{(.*?)\};", fonts_c, re.S)
    if not m:
        fail("gFontNormalLatinGlyphWidths nao encontrada em src/fonts.c.")
    widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if len(widths) < 256:
        fail(f"Tabela de larguras com {len(widths)} entradas, esperado >= 256.")
    nickname_codes = ([0x00] + list(range(0xBB, 0xD5)) + list(range(0xD5, 0xEF))
                      + list(range(0xA1, 0xAB)) + [0xAD, 0xAE, 0xB8, 0xB3, 0xB4])
    worst = max(widths[c] for c in nickname_codes)
    if worst != 6:
        fail(f"Pior glifo de apelido mede {worst} px, esperado 6 px.")
    if 10 * worst + 8 > 9 * 8:
        fail(f"Apelido (10 x {worst} px) + estrela (8 px) nao cabe na "
             f"janela de 72 px.")
    # GetCurrentPpToMaxPpState devolve 0..3 (ppState fica em 9..12).
    battle_msg = read_text(root, BATTLE_MSG_FILE)
    m = re.search(r"u8 GetCurrentPpToMaxPpState\(u8 currentPp, u8 maxPp\)\s*\{(.*?)\n\}",
                  battle_msg, re.S)
    if not m or sorted(set(int(x) for x in re.findall(r"return (\d+);", m.group(1)))) != [0, 1, 2, 3]:
        fail("GetCurrentPpToMaxPpState nao devolve exatamente 0..3: ppState "
             "pode sair de 9..12 e a auditoria do indice livre nao vale.")
    gold_px = sum(1 for b in STAR_BYTES for nib in (b & 0xF, b >> 4) if nib == GOLD_INDEX)
    if gold_px != 24:
        fail(f"Estrela gerada tem {gold_px} px dourados, esperado 24.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Estrela shiny dourada no Sumario (1.7.4): desenha a "
                    "estrela depois do apelido, com o dourado no indice 15 "
                    "da paleta 6. A Dex nao entra neste script (ver docstring).")
    parser.add_argument("--repo", default=".",
                        help="Raiz da arvore do jogo (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="So confere, nao escreve nada")
    args = parser.parse_args()
    root = Path(args.repo)

    content = read_text(root, SUMMARY_FILE)

    if MARKER in content:
        # Ja aplicado? So SKIP se o estado final estiver completo; um
        # estado parcial (marcador presente, bloco faltando) e erro, nao
        # SKIP silencioso.
        complete = (
            content.count(MARKER) == 3
            and content.count("static const u8 sEduSummaryShinyStarTile[32]") == 1
            and content.count("LoadPalette(&sEduSummaryShinyStarGold, BG_PLTT_ID(6) + 15, PLTT_SIZEOF(1));") == 1
            and content.count("BlitBitmapToWindow(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, sEduSummaryShinyStarTile, (u16)nameWidth, 1, 8, 8);") == 1
        )
        if complete:
            print("SKIPPED: marker already present, shiny star already in the "
                  "summary screen (174); no changes made.")
            return 0
        fail("Estado parcial: marcador presente mas o estado final esta "
             "incompleto (falta tile, carga do dourado ou blit). Revisar a "
             "arvore antes de aplicar.")

    preflight(root, content)

    # 1) Dados novos (tile + dourado) antes de PrintMonInfo -- tem que ser
    # antes dela (e nao so antes de PrintNotEggInfo), porque PrintMonInfo
    # carrega o dourado e vem antes no arquivo; o agbcc (C89) exige a
    # declaracao antes do uso.
    new_content = replace_exact(content, FUNC_ANCHOR,
                                NEW_DATA + FUNC_ANCHOR, 1, "bloco de dados")
    # 2) Carregar o dourado no indice 15 da paleta 6, em PrintMonInfo.
    new_content = replace_exact(new_content, PRINT_MON_INFO_ANCHOR,
                                NEW_PRINT_MON_INFO, 1, "PrintMonInfo")
    # 3) Blit da estrela depois do apelido, em PrintNotEggInfo.
    new_content = replace_exact(new_content, NICKNAME_PRINT_ANCHOR,
                                NEW_NICKNAME_PRINT, 1, "apelido")

    # Pos-condicoes.
    if new_content.count(MARKER) != 3:
        fail(f"Pos-condicao: marcador {MARKER} aparece "
             f"{new_content.count(MARKER)}x, esperado 3x.")
    # As ancoras continuam presentes 1x cada -- os textos novos as incluem
    # (a carga do dourado vem depois das 3 linhas de Fill; o blit vem
    # depois da impressao do apelido). O que prova a aplicacao sao as
    # linhas novas 1x cada (checadas abaixo) e o marcador 3x.
    if new_content.count(PRINT_MON_INFO_ANCHOR) != 1:
        fail("Pos-condicao: ancora de PrintMonInfo ausente ou duplicada.")
    if new_content.count(NICKNAME_PRINT_ANCHOR) != 1:
        fail("Pos-condicao: ancora do apelido ausente ou duplicada.")
    if new_content.count("static const u8 sEduSummaryShinyStarTile[32]") != 1:
        fail("Pos-condicao: definicao do tile da estrela ausente ou duplicada.")
    if new_content.count("LoadPalette(&sEduSummaryShinyStarGold, BG_PLTT_ID(6) + 15, PLTT_SIZEOF(1));") != 1:
        fail("Pos-condicao: carga do dourado ausente ou duplicada.")
    if new_content.count("BlitBitmapToWindow(PSS_LABEL_WINDOW_PORTRAIT_NICKNAME, sEduSummaryShinyStarTile, (u16)nameWidth, 1, 8, 8);") != 1:
        fail("Pos-condicao: blit da estrela ausente ou duplicado.")
    # A estrela nao pode aparecer em PrintEggInfo: o bloco do blit tem que
    # viver so em PrintNotEggInfo (ovo nao ganha estrela).
    egg_body = new_content.split("static void PrintEggInfo(void)", 1)[1]
    egg_body = egg_body.split("static void PrintGenderSymbol", 1)[0]
    if "sEduSummaryShinyStarTile" in egg_body or "IsMonShiny" in egg_body:
        fail("Pos-condicao: estrela dentro de PrintEggInfo (ovo nao ganha estrela).")

    if args.dry_run:
        print("DRY RUN: preflight OK; aplicaria 3 edicoes em "
              f"{SUMMARY_FILE} (dados + carga do dourado + blit depois do "
              f"apelido). Nenhum arquivo foi escrito.")
        return 0

    write_text(root, SUMMARY_FILE, new_content)

    report = (
        "Edu shiny star in the summary screen (1.7.4)\n"
        "===========================================\n"
        "Estrela dourada de 8 px (24 px, indice 15 da paleta 6) depois do\n"
        "apelido, na janela PSS_LABEL_WINDOW_PORTRAIT_NICKNAME (72 px).\n"
        "Apelido de no maximo 60 px (10 x 6 px, FONT_NORMAL) + estrela 8 px\n"
        "= 68 px no maximo, dentro da janela.\n"
        "Dourado (255, 230, 0) carregado em PrintMonInfo, a cada troca de mon.\n"
        "Ovo nao ganha estrela. Trocar para mon nao-shiny limpa a estrela\n"
        "(PrintMonInfo zera a janela antes de imprimir).\n"
        "Dex: fora deste script -- sem dado de shiny por especie no save.\n"
    )
    build_dir = root / "build"
    build_dir.mkdir(exist_ok=True)
    (build_dir / "estrela_summary_174_report.txt").write_text(
        report, encoding="utf-8", newline="\n")
    print("OK: estrela shiny dourada no Sumario, depois do apelido, em "
          f"{SUMMARY_FILE}.")
    print("Report written to build/estrela_summary_174_report.txt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
