#!/usr/bin/env python3
"""Fix Frente 3 (1.9): vazamento de heap na tela de conquistas.

CB2_InitAchievementsScreen aloca o tilemap do BG0 com
AllocZeroed(BG_SCREEN_SIZE) (2 KB) e ninguem libera: cada abertura da
tela CONQUISTAS vaza 2 KB do heap de 112 KB (HEAP_SIZE 0x1C000, sem
InitHeap entre telas). O padrao veio copiado da tela HISTORIA
(src/story_screen.c, mesmo vazamento, fora do escopo da 1.9).
Correcao: liberar o buffer no fim do fade-out, antes de voltar ao
campo (mesmo padrao de contest_painting.c: Free(GetBgTilemapBuffer(1))).

State-aware: aplicado -> SKIP; pendente -> aplica; misto -> exit 2.
Uso: apply_fix_vazamento_tela_conquistas_19.py --repo <tree> [--check|--dry-run]
"""
import argparse, os, sys

REL = "src/achievements_screen.c"
OLD = ("        DestroyListMenuTask(sAchievementsListTaskId, &sAchievementsListScroll, &sAchievementsListRow);\n"
       "        DestroyTask(taskId);\n"
       "        SetMainCallback2(CB2_ReturnToFieldWithOpenMenu);")
NEW = ("        DestroyListMenuTask(sAchievementsListTaskId, &sAchievementsListScroll, &sAchievementsListRow);\n"
       "        Free(GetBgTilemapBuffer(0));\n"
       "        DestroyTask(taskId);\n"
       "        SetMainCallback2(CB2_ReturnToFieldWithOpenMenu);")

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
        print("SKIP: vazamento ja corrigido"); return 0
    # Montagem 1.9: o passo 221 (trofeu) insere a liberacao dos trofeus
    # entre DestroyListMenuTask e o Free -- estado sucessor assinado.
    if (co == 0 and "EDU_ICONE_FADA_TROFEU_19" in text
            and text.count("Free(GetBgTilemapBuffer(0));\n"
                           "        DestroyTask(taskId);\n"
                           "        SetMainCallback2(CB2_ReturnToFieldWithOpenMenu);") == 1):
        print("SKIP: vazamento ja corrigido (sucessor trofeu 221)"); return 0
    if co != 1 or cn != 0:
        print(f"ERRO: estado inesperado old={co} new={cn}", file=sys.stderr); return 2
    if a.check:
        print("PENDENTE: vazamento da tela de conquistas nao corrigido"); return 1
    if a.dry_run:
        print("DRY-RUN: Free(GetBgTilemapBuffer(0)) no fade-out"); return 0
    open(path, "w", encoding="utf-8", newline="\n").write(text.replace(OLD, NEW, 1))
    print("APLICADO: buffer BG da tela de conquistas liberado ao sair")
    return 0

if __name__ == "__main__":
    sys.exit(main())
