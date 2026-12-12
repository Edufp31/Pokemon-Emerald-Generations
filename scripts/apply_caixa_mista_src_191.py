#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_caixa_mista_src_191.py - Caixa mista nas strings de dialogo
que vivem em src/ (fix 1.9.1).

BUG (Eduardo, teste da 1.9 no mGBA, 2026-12-12 00:22 BRT): algumas
cenas da intro do Birch continuam em CAIXA ALTA - foto mostra
"E ASSIM QUE CHAMAMOS UM POKÉMON." - enquanto o resto ja esta em
caixa mista com acentos ("E, às vezes, nós nos unimos...").

CAUSA: apply_caixa_mista_dialogos_181.py so converte blocos
.string em data/**/*.inc e data/**/*.s; src/strings.c ficou fora
do escopo de proposito (UI/rotulos). Quase toda a intro mora em
data/text/birch_speech.inc (convertida + acentuada), mas a cena
do Charmander usa gText_ThisIsAPokemon, que mora em
src/strings.c:125 (local vanilla) e e exibida por
src/main_menu.c:1159. A copia em birch_speech.inc
(gText_Birch_Pokemon) nao e referenciada por nenhum codigo.
Nenhum passo posterior reverteu: nenhum script da cadeia 1.9
menciona CHAMAMOS.

AUDITORIA (arvore pos-1.9, prova-19): caixa mista --check =
SKIPPED (nada restou em data/; sobras sao placas de rota/ginasio,
intencionais). Em src/ + include/, frases de dialogo/mensagem
ainda all-caps sao exatamente as 18 abaixo (12 em src/strings.c
contando as 3 copias de "SALVANDO...", 6 em
include/task5_battle_pike.h - definidas mas sem uso hoje).
Rotulos de menu/opcao (MENINO/MENINA, NORMAL/DIFÍCIL/HARDCORE,
NAO ESPECIFICAR), nomes padrao, placas, lojas BP e abreviacoes
ficam em caixa alta (convencao de UI do jogo).

O QUE ESTE SCRIPT FAZ: tabela fechada de trocas exatas
(antes -> depois), caixa de frase + acentos inequivocos
(esta->está, corrupcao->corrupção, porem->porém, relogio->relógio,
nao->não, irao->irão, atras->atrás, a->à na Pike), mantendo
POKÉMON em caixa alta, placeholders e escapes intactos.
- Largura: minuscula nunca e mais larga que a maiuscula na fonte
  normal (medido na 1.8.1), entao nenhuma linha alarga; a linha
  da foto cai de 32 maiusculas para caixa mista (<= 192 px no
  pior caso, caixa de 216 px). Textos da Pike ja eram longos em
  caixa alta e nao sao exibidos hoje; so encolhem.
- "Prof. Birch" com inicial maiuscula (convencao ja restaurada
  pela caca a bugs da 1.9).

ORDEM NA CADEIA: passo novo depois dos 44 da 1.9 (ou junto da
base, depois da caixa mista); ancora textual nenhuma outra
depende destas strings.

STATE-AWARE / IDEMPOTENTE: cada troca ou esta na forma "antes"
(aplica, conferindo a contagem esperada), ou na forma "depois"
(SKIPPED), ou em nenhuma (ERRO, nada e escrito).
Uso: --repo (padrao "."), --dry-run, --check.
"""

import argparse
import os
import sys

# arquivo -> lista de (antes, depois, contagem_esperada)
# antes/depois = conteudo exato dentro das aspas do _(...),
# com escapes como aparecem no fonte (\\n, \\p).
REPLACEMENTS = {
    os.path.join("src", "strings.c"): [
        # Intro do Birch - a cena da foto (main_menu.c:1159)
        (r"E ASSIM QUE CHAMAMOS UM POKÉMON.{PAUSE 96}\p",
         r"É assim que chamamos um POKÉMON.{PAUSE 96}\p", 1),
        # Mensagens de sistema (janela de erro do menu principal)
        (r"O ARQUIVO DE SAVE ESTA\nCORROMPIDO. O SAVE ANTERIOR SERÁ\nCARREGADO.",
         r"O arquivo de save está\ncorrompido. O save anterior será\ncarregado.", 1),
        (r"O ARQUIVO DE SAVE FOI APAGADO\nDEVIDO A CORRUPCAO OU DANOS.",
         r"O arquivo de save foi apagado\ndevido a corrupção ou danos.", 1),
        (r"A BATERIA INTERNA ESGOTOU.\nO JOGO PODE SER JOGADO.\pPOREM, EVENTOS DEPENDENTES DO\nRELOGIO NÃO IRAO MAIS ACONTECER.",
         r"A bateria interna esgotou.\nO jogo pode ser jogado.\pPorém, eventos dependentes do\nrelógio não irão mais acontecer.", 1),
        # Inicio do jogo: Birch em perigo + escolha do inicial
        (r"O PROF. BIRCH ESTA EM PERIGO!",
         r"O Prof. Birch está em perigo!", 1),
        (r"LIBERE UM POKÉMON E SALVE-O!",
         r"Libere um POKÉMON e salve-o!", 1),
        (r"VOCÊ ESCOLHE ESTE POKÉMON?",
         r"Você escolhe este POKÉMON?", 1),
        # Tela de nome (pergunta; o apelido ja era caixa mista)
        (r"SEU NOME?",
         r"Seu nome?", 1),
        (r"NOME DA CAIXA?",
         r"Nome da caixa?", 1),
        # Salvando (3 copias: HOF, chat, normal)
        (r"SALVANDO…",
         r"Salvando…", 3),
        (r"NÃO DESLIGUE O APARELHO.",
         r"Não desligue o aparelho.", 3),
        # Hall da Fama
        (r"CAMPEÃO DA LIGA!",
         r"Campeão da Liga!", 1),
        (r"PARABÉNS!",
         r"Parabéns!", 1),
    ],
    os.path.join("include", "task5_battle_pike.h"): [
        (r"BEM-VINDO A BATTLE PIKE! ESCOLHA SEU CAMINHO COM ATENÇÃO.",
         r"Bem-vindo à Battle Pike! Escolha seu caminho com atenção.", 1),
        (r"A GUIA OBSERVA OS SINAIS DAS PRÓXIMAS SALAS.",
         r"A guia observa os sinais das próximas salas.", 1),
        (r"UMA BATALHA AGUARDA ATRAS DESTA PORTA. PREPARE-SE!",
         r"Uma batalha aguarda atrás desta porta. Prepare-se!", 1),
        (r"A SALA ESTA CALMA. VOCÊ PODE SEGUIR EM FRENTE.",
         r"A sala está calma. Você pode seguir em frente.", 1),
        (r"CUIDADO: EFEITO ESPECIAL ATIVO NESTA SALA.",
         r"Cuidado: efeito especial ativo nesta sala.", 1),
        (r"PARABÉNS! VOCÊ COMPLETOU O PERCURSO DA BATTLE PIKE.",
         r"Parabéns! Você completou o percurso da Battle Pike.", 1),
    ],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    dry = args.dry_run or args.check

    # Fase 1: validar tudo, sem escrever.
    plan = []  # (path, texto_original, texto_novo, n_trocas)
    total = 0
    for rel, reps in REPLACEMENTS.items():
        path = os.path.join(args.repo, rel)
        if not os.path.isfile(path):
            print("ERRO: %s nao existe" % path)
            return 1
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        new = text
        applied = 0
        for before, after, expected in reps:
            n_before = new.count(before)
            n_after = new.count(after)
            if n_before == expected:
                # forma "depois" pode ja existir em outro ponto
                # (ex.: "Não desligue o aparelho." x1 pre-existente)
                new = new.replace(before, after)
                applied += expected
            elif n_before == 0 and n_after >= expected:
                pass  # ja aplicado
            else:
                print("ERRO: %s: esperado %dx %r ou %dx %r; "
                      "achei %d/%d" % (rel, expected, before,
                                       expected, after,
                                       n_before, n_after))
                return 1
        plan.append((path, text, new, applied))
        total += applied

    if total == 0:
        print("SKIPPED: caixa mista em src/ ja aplicada "
              "(18 strings, 2 arquivos)")
        return 0

    # Fase 2: escrever (ou so relatar no dry-run).
    for path, _old, new, applied in plan:
        if applied:
            print("%s: %d string(s) convertida(s)" % (path, applied))
            if not dry:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)
    print("%s: %d string(s) em caixa mista" %
          ("DRY-RUN" if dry else "APLICADO", total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
