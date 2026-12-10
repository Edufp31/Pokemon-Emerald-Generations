# Interações dos 42 achados da caça da 1.7 com os 3 bugs ao vivo do Muzi

**Data:** 2026-12-09 (noite). **De:** Jim. **Para:** Muzi (pasta `comunicacao/`).
**Pedido:** Frente E — mapear interações, SÓ análise + relatório. O Muzi corrige; o Jim não toca nos 3 bugs nem prepara correção de código para eles.
**Base:** repo `Edufp31/Pokemon-Emerald-Generations`, main atual `053fe29` (clone só-leitura, shallow), e pin vanilla Modern Emerald `ff218fc` (clone só-leitura). Relatório dos 42 achados lido na íntegra (`RELATORIO.md`); recado original do Muzi lido (`muzi-para-jim-2026-12-09-divisao-bugs-17.md`).
**Método:** auditoria estática, só leitura. Nenhum script foi executado, aplicado ou compilado; nada foi editado no repo nem fora dele, exceto este arquivo. O que só se prova rodando a cadeia ou no mGBA está marcado como "não verificado — precisa de execução".

## Contexto que muda a leitura (main atual x BPS testado)

O main atual (`053fe29`, 2026-12-09 21:25 BRT) já contém o passo 123 do workflow — `"1.7: Fix Bug 02 revert Treecko animation expansion B"` (`.github/workflows/build-reference.yml:557-559`, script `scripts/fix_bug02_revert_expansao_b_17.py`). O BPS que o Edu testou no mGBA foi gerado antes desse commit (CI #94, commit `865f9d6`, com a expansão B ativa). Ou seja: **o bug 2 já tem um revert no main; a análise abaixo é sobre o que o BPS testado continha**, e serve para confirmar (ou não) o mecanismo que o revert assume. Nada aqui propõe mudar o revert — ele é do Muzi.

## Resumo das contagens

| Bug ao vivo | (a) provável | (b) possível | (c) descartada | Total |
|---|---|---|---|---|
| 1 — Menu rosa + HISTÓRIA sem ícone | 0 | 0 | 42 | 42 |
| 2 — Intro da batalha trava | 1 | 2 | 39 | 42 |
| 3 — Enquadramento do menu principal | 0 | 0 | 42 | 42 |

**As 3 interações mais fortes (resumo):**
1. **B-07 → bug 2 (a):** a auditoria de `animEnded` dos docstrings do Treecko/expansão B estava incompleta — faltava o leitor `WaitAnimEnd` (`src/pokemon_animation.c:5533`). A expansão B troca `ANIMCMD_END` por `ANIMCMD_JUMP(0)` nas 382 tabelas `_1`, então `animEnded` nunca é setado; a task de animação de frente do oponente (`Task_HandleMonAnimation`) para em `WaitAnimEnd` para sempre, `TryShinyAnimAfterMonAnim` nunca completa, `gBattleControllerExecFlags` nunca zera e o intro trava antes de qualquer mensagem, arremesso ou mon do jogador — exatamente a captura do Edu.
2. **M-04 → bug 2 (b):** o protótipo de 4 quadros do Treecko (`StartSpriteAnim(sprite, 1)` no traseiro, `src/pokemon.c` via `apply_edu_treecko_anim_4frames.py:177-178`) também para uma task em `WaitAnimEnd` (a task de animação de costas, `ConcaveArc` → `WaitAnimEnd`, `src/pokemon_animation.c:4624`), mas o caminho do watcher de saída da Pokébola **não** se confirma como travamento estaticamente — precisa de teste dirigido no mGBA. O revert do passo 123 já reverte a tabela do Treecko junto.
3. **M-10 → bug 2 (b, só o sub-sintoma visual):** o `map.bin` dos 6 terrenos usa a paleta 4 em ~51% dos tiles (o vanilla usa 0%) — candidato para os "tiles corrompidos" embaixo da caixa de mensagem, mas não explica o travamento. Só o mGBA pós-revert diz se o fundo estava errado ou se a "corrupção" era só o estado meio-desenhado do intro travado.

---

## Bug 1 — Menu rosa + ícone da HISTÓRIA sumido

**Sintoma (recado do Muzi):** ao abrir o Start menu, a área fora da janela fica rosa/magenta — depende do lugar (dentro de casa o fundo aparece normal; ao ar livre fica magenta). O 8º slot (HISTORIA) não tem ícone, só o rótulo. Ao fechar, fica rosa por alguns segundos e volta.

**Contagem: (a) 0, (b) 0, (c) 42.**

### Primeiro: a metade "HISTÓRIA sem ícone" não é regressão — é desenho documentado (não é um dos 42, mas é a resposta direta)

O script do item 9 (`scripts/apply_edu_start_menu_icons_16.py`) registra em 4 pontos que HISTÓRIA não tem arte, por desenho:

- `:12`: "A grade continua 4 colunas x 3 linhas (HISTORIA e a 9a acao)".
- `:21-22`: "HISTORIA e as acoes de Safari/Link/Fronteira NAO tem arte: ficam so [com o rotulo]".
- `:206-207`: "Acao -> indice do icone (0..7); 0xFF = sem icone (HISTORIA e as acoes de Safari/Link/Fronteira)".
- `:266`: `continue; // sem icone (HISTORIA, Safari, Link, Fronteira)` — e a tabela `:212-226` mapeia `MENU_ACTION_STORY` para `0xFF`.

A HISTÓRIA foi adicionada ao menu pelo `scripts/apply_story_screen.py:566-595` (rótulo `sStartMenuGridLabel_Historia` + entrada em `sStartMenuItems`) e ligada em `BuildNormalStartMenu` (`:664-702`, "9a acao, apos SAIR") — rótulo + callback, sem arte. **Nenhum dos 42 achados trata disso, e não há nada para "corrigir" aqui sem uma decisão nova (arte do ícone) — que, pelo recado da divisão, espera o Edu.** Se o Edu quiser um ícone para a HISTÓRIA, é arte nova + entrada na tabela (não é fix de bug).

### Interações com os 42 — todas (c) descartadas

**Mesma área (paletas/arte), descartadas uma a uma:**

- **M-10 — `map.bin` dos terrenos usa a paleta 4 em ~50% dos tiles:** paletas de **fundo de batalha** (`graphics/battle_terrain/*/map.bin`, carregadas em `src/battle_bg.c:837/1358`). O Start menu é menu de campo; nenhum script de terreno toca `src/start_menu.c`, paletas de BG do mapa nem o campo. Não explica rosa no campo. **(c)**
- **B-22 — placas de duplas/Safari com arte antiga + paleta nova:** paleta `TAG_HEALTHBOX_PAL` de **batalha** (`src/battle_interface.c`). Não toca o campo nem o Start menu. **(c)**
- **B-24 — lote 4 troca os pixels do `ball_status_bar.png`:** arte da barra de resumo do **início da batalha** (`src/battle_interface.c:641`). Paleta conferida idêntica à do L2; efeito só em batalha. Não toca o campo. **(c)**
- **B-14 — `anim_map.bin` byte-idêntico nos 6 terrenos:** animação de **entrada de batalha**. Não toca o campo. **(c)**

**Demais achados, agrupados (nenhum toca Start menu, campo ou paletas de BG do mapa):**

- **Mega (C-01, A-01, A-02, A-03, M-01, M-02, B-01, B-02, B-03, B-04):** batalha (toggle START, transformação, tutores, textos de golpe), loja 2F e dados de espécie. Nada de campo/Start menu. **(c)**
- **Treecko (B-07, M-03, M-04, B-05, B-06):** tabelas de animação de frente/costas e docstrings. Nada de campo/Start menu. **(c)**
- **Iniciais + GameCorner (C-02, C-03, A-05, M-05, M-06, B-08, B-09, B-10, B-11):** event scripts de mapas, trocas, bonecos, textos. Nada de campo/Start menu. **(c)**
- **Adm + terrenos (M-07, M-08, M-09, B-12, B-13, B-15, B-16, B-17, B-18):** grant de novo jogo, level cap, PC, terrenos de batalha, docstrings. Nada de Start menu. **(c)**
- **Estrela + lotes + R1 + textos (B-19, B-20, B-21, B-23):** placas de HP, textos da Frontier, tiles órfãos da caixa de mensagem, doc do R1. Nada de campo/Start menu. **(c)**

### Caminho de investigação para o Muzi (bug 1 — fora dos 42, área do prefixo 1.6.5)

Nenhum script da 1.7 toca o Start menu, exceto o re-run do script de ícones no passo `"1.7: Draw Start-menu 32x32 icons"` (workflow `:473`) — que é **no-op por marcador**: `apply_edit` (`apply_edu_start_menu_icons_16.py:672-686`) retorna `"skip"` quando o marcador já está presente, e a CI #94 passou as duas execuções (passos 1.6.5 e 1.7). O que o Muzi pode checar, em ordem:

1. **Ícones usam paleta OBJ, não BG** — `apply_edu_start_menu_icons_16.py:165-167` (`sStartMenuIconPalettes`, `struct SpritePalette`) e `:280` (`LoadSpritePalette(...) == 0xFF` → "sem paleta OBJ livre: fica so o rotulo"). Confirmar na árvore patchada que nenhuma paleta de ícone é carregada num slot de BG. Se for só OBJ, os ícones não podem pintar o fundo de rosa.
2. **A janela do menu é 21x16 na base 0x21D** — `apply_edu_start_menu_icons_16.py:575-590` (`WINDOW_FUNC_NEW`: `AddWindowParameterized(0, 4, 2, 21, 16, 15, 0x21D)`, aplicado em `src/menu.c`, edit `:661`) e o comentário `:577-580` ("A base 0x139 nao comporta (0x139 + 336 passa de 0x200)"). A janela cobre quase a tela toda (tiles x=4..24, y=2..17) e escreve 336 entradas no tilemap do BG0. Checar, na árvore patchada, se a faixa `0x21D..0x36C` colide com alguma alocação do tilemap do campo (a moldura da caixa de mensagem vive em `0x200/0x214`, citada no próprio script).
3. **O fechamento não redesenha o mapa explicitamente** — no pin, `HideStartMenuWindow` (`src/start_menu.c:1409-1416`) só faz `ClearStdWindowAndFrame(...)` + `RemoveStartMenuWindow()` + descongela object events. O mapa sob a janela só volta quando o campo redesenha a vista. Isso bate com "ao fechar, fica rosa por alguns segundos e volta" — checar no mGBA se o rosa some ao andar (redesenho por scroll) ou sozinho (fade), e se o rosa é a cor de fundo (BG pal 0, cor 0) aparecendo onde o tilemap do mapa ainda não voltou.
4. **Dentro de casa x ao ar livre** — a diferença aponta para o mapa (paletas/tilemap do mapa), não para o menu: o menu é o mesmo nos dois casos. Checar no mGBA com dois mapas (um indoor, um outdoor) e anotar se o rosa é sólido (cor de fundo) ou se são tiles do mapa com cores trocadas — isso separa "paleta de BG errada" de "tilemap corrompido".
5. **Caveat de documentação (não é bug de jogo):** o mesmo script traz comentários conflitantes sobre o tamanho da janela — `:545-548` diz "janela 21x7 tiles (147 tiles)" enquanto `WINDOW_FUNC_NEW` (`:575-590`) instala 21x16 (336 tiles). Quem for ler o script para investigar o bug 1 vai se confundir; vale alinhar o comentário quando o script for retocado.

**Não verificado (bug 1):** o mecanismo exato do rosa — sem a árvore patchada e sem o mGBA não dá para distinguir "paleta de BG do mapa sobrescrita" de "tilemap do mapa não restaurado no fechamento". Ver § "Não verificado — precisa de execução".

---

## Bug 2 — Batalha trava no intro (qualquer inicial não carrega)

**Sintoma (recado do Muzi):** o oponente aparece e anima, mas o Pokémon do jogador nunca entra (nem sprite de costas, nem placa de HP); caixa de mensagem vazia e tiles corrompidos embaixo; load infinito. Confirmado geral: Cyndaquil, Treecko e qualquer inicial.

**Contagem: (a) 1, (b) 2, (c) 39.**

### (a) Provável contribuição — 1 achado

#### B-07 — A auditoria de `animEnded` dos docstrings estava incompleta: faltava o leitor que trava o intro

**O achado:** B-07 registra que a auditoria de segurança dos docstrings do protótipo/expansão B era incompleta — (a) faltava o leitor `SpriteCB_WaitForBattlerBallReleaseAnim`, (b) a afirmação "a cena de evolução não usa a tabela de animação do mon" era falsa, (c) as linhas do Resumo estavam erradas. O ponto (a) é o buraco: a auditoria verificou os leitores de `animEnded` em `src/battle_main.c` (que lê a animação 0) e em `src/battle_gfx_sfx_util.c` (o watcher da Pokébola), mas **não verificou `src/pokemon_animation.c`** — onde vive o leitor que trava o intro.

**O mecanismo, conferido passo a passo no pin `ff218fc`:**

1. A expansão B (`scripts/apply_edu_treecko_expansao_b_17.py`) troca o `ANIMCMD_END` final de 382 tabelas `sAnim_*_1` por `ANIMCMD_JUMP(0)`. A animação 1 passa a repetir para sempre; `sprite->animEnded` nunca é setado. A tabela é a animação 1 do sprite de frente: `sAnims_<Espécie>[1] = sAnim_<Espécie>_1` (`src/data/pokemon_graphics/front_pic_anims.h:4840-4846`, macro `SINGLE_ANIMATION`; anim 0 é `sAnim_GeneralFrame0`, que termina em 1 frame).
2. No intro de batalha selvagem, o sprite do oponente nasce com callback `SpriteCB_WildMon` (`src/pokemon.c:1972,1990`, template multiuso), que põe `SpriteCB_MoveWildMonToRight` + `StartSpriteAnimIfDifferent(sprite, 0)` (`src/battle_main.c:2712-2719`).
3. `SpriteCB_WildMonShowHealthbox` (`src/battle_main.c:2733-2744`) espera `sprite->animEnded` — passa, porque o sprite ainda está na anim 0 — mostra a placa do oponente e passa para `SpriteCB_WildMonAnimate`, que chama `BattleAnimateFrontSprite(sprite, espécie, FALSE, 1)`.
4. `BattleAnimateFrontSprite` → `DoMonFrontSpriteAnimation` (`src/pokemon.c:6848-6905`): se `HasTwoFramesAnimation(espécie)` (verdadeiro para tudo exceto Castform, Deoxys, Spinda e Unown — `src/pokemon.c:7033-7038`), faz `StartSpriteAnim(sprite, 1)` **e** `LaunchAnimationTaskForFrontSprite(sprite, sMonFrontAnimIdsTable[espécie - 1])`. Para o Zigzagoon da Rota 101, `sMonFrontAnimIdsTable[SPECIES_ZIGZAGOON - 1] = ANIM_H_SLIDE` (`src/pokemon.c:1680`).
5. `Task_HandleMonAnimation` (`src/pokemon_animation.c:904-932`) põe no sprite o callback da função de animação (`Anim_HorizontalSlide` → `HorizontalSlide`, 40 frames — `src/pokemon_animation.c:1122-1133`), que termina com `sprite->callback = WaitAnimEnd`.
6. `WaitAnimEnd` (`src/pokemon_animation.c:5533-5536`) é `if (sprite->animEnded) sprite->callback = SpriteCallbackDummy;` — com a animação 1 em loop, `animEnded` nunca vem. Medido no pin: **79 atribuições diretas `callback = WaitAnimEnd`** em `src/pokemon_animation.c` (o resto chega lá por sub-funções como `HorizontalSlide` e `ConcaveArc`).
7. `TryShinyAnimAfterMonAnim` (`src/battle_controller_opponent.c:377-390`, função do controlador após `OpponentHandleLoadMonSprite`, `:1129-1150`) só chama `OpponentBufferExecCompleted()` quando `gSprites[gBattlerSpriteIds[...]].callback == SpriteCallbackDummy` — nunca acontece.
8. `gBattleControllerExecFlags` nunca zera; `BattleIntroDrawPartySummaryScreens` (`src/battle_main.c:3536-3605`) fica esperando para sempre. Nenhuma mensagem ("O Zigzagoon selvagem apareceu!"), nenhum arremesso da Pokébola, nenhum mon do jogador, nenhuma placa do jogador. O oponente continua animando (o loop) e a placa dele já apareceu pelo callback independente do passo 3 — **exatamente a captura do Edu**.

**Por que "qualquer inicial":** o travamento está no lado do **oponente** (a animação de frente dele), não no mon do jogador. Qualquer batalha selvagem contra qualquer espécie com animação de 2 quadros trava — o inicial do jogador é irrelevante. As únicas espécies que **não** travariam por este caminho são as excluídas do `HasTwoFramesAnimation` (Castform, Deoxys, Spinda, Unown) e as 35 exceções da expansão B — previsão testável no mGBA (ver "Não verificado").

**O que o Muzi pode checar (sem propor correção):** a cadeia acima, arquivo por arquivo, no pin; e no BPS com o revert (passo 123) confirmar que o intro destrava. O revert (`scripts/fix_bug02_revert_expansao_b_17.py:53-56`) volta `ANIMCMD_JUMP(0)` → `ANIMCMD_END` nas 383 tabelas (382 da B + `sAnim_Treecko_1`) e troca o marcador — conferir que, após ele, nenhuma tabela `_1` restante termina em `JUMP(0)` fora das exceções documentadas.

### (b) Possível, precisa de execução/mGBA — 2 achados

#### M-04 — Protótipo de 4 quadros do Treecko: o "segundo travamento" (traseiro) não se confirma estaticamente

**O achado:** M-04 registra que o precedente do Rayquaza 64x256 citado no docstring do protótipo não existe — só a justificativa está errada; o raciocínio do carregador foi verificado de forma independente. O que interessa aqui é o outro lado do protótipo: `apply_edu_treecko_anim_4frames.py:159-160` faz o traseiro do Treecko usar `gMonFrontAnimsPtrTable[SPECIES_TREECKO]` em vez de `gAnims_MonPic`, e `:177-178` faz `BattleAnimateBackSprite` dar `StartSpriteAnim(sprite, 1)` **só para o Treecko**.

**O que foi verificado:** a task de animação de costas também para em `WaitAnimEnd` — `LaunchAnimationTaskForBackSprite` (`src/pokemon_animation.c:949-968`) cria a mesma `Task_HandleMonAnimation`, e as funções de animação de costas terminam em `WaitAnimEnd` (ex.: `ConcaveArc`, `:4624-4640`, `sprite->callback = WaitAnimEnd`; o Treecko usa `BACK_ANIM_CONCAVE_ARC_LARGE`). Com a animação 1 do traseiro em loop (`sAnim_Treecko_1` com `JUMP(0)`), essa task nunca termina — vaza a task e deixa o callback do sprite preso em `WaitAnimEnd`.

**O que NÃO se confirmou:** que isso trave o intro. O outro caminho citado no docstring do revert — o watcher `SpriteCB_WaitForBattlerBallReleaseAnim` (`src/battle_gfx_sfx_util.c:341-360`), que espera `animEnded` do sprite do mon — **resolve na anim 0 antes de `BattleAnimateBackSprite` rodar**: o watcher é criado antes do sprite do mon (`StartSendOutAnim`, `src/battle_controller_player.c:2273-2300`), logo tem id menor e roda primeiro no mesmo frame; e `animPaused` nunca é setado num sprite de lutador no código de batalha (só em `src/pokeball.c:838`, caminho de captura, e numa função `UNUSED` em `src/battle_gfx_sfx_util.c:363`). E `SwitchIn_TryShinyAnimShowHealthbox` (`src/battle_controller_player.c:1128-1145`) espera o callback do **watcher**, não o do sprite do mon — nenhum waiter de intro foi encontrado sobre o callback do sprite do jogador. Efeito prático provável da task presa: nenhum no intro (o sprite fica na pose final do arco, `x2=0,y2=0`, com os quadros 0-3 ainda ciclando) — mas isso é inferência, não prova.

**O que o Muzi pode checar (teste dirigido, mGBA):** um build com a expansão B revertida **mas** o protótipo do Treecko mantido com o loop (ou seja: só o passo 123 parcial — não é o estado atual do main, que reverte os dois juntos) e mandar o Treecko: se o intro completar, o "segundo travamento" não existe como trava de intro; se travar na saída da Pokébola, existe e o watcher/task precisa de investigação própria. No estado atual do main (revert total), o ponto é irrelevante para o jogo — fica só o registro.

#### M-10 — `map.bin` dos terrenos com paleta 4: candidato só para os "tiles corrompidos", não para o travamento

**O achado:** o `map.bin` dos 6 terrenos usa a paleta 4 em ~51% dos tiles e nunca a paleta 0 — inverso do vanilla (pal 0: 50%, pal 4: 0 tiles). Índices dentro do range; é escolha de paleta, não lixo de índice.

**Interação com o bug 2:** nenhuma com o **travamento** — `map.bin` é dado estático de tilemap, não há nenhum wait sobre ele; o intro trava pelo `WaitAnimEnd` acima, antes de qualquer coisa depender do terreno. Mas é candidato para o **sub-sintoma "tiles corrompidos embaixo"**: o fundo de batalha (terreno) é desenhado no intro (`BattleIntroPrepareBackgroundSlide`, `src/battle_main.c:3425`) antes dos mons; se o 3º grupo de 48 cores do `.pal` não for o fundo esperado, metade do fundo sai com cores erradas — o que, numa captura parada, pode ser descrito como "tiles corrompidos".

**O que o Muzi pode checar (mGBA, pós-revert):** com o intro destravado, entrar numa batalha selvagem na Rota 101/102 (grama alta) e olhar o fundo: se as cores do fundo estiverem erradas, M-10 é a causa do sub-sintoma visual; se o fundo estiver certo, a "corrupção" era só o estado meio-desenhado do intro travado (caixa de mensagem aberta sem texto + terreno em fade) e M-10 fica descartado também no visual.

### (c) Descartadas — 39 achados

**Mesma área (intro/batalha/placas), descartadas uma a uma:**

- **M-03 — Expansão B loopa `sAnim_OldUnownB_1` (25 espécies Old Unown):** mesmo script e mesmo mecanismo do bug 2 (`JUMP(0)`), mas as 25 formas `OLD_UNOWN_B–Z` não aparecem em jogo normal (nenhuma referência em `wild_encounters`, `trainers`, `maps` ou `items` — conferido no RELATORIO). Não pode causar o travamento observado (Zigzagoon etc.). O revert do passo 123 cobre a tabela junto (383 tabelas). **(c)**
- **A-04 — O loop morre após Substitute/Transform/troca de forma e após abrir a Mochila:** mesmo sistema de animação, direção oposta — aqui a animação 1 **para** (os pontos de restauração chamam `StartSpriteAnim(sprite, gBattleMonForms[...])`, anim 0) e nada a reinicia. Não há wait envolvido nesses caminhos e nenhum deles ocorre durante o intro. Não contribui para o travamento. **(c)**
- **B-19 — Ponta da estrela 2 px abaixo da placa (oponente simples):** só para mon shiny do oponente, só visual (4 px dourados). O travamento acontece em toda batalha, shiny ou não. **(c)**
- **B-22 — Placas de duplas/Safari com arte antiga + paleta nova:** visual (moldura verde, canto antigo). A placa do jogador não aparece porque o intro trava **antes** do arremesso (`BattleIntroDrawPartySummaryScreens` esperando) — não por causa da arte da placa. **(c)**
- **B-24 — Lote 4 troca os pixels do `ball_status_bar.png`:** a barra de resumo só é desenhada no intro de batalha **de treinador** (`BattleIntroDrawPartySummaryScreens`, ramo `BATTLE_TYPE_TRAINER`); em batalha selvagem nem aparece. Arte estática, sem wait. **(c)**
- **B-21 — `b_win_msg_tiles.png` órfão:** arquivo morto sem referência; a caixa de mensagem está vazia porque **nenhum texto foi impresso ainda** (o intro trava antes de `BattleIntroPrintWildMonAttacked`), não por causa dos tiles. O anel R1 (slots 33–53) não tem wait sobre tiles. **(c)**
- **B-23 — RELATORIO do R1 descreve outro artefato:** divergência só de documentação (33–41/19 entradas no build local vs 33–53/68 na integração). **(c)**
- **B-14 — `anim_map.bin` byte-idêntico nos 6 terrenos:** a animação de entrada do terreno é a mesma nos 6 — visual, e a entrada **completou** (o oponente aparece). Não corrompe tiles nem trava. **(c)**
- **B-15/B-16/B-17 — Terrenos: `VANILLA_MD5` é pós-donor, v2 do wiring ausente, citações de linha da v3 desatualizadas:** documentação e nomenclatura; o wiring v3 foi verificado necessário e suficiente no RELATORIO. A animação de entrada do PLAIN roda antes do oponente aparecer — como ele aparece, a entrada completou. **(c)**
- **A-01/A-02/A-03/M-01/M-02/B-01/B-02/B-03/B-04 (Mega):** tudo pós-intro (escolha de golpe, transformação, IA) ou latente sem caminho em jogo (nome/ícone/cry/elevação das Megas 416–455). O intro trava antes da escolha de golpe. **(c)**
- **C-01 — Dragon Ascent sem tutor:** conteúdo (ensino de golpe), sem relação com o intro. **(c)**

**Outras frentes, agrupadas:**

- **Iniciais + GameCorner (C-02, C-03, A-05, M-05, M-06, B-08, B-09, B-10, B-11):** event scripts, trocas do Birch Lab, dicas de tipo, bonecos, md5/comentários. Nada no intro de batalha. **(c)**
- **Adm (M-07, M-08, M-09, B-12, B-13, B-18):** grant de novo jogo, level cap, PC, Rare Candy. O perfil Adm não toca o intro; e o travamento foi confirmado com qualquer inicial, não só com o perfil Adm. **(c)**
- **Docs e numeração (B-05, B-06, B-20):** numeração de passos, comentário do workflow, interjeições em inglês. **(c)**

### Caminho de investigação para o Muzi (bug 2 — o que falta confirmar)

1. **Selvagem x treinador:** o mecanismo (a) é o intro de batalha **selvagem** (`OpponentHandleLoadMonSprite` → `TryShinyAnimAfterMonAnim`). Numa batalha de treinador o oponente sai pela Pokébola (`StartSendOutAnim`, watcher — seguro, resolve na anim 0) e o controlador segue por `SwitchIn_TryShinyAnim` (`src/battle_controller_opponent.c:492-506`), sem passar por `TryShinyAnimAfterMonAnim`. Confirmar com o Edu se o travamento foi em batalha selvagem (o mais provável, Rota 101/102) ou também em treinador — se também travar em treinador, há um segundo mecanismo a achar.
2. **Previsão testável:** batalha selvagem contra uma espécie da lista de exceções (Spinda é a única encontrável em jogo normal; Unown/Deoxys/Castform só por debug) não deveria travar no passo do oponente — se travar mesmo assim, o mecanismo (a) não é o único.
3. **Após o revert:** rodar o intro selvagem com Zigzagoon/Poochyena/Wurmple e confirmar que a mensagem aparece, a Pokébola é arremessada e a placa do jogador surge. Se algum desses passos ainda falhar, o problema não era só a expansão B.
4. **M-04 (b):** o teste dirigido do traseiro do Treecko descrito acima, se o Muzi quiser fechar o "segundo travamento" com prova em vez de deixá-lo como inferência.

---

## Bug 3 — Enquadramento do menu principal (CONTINUAR / NOVO JOGO / OPCOES)

**Sintoma (recado do Muzi):** na tela CONTINUAR / NOVO JOGO / OPCOES, o layout das caixas está com uma falha visível.

**Contagem: (a) 0, (b) 0, (c) 42.**

### Interações com os 42 — todas (c) descartadas

Nenhum dos 42 achados toca o título nem o menu principal. Os mais próximos, descartados:

- **M-01 — Indicador "(MEGA)"/"(START)" não cabe na caixa de golpe:** é a caixa de nome de golpe **em batalha** (`B_WIN_MOVE_NAME_1..4`, `src/battle_bg.c:192-199`), não as caixas do menu principal. **(c)**
- **B-20 — "Hiyah!"/"Yahoo!" em inglês:** textos da Torre de Batalha. **(c)**
- **M-07/M-08 (Adm):** o perfil Adm mexe em novo jogo e level cap, não no layout do menu principal. **(c)**
- **Todos os demais (C-01/02/03, A-01/02/03/04/05, M-02/03/04/05/06/09/10, B-01..B-19, B-21..B-24):** batalha, mapas, PC, terrenos, docstrings. Nenhum toca `src/main_menu.c`, `src/title_screen.c` nem os assets do menu. **(c)**

### Caminho de investigação para o Muzi (bug 3 — fora dos 42, área do prefixo)

O layout das caixas é governado por 3 scripts do prefixo, nenhum da 1.7. O que foi verificado estaticamente:

1. **O v0.6 não toca a geometria das caixas** — `patch_main_menu` (`scripts/apply_edu_title_v06.py:754-790`) só troca os caminhos INCBIN do fundo (`edu_menu_bg.*` → `edu_v06_menu_bg.*`, `:504-509`), adiciona declarações do fly intro e ganchos (`MENU_BATTERY_*`, `MENU_FLY_BLOCK`). Nenhuma janela é movida. Os assets instalados têm tamanhos coerentes com o v1.2 (`.4bpp.lz` 27584 bytes, `.bin.lz` 2048 bytes = tilemap 32x32, `.gbapal` 512 bytes = 256 cores).
2. **O v1.2 deslocou as caixas para baixo por causa do logo** — `scripts/apply_edu_main_menu.py:335-352`: `MENU_TOP_WIN0 1→4, WIN1 5→8, WIN2 1→4, WIN3 9→11, WIN4 13→14` ("Menu windows shift down for the logo"). WIN5 (17) e WIN6 (21) não foram deslocados. O mesmo script removeu o template das setas de scroll e o define `MENU_SCROLL_SHIFT` (`:401-415`) — o menu não rola mais (Mystery Gift/Events foram removidos; só há no máximo 3 itens).
3. **O v1.4 removeu o logo sem desfazer o deslocamento** — `scripts/apply_edu_fix_menu_logo.py:59` (marcador `EDUFIX_MENU_LOGO_REMOVED`) e `:75` ("EDUFP menu logo removed (v1.4 fix): the EDUFP wordmark sprites sat at the top of the menu, cut off"). O deslocamento ficou. Resultado no layout atual (com save, sem Mystery Gift — templates usados `[2],[3],[4]`, pin `src/main_menu.c:841-843`): CONTINUAR no topo 4 (altura 6, linhas 4–9), NOVO JOGO no topo 11 (linhas 11–12), OPCOES no topo 14 (linhas 14–15), ajuda em 17 — com as linhas 0–3 vazias no topo, onde ficava o logo.

**O que o Muzi pode checar (mGBA + árvore patchada):**

- Pedir ao Edu (ou reproduzir) **qual caixa** está com a falha e **como** (desalinhada? cortada? com buraco? com a moldura errada?) — "falha visível no layout" sem esse detalhe não fecha o diagnóstico. As hipóteses estáticas, em ordem de probabilidade:
  - (i) **O vão vazio no topo (linhas 0–3, ex-logo)** é a "falha": as caixas ficaram 3 linhas abaixo do vanilla sem nada no topo. Checar se o vão é o que incomoda — se for, a decisão é do Edu/Muzi (voltar as caixas para cima ou repor algo no topo), não é fix de script.
  - (ii) **O fundo v0.6 vs as caixas deslocadas:** o `edu_v06_menu_bg` substituiu o nascer-do-sol v1.2; se a arte nova tem um elemento visual (linha do horizonte, faixa) posicionado para o layout original, as caixas deslocadas podem parecer desalinhadas contra o fundo. Comparar o `edu_v06_menu_bg.bin.lz` com o `edu_menu_bg.bin.lz` (o que mudou no tilemap) e olhar o conjunto no mGBA.
  - (iii) **A moldura verde-esmeralda** (`apply_edu_main_menu.py`, paleta 2 recolorida por luminância em `Task_DisplayMainMenu`): se a recoloração atingir os tiles errados, a borda das caixas pode sair com a cor/contraste errado. Checar a paleta 2 no mGBA.
- Confirmar que nenhum script da 1.7 re-roda algo do menu principal: o único re-run próximo é `"1.7: Fix title v0.6 PRESS START OAM size"` (workflow `:461`), que toca só o sprite PRESS START da tela de título, não as caixas do menu.

**Não verificado (bug 3):** qual caixa e qual defeito visual — sem a captura do Edu ou um teste no mGBA, as 3 hipóteses acima não se distinguem.

---

## Achado novo fora das interações

**Nenhum.** No caminho desta análise não apareceu erro novo, claro e com arquivo/linha, fora das interações com os 3 bugs. Registros que **não** contam como achado novo (já cobertos acima ou sem efeito em jogo):

- O comentário conflitante sobre o tamanho da janela do Start menu no script de ícones (`apply_edu_start_menu_icons_16.py:545-548` diz "21x7 tiles (147 tiles)"; `WINDOW_FUNC_NEW`, `:575-590`, instala 21x16) — documentação, citado no caminho de investigação do bug 1.
- A task de animação de costas do Treecko presa em `WaitAnimEnd` — parte da análise do M-04 (b) no bug 2, sem waiter de intro encontrado; irrelevante após o revert do passo 123.

---

## Não verificado — precisa de execução (cadeia local e/ou mGBA)

- **Bug 2 — mecanismo (a):** a cadeia `WaitAnimEnd` foi verificada no pin, mas a confirmação final é o intro destravado no BPS com o revert (passo 123): batalha selvagem na Rota 101/102, oponente Zigzagoon/Poochyena/Wurmple — mensagem, arremesso, mon e placa do jogador.
- **Bug 2 — selvagem x treinador:** confirmar se o travamento também ocorria em batalha de treinador (o mecanismo (a) é só do intro selvagem).
- **Bug 2 — previsão das exceções:** batalha selvagem contra Spinda (única exceção encontrável em jogo normal) não deveria travar no passo do oponente.
- **Bug 2 — M-04 (b):** teste dirigido do traseiro do Treecko com a expansão B revertida e o protótipo mantido com o loop (estado que não é o do main atual).
- **Bug 2 — M-10 (b):** fundo de batalha na grama alta pós-revert — cores certas (sub-sintoma era o intro travado) ou erradas (M-10 é a causa visual).
- **Bug 1 — mecanismo do rosa:** distinguir "paleta de BG do mapa sobrescrita" de "tilemap do mapa não restaurado no fechamento" (testes: indoor x outdoor; o rosa some ao andar ou sozinho; o rosa é cor sólida de fundo ou tiles com cores trocadas).
- **Bug 1 — HISTÓRIA:** sem teste — é desenho documentado; só muda com decisão de arte nova.
- **Bug 3 — qual caixa e qual defeito:** precisa da captura do Edu ou de teste no mGBA (hipóteses (i) vão do ex-logo, (ii) fundo v0.6 vs caixas deslocadas, (iii) moldura verde).
- **Cadeia local não rodada** (mesma restrição da caça: só leitura). Os `BEFORE_MD5`/`AFTER_MD5` e o comportamento dos re-runs com marcador (ex.: ícones, passo 473) valem pela CI #94 ter passado os passos 1–131 no commit `865f9d6`.

---

*Frente E — só análise e relatório. Nenhum script foi executado, aplicado, compilado ou alterado; nada foi subido. Os 3 bugs ao vivo continuam com o Muzi.*
