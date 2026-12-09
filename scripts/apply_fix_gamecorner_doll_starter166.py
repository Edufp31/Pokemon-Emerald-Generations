#!/usr/bin/env python3
"""
apply_fix_gamecorner_doll_starter166.py - 1.7 (ex-1.6.6): boneco do
inicial no GameCorner de Mauville (opcao B, hibrida, decisao do
Eduardo 2026-12-09 16:49 BRT).

CAUSA RAIZ (mesmo padrao da Rota 103, ja diagnosticado la — ver
apply_fix_rival_route103_starter165.py):
`VAR_STARTER_MON` nao vale mais 0-2. Com os 9 iniciais, vale o indice
absoluto 0-8 (src/starter_choose.c:209-222 — 0=Bulbasaur, 1=Charmander,
2=Squirtle, 3=Chikorita, 4=Cyndaquil, 5=Totodile, 6=Treecko, 7=Torchic,
8=Mudkip; confirmado em src/battle_setup.c:910). O script da menina
do GameCorner (data/maps/MauvilleCity_GameCorner/scripts.inc:483-537)
e logica vanilla nunca adaptada: `switch VAR_STARTER_MON` com so
`case 0/1/2`. Dois problemas, nao um:
  (a) com inicial 3-8 nenhum case casa e a execucao cai no `end` sem
      `releaseall`/`closemessage` — a menina nao entrega nada e o
      dialogo nao fecha direito;
  (b) os cases 0/1/2 estao ERRADOS, nao so insuficientes: com o
      indice absoluto, case 0 (Bulbasaur) entrega o boneco TREECKO,
      case 1 (Charmander) o TORCHIC e case 2 (Squirtle) o MUDKIP.
      (A investigacao em OPCOES-BONECO.md documentou so o
      fall-through de 3-8; o erro de mapeamento 0-2 foi achado aqui.)
O conserto REAPONTA 0/1/2 e acrescenta 3-8, como o fix do Birch Lab
fez com as trocas.

O QUE ESTE SCRIPT FAZ (16 caminhos, 12 de texto + 4 assets):
- GameCorner/scripts.inc: switch com cases 0-8 (0=Bulbasaur,
  1=Charmander, 2=Squirtle, 3=Chikorita, 4=Cyndaquil, 5=Totodile,
  6=Treecko, 7=Torchic, 8=Mudkip) + 6 blocos Give novos (Bulbasaur,
  Charmander, Squirtle, Chikorita, Cyndaquil, Totodile), no formato
  exato dos 3 existentes (bufferdecorationname -> checkdecorspace ->
  "Aqui esta!" -> givedecoration -> setflag FLAG_RECEIVED_STARTER_DOLL
  -> goto ReceivedStarterDoll). Fluxo pos-batalha intacto.
- Johto (Chikorita/Cyndaquil/Totodile): SO script — os 3 bonecos ja
  existem completos (DECOR_CHIKORITA_DOLL 81, DECOR_CYNDAQUIL_DOLL 80,
  DECOR_TOTODILE_DOLL 82; vendidos na Battle Frontier por 40 BP).
- Squirtle: constante + entradas + script — o sprite ja existe
  (unused_squirtle_doll.png, 16x16, pal npc_1; OBJ_EVENT_GFX_
  UNUSED_SQUIRTLE_DOLL 78 com gfx_info completa). Nao cria gfx novo.
- Kanto (Bulbasaur/Charmander): completo — constante + entradas +
  script + 2 PNGs 16x16 + 2 .pal, com a arte do Gemini convertida
  (convert_dolls_v2.py; ver abaixo).

NOMES (limite do campo medido): `struct Decoration` tem
`u8 name[16]` (include/decoration.h:43-52) — no maximo 15 caracteres
+ `\\0`. "BONECO SQUIRTLE" tem 15 (cabe exato). "BONECO BULBASAUR"
tem 16 e "BONECO CHARMANDER" tem 17 — NAO cabem; truncados para
"BONECO BULBASAU" e "BONECO CHARMAN" (15 cada, especie com 8
letras), no padrao dos existentes ("BONECO CHIKORIT", "BONECO
CYNDAQUI", 15). ("BONECO CHARMANDE" teria 16 e estouraria o campo
em 1 byte — pego na verificacao; o build falharia com
"initializer-string for array of chars is too long".) Preco 3000 e
shape 1x1, iguais aos outros 3 bonecos de inicial (Treecko/Torchic/
Mudkip e Chikorita/Cyndaquil/Totodile).

PALETAS PROPRIAS (por que nao reutilizar um slot NPC_1..4):
- A v1 do conversor mapeava para os slots fixos e foi REJEITADA na
  conferencia visual: nenhum slot tem o teal do Bulbasaur nem o
  laranja do Charmander (Bulbasaur saia com o corpo CINZA, distancia
  media 66,3; Charmander amarelo, media 45,0).
- Paletas customizadas SAO possiveis sem criar PALSLOT novo (os
  slots 12-15 sao de field effects/interface): `CreateObjectGraphics
  Sprite` (decoration.c:2044,2123) carrega a paleta POR TAG
  (`LoadObjectEventPalette` -> `LoadSpritePalette`, primeiro slot
  livre). O campo `paletteSlot` do gfx_info so alimenta o mapa de
  reflexo (irrelevante em base secreta) e o conjunto padrao do load
  do mapa. Precedente no pin: Mewtwo/Jirachi/Celebi (tags 0x1124-
  0x112E, `.paletteSlot = PALSLOT_NPC_SPECIAL`, reflexao NONE).
- Novas tags: 0x1136 (Bulbasaur) e 0x1137 (Charmander) — livres
  (apos DEOXYS_SPEED 0x1135; 0x1150+ sao das bolas). Novos .pal em
  graphics/object_events/palettes/ (JASC-PAL, 16 cores), INCBINs em
  object_event_graphics.h, entradas em sObjectEventSpritePalettes[].
- A v3 do conversor (posterizacao MEDIANCUT antes do resize) foi
  tentada e REJEITADA: achata os gradientes mas apaga as cores raras
  e salientes (o olho branco do Bulbasaur some; a chama vermelha do
  Charmander vira laranja). A v2 (paleta derivada do sprite, sem
  posterizar) e a final: Bulbasaur media 14,2 / max 66,1; Charmander
  media 12,6 / max 57,0; cores certas (teal e laranja). Ressalva:
  a forma e mais mole que a dos bonecos oficiais (arte-fonte e um
  render 3D suave, nao pixel art desenhada a mao); o boneco e
  reconhecivel pela cor + forma + contexto (a menina acabou de dizer
  qual boneco entregou). Se o Eduardo quiser pixel art nitida, o
  artista precisa redesenhar em 16x16 — nao e bloqueador da 1.7.

IDS RESERVADOS (medidos na arvore-base):
- DECOR_SQUIRTLE_DOLL 121, DECOR_BULBASAUR_DOLL 122,
  DECOR_CHARMANDER_DOLL 123; NUM_DECORATIONS 120 -> 123 (ultimo
  DECOR_REGISTEEL_DOLL 120).
- OBJ_EVENT_GFX_BULBASAUR_DOLL 260, OBJ_EVENT_GFX_CHARMANDER_DOLL
  261 (apos ESPEON 259; NUM_OBJ_EVENT_GFX 300; ids dinamicos so a
  partir de OBJ_EVENT_GFX_VARS 301).

PRE-CONDICAO (fail-high): cada arquivo de texto tem que ter md5
ANTES (sem conserto) ou md5 DEPOIS (conserto aplicado), e cada
ancora ANTES tem que ocorrer exatamente 1x. Qualquer outro conteudo
aborta sem escrever nada. Os 4 assets-fonte tem md5 fixo (a arte do
Gemini nao pode ter mudado) e sao validados (PNG 16x16 modo P,
PLTE de 48 bytes byte-identica ao .pal JASC-PAL de 16 cores) antes
de qualquer escrita. Se ja estiver aplicado, e no-op (exit 0).

Suporta:
  - --check: verifica se tudo ja esta aplicado (exit 0) ou lista o
    que falta/difere (exit 1).
  - --dry-run: mostra o que seria feito sem escrever nada.
  - Aplicacao padrao: pre-valida tudo ANTES de escrever qualquer
    coisa, escreve e confere o md5 pos-escrita de cada arquivo.
- Idempotente: segunda execucao e no-op (exit 0).
- 12 arquivos de texto + 4 assets. Nenhum outro arquivo tocado.
"""

from __future__ import annotations

import argparse
import hashlib
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_ASSETS = HERE / "fix-iniciais-166" / "gamecorner"

# ---------------------------------------------------------------- textos

GC_SWITCH_BEFORE = (
    "\tswitch VAR_STARTER_MON\n"
    "\tcase 0, MauvilleCity_GameCorner_EventScript_GiveTreeckoDoll\n"
    "\tcase 1, MauvilleCity_GameCorner_EventScript_GiveTorchicDoll\n"
    "\tcase 2, MauvilleCity_GameCorner_EventScript_GiveMudkipDoll\n"
    "\tend\n"
)
GC_SWITCH_AFTER = (
    "\tswitch VAR_STARTER_MON\n"
    "\tcase 0, MauvilleCity_GameCorner_EventScript_GiveBulbasaurDoll\n"
    "\tcase 1, MauvilleCity_GameCorner_EventScript_GiveCharmanderDoll\n"
    "\tcase 2, MauvilleCity_GameCorner_EventScript_GiveSquirtleDoll\n"
    "\tcase 3, MauvilleCity_GameCorner_EventScript_GiveChikoritaDoll\n"
    "\tcase 4, MauvilleCity_GameCorner_EventScript_GiveCyndaquilDoll\n"
    "\tcase 5, MauvilleCity_GameCorner_EventScript_GiveTotodileDoll\n"
    "\tcase 6, MauvilleCity_GameCorner_EventScript_GiveTreeckoDoll\n"
    "\tcase 7, MauvilleCity_GameCorner_EventScript_GiveTorchicDoll\n"
    "\tcase 8, MauvilleCity_GameCorner_EventScript_GiveMudkipDoll\n"
    "\tend\n"
)


def _give_block(species: str, decor: str) -> str:
    return (
        f"MauvilleCity_GameCorner_EventScript_Give{species}Doll::\n"
        f"\tbufferdecorationname STR_VAR_2, {decor}\n"
        f"\tcheckdecorspace {decor}\n"
        "\tgoto_if_eq VAR_RESULT, FALSE, "
        "MauvilleCity_GameCorner_EventScript_NoRoomForStarterDoll\n"
        "\tmsgbox MauvilleCity_GameCorner_Text_HereYouGo2, MSGBOX_DEFAULT\n"
        f"\tgivedecoration {decor}\n"
        "\tsetflag FLAG_RECEIVED_STARTER_DOLL\n"
        "\tgoto MauvilleCity_GameCorner_EventScript_ReceivedStarterDoll\n"
        "\tend\n"
        "\n"
    )


GC_GIVE_BEFORE = "MauvilleCity_GameCorner_EventScript_GiveTreeckoDoll::\n"
GC_GIVE_AFTER = "".join((
    _give_block("Bulbasaur", "DECOR_BULBASAUR_DOLL"),
    _give_block("Charmander", "DECOR_CHARMANDER_DOLL"),
    _give_block("Squirtle", "DECOR_SQUIRTLE_DOLL"),
    _give_block("Chikorita", "DECOR_CHIKORITA_DOLL"),
    _give_block("Cyndaquil", "DECOR_CYNDAQUIL_DOLL"),
    _give_block("Totodile", "DECOR_TOTODILE_DOLL"),
    GC_GIVE_BEFORE,
))

DECOR_H_BEFORE = (
    "#define DECOR_REGISTEEL_DOLL   120\n"
    "#define NUM_DECORATIONS DECOR_REGISTEEL_DOLL\n"
)
DECOR_H_AFTER = (
    "#define DECOR_REGISTEEL_DOLL   120\n"
    "#define DECOR_SQUIRTLE_DOLL    121\n"
    "#define DECOR_BULBASAUR_DOLL   122\n"
    "#define DECOR_CHARMANDER_DOLL  123\n"
    "#define NUM_DECORATIONS DECOR_CHARMANDER_DOLL\n"
)

TILES_BEFORE = (
    "const u16 DecorGfx_REGISTEEL_DOLL[] = {\n"
    "    OBJ_EVENT_GFX_BIG_REGISTEEL_DOLL\n"
    "};\n"
)
TILES_AFTER = TILES_BEFORE + (
    "\n"
    "const u16 DecorGfx_SQUIRTLE_DOLL[] = {\n"
    "    OBJ_EVENT_GFX_UNUSED_SQUIRTLE_DOLL\n"
    "};\n"
    "\n"
    "const u16 DecorGfx_BULBASAUR_DOLL[] = {\n"
    "    OBJ_EVENT_GFX_BULBASAUR_DOLL\n"
    "};\n"
    "\n"
    "const u16 DecorGfx_CHARMANDER_DOLL[] = {\n"
    "    OBJ_EVENT_GFX_CHARMANDER_DOLL\n"
    "};\n"
)


def _header_entry(decor: str, name: str, last: bool = False) -> str:
    close = "    }\n" if last else "    },\n"
    return (
        f"    [{decor}] =\n"
        "    {\n"
        f"        .id = {decor},\n"
        f"        .name = _(\"{name}\"),\n"
        "        .permission = DECORPERM_SPRITE,\n"
        "        .shape = DECORSHAPE_1x1,\n"
        "        .category = DECORCAT_DOLL,\n"
        "        .price = 3000,\n"
        f"        .description = DecorDesc_{decor[6:]},\n"
        f"        .tiles = DecorGfx_{decor[6:]},\n"
        + close
    )


HEADER_BEFORE = (
    "        .tiles = DecorGfx_REGISTEEL_DOLL,\n"
    "    }\n"
    "};\n"
)
HEADER_AFTER = (
    "        .tiles = DecorGfx_REGISTEEL_DOLL,\n"
    "    },\n"
    "\n"
    + _header_entry("DECOR_SQUIRTLE_DOLL", "BONECO SQUIRTLE")
    + "\n"
    + _header_entry("DECOR_BULBASAUR_DOLL", "BONECO BULBASAU")
    + "\n"
    + _header_entry("DECOR_CHARMANDER_DOLL", "BONECO CHARMAN", last=True)
    + "};\n"
)


def _desc_entry(species: str) -> str:
    upper = species.upper()
    return (
        f"const u8 DecorDesc_{upper}_DOLL[] = _(\n"
        f"    \"Um boneco de {upper}.\\n\"\n"
        "    \"Coloque-o em um tapete\\n\"\n"
        "    \"ou em uma mesa.\");\n"
    )


DESC_BEFORE = (
    "const u8 DecorDesc_REGISTEEL_DOLL[] = _(\n"
    "    \"Um boneco grande.\\n\"\n"
    "    \"Coloque-o em um tapete\\n\"\n"
    "    \"ou em uma mesa.\");\n"
)
DESC_AFTER = DESC_BEFORE + (
    "\n"
    + _desc_entry("Squirtle")
    + "\n"
    + _desc_entry("Bulbasaur")
    + "\n"
    + _desc_entry("Charmander")
)

ICON_BEFORE = (
    "    [DECOR_REGISTEEL_DOLL]  = {gDecorIcon_RegisteelDoll, "
    "gDecorIconPalette_RegisteelDoll}\n"
    "};\n"
)
ICON_AFTER = (
    "    [DECOR_REGISTEEL_DOLL]  = {gDecorIcon_RegisteelDoll, "
    "gDecorIconPalette_RegisteelDoll},\n"
    "    [DECOR_SQUIRTLE_DOLL]   = {NULL, NULL},\n"
    "    [DECOR_BULBASAUR_DOLL]  = {NULL, NULL},\n"
    "    [DECOR_CHARMANDER_DOLL] = {NULL, NULL}\n"
    "};\n"
)

EVOBJ_BEFORE = "#define OBJ_EVENT_GFX_ESPEON                     259\n"
EVOBJ_AFTER = EVOBJ_BEFORE + (
    "#define OBJ_EVENT_GFX_BULBASAUR_DOLL             260\n"
    "#define OBJ_EVENT_GFX_CHARMANDER_DOLL            261\n"
)

GFXH_PAL_BEFORE = (
    "const u16 gObjectEventPal_Npc4Reflection[] = INCBIN_U16("
    "\"graphics/object_events/palettes/npc_4_reflection.gbapal\");\n"
)
GFXH_PAL_AFTER = GFXH_PAL_BEFORE + (
    "const u16 gObjectEventPal_BulbasaurDoll[] = INCBIN_U16("
    "\"graphics/object_events/palettes/bulbasaur_doll.gbapal\");\n"
    "const u16 gObjectEventPal_CharmanderDoll[] = INCBIN_U16("
    "\"graphics/object_events/palettes/charmander_doll.gbapal\");\n"
)
GFXH_PIC_BEFORE = (
    "const u32 gObjectEventPic_MudkipDoll[] = INCBIN_U32("
    "\"graphics/object_events/pics/dolls/mudkip_doll.4bpp\");\n"
)
GFXH_PIC_AFTER = GFXH_PIC_BEFORE + (
    "const u32 gObjectEventPic_BulbasaurDoll[] = INCBIN_U32("
    "\"graphics/object_events/pics/dolls/bulbasaur_doll.4bpp\");\n"
    "const u32 gObjectEventPic_CharmanderDoll[] = INCBIN_U32("
    "\"graphics/object_events/pics/dolls/charmander_doll.4bpp\");\n"
)

PICTAB_BEFORE = (
    "static const struct SpriteFrameImage sPicTable_MudkipDoll[] = {\n"
    "    obj_frame_tiles(gObjectEventPic_MudkipDoll),\n"
    "};\n"
)
PICTAB_AFTER = PICTAB_BEFORE + (
    "\n"
    "static const struct SpriteFrameImage sPicTable_BulbasaurDoll[] = {\n"
    "    obj_frame_tiles(gObjectEventPic_BulbasaurDoll),\n"
    "};\n"
    "\n"
    "static const struct SpriteFrameImage sPicTable_CharmanderDoll[] = {\n"
    "    obj_frame_tiles(gObjectEventPic_CharmanderDoll),\n"
    "};\n"
)


def _gfx_info(species: str, tag: str) -> str:
    return (
        f"const struct ObjectEventGraphicsInfo "
        f"gObjectEventGraphicsInfo_{species}Doll = {{\n"
        "    .tileTag = TAG_NONE,\n"
        f"    .paletteTag = {tag},\n"
        "    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_NONE,\n"
        "    .size = 128,\n"
        "    .width = 16,\n"
        "    .height = 16,\n"
        "    .paletteSlot = PALSLOT_NPC_SPECIAL,\n"
        "    .shadowSize = SHADOW_SIZE_S,\n"
        "    .inanimate = TRUE,\n"
        "    .compressed = FALSE,\n"
        "    .tracks = TRACKS_NONE,\n"
        "    .oam = &gObjectEventBaseOam_16x16,\n"
        "    .subspriteTables = sOamTables_16x16,\n"
        "    .anims = sAnimTable_Inanimate,\n"
        f"    .images = sPicTable_{species}Doll,\n"
        "    .affineAnims = gDummySpriteAffineAnimTable,\n"
        "};\n"
    )


GFXINFO_BEFORE = (
    "const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_MudkipDoll = {\n"
    "    .tileTag = TAG_NONE,\n"
    "    .paletteTag = OBJ_EVENT_PAL_TAG_NPC_1,\n"
    "    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_NONE,\n"
    "    .size = 128,\n"
    "    .width = 16,\n"
    "    .height = 16,\n"
    "    .paletteSlot = PALSLOT_NPC_1,\n"
    "    .shadowSize = SHADOW_SIZE_S,\n"
    "    .inanimate = TRUE,\n"
    "    .compressed = FALSE,\n"
    "    .tracks = TRACKS_NONE,\n"
    "    .oam = &gObjectEventBaseOam_16x16,\n"
    "    .subspriteTables = sOamTables_16x16,\n"
    "    .anims = sAnimTable_Inanimate,\n"
    "    .images = sPicTable_MudkipDoll,\n"
    "    .affineAnims = gDummySpriteAffineAnimTable,\n"
    "};\n"
)
GFXINFO_AFTER = GFXINFO_BEFORE + (
    "\n"
    + _gfx_info("Bulbasaur", "OBJ_EVENT_PAL_TAG_BULBASAUR_DOLL")
    + "\n"
    + _gfx_info("Charmander", "OBJ_EVENT_PAL_TAG_CHARMANDER_DOLL")
)

PTR_EXT_BEFORE = (
    "extern const struct ObjectEventGraphicsInfo "
    "gObjectEventGraphicsInfo_MudkipDoll;\n"
)
PTR_EXT_AFTER = PTR_EXT_BEFORE + (
    "extern const struct ObjectEventGraphicsInfo "
    "gObjectEventGraphicsInfo_BulbasaurDoll;\n"
    "extern const struct ObjectEventGraphicsInfo "
    "gObjectEventGraphicsInfo_CharmanderDoll;\n"
)
PTR_TAB_BEFORE = (
    "    [OBJ_EVENT_GFX_ESPEON] =                   "
    "&gObjectEventGraphicsInfo_Espeon,\n"
)
PTR_TAB_AFTER = PTR_TAB_BEFORE + (
    "    [OBJ_EVENT_GFX_BULBASAUR_DOLL] =           "
    "&gObjectEventGraphicsInfo_BulbasaurDoll,\n"
    "    [OBJ_EVENT_GFX_CHARMANDER_DOLL] =          "
    "&gObjectEventGraphicsInfo_CharmanderDoll,\n"
)

MOV_TAG_BEFORE = (
    "#define OBJ_EVENT_PAL_TAG_DEOXYS_SPEED            0x1135\n"
)
MOV_TAG_AFTER = MOV_TAG_BEFORE + (
    "#define OBJ_EVENT_PAL_TAG_BULBASAUR_DOLL          0x1136\n"
    "#define OBJ_EVENT_PAL_TAG_CHARMANDER_DOLL         0x1137\n"
)
MOV_TAB_BEFORE = (
    "    {gObjectEventPal_CastformSnowy,         "
    "OBJ_EVENT_PAL_TAG_CASTFORM_SNOWY},\n"
)
MOV_TAB_AFTER = MOV_TAB_BEFORE + (
    "    {gObjectEventPal_BulbasaurDoll,         "
    "OBJ_EVENT_PAL_TAG_BULBASAUR_DOLL},\n"
    "    {gObjectEventPal_CharmanderDoll,        "
    "OBJ_EVENT_PAL_TAG_CHARMANDER_DOLL},\n"
)

# rel -> [(antes, depois), ...]
TEXT_EDITS: dict[str, list[tuple[str, str]]] = {
    "data/maps/MauvilleCity_GameCorner/scripts.inc": [
        (GC_SWITCH_BEFORE, GC_SWITCH_AFTER),
        (GC_GIVE_BEFORE, GC_GIVE_AFTER),
    ],
    "include/constants/decorations.h": [
        (DECOR_H_BEFORE, DECOR_H_AFTER),
    ],
    "src/data/decoration/tiles.h": [
        (TILES_BEFORE, TILES_AFTER),
    ],
    "src/data/decoration/header.h": [
        (HEADER_BEFORE, HEADER_AFTER),
    ],
    "src/data/decoration/description.h": [
        (DESC_BEFORE, DESC_AFTER),
    ],
    "src/data/decoration/icon.h": [
        (ICON_BEFORE, ICON_AFTER),
    ],
    "include/constants/event_objects.h": [
        (EVOBJ_BEFORE, EVOBJ_AFTER),
    ],
    "src/data/object_events/object_event_graphics.h": [
        (GFXH_PAL_BEFORE, GFXH_PAL_AFTER),
        (GFXH_PIC_BEFORE, GFXH_PIC_AFTER),
    ],
    "src/data/object_events/object_event_pic_tables.h": [
        (PICTAB_BEFORE, PICTAB_AFTER),
    ],
    "src/data/object_events/object_event_graphics_info.h": [
        (GFXINFO_BEFORE, GFXINFO_AFTER),
    ],
    "src/data/object_events/object_event_graphics_info_pointers.h": [
        (PTR_EXT_BEFORE, PTR_EXT_AFTER),
        (PTR_TAB_BEFORE, PTR_TAB_AFTER),
    ],
    "src/event_object_movement.c": [
        (MOV_TAG_BEFORE, MOV_TAG_AFTER),
        (MOV_TAB_BEFORE, MOV_TAB_AFTER),
    ],
}

# md5 ANTES (arvore-base: work/ == consolidado/, medidos 2026-12-09).
BEFORE_MD5: dict[str, str] = {
    "data/maps/MauvilleCity_GameCorner/scripts.inc":
        "f400facf2b60d4315521c131849a4a75",
    "include/constants/decorations.h":
        "53afd24c91f1525f835635ac23895d7a",
    "src/data/decoration/tiles.h":
        "5690b4007b89d79d63e2329dbc76c37d",
    "src/data/decoration/header.h":
        "fde6801fd76e75d1876e43043deb56ee",
    "src/data/decoration/description.h":
        "cde0ff4333cefe17c1d5016abb8c2438",
    "src/data/decoration/icon.h":
        "979cdebdf60dcec82886323ef1842898",
    "include/constants/event_objects.h":
        "e08bba5833c526a6bd76aa3f841d1813",
    "src/data/object_events/object_event_graphics.h":
        "5373b5635ffb1443d16bc05c61205c95",
    "src/data/object_events/object_event_pic_tables.h":
        "7ead2325a1af83e1c9d670936db74614",
    "src/data/object_events/object_event_graphics_info.h":
        "5aabde2614378cd60b65f005e7da2cfc",
    "src/data/object_events/object_event_graphics_info_pointers.h":
        "76f192c096c9b345bc40e99d46f5e93c",
    "src/event_object_movement.c":
        "442b7634ed2f54e9d676cf0547787959",
}

# md5 DEPOIS (medidos aplicando as edicoes a uma copia da consolidado/
# em /tmp; as 16 ancoras ANTES ocorreram exatamente 1x cada).
AFTER_MD5: dict[str, str] = {
    "data/maps/MauvilleCity_GameCorner/scripts.inc":
        "5f425f44f5d5a89f95ddbb804948ae9e",
    "include/constants/decorations.h":
        "0bbdd7f62340e3612a3a0f9aaaec8538",
    "src/data/decoration/tiles.h":
        "949c1c5f41e0e5e236d696db8a94ce40",
    "src/data/decoration/header.h":
        "46c8beb2c26bbdae080be4d2b4f3ad13",
    "src/data/decoration/description.h":
        "056543fb13f31a72f23e8d83e1452852",
    "src/data/decoration/icon.h":
        "977ea393b35f2b4fd02e8c482c7acf32",
    "include/constants/event_objects.h":
        "b6d9c97809c46711bb1435802423b281",
    "src/data/object_events/object_event_graphics.h":
        "97be7ce0403a1519747efb4bdeaaa269",
    "src/data/object_events/object_event_pic_tables.h":
        "a40726237c86baa882ec9bc586869f5e",
    "src/data/object_events/object_event_graphics_info.h":
        "8e7c88793efc0bcc8f45b6e9e2288fdd",
    "src/data/object_events/object_event_graphics_info_pointers.h":
        "bde8de19e2abd9c8d08838dceb98ed48",
    "src/event_object_movement.c":
        "43930e44d7e389096cfdc220f7d79866",
}

# ---------------------------------------------------------------- assets
# (nome-fonte em --assets, destino na arvore, md5 da fonte).
ASSETS: tuple[tuple[str, str, str], ...] = (
    ("bulbasaur_doll.png",
     "graphics/object_events/pics/dolls/bulbasaur_doll.png",
     "e64d9842f8e91b8704ff3f7f2e63c0ee"),
    ("charmander_doll.png",
     "graphics/object_events/pics/dolls/charmander_doll.png",
     "cb18d85283b280a6cedcf01d14adf968"),
    ("bulbasaur_doll.pal",
     "graphics/object_events/palettes/bulbasaur_doll.pal",
     "de912c3a917f8e96eca969aa252561f7"),
    ("charmander_doll.pal",
     "graphics/object_events/palettes/charmander_doll.pal",
     "9265f3e42e50a5f2b43d1d3a0fba5b42"),
)


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def read_png_palette(path: Path) -> tuple[tuple[int, int, int, int], bytes]:
    """Le IHDR + PLTE de um PNG (stdlib). Retorna ((w,h,bitdepth,
    colortype), bytes da PLTE)."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: nao e PNG")
    off, ihdr, plte = 8, None, None
    while off < len(data):
        if off + 8 > len(data):
            raise ValueError(f"{path}: PNG truncado")
        (ln,) = struct.unpack(">I", data[off:off + 4])
        typ = data[off + 4:off + 8]
        if typ == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", data[off + 8:off + 18])
            ihdr = (w, h, bd, ct)
        elif typ == b"PLTE":
            plte = data[off + 8:off + 8 + ln]
        elif typ == b"IEND":
            break
        off += 12 + ln
    if ihdr is None or plte is None:
        raise ValueError(f"{path}: sem IHDR ou sem PLTE")
    return ihdr, plte


def read_jasc_pal(path: Path) -> list[tuple[int, int, int]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) < 4 or lines[0] != "JASC-PAL" or lines[1] != "0100":
        raise ValueError(f"{path}: nao e JASC-PAL")
    n = int(lines[2])
    if len(lines) != 3 + n:
        raise ValueError(f"{path}: {len(lines) - 3} cores, esperado {n}")
    out = []
    for line in lines[3:]:
        r, g, b = (int(v) for v in line.split())
        if not (0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255):
            raise ValueError(f"{path}: cor fora de 0-255: {line}")
        out.append((r, g, b))
    return out


def validate_assets(assets_dir: Path) -> dict[str, bytes]:
    """Valida os 4 assets-fonte (md5 + formato + PNG pal == .pal).
    Retorna {nome-fonte: bytes}. Fail-high: qualquer problema aborta."""
    blobs: dict[str, bytes] = {}
    pals: dict[str, list[tuple[int, int, int]]] = {}
    for src, _dest, want_md5 in ASSETS:
        p = assets_dir / src
        if not p.exists():
            print(f"[ERRO] Asset ausente: {p}", file=sys.stderr)
            raise SystemExit(1)
        data = p.read_bytes()
        if md5_bytes(data) != want_md5:
            print(f"[ERRO] Asset alterado: {src} (md5={md5_bytes(data)}, "
                  f"esperado={want_md5})", file=sys.stderr)
            raise SystemExit(1)
        blobs[src] = data
        if src.endswith(".pal"):
            pals[src] = read_jasc_pal(p)
    for png_name, pal_name in (("bulbasaur_doll.png", "bulbasaur_doll.pal"),
                               ("charmander_doll.png", "charmander_doll.pal")):
        ihdr, plte = read_png_palette(assets_dir / png_name)
        if ihdr != (16, 16, 4, 3):
            print(f"[ERRO] {png_name}: IHDR={ihdr}, esperado "
                  "(16, 16, 4, 3) como os outros bonecos.",
                  file=sys.stderr)
            raise SystemExit(1)
        pal = pals[pal_name]
        if len(pal) != 16:
            print(f"[ERRO] {pal_name}: {len(pal)} cores, esperado 16.",
                  file=sys.stderr)
            raise SystemExit(1)
        want_plte = bytes(c for rgb in pal for c in rgb)
        if plte != want_plte:
            print(f"[ERRO] {png_name}: PLTE diverge do {pal_name} "
                  "(indices nao bateriam com as cores).", file=sys.stderr)
            raise SystemExit(1)
    return blobs


def file_state(root: Path, rel: str) -> str:
    """'applied' | 'before' | 'divergent' | 'missing'."""
    p = root / rel
    if not p.exists():
        return "missing"
    m = md5_bytes(p.read_bytes())
    if m == AFTER_MD5[rel]:
        return "applied"
    if m == BEFORE_MD5[rel]:
        return "before"
    return "divergent"


def cmd_check(root: Path, assets_dir: Path) -> int:
    validate_assets(assets_dir)
    bad = 0
    for rel in TEXT_EDITS:
        st = file_state(root, rel)
        if st == "applied":
            print(f"[CHECK OK] {rel} (md5 DEPOIS).")
        elif st == "before":
            print(f"[CHECK] {rel} ainda sem o conserto (md5 ANTES).",
                  file=sys.stderr)
            bad += 1
        elif st == "missing":
            print(f"[FALTANDO] {rel}", file=sys.stderr)
            bad += 1
        else:
            print(f"[DIVERGENTE] {rel} (md5 nao e ANTES nem DEPOIS).",
                  file=sys.stderr)
            bad += 1
    for src, dest, want_md5 in ASSETS:
        p = root / dest
        if not p.exists():
            print(f"[CHECK] {dest} ausente (asset ainda nao copiado).",
                  file=sys.stderr)
            bad += 1
        elif md5_bytes(p.read_bytes()) != want_md5:
            print(f"[DIVERGENTE] {dest} (md5 difere do asset-fonte).",
                  file=sys.stderr)
            bad += 1
        else:
            print(f"[CHECK OK] {dest} (byte-identico ao asset-fonte).")
    if bad:
        print(f"[CHECK] {bad} item(ns) pendente(s)/divergente(s).",
              file=sys.stderr)
        return 1
    print("[CHECK OK] Tudo aplicado (12 textos + 4 assets).")
    return 0


def cmd_apply(root: Path, assets_dir: Path, dry_run: bool) -> int:
    blobs = validate_assets(assets_dir)
    # --- pre-validacao total ANTES de qualquer escrita (fail-high) ---
    states: dict[str, str] = {}
    texts: dict[str, str] = {}
    for rel, edits in TEXT_EDITS.items():
        st = file_state(root, rel)
        states[rel] = st
        if st == "missing":
            print(f"[ERRO] Arquivo ausente: {rel}", file=sys.stderr)
            return 1
        if st == "divergent":
            print(f"[ERRO] {rel} com conteudo inesperado (md5 nao e "
                  "ANTES nem DEPOIS). Abortando sem escrever nada.",
                  file=sys.stderr)
            return 1
        if st == "before":
            text = (root / rel).read_text(encoding="utf-8")
            for before, after in edits:
                if text.count(before) != 1:
                    print(f"[ERRO] Ancora ANTES em {rel} encontrada "
                          f"{text.count(before)}x (esperado 1x). Abortando "
                          "sem escrever nada.", file=sys.stderr)
                    return 1
                if text.count(after) != 0:
                    print(f"[ERRO] Bloco DEPOIS ja presente em {rel} "
                          "com md5 ANTES. Abortando sem escrever nada.",
                          file=sys.stderr)
                    return 1
            texts[rel] = text
    for src, dest, _want in ASSETS:
        p = root / dest
        if p.exists() and p.read_bytes() != blobs[src]:
            print(f"[ERRO] {dest} existe com conteudo diferente do "
                  "asset-fonte. Abortando sem escrever nada.",
                  file=sys.stderr)
            return 1
    if all(st == "applied" for st in states.values()) and all(
            (root / dest).exists() for _s, dest, _w in ASSETS):
        print("[OK] Conserto ja aplicado (no-op, 0 arquivos alterados).")
        return 0

    if dry_run:
        for rel, edits in TEXT_EDITS.items():
            if states[rel] == "before":
                for before, _after in edits:
                    n = before.count("\n")
                    print(f"[DRY-RUN] {rel}: substituiria bloco de "
                          f"{n} linha(s).")
        for src, dest, _w in ASSETS:
            if not (root / dest).exists():
                print(f"[DRY-RUN] Copiaria {src} -> {dest} "
                      f"({len(blobs[src])} bytes).")
        print("[DRY-RUN OK] Nada escrito.")
        return 0

    # --- escrita ---
    for rel, edits in TEXT_EDITS.items():
        if states[rel] != "before":
            continue
        new_text = texts[rel]
        for before, after in edits:
            new_text = new_text.replace(before, after)
        dest = root / rel
        before_md5 = md5_bytes(dest.read_bytes())
        dest.write_text(new_text, encoding="utf-8")
        written_md5 = md5_bytes(dest.read_bytes())
        print(f"[OK] {rel}: md5 {before_md5} -> {written_md5}")
        if AFTER_MD5[rel] != "TODO" and written_md5 != AFTER_MD5[rel]:
            print(f"[ERRO] md5 pos-escrita diverge do esperado em {rel} "
                  f"({written_md5} != {AFTER_MD5[rel]}).", file=sys.stderr)
            return 1
    for src, dest, _w in ASSETS:
        p = root / dest
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(blobs[src])
            print(f"[OK] {dest}: copiado ({len(blobs[src])} bytes, "
                  f"md5={md5_bytes(blobs[src])}).")
    print("[OK] Aplicado: 12 texto(s) + 4 asset(s) verificados.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1.7: boneco do inicial no GameCorner (opcao B) — "
                    "switch VAR_STARTER_MON 0-2 -> 0-8, 6 blocos Give, "
                    "DECOR 121-123, gfx 260-261, paletas proprias "
                    "0x1136/0x1137, 4 assets do Kanto."
    )
    parser.add_argument("--root", type=Path, default=Path("."),
                        help="Raiz da arvore (padrao: diretorio atual).")
    parser.add_argument("--assets", type=Path, default=DEFAULT_ASSETS,
                        help="Pasta com os 4 assets-fonte (padrao: "
                             "fix-iniciais-166/gamecorner ao lado do "
                             "script).")
    parser.add_argument("--dry-run", action="store_true",
                        help="Mostra o que seria feito sem escrever.")
    parser.add_argument("--check", action="store_true",
                        help="Verifica se tudo ja esta aplicado.")
    args = parser.parse_args()

    if args.check:
        return cmd_check(args.root, args.assets)
    return cmd_apply(args.root, args.assets, dry_run=args.dry_run)


if __name__ == "__main__":
    raise SystemExit(main())
