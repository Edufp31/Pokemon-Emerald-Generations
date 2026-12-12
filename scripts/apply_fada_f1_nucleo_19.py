#!/usr/bin/env python3
r"""Fatia F1 da 1.9: nucleo do tipo Fada (REPLACE do Mystery).

O que faz (DESIGN-F1.md, grafica-18/scratch-fada-f1/DESIGN-F1.md)
-----------------------------------------------------------------
Substitui o tipo Mystery (9) pelo tipo Fada, por sitio, nunca por
rename global (DESIGN §0-§1). Contratos: TYPE_FAIRY = 9 no lugar do
Mystery; NUMBER_OF_MON_TYPES continua 18 (fada-19/DECISOES-FADA-19.md).

1.  include/constants/pokemon.h — TYPE_MYSTERY 9 -> TYPE_FAIRY 9.
2.  include/battle.h — reescrita de IS_TYPE_PHYSICAL / IS_TYPE_SPECIAL
    (texto exato do §2; `>` -> `>=` na SPECIAL — 1 caractere errado
    deixa todos os golpes Fada com ~2 de dano, F-01).
3.  src/pokemon.c — APAGA as 2 linhas `if (type == TYPE_MYSTERY)
    damage = 0;` (F-02: apagar, nunca renomear).
4.  src/data/battle_moves.h — Curse: .type TYPE_MYSTERY -> TYPE_GHOST.
5.  src/battle_script_commands.c — Conversion: apaga os 2 blocos
    especiais (F-03); Hidden Power: so o identificador + comentarios
    (F-07: logica intacta, Hidden Power nunca sorteia Fada).
6.  src/battle_main.c + include/battle_main.h — gTypeEffectiveness:
    14 linhas novas (7 atacando + 7 defendendo) e tamanho 336 -> 378;
    gTypeNames: [TYPE_FAIRY] = _("FADA").
7.  src/battle_message.c — [TYPE_FAIRY] = _("um golpe Fada").
8.  src/pokemon_summary_screen.c — anim TypeMystery -> TypeFairy,
    paleta [TYPE_FAIRY] = 15, ovo: esconde os icones (opcao B, §6),
    Hidden Power: so o identificador.
9.  src/pokedex.c — paleta [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_2, APAGA
    o bloco #ifdef TYPE_FAIRY (F-05: duplicaria com pal 14, a errada),
    SPECIES_NONE: esconde os icones (opcao B), busca: insere FADA
    (+1, §10 — nao havia entrada Mystery).
10. src/pokedex_plus_hgss.c — idem 9 (arquivo ATIVO nesta arvore:
    CB2_OpenPokedex chama CB2_OpenPokedexPlusHGSS quando HGSS_DEX,
    src/pokedex.c:1787 — correcao ao DESIGN §9.4/§10, que o tratava
    como inativo); busca: desembrulha os #ifdef BATTLE_ENGINE da Fada
    e redimensiona as 2 tabelas (+1 cada).
11. graphics_file_rules.mk — `mystery` -> `fairy` na lista `types`.
12. graphics/types/fairy.png — copia do PNG verificado do lote 2
    (SHA-256 b13739c9..., 32x16 4-bit; nenhuma edicao de .pal).
13. src/menu.c — [TYPE_FAIRY + 1] = { 32, 12, 0xA4 } (mesmo offset).
14. graphics/interface/menu_info.png — icone 32x12 FADA derivado dos
    glifos irmaos (FIRE/DRAGON) nos 8 tiles 0xA4-0xA7 + 0xB4-0xB7,
    paleta existente, rosa indice 12 (derive_fada_icon_32x12.py).
15. src/data/union_room.h — entrada FADA no quadro de trocas + resize
    do array para NUMBER_OF_MON_TYPES + 1 (§11.1).

Sentinela (opcao B, DESIGN §6, Q1 no relatorio): o ovo no Summary e a
entrada vazia na Dex passam a mostrar o slot de tipo vazio em vez do
`???`. Se o Eduardo preferir a opcao C (manter o `???` como quadro
18), sao ~8 edicoes localizadas — a F1 nao trava nisso.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- Cada arquivo existe, e UTF-8, LF (sem CRLF).
- Cada ancora ocorre exatamente 1 vez (fail-high); qualquer estado
  diferente da arvore medida aborta sem escrever nada.
- Estado pendente: marcadores ausentes + todos os textos antigos
  presentes + fairy.png ausente + tiles 0xA4-0xB7 no estado `???`.
  Estado aplicado: marcadores presentes + textos novos + fairy.png
  com o SHA esperado + tiles no estado FADA. Qualquer estado misto
  aborta (conflito) sem escrever.
- O PNG fonte da Fada tem o SHA-256 esperado; senao, aborta.

Uso: apply_fada_f1_nucleo_19.py [--check | --dry-run] --repo <repo>
       [--fairy-png <caminho-do-fairy.png>]
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o plano e sai 0 sem modificar nenhum arquivo.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.9, antes da F2 (especies) e da F3 (golpes).
    Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import os
import struct
import sys
import zlib

MARKER = "EDU_FADA_F1_19"
FAIRY_PNG_SHA = ("b13739c9b643f0a15caf2e013568fea6c96773d4d2bbbe21cdc74"
                 "98b7b086934")
DEFAULT_FAIRY_PNG = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..",
    "lote2", "LOTE2_TIPOS_EXP", "fairy.png"))
MENU_INFO_REL = "graphics/interface/menu_info.png"
FAIRY_DST_REL = "graphics/types/fairy.png"

# --- tiles 32x12 do icone FADA (derive_fada_icon_32x12.py) ---
# 8 tiles x 8 linhas x 8 px, indices hex na paleta do PNG.
NEW_TILES = {
    0xA4: ['0ccccccc', 'cccccccc', 'ccccccff', 'ccccccfe',
           'ccccccfe', 'ccccccff', 'ccccccfe', 'ccccccfe'],
    0xA5: ['cccccccc', 'cccccccc', 'ffecffec', 'eeefeefe',
           'cccfecfe', 'fecffffe', 'eecfeefe', 'cccfecfe'],
    0xA6: ['cccccccc', 'cccccccc', 'fffeccff', 'feefefee',
           'fecfefec', 'fecfefff', 'fecfefee', 'fecfefec'],
    0xA7: ['ccccccc0', 'cccccccc', 'eccccccc', 'fecccccc',
           'fecccccc', 'fecccccc', 'fecccccc', 'fecccccc'],
    0xB4: ['ccccccfe', 'ccccccee', 'cccccccc', '0ccccccc',
           '00000000', '00000000', '00000000', '00000000'],
    0xB5: ['cccfecfe', 'ccceecee', 'cccccccc', 'cccccccc',
           '00000000', '00000000', '00000000', '00000000'],
    0xB6: ['fffeefec', 'eeeeceec', 'cccccccc', 'cccccccc',
           '00000000', '00000000', '00000000', '00000000'],
    0xB7: ['fecccccc', 'eecccccc', 'cccccccc', 'ccccccc0',
           '00000000', '00000000', '00000000', '00000000'],
}
# Tiles originais do `???` (estado pendente esperado).
OLD_TILES = {
    0xA4: ['06666666', '66666666', '666fffff', '66fffeef',
           '66ffeeff', '66eeeffe', 'cccccffe', 'ccccceee'],
    0xA5: ['66666666', '66666666', 'e666ffff', 'fe6fffee',
           'fe6ffeef', 'ee6eeeff', 'ccccccff', 'ccccccee'],
    0xA6: ['66666666', '66666666', 'fe666fff', 'ffe6fffe',
           'ffe6ffee', 'eee6eeef', 'eccccccf', 'ecccccce'],
    0xA7: ['66666000', '66666600', 'ffe66600', 'effe6600',
           'fffe6600', 'feee6600', 'fecccc00', 'eecccc00'],
    0xB4: ['cccccffe', 'ccccceee', 'cccccccc', '0ccccccc',
           '00000000', '00000000', '00000000', '00000000'],
    0xB5: ['ccccccff', 'ccccccee', 'cccccccc', 'cccccccc',
           '00000000', '00000000', '00000000', '00000000'],
    0xB6: ['eccccccf', 'ecccccce', 'cccccccc', 'cccccccc',
           '00000000', '00000000', '00000000', '00000000'],
    0xB7: ['fecccc00', 'eecccc00', 'cccccc00', 'ccccc000',
           '00000000', '00000000', '00000000', '00000000'],
}
TILE_NUMS = (0xA4, 0xA5, 0xA6, 0xA7, 0xB4, 0xB5, 0xB6, 0xB7)

# --- edicoes de texto: (arquivo, [(antigo, novo, ocorrencias), ...]) ---
# O marcador de cada arquivo e inserido junto da sua primeira edicao
# (linha de comentario propria, logo acima da ancora indicada).
EDITS = {
    "include/constants/pokemon.h": [
        ("#define TYPE_STEEL            8\n"
         "#define TYPE_MYSTERY          9\n",
         "#define TYPE_STEEL            8\n"
         "/* %s: F1 da 1.9 - o tipo 9 (???) vira TYPE_FAIRY; "
         "NUMBER_OF_MON_TYPES continua 18. */\n"
         "#define TYPE_FAIRY            9\n" % MARKER, 1),
    ],
    "include/battle.h": [
        ("#define IS_TYPE_PHYSICAL(moveType)((moveType < TYPE_MYSTERY && moveType != TYPE_GHOST) || moveType == TYPE_DARK) // Doing dark/ghost switch this way to preserve IDs for pkhex/trade functionality\n"
         "#define IS_TYPE_SPECIAL(moveType)((moveType > TYPE_MYSTERY && moveType != TYPE_DARK) || moveType == TYPE_GHOST)",
         "/* %s: F1 da 1.9 - ponto de corte movido para TYPE_FAIRY "
         "(9); `>` -> `>=` na SPECIAL, senao a Fada nao cai em nenhum "
         "ramo de CalculateBaseDamage (F-01). */\n"
         "#define IS_TYPE_PHYSICAL(moveType)((moveType < TYPE_FAIRY && moveType != TYPE_GHOST) || moveType == TYPE_DARK) // Doing dark/ghost switch this way to preserve IDs for pkhex/trade functionality\n"
         "#define IS_TYPE_SPECIAL(moveType)((moveType >= TYPE_FAIRY && moveType != TYPE_DARK) || moveType == TYPE_GHOST)" % MARKER, 1),
    ],
    "src/pokemon.c": [
        ("    if (type == TYPE_MYSTERY)\n"
         "        damage = 0; // is ??? type. does 0 damage.\n\n",
         "    /* %s: F1 da 1.9 - linha apagada (F-02): o tipo ??? "
         "deixa de existir; o Curse virou Fantasma e nenhum golpe "
         "precisa desta guarda. */\n" % MARKER, 1),
    ],
    "src/data/battle_moves.h": [
        ("    [MOVE_CURSE] =\n"
         "    {\n"
         "        .effect = EFFECT_CURSE,\n"
         "        .power = 0,\n"
         "        .type = TYPE_MYSTERY,",
         "    /* %s: F1 da 1.9 - Curse vira Fantasma (oficial pos-Gen V). */\n"
         "    [MOVE_CURSE] =\n"
         "    {\n"
         "        .effect = EFFECT_CURSE,\n"
         "        .power = 0,\n"
         "        .type = TYPE_GHOST," % MARKER, 1),
    ],
    "src/battle_script_commands.c": [
        # Conversion, bloco 1 (indentacao 8).
        ("        if (moveType == TYPE_MYSTERY)\n"
         "        {\n"
         "            if (IS_BATTLER_OF_TYPE(gBattlerAttacker, TYPE_GHOST))\n"
         "                moveType = TYPE_GHOST;\n"
         "            else\n"
         "                moveType = TYPE_NORMAL;\n"
         "        }\n",
         "", 1),
        # Conversion, bloco 2 (indentacao 12).
        ("            if (moveType == TYPE_MYSTERY)\n"
         "            {\n"
         "                if (IS_BATTLER_OF_TYPE(gBattlerAttacker, TYPE_GHOST))\n"
         "                    moveType = TYPE_GHOST;\n"
         "                else\n"
         "                    moveType = TYPE_NORMAL;\n"
         "            }\n",
         "", 1),
        # Hidden Power: comentarios + identificador (logica intacta).
        ("    // Subtract 3 instead of 1 below because 2 types are excluded (TYPE_NORMAL and TYPE_MYSTERY)\n"
         "    // The final + 1 skips past Normal, and the following conditional skips TYPE_MYSTERY",
         "    /* %s: F1 da 1.9 - so o identificador (F-07): o Hidden "
         "Power nunca sorteia Fada, como no oficial Gen VI. */\n"
         "    // Subtract 3 instead of 1 below because 2 types are excluded (TYPE_NORMAL and TYPE_FAIRY)\n"
         "    // The final + 1 skips past Normal, and the following conditional skips TYPE_FAIRY" % MARKER, 1),
        ("    if (gBattleStruct->dynamicMoveType >= TYPE_MYSTERY)",
         "    if (gBattleStruct->dynamicMoveType >= TYPE_FAIRY)", 1),
    ],
    "src/battle_main.c": [
        ("const u8 gTypeEffectiveness[336] =",
         "/* %s: F1 da 1.9 - gTypeEffectiveness com as 14 linhas da "
         "Fada (111 -> 125 entradas + terminador = 378 bytes). */\n"
         "const u8 gTypeEffectiveness[378] =" % MARKER, 1),
        # Fada defendendo: 1 linha em cada bloco atacante.
        ("    TYPE_FIRE, TYPE_STEEL, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_WATER, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,",
         "    TYPE_FIRE, TYPE_STEEL, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_FIRE, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_WATER, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,", 1),
        ("    TYPE_FIGHTING, TYPE_STEEL, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_POISON, TYPE_GRASS, TYPE_MUL_SUPER_EFFECTIVE,",
         "    TYPE_FIGHTING, TYPE_STEEL, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_FIGHTING, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_POISON, TYPE_GRASS, TYPE_MUL_SUPER_EFFECTIVE,", 1),
        ("    TYPE_POISON, TYPE_STEEL, TYPE_MUL_NO_EFFECT,\n"
         "    TYPE_GROUND, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,",
         "    TYPE_POISON, TYPE_STEEL, TYPE_MUL_NO_EFFECT,\n"
         "    TYPE_POISON, TYPE_FAIRY, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_GROUND, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,", 1),
        ("    TYPE_BUG, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_ROCK, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,",
         "    TYPE_BUG, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_BUG, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_ROCK, TYPE_FIRE, TYPE_MUL_SUPER_EFFECTIVE,", 1),
        ("    TYPE_DARK, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_STEEL, TYPE_FIRE, TYPE_MUL_NOT_EFFECTIVE,",
         "    TYPE_DARK, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_DARK, TYPE_FAIRY, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_STEEL, TYPE_FIRE, TYPE_MUL_NOT_EFFECTIVE,", 1),
        ("    TYPE_DRAGON, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_DARK, TYPE_FIGHTING, TYPE_MUL_NOT_EFFECTIVE,",
         "    TYPE_DRAGON, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_DRAGON, TYPE_FAIRY, TYPE_MUL_NO_EFFECT,\n"
         "    TYPE_DARK, TYPE_FIGHTING, TYPE_MUL_NOT_EFFECTIVE,", 1),
        ("    TYPE_STEEL, TYPE_ROCK, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_STEEL, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,",
         "    TYPE_STEEL, TYPE_ROCK, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_STEEL, TYPE_FAIRY, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_STEEL, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,", 1),
        # Fada atacando: bloco novo apos o bloco de Aco.
        ("    TYPE_STEEL, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_FORESIGHT, TYPE_FORESIGHT, TYPE_MUL_NO_EFFECT,",
         "    TYPE_STEEL, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_FAIRY, TYPE_DRAGON, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_FAIRY, TYPE_FIGHTING, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_FAIRY, TYPE_DARK, TYPE_MUL_SUPER_EFFECTIVE,\n"
         "    TYPE_FAIRY, TYPE_FIRE, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_FAIRY, TYPE_WATER, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_FAIRY, TYPE_GRASS, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_FAIRY, TYPE_STEEL, TYPE_MUL_NOT_EFFECTIVE,\n"
         "    TYPE_FORESIGHT, TYPE_FORESIGHT, TYPE_MUL_NO_EFFECT,", 1),
        ("    [TYPE_MYSTERY] = _(\"???\"),",
         "    [TYPE_FAIRY] = _(\"FADA\"),", 1),
    ],
    "include/battle_main.h": [
        ("extern const u8 gTypeEffectiveness[336];",
         "extern const u8 gTypeEffectiveness[378]; /* %s: F1 da 1.9 - "
         "378 bytes (125 entradas + terminador). */" % MARKER, 1),
    ],
    "src/battle_message.c": [
        ("    [TYPE_MYSTERY]  = _(\"um golpe ???\"),",
         "    [TYPE_FAIRY]  = _(\"um golpe Fada\"), /* %s: F1 da 1.9 */"
         % MARKER, 1),
    ],
    "src/pokemon_summary_screen.c": [
        ("static const union AnimCmd sSpriteAnim_TypeMystery[] = {\n"
         "    ANIMCMD_FRAME(TYPE_MYSTERY * 8, 0, FALSE, FALSE),",
         "/* %s: F1 da 1.9 - icone do tipo Fada (quadro 9 * 8 = 72). */\n"
         "static const union AnimCmd sSpriteAnim_TypeFairy[] = {\n"
         "    ANIMCMD_FRAME(TYPE_FAIRY * 8, 0, FALSE, FALSE),"
         % MARKER, 1),
        ("    sSpriteAnim_TypeMystery,",
         "    sSpriteAnim_TypeFairy,", 1),
        ("    [TYPE_MYSTERY] = 15,",
         "    [TYPE_FAIRY] = 15,", 1),
        # Ovo: esconde os icones (opcao B, DESIGN §6).
        ("        SetTypeSpritePosAndPal(TYPE_MYSTERY, 120, 48, SPRITE_ARR_ID_TYPE);\n"
         "        SetSpriteInvisibility(SPRITE_ARR_ID_TYPE + 1, TRUE);",
         "        SetSpriteInvisibility(SPRITE_ARR_ID_TYPE, TRUE);\n"
         "        SetSpriteInvisibility(SPRITE_ARR_ID_TYPE + 1, TRUE);", 1),
        ("                    if (type >= TYPE_MYSTERY)",
         "                    if (type >= TYPE_FAIRY)", 1),
    ],
    "src/pokedex.c": [
        ("    [TYPE_MYSTERY] = TYPE_ICON_PAL_NUM_2,",
         "    [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_2, /* %s: F1 da 1.9 - "
         "pal 15 (move_types_3.pal, a rosa). */" % MARKER, 1),
        # F-05: apaga o #ifdef que duplicaria [TYPE_FAIRY] com pal 14.
        ("    #ifdef TYPE_FAIRY\n"
         "    [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_1, //based on battle_engine\n"
         "    #endif\n",
         "", 1),
        # SPECIES_NONE: esconde os icones (opcao B, DESIGN §6).
        ("    if (species == SPECIES_NONE)\n"
         "        type1 = type2 = TYPE_MYSTERY;",
         "    if (species == SPECIES_NONE)\n"
         "    {\n"
         "        SetSpriteInvisibility(0, TRUE);\n"
         "        SetSpriteInvisibility(1, TRUE);\n"
         "        return;\n"
         "    }", 1),
        # Busca da Dex: insercao (+1) — nao havia entrada Mystery.
        ("    {gText_DexEmptyString, gTypeNames[TYPE_STEEL]},\n"
         "    {gText_DexEmptyString, gTypeNames[TYPE_FIRE]},",
         "    {gText_DexEmptyString, gTypeNames[TYPE_STEEL]},\n"
         "    {gText_DexEmptyString, gTypeNames[TYPE_FAIRY]},\n"
         "    {gText_DexEmptyString, gTypeNames[TYPE_FIRE]},", 1),
        ("    TYPE_STEEL,\n"
         "    TYPE_FIRE,",
         "    TYPE_STEEL,\n"
         "    TYPE_FAIRY,\n"
         "    TYPE_FIRE,", 1),
    ],
    "src/pokedex_plus_hgss.c": [
        ("    [TYPE_MYSTERY] = TYPE_ICON_PAL_NUM_2,",
         "    [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_2, /* %s: F1 da 1.9 - "
         "pal 15 (move_types_3.pal, a rosa). */" % MARKER, 1),
        ("    #ifdef TYPE_FAIRY\n"
         "    [TYPE_FAIRY] = TYPE_ICON_PAL_NUM_1, //based on battle_engine\n"
         "    #endif\n",
         "", 1),
        ("    if (species == SPECIES_NONE)\n"
         "        type1 = type2 = TYPE_MYSTERY;",
         "    if (species == SPECIES_NONE)\n"
         "    {\n"
         "        SetSpriteInvisibility(0, TRUE);\n"
         "        SetSpriteInvisibility(1, TRUE);\n"
         "        return;\n"
         "    }", 1),
        # Busca: desembrulha a entrada Fada e redimensiona as tabelas.
        ("static const struct SearchOptionText sDexSearchTypeOptions[NUMBER_OF_MON_TYPES + 1] = // + 2 for \"None\" and terminator, - 1 for Mystery",
         "static const struct SearchOptionText sDexSearchTypeOptions[NUMBER_OF_MON_TYPES + 2] = // + 2 for \"None\" and terminator",
         1),
        ("    #ifdef BATTLE_ENGINE\n"
         "    {gText_DexEmptyString, gTypeNames[TYPE_FAIRY]},\n"
         "    #endif",
         "    {gText_DexEmptyString, gTypeNames[TYPE_FAIRY]},", 1),
        ("static const u8 sDexSearchTypeIds[NUMBER_OF_MON_TYPES] =",
         "static const u8 sDexSearchTypeIds[NUMBER_OF_MON_TYPES + 1] =",
         1),
        ("    #ifdef BATTLE_ENGINE\n"
         "    TYPE_FAIRY,\n"
         "    #endif",
         "    TYPE_FAIRY,", 1),
    ],
    "graphics_file_rules.mk": [
        ("types := normal fight flying poison ground rock bug ghost steel mystery fire water grass electric psychic ice dragon dark",
         "types := normal fight flying poison ground rock bug ghost steel fairy fire water grass electric psychic ice dragon dark # %s: F1 da 1.9 - `mystery` -> `fairy` no slot 9."
         % MARKER, 1),
    ],
    "src/menu.c": [
        ("    [TYPE_MYSTERY + 1]  = { 32, 12, 0xA4 },",
         "    [TYPE_FAIRY + 1]  = { 32, 12, 0xA4 }, /* %s: F1 da 1.9 - "
         "mesmo offset; o icone 32x12 e o FADA em menu_info.png. */"
         % MARKER, 1),
    ],
    "src/data/union_room.h": [
        ("static const struct ListMenuItem sTradingBoardTypes[NUMBER_OF_MON_TYPES] = {",
         "static const struct ListMenuItem sTradingBoardTypes[NUMBER_OF_MON_TYPES + 1] = { /* %s: F1 da 1.9 - +1 para a Fada (o Exit continua 18). */"
         % MARKER, 1),
        ("    { gTypeNames[TYPE_DARK],     TYPE_DARK           },\n"
         "    { sText_Exit,                NUMBER_OF_MON_TYPES }",
         "    { gTypeNames[TYPE_DARK],     TYPE_DARK           },\n"
         "    { gTypeNames[TYPE_FAIRY],    TYPE_FAIRY          },\n"
         "    { sText_Exit,                NUMBER_OF_MON_TYPES }", 1),
    ],
}


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


# ------------------------------------------------------------- PNG ---
def png_chunks(data):
    """Lista de (tipo, dados) dos chunks de um PNG, sem o IEND."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail("PNG sem assinatura valida")
    chunks = []
    pos = 8
    while pos < len(data):
        if pos + 8 > len(data):
            fail("PNG truncado")
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + ln]
        if len(payload) != ln or pos + 12 + ln > len(data):
            fail("PNG truncado no chunk %r" % typ)
        crc = struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0]
        if (zlib.crc32(typ + payload) & 0xFFFFFFFF) != crc:
            fail("CRC invalido no chunk %r" % typ)
        if typ == b"IEND":
            break
        chunks.append((typ, payload))
        pos += 12 + ln
    return chunks


def png_pixels(data):
    """Decodifica um PNG paletizado 8-bit nao-entrelaçado.
    Devolve (largura, altura, paleta, pixels) com pixels[y][x]."""
    chunks = png_chunks(data)
    ihdr = None
    plte = None
    idat = b""
    for typ, payload in chunks:
        if typ == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", payload)
        elif typ == b"PLTE":
            plte = payload
        elif typ == b"IDAT":
            idat += payload
    if ihdr is None or plte is None:
        fail("PNG sem IHDR ou PLTE")
    w, h, depth, ctype, _cm, _fm, interlace = ihdr
    if depth != 8 or ctype != 3 or interlace != 0:
        fail("PNG inesperado: bit depth %d, color type %d, interlace %d "
             "(esperava 8/3/0)" % (depth, ctype, interlace))
    raw = zlib.decompress(idat)
    stride = w + 1
    if len(raw) != h * stride:
        fail("IDAT com %d bytes (esperava %d)" % (len(raw), h * stride))
    pixels = []
    prev = bytearray(w)
    for y in range(h):
        f = raw[y * stride]
        row = bytearray(raw[y * stride + 1:(y + 1) * stride])
        if f == 0:
            pass
        elif f == 1:
            for x in range(1, w):
                row[x] = (row[x] + row[x - 1]) & 0xFF
        elif f == 2:
            for x in range(w):
                row[x] = (row[x] + prev[x]) & 0xFF
        elif f == 3:
            for x in range(w):
                a = row[x - 1] if x else 0
                row[x] = (row[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif f == 4:
            for x in range(w):
                a = row[x - 1] if x else 0
                b = prev[x]
                c = prev[x - 1] if x else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[x] = (row[x] + pr) & 0xFF
        else:
            fail("filtro PNG %d nao suportado" % f)
        pixels.append(row)
        prev = row
    return w, h, plte, pixels


def png_encode(w, h, plte, pixels, extra_chunks):
    """Reconstroi o PNG com filtro 0 em todas as linhas, preservando
    os chunks nao-IDAT (IHDR/sRGB/PLTE) byte a byte."""
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += pixels[y]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, payload):
        return (struct.pack(">I", len(payload)) + typ + payload
                + struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF))

    out = bytearray(b"\x89PNG\r\n\x1a\n")
    for typ, payload in extra_chunks:
        out += chunk(typ, payload)
    out += chunk(b"IDAT", comp)
    out += chunk(b"IEND", b"")
    return bytes(out)


def read_tiles(pixels):
    """Le os 8 tiles do icone (0xA4-0xA7 + 0xB4-0xB7) como {n: linhas}."""
    tiles = {}
    for n in TILE_NUMS:
        tx, ty = (n % 16) * 8, (n // 16) * 8
        tiles[n] = ["".join("%x" % pixels[ty + r][tx + c] for c in range(8))
                    for r in range(8)]
    return tiles


def write_tiles(pixels, tiles):
    """Escreve os 8 tiles nos pixels (copia profunda)."""
    out = [bytearray(row) for row in pixels]
    for n, rows in tiles.items():
        tx, ty = (n % 16) * 8, (n // 16) * 8
        for r in range(8):
            for c in range(8):
                out[ty + r][tx + c] = int(rows[r][c], 16)
    return out


def menu_info_state(repo):
    """'pendente' | 'aplicado' | 'conflito' para menu_info.png."""
    path = repo + "/" + MENU_INFO_REL
    try:
        data = read_bytes(path)
    except OSError:
        fail("arquivo nao existe: %s" % path)
    _w, _h, _plte, pixels = png_pixels(data)
    tiles = read_tiles(pixels)
    if tiles == NEW_TILES:
        return "aplicado", data
    if tiles == OLD_TILES:
        return "pendente", data
    return "conflito", data


# -------------------------------------------------------------- main ---
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--fairy-png", default=DEFAULT_FAIRY_PNG,
                    help="PNG 32x16 da Fada (padrao: lote 2)")
    args = ap.parse_args()
    repo = args.repo

    # --- precondicoes: arquivos de texto ---
    texts = {}
    for rel in EDITS:
        path = repo + "/" + rel
        try:
            raw = read_bytes(path)
        except OSError:
            fail("arquivo nao existe: %s" % path)
        if b"\r\n" in raw:
            fail("%s tem CRLF; esperava LF" % rel)
        try:
            texts[rel] = raw.decode("utf-8")
        except UnicodeDecodeError:
            fail("%s nao e UTF-8" % rel)

    # --- precondicoes: PNG fonte da Fada ---
    try:
        fairy_src = read_bytes(args.fairy_png)
    except OSError:
        fail("PNG da Fada nao encontrado: %s" % args.fairy_png)
    if sha256_bytes(fairy_src) != FAIRY_PNG_SHA:
        fail("SHA-256 do fairy.png difere do esperado %s..."
             % FAIRY_PNG_SHA[:12])

    # --- estado atual ---
    marker_counts = {rel: texts[rel].count(MARKER) for rel in EDITS}
    old_ok = {}   # todos os textos antigos presentes (1x cada)?
    new_ok = {}   # todos os textos novos presentes?
    for rel, edits in EDITS.items():
        text = texts[rel]
        old_ok[rel] = all(text.count(old) == n for old, _new, n in edits)
        new_ok[rel] = all(
            (new == "" or text.count(new) == 1)
            for _old, new, _n in edits)
    fairy_dst = repo + "/" + FAIRY_DST_REL
    fairy_state = "ausente"
    if os.path.exists(fairy_dst):
        _fsh = sha256_bytes(read_bytes(fairy_dst))
        # Montagem 1.9: o passo 221 (icone Fada rosa) troca o fairy.png
        # pelo rosa vivo (SHA abaixo, payload do apply_icone_fada_trofeu_19).
        fairy_state = ("aplicado" if _fsh == FAIRY_PNG_SHA else
                       "sucessor" if _fsh == "c6f0ffe1e4fac13daabd0af06c716cfa132832c5654bb75523a3afecab753d5f"
                       else "conflito")
    menu_state, menu_data = menu_info_state(repo)

    all_applied = (all(c == 1 for c in marker_counts.values())
                   and all(new_ok.values())
                   and all(text.count(old) == 0
                           for rel, edits in EDITS.items()
                           for old, _new, _n in edits
                           for text in (texts[rel],))
                   and fairy_state == "aplicado"
                   and menu_state == "aplicado")
    all_pending = (all(c == 0 for c in marker_counts.values())
                   and all(old_ok.values())
                   and fairy_state == "ausente"
                   and menu_state == "pendente")
    # Frente1: passos posteriores da 1.9 editam arquivos da F1 --
    # D-19-001 corrige a tabela (378 -> 372, remove Fire->Fada) em
    # battle_main.c/.h e D-19-018 poe "um golpe FADA" em
    # battle_message.c. Aceitar esse estado sucessor assinado pelos
    # dois marcadores, exigindo os demais arquivos exatos.
    _succ_files = {"src/battle_main.c", "include/battle_main.h",
                   "src/battle_message.c"}
    successor_applied = (
        all(c == 1 for c in marker_counts.values())
        and fairy_state in ("aplicado", "sucessor") and menu_state == "aplicado"
        and "EDU_FIX_D19001_19" in texts["src/battle_main.c"]
        and "gTypeEffectiveness[372]" in texts["src/battle_main.c"]
        and "gTypeEffectiveness[372]" in texts["include/battle_main.h"]
        and "EDU_FIX_D19018_19" in texts["src/battle_message.c"]
        and all(new_ok[rel] for rel in EDITS if rel not in _succ_files)
        and all(texts[rel].count(old) == 0
                for rel, edits in EDITS.items() if rel not in _succ_files
                for old, _new, _n in edits))
    if all_applied or successor_applied:
        print("SKIP: F1 ja aplicada (marcadores presentes, fairy.png "
              "instalado, icone 32x12 FADA)")
        return 0
    if not all_pending:
        # Diagnostico preciso do estado misto (fail-high, sem escrever).
        for rel in EDITS:
            if marker_counts[rel] not in (0, 1):
                fail("estado parcial: marcador ocorre %d vezes em %s"
                     % (marker_counts[rel], rel))
            if marker_counts[rel] == 1 and not new_ok[rel]:
                fail("estado parcial: marcador presente mas nem todos "
                     "os textos novos estao em %s" % rel)
            if marker_counts[rel] == 0 and not old_ok[rel]:
                fail("estado parcial: marcador ausente mas nem todos "
                     "os textos antigos estao em %s" % rel)
        if fairy_state == "conflito":
            fail("estado parcial: %s existe com SHA diferente do "
                 "esperado" % FAIRY_DST_REL)
        if menu_state == "conflito":
            fail("estado parcial: tiles 0xA4-0xB7 de menu_info.png nao "
                 "estao nem no estado `???` nem no estado FADA")
        if fairy_state == "aplicado" or menu_state == "aplicado":
            fail("estado parcial: parte da arte ja aplicada sem os "
                 "textos (fairy=%s, menu_info=%s)"
                 % (fairy_state, menu_state))
        fail("estado parcial nao diagnosticado (marcadores=%s)"
             % marker_counts)

    n_edits = sum(len(v) for v in EDITS.values())
    print("arquivos de texto: %d (%d edicoes)" % (len(EDITS), n_edits))
    print("arte: %s -> %s (SHA %s...)"
          % (args.fairy_png, FAIRY_DST_REL, FAIRY_PNG_SHA[:12]))
    print("arte: %s tiles 0xA4-0xB7 `???` -> FADA 32x12" % MENU_INFO_REL)
    print("sha256 antes (menu_info.png): %s" % sha256_bytes(menu_data))
    if args.check:
        print("CHECK: pendente (marcadores ausentes, textos antigos)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (textos), com registro de posicoes p/ round-trip ---
    new_texts = {}
    ops = {}  # rel -> [(pos, old, new), ...] na ordem aplicada
    for rel, edits in EDITS.items():
        text = texts[rel]
        rel_ops = []
        for old, new, n in edits:
            if text.count(old) != n:
                fail("auto-verificacao: ancora em %s ocorre %d vezes "
                     "(esperava %d)" % (rel, text.count(old), n))
            pos = text.index(old)
            text = text[:pos] + new + text[pos + len(old):]
            rel_ops.append((pos, old, new))
        new_texts[rel] = text
        ops[rel] = rel_ops

    # --- auto-verificacao dos textos antes de escrever ---
    for rel, edits in EDITS.items():
        text = new_texts[rel]
        if text.count(MARKER) != 1:
            fail("auto-verificacao: marcador != 1 em %s" % rel)
        for old, new, _n in edits:
            if new != "" and text.count(new) != 1:
                fail("auto-verificacao: texto novo != 1 em %s" % rel)
            if text.count(old) != 0:
                fail("auto-verificacao: texto antigo restou em %s" % rel)
    # Round-trip: reverter as edicoes (ordem inversa, nas posicoes
    # registradas) reproduz o original byte a byte.
    for rel, edits in EDITS.items():
        rt = new_texts[rel]
        for pos, old, new in reversed(ops[rel]):
            if new == "":
                rt = rt[:pos] + old + rt[pos:]
            else:
                if rt[pos:pos + len(new)] != new:
                    fail("auto-verificacao: round-trip, texto novo "
                         "fora da posicao em %s" % rel)
                rt = rt[:pos] + old + rt[pos + len(new):]
        if rt != texts[rel]:
            fail("auto-verificacao: round-trip nao reproduz o original "
                 "em %s" % rel)

    # --- aplicacao (PNG): menu_info.png ---
    w, h, plte, pixels = png_pixels(menu_data)
    if (w, h) != (128, 128):
        fail("menu_info.png com tamanho %dx%d (esperava 128x128)"
             % (w, h))
    if read_tiles(pixels) != OLD_TILES:
        fail("auto-verificacao: tiles 0xA4-0xB7 mudaram durante a "
             "aplicacao")
    new_pixels = write_tiles(pixels, NEW_TILES)
    chunks = png_chunks(menu_data)
    extra = [(t, p) for t, p in chunks if t != b"IDAT"]
    new_menu = png_encode(w, h, plte, new_pixels, extra)
    # Verifica o PNG re-escrito antes de gravar: mesmos pixels fora
    # dos 8 tiles, tiles novos exatos, mesma paleta.
    _w2, _h2, plte2, pixels2 = png_pixels(new_menu)
    if plte2 != plte:
        fail("auto-verificacao: paleta de menu_info.png mudou")
    if read_tiles(pixels2) != NEW_TILES:
        fail("auto-verificacao: tiles novos nao conferem apos "
             "re-escrita")
    for y in range(h):
        for x in range(w):
            tx = (x // 8) + (y // 8) * 16
            if tx in TILE_NUMS:
                continue
            if pixels2[y][x] != pixels[y][x]:
                fail("auto-verificacao: pixel fora dos 8 tiles mudou "
                     "(%d,%d)" % (x, y))

    # --- escrita ---
    for rel, text in new_texts.items():
        with open(repo + "/" + rel, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    with open(fairy_dst, "wb") as f:
        f.write(fairy_src)
    with open(repo + "/" + MENU_INFO_REL, "wb") as f:
        f.write(new_menu)
    print("sha256 depois (menu_info.png): %s" % sha256_bytes(new_menu))
    print("APLICADO: F1 da 1.9 — nucleo do tipo Fada (%d arquivos de "
          "texto + fairy.png + menu_info.png)" % len(EDITS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
