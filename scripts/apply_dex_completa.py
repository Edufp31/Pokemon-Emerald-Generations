#!/usr/bin/env python3
"""Recompensa por Dex completa -- Generations (aprovado 2026-12-13).

Ao abrir a Pokedex pelo menu Start com 386 capturados (owned nacional
completo, incluindo Mew/Celebi/Jirachi/Deoxys), o jogo mostra o diploma
nacional do proprio jogo (arte/fonte de src/diploma.c, texto pt-BR novo
com nome do jogador e "386 Pokemon") e entrega o AMULETO SHINY
(ITEM_SHINY_CHARM, item-chave, nao vendavel/descartavel/depositavel:
importance=1, preco 0), UMA vez so.

- Gatilho na abertura da Dex (contexto de campo seguro), nao na captura:
  cobre captura, evolucao, ovo, troca, presente, save antigo ja completo
  e o perfil Adm (nasce com 386 registrados) pelo mesmo caminho, sem
  mexer em estado de batalha/script/link. Completou -> proxima abertura
  da Dex recebe; a Dex abre normal na abertura seguinte.
- Uma vez so: u32 dexCompletaMagic + u8 dexCompletaFlags no espaco livre
  do SaveBlock1 depois da estrela shiny (0x3DC8..0x3DCC, sizeof
  0x3DC8 -> 0x3DD0; setor comporta 0x3E00, nenhum campo antigo
  deslocado, save antigo carrega igual). Magic ausente = nao reclamado.
- Se ja tiver o amuleto (Bag ou PC), nao duplica. Se o bolso de
  itens-chave estiver cheio (Adm tem 29/30 + DexNav), cai no PC
  (retiravel, nao descartavel); so marca reclamado se entregou.
  Bag e PC cheios: nao marca e tenta de novo na proxima abertura.
- Adm NAO ganha o amuleto no grant: ele prova a recompensa abrindo a
  Dex (ja nasce com 386), igual a um save completo comum.
- Efeito: o gancho que ja existia em CreateBoxMon
  (#ifdef ITEM_SHINY_CHARM + CheckBagHasItem) acende ao definir o item.
  I_SHINY_CHARM_REROLLS nao estava definido em lugar nenhum: definido
  aqui como 2 rerrolagens EXTRAS (3 chances no total, ~3x a chance,
  igual ao oficial). O gancho foi protegido: nao rerrola personalidade
  fixa (ovo/natureza/genero/letra do Unown) nem shiny forcado
  (FLAG_SHINY_CREATION), e so rerrola se ainda nao for shiny.
- Diploma revisivel: usar o AMULETO SHINY na Bag (ou registrado no
  campo) mostra o diploma de novo e volta para a Bag/campo.
- Icone: reutiliza o da MOEDA-AMULETO do proprio jogo (placeholder
  honesto, moeda dourada; arte propria pode vir depois).

Padrao da cadeia: ancoras exatas com contagem, tudo em memoria antes de
escrever, marcador EDU_DEX_COMPLETA_V1, 2a execucao SKIPPED, estado
parcial/desconhecido = ERRO sem escrever. --check / --dry-run nao escrevem.
"""
import argparse, os, sys

MARKER = "EDU_DEX_COMPLETA_V1"

PATCHES = []  # (arquivo, ancora, substituicao, contagem esperada)

# 1. Item novo (440) + rerrolagens do amuleto.
PATCHES.append((
    "include/constants/items.h",
    "#define ITEM_MINT_CAREFUL 439\n\n#define ITEMS_COUNT 440\n",
    "#define ITEM_MINT_CAREFUL 439\n"
    "\n"
    "// EDU_DEX_COMPLETA_V1: recompensa por Dex completa (386 capturados).\n"
    "#define ITEM_SHINY_CHARM 440\n"
    "// Rerrolagens EXTRAS de personalidade na criacao com o amuleto na Bag\n"
    "// (3 chances no total, ~3x a chance de shiny; ver src/pokemon.c).\n"
    "#define I_SHINY_CHARM_REROLLS 2\n"
    "\n"
    "#define ITEMS_COUNT 441\n",
    1,
))

# 2. Bit + magic no espaco livre do SaveBlock1 (depois da estrela shiny).
PATCHES.append((
    "include/global.h",
    "    /*0x3D94*/ u8 shinyDexFlags[49]; // 386 bits shiny-por-especie (numero nacional - 1)\n"
    "    // sizeof: 0x3DC8 (setor comporta 0x3E00; nenhum campo antigo deslocado)\n};",
    "    /*0x3D94*/ u8 shinyDexFlags[49]; // 386 bits shiny-por-especie (numero nacional - 1)\n"
    "    /*0x3DC8*/ u32 dexCompletaMagic; // EDU_DEX_COMPLETA_V1: 0x44455843 quando dexCompletaFlags vale\n"
    "    /*0x3DCC*/ u8 dexCompletaFlags; // bit0 = recompensa da Dex completa ja entregue\n"
    "    // sizeof: 0x3DD0 (setor comporta 0x3E00; nenhum campo antigo deslocado)\n};",
    1,
))

# 3. API do diploma/recompensa.
PATCHES.append((
    "include/diploma.h",
    "void CB2_ShowDiploma(void);\n",
    "void CB2_ShowDiploma(void);\n"
    "// EDU_DEX_COMPLETA_V1: recompensa por Dex completa (386 capturados)\n"
    "// Tenta entregar o AMULETO SHINY uma vez so; TRUE = mostrar o diploma\n"
    "// (CB2_ShowDexCompletaDiploma) em vez de abrir a Dex.\n"
    "bool8 DexCompleta_TryClaimReward(void);\n"
    "void CB2_ShowDexCompletaDiploma(void); // volta ao campo com menu aberto\n"
    "void CB2_ShowDexCompletaDiplomaFromBag(void); // volta para a Bag\n"
    "void CB2_ShowDexCompletaDiplomaFromField(void); // item registrado, volta ao campo\n",
    1,
))

# 4. diploma.c: includes novos.
PATCHES.append((
    "src/diploma.c",
    '#include "pokedex.h"\n#include "constants/rgb.h"',
    '#include "pokedex.h"\n'
    '#include "item.h" // EDU_DEX_COMPLETA_V1\n'
    '#include "item_menu.h" // EDU_DEX_COMPLETA_V1 (CB2_ReturnToBagMenuPocket)\n'
    '#include "constants/items.h" // EDU_DEX_COMPLETA_V1\n'
    '#include "constants/rgb.h"',
    1,
))

# 5. diploma.c: estado, texto e logica de entrega (uma vez so).
DIPLOMA_STATE = r'''
// EDU_DEX_COMPLETA_V1: diploma da Dex completa + entrega do AMULETO SHINY.
// O diploma do motel (Hoenn/Nacional, HasAllMons) continua igual; o modo
// Dex completa forca a arte nacional e usa o texto novo abaixo.
#define DEX_COMPLETA_MAGIC 0x44455843 // 'DEXC'
#define DEX_COMPLETA_CLAIMED (1 << 0)

EWRAM_DATA static bool8 sDiplomaDexCompleta = FALSE;
EWRAM_DATA static MainCallback sDiplomaExitCallback = NULL; // wrappers sempre definem
static void ShowDiplomaCommon(void);

// 8 linhas: a janela do diploma (topo 2, FONT_NORMAL avanca 16px/linha)
// so comporta 8 linhas acima da borda inferior; o efeito do amuleto
// esta na descricao do item.
static const u8 sText_DexCompletaDiploma[] = _(
    "Jogador: {COLOR RED}{SHADOW LIGHT_RED}{PLAYER}{COLOR DARK_GRAY}{SHADOW LIGHT_GRAY}\n"
    "\n"
    "Este diploma certifica\n"
    "que você capturou os\n"
    "386 Pokémon e completou\n"
    "a Pokédex Nacional.\n"
    "\n"
    "Prêmio: {COLOR RED}{SHADOW LIGHT_RED}AMULETO SHINY{COLOR DARK_GRAY}{SHADOW LIGHT_GRAY}!");

// TRUE se a recompensa foi entregue agora (quem chama mostra o diploma
// em vez de abrir a Dex). Save antigo ja completo e perfil Adm (386
// registrados) caem aqui na proxima abertura da Dex, uma vez so.
bool8 DexCompleta_TryClaimReward(void)
{
    if (gSaveBlock1Ptr->dexCompletaMagic != DEX_COMPLETA_MAGIC)
    {
        gSaveBlock1Ptr->dexCompletaMagic = DEX_COMPLETA_MAGIC;
        gSaveBlock1Ptr->dexCompletaFlags = 0;
    }
    if (gSaveBlock1Ptr->dexCompletaFlags & DEX_COMPLETA_CLAIMED)
        return FALSE;
    if (GetNationalPokedexCount(FLAG_GET_CAUGHT) < NATIONAL_DEX_COUNT)
        return FALSE;
    if (!CheckBagHasItem(ITEM_SHINY_CHARM, 1) && !CheckPCHasItem(ITEM_SHINY_CHARM, 1))
    {
        // Bolso de itens-chave cheio (ex.: Adm 29/30 + DexNav) cai no PC:
        // retiravel e nao descartavel (importance). So marca se entregou;
        // Bag e PC cheios = tenta de novo na proxima abertura da Dex.
        if (!AddBagItem(ITEM_SHINY_CHARM, 1) && !AddPCItem(ITEM_SHINY_CHARM, 1))
            return FALSE;
    }
    gSaveBlock1Ptr->dexCompletaFlags |= DEX_COMPLETA_CLAIMED;
    return TRUE;
}
'''
PATCHES.append((
    "src/diploma.c",
    "EWRAM_DATA static u8 *sDiplomaTilemapPtr = NULL;\n",
    "EWRAM_DATA static u8 *sDiplomaTilemapPtr = NULL;\n" + DIPLOMA_STATE,
    1,
))

# 6. diploma.c: CB2_ShowDiploma vira wrapper; corpo comum + variantes.
PATCHES.append((
    "src/diploma.c",
    "void CB2_ShowDiploma(void)\n{",
    "// EDU_DEX_COMPLETA_V1: wrappers escolhem texto e tela de volta;\n"
    "// o corpo da tela (arte/fonte/fade) e um so, o do jogo.\n"
    "void CB2_ShowDiploma(void)\n"
    "{\n"
    "    sDiplomaDexCompleta = FALSE;\n"
    "    sDiplomaExitCallback = CB2_ReturnToFieldFadeFromBlack;\n"
    "    ShowDiplomaCommon();\n"
    "}\n"
    "\n"
    "void CB2_ShowDexCompletaDiploma(void)\n"
    "{\n"
    "    sDiplomaDexCompleta = TRUE;\n"
    "    sDiplomaExitCallback = CB2_ReturnToFieldWithOpenMenu;\n"
    "    ShowDiplomaCommon();\n"
    "}\n"
    "\n"
    "void CB2_ShowDexCompletaDiplomaFromBag(void)\n"
    "{\n"
    "    sDiplomaDexCompleta = TRUE;\n"
    "    sDiplomaExitCallback = CB2_ReturnToBagMenuPocket;\n"
    "    ShowDiplomaCommon();\n"
    "}\n"
    "\n"
    "void CB2_ShowDexCompletaDiplomaFromField(void)\n"
    "{\n"
    "    sDiplomaDexCompleta = TRUE;\n"
    "    sDiplomaExitCallback = CB2_ReturnToFieldFadeFromBlack;\n"
    "    ShowDiplomaCommon();\n"
    "}\n"
    "\n"
    "static void ShowDiplomaCommon(void)\n{",
    1,
))

# 7. diploma.c: saida configuravel.
PATCHES.append((
    "src/diploma.c",
    "        SetMainCallback2(CB2_ReturnToFieldFadeFromBlack);",
    "        SetMainCallback2(sDiplomaExitCallback); // EDU_DEX_COMPLETA_V1",
    1,
))

# 8. diploma.c: texto do modo Dex completa (arte nacional forcada).
PATCHES.append((
    "src/diploma.c",
    """static void DisplayDiplomaText(void)
{
    if (HasAllMons())
    {
        SetGpuReg(REG_OFFSET_BG1HOFS, DISPLAY_WIDTH + 16);
        StringCopy(gStringVar1, gText_DexNational);
    }
    else
    {
        SetGpuReg(REG_OFFSET_BG1HOFS, 0);
        StringCopy(gStringVar1, gText_DexHoenn);
    }
    StringExpandPlaceholders(gStringVar4, gText_PokedexDiploma);""",
    """static void DisplayDiplomaText(void)
{
    if (sDiplomaDexCompleta) // EDU_DEX_COMPLETA_V1
    {
        SetGpuReg(REG_OFFSET_BG1HOFS, DISPLAY_WIDTH + 16);
        StringExpandPlaceholders(gStringVar4, sText_DexCompletaDiploma);
    }
    else
    {
        if (HasAllMons())
        {
            SetGpuReg(REG_OFFSET_BG1HOFS, DISPLAY_WIDTH + 16);
            StringCopy(gStringVar1, gText_DexNational);
        }
        else
        {
            SetGpuReg(REG_OFFSET_BG1HOFS, 0);
            StringCopy(gStringVar1, gText_DexHoenn);
        }
        StringExpandPlaceholders(gStringVar4, gText_PokedexDiploma);
    }""",
    1,
))

# 9. Gatilho: abrir a Dex pelo menu Start.
PATCHES.append((
    "src/start_menu.c",
    '#include "bg.h"\n',
    '#include "bg.h"\n#include "diploma.h" // EDU_DEX_COMPLETA_V1\n',
    1,
))
PATCHES.append((
    "src/start_menu.c",
    """static bool8 StartMenuPokedexCallback(void)
{
    if (!gPaletteFade.active)
    {
        IncrementGameStat(GAME_STAT_CHECKED_POKEDEX);
        PlayRainStoppingSoundEffect();
        RemoveExtraStartMenuWindows();
        CleanupOverworldWindowsAndTilemaps();
        SetMainCallback2(CB2_OpenPokedex);""",
    """static bool8 StartMenuPokedexCallback(void)
{
    if (!gPaletteFade.active)
    {
        IncrementGameStat(GAME_STAT_CHECKED_POKEDEX);
        PlayRainStoppingSoundEffect();
        RemoveExtraStartMenuWindows();
        CleanupOverworldWindowsAndTilemaps();
        // EDU_DEX_COMPLETA_V1: 386 capturados e recompensa nao entregue
        // = diploma + AMULETO SHINY no lugar da Dex (uma vez so; na
        // proxima abertura a Dex abre normal). Gatilho aqui, e nao na
        // captura, cobre evolucao/ovo/troca/save antigo/Adm sem mexer
        // em estado de batalha ou script.
        if (DexCompleta_TryClaimReward())
            SetMainCallback2(CB2_ShowDexCompletaDiploma);
        else
            SetMainCallback2(CB2_OpenPokedex);""",
    1,
))

# 10. Descricao do item (caixa mista, 3 linhas, 93/94/94 px do teto 109).
PATCHES.append((
    "src/data/text/item_descriptions.h",
    'static const u8 sMintCarefulDesc[] = _("Vira Cuidadosa:\\n+Def Esp., -Atq Esp.");\n',
    'static const u8 sMintCarefulDesc[] = _("Vira Cuidadosa:\\n+Def Esp., -Atq Esp.");\n'
    "// EDU_DEX_COMPLETA_V1\n"
    'static const u8 sShinyCharmDesc[] = _(\n'
    '    "Prêmio da Pokédex\\n"\n'
    '    "completa. Aumenta\\n"\n'
    '    "a chance de shiny.");\n',
    1,
))

# 11. Definicao do item (item-chave, importance: nao vende/descarta/deposita).
PATCHES.append((
    "src/data/items.h",
    """    [ITEM_MINT_CAREFUL] =
    {
        .name = _("MENTA CUIDAD."),
        .itemId = ITEM_MINT_CAREFUL,
        .price = 10000,
        .description = sMintCarefulDesc,
        .pocket = POCKET_ITEMS,
        .type = ITEM_USE_PARTY_MENU,
        .fieldUseFunc = ItemUseOutOfBattle_NatureMint,
    },
};""",
    """    [ITEM_MINT_CAREFUL] =
    {
        .name = _("MENTA CUIDAD."),
        .itemId = ITEM_MINT_CAREFUL,
        .price = 10000,
        .description = sMintCarefulDesc,
        .pocket = POCKET_ITEMS,
        .type = ITEM_USE_PARTY_MENU,
        .fieldUseFunc = ItemUseOutOfBattle_NatureMint,
    },

    // EDU_DEX_COMPLETA_V1: usar na Bag/campo rever o diploma.
    [ITEM_SHINY_CHARM] =
    {
        .name = _("AMULETO SHINY"),
        .itemId = ITEM_SHINY_CHARM,
        .price = 0,
        .importance = 1,
        .registrability = TRUE,
        .description = sShinyCharmDesc,
        .pocket = POCKET_KEY_ITEMS,
        .type = ITEM_USE_FIELD,
        .fieldUseFunc = ItemUseOutOfBattle_ShinyCharm,
    },
};""",
    1,
))

# 12. Icone: moeda dourada da MOEDA-AMULETO do proprio jogo.
PATCHES.append((
    "src/data/item_icon_table.h",
    "    [ITEM_MINT_CAREFUL] = {gItemIcon_InBattleHerb, gItemIconPalette_MentalHerb},\n",
    "    [ITEM_MINT_CAREFUL] = {gItemIcon_InBattleHerb, gItemIconPalette_MentalHerb},\n"
    "    // EDU_DEX_COMPLETA_V1: icone da MOEDA-AMULETO reutilizado.\n"
    "    [ITEM_SHINY_CHARM] = {gItemIcon_AmuletCoin, gItemIconPalette_AmuletCoin},\n",
    1,
))

# 13. Diploma revisivel pelo item.
PATCHES.append((
    "include/item_use.h",
    "void ItemUseOutOfBattle_DexNav(u8);\n",
    "void ItemUseOutOfBattle_DexNav(u8);\n"
    "void ItemUseOutOfBattle_ShinyCharm(u8); // EDU_DEX_COMPLETA_V1\n",
    1,
))
PATCHES.append((
    "src/item_use.c",
    '#include "dexnav.h"\n',
    '#include "dexnav.h"\n#include "diploma.h" // EDU_DEX_COMPLETA_V1\n',
    1,
))
PATCHES.append((
    "src/item_use.c",
    """void ItemUseOutOfBattle_DexNav(u8 taskId)
{
    sItemUseOnFieldCB = ItemUseOnFieldCB_DexNav;
    SetUpItemUseOnFieldCallback(taskId);
}
""",
    """void ItemUseOutOfBattle_DexNav(u8 taskId)
{
    sItemUseOnFieldCB = ItemUseOnFieldCB_DexNav;
    SetUpItemUseOnFieldCallback(taskId);
}

// EDU_DEX_COMPLETA_V1: usar o AMULETO SHINY rever o diploma da Dex
// completa (padrao do Pokeblock Case: Bag volta para a Bag, item
// registrado no campo volta para o campo).
static void Task_OpenDexCompletaDiploma(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        CleanupOverworldWindowsAndTilemaps();
        SetMainCallback2(CB2_ShowDexCompletaDiplomaFromField);
        DestroyTask(taskId);
    }
}

void ItemUseOutOfBattle_ShinyCharm(u8 taskId)
{
    if (MenuHelpers_IsLinkActive() == TRUE)
    {
        DisplayDadsAdviceCannotUseItemMessage(taskId, gTasks[taskId].tUsingRegisteredKeyItem);
    }
    else if (gTasks[taskId].tUsingRegisteredKeyItem != TRUE)
    {
        gBagMenu->newScreenCallback = CB2_ShowDexCompletaDiplomaFromBag;
        Task_FadeAndCloseBagMenu(taskId);
    }
    else
    {
        gFieldCallback = FieldCB_ReturnToFieldNoScript;
        FadeScreen(FADE_TO_BLACK, 0);
        gTasks[taskId].func = Task_OpenDexCompletaDiploma;
    }
}
""",
    1,
))

# 14. Efeito shiny: protege o gancho que ja existia.
PATCHES.append((
    "src/pokemon.c",
    """#ifdef ITEM_SHINY_CHARM
            if (CheckBagHasItem(ITEM_SHINY_CHARM, 1))
            {
                u32 shinyValue;
                u32 rolls = 0;
                do
                {
                    personality = Random32();
                    shinyValue = HIHALF(value) ^ LOHALF(value) ^ HIHALF(personality) ^ LOHALF(personality);
                    rolls++;
                } while (shinyValue >= GetShinyOddsThreshold() && rolls < I_SHINY_CHARM_REROLLS);
            }
#endif""",
    """#ifdef ITEM_SHINY_CHARM
            // EDU_DEX_COMPLETA_V1: amuleto na Bag = ate
            // I_SHINY_CHARM_REROLLS rerrolagens extras (3 chances no
            // total). Nao rerrola personalidade fixa (ovo, natureza/
            // genero/letra forcados) nem shiny forcado
            // (FLAG_SHINY_CREATION), e so rerrola se ainda nao for shiny.
            if (!hasFixedPersonality && !FlagGet(FLAG_SHINY_CREATION)
             && CheckBagHasItem(ITEM_SHINY_CHARM, 1))
            {
                u32 shinyValue = HIHALF(value) ^ LOHALF(value) ^ HIHALF(personality) ^ LOHALF(personality);
                u32 rolls = 0;

                while (shinyValue >= GetShinyOddsThreshold() && rolls < I_SHINY_CHARM_REROLLS)
                {
                    personality = Random32();
                    shinyValue = HIHALF(value) ^ LOHALF(value) ^ HIHALF(personality) ^ LOHALF(personality);
                    rolls++;
                }
            }
#endif""",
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

    marked = [f for f in files if MARKER in contents[f]]
    if len(marked) == len(files):
        print("SKIPPED: Dex completa ja aplicada (%d arquivos)" % len(files))
        return 0
    if marked:
        print("ERRO: estado parcial, marcador so em: %s" % ", ".join(marked))
        return 1

    # Preflight: base esperada (mints ate 439, estrela shiny no save).
    if "#define ITEMS_COUNT 440\n" not in contents["include/constants/items.h"]:
        print("ERRO: ITEMS_COUNT nao esta em 440; rever IDs de item")
        return 1
    if "    // sizeof: 0x3DC8 (setor comporta 0x3E00; nenhum campo antigo deslocado)\n};" not in contents["include/global.h"]:
        print("ERRO: SaveBlock1 nao esta em 0x3DC8; rever espaco livre")
        return 1
    if "ITEM_SHINY_CHARM" in contents["include/constants/items.h"]:
        print("ERRO: ITEM_SHINY_CHARM ja definido fora deste pacote")
        return 1

    new_contents = dict(contents)
    for f, old, new, expected in PATCHES:
        count = new_contents[f].count(old)
        if count != expected:
            print("ERRO: ancora em %s: esperado %d, achei %d\n---\n%s" % (f, expected, count, old[:200]))
            return 1
        new_contents[f] = new_contents[f].replace(old, new)

    if args.check or args.dry_run:
        print("OK (check): %d patches em %d arquivos, nada escrito" % (len(PATCHES), len(files)))
        return 0

    for f in files:
        with open(os.path.join(repo, f), "w", encoding="utf-8") as fh:
            fh.write(new_contents[f])
    print("APLICADO: recompensa por Dex completa (%d patches, %d arquivos)" % (len(PATCHES), len(files)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
