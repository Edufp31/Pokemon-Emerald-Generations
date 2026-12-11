# Fase 2 — secundário `cable_club` (salas de link / Hall of Fame)

Redesenho de Hoenn 1.9.x — **sexto interior**, após
`generic_building` + primário `building`, `shop`, `pokemon_center`,
`lab` e `brendans_mays_house`. Combina com o primário `building`
redesenhado (`fase2-building-primario`, slots 0/1/5). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC (#20)
tem a mesma função aqui (ver descartes abaixo) — arte nova original
em tudo, só com cores do autor #0/#20 e na linguagem de interior já
criada (índices semânticos de `work/interior_lib.py`, temas em
`CABLE_SEM` no mesmo arquivo). Atlas dos zips só referência visual
— nenhum pixel vanilla copiado. `metatiles.bin`/
`metatile_attributes.bin` byte-idênticos à base (pin `ff218fc`),
drop-in. Nada sobe para o GitHub por aqui — entrega na
`comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), **256 metatiles**, **5 layouts** (confirma o
inventário 512/194/256/5): Trade Center, Battle Colosseum 2P e 4P,
Record Corner e Hall of Fame da Liga (Ever Grande). 194 tiles
referenciados (todos desenhados; nenhum vazio referenciado), 310
vazios, 318 não-referenciados (8 desenhados, provisórios).
244 metatiles usados nos layouts, 12 nunca usados nas células
(0, 9, 25, 39, 41, 42, 47, 110, 118, 126, 197, 199). Das 2.048
entradas de metatile, 1.225 apontam para tile secundário e 823
para tile primário (755 o vazio 0; 60 o vazio sólido 16 no slot 5;
1/2/17/18 e 33/34/49/50, 1 cada, nos metatiles 39/47 nunca usados
nos layouts, slot 0). Nenhuma célula de metatile primário nos
layouts; bordas com o metatile secundário 1 (vazio preto) e, no
Hall of Fame, o primário 1.

**Recolor cruzado: nenhum secundário em slot primário.** Entradas
secundárias só nos slots 6–11 (6: 272, 7: 252, 8: 248, 9: 34,
10: 215, 11: 204); o primário desenhado só entra em slot primário
(0 e 5) e o vazio 0 aparece também nos slots 1 e 11, sem efeito
visual. O que há é **superfície compartilhada entre slots
secundários** (40 tiles): os mesmos tiles de parede de painéis,
piso e tela verde servem às quatro salas, recoloridos pelo tema
de cada slot — 6 Trade azul-acinzentado, 7 Colosseum
bege/laranja, 8 Record verde menta/lilás, 11 Hall of Fame
lilás/ardósia. O slot 9 é só L1 (máquina de troca e cadeiras) e o
slot 10 reúne vazio preto (257), degraus da entrada, marcadores
coloridos e a máquina do Record Corner.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 202 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 310 |
| placeholder | 0 |
| matcher | 0 |

Autor #20: **nenhuma peça com a mesma função** — cama, pia, vaso
de planta, capacho e PC não aparecem nestas salas (o PC já está no
primário `building`), a cadeira doméstica do #20 não é a cadeira
lateral laranja do Trade (assembly e recodificação diferentes,
como já registrado no `generic_building`) e a mesa do #20 não é a
mesa-máquina branca do Record Corner. Reuso descartado por
função; as cores de todos os slots usados são do autor #0/#20
(Q3). Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats); os 8 não-referenciados desenhados são provisórios por
função aparente (moldura de tela 6, faixa de piso 13, tela verde
16, painel pálido 32, anel 67, piso 75, linha de arena 101, vazio
258, marcados no mapeamento, silhueta da base preservada).

Arte nova por função, com objetos grandes pintados por posição no
assembly (máquina de troca, mesa-máquina do Record, xadrez
16×16): parede de painéis com faixa do acento e tela verde central
nas quatro salas, piso liso com faixas de borda, anel laranja
octogonal e máquina de troca branca com domo, telas azul/vermelha,
faixas verdes e cadeiras laranja (Trade), arena bege com linhas
brancas, círculo central octogonal e marcadores verde/vermelho
(Colosseum), piso xadrez lilás com losangos pálidos e borda verde
menta, mesa-máquina branca com faixa amarela, 4 pods com faixa
vermelha/verde/amarela/azul e marcadores de canto nas mesmas
cores (Record Corner) e piso lilás amplo com telas verdes e
máquina bege de tela escura e teclado de luzes verdes (Hall of
Fame).

Correções durante a conferência visual (montagem dos 5 layouts +
renders): domo da máquina de troca classificado como cadeira
(laranja) → domo branco e cadeiras laranja remapeados por
assembly; tela verde com diagonais brancas → verde sólido;
painéis de parede brancos demais → tingidos pelo tema de cada
sala; círculo da arena como losango → octógono de linhas retas;
luzes pontilhadas da parede do Colosseum → pontos discretos no
acento; mesa do Record listrada → superfícies lisas; listras
vermelhas da máquina do Hall of Fame removidas; anel laranja
engrossado.

## Paletas

Slots 0–5 = pacote do primário `building`. Slots 6–11 só com cores
das paletas do autor #0/#20 (Q3), nos índices semânticos comuns
(temas em `CABLE_SEM`): nos temas compartilhados 6/7/8/11, 5–7 é o
piso, 8 o painel pálido, 9–11 o acento da parede, 12–14 o quente
(anel/moldura da tela) e 15 a tela verde; 9 máquina de troca
(tela azul 9–11, cadeira/tela vermelha 12–14, faixa verde 15);
10 vazio preto (15) + marcadores/máquina do Record (vermelho 6–7,
verde 8–9, amarelo 10–11, azul 12–13). Índice 0 = backdrop da
base; slots 12–15 = cópia da base (não usados). Não há roxo vivo
nas paletas do autor — o Hall of Fame lê lilás/ardósia em vez do
roxo saturado do vanilla, registrado como provisório de cor (Q3).

## Animação

Nenhuma na base do secundário (descoberto na árvore do pin). A
animação de interior é a do primário (`tv_turned_on`, pacote
`fase2-building-primario`).

## Renders

3x novo × vanilla dos **5 layouts** (todos): Trade Center (anel
laranja/máquina de troca/cadeiras), Battle Colosseum 2P e 4P
(arena/marcadores; o 4P tem dois pares de marcadores), Record
Corner (xadrez lilás/mesa-máquina/pods/marcadores) e Hall of Fame
(piso lilás/telas verdes/máquina bege). Montagem dos 5 layouts,
folhas de metatiles/tiles, grades com IDs e seams em `work/`,
conferidos visualmente com as correções acima. Layout 1:1 com o
vanilla; máquinas/arena/xadrez legíveis, sem xadrez de
placeholder.

## Verificações

`work/verificacao.py`: **35/35 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (310), nenhum L0 com índice 0,
máscara L1 preservada, bins byte-idênticos (metatiles
`3abe902ec67c…`, atributos `e2f268102252…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = primário, slots 6–11 só cores do
autor, índice 0 = backdrop da base, slots 12–15 = cópia da base,
entradas primárias medidas (vazio 0, sólido 16 slot 5,
1/2/17/18/33/34/49/50 slot 0), entradas secundárias slots 6–11,
sem recolor cruzado, tiles compartilhados entre slots medidos
(40), contagem soma 512, placeholder/matcher/autor
override/fallback 0, 5 layouts todos com primário `building`,
5 renders 3x nas dimensões certas, 256 metatiles/194
referenciados sem vazio referenciado, sem animação, seams e
montagem presentes. Build reproduzível: `work/build_cable.py`
(base em `work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-cable.tsv`, stats em `work/stats-cable-final.json`).

## Ressalvas honestas

- A linguagem é simplificada em relação ao vanilla: a parede de
  painéis virou faixas e painéis lisos (sem os relevos finos), a
  máquina de troca é um domo branco com telas coloridas (sem os
  detalhes do console), a mesa do Record é uma laje branca com
  faixa amarela e pods simplificados, o círculo da arena é um
  octógono e o anel do Trade tem diagonais mais retas e com
  respiros nos cantos.
- O roxo do Hall of Fame virou lilás/ardósia por falta de roxo
  vivo nas paletas do autor (Q3) — é a sala mais afetada; decisão
  de cor provisória.
- 12 metatiles nunca usados nas células dos 5 layouts foram
  pintados pela mesma função dos vizinhos e conferidos só pelas
  folhas em `work/`; os 8 tiles não-referenciados são provisórios.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

Genéricos do inventário (`fase2-petalburg/fase2-inventario.md` §3):
`union_room` — reusando a linguagem de interior e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-cable-club-fase2.png` + `redesign-hoenn-fase2-cable-club.zip` (tileset completo, renders novo × vanilla dos 5 layouts). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (genéricos): `union_room` (último genérico), já iniciei; se preferir outra ordem, avisa.
