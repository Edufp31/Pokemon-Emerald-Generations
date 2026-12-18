#!/usr/bin/env python3
"""Melhoria 2.1.2: tela HISTORIA DE HOENN no padrao visual do jogo.

Pedido do Eduardo (2026-12-17, foto da tela branca simples): melhorar
a tela de Historia para a ultima atualizacao. Mesmo desenho ja
aprovado nas Conquistas (EDU_CONQUISTAS_VISUAL_191): moldura padrao
do jogo, colunas laterais azul-marinho, painel creme/dourado (paleta
15 propria, mesma da tela de Conquistas), titulo azul sobre dourado.
Lideres sem "( )/(X)": insignia ganha = check verde + nome verde;
proximo lider = faixa dourada com barra vermelha + nome vermelho;
a conquistar = caixinha vazia + nome marrom. Linha de progresso com
8 quadradinhos (cheio dourado / vazio) no rodape. Objetivo em
vermelho; campeao em verde, com o acento corrigido ("VOCE E" ->
"VOCE É"). Conteudo e flags identicos; nenhum campo de save novo.

Padrao da cadeia: ancoras exatas com contagem, tudo em memoria antes
de escrever, marcador EDU_HISTORIA_VISUAL_212, 2a execucao SKIPPED,
estado parcial/desconhecido = ERRO sem escrever.
--check / --dry-run nao escrevem.
"""
import argparse
import pathlib
import sys

MARKER = "EDU_HISTORIA_VISUAL_212"

OLD_LEADERS = """// Lideres na ordem das insignias (1..8). Coluna da esquerda:
// 1..4; coluna da direita: 5..8.
static const u8 sStoryLeaderDone0[] = _("ROXANNE (X)");
static const u8 sStoryLeaderDone1[] = _("BRAWLY (X)");
static const u8 sStoryLeaderDone2[] = _("WATTSON (X)");
static const u8 sStoryLeaderDone3[] = _("FLANNERY (X)");
static const u8 sStoryLeaderDone4[] = _("NORMAN (X)");
static const u8 sStoryLeaderDone5[] = _("WINONA (X)");
static const u8 sStoryLeaderDone6[] = _("TATE E LIZA (X)");
static const u8 sStoryLeaderDone7[] = _("WALLACE (X)");
static const u8 sStoryLeaderTodo0[] = _("ROXANNE ( )");
static const u8 sStoryLeaderTodo1[] = _("BRAWLY ( )");
static const u8 sStoryLeaderTodo2[] = _("WATTSON ( )");
static const u8 sStoryLeaderTodo3[] = _("FLANNERY ( )");
static const u8 sStoryLeaderTodo4[] = _("NORMAN ( )");
static const u8 sStoryLeaderTodo5[] = _("WINONA ( )");
static const u8 sStoryLeaderTodo6[] = _("TATE E LIZA ( )");
static const u8 sStoryLeaderTodo7[] = _("WALLACE ( )");

static const u8 *const sStoryLeadersDone[] =
{
    sStoryLeaderDone0,
    sStoryLeaderDone1,
    sStoryLeaderDone2,
    sStoryLeaderDone3,
    sStoryLeaderDone4,
    sStoryLeaderDone5,
    sStoryLeaderDone6,
    sStoryLeaderDone7,
};

static const u8 *const sStoryLeadersTodo[] =
{
    sStoryLeaderTodo0,
    sStoryLeaderTodo1,
    sStoryLeaderTodo2,
    sStoryLeaderTodo3,
    sStoryLeaderTodo4,
    sStoryLeaderTodo5,
    sStoryLeaderTodo6,
    sStoryLeaderTodo7,
};
"""

NEW_LEADERS = """// Lideres na ordem das insignias (1..8). Coluna da esquerda:
// 1..4; coluna da direita: 5..8.
// EDU_HISTORIA_VISUAL_212: nome limpo, sem "( )/(X)" -- o estado vai
// no check verde / caixinha vazia e na cor do nome (como nas
// Conquistas).
static const u8 sStoryLeader0[] = _("ROXANNE");
static const u8 sStoryLeader1[] = _("BRAWLY");
static const u8 sStoryLeader2[] = _("WATTSON");
static const u8 sStoryLeader3[] = _("FLANNERY");
static const u8 sStoryLeader4[] = _("NORMAN");
static const u8 sStoryLeader5[] = _("WINONA");
static const u8 sStoryLeader6[] = _("TATE E LIZA");
static const u8 sStoryLeader7[] = _("WALLACE");

static const u8 *const sStoryLeaderNames[] =
{
    sStoryLeader0,
    sStoryLeader1,
    sStoryLeader2,
    sStoryLeader3,
    sStoryLeader4,
    sStoryLeader5,
    sStoryLeader6,
    sStoryLeader7,
};

/* EDU_HISTORIA_VISUAL_212: mesma paleta propria das Conquistas
   (paleta 15, por cima da message_box so aqui): painel creme,
   titulo azul sobre dourado claro, verde do check/concluida,
   vermelho do proximo objetivo, marrom do a conquistar. */
static const u16 sStoryPalette[] =
{
    RGB(9, 14, 24),   /* 0  azul-marinho (fundo) */
    RGB(31, 30, 26),  /* 1  creme (painel) */
    RGB(6, 6, 8),     /* 2  texto */
    RGB(24, 22, 17),  /* 3  sombra */
    RGB(27, 5, 4),    /* 4  vermelho (proximo) */
    RGB(29, 17, 4),   /* 5  laranja/dourado escuro */
    RGB(4, 19, 7),    /* 6  verde (check/concluida) */
    RGB(17, 27, 15),  /* 7  verde claro */
    RGB(5, 11, 27),   /* 8  azul (titulo) */
    RGB(18, 23, 30),  /* 9  azul claro */
    RGB(31, 27, 17),  /* 10 dourado claro (titulo/destaque) */
    RGB(28, 25, 19),  /* 11 linha separadora */
    RGB(11, 17, 27),  /* 12 padrao lateral (base) */
    RGB(16, 23, 31),  /* 13 padrao lateral (ponto) */
    RGB(30, 23, 8),   /* 14 dourado */
    RGB(20, 14, 5),   /* 15 marrom (a conquistar) */
};

/* EDU_HISTORIA_VISUAL_212: tile das colunas laterais, igual ao das
   Conquistas. A janela termina em 0x8 + 468 = 0x1DC, entao o tile
   0x1DC esta livre (a moldura de dialogo comeca em 0x200). */
#define STORY_BG_TILE_NUM 0x1DC
static const u8 sStoryBgTile[] =
{
    0xCC, 0xCD, 0xCC, 0xCD,
    0xDC, 0xCC, 0xDC, 0xCC,
    0xCC, 0xCC, 0xCC, 0xCC,
    0xCD, 0xDC, 0xCC, 0xCD,
    0xCC, 0xCD, 0xCC, 0xCD,
    0xDC, 0xCC, 0xDC, 0xCC,
    0xCC, 0xCC, 0xCC, 0xCC,
    0xCD, 0xDC, 0xCC, 0xCD,
};
"""

OLD_DRAW = """static void StoryScreen_Draw(void)
{
    u8 i;
    u8 badges = StoryScreen_CountBadges();
    const u8 *objective;

    FillWindowPixelBuffer(WIN_STORY, PIXEL_FILL(1));
    DrawStdWindowFrame(WIN_STORY, FALSE);
    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, sStoryTitle, 8, 6, TEXT_SKIP_DRAW, NULL);
    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, sStoryCountLines[badges], 8, 22, TEXT_SKIP_DRAW, NULL);
    if (FlagGet(FLAG_SYS_GAME_CLEAR))
        objective = sStoryChampionLine;
    else
        objective = sStoryObjectives[badges];
    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, objective, 8, 38, TEXT_SKIP_DRAW, NULL);
    for (i = 0; i < NUM_BADGES; i++)
    {
        const u8 *line;
        u8 x = (i < 4) ? 8 : 104;
        u8 y = 56 + (i % 4) * 16;

        if (FlagGet(sStoryBadgeFlags[i]))
            line = sStoryLeadersDone[i];
        else
            line = sStoryLeadersTodo[i];
        AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, line, x, y, TEXT_SKIP_DRAW, NULL);
    }
    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, sStoryHint, 8, 120, TEXT_SKIP_DRAW, NULL);
    PutWindowTilemap(WIN_STORY);
    CopyWindowToVram(WIN_STORY, COPYWIN_FULL);
}
"""

NEW_DRAW = """/* EDU_HISTORIA_VISUAL_212: fundo + moldura padrao do jogo, mesmo
   desenho das Conquistas (anel da moldura 0x214 paleta 14 em volta,
   colunas laterais azul-marinho; a janela sobrescreve o miolo). */
static void StoryScreen_DrawDecor(void)
{
    FillBgTilemapBufferRect(0, STORY_BG_TILE_NUM, 0, 0, 30, 20, 15);
    FillBgTilemapBufferRect(0, 0x214 + 0, 1, 0, 1, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 1, 2, 0, 26, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 2, 28, 0, 1, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 3, 1, 1, 1, 18, 14);
    FillBgTilemapBufferRect(0, 0x214 + 5, 28, 1, 1, 18, 14);
    FillBgTilemapBufferRect(0, 0x214 + 6, 1, 19, 1, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 7, 2, 19, 26, 1, 14);
    FillBgTilemapBufferRect(0, 0x214 + 8, 28, 19, 1, 1, 14);
}

/* EDU_HISTORIA_VISUAL_212: check verde (insignia ganha) ou caixinha
   vazia (a conquistar), desenhados em pixels como o check das
   Conquistas. */
static void StoryScreen_DrawBadgeMark(u8 x, u8 y, bool8 done)
{
    u8 i;

    if (done)
    {
        for (i = 0; i < 3; i++)
            FillWindowPixelRect(WIN_STORY, PIXEL_FILL(6),
                                x + i, y + 3 + i, 2, 2);
        for (i = 0; i < 6; i++)
            FillWindowPixelRect(WIN_STORY, PIXEL_FILL(6),
                                x + 3 + i, y + 5 - i, 2, 2);
    }
    else
    {
        FillWindowPixelRect(WIN_STORY, PIXEL_FILL(11), x, y, 9, 1);
        FillWindowPixelRect(WIN_STORY, PIXEL_FILL(11), x, y + 8, 9, 1);
        FillWindowPixelRect(WIN_STORY, PIXEL_FILL(11), x, y, 1, 9);
        FillWindowPixelRect(WIN_STORY, PIXEL_FILL(11), x + 8, y, 1, 9);
    }
}

static void StoryScreen_Draw(void)
{
    /* EDU_HISTORIA_VISUAL_212: cores {fundo, texto, sombra} da
       paleta propria. */
    static const u8 sTitleColors[] = {10, 8, 3};
    static const u8 sHintColors[] = {10, 15, 3};
    static const u8 sTextColors[] = {1, 2, 3};
    static const u8 sNextColors[] = {10, 4, 3};
    static const u8 sObjectiveColors[] = {1, 4, 3};
    static const u8 sDoneColors[] = {1, 6, 3};
    static const u8 sTodoColors[] = {1, 15, 3};
    static const u8 sChampionColors[] = {1, 6, 3};
    u8 i;
    u8 badges = StoryScreen_CountBadges();
    u8 next = NUM_BADGES;
    const u8 *objective;
    const u8 *objectiveColors;

    for (i = 0; i < NUM_BADGES; i++)
    {
        if (!FlagGet(sStoryBadgeFlags[i]))
        {
            next = i;
            break;
        }
    }

    FillWindowPixelBuffer(WIN_STORY, PIXEL_FILL(1));
    /* Faixa do titulo dourada, com linha dourada escura embaixo. */
    FillWindowPixelRect(WIN_STORY, PIXEL_FILL(10), 0, 0, 208, 20);
    FillWindowPixelRect(WIN_STORY, PIXEL_FILL(14), 0, 20, 208, 2);
    AddTextPrinterParameterized4(WIN_STORY, FONT_NORMAL, 8, 3, 0, 0,
                                 sTitleColors, TEXT_SKIP_DRAW, sStoryTitle);
    AddTextPrinterParameterized4(WIN_STORY, FONT_SMALL, 156, 5, 0, 0,
                                 sHintColors, TEXT_SKIP_DRAW, sStoryHint);
    AddTextPrinterParameterized4(WIN_STORY, FONT_NORMAL, 8, 27, 0, 0,
                                 sTextColors, TEXT_SKIP_DRAW,
                                 sStoryCountLines[badges]);
    if (FlagGet(FLAG_SYS_GAME_CLEAR))
    {
        objective = sStoryChampionLine;
        objectiveColors = sChampionColors;
    }
    else
    {
        objective = sStoryObjectives[badges];
        objectiveColors = sObjectiveColors;
    }
    AddTextPrinterParameterized4(WIN_STORY, FONT_NORMAL, 8, 43, 0, 0,
                                 objectiveColors, TEXT_SKIP_DRAW, objective);
    FillWindowPixelRect(WIN_STORY, PIXEL_FILL(11), 8, 60, 192, 1);
    for (i = 0; i < NUM_BADGES; i++)
    {
        u8 x = (i < 4) ? 8 : 108;
        u8 y = 64 + (i % 4) * 16;
        bool8 done = FlagGet(sStoryBadgeFlags[i]);
        const u8 *colors = done ? sDoneColors : sTodoColors;

        if (i == next)
        {
            /* Proximo lider: faixa dourada + barra vermelha. */
            FillWindowPixelRect(WIN_STORY, PIXEL_FILL(10),
                                x - 4, y - 1, 96, 15);
            FillWindowPixelRect(WIN_STORY, PIXEL_FILL(4),
                                x - 4, y - 1, 3, 15);
            colors = sNextColors;
        }
        AddTextPrinterParameterized4(WIN_STORY, FONT_NORMAL, x, y, 0, 0,
                                     colors, TEXT_SKIP_DRAW,
                                     sStoryLeaderNames[i]);
        StoryScreen_DrawBadgeMark(x + 82, y + 2, done);
    }
    /* Progresso: 8 quadradinhos, cheio dourado / vazio creme. */
    for (i = 0; i < NUM_BADGES; i++)
    {
        u8 x = 8 + i * 14;
        bool8 done = FlagGet(sStoryBadgeFlags[i]);

        FillWindowPixelRect(WIN_STORY, PIXEL_FILL(14), x, 132, 9, 9);
        FillWindowPixelRect(WIN_STORY,
                            PIXEL_FILL(done ? 14 : 1), x + 1, 133, 7, 7);
    }
    PutWindowTilemap(WIN_STORY);
    CopyWindowToVram(WIN_STORY, COPYWIN_FULL);
}
"""

EDITS = [
    ("src/story_screen.c",
     'static const u8 sStoryChampionLine[] = _("VOCÊ E O CAMPEÃO DE HOENN");\n',
     'static const u8 sStoryChampionLine[] = _("VOCÊ É O CAMPEÃO DE HOENN"); /* EDU_HISTORIA_VISUAL_212 */\n'),
    ("src/story_screen.c", OLD_LEADERS, NEW_LEADERS),
    ("src/story_screen.c", OLD_DRAW, NEW_DRAW),
    ("src/story_screen.c",
     "        LoadMessageBoxAndBorderGfx();\n"
     "        StoryScreen_Draw();\n",
     "        LoadMessageBoxAndBorderGfx();\n"
     "        /* EDU_HISTORIA_VISUAL_212: paleta propria + fundo/moldura,\n"
     "           mesmo desenho das Conquistas. */\n"
     "        LoadPalette(sStoryPalette, BG_PLTT_ID(15), PLTT_SIZE_4BPP);\n"
     "        LoadBgTiles(0, sStoryBgTile, sizeof(sStoryBgTile),\n"
     "                    STORY_BG_TILE_NUM);\n"
     "        StoryScreen_DrawDecor();\n"
     "        StoryScreen_Draw();\n"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)

    texts = {}
    pending = []
    done = 0
    for rel, old, new in EDITS:
        if rel not in texts:
            texts[rel] = (repo / rel).read_text(encoding="utf-8")
        text = texts[rel]
        if new in text:
            assert text.count(new) == 1, f"bloco novo duplicado em {rel}"
            done += 1
        elif old in text:
            assert text.count(old) == 1, f"ancora nao unica em {rel}"
            texts[rel] = text.replace(old, new)
            if rel not in pending:
                pending.append(rel)
        else:
            print(f"ERRO: ancora nao encontrada em {rel}", file=sys.stderr)
            return 1

    if not pending:
        print(f"SKIP: melhoria Historia ja aplicada ({done} bloco(s))")
        return 0
    if done:
        print(f"ERRO: estado parcial ({done}/{len(EDITS)} blocos ja aplicados)",
              file=sys.stderr)
        return 1
    if args.check or args.dry_run:
        print(f"CHECK OK: {len(EDITS)} blocos aplicaveis em {pending}")
        return 0
    for rel in pending:
        (repo / rel).write_text(texts[rel], encoding="utf-8")
    print(f"OK: {len(EDITS)} blocos aplicados em {pending}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
