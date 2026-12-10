# D01 — Dragon Ascent: onde e por quanto o Rayquaza aprende o golpe?

**Origem:** caça da 1.7, pergunta 1 (achado C-01). **Versão:** 1.7.
**Fontes:** `RELATORIO.md` §C-01; `scripts/apply_mega_rayquaza_17.py:16-20, 770-800`.

## (a) Pergunta

Onde o jogador ensina Dragon Ascent ao Rayquaza — e quanto custa?

## (b) Contexto e evidência

- O script do Mega Rayquaza adiciona o golpe aos dados (`TUTOR_MOVE_DRAGON_ASCENT 30`, entrada em `gTutorMoves`, bit no bloco `[SPECIES_RAYQUAZA]` de `src/data/pokemon/tutor_learnsets.h` — `apply_mega_rayquaza_17.py:770-800`), mas **não cria nenhum caminho para aprendê-lo**.
- O único caminho de ensino de tutor-moves no jogo são os 2 tutores da Battle Frontier (Lounge 7), com listas fixas de 10 golpes cada (`src/field_specials.c:3132-3160`, `sBattleFrontier_TutorMoves1[10]` e `sBattleFrontier_TutorMoves2[10]`; `data/maps/BattleFrontier_Lounge7/scripts.inc`). `GetBattleFrontierTutorMoveIndex()` só encontra golpes dessas 2 listas. Dragon Ascent não está em nenhuma.
- Não há level-up nem TM para o golpe. Fallarbor é Move Relearner e Artisan Cave é Egg Move Artist — nenhum dos dois serve.
- Consequência: o golpe existe (dados, efeito, battle script, assets da espécie 456), mas **não há nenhuma forma legítima de obtê-lo — logo não há Mega Rayquaza no jogo normal**. Agravante: o Pokédex passa a listar Dragon Ascent como tutor move do Rayquaza (só exibição), o que torna o buraco mais visível.
- Preço: **não existe preço para Dragon Ascent em lugar nenhum** ([NÃO CONFIRMADO] quanto custam os outros tutor moves da Frontier — não consta nas fontes lidas).

## (c) Opções

**A. Incluir Dragon Ascent num dos 2 tutores da Frontier.**
- Prós: usa o sistema que já existe; sem NPC novo; o jogador já vai à Frontier.
- Contras: estender a lista para 11 entradas mexe no `switch VAR_RESULT` (`case 10` hoje é "sair"); precisa de preço em BP e de texto de descrição em `BattleFrontier_Lounge7/scripts.inc`.
- Custo: [ESTIMATIVA] baixo-médio (edição de lista + texto + teste no mGBA).

**B. Criar um tutor dedicado (ex.: NPC em Sootopolis/Lilycove) com script próprio e preço definido.**
- Prós: temático (Rayquaza ↔ Sootopolis/Céu); não mexe nas listas fechadas da Frontier.
- Contras: NPC novo, script novo, texto novo, teste novo; mais trabalho que A.
- Custo: [ESTIMATIVA] médio.

**C. Manter como está (sem caminho legítimo).**
- Prós: zero trabalho.
- Contras: a Mega Rayquaza continua inalcançável no jogo normal; o Pokédex anuncia um golpe que não se obtém.
- Custo: zero.

## (d) Recomendação (não é decisão)

**A** — incluir num dos tutores da Frontier: é o caminho que já existe, o menor trabalho, e o jogador que chega à Frontier é o mesmo que tem Rayquaza. O preço em BP fica para o Edu decidir (sugestão: alinhar com o preço dos outros tutor moves da Frontier, a confirmar).

## (e) Se ficar como está

Mega Rayquaza não existe no jogo normal; Dragon Ascent aparece no Pokédex como tutor move inalcançável.
