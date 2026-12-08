#!/usr/bin/env python3
"""
Correcao 6 do plug-in de Caixas de Mensagem SwSh — Pokemon Emerald: Generations, v1.6.
(Menu Journey da v1.5; nao e o menu vanilla.)

Reescreve do zero o retorno rejeitado do Gemini rodada 3 (item 6, correcao 5):
0 escritores do bit, sem OPT_ID, sem OptionDef, sem carga/salvamento, chamada
no topo de CB2_InitOptionMenu antes de InitWindows na janela 0 (barra de abas),
docstring falso e arvore meio-patchada em base nao-Journey.

O QUE FAZ (de verdade, verificado):
  1. Nova opcao "Estilo da janela" (Classico/SwSh) na aba Campo do menu Journey
     (a aba Geral esta cheia: 5 opcoes + botao Proximo em y=80; a aba Campo
     tem 4 e cabe a 5a sem mover nada).
  2. O valor e salvo no bit optionsTextWindowStyle de SaveBlock2 (12 bits
     usados + 1 novo = 13 de 16 no mesmo u16; sizeof(SaveBlock2) continua
     0xF2C) e carregado/salvo no padrao das 3 opcoes nativas (velocidade do
     texto, som, estilo de batalha). Nao entra no pacote extra de QoL
     (optionsExtraPacked) e nao e travado pela trava de configuracoes: e uma
     opcao de exibicao, mudavel a qualquer hora como as nativas.
     (BUG-2, caca a bugs da 1.6: a v6 original NAO isentava a opcao em
     OptionIsLocked(), entao ela congelava em Classico depois do new game;
     a isencao entra agora com marcador proprio V6_UNLOCKED, independente
     do marcador M_OPT_C — ver patch_option_menu_c, edicao 0.)
  3. Ao abrir o menu de opcoes, a janela de ajuda (WIN_HELP, janela de
     mensagem real do menu) mostra o estilo atual — SwSh = fundo branco com
     texto escuro, Classico = visual atual — e, ao mudar a opcao, a ajuda
     redesenha na hora (pre-visualizacao). A aplicacao acontece no case 5 de
     CB2_InitOptionMenu, DEPOIS de InitWindows (case 1).
  4. No jogo, as caixas de dialogo usam a moldura padrao (cantos arredondados,
     via SwSh_DrawRoundedBlueBorder) quando o estilo SwSh esta ligado, e a
     moldura de dialogo vanilla quando esta em Classico (ramo byte-identico
     ao atual). E a primeira chamada real de SwSh_DrawRoundedBlueBorder: a
     funcao existia desde a v1.5 sem nenhum chamador.

O QUE NAO FAZ (limite honesto, declarado):
  - Nao cria tiles novos de borda: o estilo SwSh reusa as tiles da moldura
    padrao (as mesmas que LoadMessageBoxAndBorderGfx ja carrega). O visual
    final precisa de confirmacao no mGBA depois do CI.
  - Nao desenha borda ao redor da janela de ajuda do menu: as tres janelas
    do menu sao adjacentes sem folga (WIN_OPTIONS termina na linha 14 e
    WIN_HELP comeca na 15), entao uma borda externa cobriria a ultima linha
    da lista de opcoes (o botao Proximo). Por isso a pre-visualizacao no menu
    usa cores, nao borda.
  - Sem ramo vanilla: o menu vanilla nao existe mais nesta cadeia; o script
    falha alto se os marcadores Journey (JOURNEY_OPTION_MENU_V1 /
    OptionTabDef) nao estiverem presentes. Journey v1.5 apenas.

Seguranca: todas as ancoras sao conferidas ANTES de escrever qualquer ficheiro
(fase de pre-voo em memoria; se uma ancora falhar, nada e gravado e o script
sai com exit 1). Idempotente por marcador proprio por ficheiro.
"""

import argparse
import os
import sys

GLOBAL_H = "include/global.h"
STRINGS_H = "include/strings.h"
STRINGS_C = "src/strings.c"
TEXT_WINDOW_H = "include/text_window.h"
OPTION_MENU_H = "include/option_menu.h"
OPTION_MENU_C = "src/option_menu.c"
MENU_C = "src/menu.c"

MARKER = "EDU_V16_SWSH_TEXT_WINDOW_STYLE_V6"
M_GLOBAL = MARKER + "_BIT"
M_STRINGS_H = MARKER + "_DECL"
M_STRINGS_C = MARKER + "_DEF"
M_TW_H = MARKER + "_TW_H_DECL"
M_TW_H_END = MARKER + "_TW_H_END"
M_OPT_H = MARKER + "_OPT_ID"
M_OPT_C = MARKER + "_MENU"
M_OPT_C_UNLOCKED = MARKER + "_UNLOCKED"  # BUG-2: isencao na trava (ver patch_option_menu_c, edicao 0)
M_MENU_C = MARKER + "_MENU_C"


def read_text(path):
    if not os.path.exists(path):
        raise RuntimeError(f"Ficheiro obrigatorio nao encontrado: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def require_count(src, needle, expected, where):
    found = src.count(needle)
    if found != expected:
        raise RuntimeError(
            f"Ancora em {where}: esperava {expected} ocorrencia(s) de "
            f"{needle!r}, achou {found}"
        )


def replace_once(src, old, new, where):
    require_count(src, old, 1, where)
    return src.replace(old, new, 1)


def replace_n(src, old, new, expected, where):
    require_count(src, old, expected, where)
    return src.replace(old, new)


def patch_global_h(src):
    if M_GLOBAL in src:
        return src, False
    anchor = "             u16 regionMapZoom:1; // whether the map is zoomed in"
    require_count(src, anchor, 1, GLOBAL_H)
    # N6: o comentario fica na linha de regionMapZoom; a linha nova tem o
    # comentario proprio. 12 bits usados + 1 novo = 13 de 16 no mesmo u16.
    new = (
        anchor + "\n"
        "             u16 optionsTextWindowStyle:1; // " + M_GLOBAL +
        ": estilo da caixa de mensagem (0 = Classico, 1 = SwSh)"
    )
    return src.replace(anchor, new, 1), True


def patch_strings_h(src):
    if M_STRINGS_H in src:
        return src, False
    anchor = "extern const u8 gText_FrameType[];"
    new = anchor + "\nextern const u8 gText_TextWindowStyle[]; /* " + M_STRINGS_H + " */"
    return replace_once(src, anchor, new, STRINGS_H), True


def patch_strings_c(src):
    if M_STRINGS_C in src:
        return src, False
    anchor = 'const u8 gText_FrameType[] = _("{COLOR GREEN}{SHADOW LIGHT_GREEN}TIPO");'
    new = anchor + '\nconst u8 gText_TextWindowStyle[] = _("Estilo da janela"); /* ' + M_STRINGS_C + " */"
    return replace_once(src, anchor, new, STRINGS_C), True


def patch_text_window_h(src):
    if M_TW_H in src:
        return src, False
    anchor = "#endif // GUARD_TEXT_WINDOW_H"
    require_count(src, anchor, 1, TEXT_WINDOW_H)
    # N3: marcador proprio de fecho; a v5 reusava MARKER_OPT_END aqui.
    decl = (
        "/* " + M_TW_H + ": moldura arredondada SwSh (definida em\n"
        "   src/text_window.c; usada por DrawDialogueFrame em menu.c). */\n"
        "void SwSh_DrawRoundedBlueBorder(u8 windowId, u16 borderTileNum, u8 palNum);\n"
        "/* " + M_TW_H_END + " */\n\n"
    )
    return src.replace(anchor, decl + anchor, 1), True


def patch_option_menu_h(src):
    if M_OPT_H in src:
        return src, False
    anchor_enum = "    OPT_ID_CATCH_COMBO,\n    OPT_ID_COUNT"
    new_enum = (
        "    OPT_ID_CATCH_COMBO,\n"
        "    OPT_ID_TEXT_WINDOW_STYLE, /* " + M_OPT_H + " */\n"
        "    OPT_ID_COUNT"
    )
    updated = replace_once(src, anchor_enum, new_enum, OPTION_MENU_H)
    anchor_acc = "bool8 OptionMenu_IsOverworldPoisonEnabled(void);"
    new_acc = anchor_acc + "\nbool8 OptionMenu_IsSwShTextWindowStyleEnabled(void);"
    updated = replace_once(updated, anchor_acc, new_acc, OPTION_MENU_H)
    return updated, True


def patch_option_menu_c(src):
    updated = src
    changed = False

    # 0. BUG-2 (v1.6, caca a bugs): isencao do estilo SwSh na trava de
    # configuracoes. O OptionIsLocked() (introduzido pelo wiring, passo 30)
    # isenta so TEXT_SPEED/BATTLE_STYLE/SOUND; sem esta edicao, depois do
    # new game o "Estilo da janela" congela em Classico para sempre e o
    # estilo SwSh fica inalcancavel (o docstring §2 afirmava o contrario
    # — falso ate este fix). Esta edicao tem marcador PROPRIO
    # (M_OPT_C_UNLOCKED) e e INDEPENDENTE do retorno cedo por M_OPT_C
    # abaixo: numa arvore ja patchada pela v6 atual, a edicao acontece
    # mesmo assim; numa 2a passada, o marcador presente pula so ela.
    # Ancoras: o ultimo termo do if de OptionIsLocked, com o `)` de fecho.
    # Ha DOIS estados possiveis (a ordem da workflow poe o XP-ALL no passo
    # 30b, antes das Caixas no 47): A = sem XP-ALL (ultimo termo SOUND);
    # B = com XP-ALL (ultimo termo EXP_SHARE, comentario reescrito). Cada
    # estado casa exatamente 1 vez; qualquer outro estado falha alto.
    if M_OPT_C_UNLOCKED not in updated:
        anchor_a = "        || optionId == OPT_ID_SOUND)\n        return FALSE;"
        anchor_b = "        || optionId == OPT_ID_EXP_SHARE)\n        return FALSE;"
        count_a = updated.count(anchor_a)
        count_b = updated.count(anchor_b)
        if count_a == 1 and count_b == 0:
            updated = updated.replace(
                anchor_a,
                "        || optionId == OPT_ID_SOUND\n"
                "        || optionId == OPT_ID_TEXT_WINDOW_STYLE) /* " + M_OPT_C_UNLOCKED + " */\n"
                "        return FALSE;",
                1,
            )
            # Comentario acima do if, estado A: "the 3 native options".
            updated = replace_once(
                updated,
                "the 3\n// native options are never locked.",
                "the 4\n// native options are never locked.",
                OPTION_MENU_C,
            )
        elif count_b == 1 and count_a == 0:
            updated = updated.replace(
                anchor_b,
                "        || optionId == OPT_ID_EXP_SHARE\n"
                "        || optionId == OPT_ID_TEXT_WINDOW_STYLE) /* " + M_OPT_C_UNLOCKED + " */\n"
                "        return FALSE;",
                1,
            )
            # Comentario acima do if, estado B (reescrito pelo XP-ALL):
            # "the 3 native options are never locked, and neither is
            # Compartilhar EXP:".
            updated = replace_once(
                updated,
                "and neither is Compartilhar EXP:",
                "and neither are Compartilhar EXP and Estilo da janela:",
                OPTION_MENU_C,
            )
        else:
            raise RuntimeError(
                "BUG-2 (OptionIsLocked): esperava exatamente 1 estado "
                f"(A sem XP-ALL ou B com XP-ALL); achou A={count_a}, B={count_b}"
            )
        changed = True

    if M_OPT_C in updated:
        return updated, changed

    # Journey v1.5 apenas; sem ramo vanilla (o menu vanilla nao existe mais
    # nesta cadeia). Falha alta antes de qualquer escrita.
    if "JOURNEY_OPTION_MENU_V1" not in updated and "OptionTabDef" not in updated:
        raise RuntimeError("Base nao e o menu Journey v1.5 esperado para esta correcao")

    # 1. Valores e escolhas (pt-BR sem acento).
    anchor = 'static const u8 sVal_Time12x[]    = _("x12");'
    new = anchor + '\nstatic const u8 sVal_Classic[]   = _("Classico");\nstatic const u8 sVal_SwSh[]      = _("SwSh");'
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    anchor = "static const u8 *const sChoices_TimeSpeed[]   = { sVal_TimeNormal, sVal_Time2x, sVal_Time4x, sVal_Time12x };"
    new = anchor + "\nstatic const u8 *const sChoices_TextWindowStyle[] = { sVal_Classic, sVal_SwSh };"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 2. Textos de ajuda (bloco da aba Campo).
    anchor = 'static const u8 sHelp_Poison2[]          = _("perdem HP ao caminhar no mapa.");'
    new = (
        anchor + "\n"
        'static const u8 sHelp_TextWindowStyle1[] = _("Alterna o visual das caixas de");\n'
        'static const u8 sHelp_TextWindowStyle2[] = _("dialogo entre classico e SwSh.");'
    )
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 3. Entrada na aba Campo (a Geral esta cheia: 5 opcoes + Proximo em y=80).
    anchor = "    { OPT_ID_OVERWORLD_POISON, 2, sOptName_OverworldPoison, sChoices_OnOffMasc, sHelp_Poison1,        sHelp_Poison2 },"
    new = anchor + "\n    { OPT_ID_TEXT_WINDOW_STYLE, 2, gText_TextWindowStyle,  sChoices_TextWindowStyle, sHelp_TextWindowStyle1, sHelp_TextWindowStyle2 },"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 4. Carga no padrao das nativas.
    anchor = "    gTasks[taskId].data[tOptBase + OPT_ID_SOUND]        = gSaveBlock2Ptr->optionsSound & 1;"
    new = anchor + "\n    gTasks[taskId].data[tOptBase + OPT_ID_TEXT_WINDOW_STYLE] = gSaveBlock2Ptr->optionsTextWindowStyle & 1;"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 5. Salvamento no padrao das nativas.
    anchor = "    gSaveBlock2Ptr->optionsSound       = gTasks[taskId].data[tOptBase + OPT_ID_SOUND];"
    new = anchor + "\n    gSaveBlock2Ptr->optionsTextWindowStyle = gTasks[taskId].data[tOptBase + OPT_ID_TEXT_WINDOW_STYLE];"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 6. Leitura no padrao das nativas.
    anchor = "    if (optionId == OPT_ID_SOUND)\n        return gSaveBlock2Ptr->optionsSound & 1;"
    new = anchor + "\n    if (optionId == OPT_ID_TEXT_WINDOW_STYLE)\n        return gSaveBlock2Ptr->optionsTextWindowStyle & 1;"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 7. Pre-visualizacao na janela de ajuda: prototipo com o estilo.
    anchor = "static void DrawHelpFooter(u8 activeTab, u8 selection);"
    new = "static void DrawHelpFooter(u8 activeTab, u8 selection, u8 style);"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 8. DrawHelpFooter: cores por estilo (sem borda: ver docstring).
    anchor = (
        "static void DrawHelpFooter(u8 activeTab, u8 selection)\n"
        "{\n"
        "    const struct OptionTabDef *tab = &sOptionTabs[activeTab];\n"
        "    const u8 *line1;\n"
        "    const u8 *line2;\n"
        "\n"
        "    FillWindowPixelBuffer(WIN_HELP, PIXEL_FILL(9));"
    )
    new = (
        "static void DrawHelpFooter(u8 activeTab, u8 selection, u8 style)\n"
        "{\n"
        "    const struct OptionTabDef *tab = &sOptionTabs[activeTab];\n"
        "    const u8 *line1;\n"
        "    const u8 *line2;\n"
        "    const u8 *textColor;\n"
        "    u8 fillColor;\n"
        "\n"
        "    // " + M_OPT_C + ": pre-visualizacao do estilo da caixa de mensagem\n"
        "    // na janela de ajuda (aplicada na abertura do menu, depois de\n"
        "    // InitWindows, e ao mudar a opcao). Estilo 1 (SwSh) = fundo branco\n"
        "    // com texto escuro; estilo 0 (Classico) = visual atual.\n"
        "    if (style == 1)\n"
        "    {\n"
        "        fillColor = 1;\n"
        "        textColor = sColorDarkText;\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        fillColor = 9;\n"
        "        textColor = sColorWhiteText;\n"
        "    }\n"
        "\n"
        "    FillWindowPixelBuffer(WIN_HELP, PIXEL_FILL(fillColor));"
    )
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    anchor = "    AddTextPrinterParameterized3(WIN_HELP, FONT_SMALL, 6, 4,  sColorWhiteText, TEXT_SKIP_DRAW, line1);"
    new = "    AddTextPrinterParameterized3(WIN_HELP, FONT_SMALL, 6, 4,  textColor, TEXT_SKIP_DRAW, line1);"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    anchor = "    AddTextPrinterParameterized3(WIN_HELP, FONT_SMALL, 6, 15, sColorWhiteText, TEXT_SKIP_DRAW, line2);"
    new = "    AddTextPrinterParameterized3(WIN_HELP, FONT_SMALL, 6, 15, textColor, TEXT_SKIP_DRAW, line2);"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 9. Abertura do menu (case 5, DEPOIS de InitWindows no case 1): aplica o
    # estilo carregado na janela de ajuda, janela de mensagem real do menu
    # (a v5 chamava no topo de CB2_InitOptionMenu, antes de InitWindows, na
    # janela 0 = barra de abas).
    anchor = "        DrawHelpFooter(OPT_TAB_GENERAL, 0);"
    new = "        DrawHelpFooter(OPT_TAB_GENERAL, 0, (u8)gTasks[taskId].data[tOptBase + OPT_ID_TEXT_WINDOW_STYLE]);"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    anchor = "    DrawHelpFooter((u8)nextTab, 0);"
    new = "    DrawHelpFooter((u8)nextTab, 0, (u8)gTasks[taskId].data[tOptBase + OPT_ID_TEXT_WINDOW_STYLE]);"
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    anchor = "        DrawHelpFooter(activeTab, gTasks[taskId].tMenuSelection);"
    new = "        DrawHelpFooter(activeTab, gTasks[taskId].tMenuSelection, (u8)gTasks[taskId].data[tOptBase + OPT_ID_TEXT_WINDOW_STYLE]);"
    updated = replace_n(updated, anchor, new, 2, OPTION_MENU_C)

    # 10. Input ao mudar (espelho do caso OPT_ID_SOUND): redesenha a ajuda na
    # hora com o valor novo. Sem este gancho a pre-visualizacao nao mudaria.
    anchor = (
        "        gTasks[taskId].data[tOptBase + opt->id] = currentVal;\n"
        "        if (opt->id == OPT_ID_SOUND)\n"
        "            SetPokemonCryStereo(currentVal);"
    )
    new = (
        anchor + "\n"
        "        if (opt->id == OPT_ID_TEXT_WINDOW_STYLE)\n"
        "        {\n"
        "            DrawHelpFooter(activeTab, selection, (u8)currentVal);\n"
        "            CopyWindowToVram(WIN_HELP, COPYWIN_GFX);\n"
        "        }"
    )
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    # 11. Acessor publico para o jogo (usado por DrawDialogueFrame).
    anchor = (
        "bool8 OptionMenu_IsOverworldPoisonEnabled(void)\n"
        "{\n"
        "    return OptionMenu_GetOptionValue(OPT_ID_OVERWORLD_POISON) == OPT_BOOL_ON;\n"
        "}"
    )
    new = (
        anchor + "\n\n"
        "// " + M_OPT_C + ": leitura do estilo da caixa de mensagem para o jogo\n"
        "// (usado por DrawDialogueFrame em menu.c). FALSE = Classico (padrao);\n"
        "// TRUE = SwSh.\n"
        "bool8 OptionMenu_IsSwShTextWindowStyleEnabled(void)\n"
        "{\n"
        "    if (gSaveBlock2Ptr == NULL)\n"
        "        return FALSE;\n"
        "    return gSaveBlock2Ptr->optionsTextWindowStyle ? TRUE : FALSE;\n"
        "}"
    )
    updated = replace_once(updated, anchor, new, OPTION_MENU_C)

    return updated, True


def patch_menu_c(src):
    if M_MENU_C in src:
        return src, False
    anchor_inc = '#include "menu_helpers.h"\n#include "palette.h"'
    new_inc = '#include "menu_helpers.h"\n#include "option_menu.h"\n#include "palette.h"'
    updated = replace_once(src, anchor_inc, new_inc, MENU_C)

    anchor_fn = (
        "void DrawDialogueFrame(u8 windowId, bool8 copyToVram)\n"
        "{\n"
        "    CallWindowFunction(windowId, WindowFunc_DrawDialogueFrame);\n"
        "    FillWindowPixelBuffer(windowId, PIXEL_FILL(1));\n"
        "    PutWindowTilemap(windowId);\n"
        "    if (copyToVram == TRUE)\n"
        "        CopyWindowToVram(windowId, COPYWIN_FULL);\n"
        "}"
    )
    new_fn = (
        "void DrawDialogueFrame(u8 windowId, bool8 copyToVram)\n"
        "{\n"
        "    if (OptionMenu_IsSwShTextWindowStyleEnabled())\n"
        "    {\n"
        "        // " + M_MENU_C + ": estilo SwSh desenha a caixa de dialogo com a\n"
        "        // moldura padrao (cantos arredondados, via\n"
        "        // SwSh_DrawRoundedBlueBorder) em vez da moldura de dialogo\n"
        "        // vanilla. As tiles/paleta da moldura sao (re)carregadas aqui\n"
        "        // para os fluxos que desenham a moldura sem passar por\n"
        "        // LoadMessageBoxAndBorderGfx.\n"
        "        LoadUserWindowBorderGfx(windowId, STD_WINDOW_BASE_TILE_NUM, BG_PLTT_ID(STD_WINDOW_PALETTE_NUM));\n"
        "        SwSh_DrawRoundedBlueBorder(windowId, STD_WINDOW_BASE_TILE_NUM, STD_WINDOW_PALETTE_NUM);\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        CallWindowFunction(windowId, WindowFunc_DrawDialogueFrame);\n"
        "    }\n"
        "    FillWindowPixelBuffer(windowId, PIXEL_FILL(1));\n"
        "    PutWindowTilemap(windowId);\n"
        "    if (copyToVram == TRUE)\n"
        "        CopyWindowToVram(windowId, COPYWIN_FULL);\n"
        "}"
    )
    updated = replace_once(updated, anchor_fn, new_fn, MENU_C)
    return updated, True


def main():
    parser = argparse.ArgumentParser(description="Correcao 6 Caixas de Mensagem SwSh (v1.6)")
    parser.add_argument("--repo", default=".", help="Raiz da arvore do jogo")
    parser.add_argument("--dry-run", action="store_true", help="Nao grava alteracoes em disco")
    args = parser.parse_args()

    def p(rel):
        return os.path.join(args.repo, rel)

    try:
        files_to_patch = {
            GLOBAL_H: patch_global_h,
            STRINGS_H: patch_strings_h,
            STRINGS_C: patch_strings_c,
            TEXT_WINDOW_H: patch_text_window_h,
            OPTION_MENU_H: patch_option_menu_h,
            OPTION_MENU_C: patch_option_menu_c,
            MENU_C: patch_menu_c,
        }

        # Fase 1 (pre-voo): aplica tudo em memoria. Qualquer ancora em falta
        # levanta RuntimeError ANTES de escrever qualquer ficheiro: a arvore
        # nunca fica meio-patchada.
        staged = {}
        changed_any = False
        for path, fn in files_to_patch.items():
            old_src = read_text(p(path))
            new_src, changed = fn(old_src)
            staged[path] = (old_src, new_src, changed)
            if changed:
                changed_any = True

        # Fase 2: gravacao (ou simulacao).
        for path, (old_src, new_src, changed) in staged.items():
            if not changed:
                print(f"[IGNORADO] {path} ja esta atualizado.")
                continue
            print(f"{'[DRY-RUN] ' if args.dry_run else ''}[ATUALIZAR] {path}")
            if not args.dry_run:
                with open(p(path), "w", encoding="utf-8") as f:
                    f.write(new_src)

        if not changed_any:
            print("Nenhuma alteracao pendente (idempotente).")
        else:
            print("Caixas de mensagem SwSh (correcao 6) aplicada com sucesso.")
    except Exception as exc:
        print(f"[ERRO FATAL] {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
