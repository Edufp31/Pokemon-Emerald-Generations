#!/usr/bin/env python3
r"""Fly (1.7.3): mensagem de erro cortada no meio da frase na Party.

Why: na Party, Rayquaza -> FLY sem insignias mostra a mensagem de
erro do portao de insignia, mas a caixa so mostra as 2 primeiras
linhas e a frase para no meio ("Isto nao pode ser usado ate /
que uma nova") -- o resto ("INSIGNIA seja / obtida.") nunca
aparece (video do Eduardo, 2026-12-10 21:47 BRT).

Causa medida, nao adivinhada:

* A string e `gText_CantUseUntilNewBadge` (`src/strings.c:625`),
  4 linhas explicitas com `\n`:
      "Isto nao pode ser usado ate"   (146 px)
      "que uma nova"                  ( 66 px)
      "INSIGNIA seja"                 ( 74 px)
      "obtida.{PAUSE_UNTIL_PRESS}"    ( 37 px)
  O vanilla tinha 2 linhas ("This can't be used until a new /
  BADGE is obtained.", 153/95 px). A traducao PT expandiu para 4.
* A mensagem e exibida por `DisplayPartyMenuMessage` (que chama
  `PrintMessage`, `src/party_menu.c:3068`), na janela WIN_MSG --
  entrada 6 de `sGen16SinglePartyMenuWindowTemplate`
  (`{ .bg = 2, .tilemapLeft = 2, .tilemapTop = 15, .width = 26,
  .height = 4, ... }`): 4 tiles de altura = 2 linhas de texto
  FONT_NORMAL. O video confirma: exatamente 2 linhas visiveis.
* O impressor de texto (`AddTextPrinterParameterized2`, x=0, y=1)
  renderiza as linhas 3-4 abaixo da area visivel da janela (fora
  do tilemap 26x4) e o `{PAUSE_UNTIL_PRESS}` do fim continua
  esperando o A -- o jogador ve a frase cortada, aperta A achando
  que a mensagem acabou, e as linhas 3-4 nunca aparecem. Nao ha
  paginacao automatica para `\n`: paginar exigiria `\p`, que muda
  a UX (2 apertos de A em vez de 1).

O Fly em si esta certo e nao e tocado: a opcao FLY aparece no menu
da Party, e o portao dispara (`CursorCb_FieldMove`,
`src/party_menu.c:4259`): com "Exigir insignia" ligado, HM
(`fieldMove <= FIELD_MOVE_WATERFALL`) sem a insignia mostra esta
mensagem. `FIELD_MOVE_FLY` = 5, logo `FLAG_BADGE01_GET + 5` =
`FLAG_BADGE06_GET` (Feather, o requisito vanilla do Fly). O
Eduardo nao tem insignias, entao o erro e o comportamento
esperado -- so o texto estava cortado. (O caso "sem
localizacoes para voar" nem chega a ser testado aqui: o portao
de insignia dispara antes; o teste de aceitacao e a mensagem
completa aparecendo sem insignias.)

What it does (1 edit, 1 file)
------------------------------
``src/strings.c`` -- `gText_CantUseUntilNewBadge` volta ao formato
vanilla de 2 linhas, com o sentido completo preservado:

    "Isto nao pode ser usado\n"
    "ate ter uma nova INSIGNIA.{PAUSE_UNTIL_PRESS}"

Larguras medidas em tempo de execucao com a tabela de glifos da
propria arvore (`charmap.txt` + `gFontNormalLatinGlyphWidths` em
`src/fonts.c`, a mesma conta do impressor de FONT_NORMAL):

    "Isto nao pode ser usado"      125 px
    "ate ter uma nova INSIGNIA."   140 px

Limite adotado: 146 px -- a largura da linha 1 atual, comprovada
visivel no video da 1.7.3 (e abaixo dos 153 px da linha 1 vanilla,
que cabe no vanilla). A area de texto da janela e 26 tiles
(208 px) menos a moldura, ~192 px; as 2 linhas novas ficam com
margem de 52 px. Sem re-wrap: nenhuma linha chega perto do limite,
entao nada empurra conteudo para fora da janela.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * O span exato da string atual (4 linhas), com o SHA-256
    esperado -- qualquer diferenca aborta sem escrever. O span e
    identico nas duas arvores locais conferidas (tree-bug3 e a
    composicao 19b).
  * A string so e usada em `party_menu.c:4259`
    (`DisplayPartyMenuMessage(gText_CantUseUntilNewBadge, TRUE)`),
    exatamente uma vez na arvore.
  * A janela WIN_MSG da Party single e 26x4 tiles (2 linhas):
    a entrada `{ .bg = 2, .tilemapLeft = 2, .tilemapTop = 15,
    .width = 26, .height = 4, ... }` esta presente em
    `sGen16SinglePartyMenuWindowTemplate`.
  * As outras 3 strings da Party com o mesmo defeito de >2 linhas
    (`gText_MailTransferredFromMailbox`,
    `gText_PkmnHoldingItemCantHoldMail`, `gText_RemoveMailBeforeItem`)
    continuam intactas depois da edicao (spans conferidos por SHA)
    -- este script NAO as corrige; elas sao o mesmo defeito noutro
    contexto (CARTA) e ficam registradas no relatorio de
    verificacao para o Muzi principal decidir.
  * Todas as substituicoes sao calculadas em memoria primeiro;
    nada e escrito ate todas conferirem.

Usage: apply_fix_fly_msg_cortada_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors and measure the new lines, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: nenhum -- e um fix isolado em `src/strings.c`,
  sem ordem de cadeia com os outros fixes. Alvo: **1.7.4**
  (decisao do Eduardo, 2026-12-10 21:54 BRT: corrigir os 9 erros
  para a 1.7.4). O sufixo `_173` do nome/marcador vem da pasta de
  trabalho onde o fix nasceu; o conteudo vale para a 1.7.4.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

MARKER = "EDU_FIX_FLY_MSG_CORTADA_173"

TARGET = "src/strings.c"
PARTY_MENU = "src/party_menu.c"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"

# Limite de largura por linha (px, FONT_NORMAL): a linha 1 atual,
# comprovada visivel no video da 1.7.3 (146 px). Abaixo dos 153 px
# da linha 1 vanilla e com 52 px de margem para a area de texto
# da janela (~192 px).
MAX_LINE_PX = 146

OLD_SPAN = (
    "const u8 gText_CantUseUntilNewBadge[] = _(\n"
    '    "Isto nao pode ser usado ate\\n"\n'
    '    "que uma nova\\n"\n'
    '    "INSIGNIA seja\\n"\n'
    '    "obtida.{PAUSE_UNTIL_PRESS}");'
)
OLD_SPAN_SHA256 = (
    "ac89e882033e07959e02ae1b522bb8bccedceb32db62066dc917796a3da45c74"
)

NEW_LINES = [
    "Isto nao pode ser usado",
    "ate ter uma nova INSIGNIA.",
]

NEW_SPAN = (
    "const u8 gText_CantUseUntilNewBadge[] = _(\n"
    '    "Isto nao pode ser usado\\n"\n'
    '    "ate ter uma nova INSIGNIA.{PAUSE_UNTIL_PRESS}");'
)

# Outras strings da Party exibidas pela mesma janela de 2 linhas e
# com mais de 2 linhas: NAO corrigir aqui, so provar que nao mudam.
# (Spans extraidos com o mesmo padrao `const u8 IDENT[] = _(...)`.)
DO_NOT_TOUCH = {
    "gText_MailTransferredFromMailbox":
        "6794f924f697633e",
    "gText_PkmnHoldingItemCantHoldMail":
        "34082dfe966c00be",
    "gText_RemoveMailBeforeItem":
        "5658893596476e6d",
}

SPAN_RE_TMPL = r"const u8 {ident}\[\] = _\(\s*((?:\"(?:[^\"\\]|\\.)*\"\s*)+)\);"
CHARMAP_RE = re.compile(r"^'(.)'\s*=\s*([0-9A-Fa-f]{2})")
WIDTHS_RE = re.compile(r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)
WIN_MSG_ANCHOR = (
    "{ .bg = 2, .tilemapLeft = 2, .tilemapTop = 15, .width = 26, .height = 4, .paletteNum = 14, .baseBlock = 0x295 }"
)


def fail(msg: str) -> None:
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        fail(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def extract_span(text: str, ident: str) -> str | None:
    m = re.search(SPAN_RE_TMPL.format(ident=re.escape(ident)), text, re.S)
    return m.group(0) if m else None


def load_widths(root: Path):
    """Larguras de glifo da arvore: charmap.txt + src/fonts.c.
    Devolve funcao largura(str) -> px (soma das larguras dos glifos,
    mesma conta do impressor de FONT_NORMAL)."""
    try:
        charmap_text = (root / CHARMAP_REL).read_text(encoding="utf-8")
    except OSError:
        fail("charmap.txt nao existe na arvore")
    charmap: dict[str, int] = {}
    for line in charmap_text.splitlines():
        s = line.strip()
        if s.startswith("'\\''"):
            m2 = re.match(r"^'\\''\s*=\s*([0-9A-Fa-f]{2})", s)
            if m2:
                charmap["'"] = int(m2.group(1), 16)
            continue
        m = CHARMAP_RE.match(s)
        if m:
            charmap[m.group(1)] = int(m.group(2), 16)
    try:
        fonts_text = (root / FONTS_REL).read_text(encoding="utf-8")
    except OSError:
        fail("src/fonts.c nao existe na arvore")
    m = WIDTHS_RE.search(fonts_text)
    if not m:
        fail("gFontNormalLatinGlyphWidths nao encontrada em src/fonts.c")
    widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if len(widths) < 256:
        fail("tabela de larguras com %d entradas (esperava >= 256)"
             % len(widths))

    def width(s: str) -> int:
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


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)
    party_menu = read_text(root, PARTY_MENU)

    # --- preconditions ------------------------------------------------
    if WIN_MSG_ANCHOR not in party_menu:
        fail(
            "Precondition failed: WIN_MSG template (26x4 tiles) not "
            f"found in {PARTY_MENU} -- the party message window is "
            "not 2 lines tall in this tree")
    if party_menu.count(
            "DisplayPartyMenuMessage(gText_CantUseUntilNewBadge, TRUE);") != 1:
        fail(
            "Precondition failed: expected exactly one use of "
            "gText_CantUseUntilNewBadge (party_menu.c:4259, the field-"
            "move badge gate)")
    print("[OK] WIN_MSG is 26x4 tiles (2 lines) and the badge string "
          "is used exactly once (field-move badge gate)")

    # --- already applied / partial state ------------------------------
    if MARKER in content:
        if content.count(NEW_SPAN) == 1 and OLD_SPAN not in content:
            print("SKIP: Fly message fix already applied "
                  "(EDU_FIX_FLY_MSG_CORTADA_173 present, new 2-line "
                  "span in place)")
            return "SKIPPED"
        fail(
            "Partial/corrupt state: marker "
            f"{MARKER} present but the new 2-line span is not in "
            "place exactly once -- restore the tree and re-apply "
            "from a clean state")

    # --- anchor: exact old span, by SHA -------------------------------
    span = extract_span(content, "gText_CantUseUntilNewBadge")
    if span is None:
        fail("Patch safety check failed: gText_CantUseUntilNewBadge "
             f"not found in {TARGET}")
    if sha256_text(span) != OLD_SPAN_SHA256 or span != OLD_SPAN:
        fail(
            "Patch safety check failed: gText_CantUseUntilNewBadge "
            "span differs from the expected 4-line state "
            f"(sha256 {sha256_text(span)[:16]}..., expected "
            f"{OLD_SPAN_SHA256[:16]}...) -- the tree is not in the "
            "expected state")
    print("[OK] Old 4-line span matches exactly (sha256 "
          f"{OLD_SPAN_SHA256[:16]}...)")

    # --- battery: measure the new lines with the tree's font table ---
    width = load_widths(root)
    if len(NEW_LINES) != 2:
        fail("New message must have exactly 2 lines for the WIN_MSG "
             f"window, has {len(NEW_LINES)}")
    for line in NEW_LINES:
        w = width(line)
        print(f"[OK] {w:3d} px (<= {MAX_LINE_PX} px): {line!r}")
        if w > MAX_LINE_PX:
            fail(f"New line {line!r} measures {w} px, over the "
                 f"{MAX_LINE_PX} px limit proven visible in the "
                 "1.7.3 video")
    # The old lines 1-2, for the record (line 1 is the proven bound).
    old_lines = ["Isto nao pode ser usado ate", "que uma nova",
                 "INSIGNIA seja", "obtida."]
    print("[INFO] Old lines measured: " +
          ", ".join(f"{width(l)} px" for l in old_lines) +
          " (lines 3-4 never visible in the 2-line window)")

    patched = content.replace(OLD_SPAN, NEW_SPAN, 1)

    # --- post-conditions ----------------------------------------------
    if patched.count(NEW_SPAN) != 1 or OLD_SPAN in patched:
        fail("Post-condition failed: new span must occur exactly "
             "once and the old 4-line span must be gone")
    if patched.count(MARKER) != 0:
        fail("Post-condition failed: marker must not appear yet "
             "(it is added by this patch below)")
    patched = patched.replace(
        NEW_SPAN,
        NEW_SPAN + "\n// [" + MARKER + "] 2 linhas (era 4): a janela "
        "WIN_MSG da Party tem 4 tiles de altura = 2 linhas; as linhas "
        "3-4 da traducao antiga nunca apareciam e a frase parava no "
        "meio (\"que uma nova\").",
        1)
    if patched.count(MARKER) != 1:
        fail("Post-condition failed: fix marker must occur exactly "
             f"once, found {patched.count(MARKER)}")
    for ident, short_sha in DO_NOT_TOUCH.items():
        other = extract_span(patched, ident)
        if other is None or not sha256_text(other).startswith(short_sha):
            fail("Post-condition failed: sibling string "
                 f"{ident} changed or vanished -- this script must "
                 "not touch it")
    print("[OK] Sibling >2-line party strings untouched "
          "(MailTransferredFromMailbox, PkmnHoldingItemCantHoldMail, "
          "RemoveMailBeforeItem)")
    if patched.count("gText_CantUseUntilNewBadge") != 1:
        fail("Post-condition failed: identifier must occur exactly "
             "once in strings.c (the definition)")
    print("[OK] New 2-line span in place, old 4-line span gone")

    if dry_run:
        print("DRY-RUN OK: anchor + measurements pass; nothing was "
              "written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied Fly message fix (1.7.3): 1 file, 1 string "
          "(4 lines -> 2 lines, 125/140 px)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix Fly (1.7.3): the badge-gate error message is "
                    "cut off mid-sentence in the party menu because "
                    "the PT string has 4 lines and WIN_MSG is 2 lines "
                    "tall.")
    parser.add_argument("--repo", default=".",
                        help="path to the tree (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors and measure, write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
