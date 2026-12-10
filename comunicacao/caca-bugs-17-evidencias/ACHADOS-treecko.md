# Auditoria estática — Frente B: animação do Treecko (protótipo 4 frames + expansão B) — 1.7

- **Data:** 2026-12-09 ~21:00 BRT. **Autor:** Jim (subagente de auditoria).
- **Pedido:** caça a bugs do Muzi (`comunicacao/muzi-para-jim-2026-12-09-caca-bugs-17.md`, 2026-12-09 ~20:41 BRT).
- **Método:** SÓ LEITURA. Nenhum script foi executado, nada foi aplicado, compilado ou testado. Verificação por leitura de texto (`muse.read`, `grep`, `sed`, `awk`, `file`) e por análise dos PNGs com ferramenta própria só de leitura (PIL, sem executar código do repo). O bug da Blazikenite (CI #94, passo 132) é conhecido, está com o Muzi e NÃO faz parte desta frente — ignorado.
- **Bases:** pin vanilla Modern Emerald `ff218fc` em `work/upstream/`; scripts em `work/repo/scripts/`; workflow `work/repo/.github/workflows/build-reference.yml`; assets em `work/repo/assets/edu_treecko_prototype/`.
- **Resumo do resultado:** 6 achados — **0 CRÍTICO, 1 ALTO, 2 MÉDIO, 3 BAIXO**. Nenhum softlock e nenhum crash encontrado. O achado mais grave (ALTO) é comportamental: o loop morre após Substitute/Transform e após abrir a Mochila em batalha, e nada o reinicia.

---

## Achados

### 1. [ALTO] O loop morre após Substitute / Transform / troca de forma — e após abrir a Mochila em batalha — e nada o reinicia

**Arquivos/linhas**
- Scripts: `scripts/apply_edu_treecko_expansao_b_17.py` (converte `ANIMCMD_END` → `ANIMCMD_JUMP(0)` nas 382 tabelas `_1`) e `scripts/apply_edu_treecko_anim_4frames.py` (Treecko costas, `StartSpriteAnim(sprite, 1)` em `BattleAnimateBackSprite`).
- Alvo: `upstream/src/battle_gfx_sfx_util.c:909` e `:994` (`HandleSpeciesGfxDataChange` — Transform/troca de forma) e `:1039` (`LoadBattleMonGfxAndAnimate` — fim do Substitute), que chamam `StartSpriteAnim(sprite, gBattleMonForms[…])` / `animArg` (0 para o Treecko e para a imensa maioria das espécies); `upstream/src/reshow_battle_screen.c:109-118` (`CB2_ReshowBattleScreenAfterMenu` recria os sprites com `CreateBattlerSprite(0..3)`) e `:208+` (`CreateBattlerSprite`, `StartSpriteAnim(sprite, gBattleMonForms[battler])` — anim 0, estática).

**O que está errado**
A anim 1 só é iniciada na entrada do mon (`BattleAnimateFrontSprite`, `src/pokemon.c:6848-6905`, chamado de `src/battle_main.c:2749` e `:2893`; `BattleAnimateBackSprite`, `src/pokemon.c:6931-6945`, chamado só de `src/battle_main.c:3037`). Não existe nenhum outro ponto que reinicie a anim 1 no meio da batalha (conferi todos os chamadores de `BattleAnimateFrontSprite`/`DoMonFrontSpriteAnimation`). Então, quando qualquer um destes eventos zera o sprite para a anim 0, o ciclo 0-1-2-… pára para sempre até o mon sair e voltar:
- **Substitute:** `BattleLoadSubstituteOrMonSpriteGfx` (`battle_gfx_sfx_util.c:998-1035`) recarrega o sprite do mon e `LoadBattleMonGfxAndAnimate` (`:1039`) faz `StartSpriteAnim(sprite, form)` — anim 0. (A restauração dos quadros em si está certa: o reload lê os 4 quadros da tabela.)
- **Transform / troca de forma:** `HandleSpeciesGfxDataChange` (`:909`, `:994`) faz o mesmo.
- **Abrir a Mochila em batalha:** `src/item_menu.c:594` (`GoToBagMenu(ITEMMENULOCATION_BATTLE, …, CB2_SetUpReshowBattleScreenAfterMenu2)`) → `ReshowBattleScreenAfterMenu` → `CreateBattlerSprite(0..3)` recria TODOS os sprites de batalha com anim 0. O mesmo acontece após a Mochila da Battle Pyramid (`src/battle_pyramid_bag.c:388`) e após a tela de aprender golpe no meio da batalha (`src/battle_script_commands.c:5606`). Abrir a Mochila é ação rotineira — o efeito é fácil de encontrar jogando.

**Como reproduzir (mGBA, build 1.7)**
1. Batalha com qualquer mon (ou Treecko). Confirma que ele respira em loop.
2. Usa Substitute e espera ele acabar (ou usa Transform, ou abre a Mochila e volta). O mon fica parado no quadro 0 até o fim da batalha (ou até trocar e voltar).

**Sugestão de correção**
Reiniciar a anim 1 nos pontos de restauração, nas mesmas condições da entrada (só com animações ligadas e só se `HasTwoFramesAnimation(species)`): em `LoadBattleMonGfxAndAnimate` quando `loadMonSprite == TRUE`, em `HandleSpeciesGfxDataChange`, e em `CreateBattlerSprite` (ou, no mínimo, documentar como limitação conhecida da 1.7: "o loop pára após Substitute/Transform/Mochila"). Para o Treecko de costas, o reinício tem de ser `StartSpriteAnim(sprite, 1)` no sprite traseiro, como já faz `BattleAnimateBackSprite`.

**Severidade: ALTO** — visível, caminho comum (Mochila), quebra a promessa central da frente; sem trava nem crash.

---

### 2. [MÉDIO] A expansão B loopa `sAnim_OldUnownB_1` (25 espécies Old Unown) enquanto o Unown foi excluído — e a contagem "382 espécies" está errada

**Arquivos/linhas**
- Script: `scripts/apply_edu_treecko_expansao_b_17.py` — `UNOWN_1` (28 nomes) e `FIXED_EXCEPTIONS`; o check `unown_found != sorted(UNOWN_1)` usa o regex `sAnim_Unown\w*_1$`, que NÃO casa `sAnim_OldUnownB_1`; a tabela cai no ramo "elegível" e vira `JUMP(0)`.
- Alvo: `upstream/src/data/pokemon_graphics/front_pic_anims.h:2912` (`sAnim_OldUnownB_1`, ritmo `(0,30),(1,30),(0,1)` — igual ao do Unown), `:5107` (`SINGLE_ANIMATION(OldUnownB)`), `:5542-5566` (25 entradas do ponteiro `gMonFrontAnimsPtrTable` apontando para `sAnims_OldUnownB`).
- Espécies: `upstream/include/constants/species.h:252-276` (`SPECIES_OLD_UNOWN_B` … `SPECIES_OLD_UNOWN_Z`).
- Critério furado: `upstream/src/pokemon.c:7033-7038` (`HasTwoFramesAnimation` só exclui `CASTFORM`, `DEOXYS`, `SPINDA`, `UNOWN`) — para Old Unown ela retorna `TRUE`, então o loop seria visível se essas espécies aparecessem, ao contrário do Unown normal (excluído porque `HasTwoFramesAnimation(UNOWN)` é falso).

**O que está errado**
A exclusão do Unown cobre 28 tabelas mas esquece a 29ª tabela de Unown. O docstring afirma que Unown está excluído, sem mencionar Old Unown. Efeito prático hoje: **nulo em jogo normal** — conferi e não há nenhuma referência a `OLD_UNOWN` em `src/data/wild_encounters/`, `src/data/trainers/`, `src/data/maps/` nem `src/data/items/` (só dados: `species_info.h`, `pokedex_orders.h`, learnsets, tabelas gráficas). Mas a contagem do release note está errada: o mapeamento completo da tabela de ponteiros (443 entradas) dá **407 espécies com loop** (406 via B + Treecko via protótipo), 35 excluídas e 1 sem `_1` (Spinda): 407+35+1 = 443. "382" é o número de **tabelas** convertidas pela B (381 tabelas de espécies + `OldUnownB_1`), não de espécies — a diferença de 25 são exatamente os Old Unown.

**Como reproduzir**
Hoje, só por meio fora do jogo normal (debug/cheat para obter um Old Unown e colocá-lo em batalha ou no Resumo): ele respiraria em loop enquanto o Unown normal não respira. E o release note da 1.7 (`build-reference.yml:617`, "front-animation loop for 382 species") pode ser conferido contra o mapeamento acima.

**Sugestão de correção**
Adicionar `sAnim_OldUnownB_1` às exceções fixas da B (com o motivo: forma antiga do Unown, mesmo critério do Unown) e corrigir o release note para "382 tabelas / 407 espécies" — ou, se a decisão for manter o loop nos Old Unown, documentá-la explicitamente no docstring. A decisão é do Edu/Muzi.

**Severidade: MÉDIO** — violação de escopo declarada ("Unown excluído") e contagem errada; sem efeito em jogo normal.

---

### 3. [MÉDIO] O "precedente" do Rayquaza 64x256 não existe — o protótipo de 4 quadros é inédito no pin

**Arquivos/linhas**
- Script: `scripts/apply_edu_treecko_anim_4frames.py`, docstring, seção "Por que nao precisa mudar o carregador": *"O Rayquaza ja tem front.png 64x256 no pin, com a mesma entrada de tabela — o precedente existe."*
- Alvo: `upstream/graphics/pokemon/rayquaza/anim_front.png` é **64x128** (2 quadros) e `back.png` é **64x64**; varredura de todos os `anim_front.png`/`back.png` do pin: **0** com 64x256. Os PNGs embutidos do Mega Rayquaza (passo 120, `scripts/apply_mega_rayquaza_17.py`, base64 decodificado só para leitura) também são 64x128/64x64 — ou seja, o precedente não existe nem no pin vanilla nem no estado da cadeia antes do protótipo.

**O que está errado**
Apenas a justificativa: o raciocínio do carregador foi verificado por mim de forma independente e está certo (buffer por lutador `MON_PIC_SIZE * 4` = 8192 bytes em `src/battle_gfx_sfx_util.c:1255-1275`, `AllocateMonSpritesGfx`; `DecompressPicFromTable` ignora `.size` e descomprime o stream LZ inteiro, `src/decompress.c:105-112`; buffer avulso de anims de movimento também com 8192 bytes, `src/battle_anim_mons.c:2095-2096`; frente e costas do Treecko descomprimem exatamente 8192 bytes). Mas a revisão do protótipo se apoiou num fato falso, e tanto o `anim_front.png` 64x256 quanto o `back.png` 64x256 são os primeiros do projeto — ou seja, o caminho do carregador para 4 quadros nunca foi exercido antes, só deduzido.

**Como reproduzir**
`file upstream/graphics/pokemon/rayquaza/anim_front.png` → `64 x 128`; `file` em todos os `anim_front.png` → nenhum `x 256`.

**Sugestão de correção**
Corrigir o docstring: remover a frase do Rayquaza e citar como prova `AllocateMonSpritesGfx` + `DecompressPicFromTable` (com as linhas). Nenhuma mudança de código é necessária por este achado; o teste visual no mGBA (Treecko frente e costas em batalha) continua sendo a confirmação final.

**Severidade: MÉDIO** — integridade do argumento de segurança de uma mudança em toda a ROM; sem risco de execução após verificação independente.

---

### 4. [BAIXO] Os números dos passos no workflow estão errados: protótipo é o 121º, expansão B o 122º (não 117/118)

**Arquivos/linhas**
- `work/repo/.github/workflows/build-reference.yml:549` ("1.7: Apply Treecko 4-frame prototype") e `:553` ("1.7: Apply Treecko animation expansion B"). Contagem direta: 135 passos nomeados, 0 sem nome, num único job — protótipo = 121º, B = 122º; "Compile Generations gameplay baseline" (`:589`) = 131º.

**O que está errado**
Só a numeração citada na task (117/118). A ordem em si está certa (protótipo imediatamente antes da B). Detalhe: o Muzi citou a falha da CI como "passo 132 (Compile)"; pela contagem de passos nomeados o Compile é o 131º — compatível com a contagem do GitHub incluindo o pseudo-passo "Set up job" (que daria protótipo 122 / B 123 / Compile 132). Ou seja, há duas contagens em circulação e a da task (117/118) não bate com nenhuma das duas.

**Sugestão:** padronizar a contagem (ex.: "passo N de 135 passos nomeados") e corrigir onde 117/118 estiver escrito.

**Severidade: BAIXO** — documentação.

---

### 5. [BAIXO] O comentário do workflow sobre a ordem está com a justificativa errada

**Arquivos/linhas**
- `build-reference.yml:384-386`: *"O prototipo do Treecko (4 frames) roda imediatamente ANTES da expansao B: a ancora dele e a tabela vanilla (ANIMCMD_END); se a expansao B rodasse antes, a ancora falharia."*
- Script: `scripts/apply_edu_treecko_expansao_b_17.py`, ramo `if name == "sAnim_Treecko_1": … continue` — a B **pula explicitamente** o Treecko e deixa o `ANIMCMD_END` vanilla intacto.

**O que está errado**
Se a B rodasse antes, a âncora do protótipo (`ANIM_OLD`, tabela vanilla com `ANIMCMD_END`) continuaria a casar — a falha descrita não existe. A ordem protótipo → B continua recomendada (clareza e o estado `treecko_state` que a B imprime), mas a dependência declarada não existe.

**Sugestão:** reescrever o comentário (ex.: "protótipo antes da B por clareza; a B pula o Treecko de qualquer forma").

**Severidade: BAIXO** — documentação.

---

### 6. [BAIXO] A auditoria de `animEnded` dos docstrings está incompleta e com imprecisões

**Arquivos/linhas**
- Docstrings: `scripts/apply_edu_treecko_anim_4frames.py` ("Por que o JUMP(0) nao trava nada") e `scripts/apply_edu_treecko_expansao_b_17.py` (remete à mesma auditoria).
- (a) Falta o leitor mais importante: `upstream/src/battle_gfx_sfx_util.c:341-360` (`SpriteCB_WaitForBattlerBallReleaseAnim`), que espera `animEnded` do sprite do mon na saída da Pokébola e trava o avanço da intro (`src/battle_controller_player.c:1063,1071,1136` esperam o callback dele virar `Dummy`). Verifiquei e **é seguro**: a espera se resolve na anim 0 (`sAnim_GeneralFrame0` / `sAnim_MonPic_0`, `FRAME(0,0), END` — termina em ~1-2 frames, `src/data.c:115-117` e `:269-291`), muito antes de a affine de saída terminar; o sprite invisível tem id menor que o do mon e seu callback roda antes do callback do mon no mesmo frame, então a anim 1 só começa depois de a espera já ter passado. Mas o ponto não estava auditado.
- (b) "A cena de evolucao nao usa a tabela de animacao do mon" — errado: `upstream/src/evolution_scene.c:1656` (`EvoScene_DoMonAnimAndCry` chama `DoMonFrontSpriteAnimation`, que inicia a anim 1); o mesmo vale para o nascimento do ovo (`src/egg_hatch.c:643`, estados 3-4). A conclusão (não trava) continua valendo porque a espera é por `callback == SpriteCallbackDummy` (`EvoScene_IsMonAnimFinished`, `evolution_scene.c:1659-1665`; `egg_hatch.c`, estado 4), não por `animEnded` — mas a afirmação como escrita é falsa.
- (c) Linhas do Resumo citadas como `pokemon_summary_screen.c:4162-4164`; no pin são `:4044-4046` (`SwapMovesTypeSprites`, só escreve `animEnded = FALSE` nos ícones de tipo — confirmado que não há leitor de `animEnded` do sprite do mon no Resumo).

**Sugestão:** completar a lista de leitores de `animEnded` com (a) e corrigir (b) e (c) nos dois docstrings.

**Severidade: BAIXO** — documentação; nenhum dos pontos muda o comportamento (todos verificados como seguros).

---

## Verificado e OK

**Expansão B — contagens e exclusões (pin vanilla)**
- 480 tabelas `sAnim_*`, 418 `_1`, exatamente um `ANIMCMD_END` por tabela (480 ocorrências, nenhum `ANIMCMD_JUMP` pré-existente). Elegíveis 382 = 418 − Treecko (1) − exceções fixas (35: Castform 1, Unown 28, Deoxys 4, Egg 1, None 1). Nenhuma outra `_1` precisaria de exceção automática (só Castform_1 — 1 quadro — e Egg_1 — quadros 2/3 — destoam, e ambas já são exceções fixas).
- Unown: 28 tabelas `_1` (`Unown`, `B`–`Z`, `EMark`, `QMark`), todas ritmo `(0,30),(1,30),(0,1)`, só quadros 0/1 — conferem com a lista do script. Deoxys: 4 tabelas, só quadros 0/1. Castform_1: `FRAME(1,1)` só. Egg_1: `0-1-2-3` com 6 cada; `graphics/pokemon/egg/anim_front.png` é 64x128 (só 2 quadros) — a exclusão está certa. `sAnim_None_1`: `(0,30),(1,30),(0,1)`, espécie nunca exibida. Spinda: não existe `sAnim_Spinda_1`; `sAnims_Spinda = {sAnim_GeneralFrame0}` (manchas via `DrawSpindaSpots`, `src/decompress.c:127-147`) — nada a reescrever.
- Tabelas `_2`/`_3`: 60, das quais 53 referenciam o quadro 2 — bate com o docstring da B; nenhuma `_0`/`_2`/`_3`/`_4` é tocada (a B só reescreve `_1`, e a auto-verificação do script compara as demais byte a byte). `sAnim_Blaziken_4` (única `_4`) e `sAnim_Castform_0` (única `_0`) intactas.
- Nenhuma espécie Gen IV+ entra: o pin só tem Gen I–III (386) + formas (Unown/Deoxys/Old Unown) + Egg/None. A única tabela fora do escopo declarado é a do achado 2 (Old Unown).
- `HasTwoFramesAnimation` (`src/pokemon.c:7033-7038`): falso só para Castform, Deoxys, Spinda, Unown. Egg retorna verdadeiro, mas é inalcançável: ovos não batalham e o Resumo passa `oneFrame = isEgg` (`src/pokemon_summary_screen.c:4151`, `PokemonSummaryDoMonAnimation(sprite, …, summary->isEgg)`), então a anim 1 do ovo nunca inicia. A tabela vanilla do ovo referenciar quadros 2/3 inexistentes é quirk pré-existente do vanilla, fora do alcance da B.
- Ordem: nenhum outro script da cadeia menciona `front_pic_anims` ou `sAnim_` (só os dois do Treecko) — então `EXPECTED_TABLES = 480` vale no passo 122. O Mega Rayquaza (passo 120) não cria tabela `sAnim_` (só entradas de tabela de pics/coordenadas e PNGs 64x128/64x64). A B só toca `front_pic_anims.h` e insere 1 linha de comentário no topo — nada de `.c`, nada de SaveBlock.
- Ritmos preservados por construção (só o terminador muda) e a auto-verificação do script confere ritmo e `JUMP(0)` de cada elegível antes de escrever.

**Protótipo Treecko — PNGs (medição direta, ferramenta própria só de leitura)**
- Frente `treecko_front_4frames_indexed.png`: 64x256, modo P, 16 cores, índices 0–15, paleta == `normal.pal`. Costas: 64x256, modo P, 15 cores, índices 0–15, paleta == `normal.pal`. Originais do pin: frente 64x128, costas 64x64, mesmas paletas.
- Quadro 0 e 1 da frente e quadro 0 das costas são **pixel-idênticos** aos originais. Borda inferior constante em todos os quadros (frente: linha 55 base 0 = 56 base 1; costas: 57 = 58) — o Treecko não afunda nem flutua. Topos: frente 8→6→9→7 (salto +2 px no quadro 1, respiração −1 px nos quadros 2/3); costas 7→8→9→8 — batem com o docstring. Quadros 1/2/3 diferem de fato do quadro 0 (775/470/508 px na frente; 522/741/522 atrás) — animação real.
- Ciclo novo 0(6), 1(12), 2(15), 3(6), `JUMP(0)` = 39 frames; o original era 0(6), 1(15), 0(6), 1(15), 0(3) = 45 frames com `END`. Âncora `ANIM_OLD` casa exatamente com a tabela vanilla (`front_pic_anims.h:2920-2929`).

**Protótipo Treecko — código**
- Âncoras únicas no pin vanilla (contagem exata do texto): `ANIM_OLD` ×1, `TEMPLATE_OLD` ×1, `BACK_ANIM_OLD` ×1 (a linha `gMultiuseSpriteTemplate.paletteTag = speciesTag;` ocorre ×1; a linha do `if (battlerPosition …)` ocorre ×2, mas o bloco de 3 linhas é único).
- Inimigo vs. jogador: inimigo usa a tabela da frente (`SetMultiuseSpriteTemplateToPokemon`, ramo `else`, `src/pokemon.c:3563+`: `gMonFrontAnimsPtrTable[speciesTag]`, com `speciesTag > SPECIES_SHINY_TAG` → `−500`) e inicia a anim 1 em `DoMonFrontSpriteAnimation` (só se `!noCry` e `HasTwoFramesAnimation`); jogador usa o traseiro com a mesma tabela da frente (protótipo) e `StartSpriteAnim(sprite, 1)` em `BattleAnimateBackSprite` (ramo com animações ligadas; único chamador: `SpriteCB_PlayerMonFromBall`, `src/battle_main.c:3037`). Duplas cobertas (`B_POSITION_PLAYER_LEFT/RIGHT`). Shiny dos dois lados: inimigo `277+500=777` → tabela `[277]`; jogador `speciesTag == 777` no template e `species == 277` no `BattleAnimateBackSprite`. O brilho do shiny (`TryShinyAnimation`, estrelas douradas) não é tocado.
- `MAX_MON_PIC_FRAMES == 4` (`include/constants/pokemon.h:307`); `ANIMCMD_JUMP` existe (`gflib/sprite.h:85`, tipo −2 → `animCmdIndex = target`, `gflib/sprite.c:1060`); identificadores usados já existem (`SPECIES_TREECKO = 277`, `SPECIES_SHINY_TAG = 500`, `gMonFrontAnimsPtrTable`, `StartSpriteAnim`). Nada de `static` com inicializador no código novo (o próprio script verifica); nada de símbolo inventado; nada em SaveBlock1/2/Pokemon; idempotente (SKIP) e fail-high nos dois scripts.
- `gAnims_MonPic = {sAnim_MonPic_0..3}`, cada uma `{FRAME(n,0), END}` (`src/data.c:269-293`); `sAnims_*` via `SINGLE_ANIMATION`/`DOUBLE_ANIMATION` = `{GeneralFrame0, _1, [_2]}` (`front_pic_anims.h:4840-4855`) — a anim 0 é sempre estática de fim imediato.
- Carregador: frente e costas do Treecko descomprimem 8192 bytes exatos no buffer por lutador (`MON_PIC_SIZE * 4`, `AllocateMonSpritesGfx`, `battle_gfx_sfx_util.c:1255-1275`; `frameImages[i][j]` em `ptr[i] + j*MON_PIC_SIZE`); `DecompressPicFromTable` ignora `.size` (`src/decompress.c:105-112`). O buffer avulso de anims de movimento também tem 8192 bytes (`src/battle_anim_mons.c:2095-2096`, `battle_anim_effects_2.c:3026`); o Conteste usa o mesmo buffer de 4 quadros (`src/contest.c:3126-3131`, `AllocateMonSpritesGfx` em `:1177`). Coordenadas do Treecko inalteradas (frente 48x48 y_offset 8; costas 64x56 y_offset 6 — tamanho por quadro, não por arquivo). VRAM/CPU: a troca de quadro sobrescreve os mesmos 64 tiles (`RequestSpriteFrameImageCopy`); custo por troca igual ao do vanilla, só repetido — sem crescimento de VRAM e sem cópia extra por frame.
- Transform/Substitute/troca de forma chamam `StartSpriteAnim(sprite, form)` (`battle_gfx_sfx_util.c:909, 994, 1039`) — encerram o ciclo limpamente (é o mecanismo do achado 1, não uma trava).
- Resumo: o Treecko respira sem parar (efeito declarado e desejado); sem leitor de `animEnded` do sprite do mon no Resumo. Pokédex estática (os `StartSpriteAnim` de `src/pokedex.c:2897-2975` estão todos comentados). Party usa ícones. DexNav: `apply_dexnav_fatia1.py` não referencia front pic nem anims (a UI usa ícones). Battle Pike: usa os sprites de batalha (mesmo caso da batalha).

**Loop (`ANIMCMD_JUMP(0)`) — leitores de `animEnded` do sprite do mon, todos verificados**
- `src/battle_main.c:2735` (`SpriteCB_WildMonShowHealthbox`): lê `animEnded` da anim 0, antes de `SpriteCB_WildMonAnimate` iniciar a anim 1 (`:2749`). Seguro.
- `src/battle_main.c:3043` (`SpriteCB_TrainerThrowObject_Main`): sprite do treinador, não do mon. Seguro.
- `src/battle_gfx_sfx_util.c:341-360` (`SpriteCB_WaitForBattlerBallReleaseAnim`): ver achado 6(a) — seguro pela ordem (anim 0 de duração 0 + sprite invisível com id menor).
- `src/battle_controller_link_partner.c:267`, `player_partner.c:279`, `recorded_player.c:342`, `recorded_opponent.c:222,230` (`WaitForMonAnimAfterLoad`): logo após o load, com anim 0 recém-iniciada. Seguro.
- `src/battle_anim_throw.c:839, 2445`: sprite do treinador (Safari Zone / Wally — `AnimTask_ThrowBall_StandingTrainer` é "Safari Zone throw / Wally's throw"). Seguro.
- `src/battle_factory_screen.c:1060`: sprite da Pokébola (balanço), não do mon. Seguro.
- Demais `animEnded` em `battle_anim_*`: sprites de efeito com tabelas próprias (ex.: `AnimGreenStar`, `AnimLeechSeedSprouts`), não o sprite do lutador. Seguro.
- Conteste, evolução, nascimento do ovo, Hall da Fama e troca com Pokébola chamam `DoMonFrontSpriteAnimation` (anim 1) mas esperam por `callback == SpriteCallbackDummy`, não por `animEnded` (`src/contest_util.c:2599-2610` sem espera por `animEnded`; `src/evolution_scene.c:1659-1665`; `src/egg_hatch.c`, estado 4; `src/hall_of_fame.c:1372-1374`; `src/pokeball.c:1128-1130`, onde o `animEnded` lido é o da bola). Seguro — o loop só deixa essas cenas com o mon respirando.

---

## Perguntas pendentes

1. **Old Unown (achado 2):** excluir `sAnim_OldUnownB_1` da expansão B (mesmo critério do Unown) ou documentar que 25 espécies fora das 386 entram no loop? E corrigir o release note para "382 tabelas / 407 espécies"? — decisão do Edu/Muzi.
2. **Loop que morre (achado 1):** corrigir (reiniciar a anim 1 após Substitute/Transform e após o retorno de menu) ou aceitar como limitação conhecida da 1.7? — decisão do Edu/Muzi; se corrigir, é mudança nos scripts (fora do escopo desta auditoria, que não muda script nenhum).
3. **Precedente do Rayquaza (achado 3):** corrigir só o docstring do protótipo (sem mudança de código)? — decisão editorial, sem impacto de execução.
4. **Não verificado — precisa de execução (fora do escopo desta auditoria, por restrição de segurança):** (a) estado exato da cadeia no passo 121 — as âncoras do protótipo foram verificadas ×1 no pin vanilla e nenhum script anterior referencia as strings das âncoras, mas a árvore com os 120 passos aplicados não foi executada aqui; a CI falha alto (fail-high) se alguma âncora divergir; (b) teste visual no mGBA: respiração do Treecko frente/costas, loop geral em batalha, comportamento após Substitute e após abrir a Mochila (achado 1), e Old Unown (só via debug).
5. **Entrega:** este relatório está em `work/treecko/ACHADOS.md` por instrução da task. O pedido do Muzi prevê os achados na pasta `comunicacao/` — subir para lá (e avisar o Muzi) depende de aprovação do Edu; **nada foi subido no GitHub e nenhum script foi alterado**.
