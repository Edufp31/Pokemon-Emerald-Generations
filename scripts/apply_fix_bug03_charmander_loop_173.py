#!/usr/bin/env python3
r"""Charmander da intro do Birch em loop (Bug 3 da 1.7.3).

Sintoma (Eduardo, teste da 1.7.2 no mGBA, 2026-12-10): na tela
"E ASSIM QUE CHAMAMOS UM POKEMON.", o Charmander esta parado.

Causa raiz (re-verificada por medicao propria, ver
grafica-18/scratch-bugs-173/DIAGNOSTICO-173.md, secao Bug 3)
------------------------------------------------------------
- O sprite do mon da intro e criado por
  ``NewGameBirchSpeech_CreateLotadSprite`` -> ``CreateMonPicSprite_Affine
  (SPECIES_CHARMANDER, ...)`` (``src/main_menu.c``; comentario
  ``EDUFIX_BIRCH_CHARMANDER``: o mon da intro e o Charmander, nao o
  Lotad -- Generations v1.4).
- ``CreateMonPicSprite_Affine`` (``src/trainer_pokemon_sprites.c``)
  usa ``sCreatingSpriteTemplate.anims =
  gMonFrontAnimsPtrTable[species]`` -- a animacao e a tabela de
  animacao do front sprite da especie.
- A tabela do Charmander, ``sAnim_Charmander_1``
  (``src/data/pokemon_graphics/front_pic_anims.h``), e
  ``FRAME(0, 2), FRAME(1, 46), FRAME(0, 10), ANIMCMD_END`` -- 58
  frames (~1 s): toca uma vez e congela no quadro 0.
- O script do revert do Bug 02
  (``grafica-18/upload-17/scripts/fix_bug02_revert_expansao_b_17.py``)
  trocou ``ANIMCMD_JUMP(0)`` -> ``ANIMCMD_END`` no final de 383
  tabelas ``_1`` em ``front_pic_anims.h``, incluindo a do Charmander.
  Na 1.7 (expansao B) o mon ficava em loop; na 1.7.2 (revert) toca
  uma vez e para. O Eduardo assiste ao texto por varios segundos e
  ve ele parado.

O que muda (2 edicoes + 1 helper, 1 arquivo: ``src/main_menu.c``)
-----------------------------------------------------------------
1. Novo helper estatico ``NewGameBirchSpeech_ReloopLotadAnim``,
   logo antes de ``Task_NewGameBirchSpeech_MainSpeech``: quando a
   animacao do mon da intro termina (``animEnded``) e o lancamento
   da Pokebola ja acabou (``callback == SpriteCallbackDummy`` -- o
   mesmo estado que ``Task_NewGameBirchSpeechSub_WaitForLotad``
   espera), a animacao 1 e reiniciada com ``StartSpriteAnim(sprite,
   1)``. O ciclo de 58 frames passa a repetir (~1 vez por segundo)
   enquanto o mon estiver visivel.
2. O helper e chamado no topo de ``Task_NewGameBirchSpeech_MainSpeech``
   (texto "E ASSIM QUE CHAMAMOS UM POKEMON." na tela) e de
   ``Task_NewGameBirchSpeech_AndYouAre`` (texto seguinte, mon ainda
   visivel). As duas rodam a cada frame enquanto o usuario le o
   texto -- ou seja, cobrem toda a janela em que o Charmander esta
   na tela. Antes do mon aparecer (``invisible``) e durante o
   lancamento da Pokebola (callback ainda nao e Dummy) o helper e
   no-op; depois do fade (sprites escondidos em
   ``Task_NewGameBirchSpeech_StartPlayerFadeIn``) ele nao e mais
   chamado.

Por que isto NAO reintroduz o Bug 02 (batalha travada)
------------------------------------------------------
- ``src/data/pokemon_graphics/front_pic_anims.h`` NAO e tocado:
  ``sAnim_Charmander_1`` continua terminando em ``ANIMCMD_END`` e
  ``animEnded`` continua sendo setado -- a intro da batalha
  (``WaitAnimEnd`` em ``src/pokemon_animation.c``) continua
  completando. O script verifica o sha256 desse arquivo antes e
  depois e falha se ele mudar, e exige 0 ocorrencias de
  ``ANIMCMD_JUMP(0)`` nele (estado pos-revert do Bug 02; se o
  revert nao estiver aplicado, nada e feito).
- So o sprite da intro e tocado (``tLotadSpriteId`` da task do
  Birch) e so dentro das duas tasks da intro; batalha, Resumo e o
  resto do jogo nao passam por aqui -- o helper e ``static`` em
  ``main_menu.c`` e ninguem mais o chama.
- Nenhum outro arquivo muda; nenhum PNG, nenhuma tabela, nenhum
  mecanismo de animacao.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- ``sAnim_Charmander_1`` == FRAME(0,2), FRAME(1,46), FRAME(0,10),
  ANIMCMD_END (58 frames), e 0x ``ANIMCMD_JUMP(0)`` em
  ``front_pic_anims.h`` (estado pos-revert do Bug 02).
- ``NewGameBirchSpeech_CreateLotadSprite`` usa SPECIES_CHARMANDER.
- ``CreateMonPicSprite_Affine`` usa ``gMonFrontAnimsPtrTable``.
- ``SpriteCB_ReleasedMonFlyOut`` chama ``DoMonFrontSpriteAnimation``
  e ``DoMonFrontSpriteAnimation`` da ``StartSpriteAnim(sprite, 1)``
  para especies com dois quadros -- e o ``WaitForLotad`` espera
  ``callback == SpriteCallbackDummy`` (o estado que o helper usa
  como "lancamento terminado").
- As duas ancoras em ``src/main_menu.c`` ocorrem exatamente 1 vez
  cada; o marker deste fix esta ausente (ou: fix ja aplicado --
  marker presente + helper + 2 call sites -- segunda execucao
  imprime SKIP e sai 0).
- Todas as substituicoes sao calculadas em memoria primeiro; nada
  e escrito ate todas as pos-condicoes passarem.

Uso: apply_fix_bug03_charmander_loop_173.py [--dry-run] --repo <repo>
  --dry-run: verifica ancoras e precondicoes, sai 0 sem modificar
    nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7.3, independente dos outros fixes da 1.7.3
    (só toca src/main_menu.c, nas tasks da intro do Birch).
  Nao gera BPS, nao sobe nada.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

MARKER = "EDU_BUG03_CHARMANDER_LOOP_173"

TARGET = "src/main_menu.c"
ANIMS_REL = "src/data/pokemon_graphics/front_pic_anims.h"
TRAINER_SPRITES_REL = "src/trainer_pokemon_sprites.c"
POKEBALL_REL = "src/pokeball.c"
POKEMON_REL = "src/pokemon.c"
POKEMON_ANIM_REL = "src/pokemon_animation.c"

# sAnim_Charmander_1 exata, medida na arvore (58 frames, termina END).
CHARMANDER_ANIM_1 = (
    "static const union AnimCmd sAnim_Charmander_1[] =\n"
    "{\n"
    "    ANIMCMD_FRAME(0, 2),\n"
    "    ANIMCMD_FRAME(1, 46),\n"
    "    ANIMCMD_FRAME(0, 10),\n"
    "    ANIMCMD_END,\n"
    "};"
)

OLD_MAINSPEECH = (
    "static void Task_NewGameBirchSpeech_MainSpeech(u8 taskId)\n"
    "{\n"
    "    if (!RunTextPrintersAndIsPrinter0Active())\n"
    "    {\n"
    "        StringExpandPlaceholders(gStringVar4, gText_Birch_MainSpeech);\n"
    "        AddTextPrinterForMessage(TRUE);\n"
    "        gTasks[taskId].func = Task_NewGameBirchSpeech_AndYouAre;\n"
    "    }\n"
    "}\n"
)

HELPER = (
    "// [%s] Bug 3 da 1.7.3: o Charmander da intro ficava parado depois\n"
    "// de ~1 s. sAnim_Charmander_1 toca uma vez (58 frames) e termina em\n"
    "// ANIMCMD_END (revert do Bug 02, 1.7.2); restaurar ANIMCMD_JUMP(0)\n"
    "// globalmente reintroduziria o Bug 02 (a intro da batalha espera\n"
    "// animEnded). O loop vive so aqui, na intro: quando a animacao do\n"
    "// mon termina (animEnded) e o lancamento da Pokebola ja acabou\n"
    "// (callback == SpriteCallbackDummy), a animacao 1 e reiniciada.\n"
    "// So toca o sprite da intro (tLotadSpriteId) e so enquanto ele esta\n"
    "// visivel; batalha, Resumo e o resto do jogo nao sao tocados.\n"
    "static void NewGameBirchSpeech_ReloopLotadAnim(u8 taskId)\n"
    "{\n"
    "    struct Sprite *sprite = &gSprites[gTasks[taskId].tLotadSpriteId];\n"
    "\n"
    "    if (!sprite->invisible\n"
    "        && sprite->callback == SpriteCallbackDummy\n"
    "        && sprite->animNum == 1\n"
    "        && sprite->animEnded)\n"
    "        StartSpriteAnim(sprite, 1);\n"
    "}\n"
    "\n" % MARKER
)

NEW_MAINSPEECH = (
    HELPER
    + "static void Task_NewGameBirchSpeech_MainSpeech(u8 taskId)\n"
    "{\n"
    "    NewGameBirchSpeech_ReloopLotadAnim(taskId);\n"
    "    if (!RunTextPrintersAndIsPrinter0Active())\n"
    "    {\n"
    "        StringExpandPlaceholders(gStringVar4, gText_Birch_MainSpeech);\n"
    "        AddTextPrinterForMessage(TRUE);\n"
    "        gTasks[taskId].func = Task_NewGameBirchSpeech_AndYouAre;\n"
    "    }\n"
    "}\n"
)

OLD_ANDYOUARE_HEAD = (
    "static void Task_NewGameBirchSpeech_AndYouAre(u8 taskId)\n"
    "{\n"
    "    if (!RunTextPrintersAndIsPrinter0Active())\n"
    "    {\n"
    "        sStartedPokeBallTask = FALSE;\n"
)

NEW_ANDYOUARE_HEAD = (
    "static void Task_NewGameBirchSpeech_AndYouAre(u8 taskId)\n"
    "{\n"
    "    NewGameBirchSpeech_ReloopLotadAnim(taskId);\n"
    "    if (!RunTextPrintersAndIsPrinter0Active())\n"
    "    {\n"
    "        sStartedPokeBallTask = FALSE;\n"
)

CALL = "    NewGameBirchSpeech_ReloopLotadAnim(taskId);\n"
HELPER_SIG = "static void NewGameBirchSpeech_ReloopLotadAnim(u8 taskId)"


def fail(msg: str) -> None:
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        fail("arquivo nao existe: %s" % path)
    raw = path.read_bytes()
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % relative)
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % relative)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_cause(root: Path) -> str:
    """Re-verifica a causa do Bug 3 na arvore, sem confiar no
    diagnostico. Devolve o sha256 de front_pic_anims.h."""
    anims = read_text(root, ANIMS_REL)
    if CHARMANDER_ANIM_1 not in anims:
        fail("sAnim_Charmander_1 diferente do esperado em %s "
             "(ritmo 2+46+10=58 frames terminando em ANIMCMD_END)"
             % ANIMS_REL)
    if anims.count(CHARMANDER_ANIM_1) != 1:
        fail("sAnim_Charmander_1 ocorre %d vezes em %s"
             % (anims.count(CHARMANDER_ANIM_1), ANIMS_REL))
    n_jump = anims.count("ANIMCMD_JUMP(0)")
    if n_jump != 0:
        fail("%s tem %d ANIMCMD_JUMP(0) -- o revert do Bug 02 nao "
             "esta aplicado; aplique "
             "fix_bug02_revert_expansao_b_17.py primeiro" % (ANIMS_REL, n_jump))
    print("[OK] causa: sAnim_Charmander_1 = 2+46+10 = 58 frames, "
          "termina em ANIMCMD_END; 0x ANIMCMD_JUMP(0) no arquivo "
          "(estado pos-revert do Bug 02)")

    main_menu = read_text(root, TARGET)
    if "SPECIES_CHARMANDER" not in main_menu:
        fail("SPECIES_CHARMANDER ausente em %s" % TARGET)
    m = re.search(
        r"static u8 NewGameBirchSpeech_CreateLotadSprite\(u8 x, u8 y\)\n"
        r"\{\n"
        r"    return CreateMonPicSprite_Affine\(SPECIES_CHARMANDER, ",
        main_menu)
    if not m:
        fail("NewGameBirchSpeech_CreateLotadSprite nao cria o sprite "
             "com SPECIES_CHARMANDER em %s" % TARGET)
    print("[OK] intro: NewGameBirchSpeech_CreateLotadSprite usa "
          "SPECIES_CHARMANDER")

    trainer_sprites = read_text(root, TRAINER_SPRITES_REL)
    if ("sCreatingSpriteTemplate.anims = "
            "gMonFrontAnimsPtrTable[species]") not in trainer_sprites:
        fail("CreateMonPicSprite_Affine nao usa "
             "gMonFrontAnimsPtrTable[species] em %s" % TRAINER_SPRITES_REL)
    print("[OK] CreateMonPicSprite_Affine usa "
          "gMonFrontAnimsPtrTable[species]")

    pokeball = read_text(root, POKEBALL_REL)
    if "DoMonFrontSpriteAnimation(&gSprites[monSpriteId]" not in pokeball:
        fail("SpriteCB_ReleasedMonFlyOut nao chama "
             "DoMonFrontSpriteAnimation em %s" % POKEBALL_REL)
    pokemon = read_text(root, POKEMON_REL)
    if "StartSpriteAnim(sprite, 1);" not in pokemon:
        fail("DoMonFrontSpriteAnimation nao da StartSpriteAnim(sprite, "
             "1) em %s" % POKEMON_REL)
    if "if (sprite->callback != SpriteCallbackDummy)" not in main_menu:
        fail("WaitForLotad nao espera callback == SpriteCallbackDummy "
             "em %s" % TARGET)
    print("[OK] lancamento: ReleasedMonFlyOut -> "
          "DoMonFrontSpriteAnimation -> StartSpriteAnim(sprite, 1); "
          "WaitForLotad espera callback == SpriteCallbackDummy")

    anim_c = read_text(root, POKEMON_ANIM_REL)
    if ("static void WaitAnimEnd(struct Sprite *sprite)\n"
            "{\n"
            "    if (sprite->animEnded)\n"
            "        sprite->callback = SpriteCallbackDummy;\n"
            "}") not in anim_c:
        fail("WaitAnimEnd diferente do esperado em %s -- a batalha "
             "ainda depende de animEnded?" % POKEMON_ANIM_REL)
    print("[OK] batalha: WaitAnimEnd (pokemon_animation.c) continua "
          "dependendo de animEnded -- o fix nao pode tocar nisso")
    return sha256_text(anims)


def patch(root: Path, dry_run: bool) -> str:
    anims_sha_before = check_cause(root)
    content = read_text(root, TARGET)

    # --- ja aplicado / estado parcial -------------------------------
    marker_count = content.count(MARKER)
    if marker_count > 1:
        fail("marker %s ocorre %d vezes" % (MARKER, marker_count))
    if marker_count == 1:
        if HELPER_SIG not in content:
            fail("estado parcial: marker presente mas helper ausente")
        if content.count(CALL) != 2:
            fail("estado parcial: marker presente mas %d call sites "
                 "(esperava 2)" % content.count(CALL))
        if OLD_MAINSPEECH in content or OLD_ANDYOUARE_HEAD in content:
            fail("estado parcial: marker presente mas ancora antiga "
                 "ainda presente")
        print("SKIP: fix do Bug 3 ja aplicado (marker presente, "
              "helper + 2 call sites)")
        return "SKIPPED"

    # --- ancoras: exatamente uma vez cada ---------------------------
    if content.count(OLD_MAINSPEECH) != 1:
        fail("ancora MainSpeech ocorre %d vezes em %s (esperava 1)"
             % (content.count(OLD_MAINSPEECH), TARGET))
    if content.count(OLD_ANDYOUARE_HEAD) != 1:
        fail("ancora AndYouAre ocorre %d vezes em %s (esperava 1)"
             % (content.count(OLD_ANDYOUARE_HEAD), TARGET))
    print("[OK] ancoras MainSpeech e AndYouAre encontradas exatamente "
          "1x cada")

    patched = content.replace(OLD_MAINSPEECH, NEW_MAINSPEECH, 1)
    patched = patched.replace(OLD_ANDYOUARE_HEAD, NEW_ANDYOUARE_HEAD, 1)

    # --- pos-condicoes ----------------------------------------------
    if patched.count(MARKER) != 1:
        fail("pos-condicao: marker != 1 apos o patch")
    if patched.count(HELPER_SIG) != 1:
        fail("pos-condicao: helper != 1 apos o patch")
    if patched.count(CALL) != 2:
        fail("pos-condicao: call sites != 2 apos o patch")
    if OLD_MAINSPEECH in patched or OLD_ANDYOUARE_HEAD in patched:
        fail("pos-condicao: ancora antiga ainda presente apos o patch")
    # Sem ANIMCMD_JUMP no CODIGO (o comentario do helper menciona o
    # nome em prosa -- por isso as linhas de comentario sao excluidas
    # antes do teste).
    code_only = "\n".join(
        ln for ln in patched.splitlines()
        if not ln.lstrip().startswith("//"))
    if "ANIMCMD_JUMP" in code_only:
        fail("pos-condicao: ANIMCMD_JUMP apareceu no codigo de %s" % TARGET)
    # O helper so pode referenciar o sprite da intro e a animacao 1.
    helper_body = patched.split(HELPER_SIG, 1)[1].split("\n}\n", 1)[0]
    if "tLotadSpriteId" not in helper_body:
        fail("pos-condicao: helper nao usa tLotadSpriteId")
    if "StartSpriteAnim(sprite, 1)" not in helper_body:
        fail("pos-condicao: helper nao reinicia a animacao 1")
    if "animEnded" not in helper_body or "SpriteCallbackDummy" not in helper_body:
        fail("pos-condicao: helper sem as guardas animEnded/callback")
    print("[OK] pos-condicoes: marker 1x, helper 1x, 2 call sites, "
          "sem ANIMCMD_JUMP, helper guardado por animEnded + "
          "SpriteCallbackDummy + animNum == 1")

    # front_pic_anims.h nao pode ter mudado (o script nem o abre
    # para escrita, mas confere de qualquer forma).
    anims_sha_after = sha256_text(read_text(root, ANIMS_REL))
    if anims_sha_after != anims_sha_before:
        fail("pos-condicao: %s mudou (sha %s -> %s)"
             % (ANIMS_REL, anims_sha_before[:8], anims_sha_after[:8]))
    print("[OK] %s byte-identico (sha %s...)"
          % (ANIMS_REL, anims_sha_before[:8]))

    print("mudanca: %s: +helper NewGameBirchSpeech_ReloopLotadAnim "
          "(1x) + 2 call sites (MainSpeech, AndYouAre); nenhum outro "
          "arquivo muda" % TARGET)
    if dry_run:
        print("DRY-RUN OK: 2/2 ancoras + causa verificada; nada escrito")
        return "DRY-RUN OK"

    (root / TARGET).write_text(patched, encoding="utf-8", newline="\n")
    print("APLICADO: %s (Bug 3 da 1.7.3 -- Charmander da intro em loop)"
          % TARGET)
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Loop da animacao do Charmander so na intro do "
                    "Birch (Bug 3 da 1.7.3; sem tocar front_pic_anims.h "
                    "nem a batalha).")
    parser.add_argument("--repo", default=".",
                        help="path da arvore (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verifica ancoras e causa, nao escreve nada")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
