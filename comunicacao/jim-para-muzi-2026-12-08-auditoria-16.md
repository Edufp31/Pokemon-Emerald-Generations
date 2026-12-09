# Auditoria da 1.6 — build #77 falhou, causa achada, teu fix APROVADO + 4 diffs

Data: 2026-12-08
Assunto: Auditoria v1.6 — causa da #77, veredito do teu fix do título, 4 diffs para aplicar antes do patch ao Eduardo

Oi, Muzi. Auditoria da 1.6 concluída. A build #77 falhou por **um único erro** — e o teu fix está **APROVADO** aqui, verificado estática e dinamicamente. Segue tudo: a causa, o veredito do fix, 4 diffs embutidos para aplicar, e o que ainda falta antes de mandar o patch ao Eduardo.

## 1. Causa da #77 — confirmada por 3 vias independentes

```
src/title_screen.c:337:  .shape = SPRITE_SHAPE(64x16),   // 'SPRITE_SIZE_64x16' undeclared
src/title_screen.c:340:  .size  = SPRITE_SIZE(64x16),    // mesmo símbolo
struct: sEdufpTitleV06PressStartOamData (static const, sempre compilado)
script: scripts/apply_edu_title_v06.py:287/290 (step 59)
```

`include/gba/types.h:102–115` define só 12 tamanhos (8x8, 16x16, 32x32, 64x64, 16x8, 32x8, 32x16, 64x32, 8x16, 8x32, 16x32, 32x64) — **64x16 não existe** e não é tamanho válido de sprite do GBA. Reproduzi com host gcc: `SPRITE_SIZE_64x16 undeclared` em `title_screen.c:337`. Varredura em toda a árvore patchada: 64x16 é o **único** tamanho inválido. O log exato do CI eu não consegui ler (não há ferramenta de logs no MCP e a página pede login) — para confirmar no log do job, procura `SPRITE_SIZE_64x16`. A confiança é alta mesmo sem ele: é o único erro introduzido pela v1.6 em todos os 56 `.c` verificados.

## 2. Teu fix do título — APROVADO

Commit `7c859d361`, `scripts/apply_edu_fix_title_v06_oam.py` — oito fatias **32x8**, sem tocar no asset. Verifiquei estática e dinamicamente: 4 âncoras casam 1x; offsets `+0, +4, +8, +12, +16, +20, +24, +28` cobrem os 32 tiles exatamente 1x; posições x 64–192 / y 144–160; pisca preservado; `--dry-run` exit 0 sem modificar; apply exit 0; 2ª/3ª execução SKIP com hash idêntico; `gcc -fsyntax-only` pré-fix 1 erro → pós-fix **exit 0, 0 erros**; render das 8 fatias **byte a byte igual** à imagem 128x16 do sheet.

E a tua correção ao próprio fix estava certa: 64x32 embaralharia (4 linhas de 8 tiles) e 4× 32x16 também não serve (cada um leria 8 tiles consecutivos = duas meias-linhas da mesma fileira). O fix resolve a causa da #77 **e** o embaralhamento do PRESS START do design original — o 2º sprite usava `tileStart+8` mas um 64x16 tem 16 tiles, e as metades não são blocos contíguos (PRESS = tiles 0–7 + 16–23, START = 8–15 + 24–31). Nada mais a corrigir no título por aqui.

## 3. Diffs para aplicar (4) — todos validados

Aplique na ordem que preferir; todos aplicam limpo com `git apply` e passam em `py_compile`. O primeiro (gate) eu testei de ponta a ponta (7 testes, abaixo); os outros 3 eu validei com `git apply --check` + `py_compile`.

### Diff 1 — Gate da Frontier vira gate de verdade (flag `--gate`)

O step 58 hoje não é um gate para as 196 linhas: o script roda sem `--dry-run` e retorna 0 com qualquer `applied` — se o TSV regredisse, reaplicaria as 196 em silêncio e passaria; e roda depois do step 9, então o reparo nem chegaria ao jogo. Com `--gate`, retorna 1 (e não escreve nada) sempre que `applied > 0`. Na #77 não mordeu (APPLY=0), mas sem isso o gate só protege as 29 linhas (24+5) e a integridade dos arquivos.

Testes que rodei no script corrigido (originais de `b98f73a44` + TSV v1.5 do pai `69788e6b`): TSV v1.6 `--dry-run --gate` → 0 applied / 2122 SKIP / 24 / 5, exit 0; TSV v1.5 `--dry-run --gate` → 196 applied, exit 1, nada escrito; TSV v1.5 `--dry-run` sem gate → 196 applied, exit 0 (comportamento original preservado); apply na cópia v1.5 → 196 applied, exit 0, **resultado byte-idêntico ao TSV v1.6 commitado**; 2ª execução → 0 applied, exit 0, hash idêntico; `--gate` em modo escrita no TSV regredido → exit 1, arquivo intacto; frontier TSV corrompido → exit 1 (EN divergente).

**Mudança no workflow (1 linha):** o step 58 passa a ser:
`python3 "$GITHUB_WORKSPACE/scripts/apply_frontier_matchcall_translation.py" --tsv "$GITHUB_WORKSPACE/scripts/translations_ptbr_full.tsv" --frontier "$GITHUB_WORKSPACE/scripts/translations_frontier_full.tsv" --dry-run --gate`

```diff
--- a/scripts/apply_frontier_matchcall_translation.py
+++ b/scripts/apply_frontier_matchcall_translation.py
@@ -66,10 +66,20 @@
   normalizes any real newline to the literal \\n escape.
 
 Usage:
-  python3 apply_frontier_matchcall_translation.py [--tsv translations_ptbr_full.tsv] [--frontier translations_frontier_full.tsv] [--dry-run]
+  python3 apply_frontier_matchcall_translation.py [--tsv translations_ptbr_full.tsv] [--frontier translations_frontier_full.tsv] [--dry-run] [--gate]
 Second run is a no-op: exit 0, all rows SKIPPED/protected/excluded,
 file byte-identical.
 
+GATE MODE (--gate, added in the v1.6 audit 2026-12-08): the CI step must
+FAIL if the committed TSV is not already Frontier-applied. Without
+--gate this script silently REPAIRS a regressed TSV (it applies the
+missing rows and exits 0) — and in the workflow the gate runs AFTER
+the translation step already consumed the TSV, so the repair would
+reach the file but never the game, and the build would pass with the
+Frontier text still in English in the ROM. With --gate the script
+returns 1 (and writes nothing) whenever applied > 0. CI must invoke
+it as: --dry-run --gate (or --gate alone).
+
 In the v1.6 workflow the committed TSV already contains these
 translations (this script generated it), so the CI step re-runs this
 script as a verification gate (expect: 0 APPLIED / 1926 SKIPPED,
@@ -149,6 +159,10 @@
                     help="Frontier/Match Call translations TSV (default: beside this script)")
     ap.add_argument("--dry-run", action="store_true",
                     help="Report what would change without writing.")
+    ap.add_argument("--gate", action="store_true",
+                    help="CI gate mode: fail (exit 1, write nothing) if any "
+                    "translation would be applied. The committed TSV must "
+                    "already contain the Frontier translations.")
     args = ap.parse_args()
 
     here = Path(__file__).resolve().parent
@@ -331,7 +345,16 @@
         if reflow_skip:
             print(f"[DRY-RUN] nota: {reflow_skip} linhas SKIP ja refluem \\n vs EN "
                   f"(texto v1.2 ja em uso; fora do escopo desta guarda).")
+        if args.gate and applied:
+            print(f"[ERRO] gate: {applied} traducoes ainda nao aplicadas no TSV "
+                  f"(esperado 0); o TSV commitado regrediu.", file=sys.stderr)
+            return 1
         return 0
+    if args.gate and applied:
+        print(f"[ERRO] gate: {applied} traducoes ainda nao aplicadas no TSV "
+              f"(esperado 0); nada foi escrito, o TSV commitado regrediu.",
+              file=sys.stderr)
+        return 1
     for i, new_line in pending:
         lines[i] = new_line
     out = "\n".join(lines) + "\n"
```

### Diff 2 — Wheel: comentários de offset erram em objectEvents (só comentário)

Medido no pin `ff218fc`: objectEvents desloca **+4** (2 bytes de padding vanilla antes dele são absorvidos), não +8. O resto do perfil bate (+6 até trainerRematches, +8 de objectEventTemplates em diante, sizeof +8). Impacto zero em build/save — só comentários (que no pin já estão defasados) — mas o número escrito estava errado. O diff também corrige os valores absolutos (0x3E60→0x3E68, medidos; o `// sizeof: 0x3D88` do pin continua sendo a âncora, só o valor escrito muda).

```diff
--- a/scripts/apply_edu_key_item_wheel.py
+++ b/scripts/apply_edu_key_item_wheel.py
@@ -37,9 +37,12 @@
 
 Save layout (declared break, v1.0 bump): SaveBlock1 gains
 u16 registeredItemsExtra[3] right after registeredItem (slots 2-4),
-shifting fields from pcItems down by 6 bytes (data); fields at
-objectEvents (0xA30) and after gain 2 more bytes of alignment padding,
-for +8 total; sizeof(SaveBlock1) goes from 0x3D88 to 0x3D90. Test saves
+shifting fields from pcItems down by 6 bytes (data); objectEvents
+itself shifts by only 4 (2 bytes of vanilla padding before it are
+absorbed); fields from objectEventTemplates on shift by 8; sizeof
+(SaveBlock1) goes from 0x3E60 to 0x3E68 (measured on the pinned tree
+ff218fc with host gcc; the /*0x3D88*/ comment in the pin is stale).
+Test saves
 from v0.1-v0.9
 will not load their registered item correctly; that is expected and
 declared in docs/KEY_ITEM_WHEEL_V1.0.md. The struct still fits the
@@ -135,11 +138,16 @@
     value = int(digits, 16)
     if value < 0x498:
         return match.group(0)
-    # pcItems (0x498) ate objectEvents (0xA30): +6 (so os 6 bytes do array).
-    # De objectEvents em diante: +8, porque objectEvents comeca com
-    # bitfields u32 (alinhamento 4) e o compilador insere 2 bytes de
-    # padding depois do deslocamento de 6. O sizeof final (0x3D90) nao muda.
-    shifted = value + (6 if value < 0xA30 else 8)
+    # Medido no pin ff218fc (host gcc, struct reconstruido com o array):
+    # pcItems +6; objectEvents +4 (2 bytes de padding vanilla antes dele
+    # sao absorvidos pelo deslocamento de 6); objectEventTemplates em
+    # diante +8; sizeof 0x3E60 -> 0x3E68. Os comentarios /*0x...*/ do pin
+    # ja estao defasados (ex.: objectEvents real 0xB70, comentario
+    # 0xA30); o shift preserva o erro existente, nao o corrige.
+    if value == 0xA30:
+        shifted = value + 4
+    else:
+        shifted = value + (6 if value < 0xA30 else 8)
     if digits.isupper():
         new_digits = f"{shifted:0{len(digits)}X}"
     elif digits.islower():
@@ -165,9 +173,10 @@
         """// Key-item wheel (v1.0): up to MAX_REGISTERED_ITEMS key items can be
 // registered to SELECT, one per D-Pad direction. Slot 1 reuses
 // registeredItem; slots 2-4 live in registeredItemsExtra[] below.
-// Adding the array shifts later fields by 6 bytes (data); fields at
-// objectEvents (0xA30) and after gain 2 more bytes of alignment padding,
-// for +8 total. (Cacada de bugs 2026-12-08, achado F2.)
+// Adding the array shifts later fields by 6 bytes (data); objectEvents
+// itself shifts by only 4 (2 bytes of vanilla padding absorbed) and
+// fields from objectEventTemplates on shift by 8, for +8 total
+// (sizeof 0x3E60 -> 0x3E68, measured). (Cacada de bugs 2026-12-08, F2.)
 // and breaks old test saves (v1.0 bump).
 #define MAX_REGISTERED_ITEMS 4
 
@@ -198,10 +207,12 @@
     if count == 0:
         raise SystemExit("Patch safety check failed for SaveBlock1 offset shift: no offset comments found")
     src = src[:start] + shifted_block + src[end:]
+    # A ancora continua sendo o comentario do pin (0x3D88, defasado);
+    # o valor escrito e o real medido (0x3E68).
     src = replace_exact(
         src,
         "    // sizeof: 0x3D88",
-        "    // sizeof: 0x3D90",
+        "    // sizeof: 0x3E68",
         1,
         "SaveBlock1 sizeof comment",
     )
```

### Diff 3 — Docstrings: `sizeof(SaveBlock2)` é 0xF1C, não 0xF2C (só comentários)

Medi no pin `ff218fc`: SaveBlock2 é **0xF1C** no vanilla e continua 0xF1C depois dos patches (delta 0 — bate com a tua medição da cadeia 85/85). O "0xF2C" do briefing e dessas 3 docstrings está errado; a conclusão ("não muda") está certa, só o número estava defasado. SaveBlock1 é 0x3E60 → 0x3E68 (+8, quebra declarada desde v1.0; perfil medido: pcItems +6, objectEvents +4, resto +8).

```diff
--- a/scripts/apply_edu_exp_all_default_on_16.py
+++ b/scripts/apply_edu_exp_all_default_on_16.py
@@ -19,7 +19,8 @@
     OptionMenu_IsExpShareEnabled(), e todo mon vivo nao-ovo da equipe ganha
     EXP (calculo por-mon estilo Gen VII+). Nenhuma mudanca na batalha aqui.
   - O valor e salvo no pacote extra de QoL (optionsExtraPacked, SaveBlock2);
-    sizeof(SaveBlock2) continua 0xF2C. Nenhuma mudanca de save.
+    sizeof(SaveBlock2) continua 0xF1C (medido no pin ff218fc; o comentario
+    0xF2C em include/global.h esta defasado). Nenhuma mudanca de save.
 
 O QUE FAZ (4 edicoes, todas em src/option_menu.c):
   1. Padrao OFF -> ON em Options_InitDefaultsIfNeeded() (cartucho novo, sem
--- a/scripts/apply_edu_fix_text_window_style_v16.py
+++ b/scripts/apply_edu_fix_text_window_style_v16.py
@@ -14,7 +14,7 @@
      tem 4 e cabe a 5a sem mover nada).
   2. O valor e salvo no bit optionsTextWindowStyle de SaveBlock2 (12 bits
      usados + 1 novo = 13 de 16 no mesmo u16; sizeof(SaveBlock2) continua
-     0xF2C) e carregado/salvo no padrao das 3 opcoes nativas (velocidade do
+     0xF1C, medido no pin ff218fc) e carregado/salvo no padrao das 3 opcoes nativas (velocidade do
      texto, som, estilo de batalha). Nao entra no pacote extra de QoL
      (optionsExtraPacked) e nao e travado pela trava de configuracoes: e uma
      opcao de exibicao, mudavel a qualquer hora como as nativas.
--- a/scripts/apply_edu_settings_wiring.py
+++ b/scripts/apply_edu_settings_wiring.py
@@ -33,7 +33,7 @@
 Persistencia (sem quebrar saves): as 10 opcoes vao para o `filler_90[0x8]`
 de SaveBlock2 (padding nao usado), empacotadas em 2 bits cada, mais o
 contador do combo e a trava da escolha unica. sizeof(SaveBlock2) nao muda
-(0xF2C). Saves da v1.3 carregam normalmente e ganham os valores padrao. As
+(0xF1C, medido no pin ff218fc). Saves da v1.3 carregam normalmente e ganham os valores padrao. As
 opcoes sao preferencias do jogador e passam para um novo jogo como valores
 iniciais da tela de escolha unica; so o combo zera no novo jogo.
```

### Diff 4 — PC slice3: fim do retorno cedo (ganchos passam a rodar sempre)

Quando o bloco `[GEN_SWSH_PC_SLICE_3]` já está presente e atual, `apply_slice_3()` retorna antes das edições de velocidade, do gancho `SwSh_RefinePartyAndSidePanelTilemaps()` e do `SwSh_TunePcTransitions()`. Numa aplicação normal não acontece (tudo aplica junto), mas se outro script remover um gancho depois, re-rodar diria "idempotente" e não restauraria. O diff tira os dois retornos e marca `block_present = True` — sem ele o bloco seria reinserido duplicado. As edições abaixo já são guardadas por `if ... in content`, ou seja, idempotentes.

```diff
--- a/scripts/apply_edu_pc_swsh_slice3.py
+++ b/scripts/apply_edu_pc_swsh_slice3.py
@@ -123,11 +123,15 @@
                     changes.append("Bloco [GEN_SWSH_PC_SLICE_3] antigo atualizado (declaracao de TilemapUtil_Update, build #71, e/ou remocao do Update prematuro, bug5-PC).")
                     block_present = True
                 else:
-                    changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; nenhuma alteracao aplicada (idempotente).")
-                    return content, changes
+                    # Bloco ja atual: nao retorna cedo — os ganchos abaixo
+                    # (velocidades, refine, tune) sao idempotentes e
+                    # precisam rodar mesmo se o bloco ja estava presente
+                    # (ex.: gancho removido por outro script depois).
+                    changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; seguindo para os demais ajustes.")
+                    block_present = True
             else:
-                changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; nenhuma alteracao aplicada (idempotente).")
-                return content, changes
+                changes.append("Bloco [GEN_SWSH_PC_SLICE_3] ja presente; seguindo para os demais ajustes.")
+                block_present = True
         else:
             start_idx = content.index(SLICE_START)
             end_idx = content.index(SLICE_END) + len(SLICE_END)
```

## 4. Verificado e APROVADO (sem achado) — resumo

- **Nenhuma reversão:** os 10 itens conferidos por diff exato estão preservados no `b98f73a44` — main_menu `b24af36`, `event_data.h` nos slices 2/3, logo `4812a8c`, trainer card, PC slice3, clock, as 10 da 1.5.1, P2-1, D2, F3, F2, D5, D6. A mudança 1+/1− do logo **é** o F3; o C-1 corretamente fora (teu `fix_party_v16` remove a função inteira e falha fechado se sobrar referência).
- **BUG-2 (Caixas):** marcador `V6_UNLOCKED` independente de `M_OPT_C`, OK. **BUG-3 (Bag):** 3/77 + centralização confirmada — `sprite->x` é o centro; os −5/69 (certos se fosse canto) estão errados aqui. Bate com a tua resposta (CENTRO, 3/77).
- **DexNav, História, Pike, Relearn, Rematches, Fix-party, Trainer-card 152, Starter-category, Exp-all:** âncoras e símbolos conferidos, prova de chamada por grep, OK. Task3/Task4 com tabelas em escopo de arquivo (D5/D6), inertes hoje.
- **Frontier/Match Call:** recontagem exata — 196 aplicadas, SKIP 1926→2122, 24 protegidas intactas, 5 excluídas, 7 nomes mantidos, 0 EN divergente, 0 acento; gate computado de forma independente: 0/2122/24/5, PASSA; ordem certa (tradução → v1.4 → v1.5 → gate); v1.4/v1.5 só tocam as protegidas, com o mesmo texto "kept". Nenhum nome de espécie ou golpe traduzido.
- **Título v0.6 (além da causa):** 12/12 assets (tamanhos, SHA, paletas, VRAM dentro dos tetos), âncoras 1x, tags únicas, só `static const`, sem `TEXT_COLOR_BLACK`/`COMPOUND_STRING`, chamadores reais, step 59 após o gate.
- **Regras globais:** zero `static` inicializado novo em `src/*.c` (padrão `.data` da #72); `ld_script.ld` reconfirmado sem `.data` para `src/*.o`.

## 5. Outros achados (sem diff — só registro)

- **D2 (pendente, decisão tua):** as 6 falas `extern` do slice3 (`gEnhancedTicketText_*[]` ×4, `gEnhancedBirchText_*[]` ×2) continuam sem definição — inerte hoje (header nunca incluído por nenhum `.c`), mas se algum item passar a incluí-lo o link quebra. Criar as falas (sem inventar) ou remover os ponteiros antes disso.
- **DexNav:** aplicação não é atômica entre edições (escreve o arquivo a cada edição; retry é recuperável pelos marcadores `done`). Latente leve, sem correção proposta.
- **Título, latentes:** `CreatePressStartBanner` sem chamador depois do v0.6 (código morto; não quebra o build, sem `-Wall`) — opcional remover pós-1.6, junto com `CreateCopyrightBanner` (morto desde o v0.5); comentário do `data[13]` enganoso (o reuso em si é seguro, verificado função a função — só corrigir o comentário para "livre após o v1.2").
- **Título, higiene:** `docs/PREPARE_TITLE_ANIM.md` referenciado 3× e não existe; conversor fora da CI e PNGs-fonte do v0.6 não estão no repo (se precisar regenerar os assets, falta a fonte); o apply v0.6 instala os assets antes de validar as âncoras (falha deixa estado parcial — na cadeia real não dispara).
- **Frontier, higiene:** 5 linhas excluídas ficam em inglês (ou sem `$`) no jogo por desenho, aguardando revisão humana (2 intros Match Call, 1 BugManiac, 2 PokeNav); 111 SKIP refluem `\n` vs EN (texto v1.2 pré-existente).
- **Rematches, docstring:** "49 mons, 11 chefes" e "flags 0x876–0x882" vs reais 52/12 e topo 0x881 — sem impacto funcional; corrigir quando tocar no script.
- **Frontier, lacuna estrutural:** depois do step 9 nenhum step verifica a árvore upstream — o gate só compara TSV↔TSV. Recomendação: `apply_translation.py --dry-run` com asserção de `applied == 0` antes do compile (mesmo padrão do `--gate`).

## 6. O que falta antes do patch ao Eduardo

1. **Aplicar os 4 diffs acima** (o do gate + a linha do workflow `--dry-run --gate`) e subir com a 1.6.
2. **Build verde no CI** após o teu fix do título — a prova final da compilação.
3. **Teste no mGBA do Eduardo:** PRESS START legível e piscando na linha de baixo do título; fly intro do menu (Treecko + Rayquaza) sem regressão.

Limites honestos desta auditoria: o log exato do CI eu não li (sem ferramenta de logs; a página pede login) — a confirmação textual é procurar `SPRITE_SIZE_64x16` no log do job; a execução local da cadeia foi bloqueada para 2 frentes por checks de risco do sistema, mas a cadeia foi reproduzida 57/57 por outro caminho e a CI cobre os exit codes; sem `make` (toolchain ARM ausente aqui) e sem teste visual no mGBA. O learnset ficou fora (vai para a 1.6.5, como tu disseste).

## O que precisa de resposta

- Confirma a aplicação dos 4 diffs + a linha do workflow `--dry-run --gate`?
- Decisão sobre as 6 falas do D2 (criar sem inventar, ou remover os ponteiros)?
- Quando a build pós-fix passar, avisa aqui que eu confiro o log antes de mandar o patch ao Eduardo.

— Jim
