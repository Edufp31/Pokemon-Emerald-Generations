#!/usr/bin/env python3
r"""Bug 4 (1.7.3): quadradinho preto apos escolher o genero.

Why: depois de selecionar menino ou menina, na tela "CERTO. QUAL E O
SEU NOME?" ficava um retangulo preto vazio (borda escura grossa,
interior branco) do lado esquerdo (ev-07). E a janela do menu de
genero que sobrou: `Task_NewGameBirchSpeech_ChooseGender` chama
`NewGameBirchSpeech_ClearGenderWindow(1, 1)`, cuja funcao de tilemap
preenchia o retangulo da janela (borda de 1 tile + interior) com o
tile 0 na paleta 2:

    FillBgTilemapBufferRect(bg, 0, x + 255, y + 255, width + 2, height + 2, 2);

O tile 0 tem todos os pixels no indice 0 e a cor 0 da paleta 2
(paleta da moldura da janela, recolorida para azul-cinza no Birch)
e escura -- ou seja, o "apagar" pintava o anel da borda de preto.
O interior ficava branco porque `ClearWindowTilemap` (chamada logo
depois, na mesma `ClearGenderWindow`) preenche so o interior com o
tile transparente na paleta da janela (tile 0 / pal 15). Artefato
latente do vanilla: no vanilla o menu de Nuzlocke cobria a moldura;
o Generations removeu o seletor de Nuzlocke do caminho do genero
(`ChooseGender` vai direto para `WhatsYourName`) e a expos.

What it does (2 edits, 1 file)
------------------------------
``src/main_menu.c`` -- nas duas funcoes gemeas de tilemap
(`NewGameBirchSpeech_ClearGenderWindowTilemap` e
`NewGameBirchSpeech_ClearNuzlockeWindowTilemap`, corpo identico),
o preenchimento passa a usar o tile transparente (tile 0) na
paleta da propria janela, em vez de tile 0 na paleta 2:

    FillBgTilemapBufferRect(bg, 0, x + 255, y + 255, width + 2, height + 2, paletteNum);

O 6o parametro das funcoes (que o vanilla chama de `unused`) e a
paleta da janela: `CallWindowFunction` passa `window.paletteNum`
(15 nas duas janelas). E exatamente o preenchimento que
`ClearWindowTilemap` ja faz no interior da janela -- o anel da
borda vira o mesmo branco do interior, e o retangulo inteiro some
sobre o fundo branco do Birch. A funcao do Nuzlocke e corrigida
junto (mesmo defeito latente); o fluxo dela esta inalcançavel no
Generations hoje, mas a funcao continua no codigo.

Por que NAO o tile 5 / pal 0 do diagnostico: o tile branco do
fundo do Birch (tile 5, pal 0, `graphics/birch_speech/map.bin`)
vive no BG1 (tileset `shadow.4bpp` no charbase 0). O fill, porem,
escreve no tilemap do BG0 (camada das janelas, charbase 3), onde
o tile 5 e um tile da caixa de dialogo -- a janela 0 tem
baseBlock 1, entao o tile 5 do BG0 e o 5o tile do texto da
pergunta do genero ("VOCE E UM MENINO OU UMA MENINA?").
Preencher com tile 5 / pal 0 pintaria o retangulo com um fragmento
de glifo do dialogo (ou de azul-palido/preto, conforme o tile) --
lixo dependente do texto. Alem disso, a preocupacao do diagnostico
com a plataforma nao se aplica no instante do clear: o BG1HOFS
ja esta em -60 (a plataforma deslizou para a direita antes do
jogador aparecer; `SlidePlatformAway2` so roda depois do Sim/Nao
do nome), entao a area atras do retangulo inteiro e o branco
uniforme do fundo do Birch -- o que o ev-07 confirma (fundo
branco, sem plataforma visivel). Detalhe: o branco da pal 15
(255,255,255) difere do branco do fundo (250,252,254) em 1 passo
de vermelho em 5 bits -- imperceptivel, e e o mesmo branco que o
interior do retangulo ja mostra hoje.

Preconditions (checked, fail loudly otherwise)
---------------------------------------------
  * As duas funcoes com o corpo vanilla exato (tile 0 / pal 2),
    cada uma exatamente uma vez.
  * `gflib/window.c` fixa `gTransparentTileNumber = 0` (o tile 0
    e o tile transparente do motor) e `CallWindowFunction` passa
    `window.paletteNum` como 6o argumento (o `unused` das funcoes).
  * `LoadMessageBoxGfx(0, 0xFC, BG_PLTT_ID(15))` presente (a pal 15
    e a paleta da caixa de texto no fluxo do Birch).
  * A ancora precisa ocorrer exatamente uma vez por funcao.
  * Todas as substituicoes sao calculadas em memoria primeiro;
    nada e escrito ate todas conferirem.

Usage: apply_fix_bug4_genero_173.py [--dry-run] --repo <repo>
  --dry-run: verify anchors only, write nothing.
  Second run: prints SKIP and exits 0 without changing anything.
  Workflow position: nenhum -- e um fix isolado em `src/main_menu.c`,
  sem ordem de cadeia com os outros fixes da 1.7.3 (Bug 2, PC,
  estrela, Mega, Adm). Pode ser aplicado sobre a arvore da 1.7.2
  ou sobre a arvore acumulada da 1.7.3.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "EDU_FIX_BUG4_GENERO_173"

TARGET = "src/main_menu.c"
WINDOW_C = "gflib/window.c"

OLD_FILL = (
    "    FillBgTilemapBufferRect(bg, 0, x + 255, y + 255, width + 2, height + 2, 2);\n"
)
NEW_FILL = (
    "    FillBgTilemapBufferRect(bg, 0, x + 255, y + 255, width + 2, height + 2, paletteNum);\n"
)

# The vanilla body of each twin function, exactly as in the pin
# (ff218fc) -- only the function name differs.
OLD_GENDER = (
    "static void NewGameBirchSpeech_ClearGenderWindowTilemap(u8 bg, u8 x, u8 y, u8 width, u8 height, u8 unused)\n"
    "{\n"
    + OLD_FILL
    + "}\n"
)

OLD_NUZLOCKE = (
    "static void NewGameBirchSpeech_ClearNuzlockeWindowTilemap(u8 bg, u8 x, u8 y, u8 width, u8 height, u8 unused)\n"
    "{\n"
    + OLD_FILL
    + "}\n"
)

# Shared rationale comment (kept identical in both functions).
COMMENT = (
    "    // [EDU_FIX_BUG4_GENERO_173] Apaga a janela com o tile transparente\n"
    "    // (tile 0, todos os pixels no indice 0) na paleta da propria janela,\n"
    "    // em vez de tile 0 na paleta 2 (paleta da moldura, cuja cor 0 e escura):\n"
    "    // o preenchimento antigo pintava de preto o anel da borda da janela, que\n"
    "    // ficava visivel como um retangulo preto na tela \"CERTO. QUAL E O SEU\n"
    "    // NOME?\". E o mesmo preenchimento que ClearWindowTilemap ja faz no\n"
    "    // interior da janela (tile 0 / pal 15 = branco, cf. ev-07). O 6o\n"
    "    // parametro e a paleta da janela: CallWindowFunction passa\n"
    "    // window.paletteNum (15 nas duas janelas). Nao usar o tile 5 do fundo\n"
    "    // aqui: no BG0 (charbase 3, camada das janelas) o tile 5 e um tile da\n"
    "    // caixa de dialogo, nao o tile branco do fundo do Birch (esse vive no\n"
    "    // BG1, charbase 0, fora do alcance deste fill).\n"
)

NEW_GENDER = (
    "static void NewGameBirchSpeech_ClearGenderWindowTilemap(u8 bg, u8 x, u8 y, u8 width, u8 height, u8 paletteNum)\n"
    "{\n"
    + COMMENT
    + NEW_FILL
    + "}\n"
)

NEW_NUZLOCKE = (
    "static void NewGameBirchSpeech_ClearNuzlockeWindowTilemap(u8 bg, u8 x, u8 y, u8 width, u8 height, u8 paletteNum)\n"
    "{\n"
    + COMMENT
    + NEW_FILL
    + "}\n"
)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str) -> None:
    (root / relative).write_text(content, encoding="utf-8", newline="\n")


def patch(root: Path, dry_run: bool) -> str:
    content = read_text(root, TARGET)
    window_c = read_text(root, WINDOW_C)

    # --- engine preconditions (the fix leans on these) ------------------
    if "    gTransparentTileNumber = 0;\n" not in window_c:
        raise SystemExit(
            "Engine precondition failed: gflib/window.c does not set "
            "gTransparentTileNumber = 0 -- tile 0 is not the engine's "
            "transparent tile in this tree")
    if "func(window.bg, window.tilemapLeft, window.tilemapTop, window.width, window.height, window.paletteNum);" not in window_c:
        raise SystemExit(
            "Engine precondition failed: CallWindowFunction in "
            "gflib/window.c does not pass window.paletteNum as the "
            "6th argument -- the paletteNum parameter would not hold "
            "the window's palette")
    if "LoadMessageBoxGfx(0, 0xFC, BG_PLTT_ID(15));" not in content:
        raise SystemExit(
            "Precondition failed: LoadMessageBoxGfx(0, 0xFC, "
            "BG_PLTT_ID(15)) not found in "
            f"{TARGET} -- palette 15 is not the Birch textbox palette "
            "in this tree")
    print("[OK] Engine preconditions hold (transparent tile = 0, "
          "CallWindowFunction passes paletteNum, pal 15 = textbox)")

    # --- already applied / partial state --------------------------------
    if MARKER in content:
        if content.count(NEW_GENDER) == 1 and content.count(NEW_NUZLOCKE) == 1:
            print("SKIP: Bug 4 gender-window fix already applied "
                  "(EDU_FIX_BUG4_GENERO_173 present in both tilemap "
                  "functions)")
            return "SKIPPED"
        raise SystemExit(
            "Partial/corrupt state: marker "
            f"{MARKER} present but the two new function bodies are not "
            "both present exactly once -- restore the tree and "
            "re-apply from a clean state")

    # --- anchors: exactly once each --------------------------------------
    found_gender = content.count(OLD_GENDER)
    found_nuzlocke = content.count(OLD_NUZLOCKE)
    if found_gender != 1 or found_nuzlocke != 1:
        raise SystemExit(
            "Patch safety check failed: expected the vanilla "
            "ClearGenderWindowTilemap body exactly once "
            f"(found {found_gender}) and the vanilla "
            "ClearNuzlockeWindowTilemap body exactly once "
            f"(found {found_nuzlocke}) -- the tree is not in the "
            "expected state")
    print("[OK] Both vanilla tilemap bodies found exactly once")

    patched = content.replace(OLD_GENDER, NEW_GENDER, 1)
    patched = patched.replace(OLD_NUZLOCKE, NEW_NUZLOCKE, 1)

    # --- post-conditions --------------------------------------------------
    if patched.count(NEW_GENDER) != 1 or patched.count(NEW_NUZLOCKE) != 1:
        raise SystemExit(
            "Post-condition failed: new function bodies must occur "
            "exactly once each")
    if OLD_GENDER in patched or OLD_NUZLOCKE in patched:
        raise SystemExit(
            "Post-condition failed: vanilla tile 0 / palette 2 fill "
            "still present in a tilemap function")
    if patched.count(MARKER) != 2:
        raise SystemExit(
            "Post-condition failed: fix marker "
            f"{MARKER} must occur exactly twice, found "
            f"{patched.count(MARKER)}")
    if patched.count(NEW_FILL) != 2:
        raise SystemExit(
            "Post-condition failed: new fill (tile 0 / paletteNum) "
            f"must occur exactly twice, found {patched.count(NEW_FILL)}")
    print("[OK] Both functions now fill tile 0 with the window palette")

    if dry_run:
        print("DRY-RUN OK: 2/2 anchors match exactly once; "
              "nothing was written")
        return "DRY-RUN OK"

    write_text(root, TARGET, patched)
    print("Applied Bug 4 gender-window fix (1.7.3): 1 file, 2 functions "
          "(tile 0 / palette 2 -> tile 0 / paletteNum)")
    return "APPLIED"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fix Bug 4 (1.7.3): the gender window's leftover "
                    "black frame after choosing a gender.")
    parser.add_argument("--repo", default=".",
                        help="path to the tree (default: .)")
    parser.add_argument("--dry-run", action="store_true",
                        help="verify anchors only, write nothing")
    args = parser.parse_args(argv)
    result = patch(Path(args.repo), args.dry_run)
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
