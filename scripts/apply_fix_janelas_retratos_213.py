#!/usr/bin/env python3
"""Fix pos-2.1.2: retratos de dialogo, moldura de item e sprites sumindo.

Bugs do Eduardo jogando a 2.1.2 (2026-12-18):
1. Retangulo preto na Rota 101 ao lado da maleta do Birch.
2. Janela de item ganho deixa moldura vazia no topo (dialogo e item
   no chao), so some ao sair da conversa / trocar de tela.
3. Retratos de dialogo nao aparecem (Birch, mae, laboratorio).
4. NPC invisivel na Rota 104 (dialogo roda, sprite nao aparece).

Causas raiz (provadas localmente, ver RELATORIO.md):
- Retratos: LoadCompressedSpriteSheetUsingHeap e
  LoadCompressedSpritePaletteUsingHeap (src/decompress.c) retornam
  FALSE SEMPRE, mesmo carregando com sucesso (todos os outros
  chamadores ignoram o retorno). CreateFieldMugshotInternal
  (src/field_mugshot.c) tratava FALSE como falha e abortava ANTES
  de criar o sprite -- retrato nunca aparecia. Pior: a folha ja
  tinha sido carregada (64 tiles de OBJ VRAM por mensagem, tag
  TAG_MUGSHOT) e nunca era liberada, porque o abort pulava o
  RemoveFieldMugshot. Cada `message` com falante armado vazava
  64 tiles; apos algumas conversas no mesmo mapa a OBJ VRAM
  enche e sprites novos nascem pretos/invisiveis (bugs 1 e 4).
  Conserto: ignorar o retorno mentiroso e verificar a alocacao
  de verdade (GetSpriteTileStartByTag / IndexOfSpritePaletteTag),
  liberando os tiles se a paleta falhar.
- Moldura de item: Task_ItemPopup (src/item_popup.c) limpava a
  janela com ClearStdWindowAndFrameToTransparent(id, FALSE) --
  que limpa o tilemap so na RAM -- e copiava pra VRAM so os
  graficos (COPYWIN_GFX). As entradas do tilemap da moldura
  ficavam na VRAM apontando pra tiles transparentes: moldura
  vazia mostrando o mapa atraves, ate algo redesenhar o BG0
  (sair da conversa / trocar de tela). Mesmo padrao no toast de
  conquistas (src/achievements.c). Conserto: COPYWIN_FULL.

Save compativel obrigatorio: nenhum campo de save, flag ou var
novo/alterado; so codigo de desenho. O save 2.1.2 do Eduardo
continua abrindo igual.

Padrao da cadeia: ancora exata com contagem, tudo em memoria antes
de escrever, marcador EDU_FIX_JANELAS_RETRATOS_213, 2a execucao
SKIPPED, estado parcial/desconhecido = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_FIX_JANELAS_RETRATOS_213"

EDITS = [
    ("src/field_mugshot.c",
     "    if (!LoadCompressedSpriteSheetUsingHeap(&sheet))\n"
     "        return FALSE;\n"
     "    if (!LoadCompressedSpritePaletteUsingHeap(&pal))\n"
     "    {\n"
     "        FreeSpriteTilesByTag(TAG_MUGSHOT);\n"
     "        return FALSE;\n"
     "    }\n",
     "    // EDU_FIX_JANELAS_RETRATOS_213: LoadCompressed*UsingHeap\n"
     "    // retorna FALSE sempre (src/decompress.c), mesmo carregando\n"
     "    // -- tratar como falha abortava o retrato e vazava os 64\n"
     "    // tiles ja alocados a cada mensagem. Verificar a alocacao\n"
     "    // de verdade pelas tags.\n"
     "    LoadCompressedSpriteSheetUsingHeap(&sheet);\n"
     "    if (GetSpriteTileStartByTag(TAG_MUGSHOT) == TAG_NONE)\n"
     "        return FALSE;\n"
     "    LoadCompressedSpritePaletteUsingHeap(&pal);\n"
     "    if (IndexOfSpritePaletteTag(TAG_MUGSHOT_PAL) == 0xFF)\n"
     "    {\n"
     "        FreeSpriteTilesByTag(TAG_MUGSHOT);\n"
     "        return FALSE;\n"
     "    }\n"),
    ("src/item_popup.c",
     "            ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
     "            CopyWindowToVram(windowId, COPYWIN_GFX);\n",
     "            // EDU_FIX_JANELAS_RETRATOS_213: COPYWIN_FULL, nao\n"
     "            // GFX -- o Clear acima limpa o tilemap so na RAM;\n"
     "            // sem copiar o tilemap, a moldura ficava na VRAM\n"
     "            // vazia sobre o mapa ate sair da conversa.\n"
     "            ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
     "            CopyWindowToVram(windowId, COPYWIN_FULL);\n"),
    ("src/achievements.c",
     "                ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
     "                CopyWindowToVram(windowId, COPYWIN_GFX);\n",
     "                // EDU_FIX_JANELAS_RETRATOS_213: mesmo conserto\n"
     "                // da caixinha de item -- COPYWIN_FULL pra\n"
     "                // moldura do toast nao ficar na VRAM.\n"
     "                ClearStdWindowAndFrameToTransparent(windowId, FALSE);\n"
     "                CopyWindowToVram(windowId, COPYWIN_FULL);\n"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    texts = {}
    pending = []
    done = 0
    for rel, old, new in EDITS:
        if rel not in texts:
            texts[rel] = (repo / rel).read_text(encoding="utf-8")
        text = texts[rel]
        if new in text:
            assert text.count(new) == 1, f"bloco novo duplicado em {rel}"
            done += 1
        elif old in text:
            assert text.count(old) == 1, f"ancora nao unica em {rel}"
            texts[rel] = text.replace(old, new)
            if rel not in pending:
                pending.append(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel}", file=sys.stderr)
            return 1

    if not pending:
        print(f"SKIP: fix janelas/retratos ja aplicado ({done} bloco(s))")
        return 0
    if done:
        print(f"ERRO: estado parcial ({done}/{len(EDITS)} blocos ja aplicados)",
              file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        print(f"CHECK OK: {len(EDITS)} blocos aplicaveis em {pending}")
        return 0
    for rel in pending:
        (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: {len(EDITS)} blocos aplicados em {pending}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
