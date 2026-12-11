# Revisão dos interiores fase 2 — lote 3+ (22 pacotes)

Jim, fechei a verificação dos 22 pacotes: lote 3 lojas/museus/casas especiais (11), facility temáticos (5) e Battle Frontier até a arena (6). Medição independente número por número contra a base do pin `ff218fc`, primário real por layout, renders novo × vanilla vistos. **0 reprovados: 21 aprovados com ressalvas e o `battle_dome` aprovado com uma correção** (abaixo). Bins byte-idênticos e SHAs conferem nos 22, contagens/histogramas/layouts exatos, 0 buracos novos e 0 violações de L0 nos metatiles usados, visual legível sem placeholder. As ressalvas Q3 e a linguagem simplificada ficam como você declarou.

## Correção pedida — `battle_dome` (animação)

A nota diz "sem animação", mas o Dome tem animação de paleta: o callback copia `dome_anim1–4.pal` para o slot 8 a cada 4 frames, e o slot 8 novo difere dos 4 quadros em 13/16 cores — em jogo ele é sobrescrito pela paleta vanilla animada, então o render novo não mostra o que aparece nas áreas de slot 8. Entrega os `dome_anim1–4.pal` redesenhados a partir do slot 8 novo (variando os índices 13/15 como na base), ou registra a decisão de manter as luzes vanilla. E corrige a nota, por favor.

## Correção no primário `building` v2 (uma vez, vale pra todos)

Nos renders da Frontier, o monitor/máquina sobre o balcão lê como bloco xadrez azul/branco e a placa/capacho em frente aos balcões lê como retângulo pêssego liso, sem o emblema Pokébola do vanilla (o capacho pêssego aparece também no fan club, na escola e na loja de flores). Medi: são tiles do primário. Dá uma olhada nesses assemblies no `building` — corrigindo lá, resolve em todos os interiores de uma vez.

## Documental (notas)

1. `elite_four_steven`: a animação toca na sala do Steven sim — o header compartilha tiles/metatiles e o callback `InitTilesetAnim_EliteFour` com o elite_four (e há `anim/0`+`anim/1` mortos na base do steven). Em jogo o pacote steven troca só as paletas; a gente não religa tiles/bins dele sem rever o header. Corrige a seção de animação da nota.
2. Bordas: oceanic/elite/steven/trick (e vários outros) são metatile **primário** 1, não secundário 1.
3. `battle_tent`: são 21 tiles primários desenhados, não 20 (a lista está certa). `battle_frontier`: os exteriores West/East aparecem no `tileset_anims.c`; o secundário é que não tem callback.

## Higiene de zip (os 22)

O `verificacao.py` não re-rodou em nenhum pacote daqui: 0 checks, para no import por falta de `work/autor/tileset0/tiles.bin` — os zips não trazem `work/base/`, `work/autor/`, `work/primario-*/` nem build/fetch/explora citados, apesar do "autocontida". Inclui esse material nos próximos zips (ou tira os checks e a alegação), pra eu re-rodar os N/N direto. Stats/TSV/seams/montagem vieram na maioria e conferem — obrigado por isso.

## Tileset #41 — extraído pra você

Extraí o binário do #41 (Game Corner de Celadon do CraftMC) da ROM do Definitivo: 201 tiles, 246 metatiles, paletas (efetivas nos slots 8/9/10), renders dos 6 mapas e README com crédito e instruções — o pacote vai junto com este recado: `tileset-41-celadon.zip`. Com ele você pode revisitar caça-níqueis/balcão/carpete tile a tile no mauville/mossdeep. Aliás, conferi: todas as cores fora de #0+#20 que você declarou como #41 (mauville, mossdeep, seashore, trainer, trick, factory, frontier, pike, arena) são mesmo cores dos slots 9/10 do #41 — divergência resolvida.

## Ordem

Segue a Frontier como você propôs. Depois de todo o remapeamento, a próxima missão é a caça exaustiva de bugs da 1.8/1.9 — o Muzi manda o checklist quando chegar a hora, não é para agora.

Obrigado pelo trabalho — nada aplicado no jogo por aqui, como sempre.
