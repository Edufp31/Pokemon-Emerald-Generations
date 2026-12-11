#!/usr/bin/env python3
r"""Fix das descricoes das pedras Mega da 1.7.3: cada descricao diz
qual Pokemon a pedra megaevolui, com o nome dele.

Decisao do Eduardo (2026-12-10 21:44 BRT, testando a 1.7.3 no
mGBA): "na descricao de cada pedra eu gostaria, pelo menos as
pedras da mega evolucao, eu gostaria que por exemplo, a Alakazite
falasse que evoluia tal pokemon para mega. E o nome dele".

Estado atual (M-01 da 1.7.2): as 40 descricoes sao um texto unico
generico, sem o nome do Pokemon:

    "Uma Mega Stone que
     permite megaevoluir
     em batalha."

Texto novo (2 linhas, uma por pedra, com o nome do Pokemon duas
vezes — a forma base e a forma Mega):

    "{Base} vira
     Mega {Base}."

Ex.: Alakazite -> "Alakazam vira / Mega Alakazam."; Kangaskhanite
-> "Kangaskhan vira / Mega Kangaskhan."; Charizardite X ->
"Charizard vira / Mega Charizard X."

Por que este formato, e nao "Evolui {X} para Mega {X}." (o
exemplo da tarefa)? Medido com a regua real do jogo
(``gFontNormalLatinGlyphWidths`` + ``charmap.txt`` da arvore),
"para Mega {X}." estoura 109 px em 4 pedras (Charizard X/Y 115
px, Kangaskhan 116 px, Aerodactyl 113 px) e "Evolui {X} para"
estoura em 11. O formato adotado tem pior linha 90 px
("Mega Kangaskhan.") — 19 px de margem — e cabe nas 40.
"em batalha" sai: com o nome duas vezes nao ha espaco para ele
em 2 linhas, e a pedra ser uma Mega Stone ja diz que a Mega so
acontece em batalha.

Limites (medidos no codigo, nao chutados)
------------------------------------------
- Janela da loja ``WIN_ITEM_DESCRIPTION`` (``src/shop.c:283-290``):
  14 tiles = 112 px, texto em x=3 com ``FONT_NORMAL`` -> **109 px
  uteis**, 3 linhas.
- Mochila SwSh ``WIN_DESCRIPTION`` (``src/item_menu.c:476-484``):
  24 x 4 tiles = 192 x 32 px, texto em (4, 2) — so cabem **2
  linhas** (a 3a, em y=34, cai fora dos 32 px). A largura util
  tambem e 109 px (o resto e a caixa do icone + margens — e o
  mesmo teto validado pelo M-01 e pelo fix das 265 descricoes).
- O impressor nao quebra linha sozinho: o texto novo tem que ter
  no maximo **2 linhas de no maximo 109 px**.

O que muda
----------
``src/data/text/item_descriptions.h``: as 40 descricoes passam do
texto unico do M-01 para o texto com o nome do Pokemon; 1 linha
de marcador (comentario ``EDU_MEGA_STONE_DESCRIPTIONS_173``)
antes de ``sBlazikeniteDesc`` (o marcador do M-01, de 172, fica —
e historia). Nada mais muda: nenhum outro item, nenhuma outra
descricao, nenhum ``.c``.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo existe, e UTF-8, LF (sem CRLF).
- As 40 descricoes estao no estado do M-01 (texto unico de 3
  linhas), com os 40 identificadores esperados, na ordem da
  cadeia, e o marcador de 172 presente 1x — ou: o fix ja esta
  aplicado (marcador de 173 presente + 40 descricoes novas;
  segunda execucao imprime SKIP e sai 0).
- O mapeamento pedra -> especie e conferido contra a tabela real
  do sistema da Mega (``gMegaEvolutionTable`` em ``src/pokemon.c``):
  40 entradas, cada item do EXPECTED tem que mapear para a
  especie esperada. Rayquaza nao tem pedra (Dragon Ascent) e nao
  entra.
- ``charmap.txt`` e ``src/fonts.c`` existem na arvore (o script
  mede as larguras com a tabela real; sem eles, aborta).

Uso: fix_mega_stone_descriptions_173.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime a tabela antes/depois (px por linha) e sai 0
    sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7.3, depois dos 10 fixes da 1.7.3 (nenhum
    deles toca item_descriptions.h), antes do Compile.
    Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_MEGA_STONE_DESCRIPTIONS_173"
MARKER_172 = "EDU_MEGA_STONE_DESCRIPTIONS_172"
DESC_REL = "src/data/text/item_descriptions.h"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"
POKEMON_REL = "src/pokemon.c"
MAX_PX = 109
MAX_LINES = 2

# Texto antigo (M-01, uniforme nas 40).
OLD_TEXT_C = ("Uma Mega Stone que\\npermite megaevoluir\\nem batalha.")
OLD_LINES = ["Uma Mega Stone que", "permite megaevoluir", "em batalha."]

# (identificador, especie base, forma Mega, item) na ordem em que
# aparecem no arquivo. Especies e itens conferidos contra
# gMegaEvolutionTable em src/pokemon.c (40 entradas; Rayquaza nao
# tem pedra).
EXPECTED = [
    ("sBlazikeniteDesc", "Blaziken", "Mega Blaziken", "ITEM_BLAZIKENITE"),
    ("sVenusauriteDesc", "Venusaur", "Mega Venusaur", "ITEM_VENUSAURITE"),
    ("sCharizarditeXDesc", "Charizard", "Mega Charizard X", "ITEM_CHARIZARDITE_X"),
    ("sCharizarditeYDesc", "Charizard", "Mega Charizard Y", "ITEM_CHARIZARDITE_Y"),
    ("sBlastoisiniteDesc", "Blastoise", "Mega Blastoise", "ITEM_BLASTOISINITE"),
    ("sBeedrilliteDesc", "Beedrill", "Mega Beedrill", "ITEM_BEEDRILLITE"),
    ("sPidgeotiteDesc", "Pidgeot", "Mega Pidgeot", "ITEM_PIDGEOTITE"),
    ("sAlakaziteDesc", "Alakazam", "Mega Alakazam", "ITEM_ALAKAZITE"),
    ("sSlowbroniteDesc", "Slowbro", "Mega Slowbro", "ITEM_SLOWBRONITE"),
    ("sGengariteDesc", "Gengar", "Mega Gengar", "ITEM_GENGARITE"),
    ("sKangaskhaniteDesc", "Kangaskhan", "Mega Kangaskhan", "ITEM_KANGASKHANITE"),
    ("sPinsiriteDesc", "Pinsir", "Mega Pinsir", "ITEM_PINSIRITE"),
    ("sGyaradositeDesc", "Gyarados", "Mega Gyarados", "ITEM_GYARADOSITE"),
    ("sAerodactyliteDesc", "Aerodactyl", "Mega Aerodactyl", "ITEM_AERODACTYLITE"),
    ("sMewtwoniteXDesc", "Mewtwo", "Mega Mewtwo X", "ITEM_MEWTWONITE_X"),
    ("sMewtwoniteYDesc", "Mewtwo", "Mega Mewtwo Y", "ITEM_MEWTWONITE_Y"),
    ("sAmpharositeDesc", "Ampharos", "Mega Ampharos", "ITEM_AMPHAROSITE"),
    ("sSteelixiteDesc", "Steelix", "Mega Steelix", "ITEM_STEELIXITE"),
    ("sScizoriteDesc", "Scizor", "Mega Scizor", "ITEM_SCIZORITE"),
    ("sHeracroniteDesc", "Heracross", "Mega Heracross", "ITEM_HERACRONITE"),
    ("sHoundoominiteDesc", "Houndoom", "Mega Houndoom", "ITEM_HOUNDOOMINITE"),
    ("sTyranitariteDesc", "Tyranitar", "Mega Tyranitar", "ITEM_TYRANITARITE"),
    ("sSceptiliteDesc", "Sceptile", "Mega Sceptile", "ITEM_SCEPTILITE"),
    ("sSwampertiteDesc", "Swampert", "Mega Swampert", "ITEM_SWAMPERTITE"),
    ("sGardevoiriteDesc", "Gardevoir", "Mega Gardevoir", "ITEM_GARDEVOIRITE"),
    ("sSableyniteDesc", "Sableye", "Mega Sableye", "ITEM_SABLEYNITE"),
    ("sMawiliteDesc", "Mawile", "Mega Mawile", "ITEM_MAWILITE"),
    ("sAggroniteDesc", "Aggron", "Mega Aggron", "ITEM_AGGRONITE"),
    ("sMedichamiteDesc", "Medicham", "Mega Medicham", "ITEM_MEDICHAMITE"),
    ("sManectiteDesc", "Manectric", "Mega Manectric", "ITEM_MANECTITE"),
    ("sSharpedoniteDesc", "Sharpedo", "Mega Sharpedo", "ITEM_SHARPEDONITE"),
    ("sCameruptiteDesc", "Camerupt", "Mega Camerupt", "ITEM_CAMERUPTITE"),
    ("sAltarianiteDesc", "Altaria", "Mega Altaria", "ITEM_ALTARIANITE"),
    ("sBanettiteDesc", "Banette", "Mega Banette", "ITEM_BANETTITE"),
    ("sAbsoliteDesc", "Absol", "Mega Absol", "ITEM_ABSOLITE"),
    ("sGlalititeDesc", "Glalie", "Mega Glalie", "ITEM_GLALITITE"),
    ("sSalamenciteDesc", "Salamence", "Mega Salamence", "ITEM_SALAMENCITE"),
    ("sMetagrossiteDesc", "Metagross", "Mega Metagross", "ITEM_METAGROSSITE"),
    ("sLatiasiteDesc", "Latias", "Mega Latias", "ITEM_LATIASITE"),
    ("sLatiositeDesc", "Latios", "Mega Latios", "ITEM_LATIOSITE"),
]

# Linhas novas por identificador: "{Base} vira" / "{Mega}."
NEW_LINES = {ident: [base + " vira", mega + "."]
             for ident, base, mega, _item in EXPECTED}
NEW_TEXT_C = {ident: "%s\\n%s." % (base + " vira", mega)
              for ident, base, mega, _item in EXPECTED}

OLD_RE = re.compile(
    r'^static const u8 (s\w+Desc)\[\] = _\("Uma Mega Stone que\\npermite megaevoluir\\n'
    r'em batalha\."\);$',
    re.M)
# Qualquer descricao de pedra Mega (corpo capturado para validar
# linha a linha contra o esperado de cada identificador).
DESC_RE = re.compile(
    r'^static const u8 (s\w+Desc)\[\] = _\("([^"]*)"\);$',
    re.M)
TABLE_RE = re.compile(
    r"\{\s*(ITEM_\w+),\s*(SPECIES_\w+),\s*(SPECIES_\w+)\s*\}")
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


def display_name(species_const):
    """SPECIES_KANGASKHAN -> Kangaskhan; SPECIES_CHARIZARD -> Charizard."""
    return species_const[len("SPECIES_"):].replace("_", " ").title()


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


def check_mega_table(repo):
    """Confere o EXPECTED contra gMegaEvolutionTable em src/pokemon.c.
    Devolve nada; aborta se divergir."""
    try:
        text = read_bytes(repo + "/" + POKEMON_REL).decode("utf-8")
    except OSError:
        fail("src/pokemon.c nao existe na arvore")
    m = re.search(r"gMegaEvolutionTable\[\]\s*=\s*\{(.*?)\};", text, re.S)
    if not m:
        fail("gMegaEvolutionTable nao encontrada em src/pokemon.c")
    table = {item: base for item, base, _mega
             in TABLE_RE.findall(m.group(1))}
    if len(table) != 40:
        fail("gMegaEvolutionTable com %d entradas (esperava 40)"
             % len(table))
    for ident, base, _mega, item in EXPECTED:
        if item not in table:
            fail("item %s (%s) ausente da gMegaEvolutionTable" % (item, ident))
        if display_name(table[item]) != base:
            fail("item %s mapeia para %s (esperava %s)"
                 % (item, display_name(table[item]), base))
    print("tabela da Mega conferida: 40/40 itens -> especie esperada")


def measure_new(width):
    """Mede as 40 descricoes novas; aborta se alguma passar do teto.
    Devolve dict ident -> [px L1, px L2] e o pior (ident, px)."""
    measured = {}
    worst = None
    for ident, _base, _mega, _item in EXPECTED:
        lines = NEW_LINES[ident]
        if len(lines) > MAX_LINES:
            fail("descricao nova de %s tem %d linhas (maximo %d)"
                 % (ident, len(lines), MAX_LINES))
        ws = [width(line) for line in lines]
        for line, w in zip(lines, ws):
            if w > MAX_PX:
                fail("linha nova %r (%s) tem %d px (limite %d)"
                     % (line, ident, w, MAX_PX))
        measured[ident] = ws
        if worst is None or max(ws) > worst[1]:
            worst = (ident, max(ws))
    return measured, worst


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
    check_mega_table(repo)
    measured, worst = measure_new(width)
    print("descricoes novas medidas: 40, 2 linhas cada, pior %d px (%s)"
          % (worst[1], worst[0]))

    # --- estado atual: descricoes antigas x novas, marcadores ---
    old_found = [(m.group(1), m.start(), m.end())
                 for m in OLD_RE.finditer(text)]
    # Todas as descricoes de pedra Mega presentes no arquivo.
    all_desc = [(m.group(1), m.group(2), m.start(), m.end())
                for m in DESC_RE.finditer(text)]
    expected_idents = [ident for ident, _b, _m, _i in EXPECTED]
    expected_by_ident = {ident: (base, mega)
                         for ident, base, mega, _i in EXPECTED}
    new_found = []
    for ident, body, start, end in all_desc:
        if ident not in expected_by_ident:
            continue
        lines = body.split("\\n")
        if lines == NEW_LINES[ident]:
            new_found.append((ident, start, end))
    marker_count = text.count(MARKER)
    marker172_count = text.count(MARKER_172)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER, marker_count))
    if marker172_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER_172, marker172_count))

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
        print("SKIP: fix das descricoes Mega 1.7.3 ja aplicado "
              "(marcador presente, 40 descricoes novas, pior %d px)"
              % worst[1])
        return 0

    # Marcador de 173 ausente: o fix esta pendente; o estado antigo
    # tem que ser exatamente o do M-01 (40 descricoes, identificadores
    # esperados, na ordem, marcador de 172 presente 1x).
    if new_found:
        fail("estado parcial: marcador ausente mas %d descricoes ja "
             "estao no texto novo (ex.: %s)"
             % (len(new_found), new_found[0][0]))
    if marker172_count != 1:
        fail("marcador %s ocorre %d vezes (esperava 1: a arvore nao "
             "esta no estado do M-01 da 1.7.2)" % (MARKER_172, marker172_count))
    if len(old_found) != 40:
        fail("descricoes antigas: %d (esperava 40) — estado diferente "
             "do M-01 da 1.7.2" % len(old_found))
    found_idents = [ident for ident, _s, _e in old_found]
    if found_idents != expected_idents:
        fail("identificadores das descricoes antigas diferem dos 40 "
             "esperados: faltam %s; sobram %s"
             % (sorted(set(expected_idents) - set(found_idents)),
                sorted(set(found_idents) - set(expected_idents))))

    # --- tabela antes/depois (medida) ---
    print("descricoes antigas: 40 (texto unico do M-01, 3 linhas, "
          "99/103/58 px)")
    print("descricoes novas: 40, 2 linhas cada, pior %d px (%s)"
          % (worst[1], worst[0]))
    for ident, base, mega, _item in EXPECTED:
        ws = measured[ident]
        print("  %-22s %-11s -> %-16s  L1 %3d px / L2 %3d px"
              % (ident, base, mega, ws[0], ws[1]))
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
    for ident, start, end in sorted(old_found, key=lambda t: t[1], reverse=True):
        replacement = ('static const u8 %s[] = _("%s");'
                       % (ident, NEW_TEXT_C[ident]))
        new_text = new_text[:start] + replacement + new_text[end:]
    # Marcador (comentario) imediatamente antes da primeira descricao
    # (depois da linha do marcador de 172, que fica).
    first_start = old_found[0][1]
    marker_line = ("// %s: fix da 1.7.3 — decisao do Eduardo (2026-12-10): "
                   "cada descricao de Mega Stone diz qual Pokemon a pedra "
                   "megaevolui, com o nome dele (\"{Base} vira / Mega "
                   "{Base}.\"); 2 linhas, pior 90 px (teto 109 px, caixa "
                   "da Mochila so mostra 2 linhas). O formato \"Evolui {X} "
                   "para Mega {X}.\" nao cabe: \"para Mega Kangaskhan.\" tem "
                   "116 px. \"em batalha\" sai por falta de espaco.\n"
                   % MARKER)
    new_text = new_text[:first_start] + marker_line + new_text[first_start:]

    # --- auto-verificacao antes de escrever ---
    new_found_after = []
    for m in DESC_RE.finditer(new_text):
        ident, body = m.group(1), m.group(2)
        if ident in expected_by_ident and body.split("\\n") == NEW_LINES[ident]:
            new_found_after.append((ident, m.start(), m.end()))
    old_after = list(OLD_RE.finditer(new_text))
    if len(new_found_after) != 40 or old_after:
        fail("auto-verificacao: %d novas / %d antigas apos a reescrita"
             % (len(new_found_after), len(old_after)))
    if sorted(i for i, _s, _e in new_found_after) != sorted(expected_idents):
        fail("auto-verificacao: identificadores apos a reescrita "
             "diferem dos 40 esperados")
    if new_text.count(MARKER) != 1 or new_text.count(MARKER_172) != 1:
        fail("auto-verificacao: marcadores != 1 apos a reescrita")
    # Round-trip: tirar o marcador de 173 e voltar as 40 linhas ao
    # texto antigo tem que reproduzir o original byte a byte.
    roundtrip = new_text.replace(marker_line, "", 1)
    for ident, _base, _mega, _item in EXPECTED:
        old_line = ('static const u8 %s[] = _("%s");' % (ident, OLD_TEXT_C))
        new_line = ('static const u8 %s[] = _("%s");'
                    % (ident, NEW_TEXT_C[ident]))
        if roundtrip.count(new_line) != 1:
            fail("auto-verificacao: linha nova de %s != 1 no round-trip"
                 % ident)
        roundtrip = roundtrip.replace(new_line, old_line, 1)
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(desc_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (40 descricoes reescritas, 2 linhas, pior %d px)"
          % (DESC_REL, worst[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
