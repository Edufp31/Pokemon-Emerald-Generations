#!/usr/bin/env python3
"""
Aplica a Fatia 1 do visual de batalha estilo Black/White (caixas de HP)
em battle_bg.c, sem alterar logica de batalha, danos, efeitos ou fundos.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SLICE_START = "// [GEN_BW_BATTLE_HPBOX_SLICE_1]"
SLICE_END = "// [/GEN_BW_BATTLE_HPBOX_SLICE_1]"

SLICE_1_BLOCK = """// [GEN_BW_BATTLE_HPBOX_SLICE_1] Visual estilo Black/White - Caixas de HP (Fatia 1)
// CORRECAO cacada-bugs 2026-12-08 (ver findings-pc-battle.md, achado BW-1):
// a versao anterior carregava sBwHpBoxStylePalette em BG_PLTT_ID(3) e
// BG_PLTT_ID(4), mas esses slots pertencem ao terreno da batalha:
// DrawMainBattleBackground carrega as paletas do terreno em
// BG_PLTT_ID(2) com 3 * PLTT_SIZE_4BPP (slots 2, 3 e 4) e roda SEMPRE
// depois de BattleInitBgsAndWindows (battle_main.c:681-682,
// battle_script_commands.c:10249-10250, reshow caso 1 ->
// LoadBattleTextboxAndBackground). A paleta era sobrescrita antes de
// qualquer frame visivel: a fatia nao fazia nada. As caixas de HP sao
// janelas e usam a paleta 5 (gBattleWindowTextPalette), entao nao existe
// slot BG livre para essa paleta. A funcao fica como no-op documentado
// ate um rework real das caixas de HP (array removido junto: sem uso,
// quebraria a compilacao com -Werror).
static void BW_ApplyHpBoxVisualStyle(void)
{
    // No-op intencional (ver comentario acima).
}
// [/GEN_BW_BATTLE_HPBOX_SLICE_1]
"""
def apply_bw_hpbox_slice_1(content: str, force: bool = False) -> tuple[str, list[str]]:
    changes: list[str] = []

    if SLICE_START in content and SLICE_END in content:
        if not force:
            changes.append("Bloco [GEN_BW_BATTLE_HPBOX_SLICE_1] ja presente; nenhuma alteracao aplicada (idempotente).")
            return content, changes
        start_idx = content.index(SLICE_START)
        end_idx = content.index(SLICE_END) + len(SLICE_END)
        if end_idx < len(content) and content[end_idx:end_idx + 1] == "\n":
            end_idx += 1
        content = content[:start_idx] + content[end_idx:]
        changes.append("Bloco [GEN_BW_BATTLE_HPBOX_SLICE_1] existente removido para reaplicacao (--force).")

    anchor = "void BattleInitBgsAndWindows(void)\n"
    if anchor not in content:
        raise ValueError("Ancora BattleInitBgsAndWindows nao encontrada no arquivo alvo.")

    content = content.replace(anchor, SLICE_1_BLOCK + "\n" + anchor, 1)
    changes.append("Inserido bloco declarativo e helper BW_ApplyHpBoxVisualStyle() antes de BattleInitBgsAndWindows().")

    hook_target = "    InitWindows(gBattleWindowTemplates[gBattleScripting.windowsType]);\n"
    hook_replacement = (
        "    InitWindows(gBattleWindowTemplates[gBattleScripting.windowsType]);\n"
        "    BW_ApplyHpBoxVisualStyle();\n"
    )
    if hook_target in content and "BW_ApplyHpBoxVisualStyle();" not in content:
        content = content.replace(hook_target, hook_replacement, 1)
        changes.append("Integrada chamada BW_ApplyHpBoxVisualStyle() em BattleInitBgsAndWindows().")

    return content, changes


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica Fatia 1 (caixas de HP BW) em battle_bg.c.")
    parser.add_argument("--target", required=True, help="Caminho para o arquivo battle_bg.c")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar alteracoes no disco")
    parser.add_argument("--force", action="store_true", help="Reaplica o bloco da Fatia 1 se ja existir")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.is_file():
        print(f"Erro: arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")
    updated, changes = apply_bw_hpbox_slice_1(original, force=args.force)

    print(f"Alvo: {target_path}")
    print(f"Modo: {'DRY-RUN (sem gravacao)' if args.dry_run else 'ESCRITA'}")
    for item in changes:
        print(f"  - {item}")

    if args.dry_run:
        print(f"Bytes originais: {len(original)} | Bytes resultantes: {len(updated)} | Modificado: {updated != original}")
        return 0

    if updated != original:
        target_path.write_text(updated, encoding="utf-8")
        print("Arquivo atualizado com sucesso.")
    else:
        print("Nenhuma escrita necessaria.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())