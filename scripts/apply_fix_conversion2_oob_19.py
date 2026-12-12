#!/usr/bin/env python3
"""Fix Frente 3 (1.9): leitura fora da tabela no Conversion 2.

Cmd_settypetorandomresistance sorteia i = Random() % 128 e repete
enquanto i > sizeof(gTypeEffectiveness)/3. Com a tabela da Fada
(372 B = 124 triplas), i == 124 passa no teste e i *= 3 le a tripla
em 372, um passo alem do fim do array (TYPE_EFFECT_ATK_TYPE(372)).
O defeito ja existia no vanilla (112 triplas, i == 112), mas a tabela
nova mantem a janela aberta; a correcao e >= no lugar de >.

State-aware: aplicado -> SKIP; pendente -> aplica; misto -> exit 2.
Uso: apply_fix_conversion2_oob_19.py --repo <tree> [--check|--dry-run]
"""
import argparse, os, sys

REL = "src/battle_script_commands.c"
OLD = "            while (((i = Random() % 128) > sizeof(gTypeEffectiveness) / 3));"
NEW = "            while (((i = Random() % 128) >= sizeof(gTypeEffectiveness) / 3));"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    path = os.path.join(a.repo, REL)
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        print(f"ERRO: {e}", file=sys.stderr); return 2
    co, cn = text.count(OLD), text.count(NEW)
    if cn == 1 and co == 0:
        print("SKIP: Conversion2 ja corrigido"); return 0
    if co != 1 or cn != 0:
        print(f"ERRO: estado inesperado old={co} new={cn}", file=sys.stderr); return 2
    if a.check:
        print("PENDENTE: Conversion2 OOB nao corrigido"); return 1
    if a.dry_run:
        print("DRY-RUN: > -> >= no sorteio do Conversion 2"); return 0
    open(path, "w", encoding="utf-8", newline="\n").write(text.replace(OLD, NEW, 1))
    print("APLICADO: Conversion 2 nao le alem de gTypeEffectiveness")
    return 0

if __name__ == "__main__":
    sys.exit(main())
