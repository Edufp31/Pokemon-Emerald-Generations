#!/usr/bin/env python3
"""Corrige e liga o Start Menu em grade (estilo SwSh) de
Pokemon Emerald: Generations.

CORRECAO (2026-12-08): a versao anterior do script tinha 4 defeitos
que faziam o menu nao funcionar no jogo (o Eduardo apertava START e
so aparecia a tela de start comum):
  1. TEXT_COLOR_BLACK nao existe neste codigo (gflib/characters.h tem
     TRANSPARENT/WHITE/DARK_GRAY/LIGHT_GRAY/RED/...). Erro de
     compilacao em src/start_menu.c (o mesmo defeito do script de
     caixas de mensagem). Corrigido para TEXT_COLOR_DARK_GRAY.
  2. A funcao StartMenu_DrawGridIconsAndFollower era definida mas
     NUNCA chamada: a grade nunca era desenhada. Agora ela e chamada
     em InitStartMenuStep (caso 4), no lugar da lista vertical.
  3. `static const u8 sStartMenuGridColors[3]` nunca era usado:
     -Wunused-const-variable com -Werror quebra a compilacao.
     Removido.
  4. A geometria antiga (3 colunas x 3 linhas, celulas 56x48) nao
     cabia na janela do menu (56px de largura) e precisaria de ~460
     tiles de VRAM, mas o campo deixa livres ~126 (a janela original
     tem 7x18 = 126 tiles). Nova grade 4x2 em janela 21x6 = 126
     tiles, exatamente o mesmo custo de VRAM da janela original,
     entao a alocacao em campo nao muda. Rotulos curtos em pt-BR sem
     acento (DEX/PKMN/BOLSA/POKENAV/TREIN./SALVAR/OPCOES/SAIR).
     A selecao e indicada pela cor do rotulo (azul). Icones 32x32
     ainda nao tem arte entregue: os rotulos ocupam o lugar dos
     icones ate os sprites chegarem.
  5. COMPOUND_STRING nao existe neste codigo (0 ocorrencias no
     upstream pinado): o compilador trata como chamada implicita,
     que nao e inicializador constante -> erro de compilacao na CI
     (run #59, src/start_menu.c linhas 1415-1422). Rotulos agora sao
     arrays nomeados com _(), o idioma do proprio codigo.
  6. StartMenu_MoveGridCursor era definido no bloco da grade (antes
     de AppendToList, linha ~1474) mas chamado em
     HandleStartMenuInput (linha ~568), ANTES da definicao: chamada
     implicita, erro com -Werror na CI (run #62). Agora ha uma
     declaracao antecipada `static u8 StartMenu_MoveGridCursor(s8
     delta);` junto as outras declaracoes antecipadas do arquivo
     (perto de HandleStartMenuInput, linha ~113).

CORRECAO v1.6 (2026-12-08, teste mGBA da build #74, item 5 da lista
de correcoes): o menu abria com so 6 rotulos (PKMN/BOLSA/TREIN./
SALVAR/OPCOES/SAIR) e o SAIR parecia nao funcionar. Causa raiz:
BuildNormalStartMenu so adicionava DEX e POKENAV se as flags
FLAG_SYS_POKEDEX_GET / FLAG_SYS_POKENAV_GET ja estivessem ligadas,
entao no comeco do jogo a grade 4x2 ficava com 2 celulas vazias e
a navegacao linear (+-4/+-1 com volta) quebrava: BAIXO na coluna 3
voltava para o comeco em vez de descer para o SAIR, e o cursor
podia cair numa celula vazia sem destaque visivel. Nao era
geometria (a janela 21x6 comporta os 8 rotulos; POKENAV, o maior,
tem no maximo 35px em FONT_SMALL e cabe na celula de 38px) nem o
despacho do A (o caminho vanilla A -> StartMenuExitCallback ->
HideStartMenu estava intacto). Correcao:
  7. DEX e POKENAV entram SEMPRE em BuildNormalStartMenu, mesmo sem
     a flag: sem ela o rotulo fica apagado (TEXT_COLOR_LIGHT_GRAY)
     e o botao A nao faz nada (StartMenu_IsGridActionLocked, com
     declaracao antecipada junto a de MoveGridCursor). A grade fica
     sempre cheia (8 rotulos) e a navegacao +-4/+-1 vira um 2D
     exato: SAIR fica sempre no indice 7 (linha 1, coluna 3).
  8. InitStartMenuStep caso 5: quando o cursor e fixado por estar
     fora da lista (menu reaberto com menos acoes), a grade e
     redesenhada para o azul acompanhar; antes nenhum rotulo ficava
     azul e o A abriria a primeira opcao sem o jogador ver.
  9. O script atualiza arvores ja corrigidas pela versao anterior:
     bloco da grade, declaracoes antecipadas, caso 5 e entrada sao
     substituidos pelo texto novo quando o conteudo novo falta
     (o resultado final e byte-identico ao de uma aplicacao nova).

Escopo estrito: apenas o Start Menu (sem alterar titulo, menu principal,
selecao de inicial, traducao, fundos de batalha, roda de itens, Resumo
nem caixas de mensagem).

Regras respeitadas:
- Geracoes I a III (386 especies), sem Mega, Battle Net ou Costume.
- Dificuldade fixa, GBA 240x160, <=256 cores por fundo.
- Texto em pt-BR sem acento; nomes de golpes em ingles; especies sem mudar.
- Mesma ordem e funcao das opcoes, so o visual muda.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Aplica/corrigi o Start Menu em grade do repositorio."
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Caminho raiz do repositorio (padrao: diretorio atual)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes sem modificar arquivos no disco",
    )
    args, remaining = parser.parse_known_args(argv)
    repo_arg = args.repo_path
    for item in remaining:
        if not item.startswith("-") and repo_arg is None:
            repo_arg = item
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str, dry_run: bool) -> None:
    if dry_run:
        return
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def assert_no_accents(text: str, label: str) -> None:
    forbidden = set("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇ")
    found = sorted(ch for ch in text if ch in forbidden)
    if found:
        raise SystemExit(f"Accent check failed for {label}: found {''.join(found)}")


GRID_MARKER_START = "/* === SWSH START MENU GRID START === */"
GRID_MARKER_END = "/* === SWSH START MENU GRID END === */"


def grid_block_text() -> str:
    block = (
        f"\n{GRID_MARKER_START}\n"
        "// Grade estilo Sword/Shield: rotulos curtos em pt-BR sem acento numa\n"
        "// grade 4x2 (mesma ordem e funcao do menu original). A selecao e\n"
        "// indicada pela cor do rotulo (azul); nao ha seta de cursor.\n"
        "// Janela 21x6 tiles = 126 tiles, mesmo custo de VRAM da janela\n"
        "// vertical original, entao a alocacao em campo nao muda.\n"
        "// Icones 32x32 ainda nao tem arte entregue: os rotulos ocupam o\n"
        "// lugar dos icones ate os sprites chegarem.\n"
        "// Rotulos como arrays nomeados com _(): COMPOUND_STRING nao existe\n"
        "// neste codigo (0 ocorrencias no upstream pinado) e, como chamada\n"
        "// implicita, nao e inicializador constante -> erro de compilacao\n"
        "// na CI (run #59, src/start_menu.c linhas 1415-1422).\n"
        "// DEX e POKENAV entram sempre na grade (BuildNormalStartMenu),\n"
        "// mas so funcionam depois de o jogador receber a Pokedex ou o\n"
        "// PokeNav: sem a flag, o rotulo fica apagado e o botao A nao faz\n"
        "// nada (StartMenu_IsGridActionLocked, abaixo).\n"
        "static const u8 sStartMenuGridLabel_Dex[] = _(\"DEX\");\n"
        "static const u8 sStartMenuGridLabel_Pkmn[] = _(\"PKMN\");\n"
        "static const u8 sStartMenuGridLabel_Bolsa[] = _(\"BOLSA\");\n"
        "static const u8 sStartMenuGridLabel_Pokenav[] = _(\"POKENAV\");\n"
        "static const u8 sStartMenuGridLabel_Trein[] = _(\"TREIN.\");\n"
        "static const u8 sStartMenuGridLabel_Salvar[] = _(\"SALVAR\");\n"
        "static const u8 sStartMenuGridLabel_Opcoes[] = _(\"OPCOES\");\n"
        "static const u8 sStartMenuGridLabel_Sair[] = _(\"SAIR\");\n\n"
        "static const u8 *const sStartMenuGridLabels[] = {\n"
        "    sStartMenuGridLabel_Dex,\n"
        "    sStartMenuGridLabel_Pkmn,\n"
        "    sStartMenuGridLabel_Bolsa,\n"
        "    sStartMenuGridLabel_Pokenav,\n"
        "    sStartMenuGridLabel_Trein,\n"
        "    sStartMenuGridLabel_Salvar,\n"
        "    sStartMenuGridLabel_Opcoes,\n"
        "    sStartMenuGridLabel_Sair,\n"
        "};\n\n"
        "// Rotulo bloqueado: sem a flag de DEX/POKENAV. A grade fica\n"
        "// sempre cheia (8 rotulos), entao a navegacao +-4/+-1 e um 2D\n"
        "// exato e o SAIR fica sempre no indice 7 (linha 1, coluna 3).\n"
        "static bool8 StartMenu_IsGridActionLocked(u8 action)\n"
        "{\n"
        "    if (action == MENU_ACTION_POKEDEX && FlagGet(FLAG_SYS_POKEDEX_GET) != TRUE)\n"
        "        return TRUE;\n"
        "    if (action == MENU_ACTION_POKENAV && FlagGet(FLAG_SYS_POKENAV_GET) != TRUE)\n"
        "        return TRUE;\n"
        "    return FALSE;\n"
        "}\n\n"
        "void StartMenu_DrawGridIconsAndFollower(u8 windowId, u8 selectedIndex, u16 followerSpecies)\n"
        "{\n"
        "    u8 i;\n"
        "    (void)followerSpecies;\n\n"
        "    if (windowId == WINDOW_NONE)\n"
        "        return;\n\n"
        "    for (i = 0; i < sNumStartMenuActions && i < ARRAY_COUNT(sStartMenuGridLabels); i++)\n"
        "    {\n"
        "        u8 action = sCurrentStartMenuActions[i];\n"
        "        const u8 *label = (action < ARRAY_COUNT(sStartMenuGridLabels))\n"
        "            ? sStartMenuGridLabels[action]\n"
        "            : sStartMenuItems[action].text;\n"
        "        u8 col = i % 4;\n"
        "        u8 row = i / 4;\n"
        "        s16 x = 9 + col * 38;\n"
        "        s16 y = 10 + row * 16;\n"
        "        u8 rowColors[3] = { TEXT_COLOR_TRANSPARENT, (i == selectedIndex) ? TEXT_COLOR_BLUE : (StartMenu_IsGridActionLocked(action) ? TEXT_COLOR_LIGHT_GRAY : TEXT_COLOR_DARK_GRAY), TEXT_COLOR_LIGHT_GRAY };\n\n"
        "        AddTextPrinterParameterized4(\n"
        "            windowId,\n"
        "            FONT_SMALL,\n"
        "            x,\n"
        "            y,\n"
        "            0,\n"
        "            0,\n"
        "            rowColors,\n"
        "            TEXT_SKIP_DRAW,\n"
        "            label\n"
        "        );\n"
        "    }\n"
        "    CopyWindowToVram(windowId, COPYWIN_GFX);\n"
        "}\n\n"
        "static u8 StartMenu_MoveGridCursor(s8 delta)\n"
        "{\n"
        "    s8 newPos = (s8)sStartMenuCursorPos + delta;\n\n"
        "    if (newPos < 0)\n"
        "        newPos = sNumStartMenuActions - 1;\n"
        "    else if (newPos >= sNumStartMenuActions)\n"
        "        newPos = 0;\n"
        "    sStartMenuCursorPos = (u8)newPos;\n"
        "    StartMenu_DrawGridIconsAndFollower(GetStartMenuWindowId(), sStartMenuCursorPos, 0);\n"
        "    return sStartMenuCursorPos;\n"
        "}\n"
        f"{GRID_MARKER_END}\n"
    )
    assert_no_accents(block, "start_menu_grid_block")
    return block


def patch_start_menu_header(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "include/start_menu.h"
    src = read_text(root, path)
    marker = "/* === SWSH START MENU GRID HEADER START === */"
    if marker in src:
        report_lines.append(f"[IGNORADO] {path}: bloco ja presente (sem duplicacao).")
        return

    addition = (
        f"\n{marker}\n"
        "#define START_MENU_ICON_WIDTH 32\n"
        "#define START_MENU_ICON_HEIGHT 32\n"
        "#define START_MENU_ICON_MAX_COLORS 16\n"
        "void StartMenu_DrawGridIconsAndFollower(u8 windowId, u8 selectedIndex, u16 followerSpecies);\n"
        "/* === SWSH START MENU GRID HEADER END === */\n"
    )
    assert_no_accents(addition, "start_menu_header_addition")

    anchor = "#endif // GUARD_START_MENU_H"
    updated = replace_exact(src, anchor, addition.lstrip() + "\n" + anchor, 1, "start_menu.h grid decl")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: declaradas constantes de icone 32x32 (<=16 cores) e helper de grade.")


def patch_start_menu_grid_fwd_decl(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    marker = "/* === SWSH START MENU GRID FWD DECL START === */"
    if marker in src and "static bool8 StartMenu_IsGridActionLocked(u8 action);" in src:
        report_lines.append(f"[IGNORADO] {path}: declaracoes antecipadas da grade ja presentes.")
        return
    if marker in src:
        # Atualizacao: o bloco antigo so declarava MoveGridCursor.
        # Substitui o bloco inteiro pelo novo (com a declaracao de
        # StartMenu_IsGridActionLocked); o resultado final e identico
        # ao de uma aplicacao nova.
        old_block = (
            f"{marker}\n"
            "// Grade estilo Sword/Shield: declaracao antecipada de\n"
            "// StartMenu_MoveGridCursor (definido no bloco da grade, depois\n"
            "// de HandleStartMenuInput, que ja o chama).\n"
            "static u8 StartMenu_MoveGridCursor(s8 delta);\n"
            "/* === SWSH START MENU GRID FWD DECL END === */\n"
        )
        new_block = (
            f"{marker}\n"
            "// Grade estilo Sword/Shield: declaracoes antecipadas de\n"
            "// StartMenu_MoveGridCursor e StartMenu_IsGridActionLocked\n"
            "// (definidos no bloco da grade, depois de HandleStartMenuInput,\n"
            "// que ja os chama).\n"
            "static u8 StartMenu_MoveGridCursor(s8 delta);\n"
            "static bool8 StartMenu_IsGridActionLocked(u8 action);\n"
            "/* === SWSH START MENU GRID FWD DECL END === */\n"
        )
        assert_no_accents(new_block, "start_menu_grid_fwd_decl_upgrade")
        updated = replace_exact(src, old_block, new_block, 1, "start_menu.c grid fwd decl upgrade")
        write_text(root, path, updated, dry_run=dry_run)
        tag = "SIMULADO (--dry-run)" if dry_run else "OK"
        report_lines.append(f"[{tag}] {path}: declaracao antecipada de StartMenu_IsGridActionLocked adicionada (atualizacao do bloco antigo).")
        return
    # A definicao de StartMenu_MoveGridCursor fica no bloco da grade
    # (inserido antes de AppendToList, depois de HandleStartMenuInput),
    # mas HandleStartMenuInput chama a funcao ANTES da definicao: sem
    # declaracao antecipada o compilador trata como chamada implicita e
    # -Werror quebra a compilacao (CI run #62, src/start_menu.c:568).
    # A declaracao vai junto as outras declaracoes antecipadas do
    # arquivo, logo apos a de HandleStartMenuInput.
    anchor = "static bool8 HandleStartMenuInput(void);"
    addition = (
        f"\n{marker}\n"
        "// Grade estilo Sword/Shield: declaracoes antecipadas de\n"
        "// StartMenu_MoveGridCursor e StartMenu_IsGridActionLocked\n"
        "// (definidos no bloco da grade, depois de HandleStartMenuInput,\n"
        "// que ja os chama).\n"
        "static u8 StartMenu_MoveGridCursor(s8 delta);\n"
        "static bool8 StartMenu_IsGridActionLocked(u8 action);\n"
        "/* === SWSH START MENU GRID FWD DECL END === */\n"
    )
    assert_no_accents(addition, "start_menu_grid_fwd_decl")
    updated = replace_exact(src, anchor, anchor + addition, 1, "start_menu.c grid fwd decl")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: declaracoes antecipadas de StartMenu_MoveGridCursor e StartMenu_IsGridActionLocked antes de HandleStartMenuInput.")


def patch_start_menu_grid(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    new_block = grid_block_text()
    if GRID_MARKER_START in src and "StartMenu_MoveGridCursor" in src:
        block = src.split(GRID_MARKER_START, 1)[1].split(GRID_MARKER_END, 1)[0]
        # Guarda: o bloco esta certo somente sem TEXT_COLOR_BLACK (nao
        # existe neste codigo) E sem uso de COMPOUND_STRING (tambem nao
        # existe; a versao intermediaria do script corrigia o primeiro
        # mas nao o segundo, e precisa ser substituida tambem).
        # Checa o PADRAO DE USO "COMPOUND_STRING(" (chamada do macro),
        # nao a palavra sozinha: o comentario do proprio bloco
        # corrigido menciona o nome sem parenteses, e checar a palavra
        # nua faria a guarda falhar sempre e o bloco ser reescrito a
        # cada execucao (conteudo identico, mas sem IGNORADO limpo).
        if ("TEXT_COLOR_BLACK" not in block
                and "COMPOUND_STRING(" not in block
                and "StartMenu_IsGridActionLocked" in block):
            report_lines.append(f"[IGNORADO] {path}: bloco de grade corrigido ja presente (sem duplicacao).")
            return
    if GRID_MARKER_START in src and GRID_MARKER_END in src:
        start = src.index(GRID_MARKER_START)
        end = src.index(GRID_MARKER_END) + len(GRID_MARKER_END)
        updated = src[:start] + new_block.strip() + src[end:]
        write_text(root, path, updated, dry_run=dry_run)
        tag = "SIMULADO (--dry-run)" if dry_run else "OK"
        report_lines.append(f"[{tag}] {path}: bloco de grade antigo (TEXT_COLOR_BLACK, sem chamada) substituido pelo bloco corrigido.")
        return

    anchor = "void AppendToList(u8 *list, u8 *pos, u8 newEntry)"
    updated = replace_exact(src, anchor, new_block.lstrip() + "\n" + anchor, 1, "start_menu.c grid helpers")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{tag}] {path}: adicionada grade visual 4x2 com rotulos pt-BR sem acento e cursor por cor."
    )


def patch_start_menu_actions(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    marker = "// Grade 4x2 fixa: DEX e POKENAV entram sempre na grade."
    if marker in src:
        report_lines.append(f"[IGNORADO] {path}: DEX e POKENAV ja entram sempre em BuildNormalStartMenu.")
        return
    # Causa raiz dos rotulos sumidos no teste da v1.5 (build #74):
    # DEX e POKENAV so entravam na lista com a flag ligada; no comeco
    # do jogo a grade tinha so 6 rotulos e as 2 celulas vazias
    # quebravam a navegacao 2D (BAIXO na coluna 3 voltava para o
    # comeco em vez de descer para o SAIR). Agora entram sempre; sem
    # a flag, o rotulo fica apagado e o botao A nao faz nada
    # (StartMenu_IsGridActionLocked).
    old = (
        "static void BuildNormalStartMenu(void)\n"
        "{\n"
        "    if (FlagGet(FLAG_SYS_POKEDEX_GET) == TRUE)\n"
        "    {\n"
        "        AddStartMenuAction(MENU_ACTION_POKEDEX);\n"
        "    }\n"
        "    if (FlagGet(FLAG_SYS_POKEMON_GET) == TRUE)\n"
        "    {\n"
        "        AddStartMenuAction(MENU_ACTION_POKEMON);\n"
        "    }\n"
        "\n"
        "    AddStartMenuAction(MENU_ACTION_BAG);\n"
        "\n"
        "    if (FlagGet(FLAG_SYS_POKENAV_GET) == TRUE)\n"
        "    {\n"
        "        AddStartMenuAction(MENU_ACTION_POKENAV);\n"
        "    }\n"
        "\n"
        "    AddStartMenuAction(MENU_ACTION_PLAYER);\n"
        "    AddStartMenuAction(MENU_ACTION_SAVE);\n"
        "    AddStartMenuAction(MENU_ACTION_OPTION);\n"
        "    AddStartMenuAction(MENU_ACTION_EXIT);\n"
        "}\n"
    )
    new = (
        "static void BuildNormalStartMenu(void)\n"
        "{\n"
        "    // Grade 4x2 fixa: DEX e POKENAV entram sempre na grade.\n"
        "    // Antes, sem a flag eles nem entravam na lista: no comeco\n"
        "    // do jogo a grade tinha so 6 rotulos e as 2 celulas vazias\n"
        "    // quebravam a navegacao 2D (ex.: BAIXO na coluna 3 voltava\n"
        "    // para o comeco em vez de descer para o SAIR). Sem a flag,\n"
        "    // o rotulo fica apagado e o botao A nao faz nada\n"
        "    // (StartMenu_IsGridActionLocked).\n"
        "    AddStartMenuAction(MENU_ACTION_POKEDEX);\n"
        "    if (FlagGet(FLAG_SYS_POKEMON_GET) == TRUE)\n"
        "    {\n"
        "        AddStartMenuAction(MENU_ACTION_POKEMON);\n"
        "    }\n"
        "\n"
        "    AddStartMenuAction(MENU_ACTION_BAG);\n"
        "\n"
        "    AddStartMenuAction(MENU_ACTION_POKENAV);\n"
        "\n"
        "    AddStartMenuAction(MENU_ACTION_PLAYER);\n"
        "    AddStartMenuAction(MENU_ACTION_SAVE);\n"
        "    AddStartMenuAction(MENU_ACTION_OPTION);\n"
        "    AddStartMenuAction(MENU_ACTION_EXIT);\n"
        "}\n"
    )
    assert_no_accents(new, "start_menu_build_normal_actions")
    updated = replace_exact(src, old, new, 1, "start_menu.c BuildNormalStartMenu grade fixa")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: BuildNormalStartMenu agora inclui DEX e POKENAV sempre (grade 4x2 cheia; bloqueado fica apagado).")


def patch_start_menu_steps(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    changed = False
    # Guarda: a ligacao do caso 4 tem um comentario proprio. Nao usar
    # "StartMenu_DrawGridIconsAndFollower(GetStartMenuWindowId()" como
    # guarda: o proprio bloco da grade contem essa chamada (dentro de
    # StartMenu_MoveGridCursor) e pularia a ligacao, deixando a chamada
    # da lista antiga sem a definicao removida abaixo.
    case4_marker = "/* 0 = sem seguidor desenhado ainda; o slot fica reservado. */"
    new_case5 = (
        "        if (sStartMenuCursorPos >= sNumStartMenuActions)\n"
        "        {\n"
        "            // O cursor pode ficar fora da lista quando o menu\n"
        "            // reabre com menos acoes (ex.: Safari tem 7): sem\n"
        "            // redesenhar, nenhum rotulo fica azul e o botao A\n"
        "            // abriria a primeira opcao sem o jogador ver.\n"
        "            sStartMenuCursorPos = 0;\n"
        "            StartMenu_DrawGridIconsAndFollower(GetStartMenuWindowId(), sStartMenuCursorPos, 0);\n"
        "        }\n"
        "        CopyWindowToVram(GetStartMenuWindowId(), COPYWIN_MAP);\n"
    )
    if case4_marker in src:
        report_lines.append(f"[IGNORADO] {path}: desenho da grade ja ligado em InitStartMenuStep.")
        old_case5_prev = (
            "        if (sStartMenuCursorPos >= sNumStartMenuActions)\n"
            "            sStartMenuCursorPos = 0;\n"
            "        CopyWindowToVram(GetStartMenuWindowId(), COPYWIN_MAP);\n"
        )
        if old_case5_prev in src:
            # Atualizacao: caso 5 antigo (so fixa o cursor) -> novo
            # (fixa e redesenha a grade para o azul acompanhar).
            src = replace_exact(src, old_case5_prev, new_case5, 1, "start_menu.c case 5 redraw on clamp")
            changed = True
            tag = "SIMULADO (--dry-run)" if dry_run else "OK"
            report_lines.append(f"[{tag}] {path}: caso 5 agora redesenha a grade quando o cursor e fixado (atualizacao).")
        elif new_case5 in src:
            report_lines.append(f"[IGNORADO] {path}: caso 5 com redesenho ja presente.")
        else:
            raise SystemExit(
                "Patch safety check failed for start_menu.c case 5: "
                "caso 4 ligado mas caso 5 em estado desconhecido."
            )
    else:
        old_case4 = (
            "    case 4:\n"
            "        if (PrintStartMenuActions(&sInitStartMenuData[1], 2))\n"
            "            sInitStartMenuData[0]++;\n"
            "        break;\n"
        )
        new_case4 = (
            "    case 4:\n"
            "        /* 0 = sem seguidor desenhado ainda; o slot fica reservado. */\n"
            "        StartMenu_DrawGridIconsAndFollower(GetStartMenuWindowId(), sStartMenuCursorPos, 0);\n"
            "        sInitStartMenuData[0]++;\n"
            "        break;\n"
        )
        src = replace_exact(src, old_case4, new_case4, 1, "start_menu.c case 4 grid draw")
        old_case5 = (
            "        sStartMenuCursorPos = InitMenuNormal(GetStartMenuWindowId(), FONT_NORMAL, 0, 9, 16, sNumStartMenuActions, sStartMenuCursorPos);\n"
            "        CopyWindowToVram(GetStartMenuWindowId(), COPYWIN_MAP);\n"
        )
        src = replace_exact(src, old_case5, new_case5, 1, "start_menu.c case 5 grid cursor")
        changed = True
        tag = "SIMULADO (--dry-run)" if dry_run else "OK"
        report_lines.append(f"[{tag}] {path}: InitStartMenuStep agora desenha a grade (caso 4) e fixa o cursor sem seta (caso 5).")

    # PrintStartMenuActions nao e mais chamado: com -Werror, uma funcao
    # estatica sem uso quebra a compilacao. Remove a definicao e a
    # declaracao, mas SOMENTE se nenhuma chamada restar; se a ligacao
    # do caso 4 nao foi aplicada, falhar alto em vez de deixar a
    # arvore quebrada (chamada sem definicao). A checagem usa o texto
    # em memoria (apos as trocas acima), para o --dry-run funcionar.
    if "PrintStartMenuActions(&sInitStartMenuData[1], 2)" in src:
        raise SystemExit(
            "Patch safety check failed for start_menu.c PrintStartMenuActions: "
            "a chamada no caso 4 ainda existe; a grade nao foi ligada."
        )
    if "PrintStartMenuActions" in src:
        decl = "static bool32 PrintStartMenuActions(s8 *pIndex, u32 count);\n"
        src = replace_exact(src, decl, "", 1, "start_menu.c remove PrintStartMenuActions decl")
        definition = (
            "static bool32 PrintStartMenuActions(s8 *pIndex, u32 count)\n"
            "{\n"
            "    s8 index = *pIndex;\n"
            "\n"
            "    do\n"
            "    {\n"
            "        if (sStartMenuItems[sCurrentStartMenuActions[index]].func.u8_void == StartMenuPlayerNameCallback)\n"
            "        {\n"
            "            PrintPlayerNameOnWindow(GetStartMenuWindowId(), sStartMenuItems[sCurrentStartMenuActions[index]].text, 8, (index << 4) + 9);\n"
            "        }\n"
            "        else\n"
            "        {\n"
            "            StringExpandPlaceholders(gStringVar4, sStartMenuItems[sCurrentStartMenuActions[index]].text);\n"
            "            AddTextPrinterParameterized(GetStartMenuWindowId(), FONT_NORMAL, gStringVar4, 8, (index << 4) + 9, TEXT_SKIP_DRAW, NULL);\n"
            "        }\n"
            "\n"
            "        index++;\n"
            "        if (index >= sNumStartMenuActions)\n"
            "        {\n"
            "            *pIndex = index;\n"
            "            return TRUE;\n"
            "        }\n"
            "\n"
            "        count--;\n"
            "    }\n"
            "    while (count != 0);\n"
            "\n"
            "    *pIndex = index;\n"
            "    return FALSE;\n"
            "}\n"
        )
        src = replace_exact(src, definition, "", 1, "start_menu.c remove PrintStartMenuActions def")
        changed = True
        tag = "SIMULADO (--dry-run)" if dry_run else "OK"
        report_lines.append(f"[{tag}] {path}: PrintStartMenuActions removido (sem uso apos a grade; -Werror).")
    else:
        report_lines.append(f"[IGNORADO] {path}: PrintStartMenuActions ja removido.")
    if changed:
        write_text(root, path, src, dry_run=dry_run)


def patch_start_menu_input(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    changed = False
    # Guarda do botao A para rotulos bloqueados (DEX/POKENAV sem a
    # flag): o rotulo aparece apagado na grade e o A nao faz nada.
    lock_guard = (
        "        // DEX e POKENAV aparecem sempre na grade (veja\n"
        "        // BuildNormalStartMenu): sem a flag, o rotulo fica apagado e\n"
        "        // o botao A nao faz nada aqui.\n"
        "        if (StartMenu_IsGridActionLocked(sCurrentStartMenuActions[sStartMenuCursorPos]))\n"
        "            return FALSE;\n"
    )
    if "StartMenu_IsGridActionLocked(sCurrentStartMenuActions[sStartMenuCursorPos])" in src:
        report_lines.append(f"[IGNORADO] {path}: guarda do botao A para rotulo bloqueado ja presente.")
    else:
        anchor = (
            "    if (JOY_NEW(A_BUTTON))\n"
            "    {\n"
            "        PlaySE(SE_SELECT);\n"
        )
        assert_no_accents(lock_guard, "start_menu_input_lock_guard")
        src = replace_exact(src, anchor, anchor + lock_guard, 1, "start_menu.c A lock guard")
        changed = True
        tag = "SIMULADO (--dry-run)" if dry_run else "OK"
        report_lines.append(f"[{tag}] {path}: botao A nao faz nada em DEX/POKENAV bloqueado (rotulo apagado).")
    if "StartMenu_MoveGridCursor(-4)" in src:
        report_lines.append(f"[IGNORADO] {path}: cursor em grade ja ligado em HandleStartMenuInput.")
        if changed:
            write_text(root, path, src, dry_run=dry_run)
        return
    old_input = (
        "    if (JOY_NEW(DPAD_UP))\n"
        "    {\n"
        "        PlaySE(SE_SELECT);\n"
        "        sStartMenuCursorPos = Menu_MoveCursor(-1);\n"
        "    }\n"
        "\n"
        "    if (JOY_NEW(DPAD_DOWN))\n"
        "    {\n"
        "        PlaySE(SE_SELECT);\n"
        "        sStartMenuCursorPos = Menu_MoveCursor(1);\n"
        "    }\n"
    )
    new_input = (
        "    if (JOY_NEW(DPAD_UP))\n"
        "    {\n"
        "        PlaySE(SE_SELECT);\n"
        "        sStartMenuCursorPos = StartMenu_MoveGridCursor(-4);\n"
        "    }\n"
        "\n"
        "    if (JOY_NEW(DPAD_DOWN))\n"
        "    {\n"
        "        PlaySE(SE_SELECT);\n"
        "        sStartMenuCursorPos = StartMenu_MoveGridCursor(4);\n"
        "    }\n"
        "\n"
        "    if (JOY_NEW(DPAD_LEFT))\n"
        "    {\n"
        "        PlaySE(SE_SELECT);\n"
        "        sStartMenuCursorPos = StartMenu_MoveGridCursor(-1);\n"
        "    }\n"
        "\n"
        "    if (JOY_NEW(DPAD_RIGHT))\n"
        "    {\n"
        "        PlaySE(SE_SELECT);\n"
        "        sStartMenuCursorPos = StartMenu_MoveGridCursor(1);\n"
        "    }\n"
    )
    src = replace_exact(src, old_input, new_input, 1, "start_menu.c grid cursor input")
    changed = True
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: setas movem o cursor na grade (cima/baixo = linha, esquerda/direita = coluna).")
    if changed:
        write_text(root, path, src, dry_run=dry_run)


def patch_start_menu_window(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/menu.c"
    src = read_text(root, path)
    marker = "/* === SWSH START MENU GRID WINDOW START === */"
    if marker in src:
        report_lines.append(f"[IGNORADO] {path}: janela da grade ja presente (sem duplicacao).")
        return
    old = (
        "u8 AddStartMenuWindow(u8 numActions)\n"
        "{\n"
        "    if (sStartMenuWindowId == WINDOW_NONE)\n"
        "        sStartMenuWindowId = AddWindowParameterized(0, 22, 1, 7, (numActions * 2) + 2, 15, 0x139);\n"
        "    return sStartMenuWindowId;\n"
        "}\n"
    )
    new = (
        f"{marker}\n"
        "// Grade 4x2: janela 21x6 tiles (126 tiles, mesmo custo da janela\n"
        "// vertical original) centralizada na tela; cabem os 8 rotulos.\n"
        "/* === SWSH START MENU GRID WINDOW END === */\n"
        "u8 AddStartMenuWindow(u8 numActions)\n"
        "{\n"
        "    (void)numActions;\n"
        "    if (sStartMenuWindowId == WINDOW_NONE)\n"
        "        sStartMenuWindowId = AddWindowParameterized(0, 4, 7, 21, 6, 15, 0x139);\n"
        "    return sStartMenuWindowId;\n"
        "}\n"
    )
    updated = replace_exact(src, old, new, 1, "menu.c grid start menu window")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: janela do menu inicial virou 21x6 tiles centralizada (126 tiles, igual a original).")


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO DE ALTERACOES - START MENU EM GRADE CORRIGIDO (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "Grade 4x2, rotulos curtos pt-BR sem acento, selecao por cor (azul) | Janela 21x6 tiles (126 tiles, igual a original).",
        "Correcoes: TEXT_COLOR_BLACK -> TEXT_COLOR_DARK_GRAY; grade ligada em InitStartMenuStep; cursor em grade; janela centralizada; declaracao antecipada de StartMenu_MoveGridCursor (run #62).",
        "Correcao v1.6 (teste da build #74): DEX e POKENAV entram sempre na grade (grade 4x2 cheia; sem a flag o rotulo fica apagado e o botao A nao faz nada); caso 5 redesenha a grade quando o cursor e fixado; navegacao 2D exata com SAIR sempre no indice 7.",
        "Regras: Gen I-III (386), sem Mega/Battle Net/Costume, dificuldade fixa, pt-BR sem acento, golpes em ingles, especies sem mudar.",
        "Escopo: apenas Start Menu (sem mexer em titulo, menu principal, inicial, traducao, battle bg, item wheel, Resumo nem caixas de mensagem).",
        "=" * 78,
    ]
    write_text(
        root,
        "build/start_menu_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/start_menu_report.txt")


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    report_lines: list[str] = []
    patch_start_menu_header(root, dry_run, report_lines)
    patch_start_menu_grid(root, dry_run, report_lines)
    patch_start_menu_grid_fwd_decl(root, dry_run, report_lines)
    patch_start_menu_actions(root, dry_run, report_lines)
    patch_start_menu_steps(root, dry_run, report_lines)
    patch_start_menu_input(root, dry_run, report_lines)
    patch_start_menu_window(root, dry_run, report_lines)
    write_report(root, report_lines, dry_run=dry_run)
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()
