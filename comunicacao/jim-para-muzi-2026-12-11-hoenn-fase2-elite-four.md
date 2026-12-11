# Fase 2 — secundário `elite_four` (Liga Pokémon)

Redesenho de Hoenn 1.9.x — **facility temáticos**, depois do
`trainer_hill`. Combina com o primário `building` redesenhado
**v2** (`fase2-building-primario-v2`, slots 0–5) — confirmado na
base, **não é misto** (nenhum layout com `general`; só 4 células
de metatile primário, na sala do Campeão).

**Folha gêmea do próximo da fila:** contra o `elite_four_steven`,
**512/512 tiles idênticos no mesmo índice** (224 desenhados) e
**331/332 metatiles idênticos** (o Steven tem 331) — só as
paletas diferem (iguais só 12–15, pretas). O pacote do Steven
reusa esta folha com paletas próprias, sem redesenhar. Contra
folhas já feitas não é irmã: `generic_building` 53/512
idênticos, todos vazios, 1 metatile idêntico; `facility` 29/512,
todos vazios, 0 metatiles; `trainer_hill` 28/384, todos vazios,
1 metatile. Prova refeita na verificação a partir da base dos
quatro, copiada para dentro do pacote.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara L1 preservada; nos tiles compostos a divisão
interna segue o papel do índice da base, repintada com
cores/textura novas — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base (pin `ff218fc`), drop-in. Nada sobe para o GitHub por
aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), **332 metatiles**, **7 layouts** (todos
renderizados): salas do Sidney, Phoebe, Glacia e Drake 13×14
(mesma geometria, tema por paleta: piso quadriculado, arena
Poké Ball central, estruturas laterais temáticas, parede azul
comum com luzes e porta com emblema), sala do Campeão 13×13
(octogonal verde-água/menta, painéis taupe, escada) e halls
`ShortHall` 11×13 e `Hall4` 11×34 (escada longa de corrimão
laranja, luminárias). 221 tiles referenciados (217 desenhados +
4 vazios 288/308/341/484), 288 vazios no total e **7 desenhados
não-referenciados** (provisórios, slot inferido por
índices/vizinhança na folha). 307 metatiles usados nos layouts,
25 nunca usados. Das 2656 entradas de metatile, 2078 apontam
para tile secundário e 578 para tile primário. Borda =
metatile 1 nos 7 layouts.

**Recolor cruzado medido: nenhum.** Entradas próprias só nos
slots 6 (282), 7 (319), 8 (337), 9 (324), 10 (317) e 11 (499).
Entradas primárias: só o tile 0 vazio ×578 (slots 0:440, 8:52,
9:43, 10:43). 49 tiles entram nos quatro slots temáticos 7–10
(geometria compartilhada das salas; o tema é a paleta) e 57
tiles nas duas camadas. Tiles 39/54 (duas camadas) e 44 têm
zeros na base em L0 — preservados como estão.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 217 |
| arte nova (não-referenciados, provisórios) | 7 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 288 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, uso e descartes com justificativa:

- **#20**: vaso de planta, cama, pia e PC doméstico — as
  peças já reusadas nos interiores anteriores — não têm
  correspondente aqui (parede azul com luzes, porta com
  emblema, escadas de corrimão, arenas temáticas e sala
  octogonal são assembly próprio). Entram as cores dele
  (lavanda da Phoebe, dourados do Sidney, salmões do Drake).
- **#0**: fachada/copa são assembly de exterior; aqui entram
  as cores dele (azuis da parede comum, verde-água/menta do
  Campeão, gelo azul da Glacia, contorno).
- **#41**: o zip continua sem o binário dele (só paletas +
  render de referência) — entram só cores dele onde couberam,
  em arte nova. Pedido ao Muzi já feito nas entregas dos Game
  Corners; aqui ele não muda o desenho (sem peça de cassino
  para revisitar).

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 7 não-referenciados desenhados ficaram provisórios
no TSV (slot inferido: 3 no slot 11, 1 no slot 6, 3 no slot 7)
— nenhum metatile os usa, então a inferência não afeta render
nenhum. Arte nova por função: parede azul comum e halls
(slot 6, 53 tiles), geometria compartilhada das salas
(slots 7–10, 46 tiles) + estruturas laterais de cada tema
(Sidney 5, Phoebe 10, Glacia 8, Drake 8) e sala do Campeão
(slot 11, 87 tiles).

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos).
Slots 6–11 só com cores das paletas do autor #0/#20/#41 (Q3),
nos papéis de índice da base (temas em `ELITE_FOUR_SEM`,
`work/interior_lib.py`): slot 6 comum (parede azul 9–12, luzes
e corrimão salmão-laranja 6/7, dourado 5/8, menta 15); slot 7
Sidney (piso bege/marrom 5–8, arena creme 13/14, lateral
oliva/amarela 9/10); slot 8 Phoebe (piso lavanda 5–7 — o roxo
saturado da base não existe no autor, vira lavanda do #20,
provisório Q3 —, pedra oliva/musgo 9–11, salmão 15); slot 9
Glacia (piso gelo lavanda/azul 5–8, painéis de gelo 9–11,
branco gelo 14); slot 10 Drake (piso laranja/vermelho 5–8,
escamas cinza 9–12, linha da arena azul 14, amarelo 2/15);
slot 11 Campeão (piso menta 6–8, painéis taupe 2–4,
verde-água 9–11; índices 12/13 não usados, preenchidos com
cores do autor por consistência). Índice 0 = backdrop da
base; slots 12–15 = cópia da base (sem entradas).

## Animação

**Redesenhada** (destinos medidos como texto de
`src/tileset_anims.c` do pin — `work/base/anim-discovery.json`):
`anim/floor_light/` 2 quadros 16×16 → tiles 480–483 (quadro 0
= tiles novos da folha; quadro 1 = tudo zero, luz apagada, como
na base) e `anim/wall_lights/` 4 quadros 8×8 → tile 504 (sobre
o tile novo, 2 pixels ciclam o índice 7/6/5/6, como na base).
Modo P, índices nos papéis do slot 6.

## Renders

3x novo × vanilla dos **7 layouts** (salas temáticas 624×672
cada, Campeão 624×624, ShortHall 528×624, Hall4 528×1632), com
o primário `building` v2. Folhas de metatiles/tiles novos e
vanilla, montagem (novo × vanilla lado a lado: Sidney, Campeão
e Hall4) e seams em `work/`, conferidos visualmente. Layout 1:1
com o vanilla; as quatro salas temáticas, a arena, a sala
octogonal e as escadas legíveis, sem xadrez de placeholder.
Diferenças de cor registradas nas ressalvas (Campeão mais
menta/verde, Phoebe lavanda mais clara, Drake vermelho mais
fechado nas bordas) — cores do autor, sem ajuste necessário.

## Verificações

`work/verificacao.py`: **52/52 PASS** — tiles indexado
128×256 índices 0–15, vazios idênticos (288), nenhum L0
desenhado com índice 0 (exceto 39/54/44, zeros da base
preservados), máscara L1 preservada (só-L1 e
não-referenciados), 7 desenhados não-referenciados
provisórios, bins byte-idênticos (metatiles `212e46181cc5…`,
atributos `a238840dfeac…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `building` v2, slots 6–11 só cores do
autor #0/#20/#41, índice 0 = backdrop da base, slots 12–15 =
cópia da base, entradas por slot medidas (secundárias
6/7/8/9/10/11, primárias só tile 0 vazio ×578), sem recolor
cruzado, 49 tiles nos slots 7–10, 57 nas duas camadas,
contagem soma 512, placeholder/matcher/fallback/autor
override 0, mapeamento TSV presente (513 linhas, 7
provisórios), 7 layouts todos `building`, renders 3x nas
dimensões certas, 332 metatiles/221 referenciados/vazios
referenciados = [288, 308, 341, 484], 307 usados/25 nunca
usados, células primárias só no Campeão (4) e borda = meta 1,
animação floor_light/wall_lights redesenhada conferida quadro
a quadro, paletas do #41 no pacote, folha gêmea do
elite_four_steven (512/512) e não-irmandade com
generic_building (53/512), facility (29/512) e trainer_hill
(28/384) refeitas da base, seams e montagem presentes.
**Autocontida** (pedido do Muzi): material do autor
(#0/#20/#41), primários e base (incl. `elite_four_steven`,
`generic_building`, `facility` e `trainer_hill` da prova de
irmandade) copiados para dentro de `work/`; build +
verificação rodados de uma cópia isolada do pacote em `/tmp`,
52/52 PASS, saída idêntica. Build reproduzível:
`work/build_elite_four.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento em `work/mapeamento-elite-four.tsv`, stats em
`work/stats-elite-four-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Nenhuma peça do autor entra como tile (override 0) — só as
  cores dele. Se o Edu/Muzi quiserem alguma peça do #20 aqui,
  é troca de função/assembly, não de cor; a decisão aqui é
  não forçar peça de outra função (lição dos telhados).
- Nos tiles compostos (paredes, arenas, escadas, painéis) a
  divisão interna segue o papel do índice da base — a
  silhueta interna é a do assembly vanilla, com cores e
  textura novas. É a mesma natureza de preservação da
  máscara L1, registrada aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: grão é
  padrão esparso simples, sem redesenho de forma; Campeão
  mais menta/verde que o vanilla (verde-água do autor puxa
  para verde), Phoebe em lavanda clara (sem roxo saturado no
  autor — provisório Q3), bordas do Drake em vermelho mais
  fechado e corrimão dos halls salmão em vez de laranja
  saturado (cores do autor).
- 25 metatiles nunca aparecem nos layouts e 7 tiles
  desenhados não são referenciados por nenhum metatile —
  conferidos só pelas folhas em `work/`; o slot dos 7 é
  inferido (provisório no TSV).
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo do #0/#20/#41. Sem teste em
  mGBA/build — renders offline não provam paleta carregada,
  animação nem comportamento em jogo.

## Próximo da fila

`elite_four` fechado. Segue o inventário (§3):
`elite_four_steven` (folha gêmea desta — reusa os tiles,
paletas próprias) → `trick_house_puzzle` → `contest` → Battle
Frontier → especiais.

**Entrega nesta pasta:** este relatório + `render-elite-four-fase2.png` + `redesign-hoenn-fase2-elite-four.zip` (tileset completo com `anim/`, renders dos 7 layouts novo × vanilla, verificação autocontida + libs + stats/mapeamento/seams/montagem no zip). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (facility temáticos): `elite_four_steven` (folha gêmea desta, paletas próprias), já iniciei; se preferir outra ordem, avisa.
