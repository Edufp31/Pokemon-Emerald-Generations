#!/usr/bin/env python3
r"""Prototipo de animacao do Treecko: 4 quadros na frente e 4 no traseiro.

Frente C da 1.8 (animacoes continuas), SEPARADO do escopo obrigatorio
da 1.6.5. Aprovado pelo Eduardo em 2026-12-08 21:51 BRT (frente 4
quadros + traseiro animado). Arte do Gemini, verificada pixel a pixel
pelo Muzi antes de integrar (quadros 0 e 1 da frente e quadro 0 do
traseiro sao byte-identicos aos originais do pin; paleta == normal.pal;
base nao afunda: borda inferior 56 na frente e 58 atras em todos os
quadros).

O que muda
----------
1. graphics/pokemon/treecko/anim_front.png: 64x128 (2 quadros) ->
   64x256 (4 quadros), arquivo indexado do Gemini.
2. graphics/pokemon/treecko/back.png: 64x64 (1 quadro) ->
   64x256 (4 quadros), arquivo indexado do Gemini.
3. src/data/pokemon_graphics/front_pic_anims.h: sAnim_Treecko_1 passa
   a usar os quadros 2 e 3 e volta ao inicio com ANIMCMD_JUMP(0),
   ou seja, o ciclo roda para sempre (respiracao continua), em vez
   de terminar em ANIMCMD_END como o original.
4. src/pokemon.c (SetMultiuseSpriteTemplateToPokemon): o sprite de
   costas do Treecko passa a usar a mesma tabela de animacao da
   frente (gMonFrontAnimsPtrTable[SPECIES_TREECKO]) em vez de
   gAnims_MonPic (tabelas de 1 quadro so). So Treecko (normal e
   shiny); todo o resto continua igual.
5. src/pokemon.c (BattleAnimateBackSprite): inicia o ciclo de quadros
   (StartSpriteAnim(sprite, 1)) na saida da Pokebola, no mesmo ponto
   em que a frente inicia o dela -- e so com animacoes ligadas,
   como a frente (o else ja e esse caso).

O loop escolhido (derivado do padrao atual)
-------------------------------------------
Original (1 ciclo, 45 frames, terminava em END):
    0(6), 1(15), 0(6), 1(15), 0(3)
Novo (ciclo de 39 frames, repete para sempre via JUMP(0)):
    0(6), 1(12), 2(15), 3(6), JUMP(0)
Gramatica igual a do original: descanso curto no quadro 0 (6),
passagem pelo quadro 1, espera longa no ponto mais fundo -- que
agora e o quadro 2 (15, era o 1 no original) -- e retorno pelo
quadro 3 (6). Medido nos PNGs: frente quadro 1 e o pose de salto
original (sobe 2 px), quadros 2/3 sao a respiracao nova (desce 1 px
e retorno intermediario); traseiro 0 repouso, 1 desce 1 px, 2 desce
2 px, 3 retorno intermediario (1 px). A borda inferior nao se move
em nenhum quadro (56 na frente, 58 atras), entao o Treecko nao
afunda nem flutua durante o ciclo.

Por que nao precisa mudar o carregador
--------------------------------------
- O buffer de batalha ja comporta 4 quadros por lutador:
  AllocateMonSpritesGfx (src/battle_gfx_sfx_util.c) aloca
  MON_PIC_SIZE * 4 * MAX_BATTLERS_COUNT e liga frameImages[i][j]
  em ptr[i] + j * MON_PIC_SIZE. O LZ77 descomprime o stream inteiro
  (8192 bytes p/ 64x256), entao os 4 quadros chegam na WRAM sem
  tocar no carregador. O boneco do Substitute ja prova o desenho:
  BattleLoadSubstituteOrMonSpriteGfx copia o quadro 0 para os
  quadros 1-3, ou seja, o motor espera 4 quadros no buffer.
- A tabela de pics (.size = MON_PIC_SIZE) nao limita nada:
  DecompressPicFromTable ignora .size (o tamanho vem do cabecalho
  LZ). O Rayquaza ja tem front.png 64x256 no pin, com a mesma
  entrada de tabela -- o precedente existe.
- MAX_MON_PIC_FRAMES = 4 (include/constants/pokemon.h:307) e o
  motor ja suporta 4 quadros por sprite. Quadros extras custam
  0 tiles de VRAM: a troca de quadro copia os dados sobre os mesmos
  64 tiles (RequestSpriteFrameImageCopy, gflib/sprite.c:842-851).

Por que o JUMP(0) nao trava nada (auditoria de animEnded)
---------------------------------------------------------
Nenhum codigo espera o fim da animacao do sprite do Treecko:
- battle_main.c:2735 (SpriteCB_WildMonShowHealthbox) le animEnded
  da animacao 0, antes da animacao de entrada comecar -- nao e a
  nossa tabela.
- battle_main.c:3043 e do sprite do treinador (arremesso de objeto),
  nao do mon.
- pokemon_summary_screen.c:4162-4164 so escreve animEnded = FALSE
  nos icones de tipo (SwapMovesTypeSprites); nada le o animEnded
  do sprite do mon no Resumo.
- Transform / Substitute / troca de forma chamam
  StartSpriteAnim(sprite, gBattleMonForms[battler]) (0 para o
  Treecko), o que troca para a animacao 0 estatica e encerra o
  ciclo limpamente (battle_gfx_sfx_util.c:909, 994, 1039).
- A cena de evolucao nao usa a tabela de animacao do mon.
Efeito colateral conhecido e desejado: no Resumo o Treecko tambem
respira sem parar (PokemonSummaryDoMonAnimation -> StartSpriteAnim
(sprite, 1) com a mesma tabela, via CreateMonPicSprite_Affine).

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- Cada ancora abaixo ocorre exatamente 1 vez no seu arquivo.
- O marcador EDU_TREECKO_ANIM_4FRAMES esta ausente dos dois
  arquivos (segunda execucao imprime SKIP e sai 0 sem mudar nada).
- Os PNGs de origem sao 64x256, modo P, paleta == normal.pal do
  repo, indices < 16, e os quadros 0/1 (frente) e 0 (traseiro)
  sao pixel-identicos aos PNGs atuais do repo (prova de que a base
  esta certa e de que os quadros originais sobrevivem intactos).
- MAX_MON_PIC_FRAMES == 4 e ANIMCMD_JUMP existe (gflib/sprite.h).
- Os identificadores usados ja existem (SPECIES_TREECKO,
  SPECIES_SHINY_TAG, gMonFrontAnimsPtrTable, StartSpriteAnim).

Uso: apply_edu_treecko_anim_4frames.py [--dry-run] --repo <repo>
       [--assets <dir>]
  --dry-run: verifica todas as ancoras e os PNGs, imprime o que
    mudaria, sai 0 sem modificar nenhum arquivo.
  --assets: pasta com treecko_front_4frames_indexed.png e
    treecko_back_4frames_indexed.png (padrao: a pasta do script).
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: no fim, depois do passo atual da 1.6.5.
  Nao gera BPS, nao sobe nada, nao entra em v16-mega/scripts/.
"""

import argparse
import hashlib
import os
import shutil
import sys

MARKER = "EDU_TREECKO_ANIM_4FRAMES"

FRONT_SRC = "treecko_front_4frames_indexed.png"
BACK_SRC = "treecko_back_4frames_indexed.png"

FRONT_REL = "graphics/pokemon/treecko/anim_front.png"
BACK_REL = "graphics/pokemon/treecko/back.png"
PAL_REL = "graphics/pokemon/treecko/normal.pal"
ANIMS_REL = "src/data/pokemon_graphics/front_pic_anims.h"
POKEMON_REL = "src/pokemon.c"

ANIM_OLD = """static const union AnimCmd sAnim_Treecko_1[] =
{
    ANIMCMD_FRAME(0, 6),
    ANIMCMD_FRAME(1, 15),
    ANIMCMD_FRAME(0, 6),
    ANIMCMD_FRAME(1, 15),
    ANIMCMD_FRAME(0, 3),
    ANIMCMD_END,
};"""

ANIM_NEW = """// EDU_TREECKO_ANIM_4FRAMES: prototipo Treecko 4 quadros (frente C
// da 1.8). Ciclo suave 0-1-2-3-0, 39 frames, repete para sempre.
static const union AnimCmd sAnim_Treecko_1[] =
{
    ANIMCMD_FRAME(0, 6),
    ANIMCMD_FRAME(1, 12),
    ANIMCMD_FRAME(2, 15),
    ANIMCMD_FRAME(3, 6),
    ANIMCMD_JUMP(0),
};"""

TEMPLATE_OLD = """    gMultiuseSpriteTemplate.paletteTag = speciesTag;
    if (battlerPosition == B_POSITION_PLAYER_LEFT || battlerPosition == B_POSITION_PLAYER_RIGHT)
        gMultiuseSpriteTemplate.anims = gAnims_MonPic;"""

TEMPLATE_NEW = """    gMultiuseSpriteTemplate.paletteTag = speciesTag;
    if (battlerPosition == B_POSITION_PLAYER_LEFT || battlerPosition == B_POSITION_PLAYER_RIGHT)
    {
        // EDU_TREECKO_ANIM_4FRAMES: o traseiro do Treecko usa a mesma
        // tabela de quadros da frente (sAnim_Treecko_1), para o ciclo
        // 0-1-2-3 rodar tambem no sprite de costas.
        if (speciesTag == SPECIES_TREECKO || speciesTag == SPECIES_TREECKO + SPECIES_SHINY_TAG)
            gMultiuseSpriteTemplate.anims = gMonFrontAnimsPtrTable[SPECIES_TREECKO];
        else
            gMultiuseSpriteTemplate.anims = gAnims_MonPic;
    }"""

BACK_ANIM_OLD = """    else
    {
        LaunchAnimationTaskForBackSprite(sprite, GetSpeciesBackAnimSet(species));
        sprite->callback = SpriteCallbackDummy_2;
    }"""

BACK_ANIM_NEW = """    else
    {
        LaunchAnimationTaskForBackSprite(sprite, GetSpeciesBackAnimSet(species));
        // EDU_TREECKO_ANIM_4FRAMES: inicia o ciclo de quadros do
        // traseiro (mesma tabela da frente); so roda com animacoes
        // ligadas, como a frente (este else ja e esse caso).
        if (species == SPECIES_TREECKO)
            StartSpriteAnim(sprite, 1);
        sprite->callback = SpriteCallbackDummy_2;
    }"""


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="strict") as f:
        return f.read()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_jasc_pal(path):
    with open(path, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip() != ""]
    if len(lines) < 4 or lines[0] != "JASC-PAL":
        fail("paleta %s nao e JASC-PAL" % path)
    try:
        count = int(lines[2])
    except ValueError:
        fail("paleta %s: contagem invalida" % path)
    if count != 16 or len(lines) < 3 + count:
        fail("paleta %s: esperava 16 cores, achou %s" % (path, count))
    pal = []
    for ln in lines[3:3 + count]:
        parts = ln.split()
        if len(parts) != 3:
            fail("paleta %s: linha invalida %r" % (path, ln))
        pal.append(tuple(int(p) for p in parts))
    return pal


def check_png(path, expect_size, name):
    try:
        from PIL import Image
    except ImportError:
        fail("PIL (Pillow) nao disponivel; rode com o python3 do workspace")
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:  # noqa: BLE001 - qualquer erro de leitura e falha
        fail("nao consegui ler %s (%s): %s" % (name, path, e))
    if im.size != expect_size:
        fail("%s: tamanho %s, esperava %s" % (name, im.size, expect_size))
    if im.mode != "P":
        fail("%s: modo %s, esperava P (indexado)" % (name, im.mode))
    pal = im.getpalette()
    if pal is None or len(pal) < 48:
        fail("%s: sem paleta de 16 cores" % name)
    if max(im.getdata()) > 15 or min(im.getdata()) < 0:
        fail("%s: indice de pixel fora de 0-15" % name)
    return im


def frames(im, n):
    w, h = im.size
    fh = h // n
    if fh * n != h:
        fail("altura %d nao divide em %d quadros" % (h, n))
    return [im.crop((0, i * fh, w, (i + 1) * fh)) for i in range(n)]


def same_pixels(a, b):
    return list(a.getdata()) == list(b.getdata())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo (pin ff218fc)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--assets", default=None,
                    help="pasta com os PNGs indexados (padrao: pasta do script)")
    args = ap.parse_args()
    repo = args.repo
    assets = args.assets or os.path.dirname(os.path.abspath(__file__))
    dry = args.dry_run

    front_src = os.path.join(assets, FRONT_SRC)
    back_src = os.path.join(assets, BACK_SRC)
    front_dst = os.path.join(repo, FRONT_REL)
    back_dst = os.path.join(repo, BACK_REL)
    pal_path = os.path.join(repo, PAL_REL)
    anims_path = os.path.join(repo, ANIMS_REL)
    pokemon_path = os.path.join(repo, POKEMON_REL)

    for p in (front_src, back_src, front_dst, back_dst, pal_path,
              anims_path, pokemon_path):
        if not os.path.isfile(p):
            fail("arquivo nao existe: %s" % p)

    # --- precondicoes estaticas (nao dependem do estado aplicado) ---
    max_frames = None
    for line in read_text(os.path.join(repo, "include/constants/pokemon.h")).splitlines():
        line = line.strip()
        if line.startswith("#define MAX_MON_PIC_FRAMES"):
            max_frames = line.split()[-1]
    if max_frames != "4":
        fail("MAX_MON_PIC_FRAMES = %s, esperava 4" % max_frames)
    if "ANIMCMD_JUMP" not in read_text(os.path.join(repo, "gflib/sprite.h")):
        fail("ANIMCMD_JUMP nao existe em gflib/sprite.h")
    if "SPECIES_TREECKO" not in read_text(os.path.join(repo, "include/constants/species.h")):
        fail("SPECIES_TREECKO nao existe em include/constants/species.h")
    if "SPECIES_SHINY_TAG" not in read_text(os.path.join(repo, "include/constants/species.h")):
        fail("SPECIES_SHINY_TAG nao existe em include/constants/species.h")
    if "gMonFrontAnimsPtrTable" not in read_text(os.path.join(repo, "include/data.h")):
        fail("gMonFrontAnimsPtrTable nao declarado em include/data.h")
    if "StartSpriteAnim" not in read_text(os.path.join(repo, "gflib/sprite.h")):
        fail("StartSpriteAnim nao declarado em gflib/sprite.h")

    anims_text = read_text(anims_path)
    pokemon_text = read_text(pokemon_path)
    marker_anims = anims_text.count(MARKER)
    marker_pokemon = pokemon_text.count(MARKER)

    front_same = sha256_file(front_src) == sha256_file(front_dst)
    back_same = sha256_file(back_src) == sha256_file(back_dst)

    if marker_anims == 1 and marker_pokemon == 2:
        if front_same and back_same:
            print("SKIP: prototipo Treecko 4 quadros ja aplicado "
                  "(marcador presente, PNGs identicos)")
            return 0
        fail("estado parcial: marcador presente mas PNGs diferentes "
             "dos de origem; nao vou adivinhar o que aconteceu")
    if marker_anims != 0 or marker_pokemon != 0:
        fail("estado parcial: marcador em front_pic_anims.h=%d, "
             "pokemon.c=%d (esperava 0/0 ou 1/2)"
             % (marker_anims, marker_pokemon))

    # --- ancoras: cada uma exatamente 1 vez ---
    for label, text, anchor in (
        ("sAnim_Treecko_1", anims_text, ANIM_OLD),
        ("template do traseiro", pokemon_text, TEMPLATE_OLD),
        ("BattleAnimateBackSprite", pokemon_text, BACK_ANIM_OLD),
    ):
        n = text.count(anchor)
        if n != 1:
            fail("ancora %s: %d ocorrencias, esperava 1" % (label, n))

    # --- PNGs: origem e base ---
    repo_pal = parse_jasc_pal(pal_path)
    front_new = check_png(front_src, (64, 256), FRONT_SRC)
    back_new = check_png(back_src, (64, 256), BACK_SRC)
    front_old = check_png(front_dst, (64, 128), FRONT_REL)
    back_old = check_png(back_dst, (64, 64), BACK_REL)
    for label, im in (("frente nova", front_new), ("traseiro novo", back_new)):
        pal = [tuple(im.getpalette()[i * 3:(i + 1) * 3]) for i in range(16)]
        if pal != repo_pal:
            fail("paleta da %s difere de normal.pal" % label)
    nf = frames(front_new, 4)
    of = frames(front_old, 2)
    if not same_pixels(nf[0], of[0]):
        fail("quadro 0 da frente nova difere do original")
    if not same_pixels(nf[1], of[1]):
        fail("quadro 1 da frente nova difere do original")
    nb = frames(back_new, 4)
    ob = frames(back_old, 1)
    if not same_pixels(nb[0], ob[0]):
        fail("quadro 0 do traseiro novo difere do original")

    # --- texto novo nao pode trazer identificadores proibidos ---
    for bad in ("TEXT_COLOR_BLACK", "COMPOUND_STRING"):
        for label, text in (("ANIM_NEW", ANIM_NEW),
                            ("TEMPLATE_NEW", TEMPLATE_NEW),
                            ("BACK_ANIM_NEW", BACK_ANIM_NEW)):
            if bad in text:
                fail("identificador proibido %s em %s" % (bad, label))
    if "static " in TEMPLATE_NEW or "static " in BACK_ANIM_NEW:
        fail("codigo novo com static em src/*.c (regra da build #72)")

    print("ancoras OK: sAnim_Treecko_1, template do traseiro, "
          "BattleAnimateBackSprite (1 ocorrencia cada)")
    print("PNGs OK: frente 64x256 e traseiro 64x256, modo P, paleta == "
          "normal.pal, quadros originais intactos")
    print("mudancas: 2 PNGs + sAnim_Treecko_1 (0-1-2-3 + JUMP(0)) + "
          "anims do traseiro do Treecko + StartSpriteAnim no "
          "BattleAnimateBackSprite")
    if dry:
        print("DRY-RUN: nada escrito")
        return 0

    anims_new = anims_text.replace(ANIM_OLD, ANIM_NEW, 1)
    pokemon_new = pokemon_text.replace(TEMPLATE_OLD, TEMPLATE_NEW, 1)
    pokemon_new = pokemon_new.replace(BACK_ANIM_OLD, BACK_ANIM_NEW, 1)
    with open(anims_path, "w", encoding="utf-8") as f:
        f.write(anims_new)
    with open(pokemon_path, "w", encoding="utf-8") as f:
        f.write(pokemon_new)
    shutil.copyfile(front_src, front_dst)
    shutil.copyfile(back_src, back_dst)
    print("APLICADO: %s, %s, %s, %s" % (FRONT_REL, BACK_REL, ANIMS_REL, POKEMON_REL))
    return 0


if __name__ == "__main__":
    sys.exit(main())
