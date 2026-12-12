#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_texto_acentuado_fonte_18.py - Infraestrutura da retraducao acentuada
(1.8): glifos ã õ Ã Õ + charmap + larguras.

Base: grafica-18/scratch-texto-acentuado/AVALIACAO-TEXTO-ACENTUADO.md
(medida no pin Modern Emerald ff218fc; reverificada na arvore pos-1.7.4
grafica-18/scratch-ci121). A avaliacao foi escrita para a 1.9; o Eduardo
moveu a retraducao acentuada para a 1.8 (decisao registrada na memoria do
projeto), entao este script e o passo de fonte da 1.8.

O que a avaliacao mediu (e este script confere de novo, fail-high):
- charmap.txt ja mapeia minusculas a-z e quase todos os acentos pt-BR
  (à á â ç è é ê í ì î ò ó ô ù ú û ñ + maiusculas correspondentes).
- FALTAM so 4 caracteres: ã õ Ã Õ (sem entrada no charmap, sem glifo).
- Bytes livres vizinhos dos outros acentos: 0x18 e 0x1F (eram os lugares
  historicos de â/í, hoje em 0x68/0x6F - ver comentarios em
  gflib/characters.h) e 0x2F/0x30 (livres depois de '+' = 0x2E).
  Decisao (delegada, opcao mais recomendavel da avaliacao):
      ã = 0x18   õ = 0x1F   Ã = 0x2F   Õ = 0x30
- As 5 fontes latinas (graphics/fonts/latin_*.png, 256x512, celula
  16x16, indice da celula = byte do caractere) tem os slots
  0x18/0x1F/0x2F/0x30 vazios (so fundo) e largura 3 em src/fonts.c.

O que este script faz (nada alem disso):
1. charmap.txt: +4 linhas ('ã' = 18, 'õ' = 1F, 'Ã' = 2F, 'Õ' = 30),
   cada uma na posicao numerica natural entre os vizinhos.
2. gflib/characters.h: +4 defines CHAR_a_TILDE/CHAR_o_TILDE/
   CHAR_A_TILDE/CHAR_O_TILDE (marcador EDU_TEXTO_ACENTUADO_18).
3. src/union_room_chat.c: +4 entradas na sCaseToggleTable
   (Ã<->ã, Õ<->õ), no mesmo padrao das outras letras acentuadas.
   (Decisao delegada: sem isso o toggle de caixa do chat trataria
   ã/õ/Ã/Õ como 0; e a unica tabela de caixa do jogo.)
4. src/fonts.c: nas 5 tabelas latinas de largura, os indices
   0x18/0x1F/0x2F/0x30 passam de 3 para a largura da letra base
   (a/o/A/O da mesma fonte: 6 em normal/short, 5 em
   small/narrow/small_narrow). Nenhuma outra largura muda.
5. graphics/fonts/latin_{normal,small,narrow,short,small_narrow}.png:
   desenha os 4 glifos em cada fonte compondo, pixel a pixel, a letra
   base (a/o/A/O) com o til ja desenhado no ñ/Ñ da MESMA fonte, na
   mesma faixa vertical em que o acento agudo aparece no á/Á da mesma
   fonte. Nenhum pixel fora das 4 celulas muda; paleta e dimensoes
   nao mudam. Os .latfont sao gerados pelo gbagfx no build
   (graphics_file_rules.mk), entao nao ha binario para editar aqui.

Por que compor em vez de desenhar a mao: o til do ñ/Ñ e o desenho da
propria fonte; compor garante coerencia de traco/sombra nas 5 fontes e
e verificavel por pixel (o teste confere a composicao exata).

Ordem na cadeia (obrigatoria): este script TEM que rodar ANTES de
qualquer string acentuada com ã/õ/Ã/Õ entrar na arvore - o preproc do
build falha ("no mapping exists") em caractere sem entrada no
charmap.txt, e o apply_translation.py valida contra o charmap.txt.
Ele pode rodar cedo (logo depois da traducao v1.2) ou tarde (antes do
script de strings acentuadas); nao depende de nenhum outro passo da
1.8 e nenhum passo existente escreve nos arquivos que ele toca
(charmap.txt, gflib/characters.h, src/union_room_chat.c, src/fonts.c,
graphics/fonts/latin_*.png) - conferir de novo ao montar o workflow.

Pre-condicoes fail-high (nada e gravado se qualquer uma falhar):
- Os 4 bytes estao livres no charmap (ou ja mapeados exatamente como
  acima), os slots de glifo estao vazios (ou ja com o glifo composto
  exato), as larguras estao em 3 (ou ja na largura da letra base).
  Estado parcial e completado; estado divergente aborta.
- As ancoras textuais (linhas vizinhas do charmap, defines vizinhos,
  entradas vizinhas da sCaseToggleTable) existem exatamente 1 vez.

Uso: --repo (padrao "."), --dry-run (simula, nao grava),
--check (so valida o estado, nao grava).
Idempotente: 2a execucao detecta tudo aplicado e pula (SKIPPED),
sem tocar em nenhum arquivo.
Requer Pillow (PIL) - ja instalado na CI (python3-pil) e usado por
outros scripts da cadeia.
"""

import argparse
import os
import re
import sys

MARKER = "EDU_TEXTO_ACENTUADO_18"

# caractere -> (byte, letra base, fonte do til, ancora de acento)
# A faixa vertical do til e derivada, por fonte, das linhas em que o
# glifo acentuado de referencia difere da letra base dele:
#   minusculas: á (0x17) vs a (0xD5);  maiusculas: Á (0x02) vs A (0xBB).
GLYPHS = {
    "ã": (0x18, 0xD5, 0x29, (0x17, 0xD5)),  # base a, til do ñ
    "õ": (0x1F, 0xE3, 0x29, (0x17, 0xD5)),  # base o, til do ñ
    "Ã": (0x2F, 0xBB, 0x14, (0x02, 0xBB)),  # base A, til do Ñ
    "Õ": (0x30, 0xC9, 0x14, (0x02, 0xBB)),  # base O, til do Ñ
}

FONTS = [
    "latin_normal",
    "latin_small",
    "latin_narrow",
    "latin_short",
    "latin_small_narrow",
]

WIDTH_ARRAYS = [
    "gFontSmallNarrowLatinGlyphWidths",
    "gFontSmallLatinGlyphWidths",
    "gFontNarrowLatinGlyphWidths",
    "gFontShortLatinGlyphWidths",
    "gFontNormalLatinGlyphWidths",
]

# ---------------------------------------------------------------------------
# charmap.txt - insercoes na posicao numerica natural
# ---------------------------------------------------------------------------
# (ancora anterior, linha nova, ancora seguinte)
CHARMAP_INSERTS = [
    ("'á'         = 17\n", "'ã'         = 18\n", "'ç'         = 19\n"),
    ("'ì'         = 1E\n", "'õ'         = 1F\n", "'î'         = 20\n"),
    ("'+'         = 2E\n", "'Ã'         = 2F\n'Õ'         = 30\n", "LV          = 34\n"),
]

# ---------------------------------------------------------------------------
# gflib/characters.h
# ---------------------------------------------------------------------------
CHARACTERS_H_INSERTS = [
    (
        "//#define CHAR_a_CIRCUMFLEX    0x18 // Is 0x68 instead\n",
        "#define CHAR_a_TILDE           0x18 // " + MARKER + "\n",
        "#define CHAR_c_CEDILLA         0x19\n",
    ),
    (
        "//#define CHAR_i_ACUTE         0x1F // Is 0x6F instead\n",
        "#define CHAR_o_TILDE           0x1F // " + MARKER + "\n",
        "#define CHAR_i_CIRCUMFLEX      0x20\n",
    ),
    (
        "#define CHAR_PLUS              0x2E\n",
        "#define CHAR_A_TILDE           0x2F // " + MARKER + "\n"
        "#define CHAR_O_TILDE           0x30 // " + MARKER + "\n",
        "//\n#define CHAR_LV                0x34\n",
    ),
]

# ---------------------------------------------------------------------------
# src/union_room_chat.c - sCaseToggleTable
# ---------------------------------------------------------------------------
UNION_CHAT_INSERTS = [
    (
        "    [CHAR_N_TILDE] = CHAR_n_TILDE,\n",
        "    [CHAR_A_TILDE] = CHAR_a_TILDE, /* " + MARKER + " */\n"
        "    [CHAR_O_TILDE] = CHAR_o_TILDE,\n",
        "    [CHAR_ESZETT] = CHAR_ESZETT,\n",
    ),
    (
        "    [CHAR_n_TILDE] = CHAR_N_TILDE,\n",
        "    [CHAR_a_TILDE] = CHAR_A_TILDE, /* " + MARKER + " */\n"
        "    [CHAR_o_TILDE] = CHAR_O_TILDE,\n",
        "    [CHAR_0] = CHAR_0,\n",
    ),
]


class Fail(Exception):
    pass


def read_text(root, rel):
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        raise Fail(f"arquivo nao encontrado: {rel}")
    with open(path, encoding="utf-8") as f:
        return f.read()


def apply_inserts(text, inserts, rel):
    """Aplica insercoes ancoradas. Devolve (novo_texto, [estados])."""
    states = []
    for before, new, after in inserts:
        if before + new + after in text:
            if text.count(before + new + after) != 1:
                raise Fail(f"{rel}: bloco ja aplicado aparece mais de 1 vez: {new!r}")
            states.append("SKIP")
            continue
        if new.strip() in text:
            raise Fail(f"{rel}: estado divergente - {new.strip()!r} existe fora da ancora esperada")
        if text.count(before + after) != 1:
            raise Fail(
                f"{rel}: ancora nao encontrada exatamente 1 vez: {before!r} + {after!r}"
            )
        text = text.replace(before + after, before + new + after, 1)
        states.append("APPLY")
    return text, states


def check_charmap_free(text):
    """Os 4 bytes nao podem estar mapeados para outra coisa na secao latina.

    A secao japonesa do charmap (depois de "@ Hiragana") reutiliza os
    mesmos bytes para kana de proposito - latino e japones compartilham
    o espaco de bytes e a fonte e escolhida pela flag de idioma
    (ex.: À = 01 e あ = 01). So a secao latina importa aqui.
    """
    latin = text.split("@ Hiragana")[0]
    for ch, (byte, _base, _til, _ref) in GLYPHS.items():
        for line in latin.splitlines():
            m = re.match(r"^'(.+)'\s+=\s+([0-9A-Fa-f ]+)$", line)
            if not m:
                continue
            mapped_char, mapped_bytes = m.group(1), m.group(2).split()
            if mapped_char == ch and mapped_bytes != [f"{byte:02X}"]:
                raise Fail(f"charmap.txt: {ch!r} ja mapeado para {mapped_bytes}, esperado {byte:02X}")
            if mapped_char != ch and mapped_bytes == [f"{byte:02X}"]:
                raise Fail(f"charmap.txt: byte {byte:02X} ja mapeado para {mapped_char!r}")


# ---------------------------------------------------------------------------
# src/fonts.c - larguras
# ---------------------------------------------------------------------------
def format_width_rows(vals):
    rows = []
    for i in range(0, len(vals), 16):
        chunk = vals[i:i + 16]
        rows.append("    " + f"{chunk[0]}," + "".join(f" {v:2d}," for v in chunk[1:]))
    return rows


def patch_fonts_c(text):
    states = []
    for array in WIDTH_ARRAYS:
        pat = re.compile(
            r"(const u8 " + array + r"\[\] = \{\n)([^}]*)(\};)"
        )
        m = pat.search(text)
        if not m:
            raise Fail(f"src/fonts.c: tabela {array} nao encontrada")
        if len(pat.findall(text)) != 1:
            raise Fail(f"src/fonts.c: tabela {array} aparece mais de 1 vez")
        vals = [int(x) for x in re.findall(r"\d+", m.group(2))]
        if len(vals) != 512:
            raise Fail(f"src/fonts.c: {array} tem {len(vals)} larguras, esperado 512")
        # A formatacao original tem que ser reproduzivel exatamente;
        # se nao for, nao mexemos (fail-high em vez de reformatar tudo).
        if m.group(2).strip("\n").split("\n") != format_width_rows(vals):
            raise Fail(f"src/fonts.c: formatacao inesperada em {array}")
        changed = False
        for ch, (byte, base, _til, _ref) in GLYPHS.items():
            want = vals[base]
            if vals[byte] == want:
                continue
            if vals[byte] != 3:
                raise Fail(
                    f"src/fonts.c: {array}[0x{byte:02X}] ({ch}) = {vals[byte]}, "
                    f"esperado 3 (livre) ou {want} (ja aplicado)"
                )
            vals[byte] = want
            changed = True
        if changed:
            body = "\n".join(format_width_rows(vals)) + "\n"
            text = text[:m.start()] + m.group(1) + body + m.group(3) + text[m.end():]
            states.append(f"{array}: APPLY")
        else:
            states.append(f"{array}: SKIP")
    return text, states


# ---------------------------------------------------------------------------
# graphics/fonts/latin_*.png - glifos compostos
# ---------------------------------------------------------------------------
def cell_pixels(img, code):
    x0, y0 = (code % 16) * 16, (code // 16) * 16
    return [[img.getpixel((x0 + x, y0 + y)) for x in range(16)] for y in range(16)]


def compose_glyph(img, base_code, til_code, ref_accented, ref_base):
    """Letra base + til do ñ/Ñ na faixa do acento de referencia."""
    base = cell_pixels(img, base_code)
    til = cell_pixels(img, til_code)
    acc = cell_pixels(img, ref_accented)
    ref = cell_pixels(img, ref_base)
    band = [y for y in range(16) if acc[y] != ref[y]]
    if not band:
        raise Fail("faixa de acento vazia (glifo de referencia igual a base)")
    out = [row[:] for row in base]
    for y in band:
        for x in range(16):
            # So o traco do til (pixels que nao sao fundo da celula do
            # til): fundo = valor mais comum da linha na celula base.
            if til[y][x] != base[y][x]:
                out[y][x] = til[y][x]
    if out == base:
        raise Fail("composicao nao desenhou til nenhum")
    return out


def is_empty_cell(cell):
    """Slot livre: so fundo (0) ou so a caixa branca (3) das fontes small."""
    vals = {p for row in cell for p in row}
    return vals <= {0} or vals <= {0, 3}


def patch_font_png(root, font):
    from PIL import Image

    rel = f"graphics/fonts/{font}.png"
    path = os.path.join(root, rel)
    if not os.path.isfile(path):
        raise Fail(f"arquivo nao encontrado: {rel}")
    img = Image.open(path)
    img.load()
    if img.size != (256, 512) or img.mode != "P":
        raise Fail(f"{rel}: tamanho/modo inesperado {img.size} {img.mode}, esperado (256, 512) P")
    states = []
    for ch, (byte, base, til, (ref_acc, ref_base)) in GLYPHS.items():
        want = compose_glyph(img, base, til, ref_acc, ref_base)
        current = cell_pixels(img, byte)
        if current == want:
            states.append(f"{font} {ch}: SKIP")
            continue
        if not is_empty_cell(current):
            raise Fail(f"{rel}: slot 0x{byte:02X} ({ch}) nao esta vazio nem com o glifo esperado")
        x0, y0 = (byte % 16) * 16, (byte // 16) * 16
        for y in range(16):
            for x in range(16):
                img.putpixel((x0 + x, y0 + y), want[y][x])
        states.append(f"{font} {ch}: APPLY")
    return rel, img, states


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[2])
    ap.add_argument("--repo", default=".", help="raiz da arvore upstream (padrao: .)")
    ap.add_argument("--dry-run", action="store_true", help="simula, nao grava")
    ap.add_argument("--check", action="store_true", help="so valida o estado, nao grava")
    args = ap.parse_args()
    root = args.repo
    write = not (args.dry_run or args.check)

    try:
        # --- valida e prepara tudo em memoria antes de gravar qualquer coisa
        charmap = read_text(root, "charmap.txt")
        check_charmap_free(charmap)
        charmap_new, st1 = apply_inserts(charmap, CHARMAP_INSERTS, "charmap.txt")

        characters = read_text(root, "gflib/characters.h")
        characters_new, st2 = apply_inserts(characters, CHARACTERS_H_INSERTS, "gflib/characters.h")

        union_chat = read_text(root, "src/union_room_chat.c")
        union_new, st3 = apply_inserts(union_chat, UNION_CHAT_INSERTS, "src/union_room_chat.c")

        fonts_c = read_text(root, "src/fonts.c")
        fonts_c_new, st4 = patch_fonts_c(fonts_c)

        png_jobs = []
        st5 = []
        for font in FONTS:
            rel, img, states = patch_font_png(root, font)
            png_jobs.append((rel, img, any("APPLY" in s for s in states)))
            st5.extend(states)
    except Fail as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1

    all_states = (
        [f"charmap.txt: {s}" for s in st1]
        + [f"gflib/characters.h: {s}" for s in st2]
        + [f"src/union_room_chat.c: {s}" for s in st3]
        + st4
        + st5
    )
    for s in all_states:
        print(s)
    applied = sum(1 for s in all_states if "APPLY" in s)
    if applied == 0:
        print("SKIPPED: fonte/charmap acentuados ja aplicados (nada a fazer)")
        return 0
    if not write:
        print(f"{'CHECK' if args.check else 'DRY-RUN'}: {applied} item(ns) seria(m) aplicado(s); nada gravado")
        return 0

    # --- grava so o que mudou
    for rel, old, new in [
        ("charmap.txt", charmap, charmap_new),
        ("gflib/characters.h", characters, characters_new),
        ("src/union_room_chat.c", union_chat, union_new),
        ("src/fonts.c", fonts_c, fonts_c_new),
    ]:
        if new != old:
            with open(os.path.join(root, rel), "w", encoding="utf-8", newline="\n") as f:
                f.write(new)
            print(f"gravado: {rel}")
    for rel, img, changed in png_jobs:
        if changed:
            img.save(os.path.join(root, rel))
            print(f"gravado: {rel}")
    print(f"OK: {applied} item(ns) aplicado(s) - ã=0x18 õ=0x1F Ã=0x2F Õ=0x30")
    return 0


if __name__ == "__main__":
    sys.exit(main())
