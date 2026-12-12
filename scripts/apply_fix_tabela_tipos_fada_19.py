#!/usr/bin/env python3
r"""Correcao D-19-001 (CRITICO) -- tabela de tipos da Fada.

O que estava errado (dossie D-19-001, reconciliacao da caca 1.9):
a F1 escreveu 14 linhas, das quais 3 estao erradas e falta 1. Chart
oficial Gen VI (Bulbapedia): Fada ataca SE vs Fighting/Dragon/Dark
e NVE vs Fire/Steel/Poison; Fada defende fraco vs Poison/Steel,
resiste Fighting/Bug/Dark, imune a Dragon; Fada x Fada, Fada x Water
e Fada x Grass sao NEUTRAS (1x). A F1 escreveu:
  - TYPE_FIRE, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE (defesa) -- errado,
    Fire contra Fada e neutro;
  - TYPE_FAIRY, TYPE_WATER, TYPE_MUL_NOT_EFFECTIVE (ataque) -- errado;
  - TYPE_FAIRY, TYPE_GRASS, TYPE_MUL_NOT_EFFECTIVE (ataque) -- errado;
  - falta TYPE_FAIRY, TYPE_POISON, TYPE_MUL_NOT_EFFECTIVE (ataque).
Adicoes corretas: 6 (defesa) + 6 (ataque) = 12 linhas, nao 14.
Tamanho certo: 111 + 12 = 123 entradas + terminador = 124 trios x 3
= 372 bytes, nao 378. A TV-01 (381, 15 linhas, Fada x Fada NVE)
esta errada e NAO e aplicada aqui.

O que faz (script de cadeia novo, corre DEPOIS da F1):
1. src/battle_main.c -- apaga a linha Fire->Fada NVE (defesa);
2. src/battle_main.c -- no bloco de ataque, troca as linhas
   Water/Grass NVE por uma so linha Poison NVE (bloco de 7 para 6);
3. src/battle_main.c + include/battle_main.h -- [378] -> [372] e os
   comentarios ("14 linhas" -> "12 linhas", "111 -> 125" ->
   "111 -> 123", "378 bytes" -> "372 bytes").
Verificacao propria: conta as linhas da tabela (126 -> 124) e exige
linhas x 3 == tamanho declarado.

Variante para a arvore encadeada (VERIFICACAO-FIXES-19.md §5.1): o
ROW_RE original exigia virgula no fim da linha, mas o terminador da
tabela real nao tem virgula (`TYPE_ENDTABLE, TYPE_ENDTABLE,
TYPE_MUL_NO_EFFECT`, src/battle_main.c:464) -- por isso a contagem
dava 125 e o script falhava-high. A virgula passou a opcional
(`,?$`): pendente = 126 e aplicado = 124, como o script ja esperava.
A fixture do test_correcoes_19.py usa o terminador COM virgula, por
isso a bateria passava; o regex novo aceita os dois formatos.

Uso: apply_fix_tabela_tipos_fada_19.py [--repo DIR] [--check] [--dry-run]
Posicao na cadeia: 1.9, logo depois da F1 (antes da F2).
Disciplina (padrao F1-F6/C1/C2): fail-high (ancora fora do esperado
aborta sem escrever), idempotente (2a aplicacao = SKIP), --dry-run
de verdade, round-trip antes de escrever. Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_FIX_D19001_19"
FILES = ["src/battle_main.c", "include/battle_main.h"]

# --- estado pendente (texto que a F1 escreveu, com os 3 erros) ---
OLD_DEFENSE_FIRE = (
    "    TYPE_FIRE, TYPE_STEEL, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_FIRE, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n"
    "    TYPE_WATER, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,\n"
)
OLD_ATTACK = (
    "    TYPE_FAIRY, TYPE_DRAGON, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_FIGHTING, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_DARK, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_FIRE, TYPE_MUL_NOT_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_WATER, TYPE_MUL_NOT_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_GRASS, TYPE_MUL_NOT_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
)
OLD_SIZE_COMMENT_C = (
    "/* EDU_FADA_F1_19: F1 da 1.9 - gTypeEffectiveness com as 14 linhas da "
    "Fada (111 -> 125 entradas + terminador = 378 bytes). */\n"
    "const u8 gTypeEffectiveness[378] ="
)
OLD_SIZE_COMMENT_H = (
    "extern const u8 gTypeEffectiveness[378]; /* EDU_FADA_F1_19: F1 da 1.9 - "
    "378 bytes (125 entradas + terminador). */"
)

# --- estado aplicado (texto corrigido) ---
NEW_DEFENSE_FIRE = (
    "    TYPE_FIRE, TYPE_STEEL, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_WATER, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,\n"
)
NEW_ATTACK = (
    "    TYPE_FAIRY, TYPE_DRAGON, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_FIGHTING, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_DARK, TYPE_MUL_SUPER_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_FIRE, TYPE_MUL_NOT_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_POISON, TYPE_MUL_NOT_EFFECTIVE,\n"
    "    TYPE_FAIRY, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
)
NEW_SIZE_COMMENT_C = (
    "/* %s: D-19-001 - tabela corrigida (Fada x Fire/Water/Grass neutro; "
    "Fada x Poison NVE; 12 linhas, 372 bytes). */\n"
    "/* EDU_FADA_F1_19: F1 da 1.9 - gTypeEffectiveness com as 12 linhas da "
    "Fada (111 -> 123 entradas + terminador = 372 bytes). */\n"
    "const u8 gTypeEffectiveness[372] =" % MARKER
)
NEW_SIZE_COMMENT_H = (
    "extern const u8 gTypeEffectiveness[372]; /* EDU_FADA_F1_19: F1 da 1.9 - "
    "372 bytes (123 entradas + terminador). */ /* %s: D-19-001. */" % MARKER
)

# Linhas de defesa que tem de existir (1x cada) depois de aplicado.
DEFENSE_OK = [
    "    TYPE_FIGHTING, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n",
    "    TYPE_POISON, TYPE_FAIRY, TYPE_MUL_SUPER_EFFECTIVE,\n",
    "    TYPE_BUG, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n",
    "    TYPE_DARK, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n",
    "    TYPE_DRAGON, TYPE_FAIRY, TYPE_MUL_NO_EFFECT,\n",
    "    TYPE_STEEL, TYPE_FAIRY, TYPE_MUL_SUPER_EFFECTIVE,\n",
]
ROW_RE = re.compile(r"^    TYPE_[A-Z]+, TYPE_[A-Z]+, TYPE_MUL_[A-Z_]+,?$",
                    re.MULTILINE)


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


def table_rows(text):
    """Linhas da tabela gTypeEffectiveness (entre '{' e '};')."""
    m = re.search(r"const u8 gTypeEffectiveness\[\d+\] =\n\{\n(.*?)\n\};",
                  text, re.DOTALL)
    if not m:
        fail("tabela gTypeEffectiveness nao encontrada em "
             "src/battle_main.c")
    return ROW_RE.findall(m.group(1))


def state(repo):
    c = read_text(repo + "/src/battle_main.c")
    h = read_text(repo + "/include/battle_main.h")
    applied = (
        c.count(MARKER) == 1
        and c.count(NEW_DEFENSE_FIRE) == 1
        and c.count(NEW_ATTACK) == 1
        and c.count(NEW_SIZE_COMMENT_C) == 1
        and h.count(NEW_SIZE_COMMENT_H) == 1
        and c.count(OLD_DEFENSE_FIRE) == 0
        and c.count(OLD_ATTACK) == 0
        and c.count("TYPE_FAIRY, TYPE_WATER, TYPE_MUL_NOT_EFFECTIVE,") == 0
        and c.count("TYPE_FAIRY, TYPE_GRASS, TYPE_MUL_NOT_EFFECTIVE,") == 0
        and c.count("TYPE_FIRE, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,") == 0
        and c.count("TYPE_FAIRY, TYPE_POISON, TYPE_MUL_NOT_EFFECTIVE,") == 1
        and len(table_rows(c)) == 124
        and all(c.count(line) == 1 for line in DEFENSE_OK)
    )
    pending = (
        c.count(MARKER) == 0
        and c.count(OLD_DEFENSE_FIRE) == 1
        and c.count(OLD_ATTACK) == 1
        and c.count(OLD_SIZE_COMMENT_C) == 1
        and h.count(OLD_SIZE_COMMENT_H) == 1
        and len(table_rows(c)) == 126
        and all(c.count(line) == 1 for line in DEFENSE_OK)
    )
    return applied, pending, c, h


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do upstream")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    aplicado, pendente, c_text, h_text = state(repo)

    if args.check:
        if aplicado:
            print("SKIP: D-19-001 ja aplicado (tabela 12 linhas, 372 bytes)")
            return 0
        if pendente:
            print("CHECK: pendente (tabela F1 com 14 linhas, 378 bytes)")
            return 1
        fail("estado parcial em src/battle_main.c / include/battle_main.h")
        return 1

    if aplicado:
        print("SKIP: D-19-001 ja aplicado (tabela 12 linhas, 372 bytes)")
        return 0
    if not pendente:
        fail("estado parcial: a F1 nao esta no estado esperado "
             "(tabela com 14 linhas e [378]) -- nada escrito")

    print("mudanca: apaga Fire->Fada NVE; troca Water/Grass NVE por "
          "Poison NVE; [378] -> [372] (126 -> 124 linhas)")
    print("sha256 antes (src/battle_main.c): %s" % sha256(repo + "/src/battle_main.c"))
    print("sha256 antes (include/battle_main.h): %s" % sha256(repo + "/include/battle_main.h"))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    new_c = c_text.replace(OLD_DEFENSE_FIRE, NEW_DEFENSE_FIRE, 1)
    new_c = new_c.replace(OLD_ATTACK, NEW_ATTACK, 1)
    new_c = new_c.replace(OLD_SIZE_COMMENT_C, NEW_SIZE_COMMENT_C, 1)
    new_h = h_text.replace(OLD_SIZE_COMMENT_H, NEW_SIZE_COMMENT_H, 1)

    # Auto-verificacao antes de escrever.
    if new_c.count(MARKER) != 1 or new_h.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a edicao")
    if len(table_rows(new_c)) != 124:
        fail("auto-verificacao: tabela com %d linhas (esperava 124)"
             % len(table_rows(new_c)))
    if new_c.count("gTypeEffectiveness[372]") != 1:
        fail("auto-verificacao: [372] != 1 em src/battle_main.c")
    if new_h.count("gTypeEffectiveness[372]") != 1:
        fail("auto-verificacao: [372] != 1 em include/battle_main.h")
    for bad in (OLD_DEFENSE_FIRE, OLD_ATTACK, "[378]"):
        if bad in new_c or bad in new_h:
            fail("auto-verificacao: texto antigo restou: %r" % bad[:40])
    # Round-trip: reverter reproduz o original.
    rt = new_c.replace(NEW_DEFENSE_FIRE, OLD_DEFENSE_FIRE, 1)
    rt = rt.replace(NEW_ATTACK, OLD_ATTACK, 1)
    rt = rt.replace(NEW_SIZE_COMMENT_C, OLD_SIZE_COMMENT_C, 1)
    if rt != c_text:
        fail("auto-verificacao: round-trip divergiu em src/battle_main.c")
    if new_h.replace(NEW_SIZE_COMMENT_H, OLD_SIZE_COMMENT_H, 1) != h_text:
        fail("auto-verificacao: round-trip divergiu em include/battle_main.h")

    with open(repo + "/src/battle_main.c", "w", encoding="utf-8", newline="") as f:
        f.write(new_c)
    with open(repo + "/include/battle_main.h", "w", encoding="utf-8", newline="") as f:
        f.write(new_h)
    print("sha256 depois (src/battle_main.c): %s" % sha256(repo + "/src/battle_main.c"))
    print("sha256 depois (include/battle_main.h): %s" % sha256(repo + "/include/battle_main.h"))
    print("APLICADO: D-19-001 -- tabela de tipos da Fada (12 linhas, 372 bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
