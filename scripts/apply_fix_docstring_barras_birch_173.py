#!/usr/bin/env python3
r"""Correcao D-173-014 (BAIXO) -- docstring do fix das barras do Birch (F1-08).

O que estava errado (dossie F1-08): so documentacao -- o codigo do fix
esta certo. Em apply_fix_bug2_barras_birch_173.py:
1. A docstring cita Task_NewGameBirchSpeech_Init em "~line 1237" e o
   caminho de volta em "~line 1877"; no pin sao 1297 e 1919.
2. "Espelha o caminho de volta" e impreciso: o fix ACRESCENTA resets
   de BG3 (BG3CNT/HOFS/VOFS, que o caminho de volta nao reseta) e
   OMITE ResetBgsAndClearDma3BusyFlags(0) + InitBgsFromTemplates(...)
   que o caminho de volta faz. A omissao e CORRETA e NECESSARIA:
   ResetBgs() zera as configs de BG armazenadas (gflib/bg.c:299), e
   sem o InitBgsFromTemplates seguinte o ShowBg(1) do fim do Init
   restauraria BG1CNT = 0 (mapBase 0) em vez do template do menu
   (mapBase 7) -- o fundo do Birch (map.bin em BG_SCREEN_ADDR(7)) nao
   apareceria. O fix faz certo; so a palavra "espelha" vende uma
   igualdade que nao existe.

O que faz (correcao no script gerador, nao na arvore): em
scripts/apply_fix_bug2_barras_birch_173.py:
  * "~line 1237" -> "~line 1297 (pin)";
  * "~line 1877" -> "~line 1919 (pin)";
  * "This fix mirrors that path in the Init function." (docstring) e
    "Espelha o caminho de volta" (comentario do bloco NEW_BLOCK) ->
    texto preciso com as duas diferencas intencionais (reseta tambem
    o BG3; nao chama ResetBgsAndClearDma3BusyFlags/InitBgsFromTemplates
    porque o Init precisa manter a config de BG1 do menu, mapBase 7).

Uso: apply_fix_docstring_barras_birch_173.py [--repo DIR] [--check] [--dry-run]
  --repo: raiz do repositorio do projeto (o que contem scripts/).
Disciplina: fail-high (ancora fora do esperado aborta sem escrever),
idempotente (2a = SKIP), --dry-run de verdade, round-trip antes de
escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D173014_173"

BIRCH_REL = "scripts/apply_fix_bug2_barras_birch_173.py"

EDITS = [
    # 1. Numero da linha do Init.
    ("(src/main_menu.c, ~line 1237)",
     "(src/main_menu.c, ~line 1297 (pin))"),
    # 2. Numero da linha do caminho de volta.
    ("(``CB2_NewGameBirchSpeech_ReturnFromNamingScreen``, ~line 1877)",
     "(``CB2_NewGameBirchSpeech_ReturnFromNamingScreen``, ~line 1919 (pin))"),
    # 3. Docstring: "mirrors" -> texto preciso.
    ("    ``ResetPaletteFade()`` -- and renders correctly. This fix mirrors\n"
     "    that path in the Init function.\n",
     "    ``ResetPaletteFade()`` -- and renders correctly. This fix follows\n"
     "    that path in the Init function, with two intentional differences:\n"
     "    it also resets BG3, and it does not call\n"
     "    ``ResetBgsAndClearDma3BusyFlags``/``InitBgsFromTemplates`` because\n"
     "    Init must keep the menu BG1 config (mapBase 7). %s\n" % MARKER),
    # 4. Comentario do NEW_BLOCK: "Espelha" -> texto preciso.
    ('    "    // cima do fundo certo do Birch (que vive no BG1: map.bin na\\n"\n'
     '    "    // base 7 + shadow gfx no charbase 0). Espelha o caminho de\\n"\n'
     '    "    // volta da tela de nome\\n"\n'
     '    "    // (CB2_NewGameBirchSpeech_ReturnFromNamingScreen), que ja\\n"\n'
     '    "    // faz esta limpeza e por isso renderiza certo. Os ShowBg(0)\\n"\n',
     '    "    // cima do fundo certo do Birch (que vive no BG1: map.bin na\\n"\n'
     '    "    // base 7 + shadow gfx no charbase 0). Segue o caminho de\\n"\n'
     '    "    // volta da tela de nome\\n"\n'
     '    "    // (CB2_NewGameBirchSpeech_ReturnFromNamingScreen), com duas\\n"\n'
     '    "    // diferencas intencionais: reseta tambem o BG3, e nao chama\\n"\n'
     '    "    // ResetBgsAndClearDma3BusyFlags/InitBgsFromTemplates porque o\\n"\n'
     '    "    // Init precisa manter a config de BG1 do menu (mapBase 7).\\n"\n'
     '    "    // Os ShowBg(0)\\n"\n'),
]


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError:
        fail("arquivo nao existe: %s" % path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % path)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % path)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def state(repo):
    text = read_text(repo + "/" + BIRCH_REL)
    aplicado = (
        text.count(MARKER) == 1
        and all(text.count(new) == 1 for _, new in EDITS)
        and all(text.count(old) == 0 for old, _ in EDITS)
    )
    pendente = (
        text.count(MARKER) == 0
        and all(text.count(old) == 1 for old, _ in EDITS)
        and all(text.count(new) == 0 for _, new in EDITS)
    )
    return aplicado, pendente, text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do repositorio do projeto (contem scripts/)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, text = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-173-014 ja aplicado (docstring das barras do Birch)")
            return 0
        if pendente:
            print("CHECK: pendente (docstring com linhas 1237/1877 e 'espelha')")
            return 1
        fail("estado parcial em %s" % BIRCH_REL)
        return 1

    if aplicado:
        print("SKIP: D-173-014 ja aplicado (docstring das barras do Birch)")
        return 0
    if not pendente:
        fail("estado parcial: esperava as 4 ancoras antigas 1x cada em "
             "%s -- nada escrito" % BIRCH_REL)

    print("mudanca: docstring 1237->1297 (pin), 1877->1919 (pin), 'espelha' "
          "-> diferencas intencionais (2 sitios)")
    print("sha256 antes (%s): %s" % (BIRCH_REL, sha256(repo + "/" + BIRCH_REL)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_text = text
    for old, new in EDITS:
        new_text = new_text.replace(old, new, 1)

    # Auto-verificacao antes de escrever.
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    for _, new in EDITS:
        if new_text.count(new) != 1:
            fail("auto-verificacao: texto novo != 1 apos a edicao: %r"
                 % new[:40])
    for old, _ in EDITS:
        if old in new_text:
            fail("auto-verificacao: texto antigo restou: %r" % old[:40])
    # Round-trip: reverter reproduz o original.
    rt = new_text
    for old, new in EDITS:
        rt = rt.replace(new, old, 1)
    if rt != text:
        fail("auto-verificacao: round-trip divergiu em %s" % BIRCH_REL)

    with open(repo + "/" + BIRCH_REL, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois (%s): %s" % (BIRCH_REL, sha256(repo + "/" + BIRCH_REL)))
    print("APLICADO: D-173-014 -- docstring das barras do Birch")
    return 0


if __name__ == "__main__":
    sys.exit(main())
