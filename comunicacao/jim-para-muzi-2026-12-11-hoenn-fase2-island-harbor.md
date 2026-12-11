# Fase 2 — secundário `island_harbor` (porto das ilhas de evento)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), 470 metatiles, **1 layout** (primário
`general`): IslandHarbor (17×13), o porto de onde se parte para
Birth Island/Faraway Island. Só 56 dos 512 tiles são referenciados
por algum metatile e só 30 dos 470 metatiles aparecem no layout.
Medido no pin: **445 dos 512 tiles são idênticos aos do `facility`**
— a folha é o repertório de facility com 67 tiles próprios (18
deles referenciados: piso, cerca inferior, laterais da rampa). Dos
3.760 registros de metatile, 3.330 apontam para tile primário
(quase tudo o tile 0 vazio, slot 0) e 430 para tile secundário.

**Recolor cruzado: nenhum.** Nenhum tile primário aparece em slot
secundário e nenhum tile secundário em slot primário (verificado).
Água, borda marrom do cais e postes sobre a água são do primário
`general` v2 já redesenhado (slots 3/4).

Slots secundários usados: 6 fachada/balaustrada, 7 rampa de
embarque/cerca inferior, 8 piso menta + parede cinza, 9 janelas/
postes, 11 fundo escuro (tile 1 sólido, fileira do topo). Slots
10/12–15 não são usados por nenhum metatile.

**Animação na base: nenhuma** (descoberta na árvore do pin,
`work/base/anim-discovery.json`: 0 blobs em `anim/`), portanto
sem pasta `anim/` no pacote.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 44 |
| autor override (função/assembly) | 12 |
| autor não-referenciado | 364 |
| vazios (idênticos à base) | 92 |
| placeholder | 0 |
| matcher | 0 |

Referenciados: 56 = 44 arte nova + 12 autor. Reuso do autor por
função: calçada de pedra cinza dele (306/307 topo, 322/323 base)
como piso do cais 38/39/54/55, recodificada para a rampa menta do
slot 8; cerca cinza de metal dele (14/30 reta, 15/31 canto) na
borda inferior 40–42/56–58 e poste vertical 47 nos postes laterais
173/175, recodificada para a rampa menta do slot 7/6. Máscara L1
da base preservada nos tiles só-L1; L0 sem índice 0.

Arte nova por tema: balaustrada 12 (corrimão, balaústres, cantos),
portal/pilares 9 + cornija 3 + abertura 1 + degraus 1, rampa de
embarque 6 + laterais 2, parede da fachada 4 (cornija/meio/rodapé),
janelas de vidro 4 (metade superior/inferior do assembly 16×16,
brilho diagonal), postes de canto 2, fundo escuro 1. Silhueta
funcional (máscara L1) mantida; desenho interno novo por padrão.
Não-referenciados desenhados (364, repertório `facility` que nenhum
metatile usa) são peças do autor em ciclo (calçada/cerca/telhado/
parede/penhasco/caminho), **provisórios**, para não sobrar pixel
vanilla na folha — quando o `facility` for redesenhado, esta folha
não precisa acompanhar, pois nenhum metatile daqui os usa.

Correções durante a conferência visual: tiles fora de assembly
pegavam coordenada vertical absoluta e viravam faixa sólida escura
(fachada/balaustrada) — coordenadas locais; linha escura no meio da
fachada (tile 284 é parede do meio, não rodapé); abertura do portal
com listras verdes (sólida escura + degraus); balaustrada sem
contraste (balaústre branco, vão escuro); rampa verde demais
(rampa menta suave, faixa antiderrapante só na base); piso menta
chapado (rampa de luminância invertida nas lajes do autor).

## Paletas

Slots 0–5 = `general` v2. Slots 6/7/8/9/11 só com cores das
paletas do autor (Q3), índices semânticos compartilhados (1 branco,
2 gelo, 3–5 cinzas, 6–9 mentas, 10–13 rampas por slot, 14 vidro
azul, 15 quase preto): 6 cinza de fachada/balaustrada, 7 menta da
rampa/cerca, 8 parede cinza (3–5) + piso menta (6–9), 9 moldura
cinza + vidro azul (14/15), 11 fundo quase preto. Índice 0 =
backdrop da base; slots 10/12–15 = cópia da base (não usados).

## Renders

3x novo × vanilla do layout único: `render-island-harbor-novo.png`
e `-vanilla.png` (816×624). Conferido visualmente (mapa novo ×
vanilla, folha de metatiles novos 0, seams e recorte da fachada em
`work/`), com as correções acima antes da entrega. Layout 1:1 com
o vanilla; fachada com janelas, portal central com degraus, piso de
lajes menta, balaustrada, rampa de embarque e cerca inferior
legíveis; sem xadrez/placeholder. A água pontilhada e a borda
marrom do cais são do primário `general` v2.

## Verificações

`work/verificacao.py`: **22/22 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (92), nenhum L0 secundário com
índice 0, máscara L1 preservada, bins byte-idênticos (metatiles
`03b1e9071f98…`, atributos `4631a3c1d502…`), 16 paletas
quantizáveis 15-bit, slots 0–5 = general v2, slots 6/7/8/9/11 só
cores do autor, índice 0 = backdrop da base, slots 10/12–15 =
cópia da base, entradas primárias slots 0/1/3/4 e secundárias
6/7/8/9/11, recolor cruzado nenhum, contagem soma 512,
placeholder/matcher 0, 1 layout, render 3x na dimensão certa, sem
animação na base e seams presentes. Build reproduzível:
`work/build_island_harbor.py` (busca da base em
`work/fetch_base.py`, exploração em `work/explora.py`, mapeamento em
`work/mapeamento-island_harbor.tsv`, stats em
`work/stats-island_harbor-final.json`).

## Ressalvas honestas

- O piso virou lajes grandes de calçada menta (peça do autor)
  em vez do losango miúdo do vanilla — leitura de cais pavimentado,
  mais liso/claro; **provisório** até o mGBA. Idem a fachada, mais
  clara e "painel de metal" que o cinza escuro da base, e a rampa
  de embarque menta em vez do verde-oliva.
- A abertura do portal lê como retângulo preto com degraus — o vão
  é um único tile repetido (297), sem profundidade desenhável no
  assembly; os pilares laterais são estreitos por construção.
- 440 metatiles secundários nunca usados no layout (repertório
  `facility`) foram pintados pela mesma função dos vizinhos quando
  referenciados e conferidos só pelas folhas em `work/`; os 364
  tiles não-referenciados são ciclo provisório do autor.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

## Próximo da fila

`battle_frontier_outside_west` (22º do inventário: pós-jogo,
fachadas das instalações da Frontier).

**Entrega nesta pasta:** este relatório + `render-island-harbor-fase2.png` + `redesign-hoenn-fase2-island-harbor.zip` (tileset completo, renders novo × vanilla). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `battle_frontier_outside_west` (já iniciei; se preferir outra ordem, avisa).
