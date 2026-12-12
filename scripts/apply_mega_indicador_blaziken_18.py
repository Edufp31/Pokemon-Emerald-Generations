#!/usr/bin/env python3
"""
apply_mega_indicador_blaziken_18.py
====================================
Mescla Mega da 1.8 (autorizada pelo Eduardo em 2026-12-11 13:09 BRT),
frente INDICADOR ICONE + MEGA BLAZIKEN. Entra na cadeia DEPOIS do
passo 13 (Dragon Ascent) e ANTES dos sprites Soul Gold normais
(passos 14-16); os sprites Mega Soul Gold (passo 11) ja rodaram, entao
graphics/pokemon/blaziken_mega/ ja esta instalado quando este passo
roda.

Parte 1 - Indicador "(MEGA)" em texto vira icone:
  Hoje MoveSelectionDisplayMoveNames (src/battle_controller_player.c)
  acrescenta " (MEGA)" ao 1o golpe quando megaRequested esta armado
  (D03: quebra para a 2a linha na janela de 64 px). Este passo troca o
  sufixo por um icone 16x16 (orbe laranja/vermelho com "M" branco) numa
  janela BG nova, B_WIN_MEGA_ICON (26), no vao livre da caixa de golpes
  (colunas 19-20, linhas 55-56 do tilemap, logo antes do rotulo PP),
  seguindo o padrao do painel de info do golpe da 1.8: janela B_WIN_* +
  tiles 4bpp embutidos como array C + BlitBitmapRectToWindow. NENHUM
  sprite OBJ solto e NENHUM asset solto: o icone vai embutido no .c
  (128 bytes), entao nao ha pasta assets-mega-indicador/ para localizar
  nem no layout do pacote nem achatado em scripts/.

  Ciclo de vida (sincronizado, sem estado proprio alem do megaRequested):
    - MoveSelectionDisplayMoveNames chama EduMegaIconRefresh() antes de
      imprimir os golpes: armado+disponivel -> mostra; senao esconde.
      Cobre START (arma/desarma), entrada na tela de golpes, troca de
      ordem dos golpes (SELECT) e retorno apos rejeicao do golpe.
    - MegaQuestionShow esconde (pergunta "Mega Evoluir?" aberta).
      MegaQuestionHide NAO remostra: a pergunta so abre desarmado; Sim
      confirma o golpe em seguida, Nao/B voltam desarmados. Se o golpe
      for rejeitado depois, InitMoveSelectionsVarsAndStrings redesenha
      os nomes e o refresh remostra.
    - Painel L: abrir esconde, fechar remostra se armado
      (EduMegaIconRefresh apos sDescriptionSubmenu = FALSE).
    - B na escolha de golpe: desarma (ja existia) + esconde.
    - Confirmar o golpe / trocar de tela: a janela esta na mesma pagina
      do BG0 da caixa de golpes (linhas 55-56) e rola junto com ela,
      igual ao botao "L INFO DO GOLPE"; nao vaza para outras telas. Na
      proxima escolha de golpe o refresh resincroniza (inclusive o
      parceiro em duplas).
    - Esconder = preencher a janela de branco (indice 0xE, o mesmo fill
      das janelas de nome/PP) e copiar para a VRAM. NAO limpa o tilemap:
      tile transparente furaria a caixa de golpes (veria o terreno
      atras). Mostrar = fill branco + blit + PutWindowTilemap + copia.

  Fallback (decisao fechada): se o icone nao puder ser exibido, volta o
  texto " (MEGA)" atual. EduMegaIconShow() confere em tempo de execucao
  se a janela B_WIN_MEGA_ICON tem mesmo 2x2 tiles
  (GetWindowAttribute WINDOW_WIDTH/HEIGHT); se nao tiver (template
  ausente/divergente), retorna FALSE e MoveSelectionDisplayMoveNames
  acrescenta o sufixo de texto como antes. O texto so some quando o
  icone foi de fato desenhado.

Parte 2 - Fiacao do grafico do Mega Blaziken:
  Era a unica das 41 formas reaproveitando front/back/paletas do
  Blaziken normal, embora graphics/pokemon/blaziken_mega/ exista
  (anim_front.png 64x128, back.png 64x64, normal.pal, shiny.pal,
  instalados pelo passo 11). Fiacao igual a do Mega Sceptile:
    - include/graphics.h: 4 externs gMon{Front,Back}Pic_BlazikenMega,
      gMonPalette_BlazikenMega, gMonShinyPalette_BlazikenMega.
    - src/anim_mon_front_pics.c: gMonFrontPic_BlazikenMega
      (blaziken_mega/anim_front.4bpp.lz; o .4bpp.lz e gerado pelo
      Makefile a partir do PNG, como nas outras 40 formas).
    - src/data/graphics/pokemon.h: back/normal/shiny INCBINs.
    - front_pic_table.h / back_pic_table.h / palette_table.h /
      shiny_palette_table.h: SPECIES_BLAZIKEN_MEGA aponta para os
      simbolos *BlazikenMega (shiny e so paleta, sem arte nova).
  Ja estavam certos e NAO mudam (validados, sem escrita): coordenadas
  front/back 64x64 y_offset 0, footprint e icone da party reaproveitando
  o normal (mesmo padrao do Sceptile Mega), elevacao 0 (padrao, sem
  entrada), nome/cry (D04). O marcador do script de sprites Mega
  (gMonFrontPic_SceptileMega) nao e tocado.

NAO toca: animacao/mensagens (battle_anim_throw.c/battle_util.c),
IA/treinadores, pergunta "Mega Evoluir?" + START, 40 pedras, ordem
Gen 6.

Uso:
    python3 apply_mega_indicador_blaziken_18.py --root <raiz-da-copia>
        [--dry-run] [--check]

Padrao do projeto: valida TODAS as ancoras antes de escrever (sem
escrita parcial), falha alto, state-aware e idempotente (2a execucao
imprime SKIP e nao escreve). --check sai 1 se a arvore mudaria, 0 se ja
aplicado. Codigo C compativel com agbcc/C89 (declaracoes no topo do
bloco, sem // em codigo novo alem dos comentarios ja existentes).
"""

import argparse
import os
import sys

# ---------------------------------------------------------------- icone
# 16x16, 4bpp, layout tile-major (4 tiles 8x8: TL, TR, BL, BR), nibble
# baixo = pixel da esquerda -- o formato que BlitBitmapRectToWindow le
# (gflib/blit.c) e o mesmo dos icones de categoria do painel L.
# Paleta 5 (graphics/battle_interface/text.pal): 0xE branco (fundo, igual
# ao fill das janelas de golpe), 0xD cinza 74 (contorno), 0x3 laranja
# (255,164,98), 0x1 vermelho (255,0,0), 0xF cinza claro (brilho).
ICON_BYTES = [
    0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xDE, 0xDD,
    0xEE, 0xEE, 0x3D, 0x33, 0xEE, 0xDD, 0xFF, 0x33,
    0xEE, 0xFD, 0x33, 0x33, 0xDE, 0x33, 0x3E, 0x33,
    0xDE, 0x33, 0xEE, 0x33, 0xDE, 0x33, 0x3E, 0x3E,
    0xEE, 0xEE, 0xEE, 0xEE, 0xDD, 0xED, 0xEE, 0xEE,
    0x33, 0xD3, 0xEE, 0xEE, 0x33, 0x33, 0xDD, 0xEE,
    0x33, 0x13, 0xD1, 0xEE, 0x33, 0xE1, 0x11, 0xED,
    0x13, 0xEE, 0x11, 0xED, 0xE1, 0xE1, 0x11, 0xED,
    0xDE, 0x33, 0x3E, 0xE3, 0xDE, 0x33, 0x3E, 0x11,
    0xEE, 0x3D, 0x1E, 0x11, 0xEE, 0xDD, 0x11, 0x11,
    0xEE, 0xEE, 0x1D, 0x11, 0xEE, 0xEE, 0xDD, 0xDD,
    0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE,
    0x1E, 0xE1, 0x11, 0xED, 0x11, 0xE1, 0x11, 0xED,
    0x11, 0xE1, 0xD1, 0xEE, 0x11, 0x11, 0xDD, 0xEE,
    0x11, 0xDD, 0xED, 0xEE, 0xDD, 0xDD, 0xEE, 0xEE,
    0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE, 0xEE,
]


def icon_c_array():
    lines = []
    for i in range(0, len(ICON_BYTES), 8):
        lines.append("    " + ", ".join("0x%02X" % b
                                         for b in ICON_BYTES[i:i + 8]) + ",")
    return "\n".join(lines)


ICON_BLOCK = """/* === EDU_MEGA_ICON_18 START === */
// Indicador da Mega armada (1.8, mescla Mega): icone 16x16 (orbe
// laranja/vermelho com "M" branco) na janela B_WIN_MEGA_ICON, no vao
// livre da caixa de golpes antes do rotulo PP, no lugar do sufixo de
// texto " (MEGA)" no 1o golpe (D03: o sufixo quebrava para a 2a linha).
// Mesmo padrao do painel de info do golpe: janela B_WIN_* + tiles 4bpp
// embutidos + BlitBitmapRectToWindow; sem sprite OBJ solto e sem asset
// solto. Paleta 5: 0xE branco (fundo = fill das janelas de golpe),
// 0xD cinza (contorno), 0x3 laranja, 0x1 vermelho, 0xF brilho.
// Fallback: se a janela nao tiver 2x2 tiles, EduMegaIconShow retorna
// FALSE e o texto " (MEGA)" volta (MoveSelectionDisplayMoveNames).
static const u8 sEduMegaIconGfx[128] =
{
%s
};

static bool8 EduMegaIconShow(void)
{
    if (GetWindowAttribute(B_WIN_MEGA_ICON, WINDOW_WIDTH) != 2
        || GetWindowAttribute(B_WIN_MEGA_ICON, WINDOW_HEIGHT) != 2)
        return FALSE;
    FillWindowPixelBuffer(B_WIN_MEGA_ICON, PIXEL_FILL(0xE));
    BlitBitmapRectToWindow(B_WIN_MEGA_ICON, sEduMegaIconGfx, 0, 0, 16, 16, 0, 0, 16, 16);
    PutWindowTilemap(B_WIN_MEGA_ICON);
    CopyWindowToVram(B_WIN_MEGA_ICON, COPYWIN_FULL);
    return TRUE;
}

static void EduMegaIconHide(void)
{
    /* Esconder e preencher de branco (0xE), nao limpar o tilemap:
       tile transparente furaria a caixa de golpes. */
    FillWindowPixelBuffer(B_WIN_MEGA_ICON, PIXEL_FILL(0xE));
    PutWindowTilemap(B_WIN_MEGA_ICON);
    CopyWindowToVram(B_WIN_MEGA_ICON, COPYWIN_FULL);
}

static bool8 EduMegaIconRefresh(void)
{
    if (!gBattleStruct->megaRequested[gActiveBattler]
        || sDescriptionSubmenu
        || !EduMegaEvolutionAvailable(gActiveBattler))
    {
        EduMegaIconHide();
        return FALSE;
    }
    return EduMegaIconShow();
}
/* === EDU_MEGA_ICON_18 END === */""" % icon_c_array()

# ---------------------------------------------------------------- edicoes
# Cada edicao: (arquivo, ancora_antiga, texto_novo, ocorrencias_esperadas)
# Se texto_novo ja esta no arquivo, a edicao conta como aplicada.
EDITS = [
    # --- janela nova: id ---
    ("include/constants/battle.h",
     "#define B_WIN_MOVE_INFO          25 // \"L INFO DO GOLPE\" button (1.8)",
     "#define B_WIN_MOVE_INFO          25 // \"L INFO DO GOLPE\" button (1.8)\n"
     "#define B_WIN_MEGA_ICON          26 // Mega armed icon (1.8)",
     1),
    # --- janela nova: templates (padrao + arena, blocos identicos) ---
    ("src/battle_bg.c",
     """    [B_WIN_MOVE_INFO] = {
        .bg = 0,
        .tilemapLeft = 0,
        .tilemapTop = 50,
        .width = 5,
        .height = 4,
        .paletteNum = 5,
        .baseBlock = 0x03c0,
    },""",
     """    [B_WIN_MOVE_INFO] = {
        .bg = 0,
        .tilemapLeft = 0,
        .tilemapTop = 50,
        .width = 5,
        .height = 4,
        .paletteNum = 5,
        .baseBlock = 0x03c0,
    },
    [B_WIN_MEGA_ICON] = {
        .bg = 0,
        .tilemapLeft = 19,
        .tilemapTop = 55,
        .width = 2,
        .height = 2,
        .paletteNum = 5,
        .baseBlock = 0x03d4,
    },""",
     2),
    # --- janela nova: info de texto (normal + arena, blocos identicos) ---
    ("src/battle_message.c",
     """    [B_WIN_MOVE_INFO] = {
        .fillValue = PIXEL_FILL(0xE),
        .fontId = FONT_NARROW,
        .x = 0,
        .y = 1,
        .letterSpacing = 0,
        .lineSpacing = 0,
        .speed = 0,
        .fgColor = TEXT_DYNAMIC_COLOR_4,
        .bgColor = TEXT_DYNAMIC_COLOR_5,
        .shadowColor = TEXT_DYNAMIC_COLOR_6,
    },""",
     """    [B_WIN_MOVE_INFO] = {
        .fillValue = PIXEL_FILL(0xE),
        .fontId = FONT_NARROW,
        .x = 0,
        .y = 1,
        .letterSpacing = 0,
        .lineSpacing = 0,
        .speed = 0,
        .fgColor = TEXT_DYNAMIC_COLOR_4,
        .bgColor = TEXT_DYNAMIC_COLOR_5,
        .shadowColor = TEXT_DYNAMIC_COLOR_6,
    },
    [B_WIN_MEGA_ICON] = {
        .fillValue = PIXEL_FILL(0xE),
        .fontId = FONT_NARROW,
        .x = 0,
        .y = 1,
        .letterSpacing = 0,
        .lineSpacing = 0,
        .speed = 0,
        .fgColor = TEXT_DYNAMIC_COLOR_4,
        .bgColor = TEXT_DYNAMIC_COLOR_5,
        .shadowColor = TEXT_DYNAMIC_COLOR_6,
    },""",
     2),
    # --- prototipos ---
    ("src/battle_controller_player.c",
     "static void EduMoveInfoButtonShow(void);\n"
     "static void EduMoveInfoButtonHide(void);",
     "static void EduMoveInfoButtonShow(void);\n"
     "static void EduMoveInfoButtonHide(void);\n"
     "static bool8 EduMegaIconShow(void);\n"
     "static void EduMegaIconHide(void);\n"
     "static bool8 EduMegaIconRefresh(void);",
     1),
    # --- pergunta da Mega esconde o icone ---
    ("src/battle_controller_player.c",
     "    EduMoveInfoButtonHide();\n\n    // EDU_FIX_D173021_173",
     "    EduMoveInfoButtonHide();\n"
     "    EduMegaIconHide();\n\n    // EDU_FIX_D173021_173",
     1),
    # --- bloco do icone apos o painel L ---
    ("src/battle_controller_player.c",
     "/* === EDU_MOVEINFO_PAINEL_18 END === */",
     "/* === EDU_MOVEINFO_PAINEL_18 END === */\n\n" + ICON_BLOCK,
     1),
    # --- B na escolha de golpe desarma + esconde ---
    ("src/battle_controller_player.c",
     "        gBattleStruct->megaRequested[gActiveBattler] = FALSE;\n"
     "        BtlController_EmitTwoReturnValues(BUFFER_B, 10, 0xFFFF);",
     "        gBattleStruct->megaRequested[gActiveBattler] = FALSE;\n"
     "        EduMegaIconHide();\n"
     "        BtlController_EmitTwoReturnValues(BUFFER_B, 10, 0xFFFF);",
     1),
    # --- fechar painel L remostra se armado ---
    ("src/battle_controller_player.c",
     "            MoveSelectionDisplayPpNumber();\n"
     "            MoveSelectionDisplayMoveType();\n"
     "            EduMoveInfoButtonShow();",
     "            MoveSelectionDisplayPpNumber();\n"
     "            MoveSelectionDisplayMoveType();\n"
     "            EduMoveInfoButtonShow();\n"
     "            EduMegaIconRefresh();",
     1),
    # --- abrir painel L esconde ---
    ("src/battle_controller_player.c",
     "    else if (JOY_NEW(L_BUTTON)) //AdditionalBattleInfo\n"
     "    {\n"
     "        EduMoveInfoButtonHide();",
     "    else if (JOY_NEW(L_BUTTON)) //AdditionalBattleInfo\n"
     "    {\n"
     "        EduMoveInfoButtonHide();\n"
     "        EduMegaIconHide();",
     1),
    # --- DisplayMoveNames: refresh antes de imprimir ---
    ("src/battle_controller_player.c",
     """    u8 targetBattler = Edu_GetEffectivenessTargetBattler(gActiveBattler);
    bool8 targetSeen = Edu_IsSpeciesSeenForEffectiveness(gBattleMons[targetBattler].species);
    gNumberOfMovesToChoose = 0;""",
     """    u8 targetBattler = Edu_GetEffectivenessTargetBattler(gActiveBattler);
    bool8 targetSeen = Edu_IsSpeciesSeenForEffectiveness(gBattleMons[targetBattler].species);
    bool8 megaIconShown = EduMegaIconRefresh();
    gNumberOfMovesToChoose = 0;""",
     1),
    # --- DisplayMoveNames: texto so como fallback ---
    ("src/battle_controller_player.c",
     """                // EDU_MEGA_QUESTION_173: the " (START)" hint was
                // removed -- the "Mega Evoluir?" question is the
                // visible path now, and the hint was truncated
                // to "DRAGON RAGE (S" in the 64 px move window.
                // The " (MEGA)" armed marker stays, for the
                // START shortcut path.
                if (gBattleStruct->megaRequested[gActiveBattler])""",
     """                // EDU_MEGA_QUESTION_173: the " (START)" hint was
                // removed -- the "Mega Evoluir?" question is the
                // visible path now, and the hint was truncated
                // to "DRAGON RAGE (S" in the 64 px move window.
                // EDU_MEGA_ICON_18: the armed marker is the icon in
                // B_WIN_MEGA_ICON now; the " (MEGA)" text below is
                // only the fallback for when the icon could not be
                // shown (megaIconShown == FALSE).
                if (gBattleStruct->megaRequested[gActiveBattler] && !megaIconShown)""",
     1),
    # --- Mega Blaziken: externs ---
    ("include/graphics.h",
     "extern const u32 gMonFrontPic_SceptileMega[];",
     "extern const u32 gMonFrontPic_BlazikenMega[];\n"
     "extern const u32 gMonBackPic_BlazikenMega[];\n"
     "extern const u32 gMonPalette_BlazikenMega[];\n"
     "extern const u32 gMonShinyPalette_BlazikenMega[];\n"
     "extern const u32 gMonFrontPic_SceptileMega[];",
     1),
    # --- Mega Blaziken: front (anim) ---
    ("src/anim_mon_front_pics.c",
     'const u32 gMonFrontPic_SceptileMega[] = INCBIN_U32("graphics/pokemon/sceptile_mega/anim_front.4bpp.lz");',
     'const u32 gMonFrontPic_BlazikenMega[] = INCBIN_U32("graphics/pokemon/blaziken_mega/anim_front.4bpp.lz");\n'
     'const u32 gMonFrontPic_SceptileMega[] = INCBIN_U32("graphics/pokemon/sceptile_mega/anim_front.4bpp.lz");',
     1),
    # --- Mega Blaziken: back + paletas ---
    ("src/data/graphics/pokemon.h",
     'const u32 gMonBackPic_SceptileMega[] = INCBIN_U32("graphics/pokemon/sceptile_mega/back.4bpp.lz");',
     'const u32 gMonBackPic_BlazikenMega[] = INCBIN_U32("graphics/pokemon/blaziken_mega/back.4bpp.lz");\n'
     'const u32 gMonPalette_BlazikenMega[] = INCBIN_U32("graphics/pokemon/blaziken_mega/normal.gbapal.lz");\n'
     'const u32 gMonShinyPalette_BlazikenMega[] = INCBIN_U32("graphics/pokemon/blaziken_mega/shiny.gbapal.lz");\n'
     'const u32 gMonBackPic_SceptileMega[] = INCBIN_U32("graphics/pokemon/sceptile_mega/back.4bpp.lz");',
     1),
    # --- Mega Blaziken: tabelas ---
    ("src/data/pokemon_graphics/front_pic_table.h",
     "SPECIES_SPRITE(BLAZIKEN_MEGA, gMonFrontPic_Blaziken),",
     "SPECIES_SPRITE(BLAZIKEN_MEGA, gMonFrontPic_BlazikenMega),",
     1),
    ("src/data/pokemon_graphics/back_pic_table.h",
     "SPECIES_SPRITE(BLAZIKEN_MEGA, gMonBackPic_Blaziken),",
     "SPECIES_SPRITE(BLAZIKEN_MEGA, gMonBackPic_BlazikenMega),",
     1),
    ("src/data/pokemon_graphics/palette_table.h",
     "SPECIES_PAL(BLAZIKEN_MEGA, gMonPalette_Blaziken),",
     "SPECIES_PAL(BLAZIKEN_MEGA, gMonPalette_BlazikenMega),",
     1),
    ("src/data/pokemon_graphics/shiny_palette_table.h",
     "SPECIES_SHINY_PAL(BLAZIKEN_MEGA, gMonShinyPalette_Blaziken),",
     "SPECIES_SHINY_PAL(BLAZIKEN_MEGA, gMonShinyPalette_BlazikenMega),",
     1),
]

# Pre-checagens de presenca (sem escrita): (arquivo, trecho, descricao)
REQUIRED = [
    ("graphics/pokemon/blaziken_mega/anim_front.png", None,
     "asset do passo 11 (sprites Mega Soul Gold)"),
    ("graphics/pokemon/blaziken_mega/back.png", None,
     "asset do passo 11 (sprites Mega Soul Gold)"),
    ("graphics/pokemon/blaziken_mega/normal.pal", None,
     "asset do passo 11 (sprites Mega Soul Gold)"),
    ("graphics/pokemon/blaziken_mega/shiny.pal", None,
     "asset do passo 11 (sprites Mega Soul Gold)"),
    ("src/anim_mon_front_pics.c", "gMonFrontPic_SceptileMega",
     "marcador do script de sprites Mega (nao quebrar)"),
    ("include/graphics.h", "gMonFrontPic_SceptileMega",
     "marcador do script de sprites Mega (nao quebrar)"),
    ("src/data/pokemon_graphics/front_pic_coordinates.h",
     "[SPECIES_BLAZIKEN_MEGA] = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 }",
     "coordenadas front do Mega Blaziken ja fiadas"),
    ("src/data/pokemon_graphics/back_pic_coordinates.h",
     "[SPECIES_BLAZIKEN_MEGA] = { .size = MON_COORDS_SIZE(64, 64), .y_offset =  0 }",
     "coordenadas back do Mega Blaziken ja fiadas"),
    ("src/battle_controller_player.c", "EduMegaEvolutionAvailable",
     "pergunta da Mega (1.7.3) presente"),
    ("src/battle_controller_player.c", "EDU_MOVEINFO_PAINEL_18",
     "painel de info do golpe (passo 7 da 1.8) presente"),
]


def fail(msg):
    sys.exit("ERRO: " + msg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True,
                    help="raiz da COPIA da arvore do jogo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = args.root
    if not os.path.isdir(root):
        fail("raiz nao existe: %s" % root)

    # 1) pre-checagens de presenca
    for rel, needle, desc in REQUIRED:
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            fail("ausente: %s (%s); este passo entra depois do passo 11 "
                 "(sprites Mega) e do passo 13 (Dragon Ascent)" % (rel, desc))
        if needle is not None and needle not in open(p, errors="ignore").read():
            fail("trecho ausente em %s: %r (%s)" % (rel, needle, desc))

    # 2) valida TODAS as ancoras e monta o conteudo novo em memoria
    contents = {}
    planned = {}
    pending = 0
    for rel, old, new, count in EDITS:
        if rel not in contents:
            p = os.path.join(root, rel)
            if not os.path.isfile(p):
                fail("arquivo ausente: %s" % rel)
            contents[rel] = open(p).read()
            planned[rel] = contents[rel]
        text = planned[rel]
        if new in text:
            continue  # ja aplicado (state-aware)
        found = text.count(old)
        if found != count:
            fail("ancora em %s: esperado %d ocorrencia(s), achei %d: %r"
                 % (rel, count, found, old[:90]))
        planned[rel] = text.replace(old, new)
        pending += 1

    if pending == 0:
        print("SKIP: indicador icone + Mega Blaziken ja aplicados.")
        return

    changed = [rel for rel in planned if planned[rel] != contents[rel]]
    for rel in changed:
        print("WRITE: %s" % rel)
    if args.check:
        print("CHECK: a arvore mudaria (%d edicao(oes) em %d arquivo(s))."
              % (pending, len(changed)))
        sys.exit(1)
    if args.dry_run:
        print("DRY-RUN: nada foi escrito (%d edicao(oes) pendente(s))."
              % pending)
        return
    for rel in changed:
        with open(os.path.join(root, rel), "w") as f:
            f.write(planned[rel])
    print("Aplicado em %s (%d edicao(oes), %d arquivo(s))."
          % (root, pending, len(changed)))


if __name__ == "__main__":
    main()
