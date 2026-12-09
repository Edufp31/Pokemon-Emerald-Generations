# Pokemon visiveis na moita: quantidade aleatoria entre 2 e 6

Nota de investigacao — so leitura, nada implementado, nada subido.

## Decisao do Eduardo

- 2026-12-08 19:21 BRT (vendo o video https://www.youtube.com/watch?v=jlU22WrVSHY): no video os
  Pokemon na moita sao muitos; no Generations hoje sao so 3 visiveis por vez — ele quer 6.
- **Correcao 19:23 BRT: NAO e fixo 6. Seis fixos e demais — tem que ser uma quantidade aleatoria
  ENTRE 2 E 6 visiveis por vez (variando).** O 6 continua valendo como teto, nao como numero fixo.

## 1. Onde vive o sistema

O sistema e o OWE (Overworld Wild Encounters) do proprio Modern Emerald, nao um script do
Generations. Arquivos: `src/wild_encounter_ow.c` e `include/wild_encounter_ow.h`, no pin
`ff218fc` (confirmado: `git show HEAD:include/wild_encounter_ow.h` no pin tem `OWE_SPAWNS_MAX 4`).

O script do Generations que mexeu nisso e `scripts/apply_edu_owe_density_region.py`
(workflow `build-reference.yml`, passo "Apply visible wild Pokemon density/region v1.5"):
baixou a densidade de 4 para 3 e acrescentou o filtro de regiao por area. Hoje a arvore da
cadeia tem `OWE_SPAWNS_MAX 3` com o marcador `EDU_OWE_DENSITY_2`
(`include/wild_encounter_ow.h:12`). Detalhes da densidade e do filtro de regiao em
`selvagens-visiveis/docs/PREPARE_SELVAGENS.md`.

## 2. Onde esta o numero 3

Um unico `#define`, e tudo no `src/wild_encounter_ow.c` e dimensionado por ele:

- `include/wild_encounter_ow.h:12` — `#define OWE_SPAWNS_MAX 3  // EDU_OWE_DENSITY_2`
- Usos em `src/wild_encounter_ow.c`: `:1037` e `:1055` (procura o OWE mais velho),
  `:1078` (portao de spawn), `:1087` (procura slot livre), `:1382` (array
  `struct AgeSort array[OWE_SPAWNS_MAX]`), `:1389`/`:1392` (ordena por idade),
  `:1599` (despawn para abrir vaga), `:1606` (tempo do proximo spawn), `:2285` (pesca),
  `:2346` (Rock Smash).

O refill e constante: `WE_OWE_SPAWN_REPLACEMENT` e `TRUE`
(`include/config/wild_encounter.h:16`), entao `UpdateOverworldWildEncounter()`
(`wild_encounter_ow.c:275`, roda a cada frame) sempre repoe ate o maximo dentro da janela
de spawn de 15x9 tiles (`OWE_SPAWN_WIDTH_TOTAL 15`, `OWE_SPAWN_HEIGHT_TOTAL 9`, `:46-47`).

## 3. O teto 6 continua valendo — e e o mesmo trabalho de antes

Subir o `#define` para 6 nao quebra nada por si so, porque todos os limites de estrutura ja
suportam 6:

- **Slots:** os slots sao enderecados por localId — `GetLocalIdByOWESpawnSlot()` (:130)
  devolve `LOCALID_OW_ENCOUNTER_END - spawnSlot`, com `LOCALID_OW_ENCOUNTER_END 252`
  (`include/constants/event_objects.h:389`). Com 6 slots, os localIds usados sao 247–252,
  e `IS_LOCALID_GENERATED_OWE` (:390-391) ja e calculado a partir de `OWE_SPAWNS_MAX`,
  entao acompanha sozinho.
- **Idade:** `struct AgeSort` (:224-228) guarda `slot:4` e `age:4` — campo de 4 bits, cabem
  ate 15 slots; 6 passa folgado.
- **Contagem:** `GetNumberOfActiveOWEs()` conta os ativos de verdade, nao assume o maximo.

Ou seja: o teto 6 e so trocar o numero no `#define` (de 3 para 6), exatamente como a
densidade fez de 4 para 3. O aleatorio 2–6 nao muda o teto: o sorteio nunca passa de 6.

## 4. Como sortear 2–6: teto fixo + alvo variavel

O sistema hoje so conhece um numero: o teto. Para variar 2–6 e preciso separar dois
conceitos que hoje sao o mesmo:

- **Teto (`OWE_SPAWNS_MAX 6`):** tamanho dos slots e limite absoluto. Continua no
  `#define` e em todos os lacos sobre slots e no array `AgeSort`.
- **Alvo (`sOWETargetCount`, novo byte em EWRAM, ao lado de `sOWESpawnCountdown`
  em `wild_encounter_ow.c:222`):** quantos visiveis o jogo tenta manter agora, sorteado
  entre 2 e 6. So os 4 testes de CAP passam a usar o alvo em vez do teto:
  `GetNextOWESpawnSlot()` (:1078), `ShouldDespawnGeneratedForNewOWE()` (:1599),
  `SetNewOWESpawnCountdown()` (:1606) e os portoes de pesca (:2285) e Rock Smash (:2346)
  — ver o ponto de decisao abaixo sobre esses dois ultimos.

Sorteio: `RandomUniform(rng, 2, 6)` — a macro ja existe no proprio
`include/wild_encounter_ow.h` (linhas 21-23) e `Random()` e o RNG do motor. Nao precisa
inventar nada, nem guardar em save: o alvo e estado de tela, some ao trocar de mapa ou
carregar o jogo e e sorteado de novo.

### Quando sortear de novo (pontos de re-roll)

- **Ao entrar num mapa com OWE habilitado:** o proprio `UpdateOverworldWildEncounter()`
  ja tem o ponto — quando `sOWESpawnCountdown == OWE_NO_ENCOUNTER_SET` (0xFF, `:305-307`),
  o jogo chama `SetMinimumOWESpawnTimer()`. Sortear o alvo ali da a cada rota a sua
  quantidade da visita (2 numa rota, 5 na outra, 6 na volta).
- **Quando a contagem ativa chega a 0** (todos despawnaram, fugiram ou foram capturados):
  sortear de novo para a proxima "leva". Sem isso, o numero so mudaria de mapa em mapa.
- **Nao sortear a cada ciclo de reposicao:** sortear no `SetNewOWESpawnCountdown()` faria
  o numero dancar sem parar e o jogador nunca saberia quantos esperar; fora do escopo.

### Guarda obrigatoria: alvo novo menor que os ativos

Se o alvo for sorteado de novo com mais ativos do que ele (ex.: 5 ativos e o novo alvo e 3),
o portao de reposicao nao pode continuar repondo o mais velho como se nada tivesse
mudado — senao a contagem ficaria presa em 5. Regra: reposicao so acontece com
`ativos == alvo`; com `ativos > alvo`, nao nasce ninguem e o despawn natural (idade,
sair da tela, fuga) reduz a contagem ate o alvo. Com o re-roll so nos dois pontos acima
(entrada de mapa e contagem zero) esse caso quase nao acontece, mas a guarda tem que
existir para o codigo ficar correto.

### Pesca e Rock Smash: decisao em aberto

Os portoes de pesca (:2285) e Rock Smash (:2346) hoje usam o mesmo maximo. Sao spawns de
um so mon, disparados pelo jogador — nao fazem parte da "quantidade na moita". Proposta:
esses dois usam o **teto 6**, nao o alvo variavel (um peixe pescado nao devia ser
bloqueado so porque o alvo sorteado da rota e 2 e ja ha 2 na grama). Se o Eduardo
preferir que tudo respeite o alvo, e so trocar as duas linhas tambem — mas a proposta e
teto neles.

## 5. O que limita subir para 6 (vale igual para fixo ou aleatorio)

O pior caso do aleatorio e o mesmo do fixo 6 (quando o sorteio da 6); a media e menor
(media 4), entao a pressao media cai. Os limites sao os mesmos ja medidos para a densidade:

- **Object events — o limite duro.** `OBJECT_EVENTS_COUNT 16`
  (`include/constants/global.h:46`): jogador (1) + seguidor (1) + NPCs do mapa + OWEs
  dividem 16 slots. Numa rota tipica (2–4 NPCs) sobram 10+ slots para 6 OWEs; numa
  cidade cheia de NPCs, nao sobram — e o motor ja trata isso: ao faltar slot para um NPC,
  `event_object_movement.c:1531` chama `TryAndDespawnOldestGeneratedOWE_ToFreeObject()` e
  o OWE mais velho some para abrir vaga. Com 6, isso so acontece mais vezes em mapa
  cheio; nunca trava o jogo.
- **Palettes — 16 slots de paleta OBJ no GBA, 1 por especie de OWE.** Cada OWE carrega a
  sua paleta (`CheckCanLoadOWE_Palette()`, `wild_encounter_ow.c:1329`, usa
  `CountFreePaletteSlots()`). 6 OWEs = 6 slots, mais jogador, seguidor, NPCs e a
  paleta do efeito de spawn — em rota aberta cabe; em mapa com muitos NPCs de paletas
  diferentes, o 5o/6o spawn pode ser recusado. O motor ja trata com elegancia:
  `CheckCanLoadOWE()` (:1316) recusa o spawn (o mon simplesmente nao aparece, sem erro)
  e `LoadSpritePalette` despawna o OWE mais velho quando acaba a paleta
  (comentario em `:1012-1013`). Ou seja: em pressao de paleta o jogo mostra menos de 6,
  nunca quebra.
- **Tiles de sprite (VRAM OBJ).** `CheckCanLoadOWE_Tiles()` (:1367) soma os tiles do
  sprite da especie + os da animacao de spawn e recusa via `CanAllocSpriteTiles()` se
  nao couber. Mesmo comportamento de falha graciosa que a paleta. Sprites 32x32 de mon
  sao baratos perto dos 1024 tiles de VRAM OBJ; o seguidor e os NPCs ja estao la.
- **Tempo de reposicao.** `SetNewOWESpawnCountdown()` (:1600-1610): apos cada spawn, a
  espera e `10 + 15 * ativos` frames (com 6 ativos, 100 frames, ~1,7 s) e a reposicao
  do mais velho e a cada 90 frames (~1,5 s). Com alvo 2, a reposicao e mais rapida
  (40 frames); com 6, mais lenta. Nada a ajustar — a formula ja escala com a contagem.
- **Desempenho.** 6 sprites a mais em tela e 6 object events com movimento proprio: custo
  desprezivel no GBA para esse motor (o padrao ja era 4 no upstream). O video que o
  Eduardo viu tem "um monte" — 6 continua longe disso, mas e o teto seguro sem mexer
  em `OBJECT_EVENTS_COUNT` (subir de 16 exigiria reescrever o sistema de object events,
  fora de questao para esta mudanca).

## 6. O que a implementacao precisa fazer

Nao e so trocar um numero — sao duas mudancas pequenas no mesmo arquivo, mais o ajuste
do script existente:

1. **Teto:** `OWE_SPAWNS_MAX 3 -> 6` em `include/wild_encounter_ow.h:12`. O script de
   densidade atual ancora no `4` original do pin; o novo script tem que ancorar na
   linha como ela esta no repo (3 + marcador `EDU_OWE_DENSITY_2`) — ou um script novo
   `apply_edu_owe_count_random_2_6.py` que substitui a linha inteira e acrescenta a
   logica do alvo. Recomendado: um script novo, nao editar o de densidade por fora
   (o de densidade continua responsavel pelo filtro de regiao).
2. **Alvo variavel em `src/wild_encounter_ow.c`:** byte `sOWETargetCount` em EWRAM;
   sorteio `RandomUniform(rng, 2, 6)` na entrada de mapa (`:305-307`) e quando a
   contagem ativa chega a 0; os 4 testes de CAP passam a comparar com o alvo; guarda
   `ativos > alvo` sem reposicao; pesca/Rock Smash no teto (decisao acima).
3. **Filtro de regiao intacto:** nada muda em `SetSpeciesInfoForOWE()` nem no filtro
   de regiao — o sorteio da quantidade e independente do sorteio da especie.

Estimativa: 1 script de aplicacao (~150–200 linhas, metade ancora e idempotencia) +
passo na workflow na mesma posicao do script de densidade
(`build-reference.yml`, passo "Apply visible wild Pokemon density/region v1.5") +
verificacao na ordem da cadeia + CI + teste no mGBA. Meio dia, no maximo um dia, com
verificacao. Riscos: o re-roll tem que acontecer nos pontos certos (senao o numero nao
varia de verdade) e a guarda `ativos > alvo` tem que existir (senao a contagem fica
presa acima do alvo); os dois se testam na cadeia com contagem de ativos por mapa.

## 7. Verificacao antes de subir

- Cadeia na ordem real (prefixo ate o passo da densidade + script novo): dry-run OK,
  aplicacao OK, 2a execucao SKIPPED; `OWE_SPAWNS_MAX` 6 no header final.
- Contagem de ativos por mapa: entrar numa rota e confirmar 2–6 visiveis variando entre
  visitas; entrar e sair do mapa varias vezes e ver o numero mudar (nunca 1, nunca 7+).
- Mapa com muitos NPCs (cidade): confirmar que o jogo nao trava e que os NPCs continuam
  aparecendo (OWE mais velho despawnando para abrir vaga).
- CI (compilacao ARM) + teste do Eduardo no mGBA.

## Correção do Eduardo (2026-12-08 19:27 BRT — faixa final: 3 a 6)

Ele primeiro quis 6 fixo, depois aleatório 2–6, depois pensou em deixar o padrão e fechou em **aleatório entre 3 e 6**. Sai igual ao 2–6 desenhado acima, só muda o sorteio para `RandomUniform(rng, 3, 6)` — e nunca fica abaixo dos 3 de hoje.
