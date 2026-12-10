#!/usr/bin/env python3
r"""Fix P-03 da 1.7.2: "WATSON" -> "WATTSON" na tela de historia.

Causa raiz (medida, adendo do Jim / verificacao independente)
-------------------------------------------------------------
A tela de historia (``src/story_screen.c``, gerada por
``scripts/apply_story_screen.py``) escreve o nome do 3o lider de
ginasio com 1 T em 3 linhas:

- ``sStoryObjective2``: "PROXIMO: DERROTE WATSON"
- ``sStoryLeaderDone2``: "WATSON (X)"
- ``sStoryLeaderTodo2``: "WATSON ( )"

O nome certo e Wattson: "WATTSON" ocorre 59 vezes na arvore e 22
vezes em ``scripts/translations_ptbr_full.tsv``; "WATSON" nao ocorre
em nenhum outro arquivo da arvore (nem no TSV). Erro de digitacao
puro, sem impacto funcional — so visivel ao abrir a tela de historia
apos o 2o ginasio e ler o nome do proximo lider. Os demais nomes
foram conferidos e estao corretos (ROXANNE, BRAWLY, FLANNERY,
NORMAN, WINONA, TATE E LIZA, WALLACE como 8o lider de Emerald).

Layout (medido com a tabela real da arvore)
-------------------------------------------
A tela desenha em ``FONT_NORMAL`` na janela WIN_STORY (26 tiles =
208 px, texto em x=8 -> 200 px uteis). O script mede as 3 linhas
novas com ``gFontNormalLatinGlyphWidths`` + ``charmap.txt`` e aborta
se qualquer uma passar da linha mais larga ja existente no mesmo
array (o que e o limite real de layout, pois as outras linhas do
mesmo array ja sao desenhadas na mesma janela e fonte):

- "PROXIMO: DERROTE WATTSON" (24 caracteres) — mais curta que
  "PROXIMO: DESAFIE A LIGA POKEMON" (31 caracteres), a mais larga
  dos objetivos.
- "WATTSON (X)" / "WATTSON ( )" (12 caracteres) — mais curtas que
  "TATE E LIZA (X)" / "TATE E LIZA ( )" (15 caracteres), as mais
  largas dos lideres.

O que muda
----------
``src/story_screen.c``: as 3 linhas passam de WATSON para WATTSON
(1 caractere a mais cada). Uma linha de marcador (comentario) e
inserida logo apos a linha do marcador da v1.6. Nada mais muda:
nenhum outro nome, nenhum outro arquivo, nenhum ``.c`` alem deste.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo existe, e UTF-8, LF (sem CRLF).
- O marcador da v1.6 (``/* === STORY SCREEN v1.6 === */``) esta
  presente — ou: o fix ja esta aplicado (marcador proprio presente
  + 3 linhas novas; segunda execucao imprime SKIP e sai 0).
- As 9 linhas de objetivo e as 16 linhas de lideres estao
  exatamente no estado da cadeia (nomes e ordem esperados).
- ``charmap.txt`` e ``src/fonts.c`` existem na arvore (o script
  mede as larguras com a tabela real; sem eles, aborta).

Uso: fix_wattson_story_screen_172.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime a tabela antes/depois (px por linha) e sai 0
    sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7.2, depois do passo da tela de historia
    (prefixo 1.6.5), antes do Compile. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_WATTSON_FIX_172"
STORY_REL = "src/story_screen.c"
STORY_MARKER = "/* === STORY SCREEN v1.6 === */"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"

# (identificador, texto antigo, texto novo) — as 3 linhas.
FIXES = [
    ("sStoryObjective2",
     'static const u8 sStoryObjective2[] = _("PROXIMO: DERROTE WATSON");',
     'static const u8 sStoryObjective2[] = _("PROXIMO: DERROTE WATTSON");'),
    ("sStoryLeaderDone2",
     'static const u8 sStoryLeaderDone2[] = _("WATSON (X)");',
     'static const u8 sStoryLeaderDone2[] = _("WATTSON (X)");'),
    ("sStoryLeaderTodo2",
     'static const u8 sStoryLeaderTodo2[] = _("WATSON ( )");',
     'static const u8 sStoryLeaderTodo2[] = _("WATTSON ( )");'),
]

# Estado esperado da cadeia (nomes e ordem): 9 objetivos + 16 lideres.
EXPECTED_OBJECTIVES = [
    "PROXIMO: DERROTE ROXANNE",
    "PROXIMO: DERROTE BRAWLY",
    "PROXIMO: DERROTE WATSON",
    "PROXIMO: DERROTE FLANNERY",
    "PROXIMO: DERROTE NORMAN",
    "PROXIMO: DERROTE WINONA",
    "PROXIMO: DERROTE TATE E LIZA",
    "PROXIMO: DERROTE WALLACE",
    "PROXIMO: DESAFIE A LIGA POKEMON",
]
EXPECTED_LEADERS_DONE = [
    "ROXANNE (X)", "BRAWLY (X)", "WATSON (X)", "FLANNERY (X)",
    "NORMAN (X)", "WINONA (X)", "TATE E LIZA (X)", "WALLACE (X)",
]
EXPECTED_LEADERS_TODO = [
    "ROXANNE ( )", "BRAWLY ( )", "WATSON ( )", "FLANNERY ( )",
    "NORMAN ( )", "WINONA ( )", "TATE E LIZA ( )", "WALLACE ( )",
]

LINE_RE = re.compile(
    r'^static const u8 (sStory(?:Objective|Leader(?:Done|Todo))\d)\[\] '
    r'= _\((".*")\);$',
    re.M)
CHARMAP_RE = re.compile(r"^'(.)'\s*=\s*([0-9A-Fa-f]{2})")
WIDTHS_RE = re.compile(r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def load_widths(repo):
    """Larguras de glifo da arvore: charmap.txt + src/fonts.c.
    Devolve funcao largura(str) -> px (soma das larguras dos glifos,
    mesma conta do impressor de FONT_NORMAL)."""
    try:
        charmap_text = read_bytes(repo + "/" + CHARMAP_REL).decode("utf-8")
    except OSError:
        fail("charmap.txt nao existe na arvore")
    charmap = {}
    for line in charmap_text.splitlines():
        m = CHARMAP_RE.match(line.strip())
        if m:
            charmap[m.group(1)] = int(m.group(2), 16)
    try:
        fonts_text = read_bytes(repo + "/" + FONTS_REL).decode("utf-8")
    except OSError:
        fail("src/fonts.c nao existe na arvore")
    m = WIDTHS_RE.search(fonts_text)
    if not m:
        fail("gFontNormalLatinGlyphWidths nao encontrada em src/fonts.c")
    widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if len(widths) < 256:
        fail("tabela de larguras com %d entradas (esperava >= 256)"
             % len(widths))

    def width(s):
        total = 0
        for ch in s:
            if ch not in charmap:
                fail("caractere %r sem entrada no charmap.txt" % ch)
            code = charmap[ch]
            if code >= len(widths):
                fail("codigo %#x fora da tabela de larguras" % code)
            total += widths[code]
        return total

    return width


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    story_path = repo + "/" + STORY_REL
    try:
        raw = read_bytes(story_path)
    except OSError:
        fail("arquivo nao existe: %s" % story_path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % STORY_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % STORY_REL)

    if STORY_MARKER not in text:
        fail("%s sem o marcador da v1.6 (%s) — a tela de historia "
             "nao esta aplicada nesta arvore?" % (STORY_REL, STORY_MARKER))

    width = load_widths(repo)

    # --- estado atual: linhas antigas x novas, marcador ---
    old_found = {}
    new_found = {}
    for ident, old_line, new_line in FIXES:
        old_found[ident] = text.count(old_line)
        new_found[ident] = text.count(new_line)
    marker_count = text.count(MARKER)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER, marker_count))

    if marker_count == 1:
        # Fix aplicado: 3 novas, 0 antigas.
        bad_old = [i for i, c in old_found.items() if c != 0]
        bad_new = [i for i, c in new_found.items() if c != 1]
        if bad_old:
            fail("estado parcial: marcador presente mas %d linha(s) "
                 "antiga(s) restam (%s)"
                 % (len(bad_old), ", ".join(bad_old)))
        if bad_new:
            fail("estado parcial: marcador presente mas %d linha(s) "
                 "nova(s) faltam (%s)"
                 % (len(bad_new), ", ".join(bad_new)))
        print("SKIP: fix P-03 ja aplicado (marcador presente, 3 "
              "linhas WATTSON)")
        return 0

    # Marcador ausente: o fix esta pendente; o estado antigo tem que
    # ser exatamente o da cadeia (3 antigas, 0 novas, e os demais
    # nomes e ordem esperados).
    if any(c != 0 for c in new_found.values()):
        fail("estado parcial: marcador ausente mas %d linha(s) ja "
             "estao no texto novo (%s)"
             % (sum(1 for c in new_found.values() if c != 0),
                ", ".join(i for i, c in new_found.items() if c != 0)))
    for ident, old_line, _new in FIXES:
        if old_found[ident] != 1:
            fail("linha antiga de %s: %d ocorrencias (esperava 1) — "
                 "estado diferente da cadeia 1.7?"
                 % (ident, old_found[ident]))

    # Confere os demais nomes e a ordem (o Jim ja conferiu os outros
    # lideres; aqui o script garante o estado exato da cadeia).
    found_lines = {m.group(1): m.group(2) for m in LINE_RE.finditer(text)}
    expected = {}
    for i, s in enumerate(EXPECTED_OBJECTIVES):
        expected["sStoryObjective%d" % i] = '"%s"' % s
    for i, s in enumerate(EXPECTED_LEADERS_DONE):
        expected["sStoryLeaderDone%d" % i] = '"%s"' % s
    for i, s in enumerate(EXPECTED_LEADERS_TODO):
        expected["sStoryLeaderTodo%d" % i] = '"%s"' % s
    if len(found_lines) != len(expected):
        fail("linhas de historia: %d (esperava %d) — estado "
             "diferente da cadeia 1.7?" % (len(found_lines), len(expected)))
    for ident, want in expected.items():
        if found_lines.get(ident) != want:
            fail("linha %s difere do esperado: %r (esperava %r)"
                 % (ident, found_lines.get(ident), want))

    # --- mede as larguras: novas vs. mais larga do mesmo array ---
    obj_widths = [width(s) for s in EXPECTED_OBJECTIVES]
    done_widths = [width(s) for s in EXPECTED_LEADERS_DONE]
    todo_widths = [width(s) for s in EXPECTED_LEADERS_TODO]
    new_texts = {
        "sStoryObjective2": "PROXIMO: DERROTE WATTSON",
        "sStoryLeaderDone2": "WATTSON (X)",
        "sStoryLeaderTodo2": "WATTSON ( )",
    }
    limits = {
        "sStoryObjective2": max(obj_widths),
        "sStoryLeaderDone2": max(done_widths),
        "sStoryLeaderTodo2": max(todo_widths),
    }
    for ident, s in new_texts.items():
        w = width(s)
        if w > limits[ident]:
            fail("linha nova %s %r tem %d px (limite do array: %d px)"
                 % (ident, s, w, limits[ident]))
    print("larguras medidas (tabela da arvore, FONT_NORMAL):")
    print("  objetivo novo: %d px (max do array: %d px — "
          "\"PROXIMO: DESAFIE A LIGA POKEMON\")"
          % (width(new_texts["sStoryObjective2"]), limits["sStoryObjective2"]))
    print("  lider (X) novo: %d px (max do array: %d px — "
          "\"TATE E LIZA (X)\")"
          % (width(new_texts["sStoryLeaderDone2"]), limits["sStoryLeaderDone2"]))
    print("  lider ( ) novo: %d px (max do array: %d px — "
          "\"TATE E LIZA ( )\")"
          % (width(new_texts["sStoryLeaderTodo2"]), limits["sStoryLeaderTodo2"]))

    print("linhas antigas: 3 (WATSON)")
    print("linhas novas: 3 (WATTSON)")
    print("mudanca: 3 linhas em %s + 1 linha de marcador apos a "
          "linha do marcador da v1.6" % STORY_REL)
    print("sha256 antes: %s" % sha256_bytes(raw))

    if args.check:
        print("CHECK: pendente (marcador ausente, 3 linhas WATSON)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (troca exata das 3 linhas + marcador) ---
    new_text = text
    for _ident, old_line, new_line in FIXES:
        if new_text.count(old_line) != 1:
            fail("auto-verificacao: linha antiga != 1 antes da troca")
        new_text = new_text.replace(old_line, new_line, 1)
    marker_line = ("/* %s: P-03 da 1.7.2 - \"WATSON\" -> \"WATTSON\" nas 3 "
                   "linhas da tela de historia (sStoryObjective2, "
                   "sStoryLeaderDone2, sStoryLeaderTodo2); o nome certo "
                   "do 3o lider e Wattson. */\n" % MARKER)
    anchor = STORY_MARKER + "\n"
    if new_text.count(anchor) != 1:
        fail("auto-verificacao: linha do marcador da v1.6 != 1")
    new_text = new_text.replace(anchor, anchor + marker_line, 1)

    # --- auto-verificacao antes de escrever ---
    for _ident, old_line, new_line in FIXES:
        if new_text.count(old_line) != 0 or new_text.count(new_line) != 1:
            fail("auto-verificacao: troca incompleta")
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a reescrita")
    if STORY_MARKER not in new_text:
        fail("auto-verificacao: marcador da v1.6 sumiu")
    # Round-trip: tirar o marcador e voltar as 3 linhas ao texto
    # antigo tem que reproduzir o original byte a byte.
    roundtrip = new_text.replace(marker_line, "", 1)
    for _ident, old_line, new_line in FIXES:
        if roundtrip.count(new_line) != 1:
            fail("auto-verificacao: linha nova != 1 no round-trip")
        roundtrip = roundtrip.replace(new_line, old_line, 1)
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(story_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (3 linhas WATSON -> WATTSON)" % STORY_REL)
    return 0


if __name__ == "__main__":
    sys.exit(main())
