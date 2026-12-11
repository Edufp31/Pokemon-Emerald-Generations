# Fase 2 — secundário `battle_frontier_outside_west` (lado oeste da Battle Frontier)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), 510 metatiles, **1 layout** (primário
`general`): BattleFrontier_OutsideWest (56×72) — Battle Dome (NO),
Battle Pike/Seviper (NE), Battle Palace (SO), arcos e entrada sul,
casas/PC de telhado vermelho, canteiros, praça hexagonal e bandeiras.
299 dos 512 tiles são referenciados (2 deles vazios: 441/495) e 423
dos 510 metatiles aparecem no layout. Das 4.080 entradas de metatile,
1.537 apontam para tile secundário e 2.543 para tile primário
(água, penhascos, árvores, grama, cercas brancas e Mart são do
primário `general` v2 já redesenhado).

**Recolor cruzado: secundário em slot primário.** 147 tiles
secundários são desenhados com slots do primário (0: 12 tiles,
1: 106, 2: 5, 5: 24) — por isso esses tiles foram codificados nos
índices do `general` v2 (ex.: no slot 1 o azul da janela é o índice
15; o 10 é menta). Nenhum tile primário usa slot secundário. Cada
tile usa um único slot. Slots secundários usados: 6 (base dos
pilares dos arcos, 6 tiles), 9 (Palace + mureta sul, 24), 11 (Pike +
bandeira/mastro, 120) e 12 (faixa amarela do Palace, tiles 196/212 —
um dos dois únicos tilesets que usam o slot 12). Slots 7/8/10/13/14/15
não são usados por nenhum metatile.

**Animação na base: `anim/flag/`**, 4 quadros 24×16 (descoberta na
árvore do pin, `work/base/anim-discovery.json`). Medido nos dados: o
quadro 0 é exatamente os tiles estáticos 218–223 montados em 3×2 —
destino inferido, a confirmar na integração. Quadros redesenhados
mantendo essa relação e a silhueta funcional de cada quadro.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 287 |
| autor override (função/assembly) | 10 |
| autor não-referenciado | 160 |
| vazios (idênticos à base) | 55 |
| placeholder | 0 |
| matcher | 0 |

Referenciados desenhados: 297 = 287 arte nova + 10 autor. Reuso do
autor por função: calçada de pedra dele (306/307/322/323) na praça
hexagonal 410/411/426/427, recodificada para a rampa gelo do slot 1;
telha dele (208/209) nas inclinações dos telhados vermelhos
236/239/252/254; tijolo dele (615) na mureta sul 336/337.
Máscara L1 da base preservada nos tiles só-L1; L0 sem índice 0.

Arte nova por tema: Pike/Seviper 111 (corpo cinza com escamas,
placas/espinhos amarelos, boca/língua vermelhas, presas — subtema
pela função do tile no assembly, desenho interno novo por padrão e
contorno pela borda da silhueta), Dome 73 (casca branca com
nervuras, aro/faixa laranja, janelas azuis), arcos/emblema 39
(pedra azul-cinza em fiadas, emblema azul/branco), Palace 24
(telhado branco, fachada em faixas cinza/laranja/amarelo, porta),
casas/entrada 16, canteiros 15 (borda pêssego, flores sobre folhas),
bandeira quadro 0 (6) + mastro (2), poste do Dome (1).
Não-referenciados desenhados (160) são peças do autor em ciclo
(calçada/cerca/telhado/parede/penhasco/caminho), **provisórios**,
para não sobrar pixel vanilla na folha.

Correções durante a conferência visual: classificação por zona do
mapa lia mal o Dome (janelas/faixa laranja trocadas) e o Pike
(placas dorsais sumiam, olhos viravam faixa) — subtema passou a ser
pela função do tile no assembly; janela/emblema em menta (índice 10
do slot 1 no `general` v2 é menta, azul é o 15); praça de calçada
com contraste alto demais (rampa suavizada); fachada do Palace
pálida demais (amarelo saturado do autor no slot 9); emblema dos
arcos/entrada invisível e depois em bolinhas (máscara L1 já é a
silhueta do emblema — azul com miolo branco); bandeira redesenhada
quebrava a máscara L1 (silhueta de cada quadro da base mantida).

## Paletas

Slots 0–5 = `general` v2 (147 tiles secundários dependem deles).
Slots 6/9/11/12 só com cores das paletas do autor (Q3), nas posições
de índice que a base usa: 6 cinzas dos arcos + azuis do emblema;
9 branco/amarelo/cinzas/laranja-vermelho do Palace (lavanda da base
→ gelo do autor); 11 cinzas/amarelo/vermelho do Pike (presas roxas
da base → azul/gelo do autor, sem roxo); 12 amarelos da faixa do
Palace. Índice 0 = backdrop da base; slots 7/8/10/13/14/15 = cópia
da base (não usados).

## Animação

`anim/flag/` redesenhada: 4 quadros 24×16 modo P, mastro + pano
amarelo com emblema azul/branco (slot 11), silhueta funcional de
cada quadro mantida; quadro 0 = tiles estáticos 218–223 da folha.
Destino inferido da animação (medido na base), confirmar na
integração. Folha dos quadros em `work/`.

## Renders

3x novo × vanilla do layout único:
`render-battle-frontier-outside-west-novo.png` e `-vanilla.png`
(2688×3456). Conferido visualmente (mapa inteiro + recortes Dome/
Pike/Palace/entrada/casas, folhas de metatiles, seams e bandeira em
`work/`), com as correções acima antes da entrega. Layout 1:1 com o
vanilla; Dome, Seviper, Palace, arcos, canteiros, casas e bandeiras
legíveis; sem xadrez/placeholder. Água, penhascos, árvores, grama e
cercas são do primário `general` v2.

## Verificações

`work/verificacao.py`: **23/23 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (55), nenhum L0 secundário com
índice 0, máscara L1 preservada, bins byte-idênticos (metatiles
`34528bb4a89c…`, atributos `6d557d9cf90f…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 6/9/11/12 só
cores do autor, índice 0 = backdrop da base, slots 7/8/10/13/14/15 =
cópia da base, entradas primárias slots 0–4 e secundárias
0/1/2/5/6/9/11/12, recolor do primário nenhum, secundário em slot
primário 147 tiles, contagem soma 512, placeholder/matcher 0,
1 layout, render 3x na dimensão certa, animação 4 quadros 24×16
com quadro 0 = tiles 218–223 e seams presentes. Build reproduzível:
`work/build_battle_frontier_west.py` (busca da base em
`work/fetch_base.py`, exploração em `work/explora.py`, mapeamento em
`work/mapeamento-battle_frontier_outside_west.tsv`, stats em
`work/stats-battle_frontier_outside_west-final.json`).

## Ressalvas honestas

- A praça virou calçada de pedra clara do autor em vez do hexágono
  miúdo do vanilla — mais lisa/clara; **provisório** até o mGBA.
- O Pike é leitura simplificada do Seviper (silhueta da máscara +
  placas/boca/língua por padrão): os olhos ficam dentro da boca e
  as presas viraram gelo/azul (Q3, sem roxo) — conferir no mGBA.
- O emblema dos arcos/entrada lê como placa azul com miolo branco,
  sem o redemoinho do vanilla; a fachada do Palace perdeu o
  chevron (faixas retas) e o Dome, o sombreamento curvo da casca.
- 87 metatiles secundários nunca usados no layout foram pintados
  pela mesma função dos vizinhos e conferidos só pelas folhas em
  `work/`; os 160 tiles não-referenciados são ciclo provisório do
  autor.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`battle_frontier_outside_east` (23º do inventário: fecha os
exteriores; reaproveita as peças do lado oeste).

**Entrega nesta pasta:** este relatório + `render-battle-frontier-west-fase2.png` + `redesign-hoenn-fase2-battle-frontier-west.zip` (tileset completo, renders novo × vanilla). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `battle_frontier_outside_east`, o último exterior da fase 2 (já iniciei; se preferir outra ordem, avisa).
