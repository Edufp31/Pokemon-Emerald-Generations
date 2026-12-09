#!/usr/bin/env python3
"""
apply_lote4_battle_panels_18.py — Pokemon-Emerald-Generations (1.8, LOTE 4: paineis de batalha)

O que este script faz (tudo local; nada sobe no GitHub, nenhuma CI):
- Instala 5 assets em graphics/battle_interface/:
  text.pal                <- grafica-18/lote4-l7/text.pal (paleta 5 L7+branco,
                             decisao do Eduardo 2026-12-09 11:55 BRT; SHA-256 a9f86ad9...)
  ball_status_bar.png     <- grafica-18/lote1-l2/party_team_bar_128x8_l2.png
                             (barra do lote 4 remapada para a paleta L2; SHA-256 01e62002...)
  move_window.png         <- grafica-18/lote4/move_window_64x16.png (SHA-256 4c2a5fe0...)
  pp_window.png           <- grafica-18/lote4/pp_window_32x16.png (SHA-256 4309075e...)
  type_window.png         <- grafica-18/lote4/type_window_64x16.png (SHA-256 623f4a18...)
- Aplica o patch em C dos paineis (variante C, ver abaixo) em 3 arquivos:
  src/graphics.c, include/graphics.h, src/battle_message.c.
- Suporta:
  - `--dry-run`: mostra o que seria escrito/editado sem alterar o disco.
  - `--check`: verifica se os 5 assets estao no lugar e byte-identicos E se
    as 11 edicoes em C estao aplicadas (exit 0) ou lista o que falta/difere
    (exit 1).
  - Aplicacao padrao: pre-valida TUDO antes de escrever qualquer coisa.
    Um destino de asset so pode estar em estados conhecidos: ausente,
    byte-identico ao embutido, ou byte-identico a um conteudo previo
    conhecido (base vanilla e, para ball_status_bar.png, o conteudo
    instalado pelo script do lote 1 / L2). Qualquer outro conteudo
    (ex.: arquivo corrompido ou de outra versao) e fail-high: o script
    aborta com exit 1 sem escrever nada. Cada edicao em C e classificada
    como pendente ou aplicada por contagem exata das ancoras; qualquer
    outro estado (ancora ausente e marca ausente, ancora duplicada, etc.)
    e fail-high, sem escrever nada.
  - Cria diretorios faltantes e confere o MD5 de cada arquivo escrito.
- Idempotente: segunda execucao e no-op (0 escritos, 0 edicoes, exit 0).
- Nao altera nenhum outro arquivo. Nao toca nos scripts aprovados das
  Etapas 2 e 4.

Correcao ao relatorio L7 (VERIFICACAO-LOTE4-L7.md §9 e ETAPA5 §(c)): o
"MD5 da base 76f28b92..." citado la e o prefixo do SHA-256 do text.pal
vanilla (76f28b922b0b12ee...), nao o MD5. Os scripts Fatia usam MD5; o
MD5 real do text.pal vanilla (medido em scratch-etapa4/base) e
7d596726d2d50460796981e427673e08. E esse o valor embutido aqui como base.

O patch em C (variante C — desvio documentado do esboco do DESIGN):
O DESIGN (INTEGRACAO-LOTE4-DESIGN.md §3.4, opcao (a)) propoe o blit do
painel no pixel buffer APOS o fill e ANTES do texto. A verificacao
(sim_lote4_blit.py, glifos reais + larguras reais) PROVOU que isso nao
funciona: cada glifo repinta o retangulo inteiro com bg 14
(GenerateFontHalfRowLookupTable mapeia o bit 0 do glifo para o nibble bg;
GLYPH_COPY escreve todo nibble != 0 — gflib/text.c), e o texto (x=0, y=1,
altura 15) apaga 35%-86% da moldura (QUICK ATTACK 65%, "35/35" 71%,
"TIPO/VENENO" 86%). O esboco mesmo pedia essa verificacao ("a area de
texto tem que ficar dentro do fundo 14 do painel, sem cobrir a moldura")
e ela FALHOU. O patch implementado e a variante C:
  1. O texto e impresso primeiro (AddTextPrinter com speed=0 renderiza
     de forma sincrona e marca o printer como inativo — gflib/text.c).
  2. BattleBlitMovePanel() blita o painel MASCARADO logo depois: so
     escreve o pixel do painel onde o buffer ainda e fundo (0xE). A tinta
     (fg) e a sombra do texto nunca sao sobrescritas; a moldura sobrevive
     (move: 0,6%-3,8% perdidos, so onde a tinta cruza as linhas decorativas
     internas; PP: 3,2%/12,9%; tipo: o slot do icone fica atras do texto).
  3. O texto das 6 janelas com x=0 passa a x=2 (nas tabelas Normal e Arena),
     como no preview do lote 4: o nome mais longo ("QUICK ATTACK", 57 px)
     continua cabendo (2+57=59 <= 64) e a borda esquerda sobrevive.
  4. Os tiles dos paineis vao como PNGs novos (regras genericas do Makefile
     geram os .4bpp; o scaninc ja cobre os INCBINs em src/graphics.c) e sao
     declarados com INCBIN_U32 ao lado de gBattleWindowTextPalette.
  5. PP cheio (var 3): SetPpNumbersPaletteInMoveSelection passa a usar
     branco (0x7FFF, 18,44:1) como fg em vez do cinza do text_pp.pal
     (2,08:1) — so em batalha; o Resumo nao passa por aqui, entao nao muda.
     (Era a pendencia do L7 §5, marcada para o Jim; implementada aqui por
     fazer parte deste patch — 3 linhas, mesmo arquivo.)

O que este script NAO faz (pendente, ver VERIFICACAO-LOTE4.md):
- O icone de tipo no slot do painel de tipo: os graficos existentes
  (graphics/types/*.png) sao pilulas em INGLES ("GRASS"/"FIRE"), sprites
  da Pokedex com paleta propria — nao ha como blita-los na janela BG
  (paleta 5). O slot fica como fundo azul-escuro atras do texto "TIPO/ X"
  ate alguem desenhar pilulas em pt-BR + o codigo para exibi-las.
- Teste em mGBA (Eduardo, no trabalho): menu de golpes, PP, tipo,
  descricao, cursor, Arena, Dome.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
from pathlib import Path
import sys

# ---------------------------------------------------------------------------
# Assets: rel_path -> (md5_novo, [md5s_previos_conhecidos], base64)
# md5s previos: "base" = vanilla (scratch-etapa4/base); "l2" = instalado
# pelo script do lote 1 / L2 (apply_lote1_l2_healthbox_18.py).
# ---------------------------------------------------------------------------
ASSETS: dict[str, tuple[str, list[str], str]] = {
    "graphics/battle_interface/text.pal": (
        "fed523745debba44b88669ce72126856",  # L7+branco (lote4-l7/text.pal)
        ["7d596726d2d50460796981e427673e08"],  # base vanilla (SHA-256 76f28b92...)
        "SkFTQy1QQUwKMDEwMAoxNgowIDAgMAoyNTUgMjU1IDI1NQo5IDIxIDMxCjE3IDM1IDQ4CjI3IDU0"
        "IDY3CjM3IDU2IDcyCjQyIDkxIDczCjU1IDEzMiA3OAo5MSAxODAgMTAwCjE1MSAyMTggMTM2CjI1"
        "IDM5IDUzCjMwIDYyIDc4CjI1NSAyNTUgMjU1CjI1NSAyNTUgMjU1CjkgMjEgMzEKNCAxMCAxNwo=",
    ),
    "graphics/battle_interface/ball_status_bar.png": (
        "e80e5cb5bbe5c7b86f6e942caa86d00c",  # barra L4 remapada p/ paleta L2
        [
            "72bfc61e579c6c4cc53019041cad9dbd",  # base vanilla
            "fb72f84226ef2522a20ecdd77e4ec2be",  # instalado pelo script L1/L2
        ],
        "iVBORw0KGgoAAAANSUhEUgAAAIAAAAAICAMAAAAGAwdMAAAAMFBMVEUAAADf8tAJFR8RIzAbNkMq"
        "W0k3hE5btGSX2oj/5gAlOEgZJzUel08ysekWZaTvy2h9wktmAAAALElEQVR4nGNgGHjARQeAz34W"
        "Ln6aAy4WfAHARAeALwhGHcDCTAeALw0MMAAAIHQNixktGwkAAAAASUVORK5CYII=",
    ),
    "graphics/battle_interface/move_window.png": (
        "e311da89739465e1c5a3aa1222b0618a",  # lote4/move_window_64x16.png
        [],  # arquivo novo: so aceita ausente ou byte-identico ao embutido
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAAAQBAMAAABUyWQaAAAAMFBMVEUAAAAEChEJFR8RIzAbNkMl"
        "OEgqW0k3hE5btGSX2ogZJzUePk4ybn7f8tAJFR8EChHdHAOSAAAAVklEQVR4nGN8l86AD8xkfLqY"
        "UQCn9P8P1xgjzBLwGPBrLhMDPnkGNgYmvC5gYGBgYvjBUIBbuoEYEwaDAg6GCbilqeELxqeLlfBI"
        "37vGwnn2LD4DZgIAPe8R8GrKM1IAAAAASUVORK5CYII=",
    ),
    "graphics/battle_interface/pp_window.png": (
        "f23ec490f35e50768bff0d18be96de3b",  # lote4/pp_window_32x16.png
        [],  # arquivo novo
        "iVBORw0KGgoAAAANSUhEUgAAACAAAAAQBAMAAACFLmBqAAAAMFBMVEUAAAAEChEJFR8RIzAbNkMl"
        "OEgqW0k3hE5btGSX2ogZJzUePk4ybn7f8tAJFR8EChHdHAOSAAAAUklEQVR4nGN8l86ADGYyPl3M"
        "KADn/v9wjTHCLAFJwa+5TAzIfAY2BiYYMwBKMzH8QFbRgFDBAFdBDQEOHLZswKWF8eliJSTuvWss"
        "nGfPIiuYCQDWmhHwCc1HMwAAAABJRU5ErkJggg==",
    ),
    "graphics/battle_interface/type_window.png": (
        "1ed59772519db7f8b7c2f88a120029e8",  # lote4/type_window_64x16.png
        [],  # arquivo novo
        "iVBORw0KGgoAAAANSUhEUgAAAEAAAAAQBAMAAABUyWQaAAAAMFBMVEUAAAAEChEJFR8RIzAbNkMl"
        "OEgqW0k3hE5btGSX2ogZJzUePk4ybn7f8tAJFR8EChHdHAOSAAAAb0lEQVR4nGN8l86AD8xkfLqY"
        "UQCn9P8P1xgjzBLwGPBrLgtDQgWqWAcyh42BheHHWVQFDR8muMLY3BsYWLAZvBuhWpwJjwMYGBgY"
        "GIaAggYGFgYOY3QxFMCCFnQYgPHpYiU80veusXCePYtHAcNMAEx5F9SAc8yFAAAAAElFTkSuQmCC",
    ),
}

# ---------------------------------------------------------------------------
# Patch em C. Cada edicao: (arquivo, ancora_antiga, texto_novo, marca,
#   n_antiga_quando_pendente, n_antiga_quando_aplicada, n_marca_aplicada)
# "marca" e um trecho que so existe no texto novo (prova de aplicado).
# Nas insercoes o texto novo CONTeM a ancora, por isso n_antiga_aplicada=1.
# ---------------------------------------------------------------------------
_BLIT_FUNC = """// [GEN_LOTE4_BATTLE_PANELS] Paineis de batalha do lote 4 (1.8).
// Blit mascarado do painel no pixel buffer da janela, DEPOIS de o texto
// ter sido impresso por AddTextPrinter: so escreve o pixel do painel onde
// o buffer ainda e fundo (0xE), entao a tinta (fg) e a sombra do texto
// nunca sao sobrescritas e a moldura sobrevive. Blitar ANTES do texto
// (esboco original do DESIGN, opcao (a)) nao funciona: cada glifo repinta
// o retangulo inteiro com bg 14 (GenerateFontHalfRowLookupTable +
// GLYPH_COPY, gflib/text.c) e apagaria 35%-86% da moldura
// (medido em sim_lote4_blit.py). So as 7 janelas dos paineis sao tocadas;
// o texto com speed=0 e renderizado de forma sincrona por AddTextPrinter,
// entao o blit aqui ve o texto final (gflib/text.c).
static void BattleBlitMovePanel(u8 windowId)
{
    const u8 *panel;
    u8 *tileData;
    u16 size;
    u16 i;

    switch (windowId)
    {
    case B_WIN_MOVE_NAME_1:
    case B_WIN_MOVE_NAME_2:
    case B_WIN_MOVE_NAME_3:
    case B_WIN_MOVE_NAME_4:
        panel = (const u8 *)gBattleMovePanelGfx;
        break;
    case B_WIN_PP:
    case B_WIN_PP_REMAINING:
        panel = (const u8 *)gBattlePpPanelGfx;
        break;
    case B_WIN_MOVE_TYPE:
        panel = (const u8 *)gBattleTypePanelGfx;
        break;
    default:
        return;
    }

    size = gWindows[windowId].window.width * gWindows[windowId].window.height * 32;
    tileData = gWindows[windowId].tileData;
    for (i = 0; i < size; i++)
    {
        u8 panelByte = panel[i];
        u8 windowByte = tileData[i];

        if ((panelByte & 0xF) != 0xE && (windowByte & 0xF) == 0xE)
            windowByte = (windowByte & 0xF0) | (panelByte & 0xF);
        if ((panelByte & 0xF0) != 0xE0 && (windowByte & 0xF0) == 0xE0)
            windowByte = (windowByte & 0x0F) | (panelByte & 0xF0);
        tileData[i] = windowByte;
    }
}"""

C_EDITS: list[tuple[str, str, str, str, int, int, int]] = [
    # E1: src/graphics.c — declara os 3 paineis ao lado de gBattleWindowTextPalette.
    (
        "src/graphics.c",
        'const u32 gBattleWindowTextPalette[] = INCBIN_U32("graphics/battle_interface/text.gbapal.lz");\n'
        'const u16 gPPTextPalette[] = INCBIN_U16("graphics/battle_interface/text_pp.gbapal");',
        'const u32 gBattleWindowTextPalette[] = INCBIN_U32("graphics/battle_interface/text.gbapal.lz");\n'
        'const u16 gPPTextPalette[] = INCBIN_U16("graphics/battle_interface/text_pp.gbapal");\n'
        'const u32 gBattleMovePanelGfx[] = INCBIN_U32("graphics/battle_interface/move_window.4bpp");\n'
        'const u32 gBattlePpPanelGfx[] = INCBIN_U32("graphics/battle_interface/pp_window.4bpp");\n'
        'const u32 gBattleTypePanelGfx[] = INCBIN_U32("graphics/battle_interface/type_window.4bpp");',
        "gBattleMovePanelGfx[] = INCBIN_U32",
        1, 1, 1,
    ),
    # E2: include/graphics.h — externs dos 3 paineis.
    (
        "include/graphics.h",
        "extern const u32 gBattleWindowTextPalette[];",
        "extern const u32 gBattleWindowTextPalette[];\n"
        "extern const u32 gBattleMovePanelGfx[];\n"
        "extern const u32 gBattlePpPanelGfx[];\n"
        "extern const u32 gBattleTypePanelGfx[];",
        "extern const u32 gBattleMovePanelGfx[];",
        1, 1, 1,
    ),
    # E3: src/battle_message.c — insere BattleBlitMovePanel antes de BattlePutTextOnWindow.
    (
        "src/battle_message.c",
        "void BattlePutTextOnWindow(const u8 *text, u8 windowId)\n{",
        _BLIT_FUNC + "\n\nvoid BattlePutTextOnWindow(const u8 *text, u8 windowId)\n{",
        "static void BattleBlitMovePanel(u8 windowId)",
        1, 1, 1,
    ),
    # E4: src/battle_message.c — chama o blit depois de AddTextPrinter.
    (
        "src/battle_message.c",
        "    AddTextPrinter(&printerTemplate, speed, NULL);\n\n    if (copyToVram)",
        "    AddTextPrinter(&printerTemplate, speed, NULL);\n\n    BattleBlitMovePanel(windowId);\n\n    if (copyToVram)",
        "    BattleBlitMovePanel(windowId);",
        1, 0, 1,
    ),
    # E5: src/battle_message.c — PP cheio (var 3) em branco, so em batalha.
    (
        "src/battle_message.c",
        "    gPlttBufferUnfaded[BG_PLTT_ID(5) + 12] = palPtr[(var * 2) + 0];\n"
        "    gPlttBufferUnfaded[BG_PLTT_ID(5) + 11] = palPtr[(var * 2) + 1];",
        "    if (var == 3)\n"
        "    {\n"
        "        // [GEN_LOTE4_PP_FULL] PP cheio: branco (18,44:1) em vez do cinza\n"
        "        // do text_pp.pal (2,08:1) sobre o fundo escuro da paleta 5 (L7).\n"
        "        // A sombra continua a de text_pp.pal. So a batalha usa este caminho\n"
        "        // (o Resumo carrega gPPTextPalette direto, sem passar por aqui).\n"
        "        gPlttBufferUnfaded[BG_PLTT_ID(5) + 12] = 0x7FFF;\n"
        "    }\n"
        "    else\n"
        "    {\n"
        "        gPlttBufferUnfaded[BG_PLTT_ID(5) + 12] = palPtr[(var * 2) + 0];\n"
        "    }\n"
        "    gPlttBufferUnfaded[BG_PLTT_ID(5) + 11] = palPtr[(var * 2) + 1];",
        "[GEN_LOTE4_PP_FULL]",
        1, 0, 1,
    ),
]

# E6: x=0 -> x=2 nas 6 janelas com x=0 (2 ocorrencias cada: tabelas Normal e Arena).
for _win in (
    "B_WIN_MOVE_NAME_1",
    "B_WIN_MOVE_NAME_2",
    "B_WIN_MOVE_NAME_3",
    "B_WIN_MOVE_NAME_4",
    "B_WIN_PP",
    "B_WIN_MOVE_TYPE",
):
    _old = (
        f"    [{_win}] = {{\n"
        "        .fillValue = PIXEL_FILL(0xE),\n"
        "        .fontId = FONT_NARROW,\n"
        "        .x = 0,"
    )
    _new = (
        f"    [{_win}] = {{\n"
        "        .fillValue = PIXEL_FILL(0xE),\n"
        "        .fontId = FONT_NARROW,\n"
        "        .x = 2,"
    )
    C_EDITS.append(("src/battle_message.c", _old, _new, _new, 2, 0, 2))


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def decode_and_verify(rel_path: str, expected_md5: str, b64_data: str) -> bytes:
    raw = base64.b64decode(b64_data, validate=True)
    actual_md5 = md5_bytes(raw)
    if actual_md5 != expected_md5:
        raise RuntimeError(
            f"Corrupcao interna em {rel_path}: md5={actual_md5}, esperado={expected_md5}"
        )
    return raw


def classify_edits(root: Path) -> tuple[list, list, list]:
    """Classifica cada edicao em C como pendente/aplicada/erro.
    Devolve (pendentes, aplicadas, erros). Nao escreve nada."""
    pending: list = []
    applied: list = []
    errors: list[str] = []
    cache: dict[str, str] = {}
    for idx, (rel, old, new, mark, n_old_pend, n_old_appl, n_mark_appl) in enumerate(C_EDITS):
        path = root / rel
        if rel not in cache:
            if not path.exists():
                errors.append(f"edicao {idx} ({rel}): arquivo nao existe")
                continue
            cache[rel] = path.read_text()
        text = cache[rel]
        n_old = text.count(old)
        n_mark = text.count(mark)
        if n_old == n_old_pend and n_mark == 0:
            pending.append((idx, rel, old, new))
        elif n_old == n_old_appl and n_mark == n_mark_appl:
            applied.append(idx)
        else:
            errors.append(
                f"edicao {idx} ({rel}): estado inesperado "
                f"(ancora={n_old}, marca={n_mark}); esperado pendente "
                f"({n_old_pend}/0) ou aplicado ({n_old_appl}/{n_mark_appl}). "
                f"Abortando sem escrever nada."
            )
    return pending, applied, errors


def cmd_check(root: Path) -> int:
    missing: list[str] = []
    mismatched: list[str] = []
    for rel_path, (expected_md5, _, _) in ASSETS.items():
        dest = root / rel_path
        if not dest.exists():
            missing.append(rel_path)
        else:
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 != expected_md5:
                mismatched.append(f"{rel_path} (atual={actual_md5}, esperado={expected_md5})")
    pending, applied, errors = classify_edits(root)
    ok = True
    for m in missing:
        print(f"[FALTANDO] {m}", file=sys.stderr)
        ok = False
    for mm in mismatched:
        print(f"[DIVERGENTE] {mm}", file=sys.stderr)
        ok = False
    for e in errors:
        print(f"[ERRO] {e}", file=sys.stderr)
        ok = False
    if pending:
        for idx, rel, _, _ in pending:
            print(f"[FALTANDO] edicao em C {idx} ({rel}) nao aplicada", file=sys.stderr)
        ok = False
    if ok:
        print(
            f"[CHECK OK] {len(ASSETS)} assets byte-identicos e "
            f"{len(C_EDITS)} edicoes em C aplicadas."
        )
        return 0
    return 1


def cmd_apply(root: Path, dry_run: bool) -> int:
    to_write: list[tuple[Path, str, bytes]] = []
    already_ok = 0

    # Pre-validacao de TODOS os destinos de asset antes de escrever nada.
    for rel_path, (expected_md5, prior_md5s, b64_data) in ASSETS.items():
        raw = decode_and_verify(rel_path, expected_md5, b64_data)
        dest = root / rel_path
        if dest.exists():
            actual_md5 = md5_bytes(dest.read_bytes())
            if actual_md5 == expected_md5:
                already_ok += 1
                continue
            if actual_md5 not in prior_md5s:
                print(
                    f"[ERRO] Arquivo existente diverge do embutido E dos conteudos "
                    f"previos conhecidos: {rel_path} "
                    f"(atual={actual_md5}, esperado={expected_md5}, "
                    f"previos={prior_md5s}). Abortando sem escrever nada.",
                    file=sys.stderr,
                )
                return 1
        to_write.append((dest, expected_md5, raw))

    # Pre-validacao de TODAS as edicoes em C antes de escrever nada.
    pending, applied, errors = classify_edits(root)
    if errors:
        for e in errors:
            print(f"[ERRO] {e}", file=sys.stderr)
        return 1

    if dry_run:
        for dest, _, _ in to_write:
            print(f"[DRY-RUN] Escreveria {dest.relative_to(root)}")
        for idx, rel, _, _ in pending:
            print(f"[DRY-RUN] Editaria {rel} (edicao {idx})")
        print(
            f"[DRY-RUN OK] {len(to_write)} arquivo(s) seriam escritos, "
            f"{len(pending)} edicao(oes) em C seriam aplicadas, "
            f"{already_ok} asset(s) ja identico(s), {len(applied)} edicao(oes) ja aplicada(s)."
        )
        return 0

    for dest, expected_md5, raw in to_write:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        written_md5 = md5_bytes(dest.read_bytes())
        if written_md5 != expected_md5:
            print(
                f"[ERRO] Falha na verificacao pos-escrita em {dest}: "
                f"md5={written_md5}, esperado={expected_md5}",
                file=sys.stderr,
            )
            return 1

    # Aplica as edicoes em C (uma escrita por arquivo, com as edicoes dele).
    by_file: dict[str, list[tuple[str, str]]] = {}
    for _, rel, old, new in pending:
        by_file.setdefault(rel, []).append((old, new))
    for rel, edits in by_file.items():
        path = root / rel
        text = path.read_text()
        for old, new in edits:
            text = text.replace(old, new)
        path.write_text(text)
        # Re-classifica: tudo neste arquivo tem que estar aplicado agora.
        _, _, errors2 = classify_edits(root)
        if errors2:
            for e in errors2:
                print(f"[ERRO] Pos-escrita em {rel}: {e}", file=sys.stderr)
            return 1

    print(
        f"[OK] {len(to_write)} arquivo(s) escrito(s) e verificados, "
        f"{len(pending)} edicao(oes) em C aplicada(s), "
        f"{already_ok} asset(s) ja identico(s), {len(applied)} edicao(oes) ja aplicada(s)."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Lote 4 (1.8): instala os paineis de batalha (paleta L7, barra L2, "
        "3 paineis) e aplica o patch em C (blit mascarado + PP cheio branco)."
    )
    parser.add_argument("--root", type=Path, default=Path("."), help="Raiz do repositorio.")
    parser.add_argument("--dry-run", action="store_true", help="Mostra o que seria escrito sem escrever.")
    parser.add_argument("--check", action="store_true", help="Verifica se tudo esta instalado e aplicado.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root)
    return cmd_apply(args.root, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
