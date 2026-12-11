#!/usr/bin/env python3
r"""Charmander da intro do Birch em loop na SEGUNDA tela (Bug 3B da 1.7.3).

Sintoma (Eduardo, teste da 1.7.3 no mGBA, 2026-12-10 21:32 BRT): depois
de escolher o genero (e o nome), a cena volta para o Birch com o
Charmander na plataforma oval branca, texto "PARA MINHA CIDADE NATAL,
LITTLEROOT. AGORA ENTENDI!" -- e o Charmander fica parado. A primeira
tela ("E ASSIM QUE CHAMAMOS UM POKEMON.") ja anima em loop pelo fix do
Bug 3; a segunda tela nao.

Causa raiz (re-verificada por medicao propria, nao so pelo relato)
------------------------------------------------------------------
A segunda tela NAO e a mesma instancia do sprite da primeira tela, e
o helper do Bug 3 nao a cobre por DOIS motivos independentes -- nao
basta registrar mais um call site, o helper precisa ser generalizado:

1. O sprite e DESTRUIDO e RECRIADO entre as duas telas.
   ``Task_NewGameBirchSpeech_StartNamingScreen`` (``src/main_menu.c``)
   chama ``FreeAndDestroyMonPicSprite(gTasks[taskId].tLotadSpriteId)``
   antes da tela de nome; ao voltar,
   ``CB2_NewGameBirchSpeech_ReturnFromNamingScreen`` chama
   ``AddBirchSpeechObjects(taskId)``, que recria o mon com
   ``NewGameBirchSpeech_CreateLotadSprite`` -> ``CreateMonPicSprite_
   Affine(SPECIES_CHARMANDER, ...)``. O Charmander da segunda tela e
   um sprite novo, com estado de animacao zerado (``ResetSprite`` poe
   ``*sprite = sDummySprite``: ``animNum == 0``, ``animEnded ==
   FALSE``; ``CreateSpriteAt`` poe ``animBeginning == TRUE``).

2. Na segunda tela NAO ha lancamento de Pokebola, entao a animacao 1
   nunca e disparada e o callback nunca vira Dummy.
   - Tela 1: o lancamento (``SpriteCB_ReleasedMonFlyOut`` ->
     ``DoMonFrontSpriteAnimation``) da ``StartSpriteAnim(sprite, 1)``
     e a task de anim de frente termina em ``WaitAnimEnd``, que poe
     ``callback = SpriteCallbackDummy``. O helper do Bug 3 espera
     exatamente esse estado (``callback == SpriteCallbackDummy`` e
     ``animNum == 1``).
   - Tela 2: ``AddBirchSpeechObjects`` poe ``callback =
     SpriteCB_Null`` no sprite recriado e nada muda isso depois --
     nao ha sub-task de Pokebola, nao ha ``DoMonFrontSpriteAnimation``.
     O sprite nasce na animacao 0, ``sAnim_GeneralFrame0``
     (``src/data.c``: ``ANIMCMD_FRAME(0, 0), ANIMCMD_END`` -- um unico
     quadro estatico, termina em ~1 frame). Ou seja: na segunda tela
     o Charmander toca o quadro 0 estatico e congela nele para
     sempre; as duas guardas do helper do Bug 3 falham
     (``callback == SpriteCB_Null != SpriteCallbackDummy`` e
     ``animNum == 0 != 1``), entao mesmo chamando o helper na task
     da segunda tela ele seria no-op.

A tela exata: ``Task_NewGameBirchSpeech_ReshowBirchLotad`` mostra o
Birch e o Charmander de novo (x=100, y=75, ``invisible = FALSE``),
imprime ``gText_Birch_YourePlayer`` ("AH, ENTENDI! ... PARA MINHA
CIDADE NATAL, LITTLEROOT. AGORA ENTENDI!") e passa para
``Task_NewGameBirchSpeech_WaitForSpriteFadeInAndTextPrinter``, que
roda a cada frame enquanto o texto esta na tela. E a UNICA task que
roda com o Charmander visivel nessa janela: ``AreYouReady`` ja o
esconde no primeiro frame (``invisible = TRUE``).

O que muda (1 arquivo: ``src/main_menu.c``)
--------------------------------------------
1. O helper ``NewGameBirchSpeech_ReloopLotadAnim`` e generalizado:
   reinicia a animacao 1 quando o sprite esta visivel e ``animEnded``,
   e o callback e ``SpriteCallbackDummy`` (tela 1, pos-lancamento)
   OU ``SpriteCB_Null`` (tela 2, sprite recriado sem lancamento).
   A guarda de callback continua excluindo o lancamento: durante ele
   o callback nao e nem Dummy nem Null (callbacks de release/flyout
   e da task de anim de frente), entao o helper segue no-op la. A
   exigencia ``animNum == 1`` some porque na tela 2 o primeiro
   restart tem que acontecer com ``animNum == 0`` (anim 0 estatica);
   depois dele ``animNum`` vira 1 e o callback continua Null, entao
   exigir ``animNum == 1`` so no ramo Dummy faria o loop tocar uma
   vez so e parar. A tabela de anims do Charmander so tem 2 entradas
   (``SINGLE_ANIMATION``: ``{sAnim_GeneralFrame0, sAnim_Charmander_1}``),
   entao nao ha outro ``animNum`` possivel.
2. O helper passa a ser chamado tambem no topo de
   ``Task_NewGameBirchSpeech_WaitForSpriteFadeInAndTextPrinter``
   (antes do teste de ``tIsDoneFadingSprites``, para o mon animar
   ja durante o fade-in de reaparecimento). Os 2 call sites do Bug 3
   (``MainSpeech``, ``AndYouAre``) nao mudam.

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
  Birch) e so dentro das tres tasks da intro; batalha, Resumo e o
  resto do jogo nao passam por aqui -- o helper e ``static`` em
  ``main_menu.c`` e ninguem mais o chama. ``SpriteCB_Null`` ja tem
  forward declaration em ``main_menu.c`` (linha ~250), entao nenhuma
  declaracao nova e necessaria.
- Nenhum outro arquivo muda; nenhum PNG, nenhuma tabela, nenhum
  mecanismo de animacao.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- As mesmas do fix do Bug 3 (``sAnim_Charmander_1`` == FRAME(0,2),
  FRAME(1,46), FRAME(0,10), ANIMCMD_END, 58 frames; 0x
  ``ANIMCMD_JUMP(0)`` em ``front_pic_anims.h``; ``CreateLotadSprite``
  usa SPECIES_CHARMANDER; ``CreateMonPicSprite_Affine`` usa
  ``gMonFrontAnimsPtrTable``; cadeia do lancamento; ``WaitAnimEnd``
  depende de ``animEnded``).
- O fix do Bug 3 JA esta aplicado (marker ``EDU_BUG03_...`` presente
  1x, helper + 2 call sites). Este script roda DEPOIS dele na cadeia
  1.7.3; sem ele, falha (ordem).
- Causa da 3B: ``SINGLE_ANIMATION(Charmander)``;
  ``sAnim_GeneralFrame0`` == FRAME(0,0), END em ``src/data.c``;
  ``StartNamingScreen`` destroi o sprite (``FreeAndDestroyMonPic-
  Sprite(tLotadSpriteId)``); ``CB2_..._ReturnFromNamingScreen`` chama
  ``AddBirchSpeechObjects``; la, ``callback = SpriteCB_Null`` no
  sprite recriado; ``gText_Birch_YourePlayer`` contem "PARA MINHA
  CIDADE NATAL, LITTLEROOT."; ``ReshowBirchLotad`` mostra o sprite,
  imprime esse texto e avanca para
  ``WaitForSpriteFadeInAndTextPrinter``.
- As ancoras (bloco do helper do Bug 3 e cabecalho de
  ``WaitForSpriteFadeInAndTextPrinter``) ocorrem exatamente 1 vez
  cada; o marker deste fix esta ausente (ou: fix ja aplicado --
  marker presente + helper generalizado + 3 call sites -- segunda
  execucao imprime SKIP e sai 0).
- Todas as substituicoes sao calculadas em memoria primeiro; nada
  e escrito ate todas as pos-condicoes passarem.

Uso: apply_fix_bug3b_charmander_loop_pos_genero_173.py [--dry-run] --repo <repo>
  --dry-run: verifica ancoras e precondicoes, sai 0 sem modificar
    nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7.3, DEPOIS de
    apply_fix_bug03_charmander_loop_173.py (exige o Bug 3 aplicado).
  Nao gera BPS, nao sobe nada.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

MARKER_BUG3 = "EDU_BUG03_CHARMANDER_LOOP_173"
MARKER = "EDU_BUG03B_CHARMANDER_LOOP_POS_GENERO_173"

TARGET = "src/main_menu.c"
ANIMS_REL = "src/data/pokemon_graphics/front_pic_anims.h"
TRAINER_SPRITES_REL = "src/trainer_pokemon_sprites.c"
POKEBALL_REL = "src/pokeball.c"
POKEMON_REL = "src/pokemon.c"
POKEMON_ANIM_REL = "src/pokemon_animation.c"
DATA_C_REL = "src/data.c"
BIRCH_SPEECH_REL = "data/text/birch_speech.inc"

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

# Animacao 0 do Charmander: quadro estatico, termina em ~1 frame.
GENERAL_FRAME0 = (
    "static const union AnimCmd sAnim_GeneralFrame0[] =\n"
    "{\n"
    "    ANIMCMD_FRAME(0, 0),\n"
    "    ANIMCMD_END,\n"
    "};"
)

# Bloco do helper do Bug 3, byte-exato como o script do Bug 3 escreve
# (comentario + helper). E a ancora da generalizacao.
OLD_HELPER_BLOCK = (
    "// [EDU_BUG03_CHARMANDER_LOOP_173] Bug 3 da 1.7.3: o Charmander da intro ficava parado depois\n"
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
    "\n"
)

NEW_HELPER_BLOCK = (
    "// [EDU_BUG03_CHARMANDER_LOOP_173] Bug 3 da 1.7.3: o Charmander da intro ficava parado depois\n"
    "// de ~1 s. sAnim_Charmander_1 toca uma vez (58 frames) e termina em\n"
    "// ANIMCMD_END (revert do Bug 02, 1.7.2); restaurar ANIMCMD_JUMP(0)\n"
    "// globalmente reintroduziria o Bug 02 (a intro da batalha espera\n"
    "// animEnded). O loop vive so aqui, na intro: quando a animacao do\n"
    "// mon termina (animEnded) e o lancamento da Pokebola ja acabou\n"
    "// (callback == SpriteCallbackDummy), a animacao 1 e reiniciada.\n"
    "// So toca o sprite da intro (tLotadSpriteId) e so enquanto ele esta\n"
    "// visivel; batalha, Resumo e o resto do jogo nao sao tocados.\n"
    "// [EDU_BUG03B_CHARMANDER_LOOP_POS_GENERO_173] Bug 3B da 1.7.3: a segunda tela\n"
    "// da intro (pos-genero/nome, texto gText_Birch_YourePlayer) mostra um sprite\n"
    "// RECRIADO (o da tela 1 e destruido em StartNamingScreen e refeito por\n"
    "// AddBirchSpeechObjects ao voltar da tela de nome), sem lancamento de\n"
    "// Pokebola: o callback fica SpriteCB_Null e a animacao comeca na 0\n"
    "// (sAnim_GeneralFrame0, quadro estatico, termina em ~1 frame). Por isso a\n"
    "// guarda aceita os dois callbacks (Dummy = tela 1 pos-lancamento, Null =\n"
    "// tela 2 sem lancamento) e nao exige mais animNum == 1: o primeiro restart\n"
    "// da tela 2 acontece com animNum == 0, e depois dele animNum vira 1 com o\n"
    "// callback ainda Null. Durante o lancamento o callback nao e nem Dummy nem\n"
    "// Null, entao o helper segue no-op la. Call sites: MainSpeech, AndYouAre\n"
    "// (tela 1) e WaitForSpriteFadeInAndTextPrinter (tela 2).\n"
    "static void NewGameBirchSpeech_ReloopLotadAnim(u8 taskId)\n"
    "{\n"
    "    struct Sprite *sprite = &gSprites[gTasks[taskId].tLotadSpriteId];\n"
    "\n"
    "    if (!sprite->invisible\n"
    "        && sprite->animEnded\n"
    "        && (sprite->callback == SpriteCallbackDummy\n"
    "            || sprite->callback == SpriteCB_Null))\n"
    "        StartSpriteAnim(sprite, 1);\n"
    "}\n"
    "\n"
)

OLD_WAIT_HEAD = (
    "static void Task_NewGameBirchSpeech_WaitForSpriteFadeInAndTextPrinter(u8 taskId)\n"
    "{\n"
    "    if (gTasks[taskId].tIsDoneFadingSprites)\n"
)

NEW_WAIT_HEAD = (
    "static void Task_NewGameBirchSpeech_WaitForSpriteFadeInAndTextPrinter(u8 taskId)\n"
    "{\n"
    "    NewGameBirchSpeech_ReloopLotadAnim(taskId);\n"
    "    if (gTasks[taskId].tIsDoneFadingSprites)\n"
)

CALL = "    NewGameBirchSpeech_ReloopLotadAnim(taskId);\n"
HELPER_SIG = "static void NewGameBirchSpeech_ReloopLotadAnim(u8 taskId)"
# Corpo novo do helper (para a checagem de estado parcial / aplicado).
NEW_HELPER_GUARD = (
    "        && (sprite->callback == SpriteCallbackDummy\n"
    "            || sprite->callback == SpriteCB_Null))"
)
OLD_HELPER_GUARD = (
    "        && sprite->callback == SpriteCallbackDummy\n"
    "        && sprite->animNum == 1\n"
    "        && sprite->animEnded)"
)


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
    """Re-verifica a causa do Bug 3 e do Bug 3B na arvore, sem confiar
    no diagnostico. Devolve o sha256 de front_pic_anims.h."""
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
    if "SINGLE_ANIMATION(Charmander);" not in anims:
        fail("SINGLE_ANIMATION(Charmander) ausente em %s -- a tabela "
             "de anims do Charmander mudou" % ANIMS_REL)
    print("[OK] causa Bug 3: sAnim_Charmander_1 = 2+46+10 = 58 frames, "
          "termina em ANIMCMD_END; 0x ANIMCMD_JUMP(0) (pos-revert do "
          "Bug 02); SINGLE_ANIMATION(Charmander) -> "
          "{GeneralFrame0, Charmander_1}")

    data_c = read_text(root, DATA_C_REL)
    if GENERAL_FRAME0 not in data_c:
        fail("sAnim_GeneralFrame0 diferente do esperado em %s "
             "(FRAME(0,0), END -- quadro estatico)" % DATA_C_REL)
    print("[OK] causa 3B (1/4): sAnim_GeneralFrame0 = FRAME(0,0), END "
          "-- a animacao 0 do sprite recriado e estatica e termina "
          "em ~1 frame")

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
    print("[OK] lancamento (tela 1): ReleasedMonFlyOut -> "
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

    # --- causa especifica do Bug 3B: destroy + recreate sem lancamento
    if ("FreeAndDestroyMonPicSprite(gTasks[taskId].tLotadSpriteId);"
            not in main_menu):
        fail("StartNamingScreen nao destroi o sprite da intro em %s "
             "-- a segunda tela pode nao ser um sprite recriado"
             % TARGET)
    if "AddBirchSpeechObjects(taskId);" not in main_menu:
        fail("CB2_NewGameBirchSpeech_ReturnFromNamingScreen nao chama "
             "AddBirchSpeechObjects em %s" % TARGET)
    m_null = re.search(
        r"lotadSpriteId = NewGameBirchSpeech_CreateLotadSprite\(100, 0x4B\);\n"
        r"    gSprites\[lotadSpriteId\]\.callback = SpriteCB_Null;",
        main_menu)
    if not m_null:
        fail("AddBirchSpeechObjects nao recria o sprite com callback "
             "SpriteCB_Null em %s" % TARGET)
    if "static void SpriteCB_Null();" not in main_menu:
        fail("forward declaration de SpriteCB_Null ausente em %s -- o "
             "helper generalizado nao compilaria" % TARGET)
    print("[OK] causa 3B (2/4): StartNamingScreen destroi o sprite; "
          "ReturnFromNamingScreen recria via AddBirchSpeechObjects "
          "com callback SpriteCB_Null (sem lancamento na tela 2); "
          "SpriteCB_Null tem forward declaration")

    birch_speech = read_text(root, BIRCH_SPEECH_REL)
    if "PARA MINHA CIDADE NATAL, LITTLEROOT." not in birch_speech:
        fail("texto da segunda tela ausente em %s" % BIRCH_SPEECH_REL)
    if "gText_Birch_YourePlayer::" not in birch_speech:
        fail("gText_Birch_YourePlayer ausente em %s" % BIRCH_SPEECH_REL)
    print("[OK] causa 3B (3/4): gText_Birch_YourePlayer contem "
          "\"PARA MINHA CIDADE NATAL, LITTLEROOT. AGORA ENTENDI!\"")

    m_reshow = re.search(
        r"static void Task_NewGameBirchSpeech_ReshowBirchLotad\(u8 taskId\)\n"
        r"\{.*?StringExpandPlaceholders\(gStringVar4, gText_Birch_YourePlayer\);\n"
        r".*?gTasks\[taskId\]\.func = Task_NewGameBirchSpeech_WaitForSpriteFadeInAndTextPrinter;",
        main_menu, re.DOTALL)
    if not m_reshow:
        fail("ReshowBirchLotad nao mostra o sprite + imprime "
             "gText_Birch_YourePlayer + avanca para "
             "WaitForSpriteFadeInAndTextPrinter em %s" % TARGET)
    m_areyouready = re.search(
        r"static void Task_NewGameBirchSpeech_AreYouReady\(u8 taskId\)\n"
        r"\{\n"
        r"    u8 spriteId;\n"
        r"\n"
        r"    if \(gTasks\[taskId\]\.tIsDoneFadingSprites\)\n"
        r"    \{\n"
        r"        gSprites\[gTasks\[taskId\]\.tBirchSpriteId\]\.invisible = TRUE;\n"
        r"        gSprites\[gTasks\[taskId\]\.tLotadSpriteId\]\.invisible = TRUE;",
        main_menu)
    if not m_areyouready:
        fail("AreYouReady nao esconde o sprite no primeiro frame em "
             "%s -- a janela da segunda tela pode ser outra" % TARGET)
    print("[OK] causa 3B (4/4): ReshowBirchLotad -> "
          "WaitForSpriteFadeInAndTextPrinter e a unica task com o "
          "Charmander visivel na tela 2; AreYouReady ja o esconde")

    # --- ordem: o fix do Bug 3 tem que estar aplicado ---------------
    if main_menu.count(MARKER_BUG3) != 1:
        fail("marker do Bug 3 (%s) ocorre %d vezes em %s -- aplique "
             "apply_fix_bug03_charmander_loop_173.py primeiro"
             % (MARKER_BUG3, main_menu.count(MARKER_BUG3), TARGET))
    if HELPER_SIG not in main_menu:
        fail("helper do Bug 3 ausente em %s -- aplique o fix do Bug 3 "
             "primeiro" % TARGET)
    if main_menu.count(CALL) != 2:
        fail("fix do Bug 3 incompleto: %d call sites em %s (esperava "
             "2: MainSpeech, AndYouAre) -- aplique o fix do Bug 3 "
             "primeiro" % (main_menu.count(CALL), TARGET))
    print("[OK] ordem: fix do Bug 3 aplicado (marker + helper + "
          "2 call sites); este script roda depois dele")
    return sha256_text(anims)


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)

    # --- ja aplicado / estado parcial -------------------------------
    # (ANTES de check_cause: depois de aplicado ha 3 call sites, e a
    # checagem de ordem do Bug 3 espera 2 -- a re-execucao tem que
    # cair aqui, nao la.)
    marker_count = content.count(MARKER)
    if marker_count > 1:
        fail("marker %s ocorre %d vezes" % (MARKER, marker_count))
    if marker_count == 1:
        if NEW_HELPER_GUARD not in content:
            fail("estado parcial: marker presente mas helper nao "
                 "generalizado (guarda Dummy/Null ausente)")
        if OLD_HELPER_GUARD in content:
            fail("estado parcial: marker presente mas guarda antiga "
                 "do Bug 3 ainda presente")
        if content.count(CALL) != 3:
            fail("estado parcial: marker presente mas %d call sites "
                 "(esperava 3)" % content.count(CALL))
        if OLD_WAIT_HEAD in content:
            fail("estado parcial: marker presente mas cabecalho de "
                 "WaitForSpriteFadeInAndTextPrinter sem o call site")
        print("SKIP: fix do Bug 3B ja aplicado (marker presente, "
              "helper generalizado + 3 call sites)")
        return "SKIPPED"

    anims_sha_before = check_cause(root)

    # --- ancoras: exatamente uma vez cada ---------------------------
    if content.count(OLD_HELPER_BLOCK) != 1:
        fail("ancora do helper do Bug 3 ocorre %d vezes em %s "
             "(esperava 1 -- o fix do Bug 3 esta aplicado mas o bloco "
             "do helper difere do esperado)"
             % (content.count(OLD_HELPER_BLOCK), TARGET))
    if content.count(OLD_WAIT_HEAD) != 1:
        fail("ancora WaitForSpriteFadeInAndTextPrinter ocorre %d "
             "vezes em %s (esperava 1)"
             % (content.count(OLD_WAIT_HEAD), TARGET))
    print("[OK] ancoras: bloco do helper do Bug 3 e cabecalho de "
          "WaitForSpriteFadeInAndTextPrinter, 1x cada")

    patched = content.replace(OLD_HELPER_BLOCK, NEW_HELPER_BLOCK, 1)
    patched = patched.replace(OLD_WAIT_HEAD, NEW_WAIT_HEAD, 1)

    # --- pos-condicoes ----------------------------------------------
    if patched.count(MARKER) != 1:
        fail("pos-condicao: marker 3B != 1 apos o patch")
    if patched.count(MARKER_BUG3) != 1:
        fail("pos-condicao: marker do Bug 3 != 1 apos o patch")
    if patched.count(HELPER_SIG) != 1:
        fail("pos-condicao: helper != 1 apos o patch")
    if patched.count(CALL) != 3:
        fail("pos-condicao: call sites != 3 apos o patch")
    if OLD_HELPER_BLOCK in patched or OLD_WAIT_HEAD in patched:
        fail("pos-condicao: ancora antiga ainda presente apos o patch")
    if OLD_HELPER_GUARD in patched:
        fail("pos-condicao: guarda antiga do helper ainda presente")
    if NEW_HELPER_GUARD not in patched:
        fail("pos-condicao: guarda generalizada ausente apos o patch")
    # O helper so pode referenciar o sprite da intro e a animacao 1.
    helper_body = patched.split(HELPER_SIG, 1)[1].split("\n}\n", 1)[0]
    if "tLotadSpriteId" not in helper_body:
        fail("pos-condicao: helper nao usa tLotadSpriteId")
    if "StartSpriteAnim(sprite, 1)" not in helper_body:
        fail("pos-condicao: helper nao reinicia a animacao 1")
    if "animEnded" not in helper_body:
        fail("pos-condicao: helper sem a guarda animEnded")
    if ("SpriteCallbackDummy" not in helper_body
            or "SpriteCB_Null" not in helper_body):
        fail("pos-condicao: helper sem as duas guardas de callback "
             "(Dummy + Null)")
    if "animNum == 1" in helper_body:
        fail("pos-condicao: helper ainda exige animNum == 1 (a tela 2 "
             "comeca com animNum == 0)")
    # Sem ANIMCMD_JUMP no CODIGO (os comentarios do helper mencionam
    # o nome em prosa -- por isso as linhas de comentario sao
    # excluidas antes do teste).
    code_only = "\n".join(
        ln for ln in patched.splitlines()
        if not ln.lstrip().startswith("//"))
    if "ANIMCMD_JUMP" in code_only:
        fail("pos-condicao: ANIMCMD_JUMP apareceu no codigo de %s" % TARGET)
    # A funcao da tela 2 continua avancando para AreYouReady.
    if ("gTasks[taskId].func = Task_NewGameBirchSpeech_AreYouReady;"
            not in patched):
        fail("pos-condicao: WaitForSpriteFadeInAndTextPrinter nao "
             "avanca mais para AreYouReady")
    print("[OK] pos-condicoes: marker 3B 1x, helper generalizado 1x, "
          "3 call sites (MainSpeech, AndYouAre, "
          "WaitForSpriteFadeInAndTextPrinter), sem ANIMCMD_JUMP, "
          "helper guardado por animEnded + callback Dummy/Null")

    # front_pic_anims.h nao pode ter mudado (o script nem o abre
    # para escrita, mas confere de qualquer forma).
    anims_sha_after = sha256_text(read_text(root, ANIMS_REL))
    if anims_sha_after != anims_sha_before:
        fail("pos-condicao: %s mudou (sha %s -> %s)"
             % (ANIMS_REL, anims_sha_before[:8], anims_sha_after[:8]))
    print("[OK] %s byte-identico (sha %s...)"
          % (ANIMS_REL, anims_sha_before[:8]))

    print("mudanca: %s: helper NewGameBirchSpeech_ReloopLotadAnim "
          "generalizado (callback Dummy ou Null) + 1 call site "
          "(WaitForSpriteFadeInAndTextPrinter); nenhum outro arquivo "
          "muda" % TARGET)
    if dry_run:
        print("DRY-RUN OK: 2/2 ancoras + causa verificada; nada escrito")
        return "DRY-RUN OK"

    (root / TARGET).write_text(patched, encoding="utf-8", newline="\n")
    print("APLICADO: %s (Bug 3B da 1.7.3 -- Charmander da intro em "
          "loop tambem na tela pos-genero)" % TARGET)
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Loop da animacao do Charmander tambem na segunda "
                    "tela da intro do Birch (Bug 3B da 1.7.3; estende o "
                    "fix do Bug 3, sem tocar front_pic_anims.h nem a "
                    "batalha).")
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
