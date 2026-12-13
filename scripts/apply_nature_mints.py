#!/usr/bin/env python3
"""Nature Mints (adicao do garimpo Modern Emerald, aguardando aprovacao).

21 itens (20 naturezas com efeito + Seria) vendidos no 2F dos Centros
junto das pedras Mega, liberados apos a 4a insignia, 10.000 cada.
Usar na Bag muda a natureza efetiva do Pokemon: gravada no campo
`filler` (renomeado mintNature) do substruct0 -- 0 = natureza original
(personality % 25), 1..25 = natureza do mint + 1. Personality intacta:
shiny/genero/ability/Unown nao mudam e o save nao muda de tamanho
(saves antigos leem filler=0; versao antiga le save novo sem corromper,
so ignora o mint). Implementacao propria, sem codigo/arte de outro hack;
icone reutiliza o da Mental Herb do proprio jogo.

Padrao da cadeia: edicoes ancoradas (caminho, texto antigo, texto novo).
Idempotente: 2a execucao = SKIPPED; estado desconhecido = ERRO sem escrever.
"""
import argparse, os, sys

# (constante, natureza, nome do item <=13 chars, nome caixa mista, descricao L2)
MINTS = [
    ("ITEM_MINT_LONELY",  "NATURE_LONELY",  "MENTA SOLIT.",  "Solitária",    "+Atq, -Def."),
    ("ITEM_MINT_BRAVE",   "NATURE_BRAVE",   "MENTA VALENTE", "Valente",      "+Atq, -Vel."),
    ("ITEM_MINT_ADAMANT", "NATURE_ADAMANT", "MENTA INFLEX.", "Inflexível",   "+Atq, -Atq Esp."),
    ("ITEM_MINT_NAUGHTY", "NATURE_NAUGHTY", "MENTA TRAVES.", "Travessa",     "+Atq, -Def Esp."),
    ("ITEM_MINT_BOLD",    "NATURE_BOLD",    "MENTA OUSADA",  "Ousada",       "+Def, -Atq."),
    ("ITEM_MINT_RELAXED", "NATURE_RELAXED", "MENTA DESCON.", "Descontraída", "+Def, -Vel."),
    ("ITEM_MINT_IMPISH",  "NATURE_IMPISH",  "MENTA ESPERTA", "Esperta",      "+Def, -Atq Esp."),
    ("ITEM_MINT_LAX",     "NATURE_LAX",     "MENTA RELAX.",  "Relaxada",     "+Def, -Def Esp."),
    ("ITEM_MINT_TIMID",   "NATURE_TIMID",   "MENTA TÍMIDA",  "Tímida",       "+Vel, -Atq."),
    ("ITEM_MINT_HASTY",   "NATURE_HASTY",   "MENTA APRESS.", "Apressada",    "+Vel, -Def."),
    ("ITEM_MINT_SERIOUS", "NATURE_SERIOUS", "MENTA SÉRIA",   "Séria",        "Stats sem mudança."),
    ("ITEM_MINT_JOLLY",   "NATURE_JOLLY",   "MENTA ALEGRE",  "Alegre",       "+Vel, -Atq Esp."),
    ("ITEM_MINT_NAIVE",   "NATURE_NAIVE",   "MENTA INGÊNUA", "Ingênua",      "+Vel, -Def Esp."),
    ("ITEM_MINT_MODEST",  "NATURE_MODEST",  "MENTA MODESTA", "Modesta",      "+Atq Esp., -Atq."),
    ("ITEM_MINT_MILD",    "NATURE_MILD",    "MENTA AMÁVEL",  "Amável",       "+Atq Esp., -Def."),
    ("ITEM_MINT_QUIET",   "NATURE_QUIET",   "MENTA QUIETA",  "Quieta",       "+Atq Esp., -Vel."),
    ("ITEM_MINT_RASH",    "NATURE_RASH",    "MENTA IMPRUD.", "Imprudente",   "+Atq Esp., -Def Esp."),
    ("ITEM_MINT_CALM",    "NATURE_CALM",    "MENTA CALMA",   "Calma",        "+Def Esp., -Atq."),
    ("ITEM_MINT_GENTLE",  "NATURE_GENTLE",  "MENTA GENTIL",  "Gentil",       "+Def Esp., -Def."),
    ("ITEM_MINT_SASSY",   "NATURE_SASSY",   "MENTA ATREVI.", "Atrevida",     "+Def Esp., -Vel."),
    ("ITEM_MINT_CAREFUL", "NATURE_CAREFUL", "MENTA CUIDAD.", "Cuidadosa",    "+Def Esp., -Atq Esp."),
]
FIRST_ID = 419
PRICE = 10000

MAPS = [
    "BattleFrontier", "DewfordTown", "EverGrandeCity", "FallarborTown",
    "FortreeCity", "LavaridgeTown", "LilycoveCity", "MauvilleCity",
    "MossdeepCity", "OldaleTown", "PacifidlogTown", "PetalburgCity",
    "RustboroCity", "SlateportCity", "SootopolisCity", "VerdanturfTown",
]
STONES = [
    "ITEM_BLAZIKENITE", "ITEM_VENUSAURITE", "ITEM_CHARIZARDITE_X",
    "ITEM_CHARIZARDITE_Y", "ITEM_BLASTOISINITE", "ITEM_BEEDRILLITE",
    "ITEM_PIDGEOTITE", "ITEM_ALAKAZITE", "ITEM_SLOWBRONITE",
    "ITEM_GENGARITE", "ITEM_KANGASKHANITE", "ITEM_PINSIRITE",
    "ITEM_GYARADOSITE", "ITEM_AERODACTYLITE", "ITEM_MEWTWONITE_X",
    "ITEM_MEWTWONITE_Y", "ITEM_AMPHAROSITE", "ITEM_STEELIXITE",
    "ITEM_SCIZORITE", "ITEM_HERACRONITE", "ITEM_HOUNDOOMINITE",
    "ITEM_TYRANITARITE", "ITEM_SCEPTILITE", "ITEM_SWAMPERTITE",
    "ITEM_GARDEVOIRITE", "ITEM_SABLEYNITE", "ITEM_MAWILITE",
    "ITEM_AGGRONITE", "ITEM_MEDICHAMITE", "ITEM_MANECTITE",
    "ITEM_SHARPEDONITE", "ITEM_CAMERUPTITE", "ITEM_ALTARIANITE",
    "ITEM_BANETTITE", "ITEM_ABSOLITE", "ITEM_GLALITITE",
    "ITEM_SALAMENCITE", "ITEM_METAGROSSITE", "ITEM_LATIASITE",
    "ITEM_LATIOSITE",
]


def desc_name(item):
    # ITEM_MINT_LONELY -> sMintLonelyDesc
    return "sMint" + item.replace("ITEM_MINT_", "").title() + "Desc"


def build_edits():
    e = []

    # 1. IDs dos itens (append apos as pedras Mega; ITEMS_COUNT 419 -> 440)
    defines = "".join(
        f"#define {item} {FIRST_ID + i}\n" for i, (item, *_r) in enumerate(MINTS))
    e.append(("include/constants/items.h",
              "#define ITEM_LATIOSITE 418\n\n#define ITEMS_COUNT 419\n",
              "#define ITEM_LATIOSITE 418\n\n"
              "// EDU_NATURE_MINTS: 21 mints (20 naturezas com efeito + Seria).\n"
              + defines +
              f"\n#define ITEMS_COUNT {FIRST_ID + len(MINTS)}\n"))

    # 2. Campo no save: filler -> mintNature + MON_DATA_MINT_NATURE
    e.append(("include/pokemon.h",
              "    u8 friendship;\n    u16 filler;\n};",
              "    u8 friendship;\n"
              "    // EDU_NATURE_MINTS: era `filler` (nunca usado). 0 = natureza\n"
              "    // original (personality % NUM_NATURES); 1..25 = natureza do\n"
              "    // mint + 1. Personality intacta: shiny/genero/ability nao\n"
              "    // mudam e o tamanho do save nao muda.\n"
              "    u16 mintNature;\n};"))
    e.append(("include/pokemon.h",
              "    MON_DATA_DEAD,\n};",
              "    MON_DATA_DEAD,\n    MON_DATA_MINT_NATURE,\n};"))

    # 3. Get/Set do campo + GetNature efetiva
    e.append(("src/pokemon.c",
              "    case MON_DATA_FRIENDSHIP:\n"
              "        retVal = substruct0->friendship;\n"
              "        break;\n",
              "    case MON_DATA_FRIENDSHIP:\n"
              "        retVal = substruct0->friendship;\n"
              "        break;\n"
              "    case MON_DATA_MINT_NATURE:\n"
              "        retVal = substruct0->mintNature;\n"
              "        break;\n"))
    e.append(("src/pokemon.c",
              "    case MON_DATA_FRIENDSHIP:\n"
              "        SET8(substruct0->friendship);\n"
              "        break;\n",
              "    case MON_DATA_FRIENDSHIP:\n"
              "        SET8(substruct0->friendship);\n"
              "        break;\n"
              "    case MON_DATA_MINT_NATURE:\n"
              "        SET16(substruct0->mintNature);\n"
              "        break;\n"))
    e.append(("src/pokemon.c",
              "u8 GetNature(struct Pokemon *mon)\n"
              "{\n"
              "    return GetMonData(mon, MON_DATA_PERSONALITY, 0) % NUM_NATURES;\n"
              "}\n",
              "u8 GetNature(struct Pokemon *mon)\n"
              "{\n"
              "    // EDU_NATURE_MINTS: mint manda na natureza efetiva (stats,\n"
              "    // summary, gosto de Pokeblock). Personality nao muda, entao\n"
              "    // shiny/genero/ability e a reproducao (Everstone/Daycare,\n"
              "    // que leem a personality) seguem com a natureza original.\n"
              "    u16 mintNature = GetMonData(mon, MON_DATA_MINT_NATURE, 0);\n"
              "    if (mintNature >= 1 && mintNature <= NUM_NATURES)\n"
              "        return mintNature - 1;\n"
              "    return GetMonData(mon, MON_DATA_PERSONALITY, 0) % NUM_NATURES;\n"
              "}\n"))

    # 4. Descricoes (caixa mista, 2 linhas, <=109 px/linha)
    descs = "".join(
        f'static const u8 {desc_name(item)}[] = _("Vira {nome}:\\n{efeito}");\n'
        for item, _nat, _iname, nome, efeito in MINTS)
    e.append(("src/data/text/item_descriptions.h",
              'static const u8 sLatiositeDesc[] = _("Latios vira\\nMega Latios.");\n',
              'static const u8 sLatiositeDesc[] = _("Latios vira\\nMega Latios.");\n'
              "// EDU_NATURE_MINTS: descricao diz a natureza final e o efeito.\n"
              + descs))

    # 5. Definicoes dos itens (apos o DEXNAV, fim da tabela)
    entries = ""
    for item, _nat, iname, _nome, _efeito in MINTS:
        entries += (
            f"\n    [{item}] =\n"
            "    {\n"
            f'        .name = _("{iname}"),\n'
            f"        .itemId = {item},\n"
            f"        .price = {PRICE},\n"
            f"        .description = {desc_name(item)},\n"
            "        .pocket = POCKET_ITEMS,\n"
            "        .type = ITEM_USE_PARTY_MENU,\n"
            "        .fieldUseFunc = ItemUseOutOfBattle_NatureMint,\n"
            "    },\n")
    e.append(("src/data/items.h",
              "        .fieldUseFunc = ItemUseOutOfBattle_DexNav,\n"
              "    },\n"
              "};\n",
              "        .fieldUseFunc = ItemUseOutOfBattle_DexNav,\n"
              "    },\n"
              + entries +
              "};\n"))

    # 6. Icone: reutiliza o da Mental Herb (arte do proprio jogo)
    icons = "".join(
        f"    [{item}] = {{gItemIcon_InBattleHerb, gItemIconPalette_MentalHerb}},\n"
        for item, *_r in MINTS)
    e.append(("src/data/item_icon_table.h",
              "    // Return to field arrow\n",
              "    // EDU_NATURE_MINTS: icone da Mental Herb reutilizado.\n"
              + icons +
              "    // Return to field arrow\n"))

    # 7. Tipo p/ ordenacao da Bag (junto das vitaminas)
    sort_entries = "".join(
        f"        [{item}] = ITEM_TYPE_STAT_BOOST_DRINK,\n"
        for item, *_r in MINTS)
    e.append(("src/item_menu.c",
              "        [ITEM_LATIOSITE] = ITEM_TYPE_MEGA_STONE,\n",
              "        [ITEM_LATIOSITE] = ITEM_TYPE_MEGA_STONE,\n"
              + sort_entries))

    # 8. Uso fora de batalha: abre a party, callback aplica o mint
    e.append(("include/item_use.h",
              "void ItemUseOutOfBattle_EvolutionStone(u8);\n",
              "void ItemUseOutOfBattle_EvolutionStone(u8);\n"
              "void ItemUseOutOfBattle_NatureMint(u8);\n"))
    e.append(("src/item_use.c",
              "void ItemUseOutOfBattle_EvolutionStone(u8 taskId)\n"
              "{\n"
              "    gItemUseCB = ItemUseCB_EvolutionStone;\n"
              "    SetUpItemUseCallback(taskId);\n"
              "}\n",
              "void ItemUseOutOfBattle_EvolutionStone(u8 taskId)\n"
              "{\n"
              "    gItemUseCB = ItemUseCB_EvolutionStone;\n"
              "    SetUpItemUseCallback(taskId);\n"
              "}\n"
              "\n"
              "// EDU_NATURE_MINTS\n"
              "void ItemUseOutOfBattle_NatureMint(u8 taskId)\n"
              "{\n"
              "    gItemUseCB = ItemUseCB_NatureMint;\n"
              "    SetUpItemUseCallback(taskId);\n"
              "}\n"))
    e.append(("include/party_menu.h",
              "void ItemUseCB_EvolutionStone(u8 taskId, TaskFunc task);\n",
              "void ItemUseCB_EvolutionStone(u8 taskId, TaskFunc task);\n"
              "void ItemUseCB_NatureMint(u8 taskId, TaskFunc task);\n"))

    # 9. Callback na party: ovo/mesma natureza = sem efeito (nao consome)
    table = "".join(
        f"    [{item} - ITEM_MINT_LONELY] = {nat},\n"
        for item, nat, *_r in MINTS)
    names = "".join(
        f'static const u8 sNatureMintName{nat.replace("NATURE_", "").title()}[] = _("{nome}");\n'
        for _item, nat, _iname, nome, _efeito in MINTS)
    names += "\nstatic const u8 *const sNatureMintNames[NUM_NATURES] =\n{\n"
    names += "".join(
        f'    [{nat}] = sNatureMintName{nat.replace("NATURE_", "").title()},\n'
        for _item, nat, _iname, _nome, _efeito in MINTS)
    names += "};\n"
    e.append(("src/party_menu.c",
              "void ItemUseCB_EvolutionStone(u8 taskId, TaskFunc task)\n"
              "{\n"
              "    PlaySE(SE_SELECT);\n"
              "    gCB2_AfterEvolution = gPartyMenu.exitCallback;\n"
              "    if (ExecuteTableBasedItemEffect_(gPartyMenu.slotId, gSpecialVar_ItemId, 0))\n"
              "    {\n"
              "        gPartyMenuUseExitCallback = FALSE;\n"
              "        DisplayPartyMenuMessage(gText_WontHaveEffect, TRUE);\n"
              "        ScheduleBgCopyTilemapToVram(2);\n"
              "        gTasks[taskId].func = task;\n"
              "    }\n"
              "    else\n"
              "    {\n"
              "        RemoveBagItem(gSpecialVar_ItemId, 1);\n"
              "        FreePartyPointers();\n"
              "    }\n"
              "}\n",
              "void ItemUseCB_EvolutionStone(u8 taskId, TaskFunc task)\n"
              "{\n"
              "    PlaySE(SE_SELECT);\n"
              "    gCB2_AfterEvolution = gPartyMenu.exitCallback;\n"
              "    if (ExecuteTableBasedItemEffect_(gPartyMenu.slotId, gSpecialVar_ItemId, 0))\n"
              "    {\n"
              "        gPartyMenuUseExitCallback = FALSE;\n"
              "        DisplayPartyMenuMessage(gText_WontHaveEffect, TRUE);\n"
              "        ScheduleBgCopyTilemapToVram(2);\n"
              "        gTasks[taskId].func = task;\n"
              "    }\n"
              "    else\n"
              "    {\n"
              "        RemoveBagItem(gSpecialVar_ItemId, 1);\n"
              "        FreePartyPointers();\n"
              "    }\n"
              "}\n"
              "\n"
              "// EDU_NATURE_MINTS: item -> natureza (ordem dos IDs 419..439).\n"
              "static const u8 sNatureMintNatures[] =\n"
              "{\n" + table + "};\n"
              "\n"
              "// Nomes em caixa mista p/ a mensagem (o summary usa caixa alta).\n"
              + names +
              "\n"
              "static const u8 sText_NatureMintUsed[] = _(\n"
              '    "{STR_VAR_1} agora tem\\n"\n'
              '    "natureza {STR_VAR_2}!");\n'
              "\n"
              "void ItemUseCB_NatureMint(u8 taskId, TaskFunc task)\n"
              "{\n"
              "    struct Pokemon *mon = &gPlayerParty[gPartyMenu.slotId];\n"
              "    u16 item = gSpecialVar_ItemId;\n"
              "    u8 nature = sNatureMintNatures[item - ITEM_MINT_LONELY];\n"
              "    u16 mintNature = nature + 1;\n"
              "\n"
              "    if (GetMonData(mon, MON_DATA_IS_EGG) || GetNature(mon) == nature)\n"
              "    {\n"
              "        gPartyMenuUseExitCallback = FALSE;\n"
              "        PlaySE(SE_SELECT);\n"
              "        DisplayPartyMenuMessage(gText_WontHaveEffect, TRUE);\n"
              "        ScheduleBgCopyTilemapToVram(2);\n"
              "        gTasks[taskId].func = task;\n"
              "    }\n"
              "    else\n"
              "    {\n"
              "        gPartyMenuUseExitCallback = TRUE;\n"
              "        PlaySE(SE_USE_ITEM);\n"
              "        SetMonData(mon, MON_DATA_MINT_NATURE, &mintNature);\n"
              "        CalculateMonStats(mon);\n"
              "        // Perfil Adm nao consome (igual ao Doce Raro).\n"
              "        if (!FlagGet(FLAG_ADM_PROFILE_TEST))\n"
              "            RemoveBagItem(item, 1);\n"
              "        GetMonNickname(mon, gStringVar1);\n"
              "        StringCopy(gStringVar2, sNatureMintNames[nature]);\n"
              "        StringExpandPlaceholders(gStringVar4, sText_NatureMintUsed);\n"
              "        DisplayPartyMenuMessage(gStringVar4, TRUE);\n"
              "        ScheduleBgCopyTilemapToVram(2);\n"
              "        gTasks[taskId].func = task;\n"
              "    }\n"
              "}\n"))

    # 10. Perfil Adm: mints no PC (pocket de itens ja esta em 119/120)
    e.append(("src/new_game.c",
              "    // Mega Stones x1 (40).\n"
              "    for (item = ITEM_BLAZIKENITE; item <= ITEM_LATIOSITE; item++)\n"
              "        AddBagItem(item, 1);\n",
              "    // Mega Stones x1 (40).\n"
              "    for (item = ITEM_BLAZIKENITE; item <= ITEM_LATIOSITE; item++)\n"
              "        AddBagItem(item, 1);\n"
              "\n"
              "    // EDU_NATURE_MINTS: mints x99 no PC (a Bag do Adm ja esta\n"
              "    // em 119/120 slots do pocket de itens).\n"
              "    for (item = ITEM_MINT_LONELY; item <= ITEM_MINT_CAREFUL; item++)\n"
              "        AddPCItem(item, 99);\n"))

    # 11. Loja do 2F nos 16 Centros: mints so apos a 4a insignia
    mint_list = "".join(f"\t.2byte {item}\n" for item, *_r in MINTS)
    stone_list = "".join(f"\t.2byte {s}\n" for s in STONES)
    for m in MAPS:
        p = f"data/maps/{m}_PokemonCenter_2F/scripts.inc"
        clerk = f"{m}_PokemonCenter_2F_EventScript_MegaMartClerk"
        mart = f"{m}_PokemonCenter_2F_Pokemart_MegaStones"
        e.append((p,
                  "\tmessage gText_HowMayIServeYou\n"
                  "\twaitmessage\n"
                  f"\tpokemart {mart}\n"
                  "\tmsgbox gText_PleaseComeAgain, MSGBOX_DEFAULT\n",
                  "\tmessage gText_HowMayIServeYou\n"
                  "\twaitmessage\n"
                  f"\tgoto_if_unset FLAG_BADGE04_GET, {clerk}_StonesOnly\n"
                  f"\tpokemart {mart}AndMints\n"
                  f"\tgoto {clerk}_Done\n"
                  f"{clerk}_StonesOnly::\n"
                  f"\tpokemart {mart}\n"
                  f"{clerk}_Done::\n"
                  "\tmsgbox gText_PleaseComeAgain, MSGBOX_DEFAULT\n"))
        e.append((p,
                  "\t.2byte ITEM_LATIOSITE\n"
                  "\t.2byte ITEM_NONE\n",
                  "\t.2byte ITEM_LATIOSITE\n"
                  "\t.2byte ITEM_NONE\n"
                  "\n"
                  "\t.align 2\n"
                  f"{mart}AndMints:\n"
                  + stone_list + mint_list +
                  "\t.2byte ITEM_NONE\n"))
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    edits = build_edits()
    files = {}
    for path, _o, _n in edits:
        if path not in files:
            full = os.path.join(args.repo, path)
            files[path] = open(full, encoding="utf-8").read() if os.path.exists(full) else None

    todo, done, unknown = [], 0, []
    for path, old, new in edits:
        cur = files[path]
        if cur is None:
            unknown.append((path, "arquivo ausente"))
        elif cur.count(new) == 1:
            # texto novo contem o antigo como prefixo nas insercoes
            done += 1
        elif cur.count(old) == 1 and cur.count(new) == 0:
            todo.append((path, old, new))
        else:
            unknown.append((path, f"old x{cur.count(old)}, new x{cur.count(new)}: {old[:60]!r}"))

    for path, why in unknown:
        print("ERRO estado desconhecido:", path, why)
    if unknown:
        print(f"{len(unknown)} edicao(oes) em estado desconhecido; nada escrito.")
        return 1
    if args.check:
        print(f"check: {done} ja aplicadas, {len(todo)} pendentes")
        return 0 if not todo else 2
    if not todo:
        print(f"SKIPPED: {done} edicoes ja no estado Nature Mints")
        return 0

    changed = {}
    for path, old, new in todo:
        changed[path] = changed.get(path, files[path]).replace(old, new, 1)
    for path, content in sorted(changed.items()):
        print(("dry-run " if args.dry_run else "") + "aplicando", path)
        if not args.dry_run:
            with open(os.path.join(args.repo, path), "w", encoding="utf-8") as fh:
                fh.write(content)
    print(f"OK: {len(todo)} edicao(oes) em {len(changed)} arquivo(s), {done} ja estavam")
    return 0


if __name__ == "__main__":
    sys.exit(main())
