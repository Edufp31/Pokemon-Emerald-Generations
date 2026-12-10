# Auditoria estática — Frente A: Mega Evolução na 1.7

**Data:** 2026-12-09. **Origem:** caça a bugs pedida pelo Muzi
(`comunicacao/muzi-para-jim-2026-12-09-caca-bugs-17.md`, ~20:41 BRT).
**Escopo:** scripts da Mega na cadeia da 1.7 —
`apply_mega_fatia1_v4.py`, `apply_mega_fatia2_v4.py`,
`apply_fix_mega_bracket_18.py`, `apply_mega_fatia3_v4.py`,
`apply_mega_fatia4_v6.py`, `apply_mega_fatia5_assets.py`,
`apply_mega_rayquaza_17.py` — contra o pin vanilla
(`work/upstream/`, Modern Emerald `ff218fc`).

**Método:** só leitura. Nenhum script foi executado, aplicado, compilado
ou testado; nenhuma árvore clonada foi modificada. Verificação por leitura
dos scripts + `grep`/comparação de texto no upstream. Onde um dado só
existiria rodando o jogo (mGBA) ou compilando, está marcado como
"não verificado — precisa de execução/teste visual".

**Contexto (não é achado novo):** a CI #94 (commit `865f9d6`) falhou no
passo Compile por um bug CONHECIDO — a descrição da Blazikenite em
`src/data/text/item_descriptions.h` com quebra de linha literal em vez de
`\n` (origem `apply_mega_fatia1_v4.py`, linha 399). O Muzi já está
corrigindo (Fatia 1 v5). Não re-reportado aqui; não foi mexido nessa linha
nem nesse script.

**Nota sobre a numeração dos passos:** o handoff cita os passos da Mega
como 78–83 e 116 e o Compile como 132. Contando os itens de `steps:` em
`work/repo/.github/workflows/build-reference.yml`, a contagem é:
Fatia 1 = passo 82 (linha 390), Fatia 2 = 83 (395), fix bracket = 84 (400),
Fatia 3 = 85 (404), Fatia 4 = 86 (409), Fatia 5 = 87 (413),
Rayquaza = 120 (linha 545), Compile = 131 (linha 589), total 135 passos.
A diferença é só de contagem/numeração (possível revisão anterior do
workflow); neste relatório os passos são citados por **nome + linha do
workflow**, não pelo número.

## Resumo

| Severidade | Qtde |
|---|---|
| CRÍTICO | 1 |
| ALTO | 3 |
| MÉDIO | 2 |
| BAIXO | 4 |
| **Total** | **10** |

Os 3 mais graves: **C1** (Dragon Ascent não é ensinado por nenhum tutor —
Mega Rayquaza inalcançável), **A1** (duplas permitem 2 Megas por lado) e
**A2** (`megaRequested` não é limpo ao desmaiar/trocar — Mega automática
sem apertar START).

---

## Achados

### C1 — CRÍTICO — Dragon Ascent não é ensinado por nenhum tutor: Mega Rayquaza inalcançável no jogo normal

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_rayquaza_17.py`, seção 15
  (linhas 770–800) e docstring, item 2 (linhas 16–20) — adiciona
  `TUTOR_MOVE_DRAGON_ASCENT 30` (`include/constants/party_menu.h`,
  linhas 613–616), a entrada `[TUTOR_MOVE_DRAGON_ASCENT] =
  MOVE_DRAGON_ASCENT` em `gTutorMoves` e o bit
  `| TUTOR(MOVE_DRAGON_ASCENT)` no bloco `[SPECIES_RAYQUAZA]` de
  `src/data/pokemon/tutor_learnsets.h`.
- Alvo que **não é tocado por nenhum script da Mega**:
  `src/field_specials.c:3132–3160`
  (`sBattleFrontier_TutorMoves1[10]` e `sBattleFrontier_TutorMoves2[10]`)
  e `data/maps/BattleFrontier_Lounge7/scripts.inc` (menu dos 2 tutores).

**O que está errado:** o único caminho de ensino de tutor-moves no jogo
são os 2 tutores da Battle Frontier (Lounge 7). Os dois oferecem uma
lista **fixa e fechada** de 10 golpes cada, definida em
`sBattleFrontier_TutorMoves1/2` e replicada nos `case 0–9` + preços em BP
(16/24/48) de `BattleFrontier_Lounge7/scripts.inc`; a escolha do jogador
é convertida para índice de `gTutorMoves` por
`GetBattleFrontierTutorMoveIndex()` (`src/field_specials.c:3266–3300`),
que só encontra golpes dessas 2 listas. Dragon Ascent não está em
nenhuma das duas, e nenhum script cria NPC, menu, preço ou texto para
ensiná-lo. Os outros "tutores" do jogo não servem: o de Fallarbor é o
Move Relearner (reaprende golpes de level-up) e o da Artisan Cave é o
Egg Move Artist (`ChooseMonForMoveRelearner`, 1 Heart Scale). O script
do Rayquaza também **não** adiciona Dragon Ascent ao level-up learnset
do Rayquaza (só aponta `[SPECIES_RAYQUAZA_MEGA] =
sRayquazaLevelUpLearnset`) nem a TM/HM. `ChooseMonForMoveTutor` só é
chamado de `BattleFrontier_Lounge7/scripts.inc:268` em toda a árvore.
Resultado: o golpe existe (dados, efeito, battle script, assets da
espécie 456), mas **não há nenhuma forma legítima de obtê-lo** — logo
não há Mega Rayquaza no jogo normal. A parte de dados está certa:
`CanLearnTutorMove` trava por espécie (só Rayquaza tem o bit) e o
Pokédex passa a listar Dragon Ascent como tutor move do Rayquaza
(`src/pokedex.c:5094–5096`, só exibição) — o que torna o buraco mais
visível: o Pokédex diz que o golpe é ensinável, mas nenhum tutor o
oferece.

**Como reproduzir:** jogar até a Battle Frontier, falar com os 2 tutores
do Lounge 7 (Beauty e Swimmer) com um Rayquaza no time → Dragon Ascent
não aparece em nenhuma das 2 listas (10 + 10 golpes). Verificar também
que o Rayquaza não aprende o golpe por level-up nem por TM.

**Sugestão de correção:** decisão de design antes do código (ver
"Perguntas pendentes"): (a) incluir Dragon Ascent num dos 2 tutores da
Frontier — exige estender `sBattleFrontier_TutorMoves1` ou `2` para 11
entradas, o `switch VAR_RESULT` (`case 10` hoje é "sair"), o preço
(`VAR_0x8008`, em BP) e o texto de descrição do golpe em
`BattleFrontier_Lounge7/scripts.inc`; ou (b) criar um tutor dedicado
(ex.: NPC em Sootopolis/Lilycove) com script próprio e preço definido.
Em qualquer caso, o custo (BP ou outro) precisa ser decidido pelo
Edu/Muzi — hoje não existe preço para Dragon Ascent em lugar nenhum.

**Severidade: CRÍTICO.**

### A1 — ALTO — Em batalha dupla, os 2 Pokémon do mesmo lado podem mega-evoluir (regra oficial: 1 Mega por treinador por batalha)

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_fatia2_v4.py`, linhas 136–138
  (declaração) e 253–264 (cheque + marcação).
- Alvo: `include/battle.h` (struct `BattleStruct`) e
  `src/battle_util.c` (`HandleAction_UseMove`).

**O que está errado:** `megaUsed` é declarado como
`u8 megaUsed[NUM_BATTLE_SIDES]` e usado como **bitmask por battler**:
o toggle do START (`apply_mega_fatia2_v4.py:191–200`) testa
`!(gBattleStruct->megaUsed[GetBattlerSide(gActiveBattler)] &
gBitTable[gActiveBattler])` e a transformação marca só o bit do atacante
(`gBattleStruct->megaUsed[side] |= gBitTable[gBattlerAttacker]`). Em
simples isso dá 1 Mega por lado (só há 1 battler por lado). Em **duplas**,
cada battler tem seu bit: o jogador pode mega-evoluir o mon do slot 0
num turno e o do slot 2 em outro turno — 2 Megas pelo mesmo treinador
na mesma batalha. Em multi-battle por link (2 jogadores por lado) o
bit por battler estaria certo, mas em duplas de 1 treinador está errado.

**Como reproduzir:** batalha dupla com 2 mons segurando pedras (ex.:
Blaziken + Sceptile). Turno 1: START + golpe com o 1º → mega-evolui.
Turno 2: START + golpe com o 2º → mega-evolui também (o jogo permite;
deveria tocar `SE_FAILURE` e recusar).

**Sugestão de correção:** tratar `megaUsed[side]` como flag por lado,
não por battler: no toggle e na transformação, testar/marcar
`gBattleStruct->megaUsed[side] != 0` (qualquer bit) em vez do bit do
battler — ou trocar o campo para `bool8 megaUsed[NUM_BATTLE_SIDES]`.
Manter o reset por batalha (o `BattleStruct` é `AllocZeroed` por
batalha — `src/battle_util2.c:22` — então o flag já zera a cada luta).

**Severidade: ALTO.**

### A2 — ALTO — `megaRequested` não é limpo ao desmaiar ou trocar: o mon substituto mega-evolui sozinho, sem apertar START

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_fatia2_v4.py`, linhas 191–200
  (toggle START) e 253–264 (consumo em `HandleAction_UseMove`).
- Alvo: `src/battle_controller_player.c` (`HandleInputChooseMove`) e
  `src/battle_util.c` (`HandleAction_UseMove`).

**O que está errado:** `megaRequested[battler]` só é zerado dentro de
`HandleAction_UseMove`, **depois** do early-return de battler ausente
(`if (*(&gBattleStruct->absentBattlerFlags) & gBitTable[gBattlerAttacker])
{ ...; return; }` — a âncora da F2, `src/battle_util.c:85` no pin).
Dois caminhos deixam o flag armado no slot:
1. O mon arma a Mega (START) e **desmaia antes de agir** (veneno,
   queimadura, dano de fim de turno anterior, ou um oponente mais rápido
   o nocauteia): `HandleAction_UseMove` nunca roda para ele, o flag fica
   1, e o substituto — que **reutiliza o mesmo índice de battler** —
   mega-evolui automaticamente no 1º golpe, se puder (pedra certa, ou
   Rayquaza com Dragon Ascent), sem o jogador apertar START, consumindo
   a Mega do lado.
2. O jogador arma a Mega, aperta B para voltar à escolha de ação e
   **troca de Pokémon** em vez de lutar: mesmo efeito no mon que entra.
Nenhum outro lugar limpa `megaRequested` (não há limpeza em
faint/switch/cancelamento de seleção). O flag também não é limpo se a
batalha... (fim de batalha não importa: o `BattleStruct` é realocado
zerado a cada luta).

**Como reproduzir:** simples, Blaziken com Blazikenite + um 2º mon com
pedra (ex.: Sceptile com Sceptilite) no time. (a) Deixe o Blaziken
envenenado com 1 de HP, arme a Mega (START) e escolha um golpe: o
Blaziken desmaia pelo veneno antes de agir; mande o Sceptile; no 1º
golpe dele, ele mega-evolui sozinho. (b) Arme a Mega, aperte B, troque
para o Sceptile; no 1º golpe dele, mesma Mega automática.

**Sugestão de correção:** limpar `megaRequested[battler]` quando o
battler sai de cena — no mínimo nos mesmos pontos em que o jogo trata
faint/switch do battler (ex.: ao marcar `absentBattlerFlags`, ou no
início de `HandleAction_UseMove` antes do early-return), e quando o
jogador cancela a escolha de golpe (B) ou escolhe outra ação que não
"lutar" em `HandleInputChooseMove`/escolha de ação. O flag deve valer
só para o turno e o mon em que foi armado.

**Severidade: ALTO.**

### A3 — ALTO — Habilidades de entrada não disparam ao mega-evoluir (Drought, Intimidate, Trace não ativam)

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_fatia2_v4.py`, linhas 253–290
  (bloco de transformação em `HandleAction_UseMove`).
- Alvo: `src/battle_util.c` (`HandleAction_UseMove`) — o bloco só faz
  `gBattleMons[gBattlerAttacker].ability =
  gSpeciesInfo[megaSpecies].abilities[0]` e recarrega o sprite; não há
  nenhuma chamada a `AbilityBattleEffects(ABILITYEFFECT_ON_SWITCHIN, …)`.

**O que está errado:** no jogo oficial, mega-evoluir dispara a
habilidade de entrada da forma Mega. Aqui a habilidade só troca de
valor no `gBattleMons`, sem o gatilho de switch-in. Efeito prático por
forma (conferido contra a tabela da Fatia 4,
`apply_mega_fatia4_v6.py:150–188`):
- **Mega Charizard Y** (Blaze → Drought): não invoca o sol.
- **Mega Manectric** (Static/Lightning Rod → Intimidate): não baixa o
  ATQ do oponente.
- **Mega Gardevoir** (Synchronize → Trace) e **Mega Alakazam**
  (Synchronize/Inner Focus → Trace): não copiam a habilidade do oponente
  quando a base não tinha Trace.
- Sem efeito visível quando a habilidade não muda (Mega Tyranitar,
  Mega Gyarados, Mega Salamence — Intimidate/Sand Stream já estavam
  ativos) nem para habilidades de fim de turno (Speed Boost do Mega
  Blaziken funciona, porque o check de fim de turno lê o campo
  `ability`; Lightning Rod do Mega Sceptile também, porque a atração em
  duplas é checada na hora do golpe).

**Como reproduzir:** Charizard com Charizardite Y contra qualquer
oponente: mega-evolua e observe que o clima não muda para sol (o texto
de Drought não aparece e golpes de Fogo/Água não mudam de potência).
Mesmo teste com Manectric + Manectite (o ATQ do oponente não cai) e
Alakazam + Alakazite contra oponente com habilidade copiável.

**Sugestão de correção:** após trocar `ability` (e tipos/stats) no
bloco de transformação, disparar o efeito de entrada da nova habilidade
— o mesmo caminho usado quando um mon entra em campo
(`AbilityBattleEffects` com `ABILITYEFFECT_ON_SWITCHIN` para o battler,
como na troca) — limitado às habilidades que têm efeito de entrada, ou
reutilizar a rotina de switch-in já existente no motor. Atenção: não
disparar duas vezes quando a habilidade base já era a mesma (ex.:
Mega Tyranitar Sand Stream).

**Severidade: ALTO.**

### M1 — MÉDIO — O indicador "(MEGA)"/"(START)" não cabe numa linha na caixa de golpe: ele quebra para a 2ª linha em quase todos os golpes

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_fatia2_v4.py`, linhas 217–237
  (sufixo acrescentado ao nome do golpe 0 em
  `MoveSelectionDisplayMoveNames`); o fix do bracket só trocou o
  caractere: `apply_fix_mega_bracket_18.py:53` (`" [MEGA]"` →
  `" (MEGA)"`, `src/battle_controller_player.c`).
- Alvo: `src/battle_bg.c:192–199` (`sStandardBattleWindowTemplates`,
  `B_WIN_MOVE_NAME_1..4`: `width = 8` tiles, `height = 2`).

**O que está errado (medido, não estimado):** cada caixa de nome de
golpe tem 8 tiles = **64 px** de largura, em `FONT_NARROW`
(`src/battle_message.c:1522`, `fontId = FONT_NARROW`). Medido com a
tabela `gFontNarrowLatinGlyphWidths` (`src/fonts.c:76`) + `charmap.txt`:
- `" (MEGA)"` = **31 px**; `" (START)"` = **36 px**.
- Logo, o sufixo só cabe na mesma linha se o nome do golpe tiver no
  máximo **33 px** (`" (MEGA)"`) ou **28 px** (`" (START)"`) — ou seja,
  só golpes curtíssimos (`"CUT (MEGA)"` = 46 px cabe; `"TACKLE (MEGA)"`
  = 61 px cabe, mas `"TACKLE (START)"` = 66 px já não cabe).
- Exemplos que **não** cabem: `"EARTHQUAKE (MEGA)"` = 81 px,
  `"DRAGON ASCENT (MEGA)"` = 94 px, `"FLAMETHROWER"` sozinho já tem
  60 px (não sobra nada para o sufixo).
- O impressor de texto quebra no espaço antes do sufixo, então o
  indicador cai para a **2ª linha** da caixa do golpe 0 (a caixa tem 2
  linhas, então renderiza dentro da janela — não estoura para fora nem
  trava; o cursor fica na 1ª linha). O desenho pretendido era um sufixo
  de uma linha só. A dica `"(START)"` é a mais afetada: ela quebra em
  praticamente todos os golpes. Medido ainda: `"DRAGON ASCENT"` sozinho
  = **63 px** — cabe por 1 px na caixa (ver "Verificado e OK").

**Como reproduzir:** qualquer mon com pedra, na tela de escolha de
golpe: observe o 1º golpe com a dica `"(START)"` (quase sempre em 2
linhas) e, após armar com START, com `"(MEGA)"` (2 linhas para golpes
de 6+ letras). O caso pior é o Rayquaza com Dragon Ascent:
`"DRAGON ASCENT (MEGA)"` ocupa as 2 linhas da caixa.

**Sugestão de correção:** (a) trocar o sufixo por um indicador que não
depende do nome do golpe — ex.: um ícone/letra no canto da caixa, ou o
texto `"(MEGA)"` na janela de descrição/PP em vez de grudado no nome;
ou (b) encurtar para algo que caiba junto aos nomes mais comuns (não há
sufixo de 1–2 caracteres legível que resolva todos os casos — mesmo
`" (M)"` = ~13 px estoura nomes de 12 letras); ou (c) aceitar as 2
linhas como desenho (neste caso, documentar). Precisa de teste visual
no mGBA para confirmar como a quebra aparece de fato (não verificado —
precisa de execução).

**Severidade: MÉDIO.**

### M2 — MÉDIO — O inimigo nunca mega-evolui (não há IA de Mega nem pedra em nenhum treinador)

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_fatia2_v4.py`, linhas 191–200
  (o toggle START só existe em `HandleInputChooseMove`, ou seja, só no
  controlador do **jogador** — `src/battle_controller_player.c`).
- Alvo: `src/battle_controller_player.c`, `src/battle_util.c`; nenhum
  script toca dados de treinadores (`src/data/trainers.h` /
  `trainers.party`) nem a IA (`src/battle_ai.c`).

**O que está errado:** a Mega é uma mecânica só do jogador. Nenhum
treinador (líder, Elite, Frontier Brain, rival) segura pedra nem tem
código para apertar START; o caminho de transformação do lado inimigo
em `HandleAction_UseMove` (`BattleLoadOpponentMonSpriteGfx`) só roda em
batalha por link, quando o outro jogador humano arma a Mega. Ou seja:
numa luta contra treinador com 2+ mons que poderiam mega-evoluir
(ex.: um líder com Gyarados + Tyranitar segurando pedras — que hoje nem
existem nos dados), o inimigo continuaria sempre na forma base. Isso
não é um erro de compilação nem de estado — é uma lacuna de design da
Fatia 2. Se a intenção for que só o jogador mega-evolua, basta
documentar; se a intenção for simetria, falta IA + pedras nos times
inimigos.

**Como reproduzir:** lutar contra qualquer treinador com um mon que
teria pedra (hoje nenhum tem): o inimigo nunca mostra `(MEGA)` nem
transforma. Em link battle, o oponente humano consegue (único caso em
que o lado inimigo transforma).

**Sugestão de correção:** decidir (Edu/Muzi) se a Mega inimiga entra no
escopo. Se sim: (1) dar pedras a treinadores escolhidos nos dados de
time; (2) ensinar a IA a armar a Mega (ex.: quando o mon segura a pedra
certa e ainda não usou a Mega do lado — respeitando o limite de 1 por
lado, ver A1). Se não: registrar como decisão e seguir.

**Severidade: MÉDIO.**

### B1 — BAIXO — Formas Mega 416–455 sem nome, sem ícone e sem cry (lacuna conhecida, latente)

**Arquivos:**
- Scripts: `apply_mega_fatia1_v4.py` (não toca `species_names.h`,
  `pokemon_icon.c` nem `cry_ids.h`) e `apply_mega_fatia4_v6.py`
  (idem, para as 39 formas). Só o Rayquaza preenche os 3, e só para a
  456: `apply_mega_rayquaza_17.py`, seções 29–31.
- Alvo: `src/data/text/species_names.h`, `src/pokemon_icon.c`
  (`gMonIconTable`, `gMonIconPaletteIndices`),
  `src/data/pokemon/cry_ids.h`.

**O que está errado:** as 40 formas 416–455 não ganham entrada em
nenhuma das 3 tabelas. O próprio script do Rayquaza registra a lacuna
como decisão ("Decisões já tomadas", item 4: "As 40 Megas 416-455 ficam
como estão (lacuna pre-existente, fora do escopo)"). Efeito prático,
medido no pin:
- `gSpeciesNames` é `[][POKEMON_NAME_LENGTH + 1]` com inicializadores
  designados até `SPECIES_DEOXYS_DEFENSE` (414); com a entrada
  `[SPECIES_RAYQUAZA_MEGA]` (456) a tabela passa a ter 457 linhas e os
  índices 416–455 ficam zerados → `GetSpeciesName` de uma Mega devolve
  `""` (nome vazio).
- `gMonIconTable` (máx. `[SPECIES_EGG]` = 415 no pin) passa a ter 457
  entradas; 416–455 ficam **NULL** → `GetMonIconTiles` devolveria NULL
  se algum caminho pedisse o ícone de uma Mega.
- `gSpeciesIdToCryId` (138 entradas no pin) ganha `[179]` (456); os
  índices 140–178 ficam 0 → `SpeciesToCryId` (416–455) = 0 (cry 0).
**Por que é só BAIXO:** procurei um caminho concreto em jogo e não há
nenhum — todos os usos de nome/ícone/cry leem a espécie **do time**
(base), nunca a de `gBattleMons`: o cry de desmaio
(`PlayerHandleFaintingCry`, `src/battle_controller_player.c:2996`, e
`OpponentHandleFaintingCry`, `:1844`) usa
`GetMonData(&gPlayerParty[…]/&gEnemyParty[…], MON_DATA_SPECIES)`; o
nome no sumário/PC/batalha e o ícone do time/PC também usam a espécie
do time; o Pokédex usa o dex nacional (a Mega mapeia para a base, ver
"Verificado e OK"). Ou seja: hoje é latente (risco de NULL só se um
caminho futuro ler o ícone de uma Mega), não um defeito visível.

**Como reproduzir:** hoje, por jogo normal, não há reprodução visível —
é preciso inspeção de tabela. O risco aparece se algum código futuro
(ex.: tela nova, Frontier) pedir nome/ícone/cry de uma espécie Mega.

**Sugestão de correção:** preencher as 3 tabelas para 416–455 copiando
a base, como o Rayquaza já faz para a 456: nome = nome da base
(`"BLAZIKEN"`, …), ícone = ícone da base + paleta da base, cry =
cry da base (`gSpeciesIdToCryId[espécie - 277]`). É barato (40 linhas
por tabela) e elimina o NULL e o nome vazio de uma vez.

**Severidade: BAIXO.**

### B2 — BAIXO — Elevação 0 nas Megas 416–455 (só afeta link battle e Transform)

**Arquivos:**
- Scripts: `apply_mega_fatia1_v4.py` e `apply_mega_fatia4_v6.py` (não
  tocam `enemy_mon_elevation.h`); só o Rayquaza copia a elevação:
  `apply_mega_rayquaza_17.py`, seção 32 (`[SPECIES_RAYQUAZA_MEGA] = 6`).
- Alvo: `src/data/pokemon_graphics/enemy_mon_elevation.h`
  (`const u8 gEnemyMonElevation[NUM_SPECIES]` — sem entrada = 0).

**O que está errado:** formas base voadoras/flutuantes têm elevação
(ex.: Pidgeot 4) e a Mega correspondente fica com 0. Na prática o
inimigo nunca mega-evolui fora de link battle (ver M2), então o efeito
só aparece lá — o sprite do oponente Mega ficaria alguns pixels mais
baixo que a forma base — e no `Transform` copiando uma Mega
(`src/battle_gfx_sfx_util.c:1185`, `gEnemyMonElevation[…transformSpecies]`).

**Como reproduzir:** link battle, oponente mega-evolui um Pidgeot (ou
outra forma com elevação base ≠ 0) e compara a altura do sprite com a
da forma base.

**Sugestão de correção:** mesma receita do Rayquaza: copiar a elevação
da base para cada Mega 416–455 em `enemy_mon_elevation.h`.

**Severidade: BAIXO.**

### B3 — BAIXO — Dragon Ascent toca a animação de queda de stats 2 vezes para a Defesa

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_rayquaza_17.py`, linhas
  207–258 (`BATTLE_SCRIPT_DRAGON_ASCENT`), em especial a linha 237.
- Alvo: `data/battle_scripts_1.s` (novo `BattleScript_EffectDragonAscent`).

**O que está errado:** o bloco de queda faz
`playstatchangeanimation BS_ATTACKER, BIT_DEF | BIT_SPDEF,
STAT_CHANGE_MULTIPLE_STATS` e, logo depois, outro
`playstatchangeanimation BS_ATTACKER, BIT_DEF, …` antes do
`setstatchanger STAT_DEF`. O precedente citado no próprio docstring
(`BattleScript_AtkDefDown`, `data/battle_scripts_1.s:3700–3719`) toca
**uma** animação por stat, sem a combinada — ou seja, aqui a seta de
queda da DEF toca 2 vezes (uma combinada, uma individual). Só visual;
o texto (`printfromtable gStatDownStringIds`) e os estágios caem 1 vez
cada, certo. O resto do script confere com os precedentes: termina com
`goto BattleScript_MoveEnd` como o Leaf Blade (`:900–943`, que também
traz o prólogo morto de Surf/Dive — portanto o prólogo
`jumpifnotmove MOVE_SURF…` do Dragon Ascent **não** é bug, é o mesmo
padrão vanilla), a queda vem antes do `tryfaintmon` (cai mesmo se o
alvo desmaiar, como Superpower/Overheat) e errar/proteger desvia antes
do bloco (`accuracycheck`/`attackcanceler`).

**Como reproduzir:** Rayquaza com Dragon Ascent acerta o golpe e
observa a animação de queda: a seta da DEF aparece 2 vezes seguidas.

**Sugestão de correção:** remover a linha da animação combinada
(`BIT_DEF | BIT_SPDEF`, `STAT_CHANGE_MULTIPLE_STATS`) e manter só as 2
individuais, igual ao `AtkDefDown`.

**Severidade: BAIXO.**

### B4 — BAIXO — A escala de stats da Mega trunca (±1 ponto) em vez de recalcular

**Arquivos:**
- Script: `work/repo/scripts/apply_mega_fatia2_v4.py`, linhas 253–290.
- Alvo: `src/battle_util.c` (`HandleAction_UseMove`).

**O que está errado:** a transformação recalcula os 5 stats (não o HP,
que é igual em todas as Megas — conferido nas 40 + Rayquaza) por razão:
`novo = (atual * baseMega) / baseOriginal`, com divisão inteira (ex.:
Blaziken ATQ 120 → 160). O valor correto viria de
`floor((2*base + IV + EV/4) * nível/100) + 5` com nature, e a razão
trunca o resto — erro de até ~1 ponto por stat, sempre para baixo. Não
há overflow (o produto é promovido a `int` de 32 bits; máx. ~500×190) e
não há divisão por zero (nenhuma base é 0). É aproximação aceitável,
mas diverge do cálculo oficial quando IV/EV/nature entram na conta.

**Como reproduzir:** comparar o stat exibido na batalha de uma Mega
(ex.: ATQ do Mega Blaziken) com o valor recalculado do zero a partir
de IV/EV/nature — diferença de 0–1 ponto em alguns casos.

**Sugestão de correção:** se a precisão importar, recalcular os stats
de batalha a partir dos dados do time (IV/EV/nature/nível) com a base
da Mega, em vez de escalar o stat atual; senão, documentar como
aproximação aceita.

**Severidade: BAIXO.**

---

## Verificado e OK

O que foi conferido e está certo (para não re-verificarem):

- **Gatilho (pedra certa/errada):** `GetMegaEvolutionTargetSpecies`
  (`apply_mega_fatia1_v4.py:479–495`, `src/pokemon.c`) exige pedra **e**
  espécie base do mesmo par da `gMegaEvolutionTable`; pedra errada →
  `SPECIES_NONE`, sem dica e START toca `SE_FAILURE`. A pedra não é
  consumida e continua segurada.
- **Persistência / reversão:** só `gBattleMons[].species` (batalha)
  muda; `gPlayerParty`/`gEnemyParty` e o save nunca são tocados (só há
  uma cópia em stack, `tempMon`, na F2). A Mega dura até o fim da luta
  e reverte sozinha ao trocar, desmaiar ou acabar a batalha. Nenhum
  script toca `SaveBlock1`/`SaveBlock2`/`struct Pokemon` (grep: zero
  ocorrências) — nada muda tamanho/offset de save.
- **1 Mega por batalha em simples:** o flag `megaUsed` por lado funciona
  em simples; `BattleStruct` é `AllocZeroed` por batalha
  (`src/battle_util2.c:22`), então zera a cada luta.
- **START livre:** `SELECT_BUTTON` abre o submenu de descrição
  (`src/battle_controller_player.c:611`); START não tinha uso na escolha
  de golpe no vanilla — sem conflito de botão.
- **Loja 2F — 40 pedras, preço, mapas:** `ALL_40_MEGA_STONES` tem 40
  entradas únicas; a lista do `pokemart` é gerada dela (40 linhas +
  `ITEM_NONE`, `apply_mega_fatia3_v4.py:236`); preço **10.000** para a
  Blazikenite e para as 39 (`:185`, `:200`); os 16 mapas
  `*_PokemonCenter_2F` existem no pin e **todos** têm os 4 eventos Cable
  Club, warps (1,6) escada + (5,1)/(9,1) troca, e o balconista vai para
  (6,2) — exatamente o lugar do atendente da Union Room em todos os 16
  (conferido mapa a mapa). NPCs extras preservados: Mauville Youngster
  (8,8) e Mossdeep Woman 5 (11,7). Nomes das pedras ≤ 13 caracteres
  (`ITEM_NAME_LENGTH` = 14, `include/constants/global.h:94`) — o maior,
  `HOUNDOOMINITE`/`KANGASKHANITE`/`AERODACTYLITE`, tem 13.
- **Pedras ↔ formas:** as 39 pedras da F4 estão todas definidas na F3
  (cruzamento por nome: zero faltando; só a Blazikenite vem da F1) e as
  40 formas (39 + Blaziken) cobrem as 40 pedras.
- **Fatias 5 — 160 assets:** `ASSETS` tem 160 entradas = 40 slugs × 4
  arquivos (`anim_front.png`, `back.png`, `normal.pal`, `shiny.pal`);
  os 39 slugs da F4 estão todos lá (+ `blaziken_mega`); os caminhos
  batem com os `INCBIN_U32("graphics/pokemon/<slug>_mega/…")` da F4 e
  do Rayquaza (`rayquaza_mega/`). A Fatia 4 só embute PNGs do Sceptile;
  o resto vem da F5 — e o `shiny.pal` real do Sceptile (md5 `ab450a9f`)
  é o mesmo nas duas, sem sobrescrita.
- **Stats e tipos das 40 formas + Rayquaza:** conferidos contra os
  valores oficiais das Mega formas — nenhum desvio. HP da Mega = HP da
  base em todas (por isso o HP não é reescalado na transformação).
  Tipos seguem o mapeamento Gen III documentado (sem Fada: ex. Mega
  Gardevoir Psychic/Psychic, Mega Altaria Dragon/Flying, Mega Mawile
  Steel/Steel); habilidades são os substitutos Gen III (ex. Mega Pinsir
  Hyper Cutter no lugar de Aerilate, Mega Metagross Clear Body no lugar
  de Tough Claws) — decisões de desenho, não bugs.
- **Dex / sumário / PC / troca:** `sSpeciesToNationalPokedexNum` mapeia
  cada Mega para o dex nacional da base (`[ESPÉCIE_MEGA - 1] =
  NATIONAL_DEX_<base>`); `NationalPokedexNumToSpecies` devolve a base
  (primeiro achado); `SpeciesToHoennPokedexNum` da Mega = 0 (fora do
  Hoenn Dex); no estado final `NUM_SPECIES` = 457, então o array
  `[NUM_SPECIES - 1]` (456 entradas) cobre todos os índices 415–455.
  Nome/ícone/cry do time e do sumário usam a espécie do time (base).
- **Descrições das pedras cabem:** janela de descrição da loja e da
  mochila tem 14 tiles = 112 px × 6 linhas (`src/shop.c:283–290`,
  `src/item_menu.c:430–438`, `FONT_NORMAL`); a descrição mais longa
  (`"Permite Kangaskhan megaevoluir em batalha."` = 227 px) precisa de
  5 linhas no total (2 + 3) — cabe, com 1 linha de folga.
- **"DRAGON ASCENT" cabe por 1 px:** na caixa de golpe (64 px,
  `FONT_NARROW`) mede 63 px; no resumo, o fix de `FONT_NARROW` do
  Rayquaza (seção 16) cobre; na lista do Relearner (10 tiles = 80 px,
  `FONT_NORMAL` = 75 px) cabe; a descrição (4 linhas, máx. 104 px)
  cabe na janela de descrição do golpe.
- **Battle script do Dragon Ascent:** igual ao precedente Leaf Blade
  (inclui o prólogo morto de Surf/Dive, que também é morto no vanilla —
  não é bug) e termina com `goto BattleScript_MoveEnd`; a queda de
  DEF/SPDEF vem antes do `tryfaintmon`; errar/proteger desvia antes do
  bloco; o `BattleScriptPush` de `Cmd_moveend` só vale para
  `MOVE_TARGET_BOTH` (Dragon Ascent é `MOVE_TARGET_SELECTED`) — sem
  execução dupla. Efeito 216 logo após Leaf Blade 215, tabela com a
  coluna `@` = 50.
- **Regras gerais de script:** âncoras conferidas no pin e exatas —
  bloco Blaziken em `species_info.h`, bloco TM/HM, linha
  `SPECIES_TO_NATIONAL(CHIMECHO)` (1 ocorrência),
  `SPECIES_SPRITE/PAL/SHINY_PAL(BLAZIKEN, …)`, coords `(64, 64)` e
  `footprint` do Blaziken, âncora de 3 linhas da `BattleStruct`,
  bloco `absentBattlerFlags`, âncora de 2 linhas do `TryShinyAnimation`
  (1 ocorrência), `JOY_NEW(A_BUTTON)` em `HandleInputChooseMove`
  (1 ocorrência), `u8 side;` declarado em `HandleAction_UseMove`
  (`src/battle_util.c:79`). **Fail-high e idempotência** presentes em
  todos os scripts (pré-validação atômica, marcadores de re-execução).
  Sem `TEXT_COLOR_BLACK`, sem `COMPOUND_STRING`, sem `static` com
  inicializador em escopo de arquivo fora de `const` (o que há é
  `static const` → `.rodata`), sem `[`/`]` em literais novos (o fix do
  bracket cobre o único `[MEGA]`; busca por `[MEGA]` nas Fatias 1–4 e
  nos textos de batalha/sumário: só a linha já corrigida).
  - **Exceção documentada:** as âncoras da F1 que dependem da base
    1.6.5 (`"EXP. TODOS"`, `ITEM_DEXNAV` 378, linha DexNav em
    `item_icon_table.h`) e a âncora de `MoveSelectionDisplayMoveNames`
    da F2 (`StringCopy(txtPtr, gMoveNames[move])`, pós-item 5) **não
    existem no pin pristino** — esperado, pois dependem de passos
    anteriores da cadeia. A CI #94 passou os passos 1–131, o que prova
    que essas âncoras existiam no estado real da cadeia.
  - **Sprite recarregado certo:** `BattleLoadPlayerMonSpriteGfx` /
    `BattleLoadOpponentMonSpriteGfx` usam a espécie do `tempMon` (Mega)
    e a personalidade original — paleta (incl. shiny) e posição são
    preservadas; `StartSpriteAnim(…, 0)` reinicia a animação.
  - **Tutor (dados):** o bit de tutor só existe no Rayquaza
    (`TUTOR_MOVE_DRAGON_ASCENT` = 30, `1 << 30` cabe em `u32`) e a
    entrada em `gTutorMoves` existe — o problema é só a oferta (C1).
  - **Frontier:** nenhuma regra de instalação bloqueia a Mega em si
    (o time do jogador entra com as pedras; o modo Lv50 escala os stats
    antes da transformação, e a escala da Mega usa os stats já
    escalados); a Factory não tem pedras (mons de aluguel) — sem Mega
    lá por construção, não por bug. Pike/Tower/Dome usam o mesmo núcleo
    de batalha; não há código específico de Mega por instalação.
  - **3 shiny.pal derivados** (Charizard X, Mewtwo X, Mewtwo Y) — **não**
    re-reportados como achado: ressalva conhecida de mapeamento de
    slots não verificável, pendente de teste visual no mGBA (ver
    "Perguntas pendentes").

## Perguntas pendentes (decisão do Edu/Muzi)

1. **Dragon Ascent — onde e por quanto?** (C1) Qual tutor ensina, e qual
   o custo (BP? quantos? ou outro NPC/preço)? Sem isso a Mega Rayquaza
   não existe no jogo.
2. **Mega inimiga entra no escopo?** (M2) Só o jogador mega-evolui, ou
   a IA também deve mega-evoluir (e quais treinadores ganham pedras)?
3. **Indicador (MEGA)/(START) — aceitar 2 linhas ou mudar o desenho?**
   (M1) O sufixo grudado no nome do golpe quebra para a 2ª linha em
   quase todos os golpes; precisa confirmar no mGBA como fica e decidir
   se muda o indicador de lugar.
4. **Preencher nome/ícone/cry/elevação das 40 Megas?** (B1, B2) Hoje é
   latente, mas é barato copiar da base — confirmar se entra nesta
   leva ou fica como está.
5. **Teste visual pendente (não é decisão, é execução):** os 3
   `shiny.pal` derivados (Charizard X, Mewtwo X, Mewtwo Y) e o
   indicador `(MEGA)`/`(START)` no mGBA; a geometria do `(MEGA)` e o
   cry/nome/ícone das Megas só se confirmam com build + teste em jogo.
