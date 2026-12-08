#!/usr/bin/env python3
"""
Aplica a Fatia 3 do PC Sword/Shield (tilesets/tilemaps do painel lateral e barra
da equipe + ajustes finos de animacao de transicao) em pokemon_storage_system.c.
CORRIGIDO cacada-bugs 2026-12-08 (ver findings-pc-battle.md, achado PC-3):
removido o load da paleta em BG_PLTT_ID(2) + array sSwShSidePanelAndPartyPal
(sobrescrevia a paleta do painel "Pkmn Data"). Base: versao do repo main
(com correcao #71 e migracao do bloco antigo), SHA 5d3ac979d0341ac4a292ab6eed93e66b89474a30cd4ec3ae50a28a66b387018e.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SLICE_START = "// [GEN_SWSH_PC_SLICE_3]"
SLICE_END = "// [/GEN_SWSH_PC_SLICE_3]"

SLICE_3_BLOCK = """// [GEN_SWSH_PC_SLICE_3] Acabamento lateral/equipe e transicoes finas Sword/Shield
// Correcao build #71: TilemapUtil_Update e usada por
// SwSh_RefinePartyAndSidePanelTilemaps() logo abaixo, mas o bloco e inserido
// antes dos prototipos TilemapUtil do arquivo (o prototipo vanilla fica
// depois do ponto de insercao). Sem esta declaracao o agbcc diz
// "implicit declaration" e trata o aviso como erro. Declaracao identica a
// do vanilla, repetida aqui para garantir que o uso ja esteja declarado.
static void TilemapUtil_Update(u8);
#define SWSH_OPEN_EFFECT_SPEED       16
#define SWSH_CLOSE_EFFECT_SPEED      16
#define SWSH_PARTY_SLIDE_STEP_PX     8
#define SWSH_PARTY_SLIDE_STEPS       20

static void SwSh_RefinePartyAndSidePanelTilemaps(void)
{
    u16 idx;

    if (sStorage == NULL)
        return;

    // CORRECAO cacada-bugs 2026-12-08 (ver findings-pc-battle.md, achado PC-3):
    // a versao anterior carregava sSwShSidePanelAndPartyPal em
    // BG_PLTT_ID(2), mas a paleta 2 e a paleta do painel "Pkmn Data"
    // (sPkmnDataGray_Pal, carregada em InitPalettesAndSprites) e nada a
    // recarrega depois de InitSupplementalTilemaps: o load sobrescrevia
    // o painel Pkmn Data em toda abertura do PC. A paleta 1 e a do menu
    // da equipe (gStorageSystemPartyMenu_Pal) e tambem nao esta livre.
    // O refinamento vivo (bit de paleta 12 + TilemapUtil_Update) fica;
    // o array foi removido junto (sem uso, -Werror).

    // Garante bit de paleta consistente nas linhas dos slots da barra da equipe
    for (idx = 0; idx < ARRAY_COUNT(sStorage->partyMenuTilemapBuffer); idx++)
    {
        if (sStorage->partyMenuTilemapBuffer[idx] != 0)
            sStorage->partyMenuTilemapBuffer[idx] = (u16)((sStorage->partyMenuTilemapBuffer[idx] & 0x0FFFu) | (1u << 12));
    }

    TilemapUtil_Update(TILEMAPID_PARTY_MENU);
    ScheduleBgCopyTilemapToVram(1);
}

static void SwSh_TunePcTransitions(void)
{
    if (sStorage == NULL)
        return;

    if (sStorage->partyMenuMoveTimer > SWSH_PARTY_SLIDE_STEPS)
        sStorage->partyMenuMoveTimer = SWSH_PARTY_SLIDE_STEPS;
}
// [/GEN_SWSH_PC_SLICE_3]
"""
def apply_slice_3(content: str, force: bool = False) -> tuple[str, list[str]]:
    changes: list[str] = []
    block_present = False

    if SLICE_START in content and SLICE_END in content:
        if not force:
            # Migracao build #71: blocos antigos nao tem a declaracao de
            # TilemapUtil_Update e quebram a compilacao. Se o bloco existente
            # nao tem a declaracao DENTRO DELE (o prototipo vanilla existe
            # no arquivo, mas fica depois do ponto de insercao), substitui
            # pelo bloco novo; senao, idempotente. Depois da migracao,
            # continua para os outros ajustes abaixo, sem reinserir o bloco.
            import re as _re
            _m = _re.search(
                _re.escape(SLICE_START) + r".*?" + _re.escape(SLICE_END),
                content, flags=_re.DOTALL,
            )
            _old_block = _m.group(0) if _m else ""
            if "static void TilemapUtil_Update(u8);" not in _old_block:
                pattern = _re.compile(
                    _re.escape(SLICE_START) + r".*?" + _re.escape(SLICE_END),
                    flags=_re.DOTALL,
                )
                updated, count = pattern.subn(SLICE_3_BLOCK, content, count=1)
                if count > 0 and updated != content:
                    content = updated
                    changes.append("Bloco [GEN_SWSH_PC_SLICE_3] antigo atualizado com a declaracao de TilemapUtil_Update (build #71).")
                    block_present = True
                else:
                    changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; nenhuma alteracao aplicada (idempotente).")
                    return content, changes
            else:
                changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; nenhuma alteracao aplicada (idempotente).")
                return content, changes
        else:
            start_idx = content.index(SLICE_START)
            end_idx = content.index(SLICE_END) + len(SLICE_END)
            if end_idx < len(content) and content[end_idx:end_idx + 1] == "\n":
                end_idx += 1
            content = content[:start_idx] + content[end_idx:]
            changes.append("Bloco [GEN_SWSH_PC_SLICE_3] existente removido para reaplicacao (--force).")

    if not block_present:
        anchor_slice2 = "// [/GEN_SWSH_PC_SLICE_2]\n"
        if anchor_slice2 in content:
            content = content.replace(anchor_slice2, anchor_slice2 + SLICE_3_BLOCK, 1)
            changes.append("Inserido bloco declarativo e helpers [GEN_SWSH_PC_SLICE_3] apos [/GEN_SWSH_PC_SLICE_2].")
        else:
            anchor_init = "static void InitPalettesAndSprites(void);\n"
            if anchor_init not in content:
                raise ValueError("Ancora de insercao nao encontrada no arquivo alvo.")
            content = content.replace(anchor_init, SLICE_3_BLOCK + "\n" + anchor_init, 1)
            changes.append("Inserido bloco [GEN_SWSH_PC_SLICE_3] antes de InitPalettesAndSprites.")

    old_open = "ComputerScreenOpenEffect(20, 0, 1);"
    new_open = "ComputerScreenOpenEffect(SWSH_OPEN_EFFECT_SPEED, 0, 1);"
    if old_open in content:
        content = content.replace(old_open, new_open, 1)
        changes.append("Ajustada velocidade de abertura do PC para SWSH_OPEN_EFFECT_SPEED (16).")

    old_close_1 = "ComputerScreenCloseEffect(20, 0, 1);"
    new_close_1 = "ComputerScreenCloseEffect(SWSH_CLOSE_EFFECT_SPEED, 0, 1);"
    if old_close_1 in content:
        content = content.replace(old_close_1, new_close_1, 1)
        changes.append("Ajustada velocidade de fechamento (Close Box) para SWSH_CLOSE_EFFECT_SPEED (16).")

    old_close_0 = "ComputerScreenCloseEffect(20, 0, 0);"
    new_close_0 = "ComputerScreenCloseEffect(SWSH_CLOSE_EFFECT_SPEED, 0, 0);"
    if old_close_0 in content:
        content = content.replace(old_close_0, new_close_0, 1)
        changes.append("Ajustada velocidade de fechamento (B button) para SWSH_CLOSE_EFFECT_SPEED (16).")

    old_party_call = "    SetPartySlotTilemaps();\n"
    new_party_call = "    SetPartySlotTilemaps();\n    SwSh_RefinePartyAndSidePanelTilemaps();\n"
    if old_party_call in content and "SwSh_RefinePartyAndSidePanelTilemaps();" not in content:
        content = content.replace(old_party_call, new_party_call, 1)
        changes.append("Integrado SwSh_RefinePartyAndSidePanelTilemaps() apos SetPartySlotTilemaps().")

    old_show_party_step = "    if (++sStorage->partyMenuMoveTimer == 20)\n"
    new_show_party_step = "    SwSh_TunePcTransitions();\n    if (++sStorage->partyMenuMoveTimer == SWSH_PARTY_SLIDE_STEPS)\n"
    if old_show_party_step in content and "SwSh_TunePcTransitions();" not in content:
        content = content.replace(old_show_party_step, new_show_party_step, 1)
        changes.append("Integrado SwSh_TunePcTransitions() e SWSH_PARTY_SLIDE_STEPS no ShowPartyMenu().")

    return content, changes


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica Fatia 3 do PC Sword/Shield.")
    parser.add_argument("--target", required=True, help="Caminho para o arquivo .c do sistema de armazenamento")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar alteracoes no disco")
    parser.add_argument("--force", action="store_true", help="Reaplica o bloco [GEN_SWSH_PC_SLICE_3] se ja existir")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.is_file():
        print(f"Erro: arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")
    updated, changes = apply_slice_3(original, force=args.force)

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