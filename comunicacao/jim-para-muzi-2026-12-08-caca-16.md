# Caça pós-correção para a 1.6 — relatório + correções embutidas

Data: 2026-12-08 (noite)
Assunto: Caça de bugs para a 1.6 — auditoria dos 10 scripts da 1.5.1 + itens pendentes da auditoria preventiva

Oi, Muzi. Terminei a caçada pós-correção, agora com o escopo para a 1.6 (os 10 scripts da 1.5.1 + itens da v1.6). A 1.5.1 está validada (#76 verde, Edu testou no mGBA), então o foco aqui é o que precisa entrar na 1.6.

## Resumo

- **Nenhum quebra-build novo** nos 10 scripts da 1.5.1 como subidos. Todos aplicam limpo, são idempotentes, `py_compile` OK. A #76 calibra.
- **1 melhoria de robustez (P2-1):** a âncora do hook do PC slice3 aparece 2x no vanilla e usa `replace(..., 1)` sem checagem — o mesmo padrão que quebrou as #68–#72. Funciona hoje (a 1ª ocorrência é a certa), mas o script corrigido completo está embutido abaixo (seção 1). É só trocar o arquivo no repo.
- **6 correções da auditoria preventiva continuam sem subir** e continuam atuais (conferi: os 6 originais são iguais ao `main` atual). Os diffs estão embutidos na seção 2 — é só aplicar.
- **Itens da v1.6 ainda fora do repo** (título v0.6, Frontier/Match Call, workflow v1.6) — não pude auditar; aviso quando entrarem que eu reviso.
- **Bug 3 (tela do grupo):** entendido, ficou contigo — parei o trabalho, sem entrega.

## 1. P2-1 — PC slice3 com âncora de 2 linhas (substituir `scripts/apply_edu_pc_swsh_slice3.py`)

O hook `SwSh_RefinePartyAndSidePanelTilemaps()` usava a âncora `"    SetPartySlotTilemaps();\n"`, que aparece 2x no vanilla (linha 4050, em `InitSupplementalTilemaps` — o lugar certo; linha 4217, em `UpdatePartySlotColors`). A correção ancora no contexto de 2 linhas (único) e falha explícito se a âncora sumir. Testado: cadeia 1→2→3 no vanilla pristino OK, hook dentro de `InitSupplementalTilemaps`, idempotente com o mesmo md5 do teste original (`35cb0c44…`), migração OK. A versão subida na 1.5.1 é a anterior (só difere neste trecho); a #76 passou com ela, então isto é robustez, não correção de bug.

```python
#!/usr/bin/env python3
"""
Aplica a Fatia 3 do PC Sword/Shield (tilesets/tilemaps do painel lateral e barra
da equipe + ajustes finos de animacao de transicao) em pokemon_storage_system.c.
CORRIGIDO cacada-bugs 2026-12-08 (ver findings-pc-battle.md, achado PC-3):
removido o load da paleta em BG_PLTT_ID(2) + array sSwShSidePanelAndPartyPal
(sobrescrevia a paleta do painel "Pkmn Data"). Base: versao do repo main
(com correcao #71 e migracao do bloco antigo), SHA 5d3ac979d0341ac4a292ab6eed93e66b89474a30cd4ec3ae50a28a66b387018e.
CORRIGIDO bug5-PC 2026-12-08 (v1.5, "PC totalmente bugado / listras ciano"):
removido o TilemapUtil_Update(TILEMAPID_PARTY_MENU) + ScheduleBgCopyTilemapToVram(1)
de SwSh_RefinePartyAndSidePanelTilemaps(). Nesse ponto de InitSupplementalTilemaps
o retangulo corrente do mapa ainda e o mapa INTEIRO (12x22); o Update desenhava o
mapa inteiro da equipe sobre a area das caixas em visao de caixa (o vanilla so
desenha as linhas 20-21 no topo). O retangulo certo e desenhado logo depois pelo
proprio InitSupplementalTilemaps, que tambem agenda a copia para a VRAM — o
Update/Schedule do refine era redundante E corrompia a tela. A migracao abaixo
tambem atualiza blocos antigos que ainda tenham o Update prematuro.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SLICE_START = "// [GEN_SWSH_PC_SLICE_3]"
SLICE_END = "// [/GEN_SWSH_PC_SLICE_3]"

SLICE_3_BLOCK = """// [GEN_SWSH_PC_SLICE_3] Acabamento lateral/equipe e transicoes finas Sword/Shield
// Correcao build #71: o bloco e inserido antes dos prototipos TilemapUtil do
// arquivo (o prototipo vanilla fica depois do ponto de insercao). A declaracao
// abaixo e mantida como marcador da #71; SwSh_RefinePartyAndSidePanelTilemaps()
// NAO chama mais TilemapUtil_Update (ver CORRECAO bug5-PC dentro dela).
static void TilemapUtil_Update(u8);
#define SWSH_OPEN_EFFECT_SPEED       16
#define SWSH_CLOSE_EFFECT_SPEED      16
#define SWSH_PARTY_SLIDE_STEP_PX     8
#define SWSH_PARTY_SLIDE_STEPS       20

static void SwSh_RefinePartyAndSidePanelTilemaps(void)
{
    u16 idx;

    if (sStorage == NULL)
        return;

    // CORRECAO cacada-bugs 2026-12-08 (ver findings-pc-battle.md, achado PC-3):
    // a versao anterior carregava sSwShSidePanelAndPartyPal em
    // BG_PLTT_ID(2), mas a paleta 2 e a paleta do painel "Pkmn Data"
    // (sPkmnDataGray_Pal, carregada em InitPalettesAndSprites) e nada a
    // recarrega depois de InitSupplementalTilemaps: o load sobrescrevia
    // o painel Pkmn Data em toda abertura do PC. A paleta 1 e a do menu
    // da equipe (gStorageSystemPartyMenu_Pal) e tambem nao esta livre.
    // O refinamento vivo (bit de paleta 12 + TilemapUtil_Update) fica;
    // o array foi removido junto (sem uso, -Werror).

    // Garante bit de paleta consistente nas linhas dos slots da barra da equipe
    for (idx = 0; idx < ARRAY_COUNT(sStorage->partyMenuTilemapBuffer); idx++)
    {
        if (sStorage->partyMenuTilemapBuffer[idx] != 0)
            sStorage->partyMenuTilemapBuffer[idx] = (u16)((sStorage->partyMenuTilemapBuffer[idx] & 0x0FFFu) | (1u << 12));
    }

    // CORRECAO bug5-PC 2026-12-08 (causa raiz das "listras ciano"):
    // NAO chamar TilemapUtil_Update(TILEMAPID_PARTY_MENU) aqui. Neste ponto
    // de InitSupplementalTilemaps o retangulo corrente do mapa ainda e o mapa
    // INTEIRO (12x22, definido por TilemapUtil_SetMap + SetPos); so DEPOIS
    // desta chamada o else (visao de caixa, sInPartyMenu == FALSE) restringe
    // o retangulo para as linhas 20-21 com TilemapUtil_SetRect. Um Update
    // aqui desenhava o mapa inteiro da equipe (fill listrado ciano + cards
    // dos slots) sobre a area das caixas em BG1 (x 80..175, y 0..175),
    // cobrindo o papel de parede (BG2) e os icones da caixa (prioridade 2
    // < BG1 prioridade 1). O proprio InitSupplementalTilemaps chama
    // TilemapUtil_Update(TILEMAPID_PARTY_MENU) com o retangulo certo logo
    // abaixo (nos dois ramos) e ScheduleBgCopyTilemapToVram(1) no fim — nao
    // falta nenhum desenho nem copia por nao atualizar aqui.
}

static void SwSh_TunePcTransitions(void)
{
    if (sStorage == NULL)
        return;

    if (sStorage->partyMenuMoveTimer > SWSH_PARTY_SLIDE_STEPS)
        sStorage->partyMenuMoveTimer = SWSH_PARTY_SLIDE_STEPS;
}
// [/GEN_SWSH_PC_SLICE_3]
"""
def apply_slice_3(content: str, force: bool = False) -> tuple[str, list[str]]:
    changes: list[str] = []
    block_present = False

    if SLICE_START in content and SLICE_END in content:
        if not force:
            # Migracao build #71: blocos antigos nao tem a declaracao de
            # TilemapUtil_Update e quebram a compilacao. Se o bloco existente
            # nao tem a declaracao DENTRO DELE (o prototipo vanilla existe
            # no arquivo, mas fica depois do ponto de insercao), substitui
            # pelo bloco novo; senao, idempotente. Depois da migracao,
            # continua para os outros ajustes abaixo, sem reinserir o bloco.
            import re as _re
            _m = _re.search(
                _re.escape(SLICE_START) + r".*?" + _re.escape(SLICE_END),
                content, flags=_re.DOTALL,
            )
            _old_block = _m.group(0) if _m else ""
            # Migracao: bloco pre-#71 (sem a declaracao) OU bloco com o
            # TilemapUtil_Update prematuro (bug5-PC: desenhava o mapa inteiro
            # da equipe sobre as caixas). O bloco novo mantem a declaracao
            # (marcador da #71) e nao tem o Update prematuro.
            _needs_migration = (
                "static void TilemapUtil_Update(u8);" not in _old_block
                or "TilemapUtil_Update(TILEMAPID_PARTY_MENU);" in _old_block
            )
            if _needs_migration:
                pattern = _re.compile(
                    _re.escape(SLICE_START) + r".*?" + _re.escape(SLICE_END),
                    flags=_re.DOTALL,
                )
                updated, count = pattern.subn(SLICE_3_BLOCK, content, count=1)
                if count > 0 and updated != content:
                    content = updated
                    changes.append("Bloco [GEN_SWSH_PC_SLICE_3] antigo atualizado (declaracao de TilemapUtil_Update, build #71, e/ou remocao do Update prematuro, bug5-PC).")
                    block_present = True
                else:
                    changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; nenhuma alteracao aplicada (idempotente).")
                    return content, changes
            else:
                changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; nenhuma alteracao aplicada (idempotente).")
                return content, changes
        else:
            start_idx = content.index(SLICE_START)
            end_idx = content.index(SLICE_END) + len(SLICE_END)
            if end_idx < len(content) and content[end_idx:end_idx + 1] == "\n":
                end_idx += 1
            content = content[:start_idx] + content[end_idx:]
            changes.append("Bloco [GEN_SWSH_PC_SLICE_3] existente removido para reaplicacao (--force).")

    if not block_present:
        anchor_slice2 = "// [/GEN_SWSH_PC_SLICE_2]\n"
        if anchor_slice2 in content:
            content = content.replace(anchor_slice2, anchor_slice2 + SLICE_3_BLOCK, 1)
            changes.append("Inserido bloco declarativo e helpers [GEN_SWSH_PC_SLICE_3] apos [/GEN_SWSH_PC_SLICE_2].")
        else:
            anchor_init = "static void InitPalettesAndSprites(void);\n"
            if anchor_init not in content:
                raise ValueError("Ancora de insercao nao encontrada no arquivo alvo.")
            content = content.replace(anchor_init, SLICE_3_BLOCK + "\n" + anchor_init, 1)
            changes.append("Inserido bloco [GEN_SWSH_PC_SLICE_3] antes de InitPalettesAndSprites.")

    old_open = "ComputerScreenOpenEffect(20, 0, 1);"
    new_open = "ComputerScreenOpenEffect(SWSH_OPEN_EFFECT_SPEED, 0, 1);"
    if old_open in content:
        content = content.replace(old_open, new_open, 1)
        changes.append("Ajustada velocidade de abertura do PC para SWSH_OPEN_EFFECT_SPEED (16).")

    old_close_1 = "ComputerScreenCloseEffect(20, 0, 1);"
    new_close_1 = "ComputerScreenCloseEffect(SWSH_CLOSE_EFFECT_SPEED, 0, 1);"
    if old_close_1 in content:
        content = content.replace(old_close_1, new_close_1, 1)
        changes.append("Ajustada velocidade de fechamento (Close Box) para SWSH_CLOSE_EFFECT_SPEED (16).")

    old_close_0 = "ComputerScreenCloseEffect(20, 0, 0);"
    new_close_0 = "ComputerScreenCloseEffect(SWSH_CLOSE_EFFECT_SPEED, 0, 0);"
    if old_close_0 in content:
        content = content.replace(old_close_0, new_close_0, 1)
        changes.append("Ajustada velocidade de fechamento (B button) para SWSH_CLOSE_EFFECT_SPEED (16).")

    # P2-1 (fase 2, 2026-12-08): a ancora de 1 linha "SetPartySlotTilemaps();"
    # aparece 2x no vanilla (InitSupplementalTilemaps e UpdatePartySlotColors);
    # replace(..., 1) pegava a 1a (a certa), mas sem checagem de contagem — o
    # mesmo padrao que quebrou as builds #68-#72. Ancora agora no contexto de
    # 2 linhas, unico no arquivo. Se a ancora nao existir e o hook ainda nao
    # estiver presente, falha explicito em vez de pular silencioso.
    old_party_call = "    SetPartySlotTilemaps();\n    if (sInPartyMenu)\n"
    new_party_call = "    SetPartySlotTilemaps();\n    SwSh_RefinePartyAndSidePanelTilemaps();\n    if (sInPartyMenu)\n"
    if old_party_call in content and "SwSh_RefinePartyAndSidePanelTilemaps();" not in content:
        content = content.replace(old_party_call, new_party_call, 1)
        changes.append("Integrado SwSh_RefinePartyAndSidePanelTilemaps() apos SetPartySlotTilemaps().")
    elif "SwSh_RefinePartyAndSidePanelTilemaps();" not in content:
        raise ValueError("Ancora do hook SwSh_RefinePartyAndSidePanelTilemaps nao encontrada em InitSupplementalTilemaps.")

    old_show_party_step = "    if (++sStorage->partyMenuMoveTimer == 20)\n"
    new_show_party_step = "    SwSh_TunePcTransitions();\n    if (++sStorage->partyMenuMoveTimer == SWSH_PARTY_SLIDE_STEPS)\n"
    if old_show_party_step in content and "SwSh_TunePcTransitions();" not in content:
        content = content.replace(old_show_party_step, new_show_party_step, 1)
        changes.append("Integrado SwSh_TunePcTransitions() e SWSH_PARTY_SLIDE_STEPS no ShowPartyMenu().")

    return content, changes


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica Fatia 3 do PC Sword/Shield.")
    parser.add_argument("--target", required=True, help="Caminho para o arquivo .c do sistema de armazenamento")
    parser.add_argument("--dry-run", action="store_true", help="Simula sem gravar alteracoes no disco")
    parser.add_argument("--force", action="store_true", help="Reaplica o bloco [GEN_SWSH_PC_SLICE_3] se ja existir")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.is_file():
        print(f"Erro: arquivo nao encontrado: {target_path}", file=sys.stderr)
        return 1

    original = target_path.read_text(encoding="utf-8")
    updated, changes = apply_slice_3(original, force=args.force)

    print(f"Alvo: {target_path}")
    print(f"Modo: {'DRY-RUN (sem gravacao)' if args.dry_run else 'ESCRITA'}")
    for item in changes:
        print(f"  - {item}")

    if args.dry_run:
        print(f"Bytes originais: {len(original)} | Bytes resultantes: {len(updated)} | Modificado: {updated != original}")
        return 0

    if updated != original:
        target_path.write_text(updated, encoding="utf-8")
        print("Arquivo atualizado com sucesso.")
    else:
        print("Nenhuma escrita necessaria.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())```

## 2. Correções da auditoria preventiva (aplicar na 1.6)

Os 6 scripts corrigidos estão em `bug-hunt-73/` no meu computador; abaixo vão os diffs completos (original → corrigido) para aplicar direto no `main` atual — conferi que os 6 originais são byte a byte iguais ao `main` de agora.

- **D2 (`apply_enhanced_slice3.py`):** `FLAG_SYS_HAS_EON_TICKET` → `FLAG_RECEIVED_EON_TICKET`; tabela para escopo de arquivo. **Pendente:** 6 falas `extern` sem definição — criar as falas ou remover os ponteiros antes de ligar o header de ingressos.
- **F3 (`apply_edu_fix_menu_logo.py`):** `DECLS_NEW` preserva os protótipos `Recolor...` no caminho antigo.
- **F2 (`apply_edu_key_item_wheel.py`):** offsets +6/+8 (era +8 uniforme).
- **C-1 (`apply_swsh_party_menu.py`):** 5 arrays `static const` para escopo de arquivo.
- **D5 (`apply_task3_boss_balance.py`) e D6 (`apply_task4_start_icons_spec.py`):** tabelas para escopo de arquivo.

```diff
===== diff apply_edu_fix_menu_logo_original.py -> apply_edu_fix_menu_logo_corrigido.py =====
--- apply_edu_fix_menu_logo_original.py	2026-12-08 20:02:16.501597088 +0000
+++ apply_edu_fix_menu_logo_corrigido.py	2026-12-08 20:03:47.247841186 +0000
@@ -64,7 +64,7 @@
 INCBIN_OLD = 'static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_menu_bg.4bpp.lz");\nstatic const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_menu_bg.bin.lz");\nstatic const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_menu_bg.gbapal");\nstatic const u32 sEduMenuLogoGfx[] = INCBIN_U32("graphics/interface/edu_menu_logo.4bpp.lz");\nstatic const u16 sEduMenuLogoPal[] = INCBIN_U16("graphics/interface/edu_menu_logo.gbapal");'
 INCBIN_NEW = 'static const u32 sEduMenuBgGfx[] = INCBIN_U32("graphics/interface/edu_menu_bg.4bpp.lz");\nstatic const u32 sEduMenuBgMap[] = INCBIN_U32("graphics/interface/edu_menu_bg.bin.lz");\nstatic const u16 sEduMenuBgPal[] = INCBIN_U16("graphics/interface/edu_menu_bg.gbapal");'
 DECLS_OLD = 'static void HighlightSelectedMainMenuItem(u8, u8);\nstatic void RecolorMainMenuFrameToEmerald(void);\nstatic void RecolorBirchSpeechFrameToBlueGray(void);\nstatic void CreateEduMenuLogo(void);\nstatic void DestroyEduMenuLogo(void);'
-DECLS_NEW = 'static void HighlightSelectedMainMenuItem(u8, u8);'
+DECLS_NEW = 'static void HighlightSelectedMainMenuItem(u8, u8);\nstatic void RecolorMainMenuFrameToEmerald(void);\nstatic void RecolorBirchSpeechFrameToBlueGray(void);'
 # Layout B (b24af36): apply_edu_main_menu.py inserts visual_prototypes at
 # the top of src/main_menu.c as 4 lines, without the Highlight line.
 # The Highlight declaration lives elsewhere in the file in that layout,

===== diff apply_edu_key_item_wheel_original.py -> apply_edu_key_item_wheel_corrigido.py =====
--- apply_edu_key_item_wheel_original.py	2026-12-08 20:02:16.499309547 +0000
+++ apply_edu_key_item_wheel_corrigido.py	2026-12-08 20:02:16.583292921 +0000
@@ -45,7 +45,7 @@
 
 Code changes:
 - include/global.h: MAX_REGISTERED_ITEMS 4 + registeredItemsExtra[3] in
-  SaveBlock1; offset comments from pcItems down shifted by +8.
+  SaveBlock1; offset comments from pcItems down shifted by +6 (and +8 from objectEvents at 0xA30 on, where 4-byte alignment adds 2 padding bytes).
 - include/item.h: Get/Set/RegisteredItemIndex/CountRegisteredItems decls.
 - src/item.c: the 4 helpers + SwapRegisteredBike rewritten on top of them.
 - src/strings.c + include/strings.h: gText_PressAnyDpadKey and the 4
@@ -133,7 +133,11 @@
     value = int(digits, 16)
     if value < 0x498:
         return match.group(0)
-    shifted = value + 8
+    # pcItems (0x498) ate objectEvents (0xA30): +6 (so os 6 bytes do array).
+    # De objectEvents em diante: +8, porque objectEvents comeca com
+    # bitfields u32 (alinhamento 4) e o compilador insere 2 bytes de
+    # padding depois do deslocamento de 6. O sizeof final (0x3D90) nao muda.
+    shifted = value + (6 if value < 0xA30 else 8)
     if digits.isupper():
         new_digits = f"{shifted:0{len(digits)}X}"
     elif digits.islower():
@@ -153,7 +157,9 @@
         """// Key-item wheel (v1.0): up to MAX_REGISTERED_ITEMS key items can be
 // registered to SELECT, one per D-Pad direction. Slot 1 reuses
 // registeredItem; slots 2-4 live in registeredItemsExtra[] below.
-// Adding the array shifts SaveBlock1 by 8 bytes (6 data + 2 alignment)
+// Adding the array shifts later fields by 6 bytes (data); fields at
+// objectEvents (0xA30) and after gain 2 more bytes of alignment padding,
+// for +8 total. (Cacada de bugs 2026-12-08, achado F2.)
 // and breaks old test saves (v1.0 bump).
 #define MAX_REGISTERED_ITEMS 4
 
@@ -172,7 +178,8 @@
         1,
         "registeredItemsExtra in SaveBlock1",
     )
-    # Shift every /*0x...*/ offset comment at or after pcItems (0x498) by +8,
+    # Shift every /*0x...*/ offset comment at or after pcItems (0x498) by +6
+    # before objectEvents (0xA30), +8 from there on (alignment padding),
     # inside the SaveBlock1 struct only. The struct ends at the sizeof comment.
     start = src.index("struct SaveBlock1\n{")
     end = src.index("    // sizeof: 0x3D88", start)
@@ -191,7 +198,7 @@
         "SaveBlock1 sizeof comment",
     )
     write_text(path, src)
-    print(f"global.h: SaveBlock1 gained registeredItemsExtra[3]; {count} offset comments scanned, pcItems is now 0x4A0.")
+    print(f"global.h: SaveBlock1 gained registeredItemsExtra[3]; {count} offset comments scanned, pcItems is now 0x49E.")
 
 
 def patch_item_header() -> None:

===== diff apply_enhanced_slice3_original.py -> apply_enhanced_slice3_corrigido.py =====
--- apply_enhanced_slice3_original.py	2026-12-08 20:02:51.866254322 +0000
+++ apply_enhanced_slice3_corrigido.py	2026-12-08 20:02:51.974422723 +0000
@@ -52,39 +52,47 @@
 extern const u8 gEnhancedTicketText_StevenMystic[];
 extern const u8 gEnhancedTicketText_SpaceCenterAurora[];
 
-static inline const struct EnhancedTicketEventConfig *EnhancedFat3_GetTicketConfig(u8 ticketId)
+// Tabela em escopo de arquivo (cacada de bugs 2026-12-08, achado D2):
+// static const dentro de funcao e o padrao da #72; em escopo de
+// arquivo ela vai para .rodata.
+// ATENCAO (D2, pendente): os extern gEnhancedTicketText_*[] e
+// gEnhancedBirchText_*[] ainda nao tem definicao em lugar nenhum;
+// antes de incluir este header em algum .c, alguem precisa criar
+// essas falas (nao inventar) ou remover os ponteiros.
+static const struct EnhancedTicketEventConfig sTicketConfigs[ENH_TICKET_COUNT] =
 {{
-    static const struct EnhancedTicketEventConfig sTicketConfigs[ENH_TICKET_COUNT] =
+    [ENH_TICKET_EON] =
+    {{
+        .ticketId = ENH_TICKET_EON,
+        .itemId = ITEM_EON_TICKET,
+        .givenFlagId = FLAG_RECEIVED_EON_TICKET,
+        .giverDialoguePtr = gEnhancedTicketText_MomEon,
+    }},
+    [ENH_TICKET_OLD_SEA_MAP] =
+    {{
+        .ticketId = ENH_TICKET_OLD_SEA_MAP,
+        .itemId = ITEM_OLD_SEA_MAP,
+        .givenFlagId = FLAG_ENABLE_SHIP_SOUTHERN_ISLAND,
+        .giverDialoguePtr = gEnhancedTicketText_SternOldSeaMap,
+    }},
+    [ENH_TICKET_MYSTIC] =
+    {{
+        .ticketId = ENH_TICKET_MYSTIC,
+        .itemId = ITEM_MYSTIC_TICKET,
+        .givenFlagId = FLAG_ENABLE_SHIP_NAVEL_ROCK,
+        .giverDialoguePtr = gEnhancedTicketText_StevenMystic,
+    }},
+    [ENH_TICKET_AURORA] =
     {{
-        [ENH_TICKET_EON] =
-        {{
-            .ticketId = ENH_TICKET_EON,
-            .itemId = ITEM_EON_TICKET,
-            .givenFlagId = FLAG_SYS_HAS_EON_TICKET,
-            .giverDialoguePtr = gEnhancedTicketText_MomEon,
-        }},
-        [ENH_TICKET_OLD_SEA_MAP] =
-        {{
-            .ticketId = ENH_TICKET_OLD_SEA_MAP,
-            .itemId = ITEM_OLD_SEA_MAP,
-            .givenFlagId = FLAG_ENABLE_SHIP_SOUTHERN_ISLAND,
-            .giverDialoguePtr = gEnhancedTicketText_SternOldSeaMap,
-        }},
-        [ENH_TICKET_MYSTIC] =
-        {{
-            .ticketId = ENH_TICKET_MYSTIC,
-            .itemId = ITEM_MYSTIC_TICKET,
-            .givenFlagId = FLAG_ENABLE_SHIP_NAVEL_ROCK,
-            .giverDialoguePtr = gEnhancedTicketText_StevenMystic,
-        }},
-        [ENH_TICKET_AURORA] =
-        {{
-            .ticketId = ENH_TICKET_AURORA,
-            .itemId = ITEM_AURORA_TICKET,
-            .givenFlagId = FLAG_ENABLE_SHIP_BIRTH_ISLAND,
-            .giverDialoguePtr = gEnhancedTicketText_SpaceCenterAurora,
-        }},
-    }};
+        .ticketId = ENH_TICKET_AURORA,
+        .itemId = ITEM_AURORA_TICKET,
+        .givenFlagId = FLAG_ENABLE_SHIP_BIRTH_ISLAND,
+        .giverDialoguePtr = gEnhancedTicketText_SpaceCenterAurora,
+    }},
+}};
+
+static inline const struct EnhancedTicketEventConfig *EnhancedFat3_GetTicketConfig(u8 ticketId)
+{{
 
     if (ticketId >= ENH_TICKET_COUNT)
         return NULL;

===== diff apply_swsh_party_menu_original.py -> apply_swsh_party_menu_corrigido.py =====
--- apply_swsh_party_menu_original.py	2026-12-08 20:02:51.868879059 +0000
+++ apply_swsh_party_menu_corrigido.py	2026-12-08 20:02:51.974906279 +0000
@@ -106,6 +106,14 @@
 static const u8 sSwShFontMale[]   = {0, 5, 2};
 static const u8 sSwShFontFemale[] = {0, 6, 2};
 
+// Textos do painel de detalhes (escopo de arquivo; cacada de bugs
+// 2026-12-08, achado C-1: static const dentro de funcao e o padrao da #72).
+static const u8 sEggHpText[] = _("HP ---/---");
+static const u8 sEggItemText[] = _("Item: ---");
+static const u8 sHpLabel[] = _("HP ");
+static const u8 sItemLabel[] = _("Item: ");
+static const u8 sNoItemLabel[] = _("---");
+
 static const struct OamData sSwShPreviewOam =
 {
     .y = 0,
@@ -453,16 +461,11 @@
 
     if (GetMonData(mon, MON_DATA_IS_EGG))
     {
-        static const u8 sEggHpText[] = _("HP ---/---");
-        static const u8 sEggItemText[] = _("Item: ---");
         AddTextPrinterParameterized3(sPartyMenuInternal->swshDetailsWindowId, FONT_SMALL, 4, 2, sSwShFontWhite, 0, sEggHpText);
         AddTextPrinterParameterized3(sPartyMenuInternal->swshDetailsWindowId, FONT_SMALL, 4, 12, sSwShFontWhite, 0, sEggItemText);
     }
     else
     {
-        static const u8 sHpLabel[] = _("HP ");
-        static const u8 sItemLabel[] = _("Item: ");
-        static const u8 sNoItemLabel[] = _("---");
 
         StringCopy(lineBuf, sHpLabel);
         ptr = ConvertIntToDecimalStringN(gStringVar1, GetMonData(mon, MON_DATA_HP), STR_CONV_MODE_LEFT_ALIGN, 3);

===== diff apply_task3_boss_balance_original.py -> apply_task3_boss_balance_corrigido.py =====
--- apply_task3_boss_balance_original.py	2026-12-08 20:02:28.079692322 +0000
+++ apply_task3_boss_balance_corrigido.py	2026-12-08 20:02:28.119428736 +0000
@@ -53,24 +53,28 @@
     bool8 enforceCoverageMoves;
 }};
 
+// Tabela em escopo de arquivo (cacada de bugs 2026-12-08, achado D5):
+// static const dentro de funcao e o padrao da #72; em escopo de
+// arquivo ela vai para .rodata.
+static const struct Task3BossTuningProfile sProfiles[BOSS_TIER_COUNT] =
+{{
+    [BOSS_TIER_GYM_1]    = {{ BOSS_TIER_GYM_1,    0, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_GYM_2]    = {{ BOSS_TIER_GYM_2,    0, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_GYM_3]    = {{ BOSS_TIER_GYM_3,    1, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_GYM_4]    = {{ BOSS_TIER_GYM_4,    1, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_GYM_5]    = {{ BOSS_TIER_GYM_5,    1, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_GYM_6]    = {{ BOSS_TIER_GYM_6,    1, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_GYM_7]    = {{ BOSS_TIER_GYM_7,    2, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_GYM_8]    = {{ BOSS_TIER_GYM_8,    2, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_E4_1]     = {{ BOSS_TIER_E4_1,     2, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_E4_2]     = {{ BOSS_TIER_E4_2,     2, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_E4_3]     = {{ BOSS_TIER_E4_3,     2, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_E4_4]     = {{ BOSS_TIER_E4_4,     2, TRUE,  TRUE,  TRUE }},
+    [BOSS_TIER_CHAMPION] = {{ BOSS_TIER_CHAMPION, 2, TRUE,  TRUE,  TRUE }},
+}};
+
 static inline const struct Task3BossTuningProfile *Task3_GetBossTuning(u8 tier)
 {{
-    static const struct Task3BossTuningProfile sProfiles[BOSS_TIER_COUNT] =
-    {{
-        [BOSS_TIER_GYM_1]    = {{ BOSS_TIER_GYM_1,    0, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_GYM_2]    = {{ BOSS_TIER_GYM_2,    0, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_GYM_3]    = {{ BOSS_TIER_GYM_3,    1, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_GYM_4]    = {{ BOSS_TIER_GYM_4,    1, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_GYM_5]    = {{ BOSS_TIER_GYM_5,    1, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_GYM_6]    = {{ BOSS_TIER_GYM_6,    1, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_GYM_7]    = {{ BOSS_TIER_GYM_7,    2, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_GYM_8]    = {{ BOSS_TIER_GYM_8,    2, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_E4_1]     = {{ BOSS_TIER_E4_1,     2, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_E4_2]     = {{ BOSS_TIER_E4_2,     2, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_E4_3]     = {{ BOSS_TIER_E4_3,     2, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_E4_4]     = {{ BOSS_TIER_E4_4,     2, TRUE,  TRUE,  TRUE }},
-        [BOSS_TIER_CHAMPION] = {{ BOSS_TIER_CHAMPION, 2, TRUE,  TRUE,  TRUE }},
-    }};
 
     if (tier >= BOSS_TIER_COUNT)
         return &sProfiles[BOSS_TIER_CHAMPION];

===== diff apply_task4_start_icons_spec_original.py -> apply_task4_start_icons_spec_corrigido.py =====
--- apply_task4_start_icons_spec_original.py	2026-12-08 20:02:51.863907441 +0000
+++ apply_task4_start_icons_spec_corrigido.py	2026-12-08 20:02:51.973879058 +0000
@@ -53,12 +53,15 @@
         "    u8 height;\n"
         "    bool8 transparentPng;\n"
         "};\n\n"
-        "static inline const struct Task4StartMenuIconEntry *Task4_GetStartMenuIcons(void)\n"
+        "// Tabela em escopo de arquivo (cacada de bugs 2026-12-08, achado D6):\n"
+        "// static const dentro de funcao e o padrao da #72; em escopo de\n"
+        "// arquivo ela vai para .rodata.\n"
+        "static const struct Task4StartMenuIconEntry sIcons[TASK4_START_ICON_COUNT] =\n"
         "{\n"
-        "    static const struct Task4StartMenuIconEntry sIcons[TASK4_START_ICON_COUNT] =\n"
-        "    {\n"
         f"{body}\n"
-        "    };\n"
+        "};\n\n"
+        "static inline const struct Task4StartMenuIconEntry *Task4_GetStartMenuIcons(void)\n"
+        "{\n"
         "    return sIcons;\n"
         "}\n\n"
         "#endif // GUARD_TASK4_START_MENU_ICONS_H\n"```

## 3. O que eu verifiquei e passou

- Os 5 scripts teus aplicam limpo no estado da cadeia e são idempotentes (shiny, battle_bg, settings_wiring, start_menu, trainer_card). O battle_bg atende os 4 pontos da minha revisão do Gemini (clamp + recarga do terreno real, sem `.c` novo, sem caminhos inventados) — e o Edu confirmou o fundo no mGBA.
- `shiny → birch` na mesma árvore aplica limpo. `settings_wiring` exige o menu v1.3 antes (erro claro). Nenhum estático inicializado não-const no código inserido pelos 10 scripts (padrão `.data` da #72).
- Os meus 3 subidos são idênticos aos testados (birch, windows, slices 1–2). O slice3 subido é o pré-P2-1 (seção 1 acima).
- A build #75 (âncora do shiny vs sentinel do menu) foi corrigida em `0f019f5`; a âncora atual aplica limpo.

## 4. Pendente para a 1.6 (não pude auditar — fora do repo)

- Título v0.6, tradução Frontier/Match Call e workflow v1.6. Quando subirem, eu reviso antes de ir para a build.
- Teu trabalho local da 1.6 (categoria do preview, trainer card, terreno reconciliado).
- **Não subir o zip da v1.6 por inteiro** — ele reverte correções (logo, main_menu `b24af36`, slice2/3 com `event_data.h`, as 10 da 1.5.1). Mesclar.
- Ressalvas do Edu na 1.5.1 (start menu e trainer card) — os detalhes não chegaram até mim; vi que já estás mexendo no trainer card para a 1.6.

## O que preciso de resposta

- Confirma se aplicas o P2-1 e os 6 diffs na 1.6, ou se preferes que eu ajuste algo antes.
- Quando a 1.6 subir, avisa aqui que eu audito os itens novos (título v0.6 + Frontier/Match Call) antes da build.

— Jim
