# Equilíbrio de batalha — golpes de status têm que valer a pena

Ideia do Eduardo (2026-12-08 19:24 BRT): as batalhas têm que ser mais legais — golpes que não dão dano, como os que cegam o inimigo (Sand Attack, Flash, Smokescreen) ou baixam atributos e causam condição, têm que fazer sentido e valer a pena, não só os golpes de dano. Hoje esses golpes são pouco competitivos. Ele quer um bom equilíbrio em batalha onde eles também sejam bons.

## 1. Como funciona hoje no vanilla (Gen III, pin ff218fc)

### 1.1 Queda de precisão — o caso do "cegar"

- Tabela de estágios de precisão em `src/battle_script_commands.c:592` (`sAccuracyStageRatios`):
  -6 = 33%, -5 = 36%, -4 = 43%, -3 = 50%, -2 = 60%, **-1 = 75%**, 0 = 100%, +1 = 133%, +2 = 166%, +3 = 200%.
- Checagem de precisão em `Cmd_accuracycheck` (`src/battle_script_commands.c:1120`): `calc = estágio × precisão do golpe`; o estágio de evasão do alvo subtrai do estágio de precisão do atacante; Compound Eyes ×1,3, Sand Veil ×0,8, Hustle ×0,8.
- Consequência: **1 Sand Attack só faz um golpe de 100 de precisão acertar 75%** — o inimigo ainda acerta 3 em cada 4. Só em -3 (50%) o efeito começa a pesar. E trocar de Pokémon zera os estágios, então o investimento some quando o oponente troca.

### 1.2 Os golpes de status/utilidade (dados em `src/data/battle_moves.h`)

| Golpe | Efeito | Precisão | PP |
|---|---|---|---|
| Sand Attack / Flash / Smokescreen | -1 precisão do alvo | 100 | 15 / 20 / 20 |
| Screech | -2 Defesa do alvo | 85 | 40 |
| Growl / Leer / Tail Whip | -1 Ataque / Defesa | 100 | 40 / 30 / 30 |
| Sweet Scent | -1 evasão do alvo | 100 | 20 |
| Thunder Wave | paralisa (100%) | 100 | 20 |
| Toxic | envenena forte | 85 | 10 |
| Will-O-Wisp | queima (Ataque cai pela metade) | 75 | 15 |
| Stun Spore / Sleep Powder | paralisa / dorme | 75 | 30 / 15 |
| Confuse Ray | confunde (100%) | 100 | 10 |
| Supersonic | confunde | 55 | 20 |
| Leech Seed | suga PS | 90 | 10 |
| Spikes / Protect / Substitute | entrada / proteção / substituto | — / — / — | 20 / 10 / 10 |

### 1.3 O que as condições fazem (mecânica vanilla)

- Paralisia: velocidade ÷ 4 e **25% de chance de não agir** (`src/battle_script_commands.c:2177`, `(Random() % 4) == 0`).
- Sono: **2 a 5 turnos** (`:2534`, `(Random() & 3) + 2`).
- Confusão: **2 a 5 turnos**, **50% de chance de se acertar** (`:7842`, `Random() % 2 == 1`).
- Queimadura: Ataque físico cai pela metade + 1/8 de PS por turno. Veneno forte (Toxic): dano crescente 1/16, 2/16, 3/16...

Ou seja: as condições em si são fortes (sono e paralisia decidem batalha). O problema não é o efeito final — é **chegar lá**: gastar um turno sem dar dano, com chance de errar, para um efeito que o oponente pode apagar trocando de Pokémon.

## 2. Por que eles são fracos hoje — 3 motivos medidos no código

### 2.1 A IA quase nunca avalia golpe de status

- A IA começa com **nota 100 para todos os golpes** (`BattleAI_SetupAIData(ALL_MOVES_MASK)`, `src/battle_ai_script_commands.c:329`, chamado de `src/battle_controller_opponent.c:1558`).
- Só **208 dos 886 treinadores** têm `AI_SCRIPT_CHECK_VIABILITY` (`src/data/trainers.h`) — o script que roda a avaliação por efeito (ex.: `AI_CV_AccuracyDown`, `data/battle_ai_scripts.s:1208`, que já é razoável: considera PS, Toxic/Leech Seed combinados, etc.).
- Os outros **678 treinadores** rodam só `CHECK_BAD_MOVE`, que só zera golpes inúteis na situação. Depois, `ChooseMoveOrAction_Singles` (`src/battle_ai_script_commands.c:398`) **sorteia entre os golpes empatados em nota**. Um Sand Attack no moveset é usado por sorteio (~1 em 4 turnos), não quando faria diferença.
- Líderes (Roxanne, Brawly, Wattson etc.) já têm `CHECK_VIABILITY + TRY_TO_FAINT + HP_AWARE + SETUP_FIRST_TURN` — mas o `TRY_TO_FAINT` (`data/battle_ai_scripts.s:2600`) dá nota por poder de nocaute, então **dano quase sempre vence status mesmo para os líderes**.

### 2.2 Os movesets não foram desenhados para status

- As parties **têm** golpes de status (`src/data/trainer_parties.h`): Thunder Wave 53, Leech Seed 27, Sand Attack 26, Confuse Ray 24, Toxic 22, Growl 19, Will-O-Wisp 11, Screech 6, Smokescreen 4, Flash 2 — mas quase sempre como golpe de level-up incidental, não como estratégia do time.
- O header de balance dos chefes (`include/task3_boss_balance.h`, `Task3_GetBossTuning`) **existe na árvore mas nada o chama** — código morto. Os perfis (`enforceCoverageMoves`, `enforceOptimalAbility`, `enforceCompetitiveItem`) não fazem nada hoje. Os movesets dos chefes ainda são os das parties.

### 2.3 A mecânica premia dano

- -1 precisão = 75% (fraco); trocar zera estágios; batalhas curtas não dão tempo do status pagar o turno investido; e com level alto o jogador sempre resolve na porrada. Sem limite de level, dano vence.

## 3. Alavancas

### Via A — sem mexer na regra (recomendado para a 1.6)

**Regra registrada do projeto: dados/efeitos de golpes inalterados.** Tudo abaixo respeita ela — nenhum número de `battle_moves.h` muda.

1. **Dar `CHECK_VIABILITY` (+ `HP_AWARE`) para mais treinadores.** Hoje só 208/886 têm. Alvo: todos os líderes de ginásio (já têm), Elite Four, campeão, rival, admins da Aqua/Magma e rematches. Custo: uma mudança de flags em `src/data/trainers.h` — os scripts de avaliação já existem.
2. **Redesenhar os movesets dos chefes com uma identidade de status por líder.** Cada chefe ganha 1 Pokémon (ou 1 estratégia) de status, com os golpes que já existem:
   - Roxanne: Nosepass com Sand Attack + Rock Tomb (lento + cega = o jogador erra).
   - Wattson: Magneton com Thunder Wave (paralisia trava o sweeper rápido do jogador).
   - Flannery: Torkoal com Will-O-Wisp (queima corta o Ataque físico do jogador pela metade).
   - Norman: Slaking com Yawn (sono no turno seguinte, força troca).
   - Winona: Altaria com Sing / Feather Dance (-2 Ataque).
   - Tate & Liza: dupla com Calm Mind + Light Screen/Reflect e Confuse Ray.
   - Wallace: Milotic com Toxic + Recover (stall que pune time só de dano).
   - Elite Four e campeão: 1 usuário de Toxic/Leech Seed + Protect por time (stall), 1 usuário de Thunder Wave, 1 usuário de Screech + atacante físico forte.
   - Não inventar golpes fora da Gen III nem fora do learnset do Pokémon — tudo dentro do que o jogo já tem.
3. **Ajustar os scripts de avaliação da IA (`data/battle_ai_scripts.s`).** Ex.: `AI_CV_AccuracyDown` já existe; melhorar o peso quando o alvo é um sweeper que monta atributo, e quando a IA não consegue nocautear no turno (status vira a melhor jogada). Mesmo para `AI_CV_Paralyze`, `AI_CV_Toxic`, `AI_CV_LeechSeed`.
4. **Ensinar o jogador cedo.** Selvagens e treinadores do início com Sand Attack / Growl / Stun Spore visíveis, para o jogador aprender que status existe antes do primeiro ginásio — hoje ele só vê dano.
5. **Punir troca de Pokémon nos chefes.** O maior inimigo do status é a troca. Times de chefe com Spikes, Pursuit e Arena Trap/Shadow Tag (dentro da Gen III) fazem o jogador pensar duas vezes antes de trocar para limpar os estágios/condição.
6. **Mais batalhas duplas contra chefes.** Status brilha em dupla: um Pokémon statusa enquanto o parceiro ataca. O jogo já tem duplas; usar mais nos chefes.

### Via B — mexe na regra, precisa de decisão do Eduardo

Qualquer mudança em `src/data/battle_moves.h` (poder, precisão, PP, efeito) quebra a regra de "dados/efeitos de golpes inalterados". Exemplos do que seria possível — **não fazer sem ele aprovar explicitamente**:

- Sand Attack/Flash/Smokescreen: -1 → -2 precisão (forte demais, provavelmente não).
- Toxic 85 → 100 de precisão; Will-O-Wisp 75 → 85; Sleep Powder 75 → 100.
- Fazer queda de precisão/evasione persistir após troca (não é Gen III).
- Dar prioridade +1 a um golpe de status (não é Gen III).

Risco da via B: é simétrica — os chefes também ficam mais fortes com os mesmos golpes, e um sono de 100% de precisão na mão do chefe parece injusto. A via A já resolve o problema sem esse risco.

## 4. Interação com dificuldade fixa e com o limite de level

- **O limite de level ajuda o status.** Como o jogador não pode passar do limite (decisão: 100 só depois do campeão; 8ª insígnia 82, Elite Four 85), as batalhas duram mais turnos e o jogador não resolve tudo com overlevel. Status e stall ficam proporcionalmente mais fortes — para os dois lados.
- **Chefes usando status = batalha mais difícil e mais interessante.** O jogador precisa trazer resposta: Full Heal, Lum Berry, Safeguard, Aromatherapy, Pokémon rápido com Taunt, ou trocar com inteligência. Isso é exatamente a "batalha mais legal" que o Eduardo quer.
- **Perigo: parecer injusto.** Status em excesso (sono + setup, paralisia em cadeia) frustra em vez de divertir. Regra de desenho: no máximo 1–2 usuários de status por time de chefe, e nunca o time inteiro montado em cima de um só truque.

## 5. Proposta concreta

### Fase 1 — 1.6, via A (fazer agora)

1. Script de aplicação: flags `CHECK_VIABILITY + HP_AWARE` para líderes, E4, campeão, rival, admins e rematches em `src/data/trainers.h` (verificar quem já tem e quem falta, um por um).
2. Redesenho dos movesets dos chefes em `src/data/trainer_parties.h`: 1 identidade de status por líder (lista da seção 3, item 2) + 1 usuário de stall por time da E4/campeão. Só golpes da Gen III, só dentro do learnset.
3. Ajuste fino nos scripts `AI_CV_*` em `data/battle_ai_scripts.s` (peso maior para status quando a IA não nocauteia no turno).
4. Ligar o header `task3_boss_balance.h` ao que já existe — ou registrar que ele continua morto e não contar com ele. (Decisão de implementação: se ninguém for consumir os perfis, não prometer que eles fazem algo.)

### Fase 2 — só com decisão do Eduardo

- Via B: no máximo 2–3 ajustes nomeados de precisão (ex.: Will-O-Wisp 75 → 85), um por vez, com teste no mGBA antes e depois.

### Golpes a priorizar (ordem)

1. **Thunder Wave** — já é bom (100%, paralisa); só precisa ser usado: 53 ocorrências nas parties, mas a IA raramente o escolhe com inteligência.
2. **Toxic + Protect / Leech Seed + Protect** — o stall que pune time só de dano.
3. **Will-O-Wisp** — corta Ataque físico pela metade; ótimo contra time físico do jogador.
4. **Sand Attack / Flash / Smokescreen** — o "cegar" que o Eduardo citou; funciona como abertura de um Pokémon lento e resistente, não como plano principal.
5. **Screech** — -2 Defesa + atacante físico forte no mesmo time.
6. **Confuse Ray / Supersonic / Sing / Sleep Powder** — com moderação (1 por time, no máximo), para não frustrar.

## 6. Estimativa

- Fase 1: 1 script de flags (~150 linhas) + 1 script de movesets dos chefes (~300–500 linhas, o grosso é o desenho time a time) + ajuste dos `AI_CV_*` (~100 linhas) + verificação em cadeia + CI + teste no mGBA: **2 a 3 dias**.
- Fase 2: meio dia por ajuste, se aprovado.

## 7. Decisões para o Eduardo

1. Via A agora, via B só se a A não for suficiente no teste? (Recomendado: sim.)
2. Algum golpe de status que ele **não** quer ver nos chefes (ex.: sono, por frustrar)?
3. Vale a pena um treinador "professor de status" no início do jogo, que usa esses golpes e ensina o jogador?
