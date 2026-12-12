#!/usr/bin/env python3
r"""Correcao D-19-002 (ALTO) -- 3 sitios com SHINY_ODDS como otId.

O que estava errado (dossie D-19-002, FN-03): os 3 sitios passam
SHINY_ODDS (8) como otId -- truque que, sob o limiar fixo 8, dava
shinyValue 8, nao-shiny (8 < 8 falso). Sob o limiar dinamico da Q10
(minimo 16) 8 < 16 e SEMPRE verdade: Charmander do intro, previews
dos 9 iniciais e a Pokedex inteira rendem com paleta shiny. Nao e
introduzido pela Q10 (vem do wiring 1.5), mas a Q10 muda o
comportamento de "nunca shiny" para "sempre shiny".

O que faz: troca o otId SHINY_ODDS por 0x00600000 nos 3 sitios,
mantendo a personality: fold 0x60 = 96; 96 < 96 e falso em qualquer
opcao/combo (teto do limiar: 64 + 32 de combo). Ressalva: Unown/Spinda
usam personalidade do save -- shinyValue e 96 ^ fold(pers), que so
cai abaixo de 16 se fold(pers) estiver em [96,111] (~16/65536,
residual desprezivel, mesma classe de risco do truque antigo).

ATENCAO -- numeros de linha divergem entre pin e arvore encadeada
(frente 1: main_menu.c:1759, starter_choose.c:1026, pokedex.c:5051;
frente 5: :2010, :633, :4962). Por isso a ancora e o TEXTO da
chamada, nao a linha: cada arquivo tem de ter exatamente 1
ocorrencia da chamada (fail-high). Verificado no pin ff218fc:
  - src/main_menu.c: CreateMonPicSprite_Affine(SPECIES_LOTAD, SHINY_ODDS, 0, ...)
    (na arvore encadeada o fix do Birch troca LOTAD por CHARMANDER);
  - src/starter_choose.c: CreateMonPicSprite_Affine(species, SHINY_ODDS, 0, ...);
  - src/pokedex.c: CreateMonPicSprite_HandleDeoxys(nationalNum, SHINY_ODDS,
    GetPokedexMonPersonality(nationalNum), TRUE, x, y, paletteSlot, 0xFFFF);

Variante para a arvore encadeada (VERIFICACAO-FIXES-19.md §5.2): o
3o sitio NAO existe como SHINY_ODDS na arvore -- a 1.5.1 trocou o
otId por 0 (starter_choose.c:1044, `CreateMonPicSprite_Affine(species,
0, 0, ...)`), e otId 0 e PIOR: shinyValue 0 < qualquer limiar, o
preview do inicial e sempre shiny. A ancora desse sitio passa a
`CreateMonPicSprite_Affine(species, 0, 0,` -> `... 0x00600000, 0,`
(mesmo valor dos outros 2 sitios; shinyValue 96, nunca shiny).
Guarda/auto-verificacao: starter_choose.c contem SHINY_ODDS 1x num
COMENTARIO (linha 1039, "menor que SHINY_ODDS (8)"), que fica --
por isso o esperado apos aplicar e 1 ocorrencia nesse arquivo
(sempre o comentario) e 0 nos outros 2; a guarda de pendente exige
a ocorrencia do comentario 1x, sem enfraquecer o fail-high dos
outros 2 sitios (la, a unica ocorrencia tem de ser a chamada).

Uso: apply_fix_shiny_otid_19.py [--repo DIR] [--check] [--dry-run]
Posicao na cadeia: 1.9, depois da Q10 (fim do bloco 1.9, antes do
Compile) -- os 3 arquivos ja passaram por todos os rewrites
anteriores e a ancora e estavel. Nao gera BPS, nao sobe nada.
Disciplina (padrao F1-F6/C1/C2): fail-high, idempotente (2a = SKIP),
--dry-run de verdade, round-trip antes de escrever.
"""

import argparse
import hashlib
import sys

MARKER = "EDU_FIX_D19002_19"
NEW_OTID = "0x00600000"

# (arquivo, ancora exata da chamada, substituicao)
EDITS = [
    ("src/main_menu.c",
     "CreateMonPicSprite_Affine(SPECIES_CHARMANDER, SHINY_ODDS, 0,",
     "CreateMonPicSprite_Affine(SPECIES_CHARMANDER, 0x00600000, 0, /* %s: D-19-002 - otId 8 era sempre shiny sob o limiar dinamico (min. 16). */" % MARKER),
    ("src/starter_choose.c",
     "CreateMonPicSprite_Affine(species, 0, 0,",
     "CreateMonPicSprite_Affine(species, 0x00600000, 0, /* %s: D-19-002 - otId 0 era sempre shiny (shinyValue 0 < qualquer limiar); a 1.5.1 trocou o otId 8 por 0. */" % MARKER),
    ("src/pokedex.c",
     "CreateMonPicSprite_HandleDeoxys(nationalNum, SHINY_ODDS,",
     "CreateMonPicSprite_HandleDeoxys(nationalNum, 0x00600000, /* %s: D-19-002 - otId 8 era sempre shiny sob o limiar dinamico (min. 16). */" % MARKER),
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
    texts = {}
    for rel, _old, _new in EDITS:
        texts[rel] = read_text(repo + "/" + rel)
    aplicado = all(
        texts[rel].count(new) == 1 and texts[rel].count(old) == 0
        for rel, old, new in EDITS)
    pendente = all(
        texts[rel].count(old) == 1 and texts[rel].count(new) == 0
        for rel, old, new in EDITS)
    # Guarda extra: SHINY_ODDS como otId nao pode aparecer 2x no arquivo.
    # Em starter_choose.c a unica ocorrencia e o comentario da linha
    # 1039 ("menor que SHINY_ODDS (8)") -- a chamada ja usa otId 0 --
    # por isso a guarda exige tambem o comentario 1x: se o comentario
    # sumir ou se houver uma 2a ocorrencia (chamada com SHINY_ODDS),
    # pendente vira False (fail-high). Nos outros 2 arquivos a unica
    # ocorrencia tem de ser a chamada (ancora).
    for rel, old, _new in EDITS:
        if texts[rel].count("SHINY_ODDS") != 1 and not aplicado:
            pendente = False
    if texts["src/starter_choose.c"].count("menor que SHINY_ODDS (8)") != 1 and not aplicado:
        pendente = False
    return aplicado, pendente, texts


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, texts = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-19-002 ja aplicado (otId 0x00600000 nos 3 sitios)")
            return 0
        if pendente:
            print("CHECK: pendente (otId SHINY_ODDS em 2 sitios, otId 0 no "
                  "preview do inicial)")
            return 1
        fail("estado parcial: ancoras otId fora do esperado")
        return 1

    if aplicado:
        print("SKIP: D-19-002 ja aplicado (otId 0x00600000 nos 3 sitios)")
        return 0
    if not pendente:
        fail("estado parcial: cada arquivo tem de ter exatamente 1 "
             "ocorrencia da chamada (SHINY_ODDS em main_menu.c/pokedex.c, "
             "otId 0 em starter_choose.c) -- nada escrito")

    for rel, _old, _new in EDITS:
        print("sha256 antes (%s): %s" % (rel, sha256(repo + "/" + rel)))
    print("mudanca: otId SHINY_ODDS/0 -> 0x00600000 (3 sitios)")
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_texts = {}
    for rel, old, new in EDITS:
        text = texts[rel]
        if text.count(old) != 1:
            fail("auto-verificacao: ancora em %s ocorre %d vezes "
                 "(esperava 1)" % (rel, text.count(old)))
        new_texts[rel] = text.replace(old, new, 1)

    # SHINY_ODDS apos aplicar: 0 nos 2 arquivos da chamada, 1 em
    # starter_choose.c -- sempre o comentario da linha 1039, que fica.
    SHINY_ODDS_AFTER = {"src/main_menu.c": 0,
                        "src/starter_choose.c": 1,
                        "src/pokedex.c": 0}
    for rel, old, new in EDITS:
        if new_texts[rel].count(new) != 1:
            fail("auto-verificacao: texto novo != 1 em %s" % rel)
        if new_texts[rel].count(old) != 0:
            fail("auto-verificacao: texto antigo restou em %s" % rel)
        if new_texts[rel].count("SHINY_ODDS") != SHINY_ODDS_AFTER[rel]:
            fail("auto-verificacao: SHINY_ODDS ocorre %d vezes em %s "
                 "(esperava %d)"
                 % (new_texts[rel].count("SHINY_ODDS"), rel,
                    SHINY_ODDS_AFTER[rel]))
        if (rel == "src/starter_choose.c"
                and new_texts[rel].count("menor que SHINY_ODDS (8)") != 1):
            fail("auto-verificacao: comentario SHINY_ODDS (linha 1039) "
                 "sumiu ou mudou em %s" % rel)
        if new_texts[rel].replace(new, old, 1) != texts[rel]:
            fail("auto-verificacao: round-trip divergiu em %s" % rel)

    for rel, text in new_texts.items():
        with open(repo + "/" + rel, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    for rel, _old, _new in EDITS:
        print("sha256 depois (%s): %s" % (rel, sha256(repo + "/" + rel)))
    print("APLICADO: D-19-002 -- otId 0x00600000 nos 3 sitios (sprites nao-shiny)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
