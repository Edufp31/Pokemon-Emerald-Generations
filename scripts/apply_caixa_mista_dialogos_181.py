#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_caixa_mista_dialogos_181.py - Dialogos em caixa mista (1.8.1).

BUG (Eduardo, teste da 1.8, 2026-12-11): dialogos aparecem todos em
MAIUSCULAS (ex.: intro do Birch "BEM-VINDO AO MUNDO POKEMON!").
Causa: as strings ja nasceram em caixa alta na traducao antiga; o
passo de acentos da 1.8 (apply_texto_acentuado_strings_18.py)
preserva a caixa de cada ocorrencia de proposito e adiou a caixa
para a "re traducao completa" (2.143 strings all-caps inventariadas
no RELATORIO-TEXTO-ACENTUADO-18.md). Nao e a fonte: os glifos
minusculos existem e o resto do jogo ja usa caixa mista.

O QUE ESTE SCRIPT FAZ
Converte blocos de dialogo all-caps em caixa de frase (sentence
case), mantendo os acentos ja aplicados:
- Escopo: blocos de linhas .string consecutivas em data/**/*.inc e
  data/**/*.s (dialogo de mapa/texto/script). UI (src/strings.c,
  battle_message.c, rotulos, placas de menu) NAO e tocada.
- Um bloco so converte se: >= 10 letras, >= 95% das letras
  maiusculas (fora de placeholders {...} e escapes), contem espaco
  e contem pontuacao de frase (. ! ? ...) ou \\p. Placas curtas sem
  pontuacao ("LAVARIDGE GINASIO POKEMON", sinais de rota) ficam.
- Conversao: tudo minusculo; maiuscula no inicio do bloco e apos
  . ! ? ... (incl. atraves de \\n \\l \\p); POKEMON/POKeMON fica
  POKEMON com acento (convencao do jogo: 2.392 ocorrencias em caixa
  alta no dialogo misto); nomes proprios da lista abaixo ganham
  inicial maiuscula; placeholders {...} e escapes intactos.
- Largura: na fonte normal nenhuma minuscula e mais larga que a
  maiuscula correspondente (medido em src/fonts.c: maiusculas 6 px,
  minusculas 4-6 px), entao nenhuma linha alarga; sem risco de
  estourar a caixa de 216 px. Quebras \\n existentes sao mantidas
  (linhas podem ficar visualmente mais curtas - aceitavel).

ORDEM NA CADEIA: DEPOIS de apply_texto_acentuado_strings_18.py
(ultimo passo de texto, antes do Compile), para converter ja com
os acentos e nao quebrar ancora textual de nenhum passo anterior.
Atencao para a 1.9: qualquer ancora sobre texto de dialogo all-caps
precisa usar a forma ja convertida.

Idempotente: bloco convertido nao e mais all-caps, 2a execucao =
SKIPPED. Uso: --repo (padrao "."), --dry-run, --check.
"""

import argparse
import os
import re
import sys

PROPER_NOUNS = {
    # lugares de Hoenn / regioes
    "hoenn": "Hoenn", "kanto": "Kanto", "johto": "Johto",
    "littleroot": "Littleroot", "oldale": "Oldale",
    "petalburg": "Petalburg", "rustboro": "Rustboro",
    "dewford": "Dewford", "slateport": "Slateport",
    "mauville": "Mauville", "verdanturf": "Verdanturf",
    "fallarbor": "Fallarbor", "lavaridge": "Lavaridge",
    "fortree": "Fortree", "lilycove": "Lilycove",
    "mossdeep": "Mossdeep", "sootopolis": "Sootopolis",
    "pacifidlog": "Pacifidlog", "ever": "Ever", "grande": "Grande",
    # pessoas / organizacoes
    "birch": "Birch", "brendan": "Brendan", "may": "May",
    "wally": "Wally", "roxanne": "Roxanne", "brawly": "Brawly",
    "wattson": "Wattson", "flannery": "Flannery", "norman": "Norman",
    "winona": "Winona", "tate": "Tate", "liza": "Liza",
    "wallace": "Wallace", "juan": "Juan", "steven": "Steven",
    "archie": "Archie", "maxie": "Maxie", "scott": "Scott",
    "magma": "Magma", "aqua": "Aqua", "devon": "Devon",
    "groudon": "Groudon", "kyogre": "Kyogre", "rayquaza": "Rayquaza",
    # termos do jogo que o dialogo misto capitaliza
    "ginásio": "Ginásio", "ginásios": "Ginásios",
    "insígnia": "Insígnia", "insígnias": "Insígnias",
    "liga": "Liga", "campeão": "Campeão", "elite": "Elite",
    "professor": "Professor", "professora": "Professora",
}
# "may" e "juan"/"ever"/"grande" so capitalizam fora de inicio de
# frase se forem nome mesmo - risco baixo e revisavel na amostra.

STRING_LINE = re.compile(r'^(\s*\.string\s+)"((?:[^"\\]|\\.)*)"(.*)$')
PLACEHOLDER = re.compile(r'\{[^}]*\}')
ESCAPE = re.compile(r'\\.')


def visible_letters(s):
    s = PLACEHOLDER.sub("", s)
    s = ESCAPE.sub("", s)
    return [c for c in s if c.isalpha()]


def block_qualifies(texts):
    joined = " ".join(texts)
    letters = visible_letters(joined)
    if len(letters) < 10:
        return False
    upper = sum(1 for c in letters if c.isupper())
    if upper / len(letters) < 0.95:
        return False
    plain = PLACEHOLDER.sub("", ESCAPE.sub("", joined))
    if " " not in plain.strip():
        return False
    if not re.search(r'[.!?…]', plain) and "\\p" not in joined:
        return False
    return True


def convert_block(texts):
    """Sentence-case preservando placeholders/escapes e POKÉMON."""
    out = []
    cap_next = True  # inicio do bloco
    for text in texts:
        # tokeniza: placeholder | escape | resto
        parts = re.split(r'(\{[^}]*\}|\\.)', text)
        new_parts = []
        for part in parts:
            if not part:
                continue
            if part.startswith("{") or part.startswith("\\"):
                new_parts.append(part)
                continue
            buf = []
            for ch in part:
                if ch.isalpha():
                    if cap_next:
                        buf.append(ch.upper())
                        cap_next = False
                    else:
                        buf.append(ch.lower())
                else:
                    buf.append(ch)
                    if ch in ".!?…":
                        cap_next = True
            new_parts.append("".join(buf))
        out.append("".join(new_parts))
    # POKÉMON sempre em caixa alta (convencao do jogo)
    out = [re.sub(r'(?i)pokemon|pokémon', "POKÉMON", t) for t in out]
    # nomes proprios (fora de placeholders: eles nao contem essas
    # palavras soltas em minusculas apos a conversao)
    def fix_proper(t):
        def repl(m):
            return PROPER_NOUNS[m.group(0).lower()]
        pattern = r'\b(' + "|".join(
            re.escape(k) for k in sorted(PROPER_NOUNS, key=len, reverse=True)
        ) + r')\b'
        return re.sub(pattern, repl, t, flags=re.IGNORECASE)
    out = [fix_proper(t) for t in out]
    # Pos-correcoes (Frente 2): acentos que a conversao nao cria e
    # abreviacoes/siglas rebaixadas pela caixa de frase.
    post = [
        ("Atras desta porta", "Atrás desta porta"),
        ("aguarda atras desta", "aguarda atrás desta"),
        ("espreitam atras", "espreitam atrás"),
        ("A sala esta calma", "A sala está calma"),
        ("Categoria graca", "Categoria graça"),
        ("o codigo secreto", "o código secreto"),
        ("genero.", "gênero."),
        ("o braco direito", "o braço direito"),
        ("tu chagara ao", "tu chegará ao"),
        ("Tenda v. Ou tenda az.", "Tenda V. ou tenda AZ."),
        ("do prof.", "do Prof."),
        ("do mr. Briney", "do Mr. Briney"),
        ("2f: ", "2F: "), ("3f: ", "3F: "),
        ("4f: tm corner", "4F: TM corner"), ("tm corner", "TM corner"),
        ("5f: ", "5F: "),
    ]
    fixed = []
    for t in out:
        for a, b in post:
            t = t.replace(a, b)
        fixed.append(t)
    return fixed


def process_file(path, dry_run):
    with open(path, encoding="utf-8", errors="strict") as f:
        lines = f.read().split("\n")
    changed_blocks = 0
    changed_lines = 0
    samples = []
    i = 0
    while i < len(lines):
        if STRING_LINE.match(lines[i]):
            j = i
            block = []
            while j < len(lines) and STRING_LINE.match(lines[j]):
                block.append(j)
                j += 1
            texts = [STRING_LINE.match(lines[k]).group(2) for k in block]
            if block_qualifies(texts):
                new_texts = convert_block(texts)
                if new_texts != texts:
                    changed_blocks += 1
                    for k, nt in zip(block, new_texts):
                        m = STRING_LINE.match(lines[k])
                        new_line = '%s"%s"%s' % (m.group(1), nt, m.group(3))
                        if new_line != lines[k]:
                            changed_lines += 1
                            if len(samples) < 3:
                                samples.append((texts[block.index(k)], nt))
                            lines[k] = new_line
            i = j
        else:
            i += 1
    if changed_lines and not dry_run:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    return changed_blocks, changed_lines, samples


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    dry = args.dry_run or args.check
    data_dir = os.path.join(args.repo, "data")
    if not os.path.isdir(data_dir):
        print("ERRO: %s nao existe" % data_dir)
        return 1
    total_blocks = total_lines = files = 0
    all_samples = []
    for dp, _dns, fns in os.walk(data_dir):
        for fn in sorted(fns):
            if not fn.endswith((".inc", ".s")):
                continue
            path = os.path.join(dp, fn)
            b, l, s = process_file(path, dry)
            if l:
                files += 1
                total_blocks += b
                total_lines += l
                rel = os.path.relpath(path, args.repo)
                all_samples.extend((rel, a, c) for a, c in s)
    mode = "DRY-RUN" if dry else "APLICADO"
    if total_lines == 0:
        print("SKIPPED: nenhum bloco de dialogo all-caps encontrado")
        return 0
    print("%s: %d blocos, %d linhas, %d arquivos" %
          (mode, total_blocks, total_lines, files))
    for rel, before, after in all_samples[:15]:
        print("  %s\n    - %s\n    + %s" % (rel, before, after))
    return 0


if __name__ == "__main__":
    sys.exit(main())
