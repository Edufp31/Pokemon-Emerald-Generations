# Caça a bugs na 1.7 — relatório consolidado

**Data:** 2026-12-09 (noite). **De:** Jim. **Para:** Muzi (pasta `comunicacao/`).
**Pedido:** `muzi-para-jim-2026-12-09-caca-bugs-17.md` (~20:41 BRT).
**Alvo:** cadeia da 1.7 — 86 passos da 1.6.5 + 49 novos, na ordem do workflow
`.github/workflows/build-reference.yml` (135 passos nomeados; 126 invocações
de script Python + Compile + verificações). Priorizados os 49 novos.

**Contexto (não é achado novo):** a CI #94 (commit `865f9d6`) passou os passos
1–131 e falhou no Compile por bug CONHECIDO — descrição da Blazikenite em
`src/data/text/item_descriptions.h` com quebra de linha literal em vez de
`\n` (origem `apply_mega_fatia1_v4.py`, linha 399). O Muzi já está corrigindo
(Fatia 1 v5). Não foi mexido nessa linha nem nesse script, e o bug não é
re-reportado aqui.

## Método — e o que NÃO foi rodado

**Auditoria estática, só leitura.** Os 5 auditores leram os scripts na íntegra
e conferiram cada âncora, símbolo e caminho de código contra o pin vanilla
(Modern Emerald `ff218fc`), com medições exatas onde foi possível (geometria
de texto por largura de glifo, histogramas de paleta, contagens de tabelas,
decodificação de payloads base64). Nenhum script foi executado, aplicado,
compilado ou alterado; nada foi subido além deste relatório.

**A cadeia local NÃO foi rodada.** Ao clonar o upstream, o runtime levantou um
alerta de segurança de execução: rodar/aplicar/compilar o conteúdo clonado
só pode acontecer com aval explícito. Como prova de aplicação vale a CI #94
(passos 1–131 PASS no commit `865f9d6`) — todos os 49 scripts novos aplicaram
sem abortar na cadeia real. O que depende da árvore da cadeia (pós-passos
1–118) ou de execução está marcado nos achados como "não verificado — precisa
de execução/cadeia". Teste visual no mGBA continua pendente para todos os
itens visuais.

**Numeração dos passos:** há 3 contagens em circulação — 126 invocações de
`python3`, 135 passos nomeados no workflow, e a UI do GitHub (que soma o
"Set up job"). Neste relatório os passos são citados por **nome do script +
linha do workflow**, não pelo número. Ordem relativa é a mesma em todas as
contagens.

**Frentes auditadas (relatórios de trabalho em `~/workspace/your_files/v17-caca-bugs/work/`):**
- Mega — `work/mega/ACHADOS.md`
- Treecko (protótipo + expansão B) — `work/treecko/ACHADOS.md`
- 9 iniciais + GameCorner — `work/iniciais/ACHADOS.md`
- Perfil Adm + 6 terrenos + PLAIN v3 — `work/adm-terrenos/ACHADOS.md`
- Estrela shiny + lotes de batalha + R1 + speckles + textos — `work/estrela-textos/ACHADOS.md`

## Resumo

| Severidade | Qtde |
|---|---|
| CRÍTICO | 3 |
| ALTO | 5 |
| MÉDIO | 10 |
| BAIXO | 24 |
| **Total** | **42** |

**Os 5 mais graves:**
1. **C-01 — Dragon Ascent não é ensinado por nenhum tutor: Mega Rayquaza inalcançável.**
2. **C-02 — Birch Lab, troca 1: fall-through do `BrendanStarterMudkip1` executa uma segunda troca fantasma e trava a flag para sempre.**
3. **C-03 — Birch Lab, troca 2: o mesmo fall-through trava a flag 2 e os presentes Kanto.**
4. **A-01 — Em batalha dupla, os 2 Pokémon do mesmo lado podem mega-evoluir.**
5. **A-02 — `megaRequested` não é limpo ao desmaiar/trocar: o substituto mega-evolui sozinho, sem apertar START.**

---

## CRÍTICO (3)

### C-01 — Dragon Ascent não é ensinado por nenhum tutor: Mega Rayquaza inalcançável no jogo normal [Mega C1]

**Arquivos:** script `scripts/apply_mega_rayquaza_17.py`, seção 15 (linhas
770–800) e docstring item 2 (linhas 16–20) — adiciona
`TUTOR_MOVE_DRAGON_ASCENT 30`, a entrada em `gTutorMoves` e o bit no bloco
`[SPECIES_RAYQUAZA]` de `src/data/pokemon/tutor_learnsets.h`. Alvo **não
tocado por nenhum script**: `src/field_specials.c:3132–3160`
(`sBattleFrontier_TutorMoves1[10]` e `sBattleFrontier_TutorMoves2[10]`) e
`data/maps/BattleFrontier_Lounge7/scripts.inc`.

**O que está errado:** o único caminho de ensino de tutor-moves no jogo são os
2 tutores da Battle Frontier (Lounge 7), com listas fixas e fechadas de 10
golpes cada; `GetBattleFrontierTutorMoveIndex()` só encontra golpes dessas 2
listas. Dragon Ascent não está em nenhuma, e nenhum script cria NPC, menu,
preço ou texto para ensiná-lo. Fallarbor é Move Relearner e Artisan Cave é
Egg Move Artist. Não há level-up nem TM. O golpe existe (dados, efeito,
battle script, assets da espécie 456), mas **não há nenhuma forma legítima de
obtê-lo** — logo não há Mega Rayquaza no jogo normal. Pior: o Pokédex passa
a listar Dragon Ascent como tutor move do Rayquaza (só exibição), o que torna
o buraco mais visível.

**Como reproduzir:** jogar até a Battle Frontier, falar com os 2 tutores do
Lounge 7 com um Rayquaza no time → Dragon Ascent não aparece em nenhuma das
2 listas (10 + 10 golpes). Verificar também que o Rayquaza não aprende o
golpe por level-up nem por TM.

**Sugestão de correção:** decisão de design antes do código (ver "Perguntas
pendentes"): (a) incluir Dragon Ascent num dos 2 tutores da Frontier —
estender `sBattleFrontier_TutorMoves1` ou `2` para 11 entradas, o `switch
VAR_RESULT` (`case 10` hoje é "sair"), o preço (em BP) e o texto de descrição
em `BattleFrontier_Lounge7/scripts.inc`; ou (b) criar um tutor dedicado (ex.:
NPC em Sootopolis/Lilycove) com script próprio e preço definido. Em qualquer
caso, o custo precisa ser decidido pelo Edu/Muzi — hoje não existe preço para
Dragon Ascent em lugar nenhum.

### C-02 — Birch Lab, troca 1: fall-through do `BrendanStarterMudkip1` executa uma SEGUNDA troca fantasma — e se o jogador recusar, a troca 1 nunca mais completa [Iniciais 1]

**Arquivos:** script `scripts/apply_fix_birchlab_trades_starter166.py`,
linhas 238–256 (`_labels_anchor`, `_labels_after`) e 363–364 (a inserção).
Alvo: `data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc`, linhas
686–692 do vanilla (bloco `BrendanStarterMudkip1`, sem `goto`, cai em
`ChoseTradeMon` na linha 692) e o ponto de inserção logo depois dele.

**O que está errado:** o script insere os 12 rótulos novos de cada troca
**imediatamente após** o bloco `BrendanStarterMudkip`. No vanilla isso era
seguro porque o bloco caía direto em `ChoseTradeMon` — a docstring do próprio
script registra isso ("comportamento idêntico ao goto"). Depois da inserção,
o fall-through cai no **primeiro rótulo novo**, `MayStarterBulbasaur1`, que
executa `setvar VAR_0x8008, INGAME_TRADE_TORCHIC_MAY_BULBASAUR` + `call
DoTrade1` — uma segunda troca completa, pedindo um Bulbasaur e oferecendo um
Torchic. Afeta só jogadora mulher (rival Brendan) que escolheu **Mudkip
(índice 8)** — 1 das 18 combinações sexo × inicial por troca. Os outros 11
rótulos antigos todos terminam com `goto ChoseTradeMon(2)`; só os dois do
Brendan/Mudkip não têm o `goto`.

**Como reproduzir:** jogadora mulher, inicial Mudkip, pós-jogo, falar com o
Brendan no Lab com um Mudkip na party (de preferência sem nenhum Bulbasaur).
Aceitar a troca 1: o jogo troca o Mudkip por um Treecko e mostra
"PleaseBeGoodToMyMudkip"; em seguida, **sem voltar ao mapa**, abre de novo
o diálogo de troca pedindo Bulbasaur e oferecendo Torchic. O caminho normal
do jogador (não tem Bulbasaur): responder NÃO → `DeclineTrade` (msgbox +
`release` + `end`, **sem setar flag**); ou responder SIM e escolher outro mon
→ `NotRequestedMon` (idem, sem flag). Resultado: o **Mudkip já foi
entregue** na primeira troca, mas `FLAG_RIVAL_TRADE_1_COMPLETED` **nunca é
setada** (só `ChoseTradeMon` a seta). Na próxima fala, `RivalPostGame`
oferece a troca 1 de novo, pedindo outro Mudkip — que o jogador não tem mais
como obter (só cruzando um Mudkip com Ditto, e ele acabou de entregar o
único). **Troca 1 travada para sempre; por consequência, troca 2 e a missão
de presentes Kanto (`RivalGiveKantoMons`) também ficam inalcançáveis.** Se a
jogadora tiver um Bulbasaur e aceitar a troca fantasma, ela ganha um Torchic
extra por um Bulbasaur — e a troca 2 depois oferece Torchic de novo
(duplicata).

**Sugestão de correção:** antes (ou junto) de inserir os rótulos novos,
adicionar o `goto ChoseTradeMon` / `goto ChoseTradeMon2` que falta no fim
dos blocos `BrendanStarterMudkip1` e `BrendanStarterMudkip2` (ou,
alternativamente, mudar o ponto de inserção para **depois** de
`ChoseTradeMon(2)`). Recomendado: o `goto` explícito, porque deixa o
fall-through impossível mesmo se a ordem dos rótulos mudar de novo.

### C-03 — Birch Lab, troca 2: o mesmo fall-through trava a flag da troca 2 e os presentes Kanto [Iniciais 2]

**Arquivos:** script `scripts/apply_fix_birchlab_trades_starter166.py`,
linhas 238–256 e 363–364 (mesmo mecanismo do C-02, `trade=2`). Alvo:
`data/maps/LittlerootTown_ProfessorBirchsLab/scripts.inc`, linhas 751–755
do vanilla (`BrendanStarterMudkip2`, sem `goto`, cai em `ChoseTradeMon2`).

**O que está errado:** após a troca 2 legítima (oferece TORCHIC, pede MUDKIP
— 2º exemplar), a execução cai em `MayStarterBulbasaur2`: `setvar
INGAME_TRADE_MUDKIP_MAY_BULBASAUR` + `call DoTrade2` (oferece MUDKIP, pede
BULBASAUR). Recusar ou errar o mon → `DeclineTrade` / `NotRequestedMon` →
`end` sem setar `FLAG_RIVAL_TRADE_2_COMPLETED`.

**Como reproduzir:** jogadora mulher, inicial Mudkip, com um 2º Mudkip
(cruzado antes da troca 1, como o vanilla exige). Completar a troca 2 e
recusar a troca fantasma seguinte. Resultado: a troca 2 é dada como não
feita; `RivalPostGame` volta a oferecer a troca 2 (pedindo um 3º Mudkip); e
`RivalGiveKantoMons` (presentes Bulbasaur/Charmander/Squirtle por missões)
nunca abre, porque exige a flag 2.

**Sugestão de correção:** mesma do C-02 — `goto ChoseTradeMon2` no fim de
`BrendanStarterMudkip2` (ou mudar o ponto de inserção). Ideal corrigir C-02
e C-03 juntos, no mesmo patch.

---

## ALTO (5)

### A-01 — Em batalha dupla, os 2 Pokémon do mesmo lado podem mega-evoluir (regra oficial: 1 Mega por treinador por batalha) [Mega A1]

**Arquivos:** script `scripts/apply_mega_fatia2_v4.py`, linhas 136–138
(declaração) e 253–264 (cheque + marcação). Alvo: `include/battle.h`
(struct `BattleStruct`) e `src/battle_util.c` (`HandleAction_UseMove`).

**O que está errado:** `megaUsed` é declarado como `u8
megaUsed[NUM_BATTLE_SIDES]` e usado como **bitmask por battler**: o toggle
do START testa `!(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] &
gBitTable[gActiveBattler])` e a transformação marca só o bit do atacante. Em
simples isso dá 1 Mega por lado (só há 1 battler por lado). Em **duplas**,
cada battler tem seu bit: o jogador pode mega-evoluir o mon do slot 0 num
turno e o do slot 2 em outro turno — 2 Megas pelo mesmo treinador na mesma
batalha. Em multi-battle por link (2 jogadores por lado) o bit por battler
estaria certo, mas em duplas de 1 treinador está errado.

**Como reproduzir:** batalha dupla com 2 mons segurando pedras (ex.: Blaziken
+ Sceptile). Turno 1: START + golpe com o 1º → mega-evolui. Turno 2: START +
golpe com o 2º → mega-evolui também (o jogo permite; deveria tocar
`SE_FAILURE` e recusar).

**Sugestão de correção:** tratar `megaUsed[side]` como flag por lado, não
por battler: no toggle e na transformação, testar/marcar
`gBattleStruct->megaUsed[side] != 0` (qualquer bit) em vez do bit do
battler — ou trocar o campo para `bool8 megaUsed[NUM_BATTLE_SIDES]`. Manter
o reset por batalha (o `BattleStruct` é `AllocZeroed` por batalha —
`src/battle_util2.c:22` — então o flag já zera a cada luta).

### A-02 — `megaRequested` não é limpo ao desmaiar ou trocar: o mon substituto mega-evolui sozinho, sem apertar START [Mega A2]

**Arquivos:** script `scripts/apply_mega_fatia2_v4.py`, linhas 191–200
(toggle START) e 253–264 (consumo em `HandleAction_UseMove`). Alvo:
`src/battle_controller_player.c` (`HandleInputChooseMove`) e
`src/battle_util.c` (`HandleAction_UseMove`).

**O que está errado:** `megaRequested[battler]` só é zerado dentro de
`HandleAction_UseMove`, **depois** do early-return de battler ausente (`if
(*(&gBattleStruct->absentBattlerFlags) & gBitTable[gBattlerAttacker]) { ...;
return; }` — a âncora da F2, `src/battle_util.c:85` no pin). Dois caminhos
deixam o flag armado no slot: (1) o mon arma a Mega (START) e **desmaia
antes de agir** (veneno, queimadura, dano de fim de turno anterior, ou um
oponente mais rápido o nocauteia): `HandleAction_UseMove` nunca roda para
ele, o flag fica 1, e o substituto — que **reutiliza o mesmo índice de
battler** — mega-evolui automaticamente no 1º golpe, se puder (pedra certa,
ou Rayquaza com Dragon Ascent), sem o jogador apertar START, consumindo a
Mega do lado; (2) o jogador arma a Mega, aperta B para voltar à escolha de
ação e **troca de Pokémon** em vez de lutar: mesmo efeito no mon que entra.
Nenhum outro lugar limpa `megaRequested`.

**Como reproduzir:** simples, Blaziken com Blazikenite + um 2º mon com pedra
(ex.: Sceptile com Sceptilite) no time. (a) Deixe o Blaziken envenenado com 1
de HP, arme a Mega (START) e escolha um golpe: o Blaziken desmaia pelo veneno
antes de agir; mande o Sceptile; no 1º golpe dele, ele mega-evolui sozinho.
(b) Arme a Mega, aperte B, troque para o Sceptile; no 1º golpe dele, mesma
Mega automática.

**Sugestão de correção:** limpar `megaRequested[battler]` quando o battler
sai de cena — no mínimo nos mesmos pontos em que o jogo trata faint/switch
do battler (ex.: ao marcar `absentBattlerFlags`, ou no início de
`HandleAction_UseMove` antes do early-return), e quando o jogador cancela a
escolha de golpe (B) ou escolhe outra ação que não "lutar" em
`HandleInputChooseMove`/escolha de ação. O flag deve valer só para o turno e
o mon em que foi armado.

### A-03 — Habilidades de entrada não disparam ao mega-evoluir (Drought, Intimidate, Trace não ativam) [Mega A3]

**Arquivos:** script `scripts/apply_mega_fatia2_v4.py`, linhas 253–290
(bloco de transformação em `HandleAction_UseMove`). Alvo:
`src/battle_util.c` (`HandleAction_UseMove`) — o bloco só faz
`gBattleMons[gBattlerAttacker].ability =
gSpeciesInfo[megaSpecies].abilities[0]` e recarrega o sprite; não há
nenhuma chamada a `AbilityBattleEffects(ABILITYEFFECT_ON_SWITCHIN, …)`.

**O que está errado:** no jogo oficial, mega-evoluir dispara a habilidade de
entrada da forma Mega. Aqui a habilidade só troca de valor no `gBattleMons`,
sem o gatilho de switch-in. Efeito prático por forma (conferido contra a
tabela da Fatia 4, `apply_mega_fatia4_v6.py:150–188`): **Mega Charizard Y**
(Blaze → Drought): não invoca o sol. **Mega Manectric** (Static/Lightning
Rod → Intimidate): não baixa o ATQ do oponente. **Mega Gardevoir**
(Synchronize → Trace) e **Mega Alakazam** (Synchronize/Inner Focus → Trace):
não copiam a habilidade do oponente quando a base não tinha Trace. Sem efeito
visível quando a habilidade não muda (Mega Tyranitar, Mega Gyarados, Mega
Salamence) nem para habilidades de fim de turno (Speed Boost do Mega Blaziken
funciona, porque o check de fim de turno lê o campo `ability`).

**Como reproduzir:** Charizard com Charizardite Y contra qualquer oponente:
mega-evolua e observe que o clima não muda para sol (o texto de Drought não
aparece e golpes de Fogo/Água não mudam de potência). Mesmo teste com
Manectric + Manectite (o ATQ do oponente não cai) e Alakazam + Alakazite
contra oponente com habilidade copiável.

**Sugestão de correção:** após trocar `ability` (e tipos/stats) no bloco de
transformação, disparar o efeito de entrada da nova habilidade — o mesmo
caminho usado quando um mon entra em campo (`AbilityBattleEffects` com
`ABILITYEFFECT_ON_SWITCHIN` para o battler, como na troca) — limitado às
habilidades que têm efeito de entrada, ou reutilizar a rotina de switch-in já
existente no motor. Atenção: não disparar duas vezes quando a habilidade base
já era a mesma (ex.: Mega Tyranitar Sand Stream).

### A-04 — O loop de animação morre após Substitute / Transform / troca de forma — e após abrir a Mochila em batalha — e nada o reinicia [Treecko 1]

**Arquivos:** scripts `scripts/apply_edu_treecko_expansao_b_17.py`
(converte `ANIMCMD_END` → `ANIMCMD_JUMP(0)` nas 382 tabelas `_1`) e
`scripts/apply_edu_treecko_anim_4frames.py` (Treecko costas,
`StartSpriteAnim(sprite, 1)` em `BattleAnimateBackSprite`). Alvo:
`src/battle_gfx_sfx_util.c:909` e `:994` (`HandleSpeciesGfxDataChange` —
Transform/troca de forma) e `:1039` (`LoadBattleMonGfxAndAnimate` — fim do
Substitute), que chamam `StartSpriteAnim(sprite, gBattleMonForms[…])` /
`animArg` (0 para o Treecko e para a imensa maioria das espécies);
`src/reshow_battle_screen.c:109-118` (`CB2_ReshowBattleScreenAfterMenu`
recria os sprites com `CreateBattlerSprite(0..3)`) e `:208+`
(`CreateBattlerSprite`, `StartSpriteAnim(sprite, gBattleMonForms[battler])`
— anim 0, estática).

**O que está errado:** a anim 1 só é iniciada na entrada do mon
(`BattleAnimateFrontSprite`, `src/pokemon.c:6848-6905`; `BattleAnimateBackSprite`,
`src/pokemon.c:6931-6945`). Não existe nenhum outro ponto que reinicie a anim
1 no meio da batalha (conferidos todos os chamadores de
`BattleAnimateFrontSprite`/`DoMonFrontSpriteAnimation`). Quando qualquer
desses eventos zera o sprite para a anim 0, o ciclo 0-1-2-… pára para sempre
até o mon sair e voltar: **Substitute** (recarrega o sprite e faz
`StartSpriteAnim(sprite, form)` — anim 0), **Transform / troca de forma**
(mesmo), **abrir a Mochila em batalha** (`src/item_menu.c:594` →
`ReshowBattleScreenAfterMenu` → `CreateBattlerSprite(0..3)` recria TODOS os
sprites de batalha com anim 0). O mesmo acontece após a Mochila da Battle
Pyramid (`src/battle_pyramid_bag.c:388`) e após a tela de aprender golpe no
meio da batalha (`src/battle_script_commands.c:5606`). Abrir a Mochila é ação
rotineira — o efeito é fácil de encontrar jogando.

**Como reproduzir (mGBA, build 1.7):** batalha com qualquer mon (ou
Treecko). Confirma que ele respira em loop. Usa Substitute e espera ele
acabar (ou usa Transform, ou abre a Mochila e volta). O mon fica parado no
quadro 0 até o fim da batalha (ou até trocar e voltar).

**Sugestão de correção:** reiniciar a anim 1 nos pontos de restauração, nas
mesmas condições da entrada (só com animações ligadas e só se
`HasTwoFramesAnimation(species)`): em `LoadBattleMonGfxAndAnimate` quando
`loadMonSprite == TRUE`, em `HandleSpeciesGfxDataChange`, e em
`CreateBattlerSprite` (ou, no mínimo, documentar como limitação conhecida da
1.7: "o loop pára após Substitute/Transform/Mochila"). Para o Treecko de
costas, o reinício tem de ser `StartSpriteAnim(sprite, 1)` no sprite
traseiro, como já faz `BattleAnimateBackSprite`.

### A-05 — Petalburg City (Centro Pokémon 1F): a dica de tipo do inicial não existe para os índices 3–8 — nenhum dos 8 scripts cobre [Iniciais 3]

**Arquivos:** nenhum (evento esquecido; fora dos 8 arquivos da frente).
Alvo: `data/maps/PetalburgCity_PokemonCenter_1F/scripts.inc`, linhas 37–56
do vanilla (`SayStarterTypeInfo`).

**O que está errado:** `SayStarterTypeInfo` só tem `call_if_eq
VAR_STARTER_MON, 0 → SayTreeckoType`, `1 → SayTorchicType`, `2 →
SayMudkipType`. Com inicial 3–8 nenhum `call_if_eq` casa: a mulher diz o
texto genérico (`Text_ManyTypesOfPokemon`, "There are many types…") e depois…
nada — o `IsStarterInParty` (via `GetStarterPokemon`, já com 9 entradas pelo
passo 5) retorna TRUE, o script entra em `SayStarterTypeInfo`, não chama
nada e dá `release`/`end`. A fala promete um exemplo ("For example, your X
is a Y type") que nunca vem, em 6 dos 9 iniciais. Não é crash nem softlock,
é conteúdo ausente num diálogo que existe justamente para ensinar tipos.

**Como reproduzir:** escolher Chikorita, Cyndaquil, Totodile, Bulbasaur,
Charmander ou Squirtle; ir ao Centro Pokémon de Petalburg com o inicial na
party; falar com a mulher (NPC que explica tipos). Com Treecko/Torchic/Mudkip
ela dá a dica; com os outros 6, só o texto genérico.

**Sugestão de correção:** novo script (ou extensão desta frente) acrescentando
6 `call_if_eq` (3–8) + 6 blocos `Say*Type` + 6 textos, reaproveitando o
modelo por tipo: grama (Bulbasaur/Chikorita → texto do Treecko), fogo
(Charmander/Cyndaquil → texto do Torchic), água (Squirtle/Totodile → texto do
Mudkip), trocando só o nome da espécie. Textos em pt-BR sem acento, como o
restante.

---

## MÉDIO (10)

### M-01 — O indicador "(MEGA)"/"(START)" não cabe numa linha na caixa de golpe: ele quebra para a 2ª linha em quase todos os golpes [Mega M1]

**Arquivos:** script `scripts/apply_mega_fatia2_v4.py`, linhas 217–237
(sufixo acrescentado ao nome do golpe 0 em `MoveSelectionDisplayMoveNames`);
o fix do bracket só trocou o caractere:
`scripts/apply_fix_mega_bracket_18.py:53` (`" [MEGA]"` → `" (MEGA)"`,
`src/battle_controller_player.c`). Alvo: `src/battle_bg.c:192–199`
(`sStandardBattleWindowTemplates`, `B_WIN_MOVE_NAME_1..4`: `width = 8`
tiles, `height = 2`).

**O que está errado (medido, não estimado):** cada caixa de nome de golpe tem
8 tiles = **64 px** de largura, em `FONT_NARROW`
(`src/battle_message.c:1522`). Medido com a tabela
`gFontNarrowLatinGlyphWidths` (`src/fonts.c:76`) + `charmap.txt`: `" (MEGA)"`
= **31 px**; `" (START)"` = **36 px**. Logo, o sufixo só cabe na mesma linha
se o nome do golpe tiver no máximo **33 px** (`" (MEGA)"`) ou **28 px**
(`" (START)"`) — só golpes curtíssimos (`"CUT (MEGA)"` = 46 px cabe;
`"TACKLE (MEGA)"` = 61 px cabe, mas `"TACKLE (START)"` = 66 px já não cabe).
Exemplos que **não** cabem: `"EARTHQUAKE (MEGA)"` = 81 px, `"DRAGON ASCENT
(MEGA)"` = 94 px, `"FLAMETHROWER"` sozinho já tem 60 px. O impressor de
texto quebra no espaço antes do sufixo, então o indicador cai para a **2ª
linha** da caixa do golpe 0 (a caixa tem 2 linhas, então renderiza dentro da
janela — não estoura para fora nem trava; o cursor fica na 1ª linha). A dica
`"(START)"` é a mais afetada: ela quebra em praticamente todos os golpes.
Medido ainda: `"DRAGON ASCENT"` sozinho = **63 px** — cabe por 1 px na caixa.

**Como reproduzir:** qualquer mon com pedra, na tela de escolha de golpe:
observe o 1º golpe com a dica `"(START)"` (quase sempre em 2 linhas) e,
após armar com START, com `"(MEGA)"` (2 linhas para golpes de 6+ letras). O
caso pior é o Rayquaza com Dragon Ascent: `"DRAGON ASCENT (MEGA)"` ocupa as
2 linhas da caixa.

**Sugestão de correção:** (a) trocar o sufixo por um indicador que não
depende do nome do golpe — ex.: um ícone/letra no canto da caixa, ou o texto
`"(MEGA)"` na janela de descrição/PP em vez de grudado no nome; ou (b)
encurtar para algo que caiba junto aos nomes mais comuns (não há sufixo de
1–2 caracteres legível que resolva todos os casos — mesmo `" (M)"` = ~13 px
estoura nomes de 12 letras); ou (c) aceitar as 2 linhas como desenho (neste
caso, documentar). Precisa de teste visual no mGBA para confirmar como a
quebra aparece de fato (não verificado — precisa de execução).

### M-02 — O inimigo nunca mega-evolui (não há IA de Mega nem pedra em nenhum treinador) [Mega M2]

**Arquivos:** script `scripts/apply_mega_fatia2_v4.py`, linhas 191–200 (o
toggle START só existe em `HandleInputChooseMove`, ou seja, só no controlador
do **jogador** — `src/battle_controller_player.c`). Alvo:
`src/battle_controller_player.c`, `src/battle_util.c`; nenhum script toca
dados de treinadores (`src/data/trainers.h` / `trainers.party`) nem a IA
(`src/battle_ai.c`).

**O que está errado:** a Mega é uma mecânica só do jogador. Nenhum treinador
(líder, Elite, Frontier Brain, rival) segura pedra nem tem código para
apertar START; o caminho de transformação do lado inimigo em
`HandleAction_UseMove` só roda em batalha por link, quando o outro jogador
humano arma a Mega. Numa luta contra treinador com 2+ mons que poderiam
mega-evoluir, o inimigo continuaria sempre na forma base. Isso não é um erro
de compilação nem de estado — é uma lacuna de design da Fatia 2. Se a
intenção for que só o jogador mega-evolua, basta documentar; se a intenção
for simetria, falta IA + pedras nos times inimigos.

**Como reproduzir:** lutar contra qualquer treinador com um mon que teria
pedra (hoje nenhum tem): o inimigo nunca mostra `(MEGA)` nem transforma. Em
link battle, o oponente humano consegue (único caso em que o lado inimigo
transforma).

**Sugestão de correção:** decidir (Edu/Muzi) se a Mega inimiga entra no
escopo. Se sim: (1) dar pedras a treinadores escolhidos nos dados de time;
(2) ensinar a IA a armar a Mega (ex.: quando o mon segura a pedra certa e
ainda não usou a Mega do lado — respeitando o limite de 1 por lado, ver
A-01). Se não: registrar como decisão e seguir.

### M-03 — A expansão B loopa `sAnim_OldUnownB_1` (25 espécies Old Unown) enquanto o Unown foi excluído — e a contagem "382 espécies" está errada [Treecko 2]

**Arquivos:** script `scripts/apply_edu_treecko_expansao_b_17.py` —
`UNOWN_1` (28 nomes) e `FIXED_EXCEPTIONS`; o check `unown_found !=
sorted(UNOWN_1)` usa o regex `sAnim_Unown\w*_1$`, que NÃO casa
`sAnim_OldUnownB_1`; a tabela cai no ramo "elegível" e vira `JUMP(0)`.
Alvo: `src/data/pokemon_graphics/front_pic_anims.h:2912`
(`sAnim_OldUnownB_1`, ritmo `(0,30),(1,30),(0,1)` — igual ao do Unown),
`:5107` (`SINGLE_ANIMATION(OldUnownB)`), `:5542-5566` (25 entradas do
ponteiro `gMonFrontAnimsPtrTable` apontando para `sAnims_OldUnownB`).
Espécies: `include/constants/species.h:252-276` (`SPECIES_OLD_UNOWN_B` …
`SPECIES_OLD_UNOWN_Z`).

**O que está errado:** a exclusão do Unown cobre 28 tabelas mas esquece a
29ª tabela de Unown. O docstring afirma que Unown está excluído, sem
mencionar Old Unown. Efeito prático hoje: **nulo em jogo normal** — conferido
e não há nenhuma referência a `OLD_UNOWN` em `src/data/wild_encounters/`,
`src/data/trainers/`, `src/data/maps/` nem `src/data/items/` (só dados:
`species_info.h`, `pokedex_orders.h`, learnsets, tabelas gráficas). Mas a
contagem do release note está errada: o mapeamento completo da tabela de
ponteiros (443 entradas) dá **407 espécies com loop** (406 via B + Treecko
via protótipo), 35 excluídas e 1 sem `_1` (Spinda): 407+35+1 = 443. "382" é o
número de **tabelas** convertidas pela B (381 tabelas de espécies +
`OldUnownB_1`), não de espécies — a diferença de 25 são exatamente os Old
Unown. Critério furado: `HasTwoFramesAnimation` (`src/pokemon.c:7033-7038`)
só exclui `CASTFORM`, `DEOXYS`, `SPINDA`, `UNOWN` — para Old Unown ela
retorna `TRUE`, então o loop seria visível se essas espécies aparecessem, ao
contrário do Unown normal.

**Como reproduzir:** hoje, só por meio fora do jogo normal (debug/cheat para
obter um Old Unown e colocá-lo em batalha ou no Resumo): ele respiraria em
loop enquanto o Unown normal não respira. E o release note da 1.7
(`build-reference.yml:617`, "front-animation loop for 382 species") pode ser
conferido contra o mapeamento acima.

**Sugestão de correção:** adicionar `sAnim_OldUnownB_1` às exceções fixas da
B (com o motivo: forma antiga do Unown, mesmo critério do Unown) e corrigir o
release note para "382 tabelas / 407 espécies" — ou, se a decisão for manter
o loop nos Old Unown, documentá-la explicitamente no docstring. A decisão é
do Edu/Muzi.

### M-04 — O "precedente" do Rayquaza 64x256 não existe — o protótipo de 4 quadros é inédito no pin [Treecko 3]

**Arquivos:** script `scripts/apply_edu_treecko_anim_4frames.py`, docstring,
seção "Por que nao precisa mudar o carregador": *"O Rayquaza ja tem
front.png 64x256 no pin, com a mesma entrada de tabela — o precedente
existe."* Alvo: `graphics/pokemon/rayquaza/anim_front.png` é **64x128** (2
quadros) e `back.png` é **64x64**; varredura de todos os `anim_front.png` /
`back.png` do pin: **0** com 64x256. Os PNGs embutidos do Mega Rayquaza
(também 64x128/64x64) também não criam o precedente.

**O que está errado:** apenas a justificativa: o raciocínio do carregador foi
verificado de forma independente e está certo (buffer por lutador `MON_PIC_SIZE
* 4` = 8192 bytes em `src/battle_gfx_sfx_util.c:1255-1275`,
`AllocateMonSpritesGfx`; `DecompressPicFromTable` ignora `.size` e descomprime
o stream LZ inteiro, `src/decompress.c:105-112`; buffer avulso de anims de
movimento também com 8192 bytes, `src/battle_anim_mons.c:2095-2096`; frente e
costas do Treecko descomprimem exatamente 8192 bytes). Mas a revisão do
protótipo se apoiou num fato falso, e tanto o `anim_front.png` 64x256 quanto
o `back.png` 64x256 são os primeiros do projeto — ou seja, o caminho do
carregador para 4 quadros nunca foi exercido antes, só deduzido.

**Como reproduzir:** `file graphics/pokemon/rayquaza/anim_front.png` →
`64 x 128`; `file` em todos os `anim_front.png` → nenhum `x 256`.

**Sugestão de correção:** corrigir o docstring: remover a frase do Rayquaza e
citar como prova `AllocateMonSpritesGfx` + `DecompressPicFromTable` (com as
linhas). Nenhuma mudança de código é necessária por este achado; o teste
visual no mGBA (Treecko frente e costas em batalha) continua sendo a
confirmação final.

### M-05 — GameCorner: os bonecos novos de Kanto (121–123) não estão em nenhuma loja — 8 dos 9 bonecos são inalcançáveis por save [Iniciais 4]

**Arquivos:** script `scripts/apply_fix_gamecorner_doll_starter166.py` —
cria as constantes, entradas e gfx dos 3 bonecos, mas não toca em nenhuma
lista de loja. Alvo:
`src/data/battle_frontier/battle_frontier_exchange_corner.h` (listas
`sFrontierExchangeCorner_Decor1`/`Decor2`) — os bonecos de Johto (80–82)
estão em `Decor1`; os de Hoenn (88–90) e os novos de Kanto (121–123) não
estão em lista nenhuma.

**O que está errado:** a menina do GameCorner entrega **um** boneco por save
— o do inicial escolhido — e depois `FLAG_RECEIVED_STARTER_DOLL` (0xE2)
bloqueia qualquer outra entrega. Os outros 8 bonecos passam a existir como
decoração (constante + `gDecorations` + gfx + paleta), mas nada no jogo os
concede ou vende. Para Johto existe o fallback do Exchange Corner (BP); para
Kanto, nem isso. O `.price = 3000` das 3 entradas novas (igual ao dos outros
bonecos de inicial) não tem efeito sem uma loja que as venda. É coerente com
o vanilla para Hoenn (Treecko/Torchic/Mudkip também só vinham da menina),
mas a frente cria 9 bonecos e só 1 é obtível — e o script não registra essa
decisão.

**Como reproduzir:** jogar com qualquer inicial, pegar o boneco da menina,
depois procurar os outros 8 bonecos no Exchange Corner da Battle Frontier e
em qualquer loja: Bulbasaur/Charmander/Squirtle Doll não aparecem em lugar
nenhum.

**Sugestão de correção:** decisão do Edu — ou adicionar os 3 bonecos de
Kanto a `sFrontierExchangeCorner_Decor1` (mesmo BP dos de Johto; preço em BP
a confirmar — o script cita 40 BP sem apontar a tabela), ou registrar
explicitamente que só o boneco do inicial é obtível por design (opção B). Se
for para a loja, verificar também o `Decor1Descriptions` correspondente em
`field_specials.c`.

### M-06 — Fragilidade dos `BEFORE_MD5`: todos os 8 scripts validam contra o estado pós-tradução/pós-item-10, não contra o vanilla [Iniciais 5]

**Arquivos:** todos os 8 scripts da frente dos iniciais (ex.:
`apply_fix_rival_route103_starter165.py:90`, `BEFORE_MD5 = "5877e888…"`,
contra md5 do vanilla `96f52fee…`; idem Lilycove, Birch Lab `scripts.inc`,
Route 104/110/119, Rustboro e GameCorner `scripts.inc`;
`src/data/trade.h` e `src/data/decoration/header.h`/`description.h` também
divergem do vanilla. Só `include/constants/trade.h` e 9 dos 12 arquivos do
GameCorner batem com o vanilla).

**O que está errado:** não é um bug atual — a CI #94 passou os passos 1–131,
então os md5 estavam certos no commit `865f9d6`. Mas a validação é frágil por
construção: os arquivos-alvo já foram reescritos pela tradução (passo 8) e
pelo item 10, e o fail-high aborta o passo inteiro sem escrever nada se um
único md5 divergir. Isso **já mordeu uma vez nesta mesma frente**: a v1 da
Rota 119 falhou na CI (run 48425713881, passo 118) porque o `BEFORE_MD5`
dela descrevia o estado local, não o da CI — só a quebra de linha de um
`.string` diferia.

**Como reproduzir:** alterar qualquer linha do TSV de tradução que toque um
dos mapas da frente (ou o renderer de `apply_translation.py`, `MAX_LINE =
30`) e rodar a cadeia: o passo correspondente aborta com "conteúdo
inesperado" antes de escrever.

**Sugestão de correção:** nenhuma correção urgente; como processo, medir os
`BEFORE_MD5` sempre a partir de uma reprodução da cadeia (como foi feito para
a v2 da Rota 119) e, numa revisão futura, considerar validar por âncora em
vez de md5 de arquivo inteiro nos scripts de `.inc` (o md5 inteiro é o que
torna a tradução um pré-requisito silencioso).

### M-07 — Itens-chave de história concedidos no nascimento quebram o gating da história [Adm 1]

**Arquivos:** script `scripts/apply_perfil_adm_17.py`, `GRANT_RANGES` ("key
items", `"ITEM_MACH_BIKE"`–`"ITEM_DEVON_SCOPE"`, 1x) e `PATCHES[4]` (loop em
`src/new_game.c`, `AdmProfile_Grant()`). Alvo: `src/new_game.c` (função
inserida `AdmProfile_Grant()`), `src/data/items.h` (bolsos conferidos).

**O que está errado:** o grant entrega **todos os 29 itens-chave de Hoenn**
no nascimento, incluindo itens que são o próprio gating da história. Lista
conferida em `include/constants/items.h` + `src/data/items.h` (todos
`POCKET_KEY_ITEMS`, 29/30 slots — o 30º seria o dummy `ITEM_10B` 267, pulado
corretamente): `SS_TICKET` (265), `DEVON_GOODS` (269), `LETTER` (274),
`EON_TICKET` (275), `RED_ORB` (276), `BLUE_ORB` (277), `SCANNER` (278),
`GO_GOGGLES` (279), `METEORITE` (280), `ROOM_1_KEY`/`ROOM_2_KEY`/`ROOM_4_KEY`/`ROOM_6_KEY`
(281–284), `STORAGE_KEY` (285), `ROOT_FOSSIL` (286) + `CLAW_FOSSIL` (287,
os dois — o jogo foi desenhado para o jogador escolher UM), `BASEMENT_KEY`
(271), `OLD_ROD`/`GOOD_ROD`/`SUPER_ROD` (262–264, as 3 de uma vez),
`MACH_BIKE` + `ACRO_BIKE` (259, 272).

**Por que é bug (o compile não pega):** os event scripts da história assumem
que o jogador NÃO tem esses itens. `giveitem` de um item-chave já possuído
falha (`VAR_RESULT = FALSE`); scripts que só setam a flag de "recebido" no
caminho de sucesso podem repetir o evento para sempre (ex.: Mr. Stone
tentando entregar `DEVON_GOODS` que o jogador já tem) ou pular etapas.
`EON_TICKET`, `SS_TICKET`, `RED_ORB`/`BLUE_ORB` e os fósseis permitem
sequence break (Southern Island, navio, os dois fósseis revividos). Nenhum
softlock duro foi **provado** estaticamente — os eventos mais perigosos são
flag-gated, não item-gated — mas nenhum event script foi auditado com os
itens pré-adquiridos.

**Como reproduzir:** novo jogo com nome `Adm` → abrir a bolsa (aba Key
Items, 29 itens) → ir a Slateport e embarcar com `SS_TICKET` antes da
história, ou falar com Mr. Stone em Rustboro com `DEVON_GOODS` já na bolsa.

**Sugestão de correção:** excluir do grant os itens de gating
(`DEVON_GOODS`, `LETTER`, `SS_TICKET`, `EON_TICKET`, `RED_ORB`, `BLUE_ORB`,
`SCANNER`, `METEORITE`, `GO_GOGGLES`, `BASEMENT_KEY`, chaves das salas,
`STORAGE_KEY`, um dos dois fósseis) — ou, se o Edu quiser manter "tudo",
auditar os event scripts de Rustboro/Devon, Dewford/Steven, Slateport,
Southern Island, Mt. Chimney, Abandoned Ship e Cave of Origin com os itens
pré-adquiridos e registrar o comportamento como conhecido. Decisão do Edu (o
perfil é intencionalmente "tudo"), mas o recorte atual não foi uma decisão
explícita sobre esses itens.

### M-08 — Bypass do level cap NÃO cobre o modo Hard (Adm + Hard continua capado) [Adm 2]

**Arquivos:** script `scripts/apply_perfil_adm_17.py`, `PATCHES[5]`
(`src/battle_setup.c`, `GetBadgeLevelCap()`: `if
(FlagGet(FLAG_ADM_PROFILE_TEST)) return 100;`). Alvo:
`src/battle_setup.c`, `GetBadgeLevelCap()` (criada por
`scripts/apply_edu_level_cap_v165.py`, passo anterior) + `getLevelCap()` /
`levelCappedNuzlocke()` (vanilla, `src/battle_setup.c:1877` e `:1915`).

**O que está errado:** a docstring do Adm afirma que "every consumer (EXP
clamp, cap message, EXP bar, Rare Candy gate, daycare, summary) goes through
it [GetBadgeLevelCap], so one bypass covers them all". **Falso.** Todos os
gates verificados no script do level cap checam **dois** predicados:
`levelCappedNuzlocke(...)` **e** `levelCappedBadge(...)` (ex.:
`src/party_menu.c` Rare Candy, `src/battle_script_commands.c` EXP,
`src/daycare.c`, `src/battle_interface.c`,
`src/pokemon_summary_screen.c`). `levelCappedNuzlocke()` não chama
`GetBadgeLevelCap()` — chama `getLevelCap()`, que retorna o cap do modo Hard
(`FLAG_HARD`, por próximo líder) e só retorna 100 quando `!FLAG_HARD ||
FLAG_IS_CHAMPION`. O bypass do Adm só zera o predicado do badge; com
`FLAG_HARD` setado, o predicado Nuzlocke continua bloqueando EXP, Rare Candy,
daycare e barra de EXP. O daycare ainda aplica
`min(getLevelCap(), GetBadgeLevelCap())`, que no Hard é o cap Hard.
**Agravante:** a docstring do próprio level cap diz que o cap Nuzlocke "is
inert in Generations because FLAG_HARD is cleared on new game" — mas
`src/new_game.c:151-152,209-210` **preserva** `FLAG_HARD`/`FLAG_NUZLOCKE`
(`hardPrev`/`nuzlockePrev` lidos antes dos clears e restaurados no fim), ou
seja, o modo Hard pode sim estar setado num new game (escolha de dificuldade
da intro).

**Como reproduzir:** novo jogo `Adm` com modo Hard → subir um mon até o cap
do próximo líder (ex.: 15 antes da 1ª insígnia) → EXP para de entrar e o
Rare Candy é recusado (`gText_WontHaveEffect`), apesar do perfil "sem level
cap".

**Sugestão de correção:** no `GetBadgeLevelCap()` não basta — estender o
bypass ao cap Hard também, ex.: em `levelCappedNuzlocke()` retornar `FALSE`
quando `FlagGet(FLAG_ADM_PROFILE_TEST)`, ou em `getLevelCap()` retornar 100
para Adm antes do teste de `FLAG_HARD`. Corrigir também a frase da docstring.

### M-09 — 25 formas `OLD_UNOWN_B–Z` no PC usam o sprite placeholder "??" [Adm 3]

**Arquivos:** script `scripts/apply_perfil_adm_17.py`, loop do PC
(`species = SPECIES_BULBASAUR; species <= SPECIES_CHIMECHO; species++`,
`CreateBoxMonAt(..., 100, 31, ...)`). Alvo:
`src/data/pokemon_graphics/front_pic_table.h:255-279` (conferido no pin
`ff218fc`).

**O que está errado:** o "411" é **386 espécies reais + 25 formas legadas
`SPECIES_OLD_UNOWN_B`–`Z`** (`include/constants/species.h:257-281` — são as
letras B–Z do Unown como espécies separadas, resto de pokeemerald vanilla;
`SPECIES_UNOWN` é a letra A/base). Todas as 25 apontam para
`gMonFrontPic_DoubleQuestionMark` — o sprite placeholder "??". Ou seja, 25
dos 411 slots do PC (caixas 9–10, espécies 252–276) mostram "??" no lugar do
Pokémon, tanto na caixa quanto em batalha/summary se o jogador usar um deles.
Os dados delas existem (base stats em `species_info.h` via
`OLD_UNOWN_SPECIES_INFO`, learnset em `level_up_learnset_pointers.h:255`,
TMHM, coordenadas) — só o sprite é placeholder.

**Como reproduzir:** novo jogo `Adm` → abrir o PC → caixas 9–10 → 25 Unowns
com sprite "??".

**Sugestão de correção:** decidir com o Edu: (a) excluir `OLD_UNOWN_B–Z` do
grant e documentar o PC como 386 espécies (411 − 25); ou (b) mapear as 25
para o sprite real do Unown correspondente (exige arte/tabela — fora do
escopo desta frente); ou (c) aceitar como conhecido e documentado. Não é
crash — é visual, mas muito visível num perfil feito para exibir a coleção.

### M-10 — `map.bin` dos 6 terrenos usa a paleta 4 em ~50% dos tiles e nunca a paleta 0 — inverso do vanilla [Adm 4]

**Arquivos:** scripts `apply_long_grass_18.py`, `apply_sand_18.py`,
`apply_underwater_18.py`, `apply_pond_18.py`, `apply_mountain_18.py`,
`apply_plain_18.py` (payload `map.bin`, 4096 bytes, decodificado e medido).
Alvo: `graphics/battle_terrain/*/map.bin` → carregado como
`gBattleTerrainTilemap_*` em `src/battle_bg.c:837/1358`, com a paleta
carregada em `src/battle_bg.c:838/1425`:
`LoadCompressedPalette(sBattleTerrainTable[gBattleTerrain].palette,
BG_PLTT_ID(2), 3 * PLTT_SIZE_4BPP)` — ou seja, os 48 cores do `.pal` viram
os slots BG 2, 3 e 4.

**O que está errado (desvio medido, não erro certo):** histograma de paleta
(bits 12–15 de cada entrada u16) do `map.bin`: payload (os 6 terrenos,
idêntico em estrutura): pal 2 ~684, pal 3 ~322, **pal 4 ~1042 (51%)**,
**pal 0: 0 tiles**; vanilla no pin (ex.: `long_grass/map.bin`,
`sand/map.bin`): **pal 0: 1024 (50%)**, pal 2: 992–1024, pal 3: 0–32, **pal
4: 0 tiles**. A paleta 4 existe (3º grupo dos 48 cores) e é usada pelo
vanilla só no `anim_map.bin` — nunca no `map.bin`. O payload inverte o
padrão: o "fundo" que no vanilla usa a paleta 0 (paleta da caixa de texto,
carregada em `BG_PLTT_ID(0)`) passa a usar a paleta 4. Índices de tile estão
dentro do range (máx. 255 = último dos 256 tiles do `tiles.png` 128×128),
então não é lixo de índice — é escolha de paleta. Se o 3º grupo dos 48 cores
do `.pal` não for o fundo esperado, **metade do fundo de batalha sai com
cores erradas** nos 6 terrenos. Só dá para confirmar visualmente.

**Como reproduzir:** batalha selvagem/treinador em cada um dos 6 terrenos
(grama alta, areia Rota 113/tempestade, subaquático, lago/surf, montanha,
plain/padrão) e olhar o fundo; comparar com o vanilla.

**Sugestão de correção:** teste visual no mGBA dos 6 terrenos antes de
considerar a frente fechada; se as cores estiverem erradas, remapear os tiles
de fundo do `map.bin` para a paleta 0 (como o vanilla) ou corrigir o 3º grupo
da paleta.

---

## BAIXO (24)

### B-01 — Formas Mega 416–455 sem nome, sem ícone e sem cry (lacuna conhecida, latente) [Mega B1]

**Arquivos:** scripts `apply_mega_fatia1_v4.py` (não toca
`species_names.h`, `pokemon_icon.c` nem `cry_ids.h`) e
`apply_mega_fatia4_v6.py` (idem, para as 39 formas). Só o Rayquaza preenche
os 3, e só para a 456: `apply_mega_rayquaza_17.py`, seções 29–31. Alvo:
`src/data/text/species_names.h`, `src/pokemon_icon.c` (`gMonIconTable`,
`gMonIconPaletteIndices`), `src/data/pokemon/cry_ids.h`.

**O que está errado:** as 40 formas 416–455 não ganham entrada em nenhuma
das 3 tabelas. O próprio script do Rayquaza registra a lacuna como decisão
("Decisões já tomadas", item 4: "As 40 Megas 416-455 ficam como estão (lacuna
pre-existente, fora do escopo)"). Efeito prático, medido no pin:
`gSpeciesNames` é `[][POKEMON_NAME_LENGTH + 1]` com inicializadores
designados até `SPECIES_DEOXYS_DEFENSE` (414); com a entrada
`[SPECIES_RAYQUAZA_MEGA]` (456) a tabela passa a ter 457 linhas e os índices
416–455 ficam zerados → `GetSpeciesName` de uma Mega devolve `""` (nome
vazio). `gMonIconTable` (máx. `[SPECIES_EGG]` = 415 no pin) passa a ter 457
entradas; 416–455 ficam **NULL** → `GetMonIconTiles` devolveria NULL se algum
caminho pedisse o ícone de uma Mega. `gSpeciesIdToCryId` (138 entradas no
pin) ganha `[179]` (456); os índices 140–178 ficam 0 → `SpeciesToCryId`
(416–455) = 0 (cry 0). **Por que é só BAIXO:** procurei um caminho concreto
em jogo e não há nenhum — todos os usos de nome/ícone/cry leem a espécie
**do time** (base), nunca a de `gBattleMons`: o cry de desmaio
(`PlayerHandleFaintingCry`, `src/battle_controller_player.c:2996`, e
`OpponentHandleFaintingCry`, `:1844`) usa
`GetMonData(&gPlayerParty[…]/&gEnemyParty[…], MON_DATA_SPECIES)`; o nome no
sumário/PC/batalha e o ícone do time/PC também usam a espécie do time; o
Pokédex usa o dex nacional (a Mega mapeia para a base). Ou seja: hoje é
latente (risco de NULL só se um caminho futuro ler o ícone de uma Mega), não
um defeito visível.

**Como reproduzir:** hoje, por jogo normal, não há reprodução visível — é
preciso inspeção de tabela. O risco aparece se algum código futuro (ex.: tela
nova, Frontier) pedir nome/ícone/cry de uma espécie Mega.

**Sugestão de correção:** preencher as 3 tabelas para 416–455 copiando a
base, como o Rayquaza já faz para a 456: nome = nome da base (`"BLAZIKEN"`,
…), ícone = ícone da base + paleta da base, cry = cry da base
(`gSpeciesIdToCryId[espécie - 277]`). É barato (40 linhas por tabela) e
elimina o NULL e o nome vazio de uma vez.

### B-02 — Elevação 0 nas Megas 416–455 (só afeta link battle e Transform) [Mega B2]

**Arquivos:** scripts `apply_mega_fatia1_v4.py` e `apply_mega_fatia4_v6.py`
(não tocam `enemy_mon_elevation.h`); só o Rayquaza copia a elevação:
`apply_mega_rayquaza_17.py`, seção 32 (`[SPECIES_RAYQUAZA_MEGA] = 6`).
Alvo: `src/data/pokemon_graphics/enemy_mon_elevation.h` (`const u8
gEnemyMonElevation[NUM_SPECIES]` — sem entrada = 0).

**O que está errado:** formas base voadoras/flutuantes têm elevação (ex.:
Pidgeot 4) e a Mega correspondente fica com 0. Na prática o inimigo nunca
mega-evolui fora de link battle (ver M-02), então o efeito só aparece lá — o
sprite do oponente Mega ficaria alguns pixels mais baixo que a forma base —
e no `Transform` copiando uma Mega (`src/battle_gfx_sfx_util.c:1185`,
`gEnemyMonElevation[…transformSpecies]`).

**Como reproduzir:** link battle, oponente mega-evolui um Pidgeot (ou outra
forma com elevação base ≠ 0) e compara a altura do sprite com a da forma
base.

**Sugestão de correção:** mesma receita do Rayquaza: copiar a elevação da
base para cada Mega 416–455 em `enemy_mon_elevation.h`.

### B-03 — Dragon Ascent toca a animação de queda de stats 2 vezes para a Defesa [Mega B3]

**Arquivos:** script `scripts/apply_mega_rayquaza_17.py`, linhas 207–258
(`BATTLE_SCRIPT_DRAGON_ASCENT`), em especial a linha 237. Alvo:
`data/battle_scripts_1.s` (novo `BattleScript_EffectDragonAscent`).

**O que está errado:** o bloco de queda faz `playstatchangeanimation
BS_ATTACKER, BIT_DEF | BIT_SPDEF, STAT_CHANGE_MULTIPLE_STATS` e, logo
depois, outro `playstatchangeanimation BS_ATTACKER, BIT_DEF, …` antes do
`setstatchanger STAT_DEF`. O precedente citado no próprio docstring
(`BattleScript_AtkDefDown`, `data/battle_scripts_1.s:3700–3719`) toca **uma**
animação por stat, sem a combinada — ou seja, aqui a seta de queda da DEF
toca 2 vezes (uma combinada, uma individual). Só visual; o texto
(`printfromtable gStatDownStringIds`) e os estágios caem 1 vez cada, certo.
O resto do script confere com os precedentes: termina com `goto
BattleScript_MoveEnd` como o Leaf Blade (`:900–943`, que também traz o
prólogo morto de Surf/Dive — portanto o prólogo `jumpifnotmove MOVE_SURF…`
do Dragon Ascent **não** é bug, é o mesmo padrão vanilla), a queda vem antes
do `tryfaintmon` (cai mesmo se o alvo desmaiar, como Superpower/Overheat) e
errar/proteger desvia antes do bloco (`accuracycheck`/`attackcanceler`).

**Como reproduzir:** Rayquaza com Dragon Ascent acerta o golpe e observa a
animação de queda: a seta da DEF aparece 2 vezes seguidas.

**Sugestão de correção:** remover a linha da animação combinada (`BIT_DEF |
BIT_SPDEF`, `STAT_CHANGE_MULTIPLE_STATS`) e manter só as 2 individuais, igual
ao `AtkDefDown`.

### B-04 — A escala de stats da Mega trunca (±1 ponto) em vez de recalcular [Mega B4]

**Arquivos:** script `scripts/apply_mega_fatia2_v4.py`, linhas 253–290.
Alvo: `src/battle_util.c` (`HandleAction_UseMove`).

**O que está errado:** a transformação recalcula os 5 stats (não o HP, que é
igual em todas as Megas — conferido nas 40 + Rayquaza) por razão: `novo =
(atual * baseMega) / baseOriginal`, com divisão inteira (ex.: Blaziken ATQ
120 → 160). O valor correto viria de `floor((2*base + IV + EV/4) *
nível/100) + 5` com nature, e a razão trunca o resto — erro de até ~1 ponto
por stat, sempre para baixo. Não há overflow (o produto é promovido a `int`
de 32 bits; máx. ~500×190) e não há divisão por zero (nenhuma base é 0). É
aproximação aceitável, mas diverge do cálculo oficial quando IV/EV/nature
entram na conta.

**Como reproduzir:** comparar o stat exibido na batalha de uma Mega (ex.:
ATQ do Mega Blaziken) com o valor recalculado do zero a partir de
IV/EV/nature — diferença de 0–1 ponto em alguns casos.

**Sugestão de correção:** se a precisão importar, recalcular os stats de
batalha a partir dos dados do time (IV/EV/nature/nível) com a base da Mega,
em vez de escalar o stat atual; senão, documentar como aproximação aceita.

### B-05 — Os números dos passos no workflow estão errados: protótipo é o 121º, expansão B o 122º (não 117/118) [Treecko 4]

**Arquivos:** `.github/workflows/build-reference.yml:549` ("1.7: Apply
Treecko 4-frame prototype") e `:553` ("1.7: Apply Treecko animation
expansion B"). Contagem direta: 135 passos nomeados, 0 sem nome, num único
job — protótipo = 121º, B = 122º; "Compile Generations gameplay baseline"
(`:589`) = 131º.

**O que está errado:** só a numeração citada na task (117/118). A ordem em
si está certa (protótipo imediatamente antes da B). Detalhe: o Muzi citou a
falha da CI como "passo 132 (Compile)"; pela contagem de passos nomeados o
Compile é o 131º — compatível com a contagem do GitHub incluindo o
pseudo-passo "Set up job" (que daria protótipo 122 / B 123 / Compile 132).
Ou seja, há duas contagens em circulação e a da task (117/118) não bate com
nenhuma das duas.

**Sugestão:** padronizar a contagem (ex.: "passo N de 135 passos nomeados")
e corrigir onde 117/118 estiver escrito.

### B-06 — O comentário do workflow sobre a ordem está com a justificativa errada [Treecko 5]

**Arquivos:** `build-reference.yml:384-386`: *"O prototipo do Treecko (4
frames) roda imediatamente ANTES da expansao B: a ancora dele e a tabela
vanilla (ANIMCMD_END); se a expansao B rodasse antes, a ancora falharia."*
Script: `scripts/apply_edu_treecko_expansao_b_17.py`, ramo `if name ==
"sAnim_Treecko_1": … continue` — a B **pula explicitamente** o Treecko e
deixa o `ANIMCMD_END` vanilla intacto.

**O que está errado:** se a B rodasse antes, a âncora do protótipo
(`ANIM_OLD`, tabela vanilla com `ANIMCMD_END`) continuaria a casar — a falha
descrita não existe. A ordem protótipo → B continua recomendada (clareza e o
estado `treecko_state` que a B imprime), mas a dependência declarada não
existe.

**Sugestão:** reescrever o comentário (ex.: "protótipo antes da B por
clareza; a B pula o Treecko de qualquer forma").

### B-07 — A auditoria de `animEnded` dos docstrings está incompleta e com imprecisões [Treecko 6]

**Arquivos:** docstrings de `scripts/apply_edu_treecko_anim_4frames.py`
("Por que o JUMP(0) nao trava nada") e
`scripts/apply_edu_treecko_expansao_b_17.py` (remete à mesma auditoria).
(a) Falta o leitor mais importante:
`src/battle_gfx_sfx_util.c:341-360` (`SpriteCB_WaitForBattlerBallReleaseAnim`),
que espera `animEnded` do sprite do mon na saída da Pokébola e trava o
avanço da intro (`src/battle_controller_player.c:1063,1071,1136` esperam o
callback dele virar `Dummy`). Verificado e **é seguro**: a espera se resolve
na anim 0 (`sAnim_GeneralFrame0` / `sAnim_MonPic_0`, `FRAME(0,0), END` —
termina em ~1-2 frames, `src/data.c:115-117` e `:269-291`), muito antes de a
affine de saída terminar; o sprite invisível tem id menor que o do mon e seu
callback roda antes do callback do mon no mesmo frame, então a anim 1 só
começa depois de a espera já ter passado. Mas o ponto não estava auditado.
(b) "A cena de evolucao nao usa a tabela de animacao do mon" — errado:
`src/evolution_scene.c:1656` (`EvoScene_DoMonAnimAndCry` chama
`DoMonFrontSpriteAnimation`, que inicia a anim 1); o mesmo vale para o
nascimento do ovo (`src/egg_hatch.c:643`, estados 3-4). A conclusão (não
trava) continua valendo porque a espera é por `callback ==
SpriteCallbackDummy` (`EvoScene_IsMonAnimFinished`,
`evolution_scene.c:1659-1665`; `egg_hatch.c`, estado 4), não por `animEnded`
— mas a afirmação como escrita é falsa. (c) Linhas do Resumo citadas como
`pokemon_summary_screen.c:4162-4164`; no pin são `:4044-4046`
(`SwapMovesTypeSprites`, só escreve `animEnded = FALSE` nos ícones de tipo
— confirmado que não há leitor de `animEnded` do sprite do mon no Resumo).

**Sugestão:** completar a lista de leitores de `animEnded` com (a) e
corrigir (b) e (c) nos dois docstrings. Nenhum dos pontos muda o
comportamento (todos verificados como seguros).

### B-08 — GameCorner: "BONECO CHARMAN" (14 caracteres) quando "BONECO CHARMAND" (15) caberia — truncado uma letra além do necessário [Iniciais 6]

**Arquivos:** script `scripts/apply_fix_gamecorner_doll_starter166.py`,
linha 237 (`_header_entry("DECOR_CHARMANDER_DOLL", "BONECO CHARMAN", …)`);
a docstring (linhas 48–51) diz que os nomes foram "truncados para 15 cada",
mas "BONECO CHARMAN" tem 14. Alvo: `src/data/decoration/header.h`, entrada
`[DECOR_CHARMANDER_DOLL]` (`.name`, campo `u8 name[16]`, máx. 15 + `\0`).

**O que está errado:** o padrão dos outros bonecos é truncar a espécie em 8
letras: "BONECO BULBASAU" (15), "BONECO CHIKORIT" (15), "BONECO CYNDAQUI"
(15). Para Charmander, 8 letras dariam "BONECO CHARMAND" (15, cabe exato); o
script usou 7 letras ("CHARMAN", 14). Só cosmético — o nome aparece truncado
no menu da base secreta/PC.

**Sugestão de correção:** trocar para `"BONECO CHARMAND"`.

### B-09 — Rota 119 v1 morta em `scripts/` com `BEFORE_MD5` de um estado que a CI nunca produz [Iniciais 7]

**Arquivos:** script `scripts/apply_fix_route119_starter166.py` (v1) vs
`apply_fix_route119_starter166_v2.py` (v2, em uso). Alvo: workflow
`.github/workflows/build-reference.yml`, linha 535 — só a v2 é chamada; a v1
não é referenciada em lugar nenhum.

**O que está errado:** o `diff` v1↔v2 mostra que só mudam a docstring e os
dois md5 (`BEFORE 02c40c43… → 1501ed22…`, `AFTER b43f2e87… → 15afe93a…`); a
v2 cobre exatamente o que a v1 cobria (mesmas âncoras, mesmos 12 `case`). A
v1 fica como arquivo morto com um `BEFORE_MD5` que abortaria se alguém a
recolocasse no workflow — o estado que ele descreve (TSV antigo com "VOAR")
não existe mais no repo.

**Sugestão de correção:** remover a v1 de `scripts/` (ou renomear para
`*.py.bak` fora do diretório de scripts) e deixar só a v2.

### B-10 — `include/constants/vars.h:53` — comentário desatualizado ("0=Treecko, 1=Torchic, 2=Mudkip") [Iniciais 8]

**Arquivos:** nenhum (o comentário não foi atualizado por nenhum passo da
cadeia, nem pelo passo 5 que criou os 9 iniciais). Alvo:
`upstream/include/constants/vars.h:53`, `#define VAR_STARTER_MON 0x4023 //
0=Treecko, 1=Torchic, 2=Mudkip`.

**O que está errado:** só o comentário — o valor e o uso estão certos. Quem
ler o header para auditar os índices 0–8 vai achar que ainda são só 3.

**Sugestão de correção:** atualizar para `// 0=Bulbasaur, 1=Charmander,
2=Squirtle, 3=Chikorita, 4=Cyndaquil, 5=Totodile, 6=Treecko, 7=Torchic,
8=Mudkip`.

### B-11 — GameCorner: a menina diz "tenho BONECAS iguais", mas o item se chama "BONECO …" (origem: TSV de tradução, fora dos 8 scripts) [Iniciais 9]

**Arquivos:** nenhum dos 8 — vem de `scripts/translations_ptbr_full.tsv`,
linha 2622 (`Text_GotTwoOfSameDollWantOne`: "Eu cometi um erro e agora tenho
BONECAS iguais. / Voce quer uma?"). Alvo:
`data/maps/MauvilleCity_GameCorner/scripts.inc`, texto
`MauvilleCity_GameCorner_Text_GotTwoOfSameDollWantOne`.

**O que está errado:** inconsistência de gênero entre a fala ("BONECAS") e o
nome do item entregue ("BONECO BULBASAUR" etc., e "BONECO TREECKO" nos
existentes). Só texto; não quebra nada.

**Sugestão de correção:** uniformizar no TSV para "BONECOS iguais" (ou
manter "BONECAS" e aceitar como coloquial — decisão de texto).

### B-12 — O grant tem 261 itens distintos, não 247 [Adm 5]

**Arquivos:** script `scripts/apply_perfil_adm_17.py`, `GRANT_RANGES` +
`GRANT_SINGLES` + `HELD_ITEMS` (23).

**O que está errado:** contagem recomputada a partir de
`include/constants/items.h` (pin) + `src/data/items.h` (bolsos): bolas 12 +
berries 43 + TM/HM 58 + key items 29 + remédios 26 + Sacred Ash 1 + shards 4
+ vitaminas 9 + battle 5 + repels 4 + pedras evo 6 + Heart Scale 1 + held 23
+ Mega Stones 40 = **261 itens distintos, 0 duplicados**. O "247" é outra
coisa: o total de entradas `POCKET_ITEMS` na árvore **da cadeia** (207 no pin
vanilla + 40 Mega Stones das Fatias 1–3). A docstring do script
("POCKET_ITEMS has 247 entries vs 120 slots") só é verdadeira na árvore da
cadeia, e o pedido da caça ("grant de itens (247 entradas)") confunde os dois
números.

**Impacto:** nenhum no jogo — a matemática de slots conferida está certa (ver
"Verificado e OK"). Só documentação.

**Sugestão:** corrigir o número na docstring/pedido para 261 (grant) e
explicitar 247 = total de `POCKET_ITEMS` na cadeia.

### B-13 — Rare Candy "infinito" pode acabar se o jogador vender/jogar fora/equipar [Adm 6]

**Arquivos:** script `scripts/apply_perfil_adm_17.py`, `PATCHES[6]`
(`src/party_menu.c`, `ItemUseCB_RareCandy`: pula o `RemoveBagItem` quando
Adm). Alvo: `src/party_menu.c:5069-5070` (âncora conferida 1x no pin).

**O que está errado:** o skip só existe no caminho de **uso** pelo menu da
party. Vender, jogar fora (TOSS) ou dar o Rare Candy como held item para um
Pokémon continua removendo do estoque — e não há reposição. O grant semeia
99; se o jogador zerar o estoque por esses caminhos, o "infinito" acaba (o
uso passa a falhar por falta do item, sem mensagem especial).

**Como reproduzir:** perfil Adm → vender os 99 Rare Candies no Poké Mart →
tentar usar Rare Candy: não há mais nenhum.

**Sugestão:** repor 99 ao zerar (checar no uso) ou bloquear venda/descarte
do Rare Candy para Adm; ou documentar como limitação conhecida.

### B-14 — `anim_map.bin` é byte-idêntico nos 6 terrenos (template reutilizado) [Adm 7]

**Arquivos:** os 6 `apply_*_18.py` — payload `anim_map.bin` com md5
`48490b29696b5f215bf2fc70fff9719c` nos 6 (2048 bytes, 512 não-zero).

**O que está errado:** a animação de entrada terá o **mesmo layout** nos 6
terrenos (só os tiles mudam, pois cada `anim_tiles.png` é diferente). Os
índices estão dentro do range (tile máx. 223 < 256 tiles do `anim_tiles.png`
128×128; paletas {0, 4} como o vanilla) e o formato está certo (2048 bytes),
então não é erro funcional — mas é marca de geração por template do ChatGPT:
no vanilla cada `anim_map.bin` é diferente por terreno (tile máx. 40–159
conforme o terreno).

**Como reproduzir:** entrar em batalha nos 6 terrenos e comparar a animação
de entrada (slide) — o desenho é o mesmo em todos.

**Sugestão:** teste visual no mGBA; se a animação parecer deslocada num
terreno (ex.: "grama" na água), gerar `anim_map.bin` próprio por terreno.

### B-15 — `VANILLA_MD5` dos 6 scripts de terreno não é o vanilla do pin — é o estado pós-donor [Adm 8]

**Arquivos:** os 6 `apply_*_18.py`, dicionário `VANILLA_MD5`.

**O que está errado:** os 30 md5 conferem **exatamente** com os arquivos do
donor pack `assets/edu_battle_bg/Battle_Terrain_Vanilla_Plus.zip`
(verificado arquivo a arquivo), e **divergem** do pin `ff218fc` em
`tiles.png`/`map.bin`/`palette.pal` (ex.: `long_grass/tiles.png`: script
`5beaadad…`, pin `e824f5b2…`; `plain/tiles.png` e `plain/map.bin` nem
**existem** no pin — só `palette.pal`). Ou seja, "VANILLA" aqui significa
"estado após `apply_edu_battle_bg.py`", que substitui as 12 pastas de terreno
pelo donor (`apply_edu_battle_bg.py:148-183`, `install_graphics()`). Na ordem
da cadeia está certo (battle_bg roda no passo ~7, terrenos nos 119–124). Mas
o nome engana: rodar um script de terreno contra a árvore pristina (ou antes
do battle_bg) falha fail-high — no `plain`, o erro seria "required vanilla
file is missing" (`expected_state()`: `tiles.png` com base não-nula e arquivo
ausente).

**Sugestão:** renomear para `DONOR_MD5` (ou documentar no cabeçalho que a
base é o donor pack, não o pin). Sem impacto na cadeia atual.

### B-16 — A v2 do wiring não está no repositório — o SHA citado na v3 não pode ser conferido [Adm 9]

**Arquivos:** script `scripts/apply_plain_entry_wiring_17_v3.py`, docstring
("Versao anterior (v2, INTACTA, nao apagar):
`apply_plain_entry_wiring_17.py`, SHA-256 `403c0282…`").

**O que está errado:** o arquivo `apply_plain_entry_wiring_17.py` **não
existe** em `scripts/` (só `apply_plain_entry_wiring_17_v3.py` e
`apply_edu_settings_wiring.py`), então o SHA-256 citado não pode ser
conferido nesta árvore. O workflow só executa a v3 (linha 583) — o risco de
rodar a v2 por engano não existe aqui.

**Sugestão:** guardar a v2 no repo (ou remover a referência/SHA da docstring
se ela foi descartada de propósito).

### B-17 — Citações de linha da docstring da v3 estão desatualizadas em relação ao pin [Adm 10]

**Arquivos:** script `scripts/apply_plain_entry_wiring_17_v3.py`, docstring.

**O que está errado:** as linhas citadas não batem com o pin `ff218fc`:
`DrawBattleEntryBackground()` está em `src/battle_bg.c:1149` (não :1313); o
ramo `MAP_BATTLE_SCENE_NORMAL` com
`sBattleTerrainTable[gBattleTerrain].entryTileset` está em `:1227-1231` (não
:1313-1316); o bloco `[BATTLE_TERRAIN_PLAIN]` está em `:703-711` (não
:707-708); os ramos Frontier/link (`:1171`), líder/campeão/Steven
(`:1207-1222`) e cena não-normal (`:1232`) também divergem. Provavelmente
são linhas da árvore da cadeia (os passos battle_bg/lotes deslocam o arquivo)
— a lógica citada foi conferida e está certa no pin — mas não dá para
verificar as citações sem a árvore da cadeia.

**Sugestão:** nenhuma mudança de código; só alinhar as citações na próxima
revisão da docstring.

### B-18 — Save "Adm" pré-existente não ganha o perfil; nome "Adm" acidental ganha tudo sem aviso [Adm 11]

**Arquivos:** script `scripts/apply_perfil_adm_17.py`, `AdmProfile_Grant()`
(só chamada no fim de `NewGameInitData()`, `src/new_game.c`).

**O que está errado:** o grant só roda no **novo jogo**. Um save antigo
chamado "Adm" (de antes da 1.7) não recebe itens/PC, e a flag
`FLAG_ADM_PROFILE_TEST` fica 0 — ou seja, nem o bypass de cap nem o Rare
Candy infinito valem para ele. Inversamente, qualquer jogador que digite
"Adm" sem querer (3 letras, `StringCompare` exato e case-sensitive — "ADM"
não dispara) ganha tudo permanentemente, sem aviso e sem como desligar (não
existe troca de nome). A docstring registra como "permanent easter egg: any
save named 'Adm' gets everything. Intentional, Eduardo's decision" — ou seja,
é decisão do Edu, não bug de implementação.

**Sugestão:** documentar nas notas da 1.7 (save antigo "Adm" precisa de novo
jogo; não há opt-out). Se o Edu quiser, migrar saves antigos na tela de
Continue — fora do escopo desta frente.

### B-19 — Estrela do oponente simples: ponta 2 px abaixo da borda da placa [Estrela 1]

**Arquivos:** script `scripts/apply_edu_shiny_star_move_inside_17.py`,
`TILES["orig_opp_singles_25"]` (bytes embutidos) e `sEduShinyStarTile[8]`
(linhas do `build_new_block_1()`). Alvo: `src/battle_interface.c`
(`UpdateNickInHealthbox`, tile 25 do sprite esquerdo da placa do oponente
simples) sobre `graphics/battle_interface/healthbox_singles_opponent.png`,
tile 25.

**O que está errado:** o problema apontado no recado do Muzi é **real**.
Conferência byte a byte: o tile original 25 do oponente simples é
`33333333 33333333 22222222 55222222 66556666 88888888 00000000 00000000` —
linhas 0–4 preenchimento, linha 5 = borda inferior (índice 8), linhas 6–7
transparentes. A estrela tem pixels dourados nas linhas 1–7 do tile
(`0x00099000, 0x00099000, 0x00999900, 0x99999999, 0x00999900, 0x00099000,
0x00099000`); as linhas 6–7 (2 px, px 3–4) caem sobre o transparente, ou
seja, **4 px dourados (2 linhas × 2 px) renderizam abaixo da borda inferior
da placa, sobre o fundo de batalha**. O próprio script admite ("a ponta
inferior 2 px abaixo da borda inferior da placa (4 px sobre o fundo)").
Jogador simples e duplas: 24/24 px dentro (conferido nos bytes dos 4 tiles
originais).

**Como reproduzir:** batalha simples contra um Pokémon selvagem ou de
treinador **shiny** do lado do oponente; olhar a pontinha inferior da estrela
dourada embaixo do nome, à esquerda da barra de HP.

**Sugestão de correção:** redesenhar `sEduShinyStarTile` comprimida em 6
linhas (linhas 0–5 do tile, sem ouro nas linhas 6–7) só para o oponente
simples, ou aceitar o artefato (é cosmético, 4 px, e já está documentado no
script). Não mover a estrela para outro tile sem medir: os vizinhos livres
aparentes (ex.: tile 24) não têm bytes originais medidos no script.

### B-20 — "Hiyah!" e "Yahoo!" mantidos em inglês em 4 falas novas do item 10 [Estrela 2]

**Arquivos:** script `scripts/apply_edu_textos_item10_165.py`, linhas 106,
107, 155, 156 (campo `new` das tuplas). Alvo:
`data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc` —
`..._Text_BlackBeltAccept`, `..._Text_BlackBeltIntro`,
`..._Text_HikerAccept`, `..._Text_HikerIntro`.

**O que está errado:** os textos novos mantêm a interjeição em inglês
(`'Hiyah!\nVou registrar imediatamente!$'`, `'Hiyah!\nSou o FAIXA PRETA
{STR_VAR_1}.$'`, `'Yahoo!\nVou fazer o registro, entao.$'`, `'Yahoo!\nSou o
TRILHEIRO {STR_VAR_1}!$'`), enquanto as demais falas do mesmo arquivo
traduzem as interjeições (`Yeehaw!` → `Ihuu!`, `Gwaaah!` → `Aaaah!`,
`Yippee!` → `Oba!`, `Yay-hey!` → `Isso ai!`). Não quebra nada (não há
variável nem acento envolvido), é inconsistência de tradução.

**Como reproduzir:** Torre de Batalha, sala de duplas, falar com o parceiro
FAIXA PRETA ou TRILHEIRO e aceitar/recusar a dupla.

**Sugestão de correção:** traduzir as 4 interjeições (ex.: `Hiyah!` → `E
ai!`/`Opa!`, `Yahoo!` → `Ihuu!`, seguindo o padrão das demais falas do
arquivo) e re-aplicar o item 10; ou registrar como decisão de estilo (manter
o bordão em inglês).

### B-21 — `b_win_msg_tiles.png` (lote 3) fica órfão — arquivo morto no repo [Estrela 3]

**Arquivos:** script `scripts/apply_lote3_battle_msgbox_18.py` (instala
`graphics/battle_interface/b_win_msg_tiles.png`, 59 tiles) e
`scripts/apply_lote3r1_ring_18.py` (declara que NÃO o remove e NÃO o usa).
Alvo: `graphics/battle_interface/b_win_msg_tiles.png` (novo, sem referência
em nenhum `.c`, sem `INCBIN`, sem regra no `.mk`).

**O que está errado:** com o R1, o campo texturizado interno do lote 3 se
perde por desenho (o interior vira preenchimento sólido, tile 10) e o anel
vive nos slots 33–53 do `textbox.png`. O tileset de 59 tiles não é carregado
por nada: é peso morto no repo e confunde quem lê a cadeia (parece que a
caixa de mensagem usa aqueles tiles). Não afeta o build (arquivo sem
referência não entra na ROM).

**Como reproduzir:** `grep -rn "b_win_msg_tiles" src include` → nenhuma
referência.

**Sugestão de correção:** nenhuma agora; registrar a remoção como limpeza
futura (decisão do Muzi/Edu), como o próprio script do ring já sugere.

### B-22 — Placas de duplas (e Safari) mantêm a arte antiga com a paleta nova [Estrela 4]

**Arquivos:** script `scripts/apply_lote1_l2_healthbox_18.py`, docstring "O
que este script NAO instala" — `healthbox_doubles_opponent/player.png` e
`healthbox_safari.png` não foram redesenhados. Alvo:
`graphics/battle_interface/healthbox_doubles_*.png` e
`healthbox_safari.png` (vanilla), renderizados com a paleta L2
(`ball_status_bar.png`).

**O que está errado:** as placas de simples ganharam arte nova (tema escuro,
canto L2 de 27 px); as de duplas/Safari mantêm a arte clara antiga, que com
a paleta nova vira placa escura de **moldura verde** e canto antigo de 34 px
(o script da estrela confirma: "As placas de duplas nao foram redesenhadas
pela L2 e mantem o canto antigo"). O texto continua legível (15,59:1,
segundo o docstring do L2), mas o visual fica inconsistente com as placas de
simples — e o recado do Muzi ("duplas ainda no estilo claro antigo") está
impreciso nesse ponto: a arte é antiga, mas a paleta já as escurece. A
estrela em duplas funciona sobre essa arte (tiles 16/17 medidos; 1 px da
estrela sobre a reentrância da borda esquerda do oponente duplas, admitido
no script como irrelevante).

**Como reproduzir:** qualquer batalha em duplas (ex.: duplas no início do
jogo / Torre de Batalha) e comparar a placa com a de uma batalha simples;
Safari Zone para a placa do Safari.

**Sugestão de correção:** decisão do Edu/Muzi: redesenhar as placas de
duplas/Safari no tema escuro (como as de simples) ou manter como está.

### B-23 — O RELATORIO do R1 descreve outro artefato que não a integração [Estrela 5]

**Arquivos:** `~/workspace/your_files/v18-r1-b-win-msg/RELATORIO.md` ("Slots
extras em 33-41"; "textbox_map_new.bin difere do vanilla em 19 entradas") vs
`scripts/apply_lote3r1_ring_18.py` ("anel fatiado nos slots **33-53**";
"**68 entradas** alteradas (linhas 14-19, cols 0-29)").

**O que está errado:** o RELATORIO descreve o build **local** do Jim (que
reutilizava os tiles vanilla 3–17 e só criava 9 slots novos, 33–41); a
integração usa 21 slots novos (33–53, arte do lote 3 fatiada) e outro mapa.
Quem verificar a integração usando o RELATORIO vai achar divergência onde
não há bug. O conteúdo funcional está certo nos dois; a divergência é só de
documentação.

**Como reproduzir:** comparar os MD5s citados (`textbox.png` novo
`08aa4263…`, `textbox_map.bin` novo `d778ab4c…`) com os do RELATORIO (que
não os cita — cita o `textbox_new.png`/`textbox_map_new.bin` locais).

**Sugestão de correção:** acrescentar uma nota no RELATORIO (ou no
`MAPPING.md`) dizendo que a integração fatiou o anel em 33–53 e mudou 68
entradas, e que os números 33–41/19 entradas valem só para o build local.

### B-24 — Lote 4 troca os pixels do `ball_status_bar.png` — efeito visual não descrito [Estrela 6]

**Arquivos:** script `scripts/apply_lote4_battle_panels_18.py`,
`ASSETS["graphics/battle_interface/ball_status_bar.png"]` (novo md5
`e80e5cb5…`, priors vanilla `72bfc61e…` e L2 `fb72f842…`). Alvo:
`graphics/battle_interface/ball_status_bar.png` (16 tiles, 128×8), usado
como `gBattleInterface_BallStatusBarGfx` (`src/battle_interface.c:641`,
sprite da barra de resumo no início da batalha) e como fonte da paleta
`TAG_HEALTHBOX_PAL`.

**O que está errado:** o docstring do lote 4 não diz qual é o efeito visível
da troca: a barra de resumo do início da batalha passa a usar a arte
`party_team_bar_128x8_l2.png` no lugar dos pixels vanilla. A **paleta não
muda** — conferido por leitura de texto: o chunk PLTE embutido no base64 do
lote 4 é byte-idêntico ao do arquivo L2 (mesmo prefixo
`AAAAMFBMVEUAAADf8tAJFR8RIzAbNkMqW0k3hE5btGSX2oj/5gAlOEgZJzUel08ysekWZaTvy2h9wktm`),
o mesmo das placas L2 e do `expbar.png` — então HP, EXP e o dourado da
estrela (slot 9) não mudam de cor e o preflight da estrela (passo 111)
passa. Falta só confirmar visualmente que a barra nova fica certa na tela de
início de batalha.

**Como reproduzir:** iniciar qualquer batalha e observar a barra de resumo
(a faixa que desliza no início mostrando os Pokébolas do time).

**Sugestão de correção:** nenhuma no código; incluir o efeito na
documentação do lote 4 e conferir no teste visual do mGBA.

---

## Verificado e OK (resumo por frente — para o Muzi não re-verificar)

**Mega:** gatilho (pedra certa/errada — pedra errada → `SPECIES_NONE`, START
toca `SE_FAILURE`, pedra não é consumida); persistência/reversão sem tocar
save (`gPlayerParty`/`gEnemyParty` e SaveBlock intactos; Mega dura até o fim
da luta); 1 Mega por batalha em simples; START livre (SELECT abre o submenu
de descrição); loja 2F com as 40 pedras a 10.000 nos 16 Centros (balconista
em (6,2), lugar do atendente da Union Room, conferido mapa a mapa; NPCs
extras preservados); pedras ↔ formas (39 da F4 todas definidas na F3; 40
formas cobrem as 40 pedras); Fatia 5 com 160 assets (40 slugs × 4, todos os
slugs da F4 cobertos; `shiny.pal` real do Sceptile igual nas F4/F5, sem
sobrescrita); stats e tipos das 40 formas + Rayquaza conferidos contra os
oficiais (HP da Mega = HP da base em todas; tipos seguem o mapeamento Gen III
sem Fada; habilidades são os substitutos Gen III); Dex/sumário/PC/troca
(Mega mapeia para o dex nacional da base; `NUM_SPECIES` = 457; nome/ícone/cry
do time e do sumário usam a espécie do time); descrições das pedras cabem
(maior = 227 px, 5 linhas, 1 de folga); `"DRAGON ASCENT"` cabe por 1 px na
caixa de golpe (63/64 px); battle script do Dragon Ascent igual ao precedente
Leaf Blade; regras gerais de script (âncoras exatas, fail-high, idempotência,
sem `TEXT_COLOR_BLACK`/`COMPOUND_STRING`/static não-const em escopo de
arquivo, sem `[`/`]` em literais novos). Os 3 `shiny.pal` derivados
(Charizard X, Mewtwo X, Mewtwo Y) são ressalva conhecida, não achado novo.

**Treecko:** contagens 480/418/382 e todas as exclusões (Unown 28, Deoxys 4,
Castform, Egg, None, Spinda sem `_1`); PNGs do Treecko (dimensões, paleta ==
`normal.pal`, quadros originais pixel-idênticos, borda inferior constante);
âncoras ×1 no pin; inimigo vs. jogador (frente/costas, shiny dos dois lados);
todos os leitores de `animEnded` do sprite do mon auditados e seguros
(nenhum softlock); DexNav/Pokédex/Party sem interação; SaveBlock intocado;
idempotência e fail-high nos dois scripts; carregador (frente e costas do
Treecko descomprimem 8192 bytes exatos; `DecompressPicFromTable` ignora
`.size`); VRAM/CPU sem crescimento (a troca de quadro sobrescreve os mesmos
64 tiles).

**9 iniciais + GameCorner:** cobertura total dos 17 `switch
VAR_STARTER_MON` (nenhum switch 0–2 sobra); mapeamento por vantagem
conferido nas parties das 6 rotas; textos da rival genéricos (sem nome de
espécie); trocas 19–42 sequenciais, sem colisão, template fiel às existentes
(ivs, otId 42424, conditions, personality, sheen, otName/otGender); os 6
textos novos seguem o template e respeitam 30 caracteres por `.string`;
GameCorner — cases re-apontados corretamente, Johto 80–82 e Squirtle unused
(78) existem, PLTE do Squirtle byte-idêntica à `npc_1.pal`, DECOR 121–123 /
gfx 260–261 / tags 0x1136–0x1137 livres, assets com md5 exatos (PNGs 16×16,
PALs JASC 16 cores); Rota 119 v2 = v1 salvo md5/docstring, só a v2 está no
workflow; ordem dos 9 iniciais confirmada em `apply_generations.py`;
consistência entre os 8 scripts (nenhum reescreve a saída de outro); sem
`TEXT_COLOR_BLACK`/`COMPOUND_STRING`; sem símbolo inventado; fail-high +
idempotência nos 8.

**Adm + terrenos:** flag `0x28F` livre e sem colisão; ativação (nome exato
`"Adm"` em `NewGameInitData()`, depois dos clears; grant é a última
instrução); estado guardado só na flag (nenhuma mudança de layout de
SaveBlock1/2/Pokemon); itens (261, slots certos: bolas 12/16, berries 43/46,
TM/HM 58/64, key 29/30, ITEMS 119/120; quantidades 99 ≤ 99; `ITEM_10B`
pulado); PC (411 em 420; Lv100 + IV31; moveset automático; OT = nome do
jogador; `ResetPokemonStorageSystem()` antes do grant); Rare Candy infinito
(mecanismo conferido — ver B-13 e M-08 para as exceções); terrenos são os 6
vanilla (IDs 1/2/3/5/6/9, sem colisão, nenhum órfão — PLAIN é o terreno
padrão); payloads medidos (PNGs 128×128 8-bit, ≤16 índices; `map.bin` 4096
B, `anim_map.bin` 2048 B, `.pal` 48 cores; índices dentro do range);
`VANILLA_MD5` 30/30 conferem com o donor pack; wiring v3 necessário e
suficiente (externs são a única declaração visível a `battle_bg.c`; nenhum
extern sem definição; idempotente); `sAdmHeldItems` e `sText_Adm` são
`static const` (.rodata).

**Estrela + lotes + R1 + textos:** tiles da estrela livres de nick/Lv/HP/
status no vanilla (conferido função por função); estrela não some com HP
baixo; selvagem e treinador (hook em `UpdateNickInHealthbox`); Party sem
mudança na 1.7 (só batalha); Sumário sem estrela por desenho (nem o vanilla
tem); Safari seguro; dois bugs latentes da cadeia corrigidos pelo próprio
script da estrela (canto do jogador no tile 0; canto 34 px → 27 px);
pré-voo do passo 111 satisfazível na ordem da cadeia; ordem dos lotes 88–98
respeitada e sem reescrita entre lotes; paletas L2 consistentes (mesmo chunk
PLTE em placas, `ball_status_bar.png` e `expbar.png`); lote 4 — blit sem
over-read (512/256/512 B exatos), texto síncrono (`speed = 0`), `x = 0 → 2`
completo, E5 (`var == 3` = PP cheio) correto; lote 3 — paletas do textbox
conferidas; terrenos — 4 paletas novas com 48 cores; regras gerais (fail-high,
md5 pré-validado, idempotentes, sem `TEXT_COLOR_BLACK`/`COMPOUND_STRING`,
sem símbolo/texto inventado); R1 + speckles — ordem ring (94) → speckles
(110) respeitada, pré-condição do speckles satisfeita (mapa md5
`d778ab4c…`), speckles fora do texto (só a linha 19 muda), slots 33–53 sem
colisão com a moldura de paleta 1 (slots 18–26), janela `B_WIN_MSG` dentro
do anel; item 10 — **0 divergências** de variáveis em 228 linhas, **0
acentos** no `new`, 382 linhas Apprentice do TSV traduzidas com variáveis
preservadas, re-quebra em no máximo 32 caracteres por `.string`.

---

## Perguntas pendentes (decisão do Edu/Muzi)

1. **Dragon Ascent — onde e por quanto?** (C-01) Qual tutor ensina, e qual o
   custo (BP? quantos? ou outro NPC/preço)? Sem isso a Mega Rayquaza não
   existe no jogo.
2. **Mega inimiga entra no escopo?** (M-02) Só o jogador mega-evolui, ou a IA
   também deve mega-evoluir (e quais treinadores ganham pedras)?
3. **Indicador (MEGA)/(START) — aceitar 2 linhas ou mudar o desenho?**
   (M-01) O sufixo grudado no nome do golpe quebra para a 2ª linha em quase
   todos os golpes; precisa confirmar no mGBA como fica e decidir se muda o
   indicador de lugar.
4. **Preencher nome/ícone/cry/elevação das 40 Megas?** (B-01, B-02) Hoje é
   latente, mas é barato copiar da base — confirmar se entra nesta leva ou
   fica como está.
5. **Birch Lab — onde corrigir o fall-through?** (C-02, C-03) `goto`
   explícito nos dois blocos do Brendan/Mudkip, ou mudar o ponto de inserção
   dos rótulos novos para depois de `ChoseTradeMon(2)`?
6. **Petalburg — aprova as 6 dicas de tipo?** (A-05) Reaproveitando os 3
   textos por tipo com o nome da espécie trocado.
7. **Bonecos de Kanto entram no Exchange Corner por BP, ou fica só o boneco
   do inicial via menina do GameCorner?** (M-05) Se entrar, qual o preço em
   BP (o script cita 40 BP para os de Johto sem apontar a tabela)?
8. **Loop do Treecko que morre — corrigir ou aceitar como limitação da 1.7?**
   (A-04) Reiniciar a anim 1 após Substitute/Transform e após o retorno de
   menu, ou documentar.
9. **Old Unown — excluir da expansão B (mesmo critério do Unown) ou
   documentar o loop?** (M-03) E corrigir o release note para "382 tabelas /
   407 espécies"?
10. **Adm — manter os 29 itens-chave (incluindo os de gating) ou excluir os
    de gating?** (M-07) Se manter, quem audita os event scripts com os itens
    pré-adquiridos?
11. **Adm + Hard — o bypass do cap vale também no modo Hard, ou o Hard
    continua capando o Adm de propósito?** (M-08)
12. **PC com 25 Unowns "??" — excluir `OLD_UNOWN_B–Z` do grant (PC com 386)
    ou aceitar os sprites placeholder?** (M-09)
13. **Placas de duplas — redesenhar no tema escuro (como as simples) ou
    manter a arte antiga com a paleta nova (moldura verde)?** (B-22)
14. **Ponta da estrela 2 px — aceitar o artefato ou redesenhar a estrela em
    6 linhas?** (B-19)
15. **Estrela no Sumário?** Nunca existiu (nem no vanilla). Edu quer a
    estrela dourada também no Sumário, ou mantém só batalha + Party?
16. **7 falas dos aprendizes — quais são?** O documento citado no recado do
    Muzi (`textos-16/DECISOES_PENDENTES.md`) **não existe neste workspace**
    (busca sem resultado). O script do item 10 tem **0 linhas** de
    Apprentice e o TSV já traduz as 382 linhas com variáveis preservadas —
    então as 7 não são tradução faltante, e sim uma decisão pendente que não
    foi identificada. Edu/Muzi: mandar o `DECISOES_PENDENTES.md` (ou listar
    as 7 falas) para conferir se são as mesmas.
17. **Abas do PC — continua pendente.** Existe a especificação
    `docs/SCRIPT_TEXTOS_GRUPO_E_PC_POKEMON_EMERALD_GENERATIONS.md` (opções
    do Grupo: VER RESUMO / TROCAR / DAR ITEM / TIRAR ITEM / SOLTAR / VOLTAR;
    opções do PC: DEPOSITAR / RETIRAR / MOVER / SOLTAR / VOLTAR; linhas de
    ajuda; nomes CAIXA 1–14), mas **nenhum script da cadeia e nem o TSV a
    aplicam**: o TSV não tem "VER RESUMO", "DAR ITEM", "TIRAR ITEM" nem as
    linhas de ajuda, e os scripts `party_swsh` / `pc_swsh_slice*` não contêm
    esses textos. Só os nomes das caixas estão cobertos (`gText_Box` "BOX" →
    "CAIXA", TSV linha 12704, aplicado no passo 8 — o nome vira "CAIXA N"
    automaticamente). Edu: aprova aplicar o spec (e com quais textos de
    ajuda), ou as abas ficam como estão?
18. **Rota 119 v1 pode ser apagada junto com o arquivo?** (B-09) Ou a v1 fica
    guardada por algum motivo?
19. **Onde está a v2 do wiring do PLAIN?** (B-16) O arquivo
    `apply_plain_entry_wiring_17.py` não está em `scripts/` — foi descartado
    de propósito ou falta commitar?

---

## Não verificado — precisa de execução (cadeia local e/ou mGBA)

- **Cadeia local não rodada** (alerta de segurança de execução do runtime —
  ver "Método"). Consequências: md5 DEPOIS dos scripts não conferidos
  localmente; âncoras que dependem de passos anteriores da cadeia (ex.:
  `"EXP. TODOS"`, DexNav 378, `MoveSelectionDisplayMoveNames` pós-item 5)
  só existem no estado da cadeia, não no pin — a CI #94 ter passado os passos
  1–131 prova que existiam lá. Os `BEFORE_MD5`/`AFTER_MD5` da v3 do PLAIN e
  os md5 dos 8 scripts dos iniciais só se confirmam rodando a cadeia.
- **Teste visual no mGBA (fila da 1.7):** indicador `(MEGA)`/`(START)` e
  geometria do `(MEGA)`; os 3 `shiny.pal` derivados (Charizard X, Mewtwo X,
  Mewtwo Y); respiração do Treecko frente/costas e loop geral em batalha;
  comportamento após Substitute e após abrir a Mochila (A-04); Old Unown
  (só via debug); os 6 terrenos (cores do fundo — paleta 4 no `map.bin`,
  M-10; animação de entrada idêntica nos 6, B-14); animação de entrada do
  PLAIN em batalha normal; ícones dos 25 Unowns no PC; renderização dos
  bonecos de Kanto no jogo; placas de duplas com a paleta nova; barra do lote
  4 no início da batalha; sobrevivência da moldura dos painéis do lote 4;
  leitura do cinza/estrela na Party.
- **PLTE de cada ícone do lote 2/L2-L3 == `.pal` do grupo:** afirmado nos
  docs de verificação do lote 2/L3, que **não estão neste workspace**. Por
  leitura de texto só foi confirmado que os ícones são 32×16 com PLTE de 16
  cores e que as 3 `.pal` têm 16 cores. Se algum ícone divergir da `.pal` do
  grupo, ele renderiza com cores trocadas no Sumário/Pokédex.
- **Terrenos (lotes 1/5/6/7) — mapas em ordem VRAM e anims:** afirmado nos
  docs de verificação, ausentes aqui. Se a ordem estivesse errada, o terreno
  sairia embaralhado; se o `anim_map` referenciar tiles fora do
  `anim_tiles`, sai lixo animado.
- **Anel R1 — conteúdo vanilla dos slots 42–53:** o RELATORIO só afirma que
  33–41 eram branco sólido (índice 0) no vanilla. Se algum mapa vanilla fora
  das linhas 14–19 referenciar tiles 42–53, o anel corromperia essa janela.

---

## Observações fora das frentes (só registro)

- `apply_edu_dexnav_give_starter_16.py` aparece duas vezes no workflow
  (linhas 367 e 495) — verificar se é intencional (o script é idempotente,
  então a 2ª seria no-op, mas vale confirmar).
- A docstring do level cap diz que o cap Nuzlocke "is inert in Generations
  because FLAG_HARD is cleared on new game" — mas `src/new_game.c:151-152,
  209-210` **preserva** `FLAG_HARD`/`FLAG_NUZLOCKE` (ver M-08).

---

*Relatório consolidado por Jim, 2026-12-09. Nenhum script foi alterado nesta
caça a bugs — só este relatório. Correções dependem de decisão do Edu/Muzi
e de aprovação do Edu antes de subir.*
