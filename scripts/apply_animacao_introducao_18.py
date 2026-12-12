#!/usr/bin/env python3
r"""Animacao de introducao da Soul Gold adaptada para o Generations (1.8).

O que o Eduardo aprovou (2026-12-11 ~01:19 BRT): "eu gostaria muito de
fazer isso aqui, essa animacao de introducao" -- o video de 23 s da Soul
Gold: (1) logo "Pokemon" com um brilho varrendo as letras; (2) tela de
aviso (fanwork / so baixar do site oficial); (3) "POWERED BY PRET x RHH";
(4) logo com brilho de novo; (5) titulo com Ho-Oh + Lugia, "SOULGOLD" e
"PRESS START" piscando. A adaptacao, como ele pediu: o brilho + o titulo
+ PRESS START, com o RAYQUAZA (nosso mascote) no lugar de Ho-Oh/Lugia e
"GENERATIONS" + EDUFP no lugar de "SOULGOLD". A tela do hackdex e o
"POWERED BY PRET x RHH" NAO sao copiados (marcas deles); o equivalente
nosso e a tela de aviso em pt-BR + o credito EDUFP que ja esta no titulo.

O que este script faz (4 ficheiros de codigo + 3 de arte):
  src/title_screen.c -- FASE 0 NOVA antes da fase 1: so o logo (BG2) sobre
    fundo preto, com dois brilhos varrendo o logo (DOUBLE e SINGLE, os
    mesmos do vanilla). O titulo vanilla ja mostra so o logo na fase 1,
    com BG0 (Rayquaza) e BG1 (nuvens) desligados ate a fase 2; a fase 0
    aproveita isso e so apaga o clareamento (BLDCNT/BLDY) e poe a cor 0
    da paleta em preto, restaurando tudo ao entrar na fase 1. Qualquer
    botao pula a fase 0 (e a fase 1 recomeca cheia, como o vanilla faz
    ao pular uma fase). As fases 1/2/3 do vanilla NAO mudam.
  src/intro.c -- TELA DE AVISO NOVA entre a intro do Birch e o titulo:
    fullscreen 4bpp (mesmo padrao da tela de copyright), fade-in do
    preto, ~3 s (180 frames) ou qualquer botao, fade-out para o preto
    e titulo. So aparece UMA vez por boot (no loop do titulo -- musica
    acabou -> copyright -> intro -> titulo -- nao repete).
  src/graphics.c + include/graphics.h -- INCBINs/externs da arte do aviso
    (gEduAviso_*), ao lado dos do copyright.
  graphics/intro/edu_aviso.{png,bin,pal} -- arte FINAL do aviso entregue
    pelo ChatGPT (arte-final/), com a provisoria apenas como fallback se a
    final nao estiver no pacote. O script instala ficheiros ausentes e
    substitui somente a arte provisoria conhecida (por SHA-256); arte
    diferente ja presente na arvore e preservada.

Pre-condicao (fail-high): o titulo vanilla + GENERATIONS/EDUFP ja tem de
estar aplicado (marker EDU_TITULO_VANILLA_19, script
apply_titulo_vanilla_generations_19.py, 19b passo 160). Se a arvore ainda
tem o titulo edu_v06, rode o 19b primeiro -- este script nao toca no
edu_v06. Verificado na cadeia real: arvore edu_v06 (tree-fixed, 1.7) ->
19b (22 substituicoes, OK) -> este script. Ancora no pin sozinho NAO
basta (licao da CI #117 da 1.7.4).

O que NAO entra aqui (ver ESPECIFICACAO-ARTE-18.md):
  - "PRESS START" em pt-BR ("APERTE START"): o grafico vanilla fica por
    decisao do Eduardo (2026-12-11); nao ha pacote de arte para isto.
  - O fundo Ho-Oh/Lugia da Soul Gold (fullscreen.png): nao usado, o
    mascote e o Rayquaza do titulo vanilla.

Posicao na cadeia: 1.8, DEPOIS do passo 19b (titulo vanilla). Nao mexe
em nada que os outros itens da 1.8 toquem (tutorial, painel de info do
golpe, Megas, nome, retratos, maleta). Nao gera BPS, nao sobe nada.

Uso: apply_animacao_introducao_18.py [--repo DIR] [--check] [--dry-run]
"""

import argparse
import hashlib
import os
import shutil
import sys

MARKER = "EDU_ANIMACAO_INTRO_18"
VANILLA_MARKER = "EDU_TITULO_VANILLA_19"

PHASE0_CODE = '''// EDU_ANIMACAO_INTRO_18: fase 0 -- so o logo (BG2) sobre fundo preto,
// com dois brilhos varrendo o logo (a abertura do video da Soul Gold,
// fases 1 e 4). O titulo vanilla ja mostra so o logo na fase 1, com BG0
// (Rayquaza) e BG1 (nuvens) desligados ate a fase 2; a fase 0 aproveita
// isso e so apaga o clareamento (BLDCNT/BLDY) e poe a cor 0 da paleta em
// preto. Qualquer botao pula para a fase 1 (o restore acontece no mesmo
// caminho, e tSkipToNext e limpo para a fase 1 recomecar cheia).
static u16 sEduTitleOrigBgColor;

static void Task_TitleScreenPhase0(u8 taskId)
{
    if (!gTasks[taskId].data[7])
    {
        // Primeira execucao: fundo preto, sem clareamento do logo.
        sEduTitleOrigBgColor = gPlttBufferFaded[0];
        gPlttBufferFaded[0] = RGB_BLACK;
        gPlttBufferUnfaded[0] = RGB_BLACK;
        SetGpuReg(REG_OFFSET_BLDCNT, 0);
        SetGpuReg(REG_OFFSET_BLDY, 0);
        gTasks[taskId].data[7] = TRUE;
    }

    // Pular a animacao vai direto para a fase 1 (com restore).
    if (JOY_NEW(A_B_START_SELECT) || gTasks[taskId].tSkipToNext)
    {
        gTasks[taskId].tSkipToNext = TRUE;
        gTasks[taskId].tCounter = 0;
    }

    if (gTasks[taskId].tCounter != 0)
    {
        u16 frameNum = gTasks[taskId].tCounter;
        if (frameNum == 120)
            StartPokemonLogoShine(SHINE_MODE_DOUBLE);
        else if (frameNum == 40)
            StartPokemonLogoShine(SHINE_MODE_SINGLE);

        gTasks[taskId].tCounter--;
    }
    else
    {
        // Restaurar o estado vanilla da fase 1 (clareamento do logo e
        // cor 0 da paleta) e seguir para a fase 1 com o contador cheio.
        gPlttBufferFaded[0] = sEduTitleOrigBgColor;
        gPlttBufferUnfaded[0] = sEduTitleOrigBgColor;
        SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_BG2 | BLDCNT_EFFECT_LIGHTEN);
        SetGpuReg(REG_OFFSET_BLDY, 12);
        gTasks[taskId].tSkipToNext = FALSE;
        gTasks[taskId].tCounter = 256;
        gTasks[taskId].func = Task_TitleScreenPhase1;
    }
}

'''

AVISO_CODE = '''// EDU_ANIMACAO_INTRO_18: tela de aviso (fanwork sem fins lucrativos +
// credito EDUFP), entre a intro do Birch e o titulo -- a fase 2 do video
// da Soul Gold, sem o hackdex e sem o "POWERED BY PRET x RHH" (marcas
// deles). Fullscreen 4bpp no mesmo padrao da tela de copyright
// (LoadCopyrightGraphics): fade-in do preto, 180 frames (~3 s) ou
// qualquer botao, fade-out para o preto e titulo. So aparece uma vez por
// boot (sEduAvisoShown); no loop do titulo (musica acabou -> copyright
// -> intro -> titulo) nao repete. O texto e PROPOSTA (ver
// ESPECIFICACAO-ARTE-18.md) e a arte e PROVISORIA (ver
// gerar_arte_provisoria_aviso_18.py); a arte final usa os mesmos nomes.
#define EDU_AVISO_FRAMES 180

static u8 sEduAvisoShown; // sem inicializador: vai para .bss (zerado
// na inicializacao, como gIntroFrameCounter). Um "= 0" explicito poe o
// simbolo em .data e o link quebra no agbcc (".data referenced in
// section .text ... defined in discarded section .data").

static void LoadEduAvisoGraphics(u16 tilesetAddress, u16 tilemapAddress, u16 paletteOffset)
{
    LZ77UnCompVram(gEduAviso_Gfx, (void *)(VRAM + tilesetAddress));
    LZ77UnCompVram(gEduAviso_Tilemap, (void *)(VRAM + tilemapAddress));
    LoadPalette(gEduAviso_Pal, paletteOffset, PLTT_SIZE_4BPP);
}

static void MainCB2_EduAvisoScreen(void)
{
    RunTasks();
    UpdatePaletteFade();
}

// data[0]: contador de frames; data[1]: etapa (0 = exibir, 1 = fade out)
static void Task_EduAvisoScreen(u8 taskId)
{
    if (gTasks[taskId].data[1] == 0)
    {
        if (!UpdatePaletteFade())
        {
            if (gMain.newKeys != 0 || gTasks[taskId].data[0] == 0)
            {
                BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
                gTasks[taskId].data[1] = 1;
            }
            else
            {
                gTasks[taskId].data[0]--;
            }
        }
    }
    else if (!UpdatePaletteFade())
    {
        sEduAvisoShown = 1;
        SetMainCallback2(CB2_InitTitleScreen);
    }
}

void CB2_InitEduAvisoScreen(void)
{
    SetVBlankCallback(NULL);
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDALPHA, 0);
    SetGpuReg(REG_OFFSET_BLDY, 0);
    *(u16 *)PLTT = RGB_BLACK;
    SetGpuReg(REG_OFFSET_DISPCNT, 0);
    SetGpuReg(REG_OFFSET_BG0HOFS, 0);
    SetGpuReg(REG_OFFSET_BG0VOFS, 0);
    CpuFill32(0, (void *)VRAM, VRAM_SIZE);
    CpuFill32(0, (void *)OAM, OAM_SIZE);
    CpuFill16(0, (void *)(PLTT + 2), PLTT_SIZE - 2);
    ResetPaletteFade();
    LoadEduAvisoGraphics(0, 0x3800, BG_PLTT_ID(0));
    ScanlineEffect_Stop();
    ResetTasks();
    ResetSpriteData();
    FreeAllSpritePalettes();
    BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
    SetGpuReg(REG_OFFSET_BG0CNT, BGCNT_PRIORITY(0)
                               | BGCNT_CHARBASE(0)
                               | BGCNT_SCREENBASE(7)
                               | BGCNT_16COLOR
                               | BGCNT_TXT256x256);
    EnableInterrupts(INTR_FLAG_VBLANK);
    SetVBlankCallback(VBlankCB_Intro);
    REG_DISPCNT = DISPCNT_MODE_0 | DISPCNT_OBJ_1D_MAP | DISPCNT_BG0_ON;
    {
        u8 taskId = CreateTask(Task_EduAvisoScreen, 0);
        gTasks[taskId].data[0] = EDU_AVISO_FRAMES;
        gTasks[taskId].data[1] = 0;
    }
    SetMainCallback2(MainCB2_EduAvisoScreen);
}

static void MainCB2_EndIntro(void)
{
    if (!UpdatePaletteFade())
    {
        // EDU_ANIMACAO_INTRO_18: tela de aviso uma vez por boot, entre
        // a intro do Birch e o titulo. No loop do titulo nao repete.
        if (!sEduAvisoShown)
            SetMainCallback2(CB2_InitEduAvisoScreen);
        else
            SetMainCallback2(CB2_InitTitleScreen);
    }
}
'''

REPLACEMENTS = [
    # title_screen.c: decl da fase 0
    ('src/title_screen.c',
     'static void Task_TitleScreenPhase1(u8);\n',
     'static void Task_TitleScreenPhase0(u8);\nstatic void Task_TitleScreenPhase1(u8);\n',
     1),
    # title_screen.c: estado 2 cria a fase 0 (150 frames, ~2,5 s)
    ('src/title_screen.c',
     '        u8 taskId = CreateTask(Task_TitleScreenPhase1, 0);\n\n        gTasks[taskId].tCounter = 256;\n',
     '        // EDU_ANIMACAO_INTRO_18: comecar pela fase 0 (logo + brilho\n        // sobre fundo preto, 150 frames); a fase 1 vem depois dela.\n        u8 taskId = CreateTask(Task_TitleScreenPhase0, 0);\n\n        gTasks[taskId].tCounter = 150;\n',
     1),
    # title_screen.c: funcao da fase 0 antes da fase 1
    ('src/title_screen.c',
     '// Shine the Pokémon logo two more times, and fade in the version banner\nstatic void Task_TitleScreenPhase1(u8 taskId)\n',
     PHASE0_CODE + '// Shine the Pokémon logo two more times, and fade in the version banner\nstatic void Task_TitleScreenPhase1(u8 taskId)\n',
     1),
    # intro.c: decls do aviso
    ('src/intro.c',
     'static void MainCB2_EndIntro(void);\n',
     'static void MainCB2_EndIntro(void);\nstatic void MainCB2_EduAvisoScreen(void);\nstatic void Task_EduAvisoScreen(u8);\n',
     1),
    # intro.c: bloco do aviso + MainCB2_EndIntro com o desvio (1 ancora)
    ('src/intro.c',
     'static void MainCB2_EndIntro(void)\n{\n    if (!UpdatePaletteFade())\n        SetMainCallback2(CB2_InitTitleScreen);\n}\n',
     AVISO_CODE,
     1),
    # graphics.c: INCBINs do aviso, ao lado dos do copyright
    ('src/graphics.c',
     'const u16 gIntroCopyright_Pal[] = INCBIN_U16("graphics/intro/copyright.gbapal");\nconst u32 gIntroCopyright_Gfx[] = INCBIN_U32("graphics/intro/copyright.4bpp.lz");\nconst u32 gIntroCopyright_Tilemap[] = INCBIN_U32("graphics/intro/copyright.bin.lz");\n',
     'const u16 gIntroCopyright_Pal[] = INCBIN_U16("graphics/intro/copyright.gbapal");\nconst u32 gIntroCopyright_Gfx[] = INCBIN_U32("graphics/intro/copyright.4bpp.lz");\nconst u32 gIntroCopyright_Tilemap[] = INCBIN_U32("graphics/intro/copyright.bin.lz");\n// EDU_ANIMACAO_INTRO_18: arte da tela de aviso (provisoria)\nconst u16 gEduAviso_Pal[] = INCBIN_U16("graphics/intro/edu_aviso.gbapal");\nconst u32 gEduAviso_Gfx[] = INCBIN_U32("graphics/intro/edu_aviso.4bpp.lz");\nconst u32 gEduAviso_Tilemap[] = INCBIN_U32("graphics/intro/edu_aviso.bin.lz");\n',
     1),
    # include/graphics.h: externs do aviso, ao lado dos do copyright
    ('include/graphics.h',
     'extern const u32 gIntroCopyright_Gfx[];\nextern const u32 gIntroCopyright_Tilemap[];\nextern const u16 gIntroCopyright_Pal[16];\n',
     'extern const u32 gIntroCopyright_Gfx[];\nextern const u32 gIntroCopyright_Tilemap[];\nextern const u16 gIntroCopyright_Pal[16];\n// EDU_ANIMACAO_INTRO_18: arte da tela de aviso (provisoria)\nextern const u32 gEduAviso_Gfx[];\nextern const u32 gEduAviso_Tilemap[];\nextern const u16 gEduAviso_Pal[16];\n',
     1),
]

CODE_FILES = ["src/title_screen.c", "src/intro.c",
              "src/graphics.c", "include/graphics.h"]

ART_FILES = ["edu_aviso.png", "edu_aviso.bin", "edu_aviso.pal"]

# Arte provisoria conhecida. O .bin e a .pal finais entregues pelo
# ChatGPT sao byte-identicos aos provisorios; so o PNG muda. Estes hashes
# permitem atualizar uma arvore que ja recebeu a provisoria sem tocar em
# qualquer arte diferente colocada manualmente.
PROVISIONAL_SHA256 = {
    "edu_aviso.png":
        "5a7e7ce450aee1c740f9919426b4d6204e0f6ef735487dc017842e4d32265d09",
    "edu_aviso.bin":
        "e874dc1027bb6e555e644607867c5a8c136fadae3388b581d05d8f7a468c7b66",
    "edu_aviso.pal":
        "b275c5765da32167943743f94f16402ffd16fa0fae6c3d6ae2bde370330b262b",
}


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


def select_package_art():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(script_dir, "..", "arte-final"),
        os.path.join(script_dir, "arte-final"),
        os.path.join(script_dir, "..", "arte-provisoria"),
        os.path.join(script_dir, "arte-provisoria"),
    ]
    for candidate in candidates:
        if os.path.isdir(candidate):
            return os.path.normpath(candidate)
    fail("arte do aviso ausente no pacote (arte-final/arte-provisoria)")


def art_states(repo, pkg_art):
    states = {}
    for name in ART_FILES:
        dst = repo + "/graphics/intro/" + name
        if not os.path.isfile(dst):
            states[name] = "missing"
        elif sha256(dst) == sha256(os.path.join(pkg_art, name)):
            states[name] = "package"
        elif sha256(dst) == PROVISIONAL_SHA256[name]:
            states[name] = "provisional"
        else:
            states[name] = "custom"
    return states


def art_needs_update(states, pkg_art):
    final_art = os.path.basename(pkg_art) == "arte-final"
    return any(state == "missing" or (final_art and state == "provisional")
               for state in states.values())


def install_art(repo, pkg_art, states):
    final_art = os.path.basename(pkg_art) == "arte-final"
    for name in ART_FILES:
        state = states[name]
        dst = repo + "/graphics/intro/" + name
        if state == "missing" or (final_art and state == "provisional"):
            shutil.copyfile(os.path.join(pkg_art, name), dst)
            action = "instalada" if state == "missing" else "atualizada"
            print("arte %s: graphics/intro/%s" % (action, name))
        elif state == "custom":
            print("arte ja presente (mantida): graphics/intro/%s" % name)


def replace_exact(text, old, new, expected, label):
    found = text.count(old)
    if found != expected:
        fail("ancora %s: esperava %dx, achei %dx -- nada escrito"
             % (label, expected, found))
    return text.replace(old, new)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz da arvore do jogo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo
    # Layout do pacote: ../arte-final; layout do repo (scripts/ achatado):
    # arte-final/ ao lado do script. A provisoria e apenas fallback.
    pkg_art = select_package_art()

    texts = {}
    for rel in CODE_FILES:
        texts[rel] = read_text(repo + "/" + rel)

    # Pre-condicao: titulo vanilla + GENERATIONS/EDUFP (19b) aplicado.
    ts = texts["src/title_screen.c"]
    if VANILLA_MARKER not in ts:
        if "edu_v06" in ts or "EDU_TITLE_V06" in ts \
                or "EdufpTitleV06" in ts:
            fail("pre-condicao: titulo ainda edu_v06 -- rode primeiro "
                 "apply_titulo_vanilla_generations_19.py (19b passo 160)")
        fail("pre-condicao: %s ausente em src/title_screen.c -- rode "
             "primeiro apply_titulo_vanilla_generations_19.py (19b)" %
             VANILLA_MARKER)

    # A arte selecionada tem de estar completa no pacote.
    for name in ART_FILES:
        if not os.path.isfile(os.path.join(pkg_art, name)):
            fail("arte do aviso ausente no pacote (%s): %s"
                 % (os.path.basename(pkg_art), name))

    # Deteccao de estado por substituicao. Ha dois tipos: substituicao
    # (OLD nao esta em NEW: aplicado = NEW presente e OLD sumiu) e
    # insercao (OLD e o fim de NEW: aplicado = NEW presente e OLD so
    # ocorre dentro de NEW, ou seja, count(OLD) == count(NEW)).
    code_aplicado = True
    code_pendente = True
    for rel, old, new, expected in REPLACEMENTS:
        text = texts[rel]
        has_new = new in text
        has_marker = MARKER in text
        if old in new:
            old_gone = text.count(old) == text.count(new)
        else:
            old_gone = text.count(old) == 0
        has_old = text.count(old) == expected and not has_new
        if not (old_gone and has_new and has_marker):
            code_aplicado = False
        if not (has_old and not has_marker):
            code_pendente = False

    states = art_states(repo, pkg_art)
    needs_art_update = art_needs_update(states, pkg_art)

    if code_aplicado and not needs_art_update:
        print("SKIP: animacao de introducao ja aplicada")
        return 0

    if code_aplicado and needs_art_update:
        # Codigo aplicado, mas a arte esta ausente ou ainda e a
        # provisoria conhecida: atualizar somente a arte.
        if args.check:
            print("CHECK: codigo aplicado, arte do aviso pendente "
                  "(%s)" % ", ".join("%s=%s" % item
                                      for item in sorted(states.items())))
            return 1
        if args.dry_run:
            print("DRY-RUN: atualizaria a arte do aviso")
            return 0
        install_art(repo, pkg_art, states)
        print("OK: arte do aviso atualizada (codigo ja estava aplicado)")
        return 0

    if not code_pendente:
        if args.check:
            print("CHECK: estado parcial (codigo aplicado mas arte "
                  "ausente, ou ancoras fora do esperado)")
            return 1
        fail("estado parcial: ancoras fora do esperado -- nada escrito "
             "(rode --check para ver; nao adaptar no escuro)")

    if args.check:
        print("CHECK: pendente (titulo vanilla + GENERATIONS presente, "
              "animacao ainda nao aplicada)")
        return 1

    for rel in CODE_FILES:
        print("sha256 antes (%s): %s" % (rel, sha256(repo + "/" + rel)))

    new_texts = dict(texts)
    for rel, old, new, expected in REPLACEMENTS:
        new_texts[rel] = replace_exact(new_texts[rel], old, new,
                                        expected, rel)

    # Round-trip: marker em todos os ficheiros, nada de edu_v06 novo.
    for rel, text in new_texts.items():
        if MARKER not in text:
            fail("round-trip: %s sem o marker -- nada escrito" % rel)
        if rel == "src/title_screen.c" and VANILLA_MARKER not in text:
            fail("round-trip: title_screen.c perdeu o marker 19b -- "
                 "nada escrito")
    if "CreateEduTitleGenerations" not in new_texts["src/title_screen.c"]:
        fail("round-trip: title_screen.c sem CreateEduTitleGenerations "
             "(o 19b sumiu?) -- nada escrito")

    print("mudanca: animacao de introducao (%d substituicoes em %d "
          "ficheiros + arte do aviso)" % (len(REPLACEMENTS),
                                          len(CODE_FILES)))
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    for rel, text in new_texts.items():
        with open(repo + "/" + rel, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    install_art(repo, pkg_art, states)

    for rel in CODE_FILES:
        print("sha256 depois (%s): %s" % (rel, sha256(repo + "/" + rel)))
    print("OK: animacao de introducao aplicada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
