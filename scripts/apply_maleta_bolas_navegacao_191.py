#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_maleta_bolas_navegacao_191.py - Maleta dos iniciais:
bolas vermelhas + navegacao lateral (fix 1.9.1).

BUGS (Eduardo, teste da 1.9 no mGBA, 2026-12-12 00:24-00:25 BRT):
1. As Pokebolas da maleta estao DOURADAS/amarelas; ele pediu
   VERMELHAS (Pokebola classica vermelho/branco).
2. A maleta esta bugada ao navegar pros lados.

CAUSAS (src/ui_birch_case.c, porte da Soul Gold na 1.8):
1. Os mons de preview sao shiny por construcao (OT_ID_SHINY,
   decisao antiga) e CreatePokeballSprites escolhia o template
   com a paleta shiny (pokeball_hand.shiny.pal, dourada) para
   toda bola cujo mon e shiny - ou seja, as 9. A paleta normal
   (pokeball_hand.pal) ja e a vermelha classica; basta a bola
   usar sempre o template normal. O preview do mon continua
   shiny (so a bola muda).
2. O enum BallPositions foi embaralhado no porte:
   TOP_FIRST=0, TOP_SECOND=1, MIDDLE_FIRST=2, TOP_THIRD=3,
   TOP_FOURTH=4, MIDDLE_THIRD=5, MIDDLE_SECOND=6, BOTTOM=7,8.
   Mas coordenadas (sBallSpriteCords), cursor e navegacao
   (Task_BirchCaseMain) assumem fileiras contiguas da Soul Gold
   original: cima 0-3, meio 4-6, baixo 7-8. Resultado: posicao,
   especie e cursor desencontrados ao andar pros lados (ex.:
   direita a partir de Squirtle cai na coordenada do meio).
   A tabela sStarterChoices usa designated initializers
   ([BALL_TOP_THIRD] = Squirtle...), entao reordenar o enum
   para a ordem original da Soul Gold conserta tudo sem tocar
   na tabela. NOTA: o enum embaralhado ja estava no payload da
   1.8 (scratch-upload18-ci-sim confere); nenhum passo da 1.9
   toca ui_birch_case.c - nao regrediu na 1.9, nasceu no porte.

O QUE ESTE SCRIPT FAZ (so src/ui_birch_case.c):
- Reordena o enum BallPositions (cima 0-3, meio 4-6, baixo 7-8).
- Bolas sempre com o template/paleta normal (vermelha); remove
  o template shiny, o load da paleta shiny, o INCBIN dela e a
  TAG (sem deixar static const orfao p/ -Werror).
- Atualiza os comentarios que diziam "bolas usam paleta shiny".

STATE-AWARE / IDEMPOTENTE: cada bloco ou esta na forma "antes"
(aplica), ou na forma "depois" (SKIPPED), ou em nenhuma (ERRO,
nada e escrito). Uso: --repo (padrao "."), --dry-run, --check.
"""

import argparse
import os
import sys

TARGET = os.path.join("src", "ui_birch_case.c")

EDITS = [
    # 1. Enum na ordem original da Soul Gold (fileiras contiguas)
    ("""enum BallPositions
{
    BALL_TOP_FIRST,
    BALL_TOP_SECOND,
    BALL_MIDDLE_FIRST,
    BALL_TOP_THIRD,
    BALL_TOP_FOURTH,
    BALL_MIDDLE_THIRD,
    BALL_MIDDLE_SECOND,
    BALL_BOTTOM_FIRST,
    BALL_BOTTOM_SECOND,
};""",
     """enum BallPositions
{
    BALL_TOP_FIRST,
    BALL_TOP_SECOND,
    BALL_TOP_THIRD,
    BALL_TOP_FOURTH,
    BALL_MIDDLE_FIRST,
    BALL_MIDDLE_SECOND,
    BALL_MIDDLE_THIRD,
    BALL_BOTTOM_FIRST,
    BALL_BOTTOM_SECOND,
};"""),
    # 2. Comentario do cabecalho: bola nao usa mais paleta shiny
    ("//   0). As bolas usam a paleta shiny por isso.",
     "//   0). As bolas usam sempre a paleta normal (vermelha,\n"
     "//   pedido do Eduardo no teste da 1.9, 2026-12-12)."),
    # 3. Sem INCBIN da paleta shiny
    ('static const u16 sPokeballHandShiny_Pal[] = INCBIN_U16("graphics/ui_birch_case/pokeball_hand.shiny.gbapal");\n',
     ""),
    # 4. Sem TAG shiny
    ("#define TAG_POKEBALL_CURSOR 20001\n#define TAG_POKEBALL_SHINY  20002\n",
     "#define TAG_POKEBALL_CURSOR 20001\n"),
    # 5. Sem struct da paleta shiny
    ("""static const struct SpritePalette sSpritePal_PokeballHandShiny =
{
    .data = sPokeballHandShiny_Pal,
    .tag = TAG_POKEBALL_SHINY
};

""",
     ""),
    # 6. Sem template shiny
    ("""static const struct SpriteTemplate sSpriteTemplate_PokeballShinyMap =
{
    .tileTag = TAG_POKEBALL_CURSOR,
    .paletteTag = TAG_POKEBALL_SHINY,
    .oam = &sOamData_PokeballHand,
    .anims = sSpriteAnimTable_PokeballHand,
    .images = NULL,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy
};

""",
     ""),
    # 7. Bola sempre vermelha (template normal)
    ("""        // Generations: nao existe MON_DATA_IS_SHINY neste pin; o shiny
        // vem de otId + personality (GET_SHINY_VALUE). IsMonShiny faz
        // essa conta. Todos os 9 sao shiny (OT_ID_SHINY em
        // GenerateStarterMons), entao todas as bolas usam a paleta shiny.
        if (IsMonShiny(&sBirchCaseDataPtr->starterMons[i]))
            spriteTemplate = &sSpriteTemplate_PokeballShinyMap;
        else
            spriteTemplate = &sSpriteTemplate_PokeballHandMap;""",
     """        // Generations: bola sempre VERMELHA (paleta normal), mesmo
        // com o preview shiny - pedido do Eduardo no teste da 1.9
        // (2026-12-12): "deixar as Pokebola vermelha". Antes a bola
        // usava a paleta shiny dourada porque os 9 previews sao
        // shiny (OT_ID_SHINY em GenerateStarterMons).
        spriteTemplate = &sSpriteTemplate_PokeballHandMap;"""),
    # 8. Sem load da paleta shiny
    ("        LoadSpritePalette(&sSpritePal_PokeballHandShiny);\n",
     ""),
    # 9. Comentario em GenerateStarterMons
    ("        // CB2_GiveStarter (FLAG_SHINY_CREATION); estes aqui so existem\n        // para o preview e para a cor da bola.",
     "        // CB2_GiveStarter (FLAG_SHINY_CREATION); estes aqui so existem\n        // para o preview (a bola e sempre vermelha)."),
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
    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    new = text
    applied = 0
    for before, after in EDITS:
        n_before = new.count(before)
        if n_before == 1:
            new = new.replace(before, after)
            applied += 1
        elif n_before == 0 and (after == "" or after in new):
            pass  # ja aplicado
        else:
            print("ERRO: ancora com %d ocorrencias (esperado 1): %r"
                  % (n_before, before[:80]))
            return 1

    if applied == 0:
        print("SKIPPED: maleta ja corrigida (enum + bolas vermelhas)")
        return 0
    print("%s: %d bloco(s) em %s" %
          ("DRY-RUN" if dry else "APLICADO", applied, path))
    if not dry:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())
