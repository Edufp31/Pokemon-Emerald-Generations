#!/usr/bin/env python3
"""
Aplica a Fatia 1 (Visual das Caixas estilo Sword/Shield) em src/pokemon_storage_system.c.
Uso:
  python3 apply_pc_swsh_slice1.py --dry-run
  python3 apply_pc_swsh_slice1.py
CORRIGIDO bug5-PC 2026-12-08 (v1.5): a cor 2 da paleta do tema estava escura
(RGB 7,10,17), mas a cor 2 e a cor do TEXTO do painel WIN_DISPLAY_INFO
(paleta BG 3; padrao do text printer: fg 2, bg 1, sombra 3) — o texto do
painel ficava invisivel sobre o fundo escuro. Cor 2 agora e quase branca
(RGB 27,29,31). Os tiles do fundo rolante (BG3) so usam as cores 8, 9 e 10
da paleta 3, entao o fundo rolante nao muda.
"""

import argparse
from pathlib import Path
import sys

MARKER = "GEN_SWSH_PC_SLICE_1"

THEME_CODE = """
// [GEN_SWSH_PC_SLICE_1] Tema visual das caixas no estilo Sword/Shield (GBA 15-bit RGB)
static const u16 sSwShScrollingBgPal[16] =
{
    RGB(3, 4, 8),    RGB(5, 7, 13),   RGB(27, 29, 31), RGB(9, 13, 21),
    RGB(11, 16, 25), RGB(4, 6, 11),   RGB(6, 9, 15),   RGB(8, 12, 19),
    RGB(13, 18, 28), RGB(2, 3, 6),    RGB(15, 21, 30), RGB(10, 14, 23),
    RGB(5, 8, 14),   RGB(7, 11, 18),  RGB(12, 17, 26), RGB(18, 24, 31)
};
// CORRECAO bug5-PC 2026-12-08: a cor 2 era RGB(7, 10, 17) (azul-marinho
// escuro). A paleta BG 3 e compartilhada pelo fundo rolante (BG3) e pelo
// painel WIN_DISPLAY_INFO (paletteNum 3); o text printer usa fg = cor 2,
// bg = cor 1, sombra = cor 3 (gflib/text.c). Com fg escuro sobre fill
// escuro, o texto do painel (nome/especie/nivel/item) ficava invisivel.
// Cor 2 agora e quase branca (RGB 27,29,31). Os tiles do fundo rolante
// (graphics/pokemon_storage/scrolling_bg.png) so usam as cores 8, 9 e 10,
// entao o fundo rolante nao muda nada com esta correcao.

static void ApplySwShBoxVisualTheme(void)
{
    // Aplica paleta escura moderna estilo Sword/Shield no fundo rolante (BG3)
    if (sStorage->boxOption != OPTION_MOVE_ITEMS)
        LoadPalette(sSwShScrollingBgPal, BG_PLTT_ID(3), sizeof(sSwShScrollingBgPal));

    // CORRECAO cacada-bugs 2026-12-08: a versao anterior carregava tambem
    // sSwShInterfaceAccentPal em BG_PLTT_ID(0) + 1 (paleta 1), mas
    // InitSupplementalTilemaps (Task_InitPokeStorage, caso 7, logo depois do
    // caso 6 que chama InitPalettesAndSprites) carrega
    // gStorageSystemPartyMenu_Pal em BG_PLTT_ID(1) com PLTT_SIZE_4BPP
    // (a paleta inteira), sobrescrevendo os 4 cores do acento antes de
    // qualquer frame visivel: o acento era um no-op. Array removido junto
    // (sem uso, quebraria a compilacao com -Werror).
}
// [/GEN_SWSH_PC_SLICE_1]
"""

TARGET_ANCHOR = "static void InitPalettesAndSprites(void)"
CALL_ANCHOR = "    CreateDisplayMonSprite();"
CALL_INSERT = "    ApplySwShBoxVisualTheme();\n    CreateDisplayMonSprite();"


def apply_patch(file_path: Path, dry_run: bool) -> int:
    if not file_path.exists():
        print(f"[ERRO] Arquivo nao encontrado: {file_path}", file=sys.stderr)
        return 1

    content = file_path.read_text(encoding="utf-8")

    if MARKER in content:
        print(f"[OK] {file_path} ja possui {MARKER}. Nenhuma alteracao aplicada.")
        return 0

    if TARGET_ANCHOR not in content or CALL_ANCHOR not in content:
        print(f"[ERRO] Ancoras nao encontradas em {file_path}.", file=sys.stderr)
        return 1

    # 1. Insere a definicao do tema logo antes de InitPalettesAndSprites
    new_content = content.replace(
        TARGET_ANCHOR,
        THEME_CODE.lstrip("\n") + "\n" + TARGET_ANCHOR,
        1,
    )

    # 2. Insere a chamada ApplySwShBoxVisualTheme() dentro de InitPalettesAndSprites
    new_content = new_content.replace(
        CALL_ANCHOR,
        CALL_INSERT,
        1,
    )

    if dry_run:
        print(f"[DRY-RUN] Alteracoes seriam aplicadas em: {file_path}")
        print("  + Adicionada paleta sSwShScrollingBgPal (tema escuro SwSh)")
        print("  + Adicionada funcao ApplySwShBoxVisualTheme()")
        print("  + Chamada ApplySwShBoxVisualTheme() inserida em InitPalettesAndSprites()")
        return 0

    file_path.write_text(new_content, encoding="utf-8")
    print(f"[SUCESSO] Fatia 1 aplicada em: {file_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Aplica Fatia 1 do PC estilo Sword/Shield (Pokemon Emerald: Generations)"
    )
    parser.add_argument(
        "--target",
        default="src/pokemon_storage_system.c",
        help="Caminho para pokemon_storage_system.c (padrao: src/pokemon_storage_system.c)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes sem modificar arquivos no disco",
    )
    args = parser.parse_args()
    return apply_patch(Path(args.target), args.dry_run)


if __name__ == "__main__":
    sys.exit(main())