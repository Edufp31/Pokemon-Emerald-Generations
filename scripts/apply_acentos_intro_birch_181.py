#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_acentos_intro_birch_181.py - Acentos da intro do Birch (1.8.1).

CONTEXTO (Eduardo, 2026-12-11 22:44 BRT): "Corrige a caixa alta +
acentos da intro do Birch". A caixa mista ja vem de
apply_caixa_mista_dialogos_181.py, mas ela nao inventa acento: os
acentos ambiguos da traducao antiga continuam faltando na intro
("Meu nome e Birch", "Este mundo e habitado", "Nos, humanos",
"as vezes", "misterios", "faco", "esta pronto", "propria",
"comecar"...). O passo de acentos da 1.8
(apply_texto_acentuado_strings_18.py) so troca palavras de um
dicionario seguro; e/e', nos/no's, as/a's, esta/esta' sao ambiguos
e ficaram de fora de proposito.

O QUE ESTE SCRIPT FAZ
Corrige a mao, linha a linha, TODOS os acentos que faltam em
data/text/birch_speech.inc inteiro (intro do Birch: boas-vindas,
discurso principal, menino/menina, dificuldade, nome e despedida),
na forma ja em caixa mista. Tabela fechada de 20 linhas exatas
(antes -> depois), sem regex de palavra solta: cada troca so vale
naquela linha, naquele contexto, onde a leitura e inequivoca.
- Mantem caixa mista, POKEMON em caixa alta, placeholders
  ({PLAYER}{KUN}) e escapes (\\n \\l \\p $) intactos.
- Inclui 1 correcao ortografica alem de acento, na mesma linha em
  que ela aparece: "estare" -> "estarei" (faltava o i).
- Largura: minuscula acentuada tem a mesma largura da base na
  fonte normal (e/e' 6px, a/a` 6px, o/o' 6px, c/c, 6px; medido em
  src/fonts.c + charmap.txt), entao nenhuma linha alarga, exceto
  "estarei" (+4px do i). Todas as linhas ficam <= 216 px (conferido
  na prova, RELATORIO-ACENTOS-INTRO.md).

ORDEM NA CADEIA: DEPOIS de apply_caixa_mista_dialogos_181.py (que
por sua vez entra depois de apply_texto_acentuado_strings_18.py,
passo 180), e antes do Compile. As ancoras abaixo sao as linhas
JA em caixa mista; rodar antes da caixa mista da erro explicito
sem escrever nada. Atencao para a 1.9: ancora sobre a intro do
Birch precisa da forma acentuada daqui.

STATE-AWARE / IDEMPOTENTE: cada linha ou esta na forma "antes"
(aplica), ou na forma "depois" (SKIPPED), ou em nenhuma das duas
(ERRO, nada e escrito). 2a execucao = SKIPPED.
Uso: --repo (padrao "."), --dry-run, --check.
"""

import argparse
import os
import sys

TARGET = os.path.join("data", "text", "birch_speech.inc")

# (antes pos-caixa-mista, depois acentuado) - conteudo exato do
# .string, sem as aspas. Revisado linha a linha contra o arquivo
# inteiro; linhas nao listadas ja estavam corretas.
REPLACEMENTS = [
    # gText_Birch_Welcome
    (r"Meu nome e Birch.\p",
     r"Meu nome é Birch.\p"),
    # gText_Birch_Pokemon
    (r"E assim que chamamos um\n",
     r"É assim que chamamos um\n"),
    # gText_Birch_MainSpeech
    (r"Este mundo e habitado por\n",
     r"Este mundo é habitado por\n"),
    (r"Nos, humanos, vivemos ao lado de\n",
     r"Nós, humanos, vivemos ao lado de\n"),
    (r"POKÉMON, as vezes como amigos e as\l",
     r"POKÉMON, às vezes como amigos e às\l"),
    (r"E, as vezes, nos nos unimos para\n",
     r"E, às vezes, nós nos unimos para\n"),
    (r"batalhar contra outros como nos.\p",
     r"batalhar contra outros como nós.\p"),
    (r"misterios sobre os POKÉMON.\p",
     r"mistérios sobre os POKÉMON.\p"),
    (r"Para desvendar os misterios dos\l",
     r"Para desvendar os mistérios dos\l"),
    (r"E isso que eu faco.\p",
     r"É isso que eu faço.\p"),
    # gText_Birch_AndYouAre
    (r"E você, quem e?$",
     r"E você, quem é?$"),
    # gText_Birch_BoyOrGirl
    (r"Você e um menino?\n",
     r"Você é um menino?\n"),
    # gText_Birch_AreYouSure_Normal (ja era caixa mista na 1.8)
    (r"Regras classicas de POKÉMON.$",
     r"Regras clássicas de POKÉMON.$"),
    # gText_Birch_WhatsYourName
    (r"Qual e o seu nome?$",
     r"Qual é o seu nome?$"),
    # gText_Birch_SoItsPlayer
    (r"Então você e {PLAYER}{KUN}?$",
     r"Então você é {PLAYER}{KUN}?$"),
    # gText_Birch_YourePlayer
    (r"Você e {PLAYER}{KUN}, que vai se mudar\n",
     r"Você é {PLAYER}{KUN}, que vai se mudar\n"),
    # gText_Birch_AreYouReady
    (r"Certo, esta pronto?\p",
     r"Certo, está pronto?\p"),
    (r"Sua propria aventura esta\n",
     r"Sua própria aventura está\n"),
    (r"prestes a comecar.\p",
     r"prestes a começar.\p"),
    (r"Bem, estare esperando por você\n",
     r"Bem, estarei esperando por você\n"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    dry = args.dry_run or args.check

    path = os.path.join(args.repo, TARGET)
    if not os.path.isfile(path):
        print("ERRO: %s nao existe" % path)
        return 1
    with open(path, encoding="utf-8", errors="strict") as f:
        text = f.read()

    # Valida TODAS as ancoras antes de escrever qualquer coisa.
    todo, done, errors = [], [], []
    for before, after in REPLACEMENTS:
        n_before = text.count('"%s"' % before)
        n_after = text.count('"%s"' % after)
        if n_before == 1 and n_after == 0:
            todo.append((before, after))
        elif n_before == 0 and n_after == 1:
            done.append((before, after))
        else:
            errors.append((before, after, n_before, n_after))
    if errors:
        print("ERRO: estado inesperado em %s "
              "(a caixa mista ja rodou? ordem: caixa mista -> acentos)"
              % TARGET)
        for before, after, nb, na in errors:
            print("  antes x%d / depois x%d: %s -> %s"
                  % (nb, na, before, after))
        return 1

    if not todo:
        print("SKIPPED: acentos da intro do Birch ja aplicados "
              "(%d linhas)" % len(done))
        return 0

    new_text = text
    for before, after in todo:
        new_text = new_text.replace('"%s"' % before, '"%s"' % after, 1)

    mode = "DRY-RUN" if dry else "APLICADO"
    print("%s: %d linhas em %s (%d ja estavam aplicadas)"
          % (mode, len(todo), TARGET, len(done)))
    for before, after in todo:
        print("    - %s\n    + %s" % (before, after))

    if not dry:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
