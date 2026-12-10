#!/usr/bin/env python3
r"""Fix M-01 da 1.7.2: reescreve as 40 descricoes das pedras Mega.

Causa raiz (medida, Caça 2 / verificacao independente)
------------------------------------------------------
As 40 descricoes escritas pela Fatia 1 (39) e pela Fatia 3 v4 (1, a
Blazikenite — a v5 so corrigiu o ``\n`` literal, nao a largura)
estouram a janela de descricao da loja e da Mochila em ~2x:

    "Uma das misteriosas Mega Stones.
     Permite {Especie} megaevoluir em batalha."

- Linha 1, igual nas 40: ``"Uma das misteriosas Mega Stones."`` =
  **172 px** (limite 109 px).
- Linha 2, por pedra: ``"Permite {Especie} megaevoluir em batalha."`` =
  **195-227 px** (pior Kangaskhan, 227 px; menor Absol, 195 px).

A janela ``WIN_ITEM_DESCRIPTION`` (``src/shop.c:283-290``) tem 14
tiles = 112 px e o texto e impresso em x=3 com ``FONT_NORMAL`` —
**109 px uteis**, no maximo 3 linhas (y=1, 17, 33; a 4a cai fora dos
48 px de altura). A Mochila usa janela identica
(``src/item_menu.c:430-437``) e corta igual. O impressor nao quebra
linha sozinho: o glifo e cortado na borda. O Eduardo viu o defeito
na captura da loja ("Uma das misteriosas M / Permite Camerupt meg").
O vanilla tem 0 das 312 descricoes acima de 109 px — o orcamento e
~18 caracteres por linha; as da Mega usam 31-43.

O que muda
----------
``src/data/text/item_descriptions.h``: as 40 descricoes passam a
um texto unico de 3 linhas (a especie ja esta no nome do item, e o
template com o nome da especie so caberia nas especies curtas —
"Absol megaevoluir." = 95 px cabe, "Kangaskhan megaevoluir." =
127 px estoura):

    "Uma Mega Stone que
     permite megaevoluir
     em batalha."

Larguras medidas com a tabela real ``gFontNormalLatinGlyphWidths``
+ ``charmap.txt`` da arvore (o script mede em tempo de execucao e
aborta se qualquer linha passar de 109 px): **99 / 103 / 58 px** —
3 linhas, margem de 6 px na mais larga. O sentido e preservado
(uma Mega Stone que permite megaevoluir em batalha); so sai o
"misteriosas" e o nome da especie, que ja esta no nome do item.
Nada mais muda: nenhum outro item, nenhuma outra descricao, nenhum
``.c``. Uma linha de marcador (comentario) e inserida antes da
primeira descricao.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo existe, e UTF-8, LF (sem CRLF).
- As 40 descricoes estao no estado antigo (Fatia 1 v5 + Fatia 3
  v4), com os 40 identificadores e as 40 especies esperados, na
  ordem da cadeia — ou: o fix ja esta aplicado (marcador presente
  + 40 descricoes novas; segunda execucao imprime SKIP e sai 0).
- ``charmap.txt`` e ``src/fonts.c`` existem na arvore (o script
  mede as larguras com a tabela real; sem eles, aborta).
- Se a Blazikenite ainda estiver no estado da Fatia 1 v4 (LF
  literal dentro da string), o script aborta e pede a Fatia 1 v5
  antes — nao tenta adivinhar o texto.

Uso: fix_mega_stone_descriptions_172.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime a tabela antes/depois (px por linha) e sai 0
    sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7.2, depois da Fatia 3 v4 (e da Fatia 1 v5),
    antes do Compile. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_MEGA_STONE_DESCRIPTIONS_172"
DESC_REL = "src/data/text/item_descriptions.h"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"
MAX_PX = 109
MAX_LINES = 3

# Texto novo (3 linhas; "\n" aqui e o escape de 2 caracteres que
# vai para dentro da string C).
NEW_LINES = ["Uma Mega Stone que", "permite megaevoluir", "em batalha."]
NEW_TEXT_C = "Uma Mega Stone que\\npermite megaevoluir\\nem batalha."

# (identificador, especie) na ordem em que aparecem no arquivo.
EXPECTED = [
    ("sBlazikeniteDesc", "Blaziken"),
    ("sVenusauriteDesc", "Venusaur"),
    ("sCharizarditeXDesc", "Charizard X"),
    ("sCharizarditeYDesc", "Charizard Y"),
    ("sBlastoisiniteDesc", "Blastoise"),
    ("sBeedrilliteDesc", "Beedrill"),
    ("sPidgeotiteDesc", "Pidgeot"),
    ("sAlakaziteDesc", "Alakazam"),
    ("sSlowbroniteDesc", "Slowbro"),
    ("sGengariteDesc", "Gengar"),
    ("sKangaskhaniteDesc", "Kangaskhan"),
    ("sPinsiriteDesc", "Pinsir"),
    ("sGyaradositeDesc", "Gyarados"),
    ("sAerodactyliteDesc", "Aerodactyl"),
    ("sMewtwoniteXDesc", "Mewtwo X"),
    ("sMewtwoniteYDesc", "Mewtwo Y"),
    ("sAmpharositeDesc", "Ampharos"),
    ("sSteelixiteDesc", "Steelix"),
    ("sScizoriteDesc", "Scizor"),
    ("sHeracroniteDesc", "Heracross"),
    ("sHoundoominiteDesc", "Houndoom"),
    ("sTyranitariteDesc", "Tyranitar"),
    ("sSceptiliteDesc", "Sceptile"),
    ("sSwampertiteDesc", "Swampert"),
    ("sGardevoiriteDesc", "Gardevoir"),
    ("sSableyniteDesc", "Sableye"),
    ("sMawiliteDesc", "Mawile"),
    ("sAggroniteDesc", "Aggron"),
    ("sMedichamiteDesc", "Medicham"),
    ("sManectiteDesc", "Manectric"),
    ("sSharpedoniteDesc", "Sharpedo"),
    ("sCameruptiteDesc", "Camerupt"),
    ("sAltarianiteDesc", "Altaria"),
    ("sBanettiteDesc", "Banette"),
    ("sAbsoliteDesc", "Absol"),
    ("sGlalititeDesc", "Glalie"),
    ("sSalamenciteDesc", "Salamence"),
    ("sMetagrossiteDesc", "Metagross"),
    ("sLatiasiteDesc", "Latias"),
    ("sLatiositeDesc", "Latios"),
]

OLD_RE = re.compile(
    r'^static const u8 (s\w+Desc)\[\] = _\("Uma das misteriosas Mega Stones\.\\n'
    r'Permite (.+) megaevoluir em batalha\."\);$',
    re.M)
NEW_RE = re.compile(
    r'^static const u8 (s\w+Desc)\[\] = _\("Uma Mega Stone que\\npermite megaevoluir\\n'
    r'em batalha\."\);$',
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

    desc_path = repo + "/" + DESC_REL
    try:
        raw = read_bytes(desc_path)
    except OSError:
        fail("arquivo nao existe: %s" % desc_path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % DESC_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % DESC_REL)

    width = load_widths(repo)

    # --- mede o texto novo com a tabela real (antes de tudo) ---
    new_widths = [width(line) for line in NEW_LINES]
    if len(NEW_LINES) > MAX_LINES:
        fail("texto novo tem %d linhas (maximo %d)" % (len(NEW_LINES), MAX_LINES))
    for line, w in zip(NEW_LINES, new_widths):
        if w > MAX_PX:
            fail("linha nova %r tem %d px (limite %d)" % (line, w, MAX_PX))
    print("texto novo (medido na tabela da arvore): %s"
          % " / ".join("%d px" % w for w in new_widths))

    # --- estado atual: descricoes antigas x novas, marcador ---
    old_found = [(m.group(1), m.group(2), m.start(), m.end())
                 for m in OLD_RE.finditer(text)]
    new_found = [(m.group(1), m.start(), m.end())
                 for m in NEW_RE.finditer(text)]
    marker_count = text.count(MARKER)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER, marker_count))

    expected_idents = [ident for ident, _sp in EXPECTED]
    expected_species = {ident: sp for ident, sp in EXPECTED}

    if marker_count == 1:
        # Fix aplicado: 40 novas, 0 antigas, identificadores certos.
        if old_found:
            fail("estado parcial: marcador presente mas %d descricoes "
                 "antigas restam (ex.: %s)" % (len(old_found), old_found[0][0]))
        if len(new_found) != 40:
            fail("estado parcial: marcador presente mas %d descricoes "
                 "novas (esperava 40)" % len(new_found))
        if sorted(i for i, _s, _e in new_found) != sorted(expected_idents):
            fail("estado parcial: identificadores das descricoes novas "
                 "diferem dos 40 esperados")
        print("SKIP: fix M-01 ja aplicado (marcador presente, 40 "
              "descricoes novas, %s)"
              % " / ".join("%d px" % w for w in new_widths))
        return 0

    # Marcador ausente: o fix esta pendente; o estado antigo tem que
    # ser exatamente o da cadeia (40 descricoes, identificadores e
    # especies esperados, na ordem).
    if new_found:
        fail("estado parcial: marcador ausente mas %d descricoes ja "
             "estao no texto novo (ex.: %s)"
             % (len(new_found), new_found[0][0]))
    if len(old_found) != 40:
        if ("Mega Stones.\nPermite" in text
                and "BlazikeniteDesc" in text):
            fail("achei %d descricoes antigas (esperava 40); a "
                 "Blazikenite parece estar no estado da Fatia 1 v4 "
                 "(LF literal dentro da string) — aplique a Fatia 1 v5 "
                 "antes deste fix" % len(old_found))
        fail("descricoes antigas: %d (esperava 40) — estado diferente "
             "da cadeia 1.7?" % len(old_found))
    found_idents = [ident for ident, _sp, _s, _e in old_found]
    if found_idents != expected_idents:
        fail("identificadores das descricoes antigas diferem dos 40 "
             "esperados: faltam %s; sobram %s"
             % (sorted(set(expected_idents) - set(found_idents)),
                sorted(set(found_idents) - set(expected_idents))))
    for ident, species, _s, _e in old_found:
        if expected_species[ident] != species:
            fail("descricao %s com especie %r (esperava %r)"
                 % (ident, species, expected_species[ident]))

    # --- tabela antes/depois (medida) ---
    print("descricoes antigas: 40 (linha 1 = 172 px em todas)")
    worst = None
    for ident, species, _s, _e in old_found:
        w2 = width("Permite %s megaevoluir em batalha." % species)
        if worst is None or w2 > worst[1]:
            worst = (species, w2)
    print("linha 2 antiga: 195-227 px (pior: %s, %d px)"
          % (worst[0], worst[1]))
    print("descricoes novas: 40, texto unico, %d linhas, %s"
          % (len(NEW_LINES),
             " / ".join("%d px" % w for w in new_widths)))
    print("mudanca: 40 linhas em %s + 1 linha de marcador antes de "
          "sBlazikeniteDesc" % DESC_REL)
    print("sha256 antes: %s" % sha256_bytes(raw))

    if args.check:
        print("CHECK: pendente (marcador ausente, 40 descricoes antigas)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (de tras para frente, por spans) ---
    new_text = text
    for ident, _species, start, end in sorted(
            old_found, key=lambda t: t[2], reverse=True):
        span = new_text[start:end]
        replacement = ('static const u8 %s[] = _("%s");'
                       % (ident, NEW_TEXT_C))
        new_text = new_text[:start] + replacement + new_text[end:]
    # Marcador (comentario) imediatamente antes da primeira descricao.
    first_start = old_found[0][2]
    marker_line = ("// %s: fix M-01 da 1.7.2 — as 40 descricoes das "
                   "pedras Mega estouravam a janela WIN_ITEM_DESCRIPTION "
                   "(109 px uteis, 3 linhas): linha 1 com 172 px e linha "
                   "2 com 195-227 px, cortadas pela metade na loja e na "
                   "Mochila; texto novo unico (a especie ja esta no nome "
                   "do item): \"Uma Mega Stone que / permite megaevoluir "
                   "/ em batalha.\" (99/103/58 px).\n" % MARKER)
    new_text = new_text[:first_start] + marker_line + new_text[first_start:]

    # --- auto-verificacao antes de escrever ---
    new_found_after = [(m.group(1), m.start(), m.end())
                       for m in NEW_RE.finditer(new_text)]
    old_after = list(OLD_RE.finditer(new_text))
    if len(new_found_after) != 40 or old_after:
        fail("auto-verificacao: %d novas / %d antigas apos a reescrita"
             % (len(new_found_after), len(old_after)))
    if sorted(i for i, _s, _e in new_found_after) != sorted(expected_idents):
        fail("auto-verificacao: identificadores apos a reescrita "
             "diferem dos 40 esperados")
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a reescrita")
    # Round-trip: tirar o marcador e voltar as 40 linhas ao texto
    # antigo tem que reproduzir o original byte a byte.
    roundtrip = new_text.replace(marker_line, "", 1)
    for ident, _species, _s, _e in old_found:
        old_line = ('static const u8 %s[] = _("Uma das misteriosas Mega '
                    'Stones.\\nPermite %s megaevoluir em batalha.");'
                    % (ident, expected_species[ident]))
        new_line = ('static const u8 %s[] = _("%s");'
                    % (ident, NEW_TEXT_C))
        if roundtrip.count(new_line) != 1:
            fail("auto-verificacao: linha nova de %s != 1 no round-trip"
                 % ident)
        roundtrip = roundtrip.replace(new_line, old_line, 1)
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(desc_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (40 descricoes reescritas, 3 linhas, max %d px)"
          % (DESC_REL, max(new_widths)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
