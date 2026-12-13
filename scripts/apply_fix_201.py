#!/usr/bin/env python3
"""Fix 2.0.1 -- Generations (teste do Eduardo, 2026-12-13 20:21).

1. DEX nao abria no perfil Adm: a liberacao da 1.9.1 soltava as flags
   DEX/POKENAV, mas HandleStartMenuInput barra a Dex quando
   GetNationalPokedexCount(FLAG_GET_SEEN) == 0, e o Adm nasce sem
   nenhum registro (os 411 mons do PC nao registram na Dex) e sem
   FLAG_SYS_POKEMON_GET (item PKMN sumia da grade). Conserto: Adm
   nasce com PKMN liberado + 386 vistos/capturados registrados; save
   Adm existente se auto-repara ao montar o menu Start.
2. CONQUISTAS sem icone: icone trofeu 32x32 novo (PNG embutido),
   desenhado na paleta do icone HISTORIA (compartilha o slot OBJ,
   nenhum slot novo de paleta), indice 9 da grade.
3. Maleta: categoria ("TARTARUGA POKEMON") era centrada num slot de
   52 px em x~183 e estourava a janela de 240 px -- cortava na borda
   e o transbordo do printer embaralhava o texto da esquerda ao
   navegar. Agora a categoria vai alinhada a direita na linha de
   cima (termina em 236 px), sem transbordo.

Padrao da cadeia: ancoras exatas com contagem, tudo em memoria antes
de escrever, marcador EDU_FIX_201_V1, 2a execucao SKIPPED, estado
parcial = ERRO sem escrever. --check / --dry-run nao escrevem.
"""
import argparse, base64, os, sys

MARKER = "EDU_FIX_201_V1"
ICON_PATH = "graphics/start_menu_swsh/icon_achievements_32x32.png"
ICON_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAACAAAAAgBAMAAACBVGfHAAAAMFBMVEUAAAAwGBiyIiLcPDzweG769ODu4sTSxKBaWm7cqii0ghT///8AAAAAAAAAAAAAAAANqgrNAAAAAXRSTlMAQObYZgAAAJVJREFUeJylkTEOwzAIRc0N7JFsPUPP4iEH8+B0aVbfoLer+UFAqlaqlL/x9D8GnNIfKi7U1F0Z4PEysCPhYJMMDXawTAs9GUVbJ8hfwQBoddVIKoy6TrIVvBtAtsma1McYaqm1O6BPIJbQQiwMsBs4NraAhjwgWnofERDr7iFxylA8KToMyJ6xM9vod9XtJzh/1HW9AZPlbRPg4maOAAAAAElFTkSuQmCC"
)

PATCHES = []  # (arquivo, ancora, substituicao, contagem)

# --- 1a. Save Adm existente: auto-reparo ao montar o menu ---
PATCHES.append((
    "src/start_menu.c",
    """static void BuildNormalStartMenu(void)
{
""",
    """static void BuildNormalStartMenu(void)
{
    // EDU_FIX_201_V1: save Adm existente se auto-repara ao abrir o
    // menu -- PKMN liberado e Dex registrada (386 vistos/capturados,
    // os mons do PC do Adm). Sem registro, o A na DEX era barrado
    // pelo GetNationalPokedexCount(FLAG_GET_SEEN) == 0.
    if (FlagGet(FLAG_ADM_PROFILE_TEST))
    {
        FlagSet(FLAG_SYS_POKEMON_GET);
        if (GetNationalPokedexCount(FLAG_GET_SEEN) == 0)
        {
            u16 dexNum;
            for (dexNum = 1; dexNum <= NATIONAL_DEX_COUNT; dexNum++)
            {
                GetSetPokedexFlag(dexNum, FLAG_SET_SEEN);
                GetSetPokedexFlag(dexNum, FLAG_SET_CAUGHT);
            }
        }
    }
""",
    1,
))

# --- 1b. Adm novo: nasce liberado e registrado ---
PATCHES.append((
    "src/new_game.c",
    """    FlagSet(FLAG_SYS_POKEDEX_GET);
    FlagSet(FLAG_SYS_POKENAV_GET);
""",
    """    FlagSet(FLAG_SYS_POKEDEX_GET);
    FlagSet(FLAG_SYS_POKENAV_GET);
    // EDU_FIX_201_V1: PKMN liberado e Dex registrada desde o
    // nascimento (sem registro o A na DEX nao abre; ver start_menu.c).
    FlagSet(FLAG_SYS_POKEMON_GET);
    {
        u16 dexNum;
        for (dexNum = 1; dexNum <= NATIONAL_DEX_COUNT; dexNum++)
        {
            GetSetPokedexFlag(dexNum, FLAG_SET_SEEN);
            GetSetPokedexFlag(dexNum, FLAG_SET_CAUGHT);
        }
    }
""",
    1,
))

# --- 2. Icone trofeu das Conquistas (indice 9, paleta da Historia) ---
PATCHES.append((
    "src/start_menu.c",
    'static const u8 sStartMenuIconStory_Gfx[] = INCBIN_U8("graphics/start_menu_swsh/icon_story_32x32.4bpp");',
    'static const u8 sStartMenuIconStory_Gfx[] = INCBIN_U8("graphics/start_menu_swsh/icon_story_32x32.4bpp");\n'
    '// EDU_FIX_201_V1: trofeu das Conquistas, desenhado na paleta do\n'
    '// icone HISTORIA (dourado/branco/contorno ja estao nela):\n'
    '// compartilha o slot OBJ, nenhum slot novo de paleta.\n'
    'static const u8 sStartMenuIconAchievements_Gfx[] = INCBIN_U8("graphics/start_menu_swsh/icon_achievements_32x32.4bpp");',
    1,
))
PATCHES.append((
    "src/start_menu.c",
    "#define START_MENU_GRID_ICON_COUNT 9",
    "#define START_MENU_GRID_ICON_COUNT 10 // EDU_FIX_201_V1: + trofeu Conquistas",
    1,
))
PATCHES.append((
    "src/start_menu.c",
    "    { sStartMenuIconStory_Gfx, START_MENU_GRID_ICON_GFX_SIZE, START_MENU_GRID_ICON_TAG_BASE + 8 },\n};",
    "    { sStartMenuIconStory_Gfx, START_MENU_GRID_ICON_GFX_SIZE, START_MENU_GRID_ICON_TAG_BASE + 8 },\n"
    "    { sStartMenuIconAchievements_Gfx, START_MENU_GRID_ICON_GFX_SIZE, START_MENU_GRID_ICON_TAG_BASE + 9 }, // EDU_FIX_201_V1\n};",
    1,
))
PATCHES.append((
    "src/start_menu.c",
    "    { sStartMenuIconStory_Pal, START_MENU_GRID_ICON_TAG_BASE + 8 },\n};",
    "    { sStartMenuIconStory_Pal, START_MENU_GRID_ICON_TAG_BASE + 8 },\n"
    "    { sStartMenuIconStory_Pal, START_MENU_GRID_ICON_TAG_BASE + 8 }, // EDU_FIX_201_V1: mesma paleta/tag da Historia\n};",
    1,
))
PATCHES.append((
    "src/start_menu.c",
    "    { START_MENU_GRID_ICON_TAG_BASE + 8, START_MENU_GRID_ICON_TAG_BASE + 8, &sOamData_StartMenuGridIcon, sSpriteAnimTable_StartMenuGridIcon, NULL, gDummySpriteAffineAnimTable, SpriteCallbackDummy },\n};",
    "    { START_MENU_GRID_ICON_TAG_BASE + 8, START_MENU_GRID_ICON_TAG_BASE + 8, &sOamData_StartMenuGridIcon, sSpriteAnimTable_StartMenuGridIcon, NULL, gDummySpriteAffineAnimTable, SpriteCallbackDummy },\n"
    "    { START_MENU_GRID_ICON_TAG_BASE + 9, START_MENU_GRID_ICON_TAG_BASE + 8, &sOamData_StartMenuGridIcon, sSpriteAnimTable_StartMenuGridIcon, NULL, gDummySpriteAffineAnimTable, SpriteCallbackDummy }, // EDU_FIX_201_V1\n};",
    1,
))
PATCHES.append((
    "src/start_menu.c",
    "    0xFF, // MENU_ACTION_ACHIEVEMENTS",
    "    9,    // MENU_ACTION_ACHIEVEMENTS (EDU_FIX_201_V1: trofeu)",
    1,
))

# --- 3. Maleta: categoria alinhada a direita na linha de cima ---
PATCHES.append((
    "src/ui_birch_case.c",
    "    CopyMonCategoryText(dexNum, speciesCategoryText);\n"
    "    AddTextPrinterParameterized4(WINDOW_BOTTOM_BAR, FONT_NARROW, x + 178 + GetStringCenterAlignXOffset(FONT_NARROW, speciesCategoryText, 52), y, 0, 0, sMenuWindowFontColors[FONT_WHITE], 0xFF, speciesCategoryText);",
    "    CopyMonCategoryText(dexNum, speciesCategoryText);\n"
    "    // EDU_FIX_201_V1: categoria alinhada a direita na linha de cima\n"
    "    // (termina em 236 px da janela de 240). Antes era centrada num\n"
    "    // slot de 52 px em x~183: \"TARTARUGA POKEMON\" estourava a\n"
    "    // janela, cortava na borda e o transbordo embaralhava o texto\n"
    "    // da esquerda ao navegar entre os iniciais.\n"
    "    AddTextPrinterParameterized4(WINDOW_BOTTOM_BAR, FONT_NARROW, 236 - GetStringWidth(FONT_NARROW, speciesCategoryText, 0), 1 + 2, 0, 0, sMenuWindowFontColors[FONT_WHITE], 0xFF, speciesCategoryText);",
    1,
))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    files = sorted({p[0] for p in PATCHES})
    contents = {}
    for f in files:
        path = os.path.join(repo, f)
        if not os.path.isfile(path):
            print("ERRO: arquivo nao encontrado: %s" % f)
            return 1
        with open(path, "r", encoding="utf-8", errors="strict") as fh:
            contents[f] = fh.read()

    icon_full = os.path.join(repo, ICON_PATH)
    icon_bytes = base64.b64decode(ICON_PNG_B64)
    icon_ok = os.path.isfile(icon_full) and open(icon_full, "rb").read() == icon_bytes
    marked = [f for f in files if MARKER in contents[f]]
    if len(marked) == len(files) and icon_ok:
        print("SKIPPED: fix 2.0.1 ja aplicado (%d arquivos + icone)" % len(files))
        return 0
    if marked or icon_ok:
        print("ERRO: estado parcial (marcador em %s, icone %s)" % (marked, icon_ok))
        return 1

    new_contents = dict(contents)
    for f, old, new, expected in PATCHES:
        count = new_contents[f].count(old)
        if count != expected:
            print("ERRO: ancora em %s: esperado %d, achei %d\n---\n%s" % (f, expected, count, old[:200]))
            return 1
        new_contents[f] = new_contents[f].replace(old, new)

    if args.check or args.dry_run:
        print("OK (check): %d patches em %d arquivos + icone, nada escrito" % (len(PATCHES), len(files)))
        return 0

    for f in files:
        with open(os.path.join(repo, f), "w", encoding="utf-8") as fh:
            fh.write(new_contents[f])
    with open(icon_full, "wb") as fh:
        fh.write(icon_bytes)
    print("APLICADO: fix 2.0.1 (%d arquivos + icone trofeu)" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
