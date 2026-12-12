#ifndef GUARD_CONSTANTS_FIELD_MUGSHOTS_H
#define GUARD_CONSTANTS_FIELD_MUGSHOTS_H

// Retratos de diálogo (1.8) — adaptados da Soul Gold (sistema próprio do
// autor, autorização em pesquisa-hacks-emerald/soul-gold/
// "Pokémon Soul Gold v1.2.1"/AUTORIZACAO-SOUL-GOLD.txt). Os DESENHOS dos
// retratos são nossos: arte final da fase 1 entregue pelo Gemini e
// processada para 64x64 (ver retratos-dialogo/arte-final/).

// Posição do retrato (centro do sprite 64x64), igual à Soul Gold:
// o retrato flutua ACIMA da caixa de diálogo. A caixa ocupa y 120-152
// (tilemapTop 15, height 4, em src/menu.c); o retrato ocupa y 51-114,
// ou seja, NÃO cobre texto e NÃO exige reescrever quebras de linha.
// (O estudo paralelo em grafica-18/scratch-retratos-dialogo/NOSSO-JOGO.md
// assumiu o retrato sobre a caixa; a geometria da Soul Gold — MUGSHOT_Y
// 83, centro — mostra que ele fica acima dela.)
#define MUGSHOT_X 200
#define MUGSHOT_Y 83

// Tags de sprite (tile + paleta). 0x9000/0x9001 não são usados em nenhuma
// tag de sprite da árvore do pin (verificado por grep).
#define TAG_MUGSHOT     0x9000
#define TAG_MUGSHOT_PAL 0x9001

// Tamanho descomprimido de um retrato 64x64 4bpp (64 tiles x 32 bytes).
#define FIELD_MUGSHOT_GFX_SIZE 0x800

enum FieldMugshot
{
    MUGSHOT_NONE,
    MUGSHOT_BIRCH,
    MUGSHOT_BRENDAN,
    MUGSHOT_MAY,
    MUGSHOT_WALLY,
    MUGSHOT_ROXANNE,
    MUGSHOT_BRAWLY,
    MUGSHOT_WATTSON,
    MUGSHOT_FLANNERY,
    MUGSHOT_NORMAN,
    MUGSHOT_WINONA,
    MUGSHOT_TATE,
    MUGSHOT_LIZA,
    MUGSHOT_WALLACE,
    MUGSHOT_STEVEN,
    MUGSHOT_ARCHIE,
    MUGSHOT_MAXIE,
    MUGSHOT_COUNT,
};

enum FieldMugshotEmote
{
    EMOTE_NORMAL,
    EMOTE_ALT, // Reservado; nenhum retrato usa ALT (na Soul Gold também não).
};

enum FieldMugshotMode
{
    FIELD_MUGSHOT_AUTO,   // 0 — TEM que ser 0: a EWRAM zera no boot.
    FIELD_MUGSHOT_MANUAL,
    FIELD_MUGSHOT_NONE,
};

#endif // GUARD_CONSTANTS_FIELD_MUGSHOTS_H
