#!/usr/bin/env python3
"""Capsula de Habilidade (adicao aprovada pelo Eduardo em 2026-12-13).

Item novo ITEM_ABILITY_CAPSULE no ID 441, ITEMS_COUNT 442.
ATENCAO INTEGRACAO: o ID 440 esta RESERVADO para outra frente em
paralelo (Shiny Charm). Este script pula o 440 de proposito; na
integracao final conferir a ordem (440 = Shiny Charm, 441 = Capsula)
antes de subir. Sem o Shiny Charm, o 440 fica vazio (entrada zerada,
nunca aparece em loja/Bag).

Uso na Bag abre a party e troca a habilidade entre as duas NORMAIS da
especie, consumindo 1 (perfil Adm nao consome, padrao mints/Doce Raro).
Sem efeito e sem consumir: ovo, especie com 1 habilidade so ou as duas
iguais. Vende no vendedor 2F dos 16 Centros, na mesma lista dos mints
(so apos a 4a insignia, FLAG_BADGE04_GET), por 10.000 (igual mint/pedra
Mega). Adm recebe 99 no PC, como os mints. Icone reutiliza o do PP Up
do proprio jogo (placeholder; arte propria pode vir depois).

ONDE MORA A HABILIDADE (sem campo novo, sem mexer na personality):
nesta base a ability NAO deriva da personality na leitura -- ela e um
bit guardado, `abilityNum` (1 bit no PokemonSubstruct3, offset 0x07
do substruct, dentro da area criptografada/com checksum do BoxPokemon).
Na criacao ele nasce de `personality & 1` (src/pokemon.c, CreateBoxMon,
so se a especie tem abilities[1]); depois disso TODAS as leituras usam
o bit guardado via MON_DATA_ABILITY_NUM (batalha nos controllers,
Resumo, party, GetMonAbility). A Capsula so vira esse bit com
SetMonData, que recalcula o checksum -- mesmo mecanismo de qualquer
escrita legitima. Personality intacta: shiny/genero/natureza/Unown nao
mudam. Save nao muda de tamanho nem de formato; save antigo abre
normal e versao antiga le save com capsula usada sem corromper (o bit
ja existia e ela ja o lia). Mega nao quebra: a Mega troca a ability
so no struct de batalha (src/battle_util.c, MegaTransform_Reveal le
abilities[0] da forma Mega) e nunca escreve no Pokemon da party.

Habilidade oculta (hidden): a base NAO suporta -- SpeciesInfo tem
abilities[2] (so as duas normais) e o unico uso de slot 2 esta sob
#ifdef POKEMON_EXPANSION (pokedex_plus_hgss.c), que nao esta definido.
Capsula troca so entre as normais, igual ao oficial.

Bonus de seguranca: GetAbilityBySpecies passa a cair para abilities[0]
se abilityNum=1 mas a especie nao tem abilities[1] (ex.: capsula usada
e depois evoluiu para especie de 1 habilidade; o mesmo valia para o
slot natural da personality). A Pokedex ja tratava ability1 igual a
ability0 (nao mostra duplicado), entao nada muda na tela dela.

Padrao da cadeia: edicoes ancoradas (caminho, texto antigo, texto novo).
Idempotente: 2a execucao = SKIPPED; estado desconhecido = ERRO sem escrever.
"""
import argparse, os, sys

ITEM = "ITEM_ABILITY_CAPSULE"
ITEM_ID = 441          # 440 reservado p/ Shiny Charm (frente paralela)
ITEMS_COUNT = 442
PRICE = 10000          # igual mint/pedra Mega (opcao recomendavel)

MAPS = [
    "BattleFrontier", "DewfordTown", "EverGrandeCity", "FallarborTown",
    "FortreeCity", "LavaridgeTown", "LilycoveCity", "MauvilleCity",
    "MossdeepCity", "OldaleTown", "PacifidlogTown", "PetalburgCity",
    "RustboroCity", "SlateportCity", "SootopolisCity", "VerdanturfTown",
]

# Nomes caixa mista p/ a mensagem (gAbilityNames e caixa alta).
# Mesmos nomes do Resumo, com acentos corrigidos onde a base abrevia
# sem acento; truncamentos da base mantidos (Escama Marav., Fumaca Branc.).
ABILITY_NAMES = [
    ("ABILITY_NONE", "-------"),
    ("ABILITY_STENCH", "Fedor"),
    ("ABILITY_DRIZZLE", "Chuvisco"),
    ("ABILITY_SPEED_BOOST", "Aceleração"),
    ("ABILITY_BATTLE_ARMOR", "Armadura"),
    ("ABILITY_STURDY", "Robustez"),
    ("ABILITY_DAMP", "Umidade"),
    ("ABILITY_LIMBER", "Elasticidade"),
    ("ABILITY_SAND_VEIL", "Véu de Areia"),
    ("ABILITY_STATIC", "Estática"),
    ("ABILITY_VOLT_ABSORB", "Absorve-Volt"),
    ("ABILITY_WATER_ABSORB", "Absorve-Água"),
    ("ABILITY_OBLIVIOUS", "Indiferença"),
    ("ABILITY_CLOUD_NINE", "Aclimatação"),
    ("ABILITY_COMPOUND_EYES", "Olho Preciso"),
    ("ABILITY_INSOMNIA", "Insônia"),
    ("ABILITY_COLOR_CHANGE", "Troca de Cor"),
    ("ABILITY_IMMUNITY", "Imunidade"),
    ("ABILITY_FLASH_FIRE", "Absorve-Fogo"),
    ("ABILITY_SHIELD_DUST", "Escudo de Pó"),
    ("ABILITY_OWN_TEMPO", "Meu Ritmo"),
    ("ABILITY_SUCTION_CUPS", "Ventosas"),
    ("ABILITY_INTIMIDATE", "Intimidação"),
    ("ABILITY_SHADOW_TAG", "Sombra"),
    ("ABILITY_ROUGH_SKIN", "Pele Áspera"),
    ("ABILITY_WONDER_GUARD", "Superdefesa"),
    ("ABILITY_LEVITATE", "Levitação"),
    ("ABILITY_EFFECT_SPORE", "Esporo"),
    ("ABILITY_SYNCHRONIZE", "Sincronia"),
    ("ABILITY_CLEAR_BODY", "Corpo Puro"),
    ("ABILITY_NATURAL_CURE", "Cura Natural"),
    ("ABILITY_LIGHTNING_ROD", "Para-Raios"),
    ("ABILITY_SERENE_GRACE", "Graça Serena"),
    ("ABILITY_SWIFT_SWIM", "Nado Rápido"),
    ("ABILITY_CHLOROPHYLL", "Clorofila"),
    ("ABILITY_ILLUMINATE", "Iluminação"),
    ("ABILITY_TRACE", "Traço"),
    ("ABILITY_HUGE_POWER", "Poder Imenso"),
    ("ABILITY_POISON_POINT", "Ponto Tóxico"),
    ("ABILITY_INNER_FOCUS", "Foco Interno"),
    ("ABILITY_MAGMA_ARMOR", "Escudo Magma"),
    ("ABILITY_WATER_VEIL", "Véu de Água"),
    ("ABILITY_MAGNET_PULL", "Magnetismo"),
    ("ABILITY_SOUNDPROOF", "Antirruído"),
    ("ABILITY_RAIN_DISH", "Cura Chuvosa"),
    ("ABILITY_SAND_STREAM", "Fluxo Areia"),
    ("ABILITY_PRESSURE", "Pressão"),
    ("ABILITY_THICK_FAT", "Gordura"),
    ("ABILITY_EARLY_BIRD", "Madrugar"),
    ("ABILITY_FLAME_BODY", "Corpo Chama"),
    ("ABILITY_RUN_AWAY", "Fuga"),
    ("ABILITY_KEEN_EYE", "Olho Aguçado"),
    ("ABILITY_HYPER_CUTTER", "Hipercorte"),
    ("ABILITY_PICKUP", "Recolher"),
    ("ABILITY_TRUANT", "Preguiça"),
    ("ABILITY_HUSTLE", "Entusiasmo"),
    ("ABILITY_CUTE_CHARM", "Charme Fofo"),
    ("ABILITY_PLUS", "Mais"),
    ("ABILITY_MINUS", "Menos"),
    ("ABILITY_FORECAST", "Previsão"),
    ("ABILITY_STICKY_HOLD", "Viscosidade"),
    ("ABILITY_SHED_SKIN", "Muda de Pele"),
    ("ABILITY_GUTS", "Tenacidade"),
    ("ABILITY_MARVEL_SCALE", "Escama Marav."),
    ("ABILITY_LIQUID_OOZE", "Lodo Líquido"),
    ("ABILITY_OVERGROW", "Crescimento"),
    ("ABILITY_BLAZE", "Labareda"),
    ("ABILITY_TORRENT", "Dilúvio"),
    ("ABILITY_SWARM", "Enxame"),
    ("ABILITY_ROCK_HEAD", "Cabeça Pedra"),
    ("ABILITY_DROUGHT", "Seca"),
    ("ABILITY_ARENA_TRAP", "Prisão Areia"),
    ("ABILITY_VITAL_SPIRIT", "Espírito"),
    ("ABILITY_WHITE_SMOKE", "Fumaça Branc."),
    ("ABILITY_PURE_POWER", "Poder Puro"),
    ("ABILITY_SHELL_ARMOR", "Concha Dura"),
    ("ABILITY_CACOPHONY", "Cacofonia"),
    ("ABILITY_AIR_LOCK", "Trava Aérea"),
]


def build_edits():
    e = []

    # 1. ID do item (441, apos o AMULETO SHINY 440 da Dex completa;
    #    ordem na cadeia: dex_completa -> capsula -> ovos) + COUNT 442
    e.append(("include/constants/items.h",
              "#define I_SHINY_CHARM_REROLLS 2\n\n#define ITEMS_COUNT 441\n",
              "#define I_SHINY_CHARM_REROLLS 2\n\n"
              "// EDU_ABILITY_CAPSULE\n"
              f"#define {ITEM} {ITEM_ID}\n"
              f"\n#define ITEMS_COUNT {ITEMS_COUNT}\n"))

    # 2. Seguranca: slot 1 sem abilities[1] cai para abilities[0]
    e.append(("src/pokemon.c",
              "u8 GetAbilityBySpecies(u16 species, u8 abilityNum)\n"
              "{\n"
              "    if (abilityNum)\n"
              "        gLastUsedAbility = gSpeciesInfo[species].abilities[1];\n"
              "    else\n"
              "        gLastUsedAbility = gSpeciesInfo[species].abilities[0];\n",
              "u8 GetAbilityBySpecies(u16 species, u8 abilityNum)\n"
              "{\n"
              "    // EDU_ABILITY_CAPSULE: slot 1 so vale se a especie tem\n"
              "    // segunda habilidade; senao cai para a primeira (ex.:\n"
              "    // capsula usada e depois evoluiu p/ especie de 1 hab.).\n"
              "    if (abilityNum && gSpeciesInfo[species].abilities[1] != ABILITY_NONE)\n"
              "        gLastUsedAbility = gSpeciesInfo[species].abilities[1];\n"
              "    else\n"
              "        gLastUsedAbility = gSpeciesInfo[species].abilities[0];\n"))

    # 3. Descricao (caixa mista, 2 linhas, 95/106 px do teto de 109 px)
    e.append(("src/data/text/item_descriptions.h",
              'static const u8 sMintCarefulDesc[] = _("Vira Cuidadosa:\\n+Def Esp., -Atq Esp.");\n',
              'static const u8 sMintCarefulDesc[] = _("Vira Cuidadosa:\\n+Def Esp., -Atq Esp.");\n'
              "// EDU_ABILITY_CAPSULE\n"
              'static const u8 sAbilityCapsuleDesc[] = _("Troca a habilidade\\npela outra possível.");\n'))

    # 4. Definicao do item (fim da tabela, apos o AMULETO SHINY)
    e.append(("src/data/items.h",
              "        .fieldUseFunc = ItemUseOutOfBattle_ShinyCharm,\n"
              "    },\n"
              "};\n",
              "        .fieldUseFunc = ItemUseOutOfBattle_ShinyCharm,\n"
              "    },\n"
              "\n"
              "    // EDU_ABILITY_CAPSULE\n"
              f"    [{ITEM}] =\n"
              "    {\n"
              '        .name = _("CÁPSULA HAB."),\n'
              f"        .itemId = {ITEM},\n"
              f"        .price = {PRICE},\n"
              "        .description = sAbilityCapsuleDesc,\n"
              "        .pocket = POCKET_ITEMS,\n"
              "        .type = ITEM_USE_PARTY_MENU,\n"
              "        .fieldUseFunc = ItemUseOutOfBattle_AbilityCapsule,\n"
              "    },\n"
              "};\n"))

    # 5. Icone: reutiliza o do PP Up (arte do proprio jogo)
    e.append(("src/data/item_icon_table.h",
              "    [ITEM_MINT_CAREFUL] = {gItemIcon_InBattleHerb, gItemIconPalette_MentalHerb},\n",
              "    [ITEM_MINT_CAREFUL] = {gItemIcon_InBattleHerb, gItemIconPalette_MentalHerb},\n"
              "    // EDU_ABILITY_CAPSULE: icone do PP Up reutilizado.\n"
              f"    [{ITEM}] = {{gItemIcon_PPUp, gItemIconPalette_PPUp}},\n"))

    # 6. Tipo p/ ordenacao da Bag (junto dos mints/vitaminas)
    e.append(("src/item_menu.c",
              "        [ITEM_MINT_CAREFUL] = ITEM_TYPE_STAT_BOOST_DRINK,\n",
              "        [ITEM_MINT_CAREFUL] = ITEM_TYPE_STAT_BOOST_DRINK,\n"
              f"        [{ITEM}] = ITEM_TYPE_STAT_BOOST_DRINK,\n"))

    # 7. Uso fora de batalha: abre a party, callback troca a habilidade
    e.append(("include/item_use.h",
              "void ItemUseOutOfBattle_NatureMint(u8);\n",
              "void ItemUseOutOfBattle_NatureMint(u8);\n"
              "void ItemUseOutOfBattle_AbilityCapsule(u8);\n"))
    e.append(("src/item_use.c",
              "// EDU_NATURE_MINTS\n"
              "void ItemUseOutOfBattle_NatureMint(u8 taskId)\n"
              "{\n"
              "    gItemUseCB = ItemUseCB_NatureMint;\n"
              "    SetUpItemUseCallback(taskId);\n"
              "}\n",
              "// EDU_NATURE_MINTS\n"
              "void ItemUseOutOfBattle_NatureMint(u8 taskId)\n"
              "{\n"
              "    gItemUseCB = ItemUseCB_NatureMint;\n"
              "    SetUpItemUseCallback(taskId);\n"
              "}\n"
              "\n"
              "// EDU_ABILITY_CAPSULE\n"
              "void ItemUseOutOfBattle_AbilityCapsule(u8 taskId)\n"
              "{\n"
              "    gItemUseCB = ItemUseCB_AbilityCapsule;\n"
              "    SetUpItemUseCallback(taskId);\n"
              "}\n"))
    e.append(("include/party_menu.h",
              "void ItemUseCB_NatureMint(u8 taskId, TaskFunc task);\n",
              "void ItemUseCB_NatureMint(u8 taskId, TaskFunc task);\n"
              "void ItemUseCB_AbilityCapsule(u8 taskId, TaskFunc task);\n"))
    e.append(("src/party_menu.c",
              '#include "pokemon.h"\n',
              '#include "pokemon.h"\n'
              '#include "constants/abilities.h" // EDU_ABILITY_CAPSULE\n'))

    # 8. Callback na party: vira o bit abilityNum guardado
    def var_name(const):
        # ABILITY_SPEED_BOOST -> sAbilityCapsuleNameSpeedBoost
        return "sAbilityCapsuleName" + const.replace("ABILITY_", "").title().replace("_", "")
    names = "".join(
        f'static const u8 {var_name(const)}[] = _("{nome}");\n'
        for const, nome in ABILITY_NAMES)
    names += "\nstatic const u8 *const sAbilityCapsuleNames[ABILITIES_COUNT] =\n{\n"
    names += "".join(
        f"    [{const}] = {var_name(const)},\n" for const, _nome in ABILITY_NAMES)
    names += "};\n"
    mint_cb_tail = (
        "        GetMonNickname(mon, gStringVar1);\n"
        "        StringCopy(gStringVar2, sNatureMintNames[nature]);\n"
        "        StringExpandPlaceholders(gStringVar4, sText_NatureMintUsed);\n"
        "        DisplayPartyMenuMessage(gStringVar4, TRUE);\n"
        "        ScheduleBgCopyTilemapToVram(2);\n"
        "        gTasks[taskId].func = task;\n"
        "    }\n"
        "}\n")
    e.append(("src/party_menu.c",
              mint_cb_tail,
              mint_cb_tail +
              "\n"
              "// EDU_ABILITY_CAPSULE: nomes caixa mista p/ a mensagem\n"
              "// (gAbilityNames e caixa alta, igual ao Resumo).\n"
              + names +
              "\n"
              "static const u8 sText_AbilityCapsuleUsed[] = _(\n"
              '    "{STR_VAR_1} agora tem\\n"\n'
              '    "habilidade {STR_VAR_2}!");\n'
              "\n"
              "void ItemUseCB_AbilityCapsule(u8 taskId, TaskFunc task)\n"
              "{\n"
              "    struct Pokemon *mon = &gPlayerParty[gPartyMenu.slotId];\n"
              "    u16 species = GetMonData(mon, MON_DATA_SPECIES);\n"
              "    u8 ability0 = gSpeciesInfo[species].abilities[0];\n"
              "    u8 ability1 = gSpeciesInfo[species].abilities[1];\n"
              "\n"
              "    // Ovo, especie de 1 habilidade so ou as duas iguais:\n"
              "    // sem efeito e sem consumir.\n"
              "    if (GetMonData(mon, MON_DATA_IS_EGG)\n"
              "     || ability0 == ABILITY_NONE\n"
              "     || ability1 == ABILITY_NONE\n"
              "     || ability0 == ability1)\n"
              "    {\n"
              "        gPartyMenuUseExitCallback = FALSE;\n"
              "        PlaySE(SE_SELECT);\n"
              "        DisplayPartyMenuMessage(gText_WontHaveEffect, TRUE);\n"
              "        ScheduleBgCopyTilemapToVram(2);\n"
              "        gTasks[taskId].func = task;\n"
              "    }\n"
              "    else\n"
              "    {\n"
              "        // A habilidade mora no bit abilityNum guardado\n"
              "        // (substruct3); virar o bit basta -- personality\n"
              "        // intacta e SetMonData recalcula o checksum.\n"
              "        u8 newAbilityNum = GetMonData(mon, MON_DATA_ABILITY_NUM) ? 0 : 1;\n"
              "        u8 newAbility = newAbilityNum ? ability1 : ability0;\n"
              "\n"
              "        gPartyMenuUseExitCallback = TRUE;\n"
              "        PlaySE(SE_USE_ITEM);\n"
              "        SetMonData(mon, MON_DATA_ABILITY_NUM, &newAbilityNum);\n"
              "        // Perfil Adm nao consome (igual ao Doce Raro).\n"
              "        if (!FlagGet(FLAG_ADM_PROFILE_TEST))\n"
              "            RemoveBagItem(gSpecialVar_ItemId, 1);\n"
              "        GetMonNickname(mon, gStringVar1);\n"
              "        StringCopy(gStringVar2, sAbilityCapsuleNames[newAbility]);\n"
              "        StringExpandPlaceholders(gStringVar4, sText_AbilityCapsuleUsed);\n"
              "        DisplayPartyMenuMessage(gStringVar4, TRUE);\n"
              "        ScheduleBgCopyTilemapToVram(2);\n"
              "        gTasks[taskId].func = task;\n"
              "    }\n"
              "}\n"))

    # 9. Perfil Adm: 99 no PC, como os mints
    e.append(("src/new_game.c",
              "    for (item = ITEM_MINT_LONELY; item <= ITEM_MINT_CAREFUL; item++)\n"
              "        AddPCItem(item, 99);\n",
              "    for (item = ITEM_MINT_LONELY; item <= ITEM_MINT_CAREFUL; item++)\n"
              "        AddPCItem(item, 99);\n"
              "\n"
              "    // EDU_ABILITY_CAPSULE: 99 no PC, como os mints.\n"
              f"    AddPCItem({ITEM}, 99);\n"))

    # 10. Loja 2F dos 16 Centros: entra na lista dos mints (pos-4a insignia)
    for m in MAPS:
        e.append((f"data/maps/{m}_PokemonCenter_2F/scripts.inc",
                  "\t.2byte ITEM_MINT_CAREFUL\n"
                  "\t.2byte ITEM_NONE\n",
                  "\t.2byte ITEM_MINT_CAREFUL\n"
                  f"\t.2byte {ITEM}\n"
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
        print(f"SKIPPED: {done} edicoes ja no estado Capsula de Habilidade")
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
