#!/usr/bin/env python3
"""C-04 (P3, varredura 1.9): seta da Party Soul Gold sem tratar
MAX_SPRITES.

CAUSA: CreateSprite devolve MAX_SPRITES (64) quando nao ha sprite
livre -- nao SPRITE_NONE (0xFF). SoulGold_CreatePanelSprites guardava
o retorno direto e Hide/Update/Destroy so testam != SPRITE_NONE:
numa falha teorica, escreveriam em gSprites[64], fora do array.
LoadSpriteSheet/LoadSpritePalette tambem nao eram checados.

CORRECAO: mesmo padrao defensivo do minimapa/conquistas -- se sheet,
paleta ou sprite falharem, libera tiles/paleta e a seta fica
SPRITE_NONE (painel continua, e desenhado por janela). Sem mudanca
visual no caminho normal.

Uso: --repo (padrao "."), --dry-run, --check. Idempotente.
"""
import argparse
import pathlib
import sys

EDITS = [
    ("src/party_menu.c",
     "    LoadSpriteSheet(&sSoulGoldArrowSheet);\n"
     "    LoadSpritePalette(&sSoulGoldArrowPalette);\n"
     "    sSoulGoldArrowSpriteId = CreateSprite(&sSoulGoldArrowTemplate, 8, 12, 0);\n"
     "    sSoulGoldPanelReady = TRUE;\n",
     "    // EDU_SETA_PARTY_P2P3 (C-04): CreateSprite devolve MAX_SPRITES\n"
     "    // na falha (nao SPRITE_NONE); sem tratar, Hide/Update/Destroy\n"
     "    // escreveriam em gSprites[MAX_SPRITES], fora do array.\n"
     "    if (LoadSpriteSheet(&sSoulGoldArrowSheet) == TAG_NONE\n"
     "        || LoadSpritePalette(&sSoulGoldArrowPalette) == 0xFF)\n"
     "    {\n"
     "        FreeSpriteTilesByTag(SOULGOLD_TAG_ARROW);\n"
     "        FreeSpritePaletteByTag(SOULGOLD_TAG_ARROW);\n"
     "        sSoulGoldArrowSpriteId = SPRITE_NONE;\n"
     "    }\n"
     "    else\n"
     "    {\n"
     "        sSoulGoldArrowSpriteId = CreateSprite(&sSoulGoldArrowTemplate, 8, 12, 0);\n"
     "        if (sSoulGoldArrowSpriteId == MAX_SPRITES)\n"
     "        {\n"
     "            FreeSpriteTilesByTag(SOULGOLD_TAG_ARROW);\n"
     "            FreeSpritePaletteByTag(SOULGOLD_TAG_ARROW);\n"
     "            sSoulGoldArrowSpriteId = SPRITE_NONE;\n"
     "        }\n"
     "    }\n"
     "    sSoulGoldPanelReady = TRUE;\n"),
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
        print(f"SKIP: seta da Party ja tratada ({done} bloco(s))")
        return 0
    if args.check:
        print(f"PENDENTE: seta da Party em {len(pending)} arquivo(s)")
        return 0
    if not args.dry_run:
        for rel in pending:
            (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: seta da Party tratada em {len(pending)} arquivo(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
