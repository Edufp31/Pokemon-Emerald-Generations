#!/usr/bin/env python3
r"""Q10 da 1.9 -- limiar de shiny dinamico nos 2 sitios restantes.

Contexto
--------
O jogo tem limiar de shiny dinamico: ``GetShinyOddsThreshold()``
(static em src/pokemon.c -- opcao do menu 1/4096, 1/2048 ou 1/1024
+ bonus de catch-combo) e o predicado canonico
``IsShinyOtIdPersonality(otId, personality)`` (src/pokemon.c,
declarado em include/pokemon.h), ja usado na criacao de mons, na
estrela dourada do grupo, no Resumo, em ``gBattleResults`` e na C2
das conquistas. O shiny e derivado, nao guardado: muda se a opcao/combo mudar (D-19-008, Q2).
Dois sitios ainda usavam o literal ``SHINY_ODDS``
(8) e divergiam do limiar dinamico: um shiny forcado/ajustado pela
opcao podia nao brilhar na batalha, e o gatilho "Primeiro Shiny"
da C1 podia nao disparar para um shiny que a C2 conta.

O que faz (2 sitios, 2 edicoes)
--------------------------------
1. ``src/battle_anim_throw.c``, ``TryShinyAnimation``:
   ``if (shinyValue < SHINY_ODDS)`` vira
   ``if (IsShinyOtIdPersonality(otId, personality))``.
   ``shinyValue`` so era usada na atribuicao e nessa condicao, por
   isso a atribuicao e a declaracao sao removidas junto (evita
   warning de variavel nao usada; o Makefile usa ``-Werror``).
   ``otId`` e ``personality`` continuam existindo e sendo usadas.
   A ancora e so o bloco condicao+atribuicao: o hook da C1
   (``Achievements_OnShinyEncounter();`` dentro do ``if (isShiny)``)
   fica fora da ancora, entao o script aplica limpo tanto na
   arvore sem C1 (cadeia F1-F5) quanto na arvore com C1 (cadeia
   C1+C2).
2. ``src/wild_encounter_ow.c``, ``ComputePlayerShinyOdds``:
   ``return GET_SHINY_VALUE(otId, personality) < SHINY_ODDS;`` vira
   ``return IsShinyOtIdPersonality(otId, personality);``.

Visibilidade de ``IsShinyOtIdPersonality`` (verificado, nao
inventado): nenhum dos dois arquivos inclui "pokemon.h" direto,
mas os dois incluem "global.h" (primeiro include nos dois), e
``include/global.h:587`` inclui "pokemon.h", que declara o
predicado (``include/pokemon.h:534``). Nao e preciso nenhum include
novo -- nao ha 3a edicao. Prova extra: os dois arquivos ja usam
``GetMonData`` (declarado em pokemon.h) e wild_encounter_ow.c ja
usa ``IsMonShiny`` (definido em src/pokemon.c:6803; usado em src/wild_encounter_ow.c:2279/2340).

Fora do escopo (nao tocado): ``src/main_menu.c:1759`` e
``src/pokedex.c:5051`` (passam SHINY_ODDS como argumento de
criacao de sprite, cosmetico), ``src/starter_choose.c:1026`` (preview, otId 8, personality 0,
forcado nao-shiny sob o limiar fixo) e ``src/pokemon.c`` (ja dinamico).

Uso:
  python3 apply_q10_shiny_threshold_19.py [--repo DIR] [--check] [--dry-run]

Disciplina (padrao F1-F6/C1/C2): fail-high (ancora fora do esperado
aborta sem escrever), idempotente (2a aplicacao = SKIP), sem
marcador proprio (o estado e detectado pelas proprias linhas novas
e antigas), round-trip antes de escrever (o texto reconstruido tem
que ser igual ao texto escrito).
"""

import argparse
import hashlib
import os
import sys

# (arquivo, ancora exata, substituicao exata, n. esperado da ancora)
EDITS = [
    # Sitio 1a: declaracao de shinyValue some (so era usada em 1b).
    ("src/battle_anim_throw.c",
     "    u32 otId, personality;\n"
     "    u32 shinyValue;\n"
     "    u8 taskCirc, taskDgnl;\n",
     "    u32 otId, personality;\n"
     "    u8 taskCirc, taskDgnl;\n",
     1),
    # Sitio 1b: atribuicao some + condicao passa a usar o predicado
    # canonico. Ancora fora do hook da C1 (que fica no if (isShiny)
    # abaixo), por isso aplica igual com e sem C1.
    ("src/battle_anim_throw.c",
     "        shinyValue = GET_SHINY_VALUE(otId, personality);\n"
     "        if (shinyValue < SHINY_ODDS)\n",
     "        if (IsShinyOtIdPersonality(otId, personality))\n",
     1),
    # Sitio 2: ComputePlayerShinyOdds passa a usar o predicado canonico.
    ("src/wild_encounter_ow.c",
     "    return GET_SHINY_VALUE(otId, personality) < SHINY_ODDS;\n",
     "    return IsShinyOtIdPersonality(otId, personality);\n",
     1),
]

# (arquivo, texto que so existe depois de aplicado, n. esperado)
APPLIED_SIGNS = [
    ("src/battle_anim_throw.c",
     "        if (IsShinyOtIdPersonality(otId, personality))\n", 1),
    ("src/battle_anim_throw.c",
     "    u32 otId, personality;\n    u8 taskCirc, taskDgnl;\n", 1),
    ("src/wild_encounter_ow.c",
     "    return IsShinyOtIdPersonality(otId, personality);\n", 1),
]

# (arquivo, texto que so existe antes de aplicado, n. esperado)
PRISTINE_SIGNS = [
    ("src/battle_anim_throw.c",
     "    u32 shinyValue;\n", 1),
    ("src/battle_anim_throw.c",
     "        shinyValue = GET_SHINY_VALUE(otId, personality);\n", 1),
    ("src/battle_anim_throw.c",
     "        if (shinyValue < SHINY_ODDS)\n", 1),
    ("src/wild_encounter_ow.c",
     "    return GET_SHINY_VALUE(otId, personality) < SHINY_ODDS;\n", 1),
]

# Textos que nao podem restar depois de aplicado (o literal some dos
# 2 sitios; SHINY_ODDS continua existindo em pokemon.c e nos sitios
# fora do escopo, mas nao nestes 2 arquivos).
GONE_AFTER_APPLY = [
    ("src/battle_anim_throw.c", "SHINY_ODDS", 0),
    ("src/battle_anim_throw.c", "shinyValue", 0),
    ("src/wild_encounter_ow.c", "SHINY_ODDS", 0),
]

FILES = sorted({rel for rel, _a, _n, _c in EDITS})


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    if not os.path.exists(path):
        fail("arquivo nao existe: " + path)
    with open(path, "rb") as f:
        return f.read()


def sha256(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def state(repo):
    """Devolve (aplicado, pendente, detalhe)."""
    texts = {}
    for rel in FILES:
        texts[rel] = read_bytes(os.path.join(repo, rel)).decode("utf-8")
    applied = all(texts[rel].count(sign) == n
                  for rel, sign, n in APPLIED_SIGNS)
    applied = applied and all(texts[rel].count(sign) == n
                              for rel, sign, n in GONE_AFTER_APPLY)
    pristine = all(texts[rel].count(sign) == n
                   for rel, sign, n in PRISTINE_SIGNS)
    anchors_ok = all(texts[rel].count(anchor) == n
                     for rel, anchor, _n, n in EDITS)
    pendente = (pristine and anchors_ok
                and not any(texts[rel].count(sign) != 0
                            for rel, sign, _n in APPLIED_SIGNS))
    detail = ("applied_signs=%s pristine_signs=%s anchors_ok=%s"
              % (applied, pristine, anchors_ok))
    return applied, pendente, detail


def apply_text(text, rel):
    """Aplica as edicoes de um arquivo; fail-high se a ancora divergir."""
    for r, anchor, new, n in EDITS:
        if r != rel:
            continue
        found = text.count(anchor)
        if found != n:
            fail("%s: ancora %r encontrada %d vez(es), esperava %d"
                 % (rel, anchor[:60], found, n))
        text = text.replace(anchor, new, 1) if n == 1 else text.replace(anchor, new)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    # D-19-015 (pre-condicao): a Q10 depende de GetShinyOddsThreshold
    # (static em src/pokemon.c, do wiring de settings da 1.5). No pin
    # o predicado e literal (SHINY_ODDS 8) e a funcao nao existe; sem
    # ela a Q10 e a C2 falham em silencio. Abortar se ausente.
    _pokemon_c = read_bytes(os.path.join(repo, "src/pokemon.c")).decode("utf-8")
    if "GetShinyOddsThreshold" not in _pokemon_c:
        fail("pre-condicao D-19-015: GetShinyOddsThreshold nao existe em "
             "src/pokemon.c (wiring de settings 1.5 ausente) -- a Q10 "
             "depende do limiar dinamico; abortar")

    aplicado, pendente, detail = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: Q10 ja aplicada (predicado canonico nos 2 sitios, "
                  "SHINY_ODDS/shinyValue fora deles)")
            return 0
        if pendente:
            print("CHECK: pendente (3 ancoras intactas, 2 sitios com "
                  "SHINY_ODDS literal)")
            return 1
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    if aplicado:
        print("SKIP: Q10 ja aplicada (predicado canonico nos 2 sitios, "
              "SHINY_ODDS/shinyValue fora deles)")
        return 0
    if not pendente:
        print("FAIL: estado parcial: " + detail, file=sys.stderr)
        return 1

    before = {rel: sha256(os.path.join(repo, rel)) for rel in FILES}
    print("mudanca: TryShinyAnimation passa a IsShinyOtIdPersonality "
          "(+ remove shinyValue, sem outro uso) e ComputePlayerShinyOdds "
          "passa a IsShinyOtIdPersonality")
    for rel in FILES:
        print("sha256 antes (%s): %s" % (rel, before[rel]))

    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    for rel in FILES:
        path = os.path.join(repo, rel)
        text = read_bytes(path).decode("utf-8")
        new_text = apply_text(text, rel)
        # Round-trip: reconstruir a partir do original tem que dar o mesmo.
        if apply_text(text, rel) != new_text:
            fail("%s: round-trip divergiu" % rel)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(new_text)

    for rel in FILES:
        print("sha256 depois (%s): %s" % (rel, sha256(os.path.join(repo, rel))))
    print("APLICADO: Q10 (limiar de shiny dinamico nos 2 sitios)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
