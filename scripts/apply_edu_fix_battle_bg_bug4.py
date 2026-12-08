#!/usr/bin/env python3
"""Corrige o Bug 4 da v1.5 (fundo da batalha todo vermelho/embaralhado)
para o Pokemon Emerald: Generations (v1.5.1, item 4 da lista de
correcoes pos-teste v1.5).

Diagnostico (verificado contra o upstream limpo, pin Modern Emerald
ff218fcf18679e87e61a2b2523c83aa9e3f0df69; detalhes em
correcoes-minhas-v16/findings-bug4.md):

1. Impressao digital do pixel (prova): no screenshot da batalha da
   v1.5, o campo e vermelho puro (255,0,0) com tracos brancos e um
   filete azul na borda. Isso e EXATAMENTE a paleta da caixa de
   texto (graphics/battle_interface/textbox_0.pal: indice 1 =
   branco, indice 2 = vermelho puro, indice 3 = azul 82,98,156).
   Nenhuma paleta de terreno do pack Vanilla+ contem vermelho, e
   os tiles do terreno (listras) e o tilemap carregam certos. Ou
   seja: so a paleta no slot 2 de BG esta errada no momento do menu
   de acao, nao os tiles nem o tilemap.

2. NENHUMA configuracao foi provada como causa. Auditoria completa:
   nenhuma das 10 opcoes de apply_edu_settings_wiring.py (versao
   do repo) toca em paleta, slot de BG, gBattleTerrain ou campo de
   batalha do SaveBlock2; a entrada da batalha so le
   optionsBattleStyle e optionsBattleSceneOff
   (src/battle_main.c:3132 e arredores); gBattleTerrain e
   recalculado a cada batalha por BattleSetup_GetTerrainId
   (src/battle_setup.c:653), que so devolve 0..9 por construcao;
   sBattleTerrainTable (src/battle_bg.c:620) e os dados do pack
   Vanilla+ (12 terrenos, paletas verdes, sem vermelho) estao
   corretos; as fatias BW da v1.5 nao escrevem nos slots 2-4
   (fatia 1 e no-op documentado, fatia 2 usa so o slot 6).
   "Depois de mudar configuracoes" e, pelo codigo, provavelmente
   coincidencia da ordem dos testes. O escritor exato da paleta
   errada nao pode ser provado so pelo codigo - o relatorio lista
   os testes de mGBA que confirmariam (terreno, cena ON/OFF,
   abrir opcoes sem mudar nada). A defesa e implementada mesmo
   assim, abaixo.

3. Defeito estatico real encontrado no caminho: LoadChosenBattleElement
   (src/battle_bg.c:1240) casos 2..6 NUNCA sao chamados neste pin
   (as unicas chamadas sao `for (i = 0; i < 2; i++)` em
   src/battle_main.c:2386 e 2485 - so os casos 0 e 1, tiles e
   tilemap da caixa de texto). A UNICA carga do terreno e
   DrawMainBattleBackground(), via LoadBattleTextboxAndBackground()
   na entrada da batalha (src/battle_main.c:682). Qualquer hook
   dentro de LoadChosenBattleElement seria codigo morto.

4. A tentativa do Gemini (fix_bug4_v15.py) tinha os problemas
   apontados pelo Jim e mais dois:
   - Ponto 1 do Jim PROCEDE: o audit so lista linhas com
     palavras-chave e chuta uma "causa tipica" generica, nunca diz
     QUAL configuracao causa o bug.
   - Ponto 2 do Jim PROCEDE: as funcoes novas nunca sao chamadas.
     O hook testa `if "EduBug4_ReloadBattleTerrainSafe(" not in
     content` DEPOIS de inserir o bloco que DEFINE essa funcao - a
     definicao contem a string procurada, entao a chamada nunca
     entra. Alem disso a chamada seria fixa em (0, 2), sempre
     terreno plain, e nao o terreno real da batalha.
   - Defeito extra 1: NAO existe `void LoadBattleBg` em
     battle_bg.c (as funcoes reais sao DrawMainBattleBackground e
     LoadChosenBattleElement), entao o bloco seria anexado no fim
     do arquivo como codigo morto.
   - Defeito extra 2: DecompressAndCopyTileDataToVram(1, tiles, 0,
     0, 0) carrega no charblock do BG1 (o do fundo de entrada), nao
     no charblock 2 do terreno; e DecompressAndCopyTileDataToVram
     (2, tilemap, 0, 0, 0) passa um tilemap como se fosse tile data
     (a funcao existe, include/menu.h:74, mas e para tiles, nao
     para tilemap - tilemap vai para o endereco de tela via
     LZDecompressVram).
   - Ponto 3 do Jim (caminhos graphics/battle_environment) NAO
     aparece nesta versao: ela ja usa graphics/battle_terrain/
     (plain, cave, pond_water).
   - Ponto 4 do Jim (criar src/edu_battle_bg.c novo) NAO aparece
     nesta versao: ela mexe so no src/battle_bg.c.

Correcao (usa so mecanismos que ja existem no vanilla, dentro do
src/battle_bg.c que ja existe, sem criar .c novo):

1. EduBug4_ClampBattleTerrain(): limita gBattleTerrain a 0..9
   (BATTLE_TERRAIN_GRASS..BATTLE_TERRAIN_PLAIN,
   include/constants/battle.h:301-310; nao existe
   BATTLE_TERRAIN_COUNT neste pin) antes de qualquer leitura de
   sBattleTerrainTable. Chamada no inicio de
   DrawMainBattleBackground(), de DrawBattleEntryBackground() e de
   LoadChosenBattleElement() - os tres pontos que indexam a tabela
   (o ultimo hoje e codigo morto, mas fica protegido se a intro
   voltar a chama-lo).

2. EduBug4_ReloadBattleTerrain(): recarrega tiles + tilemap +
   paleta do terreno REAL no fim da entrada da batalha. Reusa
   DrawMainBattleBackground() - a mesma funcao que a entrada ja
   usa - para nao duplicar a logica de cena (Frontier/link,
   Groudon/Kyogre/Rayquaza, lider/campeao, GYM/MAGMA/AQUA e Elite
   Four) nem os simbolos de paleta. Chamada REAL, no fim de
   DrawBattleEntryBackground(), que e a ultima funcao de
   battle_bg.c que a entrada da batalha chama
   (CB2_InitBattleInternal, src/battle_main.c:682 e 685:
   LoadBattleTextboxAndBackground e depois
   DrawBattleEntryBackground; o caminho de link tambem a chama em
   src/battle_main.c:2283). Isso garante os slots 2-4 corretos no
   momento em que a intro comeca, com o terreno real - nunca fixo
   em plain.

Nao ha .c novo fora da lista do Makefile/ld_script, nenhum
estatico com inicializador em escopo de arquivo (regra do .data
da build #72): so duas funcoes static sem estado, chamadas dentro
de funcoes existentes. Nenhum include novo e necessario (battle.h
declara gBattleTerrain, battle_bg.h declara
DrawMainBattleBackground, constants/battle.h tem
BATTLE_TERRAIN_PLAIN - tudo ja incluido por battle_bg.c).
Sem acentos nos comentarios adicionados.
Idempotente: um marcador; a 2a execucao nao muda nada.

Files patched: src/battle_bg.c only.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

MARKER = "// Generations (v1.5.1, fix-bug4)"
REPORT_NAME = "edu_fix_battle_bg_bug4_report.txt"

# --- Helpers: inseridos antes de DrawMainBattleBackground (a tabela
# sBattleTerrainTable ja esta definida acima, na linha ~620, e
# gBattleTerrain / BATTLE_TERRAIN_PLAIN ja sao visiveis via
# battle.h + constants/battle.h, incluidos por battle_bg.c).
HELPERS_OLD = "void DrawMainBattleBackground(void)\n{"
HELPERS_NEW = """// Generations (v1.5.1, fix-bug4): o fundo da batalha aparecia todo
// vermelho com listras porque, no momento do menu de acao, o slot 2
// de paleta de BG continha a paleta da caixa de texto (indice 1 =
// branco, indice 2 = vermelho puro) em vez da paleta do terreno.
// Os tiles e o tilemap carregavam certos; so a paleta estava
// errada. A carga do terreno em si (DrawMainBattleBackground) esta
// correta no codigo e nos dados, e nenhuma opcao de configuracao
// toca em paleta, BG ou terreno (ver findings-bug4.md); a defesa
// aqui e dupla:
// (1) EduBug4_ClampBattleTerrain limita gBattleTerrain a 0..9
// (BATTLE_TERRAIN_GRASS..BATTLE_TERRAIN_PLAIN) antes de qualquer
// leitura de sBattleTerrainTable - um indice fora da faixa leria
// .rodata fora da tabela.
// (2) EduBug4_ReloadBattleTerrain recarrega tiles + tilemap +
// paleta do terreno REAL no fim da entrada da batalha, com chamada
// real (DrawMainBattleBackground, que ja le o terreno atual),
// garantindo os slots 2-4 corretos quando a intro comeca.
// Nenhum .c novo, nenhum estatico com inicializador em escopo de
// arquivo (regra do .data da build #72), nenhum simbolo novo fora
// deste arquivo, nenhuma funcao nova chamada com terreno fixo.
static void EduBug4_ClampBattleTerrain(void)
{
    if (gBattleTerrain > BATTLE_TERRAIN_PLAIN)
        gBattleTerrain = BATTLE_TERRAIN_PLAIN;
}

static void EduBug4_ReloadBattleTerrain(void)
{
    // Recarrega o fundo do terreno com o terreno real da batalha
    // (gBattleTerrain, ja limitado). Reusa DrawMainBattleBackground
    // para nao duplicar a logica de cena (Frontier/link,
    // Groudon/Kyogre/Rayquaza, lider/campeao, GYM/MAGMA/AQUA e
    // Elite Four) nem os simbolos de paleta - a mesma funcao que a
    // entrada da batalha ja usa.
    DrawMainBattleBackground();
}

void DrawMainBattleBackground(void)
{"""

# --- 1. Clamp no inicio de DrawMainBattleBackground (protege a
# leitura da tabela no caso MAP_BATTLE_SCENE_NORMAL).
CLAMP_MAIN_OLD = """void DrawMainBattleBackground(void)
{
    if (gBattleTypeFlags & (BATTLE_TYPE_LINK | BATTLE_TYPE_FRONTIER | BATTLE_TYPE_EREADER_TRAINER | BATTLE_TYPE_RECORDED_LINK))"""
CLAMP_MAIN_NEW = """void DrawMainBattleBackground(void)
{
    EduBug4_ClampBattleTerrain();
    if (gBattleTypeFlags & (BATTLE_TYPE_LINK | BATTLE_TYPE_FRONTIER | BATTLE_TYPE_EREADER_TRAINER | BATTLE_TYPE_RECORDED_LINK))"""

# --- 2. Clamp no inicio de DrawBattleEntryBackground (protege a
# leitura da tabela de entryTileset/entryTilemap).
CLAMP_ENTRY_OLD = """void DrawBattleEntryBackground(void)
{
    if (gBattleTypeFlags & BATTLE_TYPE_LINK)"""
CLAMP_ENTRY_NEW = """void DrawBattleEntryBackground(void)
{
    EduBug4_ClampBattleTerrain();
    if (gBattleTypeFlags & BATTLE_TYPE_LINK)"""

# --- 3. Recarga no FIM de DrawBattleEntryBackground: e a ultima
# funcao de battle_bg.c que a entrada da batalha chama, entao esta
# e a ultima chance de garantir os slots 2-4 corretos antes da
# intro. A ancora e o fecho do ultimo else (cena diferente de
# NORMAL) seguido do fecho da funcao e da assinatura de
# LoadChosenBattleElement - combinacao unica no arquivo.
RELOAD_OLD = """        if (GetCurrentMapBattleScene() == MAP_BATTLE_SCENE_NORMAL)
        {
            LZDecompressVram(sBattleTerrainTable[gBattleTerrain].entryTileset, (void *)(BG_CHAR_ADDR(1)));
            LZDecompressVram(sBattleTerrainTable[gBattleTerrain].entryTilemap, (void *)(BG_SCREEN_ADDR(28)));
        }
        else
        {
            LZDecompressVram(gBattleTerrainAnimTiles_Building, (void *)(BG_CHAR_ADDR(1)));
            LZDecompressVram(gBattleTerrainAnimTilemap_Building, (void *)(BG_SCREEN_ADDR(28)));
        }
    }
}

bool8 LoadChosenBattleElement(u8 caseId)"""
RELOAD_NEW = """        if (GetCurrentMapBattleScene() == MAP_BATTLE_SCENE_NORMAL)
        {
            LZDecompressVram(sBattleTerrainTable[gBattleTerrain].entryTileset, (void *)(BG_CHAR_ADDR(1)));
            LZDecompressVram(sBattleTerrainTable[gBattleTerrain].entryTilemap, (void *)(BG_SCREEN_ADDR(28)));
        }
        else
        {
            LZDecompressVram(gBattleTerrainAnimTiles_Building, (void *)(BG_CHAR_ADDR(1)));
            LZDecompressVram(gBattleTerrainAnimTilemap_Building, (void *)(BG_SCREEN_ADDR(28)));
        }
    }

    // Generations (v1.5.1, fix-bug4): recarrega o fundo do terreno
    // (tiles + tilemap + paleta) com o terreno REAL da batalha, no
    // fim da entrada. DrawBattleEntryBackground e a ultima funcao
    // de battle_bg.c que a entrada chama (CB2_InitBattleInternal:
    // LoadBattleTextboxAndBackground e depois
    // DrawBattleEntryBackground), entao aqui os slots 2-4 ficam
    // garantidos corretos quando a intro comeca. Nao e fixo em
    // plain: DrawMainBattleBackground le gBattleTerrain (ja
    // limitado) e a cena atual.
    EduBug4_ReloadBattleTerrain();
}

bool8 LoadChosenBattleElement(u8 caseId)"""

# --- 4. Clamp no inicio de LoadChosenBattleElement (protege os
# casos 3/4/5, hoje codigo morto - ver docstring - mas que indexam
# a tabela; fica protegido se a intro voltar a chama-los).
CLAMP_CHOSEN_OLD = """bool8 LoadChosenBattleElement(u8 caseId)
{
    bool8 ret = FALSE;"""
CLAMP_CHOSEN_NEW = """bool8 LoadChosenBattleElement(u8 caseId)
{
    bool8 ret = FALSE;

    EduBug4_ClampBattleTerrain();"""


def read_text(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"Required source file not found: {path}")
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8", newline="\n")


def replace_exact(content: str, old: str, new: str, expected: int, label: str) -> str:
    found = content.count(old)
    if found != expected:
        raise SystemExit(
            f"Patch safety check failed for {label}: expected {expected} occurrence(s), found {found}"
        )
    return content.replace(old, new)


def build_report(changes: list[str]) -> str:
    lines = [
        "Pokemon Emerald: Generations - fundo da batalha (Bug 4, v1.5.1)",
        "Script: scripts/apply_edu_fix_battle_bg_bug4.py",
        "Files patched: src/battle_bg.c only",
        "",
        "Diagnostico (resumo; completo em findings-bug4.md):",
        "- Screenshot v1.5: campo vermelho puro (255,0,0) + tracos",
        "  brancos = paleta da caixa de texto no slot 2 de BG, nao a",
        "  paleta do terreno. Tiles e tilemap do terreno carregam",
        "  certos; so a paleta estava errada.",
        "- NENHUMA configuracao foi provada como causa: nenhuma",
        "  opcao do wiring toca em paleta, BG ou terreno; o indice",
        "  de terreno e recalculado a cada batalha (0..9); tabela e",
        "  dados do pack Vanilla+ verificados corretos; fatias BW",
        "  nao escrevem nos slots 2-4.",
        "- LoadChosenBattleElement casos 2..6 nunca sao chamados",
        "  neste pin (so i < 2 em battle_main.c:2386,2485): a unica",
        "  carga do terreno e DrawMainBattleBackground na entrada.",
        "",
        "Defects fixed:",
    ]
    lines.extend(f"- {c}" for c in changes)
    lines.extend(
        [
            "",
            "Verify in mGBA: entrar em batalha selvagem e de treinador",
            "em grama, caverna, agua e cidade (PLAIN), com Battle",
            "Scene ON e OFF, e com as opcoes de QoL ligadas e",
            "desligadas: o fundo mostra o terreno correto (verde na",
            "grama, sem vermelho), o menu LUTAR/BOLSA/POKEMON/FUGIR",
            "aparece normal e a batalha segue. Se o vermelho voltar,",
            "anotar o terreno, a cena e o que foi mudado nas opcoes",
            "antes da batalha (ver findings-bug4.md, secao de testes).",
        ]
    )
    return "\n".join(lines) + "\n"


def patch_battle_bg_bug4(root: Path, target: Path | None, dry_run: bool) -> str:
    changes: list[str] = []
    path = target if target is not None else root / "src" / "battle_bg.c"
    content = read_text(path)

    if MARKER in content:
        # Idempotente: verifica se os 3 pontos de clamp e o ponto de
        # recarga estao presentes; se algum faltar, o estado e
        # inconsistente e o script recusa (falha alta).
        if content.count("    EduBug4_ClampBattleTerrain();") != 3:
            raise SystemExit(
                "Inconsistent state in src/battle_bg.c: fix-bug4 marker "
                "present but the 3 clamp call sites are not all there. "
                "Refusing to patch."
            )
        if content.count("    EduBug4_ReloadBattleTerrain();") != 1:
            raise SystemExit(
                "Inconsistent state in src/battle_bg.c: fix-bug4 marker "
                "present but the reload call site is missing. Refusing "
                "to patch."
            )
        # 2 chamadas: uma em LoadBattleTextboxAndBackground (vanilla)
        # e uma no corpo do helper EduBug4_ReloadBattleTerrain.
        if content.count("    DrawMainBattleBackground();") != 2:
            raise SystemExit(
                "Inconsistent state in src/battle_bg.c: fix-bug4 marker "
                "present but the reload helper body is missing. "
                "Refusing to patch."
            )
        print("SKIPPED src/battle_bg.c: Bug 4 fix already applied.")
        return (
            "SKIPPED: marker already present in src/battle_bg.c, "
            "Bug 4 fix already applied; no changes made."
        )

    # Pre-condicoes (falha alta se o arquivo nao for o esperado).
    if "sBattleTerrainTable[gBattleTerrain].tileset" not in content:
        raise SystemExit(
            "Patch safety check failed: terrain table read not found in "
            "src/battle_bg.c; refusing to patch."
        )
    if "BATTLE_TERRAIN_PLAIN" not in content:
        raise SystemExit(
            "Patch safety check failed: BATTLE_TERRAIN_PLAIN not found in "
            "src/battle_bg.c; refusing to patch."
        )

    # 1. Helpers antes de DrawMainBattleBackground.
    content = replace_exact(
        content, HELPERS_OLD, HELPERS_NEW, 1, "EduBug4 helpers"
    )
    changes.append(
        "Helpers static antes de DrawMainBattleBackground: "
        "EduBug4_ClampBattleTerrain (limita gBattleTerrain a 0..9, "
        "BATTLE_TERRAIN_PLAIN) e EduBug4_ReloadBattleTerrain "
        "(recarrega o terreno real via DrawMainBattleBackground). "
        "Sem .c novo, sem estatico com inicializador, sem include novo."
    )

    # 2. Clamp no inicio de DrawMainBattleBackground.
    content = replace_exact(
        content, CLAMP_MAIN_OLD, CLAMP_MAIN_NEW, 1,
        "clamp in DrawMainBattleBackground",
    )
    changes.append(
        "DrawMainBattleBackground: EduBug4_ClampBattleTerrain() como "
        "primeira linha - protege a leitura de sBattleTerrainTable "
        "no caso MAP_BATTLE_SCENE_NORMAL."
    )

    # 3. Clamp no inicio de DrawBattleEntryBackground.
    content = replace_exact(
        content, CLAMP_ENTRY_OLD, CLAMP_ENTRY_NEW, 1,
        "clamp in DrawBattleEntryBackground",
    )
    changes.append(
        "DrawBattleEntryBackground: EduBug4_ClampBattleTerrain() como "
        "primeira linha - protege a leitura da tabela de "
        "entryTileset/entryTilemap."
    )

    # 4. Recarga no fim de DrawBattleEntryBackground (chamada REAL,
    # com o terreno real - nunca fixo em plain).
    content = replace_exact(
        content, RELOAD_OLD, RELOAD_NEW, 1,
        "reload at end of DrawBattleEntryBackground",
    )
    changes.append(
        "DrawBattleEntryBackground (fim): EduBug4_ReloadBattleTerrain() "
        "- recarrega tiles + tilemap + paleta do terreno REAL via "
        "DrawMainBattleBackground(), ultima funcao de battle_bg.c "
        "que a entrada da batalha chama; garante os slots 2-4 "
        "corretos quando a intro comeca."
    )

    # 5. Clamp no inicio de LoadChosenBattleElement.
    content = replace_exact(
        content, CLAMP_CHOSEN_OLD, CLAMP_CHOSEN_NEW, 1,
        "clamp in LoadChosenBattleElement",
    )
    changes.append(
        "LoadChosenBattleElement: EduBug4_ClampBattleTerrain() no "
        "inicio - protege os casos 3/4/5 (hoje codigo morto neste "
        "pin, mas que indexam a tabela)."
    )

    report = build_report(changes)
    if dry_run:
        print("DRY RUN - no files modified. Planned changes:")
        print(report)
        return "DRY-RUN: no files modified."

    write_text(path, content)
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    (build_dir / REPORT_NAME).write_text(report, encoding="utf-8", newline="\n")
    print("Applied Bug 4 battle background fix (v1.5.1) to src/battle_bg.c.")
    print(f"Report written to build/{REPORT_NAME}.")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fix Bug 4 (red/garbled battle background) in src/battle_bg.c (v1.5.1)."
    )
    parser.add_argument("--repo", default=".", help="Repository root (default: current directory).")
    parser.add_argument(
        "--target",
        default=None,
        help="Patch this battle_bg.c file directly instead of <repo>/src/battle_bg.c.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without modifying files.")
    args = parser.parse_args()

    root = Path(args.repo).resolve()
    target = Path(args.target).resolve() if args.target else None
    result = patch_battle_bg_bug4(root, target, args.dry_run)
    if result.startswith("SKIPPED"):
        print(result)
        return
    if not args.dry_run:
        print("Applied Pokemon Emerald: Generations Bug 4 battle background fix (v1.5.1) successfully.")


if __name__ == "__main__":
    main()
