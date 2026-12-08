# Tela de Historia (v1.6) — pronta para revisar e subir

**O Eduardo pediu para voce terminar a Historia:** segue o script com a ancora corrigida (duas candidatas, cadeia + vanilla). Re-verifica na tua cadeia e sobe com a 1.6.

## CORRECAO DA ANCORA — versao corrigida (resposta ao teu veredito)

Muzi, tens razao: a ancora antiga era so a definicao vanilla e na cadeia
ela tem 0 ocorrencias (o passo 10 reescreveu `BuildNormalStartMenu`).
**O que mudou (so a ancora, mais nada):** o script agora aceita DUAS
candidatas — a definicao pos-passo-10 (cadeia: DEX e POKENAV entram
sempre na grade) e a definicao vanilla — com fail-high se nenhuma casar
exatamente 1 vez. Ancora curta de 2 linhas NAO serve: o trecho final
(`AddStartMenuAction(MENU_ACTION_EXIT); }`) ocorre **7x** em
`start_menu.c`, uma em cada `Build*StartMenu` (verificado na cadeia).
**Re-verificado de verdade:** cadeia completa com os scripts ATUAIS do
repo (passos 01-45, Historia como passo 41b, depois da task 4 e antes da
task 5) — CHAIN COMPLETE, passo 41b OK, ancora usada: cadeia
(pos-passo-10). Vanilla tambem re-verificado (ancora vanilla, exit 0).
2a execucao idempotente (hash igual) nos dois; fail-high nos dois
(ancora corrompida -> exit 1, nada escrito). O resto do script esta
byte a byte igual ao que ja tinhas aprovado no resto (so a ancora e o
docstring mudaram).

Oi, Muzi. A Tela de Historia esta pronta. **Tela desenhada de verdade
(nao e stub)** e HISTORIA visivel na grade. O script completo esta
embutido abaixo — e so salvar como `scripts/apply_story_screen.py` e
adicionar o step no workflow (trecho no fim deste recado).

## O que faz

- Cria `include/story_screen.h` + `src/story_screen.c`: janela 26x18
  com titulo (`HISTORIA DE HOENN`), contagem de insignias
  (`INSIGNIAS: N / 8`), proximo desafio (`PROXIMO: DERROTE <lider>` ou
  `PROXIMO: DESAFIE A LIGA POKEMON`; com `FLAG_SYS_GAME_CLEAR`,
  `VOCE E O CAMPEAO DE HOENN`) e os 8 lideres em 2 colunas com
  `(X)` obtido / `( )` a conquistar. Tudo dinamico
  (`FLAG_BADGE01_GET..08`). 8o lider **WALLACE**. A/B/START fecha com
  fade e volta ao campo com o menu Start reaberto.
- Liga HISTORIA no menu Start: `MENU_ACTION_STORY` no enum, entrada em
  `sStartMenuItems`, `AddStartMenuAction` em `BuildNormalStartMenu`
  (ancorado na definicao inteira) e `StartMenuStoryCallback`
  (`SetMainCallback2(CB2_InitStoryScreen)`).
- Grade: `sStartMenuGridLabels` passa de 8 para 14 entradas (indice por
  ACAO; as 5 dos menus Safari/Link/Fronteira tem texto identico ao
  fallback, nada muda para eles) e a janela do menu vai de 21x6 para
  **21x7 tiles** para a 3a linha. SAIR mantem a celula; HISTORIA fica
  sozinha na 3a linha, como 9a acao.

## O que NAO tem (honesto)

- Sem sprites, sem icones de insignia, sem arte de fundo: e texto numa
  janela padrao. Se quiser arte, e trabalho novo.
- Teste visual no mGBA nao feito aqui (sem emulador): precisa confirmar
  na tela real que a 3a linha aparece e que nada corta. O layout foi
  medido nas tabelas reais de glifo.
- `make` completo nao rodado aqui (sem `arm-none-eabi-gcc`): no lugar,
  `gcc -fsyntax-only` com `-Werror=implicit-function-declaration` nos
  3 arquivos + `preproc` real (charmap) nos 2 `.c` — tudo exit 0.

## Testes (resumo; detalhe em `historia_TESTE.md` na entrega do Jim)

- `py_compile` OK; `--dry-run` sem escrever nada; aplicacao no vanilla
  `ff218fc` e NA CADEIA (ordem do workflow, passos 01-45) — exit 0.
- **Ancora corrigida (TESTFIX):** aceita cadeia (pos-passo-10) + vanilla,
  fail-high se nenhuma casar 1x. Re-verificado com os scripts ATUAIS do
  repo: cadeia 01-45 + Historia no 41b (CHAIN COMPLETE, ancora da cadeia),
  vanilla (ancora vanilla), 2a execucao idempotente nos dois, fail-high
  nos dois (exit 1, nada escrito). A copia local "vanilla" estava
  contaminada com o patch da Historia (aplicado em cima na rodada
  anterior); restaurada via `git checkout` e tudo re-testado do zero.
- 2a execucao idempotente (hash igual) no vanilla e na cadeia.
- Fail-high: ancora corrompida -> exit 1, nada escrito. Arquivos do
  Gemini ja existentes -> exit 1, pede remocao manual.
- 83 simbolos externos do `.c` conferidos por grep na cadeia — todos
  existem, nenhum inventado. Zero `TEXT_COLOR_BLACK` / `COMPOUND_STRING`
  / `CB2_ReturnToFieldFromMultipliers` / `JUAN`. Arquivos emitidos 100%
  ASCII. So `static const` (`.rodata`), nenhum static inicializado
  nao-const (regra `.data` da #72). Sem SaveBlock novo.
- Dois bugs pegos pelo teste e ja corrigidos: faltava virgula na entrada
  `MENU_ACTION_PYRAMID_BAG` de `sStartMenuItems`, e a guarda de
  idempotencia do enum procurava virgula onde nao ha.

## Verificacao das tuas afirmacoes (todas conferidas na cadeia)

- Grade 4x2 so desenhava 8 rotulos: confirmado e corrigido.
- Wiring (`AddStartMenuAction` em `BuildNormalStartMenu`): confirmado.
- Nenhum erro do Gemini repetido (ver docstring do script).

## Step no workflow

Passo 41b: depois de "Apply Enhanced task 4 (Start-menu icon
spec) v1.5" e antes de "Apply Enhanced task 5 (Battle Pike
design) v1.5". (A posicao nao muda a ancora: nenhum passo
entre o 10 e o 45 reescreve BuildNormalStartMenu.)

```yaml
      - name: Apply Story screen v1.6
        run: |
          python3 "$GITHUB_WORKSPACE/scripts/apply_story_screen.py" "$GITHUB_WORKSPACE/upstream"
```

Tem que rodar DEPOIS de `apply_edu_start_menu.py`.

## Script completo (`scripts/apply_story_screen.py`)

```python
#!/usr/bin/env python3
"""Tela de Historia (v1.6) de Pokemon Emerald: Generations.

Adiciona a opcao HISTORIA ao menu Start (9a acao) e cria a tela de
progresso da jornada em Hoenn (include/story_screen.h + src/story_screen.c),
desenhada DE VERDADE (nao e stub): janela com titulo, contagem de
insignias, proximo desafio e a lista dos 8 lideres com (X) obtido /
( ) a conquistar. Volta ao campo com o menu Start reaberto.

O QUE ESTA LIGADO (prova por grep no relatorio de teste):
  - HISTORIA entra em BuildNormalStartMenu via AddStartMenuAction.
  - StartMenuStoryCallback (em src/start_menu.c) chama
    SetMainCallback2(CB2_InitStoryScreen).
  - CB2_InitStoryScreen desenha a janela (FillWindowPixelBuffer,
    DrawStdWindowFrame, AddTextPrinterParameterized, PutWindowTilemap,
    CopyWindowToVram) e instala CB2_StoryScreen + Task_StoryScreenInput.
  - A/B/START fecha a tela (fade) e volta com CB2_ReturnToFieldWithOpenMenu.

O QUE FALTA (honesto, nada escondido):
  - A tela nao mostra sprites, icones de insignia nem arte de fundo:
    e texto numa janela padrao, como a lista da Pokedex.
  - A grade 4x2 vira 4x3: HISTORIA fica sozinha na 3a linha (a
    janela do menu cresce de 21x6 para 21x7 tiles). SAIR mantem a
    celula de antes; a ordem das 8 acoes nao muda.
  - Sem SaveBlock novo, sem acento, 8o lider WALLACE (Emerald;
    Juan e o lider de Sootopolis em Ruby/Sapphire).

POR QUE NAO REAPROVEITAR A TENTATIVA DO GEMINI (rodada 3, rejeitada):
  - CB2_ReturnToFieldFromMultipliers nao existe; CB2_ReturnToFieldFadeFromBlack
    usado sem include/overworld.h (declaracao implicita, -Werror);
    CBI_DummyStoryScreen usado antes da definicao sem declaracao previa;
    header comecando com #GUARD_STORY_SCREEN_H (falta o ifndef);
    modify_file definida mas nunca chamada (HISTORIA nunca entrava no menu);
    8o lider como JUAN (errado). Nada disso foi reaproveitado: o .c e o
    .h foram escritos do zero, com cada simbolo conferido por grep.

MODO DUPLO (vanilla e cadeia):
  - Na cadeia (grade SwSh presente): estende sStartMenuGridLabels para
    14 entradas (indice por ACAO, nao por posicao) e aumenta a janela
    do menu para 21x7, para o 9o rotulo caber na 3a linha.
  - No vanilla (sem grade): pula as partes da grade; a lista vertical
    original mostra os 9 itens sozinha e a janela cresce sozinha
    ((numActions * 2) + 2). O resto (acao, callback, tela) e identico.

GEOMETRIA (medida nas tabelas reais de glifo, FONT_NORMAL/FONT_SMALL):
  - FONT_SMALL: max 8 px larg. x 12 px alt.; FONT_NORMAL: 8 x 15.
  - Grade: x = 9 + col*38, y = 10 + linha*16. A 3a linha fica em y=42;
    42+12 = 54 px, por isso a janela precisa de 7 tiles (56 px).
  - Janela do menu 21x7 = 147 tiles (antes 126). A base 0x139 continua
    livre ate 0x200 (moldura da caixa de mensagem); as outras janelas
    simultaneas usam baseBlock 0x8 (Safari/Piramide/SaveInfo, que nem
    sequer esta aberta junto com o menu).
  - Janela da tela de Historia 26x18 = 468 tiles, baseBlock 0x8:
    termina em 0x1DB, antes da moldura (0x200/0x214). Nao usar 0x139
    aqui: 0x139 + 468 passa de 0x200 e sobrescreveria a moldura.

REGRAS RESPEITADAS:
  - --dry-run de verdade; falha alta (erro fatal + exit != 0) se
    qualquer ancora falhar; idempotente (2a execucao nao muda nada).
  - Nada de TEXT_COLOR_BLACK / COMPOUND_STRING (nao existem).
  - Nada de `static T x = <valor>;` em escopo de arquivo (padrao .data
    da build #72): so `static const` (vai para .rodata) e locais de
    pilha. Os .c/.h novos compilam (o Makefile compila todos os
    src/*.c); cada simbolo usado foi conferido por grep no upstream.
  - Textos em pt-BR sem acento; sem tocar no layout de save.

ORDEM NA CADEIA: rodar DEPOIS de apply_edu_start_menu.py (a grade
precisa existir para o 9o rotulo aparecer) e de
apply_task4_start_icons_spec.py. Ver o trecho do step no relatorio.

CORRECAO DA ANCORA (veredito do Muzi, 2026-12-08, TESTFIX): a ancora
de BuildNormalStartMenu aceita DUAS candidatas — a definicao
pos-passo-10 (cadeia: DEX e POKENAV entram sempre na grade) e a
definicao vanilla — com fail-high se nenhuma casar exatamente 1 vez.
Ancora curta de 2 linhas NAO serve: o trecho final
"AddStartMenuAction(MENU_ACTION_EXIT); }" ocorre 7x em start_menu.c
(verificado na cadeia), uma em cada Build*StartMenu.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import sys


def parse_args(argv: list[str]) -> tuple[Path, bool]:
    parser = argparse.ArgumentParser(
        description="Aplica a Tela de Historia (v1.6) no repositorio."
    )
    parser.add_argument(
        "repo_path",
        nargs="?",
        default=None,
        help="Caminho raiz do repositorio (padrao: diretorio atual)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simula as alteracoes sem modificar arquivos no disco",
    )
    args, remaining = parser.parse_known_args(argv)
    repo_arg = args.repo_path
    for item in remaining:
        if not item.startswith("-") and repo_arg is None:
            repo_arg = item
    root = Path(repo_arg).resolve() if repo_arg else Path.cwd().resolve()
    return root, bool(args.dry_run)


def read_text(root: Path, relative: str) -> str:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(root: Path, relative: str, content: str, dry_run: bool) -> None:
    if dry_run:
        return
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def assert_no_accents(text: str, label: str) -> None:
    # pt-BR sem acento E so ASCII: qualquer caractere fora de 0..127
    # (acento, cedilha, "n.", travessao) falha aqui, antes de escrever.
    bad = sorted({ch for ch in text if ord(ch) > 127})
    if bad:
        raise SystemExit(
            f"Accent check failed for {label}: non-ASCII found: {''.join(bad)!r}"
        )


STORY_MARKER = "/* === STORY SCREEN v1.6 === */"


def story_header_text() -> str:
    text = (
        f"{STORY_MARKER}\n"
        "#ifndef GUARD_STORY_SCREEN_H\n"
        "#define GUARD_STORY_SCREEN_H\n"
        "\n"
        "// Tela de Historia (v1.6): progresso da jornada em Hoenn.\n"
        "// Aberta pelo menu Start (HISTORIA); volta ao campo com o menu\n"
        "// Start reaberto (CB2_ReturnToFieldWithOpenMenu).\n"
        "void CB2_InitStoryScreen(void);\n"
        "\n"
        "#endif // GUARD_STORY_SCREEN_H\n"
    )
    assert_no_accents(text, "story_screen.h")
    return text


def story_source_text() -> str:
    lines = [
        f"{STORY_MARKER}",
        "// Tela de Historia (v1.6): progresso da jornada em Hoenn.",
        "// Desenha de verdade: janela com titulo, contagem de insignias,",
        "// proximo desafio e a lista dos 8 lideres com (X) obtido /",
        "// ( ) a conquistar. Abre pelo menu Start (HISTORIA, 9a acao) e",
        "// volta ao campo com o menu Start reaberto.",
        "// Conteudo 100% dinamico: conta FLAG_BADGE01_GET..08 e mostra o",
        "// proximo lider; se FLAG_SYS_GAME_CLEAR, mostra a linha de campeao.",
        "// Sem SaveBlock novo, sem acento, 8o lider WALLACE (Emerald).",
        "// Padroes copiados do proprio codigo: CB2_OpenPokedex (limpeza de",
        "// VRAM + InitBgsFromTemplates + InitWindows + ShowBg) e",
        "// CB2_InitTrainerCard (ResetGpuRegs inline + task de input + fade).",
        "// Janela 26x18 = 468 tiles, baseBlock 0x8: termina em 0x1DB, antes",
        "// dos tiles da moldura (0x200/0x214) de LoadMessageBoxAndBorderGfx.",
        "// Nao usar 0x139 aqui: 0x139 + 468 passa de 0x200 e sobrescreveria",
        "// a moldura. static const em escopo de arquivo -> .rodata (seguro);",
        "// nenhum static inicializado nao-const (padrao .data da build #72).",
        "#include \"global.h\"",
        "#include \"bg.h\"",
        "#include \"event_data.h\"",
        "#include \"gpu_regs.h\"",
        "#include \"main.h\"",
        "#include \"malloc.h\"",
        "#include \"menu.h\"",
        "#include \"overworld.h\"",
        "#include \"palette.h\"",
        "#include \"scanline_effect.h\"",
        "#include \"sound.h\"",
        "#include \"sprite.h\"",
        "#include \"story_screen.h\"",
        "#include \"task.h\"",
        "#include \"text.h\"",
        "#include \"window.h\"",
        "#include \"constants/rgb.h\"",
        "#include \"constants/songs.h\"",
        "",
        "enum",
        "{",
        "    WIN_STORY,",
        "};",
        "",
        "static const struct BgTemplate sStoryScreenBgTemplates[] =",
        "{",
        "    {",
        "        .bg = 0,",
        "        .charBaseIndex = 2,",
        "        .mapBaseIndex = 31,",
        "        .screenSize = 0,",
        "        .paletteMode = 0,",
        "        .priority = 0,",
        "        .baseTile = 0",
        "    },",
        "};",
        "",
        "static const struct WindowTemplate sStoryScreenWindowTemplates[] =",
        "{",
        "    {",
        "        .bg = 0,",
        "        .tilemapLeft = 2,",
        "        .tilemapTop = 1,",
        "        .width = 26,",
        "        .height = 18,",
        "        .paletteNum = 15,",
        "        .baseBlock = 0x8",
        "    },",
        "    DUMMY_WIN_TEMPLATE",
        "};",
        "",
        "// Insignias: 0..8 (indice = n. de insignias obtidas).",
        "static const u8 sStoryTitle[] = _(\"HISTORIA DE HOENN\");",
        "static const u8 sStoryHint[] = _(\"A: VOLTAR\");",
        "static const u8 sStoryChampionLine[] = _(\"VOCE E O CAMPEAO DE HOENN\");",
        "",
        "static const u8 sStoryCount0[] = _(\"INSIGNIAS: 0 / 8\");",
        "static const u8 sStoryCount1[] = _(\"INSIGNIAS: 1 / 8\");",
        "static const u8 sStoryCount2[] = _(\"INSIGNIAS: 2 / 8\");",
        "static const u8 sStoryCount3[] = _(\"INSIGNIAS: 3 / 8\");",
        "static const u8 sStoryCount4[] = _(\"INSIGNIAS: 4 / 8\");",
        "static const u8 sStoryCount5[] = _(\"INSIGNIAS: 5 / 8\");",
        "static const u8 sStoryCount6[] = _(\"INSIGNIAS: 6 / 8\");",
        "static const u8 sStoryCount7[] = _(\"INSIGNIAS: 7 / 8\");",
        "static const u8 sStoryCount8[] = _(\"INSIGNIAS: 8 / 8\");",
        "",
        "static const u8 *const sStoryCountLines[] =",
        "{",
        "    sStoryCount0,",
        "    sStoryCount1,",
        "    sStoryCount2,",
        "    sStoryCount3,",
        "    sStoryCount4,",
        "    sStoryCount5,",
        "    sStoryCount6,",
        "    sStoryCount7,",
        "    sStoryCount8,",
        "};",
        "",
        "// Proximo desafio: indice = n. de insignias obtidas.",
        "static const u8 sStoryObjective0[] = _(\"PROXIMO: DERROTE ROXANNE\");",
        "static const u8 sStoryObjective1[] = _(\"PROXIMO: DERROTE BRAWLY\");",
        "static const u8 sStoryObjective2[] = _(\"PROXIMO: DERROTE WATSON\");",
        "static const u8 sStoryObjective3[] = _(\"PROXIMO: DERROTE FLANNERY\");",
        "static const u8 sStoryObjective4[] = _(\"PROXIMO: DERROTE NORMAN\");",
        "static const u8 sStoryObjective5[] = _(\"PROXIMO: DERROTE WINONA\");",
        "static const u8 sStoryObjective6[] = _(\"PROXIMO: DERROTE TATE E LIZA\");",
        "static const u8 sStoryObjective7[] = _(\"PROXIMO: DERROTE WALLACE\");",
        "static const u8 sStoryObjective8[] = _(\"PROXIMO: DESAFIE A LIGA POKEMON\");",
        "",
        "static const u8 *const sStoryObjectives[] =",
        "{",
        "    sStoryObjective0,",
        "    sStoryObjective1,",
        "    sStoryObjective2,",
        "    sStoryObjective3,",
        "    sStoryObjective4,",
        "    sStoryObjective5,",
        "    sStoryObjective6,",
        "    sStoryObjective7,",
        "    sStoryObjective8,",
        "};",
        "",
        "// Lideres na ordem das insignias (1..8). Coluna da esquerda:",
        "// 1..4; coluna da direita: 5..8.",
        "static const u8 sStoryLeaderDone0[] = _(\"ROXANNE (X)\");",
        "static const u8 sStoryLeaderDone1[] = _(\"BRAWLY (X)\");",
        "static const u8 sStoryLeaderDone2[] = _(\"WATSON (X)\");",
        "static const u8 sStoryLeaderDone3[] = _(\"FLANNERY (X)\");",
        "static const u8 sStoryLeaderDone4[] = _(\"NORMAN (X)\");",
        "static const u8 sStoryLeaderDone5[] = _(\"WINONA (X)\");",
        "static const u8 sStoryLeaderDone6[] = _(\"TATE E LIZA (X)\");",
        "static const u8 sStoryLeaderDone7[] = _(\"WALLACE (X)\");",
        "static const u8 sStoryLeaderTodo0[] = _(\"ROXANNE ( )\");",
        "static const u8 sStoryLeaderTodo1[] = _(\"BRAWLY ( )\");",
        "static const u8 sStoryLeaderTodo2[] = _(\"WATSON ( )\");",
        "static const u8 sStoryLeaderTodo3[] = _(\"FLANNERY ( )\");",
        "static const u8 sStoryLeaderTodo4[] = _(\"NORMAN ( )\");",
        "static const u8 sStoryLeaderTodo5[] = _(\"WINONA ( )\");",
        "static const u8 sStoryLeaderTodo6[] = _(\"TATE E LIZA ( )\");",
        "static const u8 sStoryLeaderTodo7[] = _(\"WALLACE ( )\");",
        "",
        "static const u8 *const sStoryLeadersDone[] =",
        "{",
        "    sStoryLeaderDone0,",
        "    sStoryLeaderDone1,",
        "    sStoryLeaderDone2,",
        "    sStoryLeaderDone3,",
        "    sStoryLeaderDone4,",
        "    sStoryLeaderDone5,",
        "    sStoryLeaderDone6,",
        "    sStoryLeaderDone7,",
        "};",
        "",
        "static const u8 *const sStoryLeadersTodo[] =",
        "{",
        "    sStoryLeaderTodo0,",
        "    sStoryLeaderTodo1,",
        "    sStoryLeaderTodo2,",
        "    sStoryLeaderTodo3,",
        "    sStoryLeaderTodo4,",
        "    sStoryLeaderTodo5,",
        "    sStoryLeaderTodo6,",
        "    sStoryLeaderTodo7,",
        "};",
        "",
        "static const u16 sStoryBadgeFlags[NUM_BADGES] =",
        "{",
        "    FLAG_BADGE01_GET,",
        "    FLAG_BADGE02_GET,",
        "    FLAG_BADGE03_GET,",
        "    FLAG_BADGE04_GET,",
        "    FLAG_BADGE05_GET,",
        "    FLAG_BADGE06_GET,",
        "    FLAG_BADGE07_GET,",
        "    FLAG_BADGE08_GET,",
        "};",
        "",
        "static void VBlankCB_StoryScreen(void);",
        "static void CB2_StoryScreen(void);",
        "static void Task_StoryScreenInput(u8 taskId);",
        "static void Task_StoryScreenFadeOut(u8 taskId);",
        "static u8 StoryScreen_CountBadges(void);",
        "static void StoryScreen_Draw(void);",
        "",
        "static void VBlankCB_StoryScreen(void)",
        "{",
        "    LoadOam();",
        "    ProcessSpriteCopyRequests();",
        "    TransferPlttBuffer();",
        "}",
        "",
        "static void CB2_StoryScreen(void)",
        "{",
        "    RunTasks();",
        "    AnimateSprites();",
        "    BuildOamBuffer();",
        "    UpdatePaletteFade();",
        "}",
        "",
        "static void Task_StoryScreenInput(u8 taskId)",
        "{",
        "    if (gPaletteFade.active)",
        "        return;",
        "",
        "    if (JOY_NEW(A_BUTTON | B_BUTTON | START_BUTTON))",
        "    {",
        "        PlaySE(SE_SELECT);",
        "        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);",
        "        gTasks[taskId].func = Task_StoryScreenFadeOut;",
        "    }",
        "}",
        "",
        "static void Task_StoryScreenFadeOut(u8 taskId)",
        "{",
        "    if (!UpdatePaletteFade())",
        "    {",
        "        DestroyTask(taskId);",
        "        SetMainCallback2(CB2_ReturnToFieldWithOpenMenu);",
        "    }",
        "}",
        "",
        "static u8 StoryScreen_CountBadges(void)",
        "{",
        "    u8 i;",
        "    u8 badges = 0;",
        "",
        "    for (i = 0; i < NUM_BADGES; i++)",
        "    {",
        "        if (FlagGet(sStoryBadgeFlags[i]))",
        "            badges++;",
        "    }",
        "",
        "    return badges;",
        "}",
        "",
        "static void StoryScreen_Draw(void)",
        "{",
        "    u8 i;",
        "    u8 badges = StoryScreen_CountBadges();",
        "    const u8 *objective;",
        "",
        "    FillWindowPixelBuffer(WIN_STORY, PIXEL_FILL(1));",
        "    DrawStdWindowFrame(WIN_STORY, FALSE);",
        "    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, sStoryTitle, 8, 6, TEXT_SKIP_DRAW, NULL);",
        "    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, sStoryCountLines[badges], 8, 22, TEXT_SKIP_DRAW, NULL);",
        "    if (FlagGet(FLAG_SYS_GAME_CLEAR))",
        "        objective = sStoryChampionLine;",
        "    else",
        "        objective = sStoryObjectives[badges];",
        "    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, objective, 8, 38, TEXT_SKIP_DRAW, NULL);",
        "    for (i = 0; i < NUM_BADGES; i++)",
        "    {",
        "        const u8 *line;",
        "        u8 x = (i < 4) ? 8 : 104;",
        "        u8 y = 56 + (i % 4) * 16;",
        "",
        "        if (FlagGet(sStoryBadgeFlags[i]))",
        "            line = sStoryLeadersDone[i];",
        "        else",
        "            line = sStoryLeadersTodo[i];",
        "        AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, line, x, y, TEXT_SKIP_DRAW, NULL);",
        "    }",
        "    AddTextPrinterParameterized(WIN_STORY, FONT_NORMAL, sStoryHint, 8, 120, TEXT_SKIP_DRAW, NULL);",
        "    PutWindowTilemap(WIN_STORY);",
        "    CopyWindowToVram(WIN_STORY, COPYWIN_FULL);",
        "}",
        "",
        "// Maquina de estados copiada de CB2_OpenPokedex (case 0: default:",
        "// reentrada sempre reinicializa) com o ResetGpuRegs inline de",
        "// CB2_InitTrainerCard (ResetGpuRegs e estatico la; aqui sao as",
        "// mesmas chamadas publicas). ResetOtherVideoRegisters e estatico",
        "// em pokedex.c e NAO pode ser usado aqui.",
        "void CB2_InitStoryScreen(void)",
        "{",
        "    switch (gMain.state)",
        "    {",
        "    case 0:",
        "    default:",
        "        SetVBlankCallback(NULL);",
        "        SetHBlankCallback(NULL);",
        "        SetGpuReg(REG_OFFSET_DISPCNT, 0);",
        "        DmaFillLarge16(3, 0, (u8 *)VRAM, VRAM_SIZE, 0x1000);",
        "        DmaClear32(3, OAM, OAM_SIZE);",
        "        DmaClear16(3, PLTT, PLTT_SIZE);",
        "        gMain.state = 1;",
        "        break;",
        "    case 1:",
        "        ScanlineEffect_Stop();",
        "        ResetTasks();",
        "        ResetSpriteData();",
        "        ResetPaletteFade();",
        "        FreeAllSpritePalettes();",
        "        gMain.state++;",
        "        break;",
        "    case 2:",
        "        ResetBgsAndClearDma3BusyFlags(0);",
        "        InitBgsFromTemplates(0, sStoryScreenBgTemplates, ARRAY_COUNT(sStoryScreenBgTemplates));",
        "        ChangeBgX(0, 0, BG_COORD_SET);",
        "        ChangeBgY(0, 0, BG_COORD_SET);",
        "        SetBgTilemapBuffer(0, AllocZeroed(BG_SCREEN_SIZE));",
        "        InitWindows(sStoryScreenWindowTemplates);",
        "        DeactivateAllTextPrinters();",
        "        LoadMessageBoxAndBorderGfx();",
        "        StoryScreen_Draw();",
        "        gMain.state++;",
        "        break;",
        "    case 3:",
        "        // InitBgsFromTemplates NAO mostra os BGs: sem ShowBg(0) a",
        "        // tela fica preta (a Pokedex chama ShowBg no mesmo ponto).",
        "        ShowBg(0);",
        "        CopyBgTilemapBufferToVram(0);",
        "        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);",
        "        SetVBlankCallback(VBlankCB_StoryScreen);",
        "        SetMainCallback2(CB2_StoryScreen);",
        "        CreateTask(Task_StoryScreenInput, 0);",
        "        break;",
        "    }",
        "}",
        "",
    ]
    text = "\n".join(lines)
    assert_no_accents(text, "story_screen.c")
    return text


def patch_story_files(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    for relative, content in (
        ("include/story_screen.h", story_header_text()),
        ("src/story_screen.c", story_source_text()),
    ):
        path = root / relative
        if path.is_file():
            existing = path.read_text(encoding="utf-8")
            if existing == content:
                report_lines.append(f"[IGNORADO] {relative}: arquivo da v1.6 ja presente e identico.")
                continue
            if STORY_MARKER not in existing:
                raise SystemExit(
                    f"Patch safety check failed for {relative}: o arquivo ja existe "
                    f"mas nao e o da v1.6 (sem o marcador {STORY_MARKER}); remova-o "
                    f"manualmente antes de rodar este script."
                )
            raise SystemExit(
                f"Patch safety check failed for {relative}: o arquivo da v1.6 ja "
                f"existe mas o conteudo difere do gerado por este script; revise "
                f"manualmente antes de rodar de novo."
            )
        write_text(root, relative, content, dry_run=dry_run)
        tag = "SIMULADO (--dry-run)" if dry_run else "OK"
        report_lines.append(f"[{tag}] {relative}: criado (tela desenhada de verdade, nao stub).")


def patch_start_menu_include(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    if '#include "story_screen.h"' in src:
        report_lines.append(f"[IGNORADO] {path}: #include \"story_screen.h\" ja presente.")
        return
    anchor = '#include "start_menu.h"\n'
    addition = '#include "story_screen.h"\n'
    updated = replace_exact(src, anchor, anchor + addition, 1, "start_menu.c story include")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: incluido \"story_screen.h\" (declara CB2_InitStoryScreen).")


def patch_start_menu_enum(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    # Guarda precisa: a entrada do enum NAO tem virgula (e a ultima);
    # checar so "MENU_ACTION_STORY" sem virgula falharia porque a
    # primeira execucao deixa "MENU_ACTION_STORY\n};" (sem virgula).
    if "    MENU_ACTION_STORY\n};" in src:
        report_lines.append(f"[IGNORADO] {path}: MENU_ACTION_STORY ja presente no enum.")
        return
    old = "    MENU_ACTION_PYRAMID_BAG\n};"
    new = "    MENU_ACTION_PYRAMID_BAG,\n    MENU_ACTION_STORY\n};"
    updated = replace_exact(src, old, new, 1, "start_menu.c story enum")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: MENU_ACTION_STORY adicionado ao enum (apos PYRAMID_BAG).")


def patch_start_menu_fwd_decl(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    if "static bool8 StartMenuStoryCallback(void);" in src:
        report_lines.append(f"[IGNORADO] {path}: declaracao antecipada de StartMenuStoryCallback ja presente.")
        return
    anchor = "static bool8 StartMenuBattlePyramidBagCallback(void);"
    addition = "\nstatic bool8 StartMenuStoryCallback(void);"
    updated = replace_exact(src, anchor, anchor + addition, 1, "start_menu.c story fwd decl")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: declaracao antecipada de StartMenuStoryCallback.")


def patch_start_menu_label(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    if "sStartMenuGridLabel_Historia" in src:
        report_lines.append(f"[IGNORADO] {path}: rotulo HISTORIA ja presente.")
        return
    anchor = "static const struct MenuAction sStartMenuItems[] ="
    addition = (
        "// Tela de Historia (v1.6): rotulo pt-BR sem acento, definido ANTES\n"
        "// de sStartMenuItems porque o item do menu usa o mesmo texto que\n"
        "// a grade (indice por acao). Definido aqui, nao no bloco da grade,\n"
        "// para nao precisar de declaracao antecipada de array.\n"
        "static const u8 sStartMenuGridLabel_Historia[] = _(\"HISTORIA\");\n\n"
    )
    updated = replace_exact(src, anchor, addition + anchor, 1, "start_menu.c story label")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: rotulo \"HISTORIA\" definido antes de sStartMenuItems.")


def patch_start_menu_items(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    if "[MENU_ACTION_STORY]" in src:
        report_lines.append(f"[IGNORADO] {path}: entrada MENU_ACTION_STORY ja presente em sStartMenuItems.")
        return
    anchor = "    [MENU_ACTION_PYRAMID_BAG]     = {gText_MenuBag,     {.u8_void = StartMenuBattlePyramidBagCallback}}"
    # PYRAMID_BAG era a ultima entrada (sem virgula): a virgula vai nela.
    addition = ",\n    [MENU_ACTION_STORY]         = {sStartMenuGridLabel_Historia, {.u8_void = StartMenuStoryCallback}},"
    updated = replace_exact(src, anchor, anchor + addition, 1, "start_menu.c story menu item")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: HISTORIA adicionada a sStartMenuItems (texto + callback).")


BUILD_NORMAL_OLD = (
    "static void BuildNormalStartMenu(void)\n"
    "{\n"
    "    if (FlagGet(FLAG_SYS_POKEDEX_GET) == TRUE)\n"
    "    {\n"
    "        AddStartMenuAction(MENU_ACTION_POKEDEX);\n"
    "    }\n"
    "    if (FlagGet(FLAG_SYS_POKEMON_GET) == TRUE)\n"
    "    {\n"
    "        AddStartMenuAction(MENU_ACTION_POKEMON);\n"
    "    }\n"
    "\n"
    "    AddStartMenuAction(MENU_ACTION_BAG);\n"
    "\n"
    "    if (FlagGet(FLAG_SYS_POKENAV_GET) == TRUE)\n"
    "    {\n"
    "        AddStartMenuAction(MENU_ACTION_POKENAV);\n"
    "    }\n"
    "\n"
    "    AddStartMenuAction(MENU_ACTION_PLAYER);\n"
    "    AddStartMenuAction(MENU_ACTION_SAVE);\n"
    "    AddStartMenuAction(MENU_ACTION_OPTION);\n"
    "    AddStartMenuAction(MENU_ACTION_EXIT);\n"
    "}\n"
)

# Definicao pos-passo-10 (cadeia): apply_edu_start_menu.py reescreveu
# BuildNormalStartMenu para DEX e POKENAV entrarem SEMPRE na grade.
# Texto extraido da cadeia real (passos 01-10 com os scripts do repo):
# e a unica candidata que casa na cadeia (a vanilla tem 0 ocorrencias
# la). No vanilla, e esta que tem 0 ocorrencias e a OLD que casa 1x.
BUILD_NORMAL_CHAIN = (
    "static void BuildNormalStartMenu(void)\n"
    "{\n"
    "    // Grade 4x2 fixa: DEX e POKENAV entram sempre na grade.\n"
    "    // Antes, sem a flag eles nem entravam na lista: no comeco\n"
    "    // do jogo a grade tinha so 6 rotulos e as 2 celulas vazias\n"
    "    // quebravam a navegacao 2D (ex.: BAIXO na coluna 3 voltava\n"
    "    // para o comeco em vez de descer para o SAIR). Sem a flag,\n"
    "    // o rotulo fica apagado e o botao A nao faz nada\n"
    "    // (StartMenu_IsGridActionLocked).\n"
    "    AddStartMenuAction(MENU_ACTION_POKEDEX);\n"
    "    if (FlagGet(FLAG_SYS_POKEMON_GET) == TRUE)\n"
    "    {\n"
    "        AddStartMenuAction(MENU_ACTION_POKEMON);\n"
    "    }\n"
    "\n"
    "    AddStartMenuAction(MENU_ACTION_BAG);\n"
    "\n"
    "    AddStartMenuAction(MENU_ACTION_POKENAV);\n"
    "\n"
    "    AddStartMenuAction(MENU_ACTION_PLAYER);\n"
    "    AddStartMenuAction(MENU_ACTION_SAVE);\n"
    "    AddStartMenuAction(MENU_ACTION_OPTION);\n"
    "    AddStartMenuAction(MENU_ACTION_EXIT);\n"
    "}\n"
)


def patch_start_menu_build(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    # Ancoragem na DEFINICAO de BuildNormalStartMenu (regra do Muzi),
    # nao no prototipo e nao numa linha solta de AddStartMenuAction
    # (que se repete nos outros Build*StartMenu).
    if "AddStartMenuAction(MENU_ACTION_STORY);" in src:
        report_lines.append(f"[IGNORADO] {path}: HISTORIA ja ligada em BuildNormalStartMenu.")
        return
    # CORRECAO DA ANCORA (veredito do Muzi, TESTFIX): o passo 10
    # (apply_edu_start_menu.py) reescreveu BuildNormalStartMenu (DEX e
    # POKENAV entram sempre na grade), entao a definicao vanilla tem 0
    # ocorrencias na cadeia. Aceitam-se DUAS candidatas, nesta ordem:
    #   1. definicao pos-passo-10 (cadeia);
    #   2. definicao vanilla.
    # Cada uma tem que casar EXATAMENTE 1 vez; se nenhuma casar 1 vez,
    # falha alta (erro fatal + exit != 0) e nada e escrito. Uma ancora
    # curta (2 linhas) NAO serve: o trecho final
    # "AddStartMenuAction(MENU_ACTION_EXIT); }" ocorre 7x em
    # start_menu.c (verificado na cadeia), uma em cada Build*StartMenu.
    chain_count = src.count(BUILD_NORMAL_CHAIN)
    if chain_count == 1:
        anchor, which = BUILD_NORMAL_CHAIN, "cadeia (pos-passo-10)"
    elif chain_count > 1:
        raise SystemExit(
            "Patch safety check failed for start_menu.c BuildNormalStartMenu def: "
            f"ancora da cadeia ambigua, {chain_count} ocorrencias (esperado 1)"
        )
    else:
        vanilla_count = src.count(BUILD_NORMAL_OLD)
        if vanilla_count != 1:
            raise SystemExit(
                "Patch safety check failed for start_menu.c BuildNormalStartMenu def: "
                f"nenhuma ancora casou 1x (cadeia: {chain_count}, vanilla: {vanilla_count})"
            )
        anchor, which = BUILD_NORMAL_OLD, "vanilla"
    new = anchor.replace(
        "    AddStartMenuAction(MENU_ACTION_EXIT);\n}",
        "    AddStartMenuAction(MENU_ACTION_EXIT);\n"
        "    AddStartMenuAction(MENU_ACTION_STORY);\n}",
    )
    updated = replace_exact(src, anchor, new, 1, "start_menu.c BuildNormalStartMenu def")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{tag}] {path}: HISTORIA ligada em BuildNormalStartMenu ({which}; 9a acao, apos SAIR; "
        f"as 8 acoes mantem a posicao na grade)."
    )


POKEDEX_CALLBACK_OLD = (
    "static bool8 StartMenuPokedexCallback(void)\n"
    "{\n"
    "    if (!gPaletteFade.active)\n"
    "    {\n"
    "        IncrementGameStat(GAME_STAT_CHECKED_POKEDEX);\n"
    "        PlayRainStoppingSoundEffect();\n"
    "        RemoveExtraStartMenuWindows();\n"
    "        CleanupOverworldWindowsAndTilemaps();\n"
    "        SetMainCallback2(CB2_OpenPokedex);\n"
    "\n"
    "        return TRUE;\n"
    "    }\n"
    "\n"
    "    return FALSE;\n"
    "}\n"
)

STORY_CALLBACK_NEW = (
    "\n"
    "// Tela de Historia (v1.6): mesmo padrao de StartMenuPokedexCallback\n"
    "// (espera o fade, limpa as janelas do campo, troca o callback).\n"
    "// A volta e CB2_ReturnToFieldWithOpenMenu (a tela mesma escolhe),\n"
    "// entao o campo reabre com o menu Start aberto.\n"
    "static bool8 StartMenuStoryCallback(void)\n"
    "{\n"
    "    if (!gPaletteFade.active)\n"
    "    {\n"
    "        PlayRainStoppingSoundEffect();\n"
    "        RemoveExtraStartMenuWindows();\n"
    "        CleanupOverworldWindowsAndTilemaps();\n"
    "        SetMainCallback2(CB2_InitStoryScreen);\n"
    "\n"
    "        return TRUE;\n"
    "    }\n"
    "\n"
    "    return FALSE;\n"
    "}\n"
)


def patch_start_menu_callback(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    if "static bool8 StartMenuStoryCallback(void)\n{" in src:
        report_lines.append(f"[IGNORADO] {path}: StartMenuStoryCallback ja definida.")
        return
    updated = replace_exact(
        src, POKEDEX_CALLBACK_OLD, POKEDEX_CALLBACK_OLD + STORY_CALLBACK_NEW, 1,
        "start_menu.c story callback def",
    )
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: StartMenuStoryCallback definida (SetMainCallback2(CB2_InitStoryScreen)).")


GRID_LABELS_OLD = (
    "static const u8 *const sStartMenuGridLabels[] = {\n"
    "    sStartMenuGridLabel_Dex,\n"
    "    sStartMenuGridLabel_Pkmn,\n"
    "    sStartMenuGridLabel_Bolsa,\n"
    "    sStartMenuGridLabel_Pokenav,\n"
    "    sStartMenuGridLabel_Trein,\n"
    "    sStartMenuGridLabel_Salvar,\n"
    "    sStartMenuGridLabel_Opcoes,\n"
    "    sStartMenuGridLabel_Sair,\n"
    "};\n"
)

GRID_LABELS_NEW = (
    "static const u8 *const sStartMenuGridLabels[] = {\n"
    "    sStartMenuGridLabel_Dex,\n"
    "    sStartMenuGridLabel_Pkmn,\n"
    "    sStartMenuGridLabel_Bolsa,\n"
    "    sStartMenuGridLabel_Pokenav,\n"
    "    sStartMenuGridLabel_Trein,\n"
    "    sStartMenuGridLabel_Salvar,\n"
    "    sStartMenuGridLabel_Opcoes,\n"
    "    sStartMenuGridLabel_Sair,\n"
    "    // A grade desenha por INDICE DE ACAO (nao por posicao): os indices\n"
    "    // 8..12 sao as acoes dos menus Safari/Link/Fronteira, que antes caiam\n"
    "    // no fallback (sStartMenuItems[action].text). Os textos abaixo sao\n"
    "    // IDENTICOS ao fallback, entao nada muda para esses menus.\n"
    "    gText_MenuRetire,  // MENU_ACTION_RETIRE_SAFARI\n"
    "    gText_MenuPlayer,  // MENU_ACTION_PLAYER_LINK\n"
    "    gText_MenuRest,    // MENU_ACTION_REST_FRONTIER\n"
    "    gText_MenuRetire,  // MENU_ACTION_RETIRE_FRONTIER\n"
    "    gText_MenuBag,     // MENU_ACTION_PYRAMID_BAG\n"
    "    sStartMenuGridLabel_Historia,  // MENU_ACTION_STORY\n"
    "};\n"
)

GRID_COMMENT_OLD = (
    "// Grade estilo Sword/Shield: rotulos curtos em pt-BR sem acento numa\n"
    "// grade 4x2 (mesma ordem e funcao do menu original). A selecao e\n"
    "// indicada pela cor do rotulo (azul); nao ha seta de cursor.\n"
    "// Janela 21x6 tiles = 126 tiles, mesmo custo de VRAM da janela\n"
    "// vertical original, entao a alocacao em campo nao muda.\n"
)

GRID_COMMENT_NEW = (
    "// Grade estilo Sword/Shield: rotulos curtos em pt-BR sem acento numa\n"
    "// grade 4x2 (4x3 com HISTORIA, a 9a acao). A selecao e indicada pela\n"
    "// cor do rotulo (azul); nao ha seta de cursor.\n"
    "// Janela 21x7 tiles = 147 tiles (a vertical original tinha 126;\n"
    "// +21 tiles para a 3a linha, onde fica HISTORIA). A base 0x139\n"
    "// continua livre ate 0x200 (moldura da caixa de mensagem).\n"
)


def patch_start_menu_grid(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/start_menu.c"
    src = read_text(root, path)
    # So faz sentido na cadeia (grade SwSh presente). No vanilla nao ha
    # grade: a lista vertical mostra os 9 itens sozinha.
    if "SWSH START MENU GRID START" not in src:
        report_lines.append(
            f"[VANILLA] {path}: grade SwSh ausente (arvore sem apply_edu_start_menu.py); "
            f"a lista vertical original mostra HISTORIA sozinha; nada a estender."
        )
        return
    if "sStartMenuGridLabel_Historia,  // MENU_ACTION_STORY" in src:
        report_lines.append(f"[IGNORADO] {path}: grade ja estendida para HISTORIA (14 rotulos).")
        return
    updated = replace_exact(src, GRID_LABELS_OLD, GRID_LABELS_NEW, 1, "start_menu.c grid labels 14")
    updated = replace_exact(updated, GRID_COMMENT_OLD, GRID_COMMENT_NEW, 1, "start_menu.c grid comment 21x7")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(
        f"[{tag}] {path}: grade estendida para 14 rotulos (indice por acao; "
        f"HISTORIA no indice MENU_ACTION_STORY); janela comentada como 21x7."
    )


def patch_start_menu_window(root: Path, dry_run: bool, report_lines: list[str]) -> None:
    path = "src/menu.c"
    src = read_text(root, path)
    # So faz sentido na cadeia (janela fixa 21x6 da grade). No vanilla a
    # janela e dinamica ((numActions * 2) + 2) e cresce sozinha.
    if "SWSH START MENU GRID WINDOW START" not in src:
        report_lines.append(
            f"[VANILLA] {path}: janela da grade ausente (arvore sem apply_edu_start_menu.py); "
            f"a janela vertical original cresce sozinha com 9 acoes; nada a mudar."
        )
        return
    if "AddWindowParameterized(0, 4, 7, 21, 7, 15, 0x139)" in src:
        report_lines.append(f"[IGNORADO] {path}: janela do menu ja esta 21x7.")
        return
    old_call = "sStartMenuWindowId = AddWindowParameterized(0, 4, 7, 21, 6, 15, 0x139);"
    new_call = "sStartMenuWindowId = AddWindowParameterized(0, 4, 7, 21, 7, 15, 0x139);"
    updated = replace_exact(src, old_call, new_call, 1, "menu.c grid window 21x7")
    old_comment = (
        "// Grade 4x2: janela 21x6 tiles (126 tiles, mesmo custo da janela\n"
        "// vertical original) centralizada na tela; cabem os 8 rotulos.\n"
    )
    new_comment = (
        "// Grade 4x2 (4x3 com HISTORIA): janela 21x7 tiles (147 tiles, +21\n"
        "// para a 3a linha) centralizada na tela; cabem os 9 rotulos.\n"
    )
    updated = replace_exact(updated, old_comment, new_comment, 1, "menu.c grid window comment")
    write_text(root, path, updated, dry_run=dry_run)
    tag = "SIMULADO (--dry-run)" if dry_run else "OK"
    report_lines.append(f"[{tag}] {path}: janela do menu inicial 21x6 -> 21x7 tiles (147 tiles).")


def write_report(root: Path, report_lines: list[str], dry_run: bool) -> None:
    header = [
        "RELATORIO DE ALTERACOES - TELA DE HISTORIA v1.6 (POKEMON EMERALD: GENERATIONS)",
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Modo: {'DRY-RUN (nenhum arquivo modificado no disco)' if dry_run else 'APLICADO'}",
        "HISTORIA no menu Start (9a acao) + tela de progresso desenhada de verdade (titulo, insignias, proximo desafio, 8 lideres).",
        "Step no workflow (depois de instalar os icones do menu Start, antes das correcoes de texto v1.5):",
        "      - name: Apply Story screen v1.6",
        "        run: |",
        "          python3 \"$GITHUB_WORKSPACE/scripts/apply_story_screen.py\" \"$GITHUB_WORKSPACE/upstream\"",
        "Regras: Gen I-III (386), pt-BR sem acento, sem SaveBlock novo, 8o lider WALLACE, sem TEXT_COLOR_BLACK/COMPOUND_STRING, sem static inicializado nao-const.",
        "=" * 78,
    ]
    write_text(
        root,
        "build/story_screen_report.txt",
        "\n".join(header + report_lines) + "\n",
        dry_run=dry_run,
    )
    if dry_run:
        print("Modo --dry-run ativo: nenhum arquivo ou relatorio foi gravado no disco.")
    else:
        print("Relatorio gerado em: build/story_screen_report.txt")


def apply_all(root: Path, dry_run: bool, report_lines: list[str], do_report: bool = True) -> None:
    patch_story_files(root, dry_run, report_lines)
    patch_start_menu_include(root, dry_run, report_lines)
    patch_start_menu_enum(root, dry_run, report_lines)
    patch_start_menu_fwd_decl(root, dry_run, report_lines)
    patch_start_menu_label(root, dry_run, report_lines)
    patch_start_menu_items(root, dry_run, report_lines)
    patch_start_menu_build(root, dry_run, report_lines)
    patch_start_menu_callback(root, dry_run, report_lines)
    patch_start_menu_grid(root, dry_run, report_lines)
    patch_start_menu_window(root, dry_run, report_lines)
    if do_report:
        write_report(root, report_lines, dry_run=dry_run)


def main() -> None:
    root, dry_run = parse_args(sys.argv[1:])
    if not dry_run:
        # Falha alta ANTES de escrever qualquer coisa: uma passada
        # completa em dry-run verifica todas as ancoras (replace_exact
        # falha se a contagem nao for 1) e as regras dos arquivos novos.
        # Se ela falhar, nenhum arquivo foi tocado.
        apply_all(root, True, [], do_report=False)
    report_lines: list[str] = []
    apply_all(root, dry_run, report_lines)
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()
```

— Jim
