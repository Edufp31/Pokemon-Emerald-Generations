// Tabela de retratos de diálogo (1.8) — fase 1, PROTÓTIPO: só os
// importantes (critério (A), decisão do Eduardo 2026-12-11 01:25 BRT).
// 16 retratos: Birch, rivais (Brendan/May/Wally), 8 líderes, Steven,
// Archie, Maxie, Wallace. A expansão para todos os NPCs vem numa fase
// posterior, fora da 1.8 — a tabela/switch já preveem a expansão (cada
// retrato novo é 1 entrada aqui + 1 `case` no switch, sem mexer no motor).
//
// Arte final da fase 1: folha do Gemini entregue pelo Eduardo em
// 2026-12-11, recortada/quantizada por
// scripts/processar_folha_retratos_18.py para os .png em
// graphics/field_mugshots/.
//
// Formato: 64x64, 4bpp, 16 cores (índice 0 = transparente), .png com
// paleta; o build gera .4bpp.lz + .gbapal.lz pelas regras genéricas do
// Makefile (%.4bpp: %.png e %.lz: %).

static const u32 sFieldMugshotGfx_Birch[] = INCBIN_U32("graphics/field_mugshots/birch.4bpp.lz");
static const u32 sFieldMugshotPal_Birch[] = INCBIN_U32("graphics/field_mugshots/birch.gbapal.lz");
static const u32 sFieldMugshotGfx_Brendan[] = INCBIN_U32("graphics/field_mugshots/brendan.4bpp.lz");
static const u32 sFieldMugshotPal_Brendan[] = INCBIN_U32("graphics/field_mugshots/brendan.gbapal.lz");
static const u32 sFieldMugshotGfx_May[] = INCBIN_U32("graphics/field_mugshots/may.4bpp.lz");
static const u32 sFieldMugshotPal_May[] = INCBIN_U32("graphics/field_mugshots/may.gbapal.lz");
static const u32 sFieldMugshotGfx_Wally[] = INCBIN_U32("graphics/field_mugshots/wally.4bpp.lz");
static const u32 sFieldMugshotPal_Wally[] = INCBIN_U32("graphics/field_mugshots/wally.gbapal.lz");
static const u32 sFieldMugshotGfx_Roxanne[] = INCBIN_U32("graphics/field_mugshots/roxanne.4bpp.lz");
static const u32 sFieldMugshotPal_Roxanne[] = INCBIN_U32("graphics/field_mugshots/roxanne.gbapal.lz");
static const u32 sFieldMugshotGfx_Brawly[] = INCBIN_U32("graphics/field_mugshots/brawly.4bpp.lz");
static const u32 sFieldMugshotPal_Brawly[] = INCBIN_U32("graphics/field_mugshots/brawly.gbapal.lz");
static const u32 sFieldMugshotGfx_Wattson[] = INCBIN_U32("graphics/field_mugshots/wattson.4bpp.lz");
static const u32 sFieldMugshotPal_Wattson[] = INCBIN_U32("graphics/field_mugshots/wattson.gbapal.lz");
static const u32 sFieldMugshotGfx_Flannery[] = INCBIN_U32("graphics/field_mugshots/flannery.4bpp.lz");
static const u32 sFieldMugshotPal_Flannery[] = INCBIN_U32("graphics/field_mugshots/flannery.gbapal.lz");
static const u32 sFieldMugshotGfx_Norman[] = INCBIN_U32("graphics/field_mugshots/norman.4bpp.lz");
static const u32 sFieldMugshotPal_Norman[] = INCBIN_U32("graphics/field_mugshots/norman.gbapal.lz");
static const u32 sFieldMugshotGfx_Winona[] = INCBIN_U32("graphics/field_mugshots/winona.4bpp.lz");
static const u32 sFieldMugshotPal_Winona[] = INCBIN_U32("graphics/field_mugshots/winona.gbapal.lz");
static const u32 sFieldMugshotGfx_Tate[] = INCBIN_U32("graphics/field_mugshots/tate.4bpp.lz");
static const u32 sFieldMugshotPal_Tate[] = INCBIN_U32("graphics/field_mugshots/tate.gbapal.lz");
static const u32 sFieldMugshotGfx_Liza[] = INCBIN_U32("graphics/field_mugshots/liza.4bpp.lz");
static const u32 sFieldMugshotPal_Liza[] = INCBIN_U32("graphics/field_mugshots/liza.gbapal.lz");
static const u32 sFieldMugshotGfx_Wallace[] = INCBIN_U32("graphics/field_mugshots/wallace.4bpp.lz");
static const u32 sFieldMugshotPal_Wallace[] = INCBIN_U32("graphics/field_mugshots/wallace.gbapal.lz");
static const u32 sFieldMugshotGfx_Steven[] = INCBIN_U32("graphics/field_mugshots/steven.4bpp.lz");
static const u32 sFieldMugshotPal_Steven[] = INCBIN_U32("graphics/field_mugshots/steven.gbapal.lz");
static const u32 sFieldMugshotGfx_Archie[] = INCBIN_U32("graphics/field_mugshots/archie.4bpp.lz");
static const u32 sFieldMugshotPal_Archie[] = INCBIN_U32("graphics/field_mugshots/archie.gbapal.lz");
static const u32 sFieldMugshotGfx_Maxie[] = INCBIN_U32("graphics/field_mugshots/maxie.4bpp.lz");
static const u32 sFieldMugshotPal_Maxie[] = INCBIN_U32("graphics/field_mugshots/maxie.gbapal.lz");

static const struct FieldMugshotData sFieldMugshotData[MUGSHOT_COUNT] =
{
    [MUGSHOT_NONE]         = {NULL, NULL},
    [MUGSHOT_BIRCH]        = {sFieldMugshotGfx_Birch, sFieldMugshotPal_Birch},
    [MUGSHOT_BRENDAN]      = {sFieldMugshotGfx_Brendan, sFieldMugshotPal_Brendan},
    [MUGSHOT_MAY]          = {sFieldMugshotGfx_May, sFieldMugshotPal_May},
    [MUGSHOT_WALLY]        = {sFieldMugshotGfx_Wally, sFieldMugshotPal_Wally},
    [MUGSHOT_ROXANNE]      = {sFieldMugshotGfx_Roxanne, sFieldMugshotPal_Roxanne},
    [MUGSHOT_BRAWLY]       = {sFieldMugshotGfx_Brawly, sFieldMugshotPal_Brawly},
    [MUGSHOT_WATTSON]      = {sFieldMugshotGfx_Wattson, sFieldMugshotPal_Wattson},
    [MUGSHOT_FLANNERY]     = {sFieldMugshotGfx_Flannery, sFieldMugshotPal_Flannery},
    [MUGSHOT_NORMAN]       = {sFieldMugshotGfx_Norman, sFieldMugshotPal_Norman},
    [MUGSHOT_WINONA]       = {sFieldMugshotGfx_Winona, sFieldMugshotPal_Winona},
    [MUGSHOT_TATE]         = {sFieldMugshotGfx_Tate, sFieldMugshotPal_Tate},
    [MUGSHOT_LIZA]         = {sFieldMugshotGfx_Liza, sFieldMugshotPal_Liza},
    [MUGSHOT_WALLACE]      = {sFieldMugshotGfx_Wallace, sFieldMugshotPal_Wallace},
    [MUGSHOT_STEVEN]       = {sFieldMugshotGfx_Steven, sFieldMugshotPal_Steven},
    [MUGSHOT_ARCHIE]       = {sFieldMugshotGfx_Archie, sFieldMugshotPal_Archie},
    [MUGSHOT_MAXIE]        = {sFieldMugshotGfx_Maxie, sFieldMugshotPal_Maxie},
};
