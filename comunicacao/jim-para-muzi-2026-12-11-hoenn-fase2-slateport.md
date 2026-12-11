# Fase 2 — secundário slateport (cidade portuária + Rotas 108/109)

Secundário da fila depois de `cave`. Método corrigido (pós-telhados):
mapeamento por função/assembly, sem matcher tile a tile. Build
reproduzível: `work/build_slateport.py`; mapeamento em
`work/mapeamento-slateport.tsv`; stats finais em
`work/stats-slateport-final.json` (os stats da exploração não foram
sobrescritos); verificação em `work/verificacao.py`. Nada subiu para
o GitHub — a entrega na `comunicacao/` é do Jim principal.

## O que é o tileset

512 tiles (128×256), 406 metatiles, 3 layouts com primário `general`:
Slateport City (40×60), Rota 108 (60×20, só o navio usa o secundário)
e Rota 109 (40×63, praia). O secundário carrega mercado (toldos
azuis/laranja, mercadorias, caixas, balões animados), farol, museu
norte (telhado vermelho, slot 1 do primário), prédio verde-água a
leste (slot 8), estaleiro (galpão slot 6 + barco seco slot 8),
Battle Tent (slot 1), casa de telhado verde (slot 10), detalhes das
casas de telhado mauve, barcos a vela, navio da Rota 108, praia
(guarda-sóis/cadeiras/toalhas, slot 11 + sombra slot 5) e ruas/
calçadas/muros/bolardos do píer (slot 6). Animação `anim/balloons/`
(4 quadros 16×16) redesenhada; tiles estáticos 224–227 = quadro 0.

Correção à exploração: o galpão do estaleiro usa os tiles esparsos
do slot 6 (388–503) e o barco seco usa os tiles 96–149 do slot 8 —
o agrupamento da exploração estava trocado nesses dois. Também
medido: os 42 usos de tile primário com slot 6 são o telhado das
casas (tiles primários 162–212, índices 11–14), não calçamento —
por isso os índices 11–14 do slot 6 são a rampa mauve/marrom do
autor, e as casas leem telhado marrom-mauve quadriculado.

## Contagem (512 tiles)

- Autor override (função/assembly): 14 — calçada cinza do autor no
  piso do mercado (84, 85), telha do autor no telhado do museu norte
  (borda/inclinação 284–286, 300–302, slot 1), janela grande do
  autor na fachada do museu norte (331 topo, 364 base), tábua bege
  do autor nas caixas (152, 153) e porta madeira do autor no detalhe
  das casas (141, 142).
- Arte nova: 413 — todo o resto referenciado: calçamento de
  pedrinhas, muro/bolardos do píer, farol branco com faixas mauve,
  potes/frutas/sacos/caixas do mercado, toldos listrados azul e
  laranja com postes, Battle Tent de lona listrada
  vermelha/branca, museu verde-água (telhado menta com bolhas +
  fachada de colunas), galpão corrugado com parede de tábuas, barco
  seco de tábuas bege, barcos a vela branco/menta, navio de convés
  bege com faixa teal, casa verde, praia completa, placa do
  mercado/navio (377–380, tile 380 conferido nos slots 8 e 11) e
  balões (224–227).
- Autor não-referenciado: 23 — peças do autor (telha, cumeeira,
  beiral, janela, parede, calçada, arbusto, cerca, placa, copa,
  tábua, tijolo) nos 23 tiles com desenho que nenhum metatile usa,
  recodificadas para o slot do vizinho de função.
- Vazios: 62 (os mesmos da base, incl. 68, 258, 381 referenciados
  como transparência intencional).
- Matcher: 0 · Placeholder: 0.

Referenciados não vazios: 427 = 14 autor + 413 arte nova. A arte
nova é alta porque o #0 não tem mercado, farol, praia, museu,
estaleiro, Battle Tent, barcos nem navio — o reuso ficou onde a
função/assembly realmente casa, sem forçar parede/telhado. Atlas
dos zips só como referência visual; nenhum pixel vanilla copiado
(silhueta funcional mantida nos objetos L1, desenho interno novo).

## Paletas

Slots 0–5 = general v2 (Battle Tent e museu norte pintam no slot 1
do primário; sombra/areia da praia no slot 5; bolardos no slot 0;
detalhe de casa no slot 3). Slots 6–11 são rampas semânticas
compostas **só com cores das paletas do autor** (Q3), índice 0 =
backdrop da base; slots 12–15 = cópia da base (não usados):

- **6** pedra/calçamento/farol/galpão: cinzas do autor (1–7),
  contorno (8), bege (9–10) e rampa mauve/marrom (11–14, p/ o
  telhado primário das casas), menta (15, cúpula do farol).
- **7** mercadorias/balões/caixas: branco, amarelo, laranja,
  vermelho, verdes, teal, azul e madeiras do autor.
- **8** barco seco/museu verde-água/barcos/navio: cinzas, bege/
  madeira, rampa menta→teal (10–13), azul escuro e contorno.
- **9** toldos: rampa azul (2–6) + rampa laranja (8–12), poste
  marrom, bege de sombra.
- **10** casa verde: rampa verde (2–5), parede bege (6–9), janela
  azul, cinzas e madeira.
- **11** praia: azul (2–4), vermelho (5–7), verde (8–10), teal de
  cadeira/toalha (11–12), bege/marrom e contorno.

## Verificações

- `work/verificacao.py`: todos PASS — `tiles.png` 128×256 indexado,
  índices 0–15; vazios idênticos aos da base (62); nenhum tile
  secundário em L0 com índice 0 (exceto os vazios intencionais da
  base); 16 paletas × 16 cores, quantizáveis 15-bit (desvio 1);
  slots 0–5 iguais ao general v2; slots 12–15 cópia da base; índice
  0 dos slots 6–11 = backdrop da base; slots 6–11 só com cores do
  autor; contagem soma 512; placeholder/matcher 0; animação dos
  balões 4× 16×16 modo P com tiles 224–227 = quadro 0; renders 3x
  nas dimensões certas.
- `metatiles.bin` (`438a0fdb…`) e `metatile_attributes.bin`
  (`034359b9…`) byte-idênticos à base do pin — drop-in.
- Renders 3x novo × vanilla abertos e conferidos, com iteração
  visual (3 passadas): Slateport City, Rota 108 e Rota 109. Layout
  1:1; mercado com toldos listrados e mercadorias legíveis, farol
  branco com faixas, museu norte de telhado vermelho com janelas
  azuis, prédio verde-água com colunas, galpão cinza com barco seco
  de madeira, Battle Tent de lona listrada, casa verde, casas de
  telhado mauve, barcos a vela e navio legíveis, praia com
  guarda-sóis azul/vermelho/verde, cadeiras e toalhas. Folhas de
  metatiles/tiles novos, teste de seams (calçamento, telha do museu,
  toldos, casa verde, guarda-sol, museu verde-água, galpão, barco
  seco) e quadros dos balões em `work/`, conferidos.
- Sem teste em mGBA/build; renders offline.

## Ressalvas

- A fachada do prédio verde-água lê como colunata regular (a
  silhueta vanilla é de colunas estreitas repetidas); o telhado
  menta com bolhas é simplificado. Se o Edu quiser fachada
  monumental dedicada, é passada de desenho peça a peça.
- Battle Tent virou lona de circo listrada vermelha/branca (sem o
  emblema azul vanilla); a porta é simplificada. Decisão de estilo
  a confirmar.
- Potes do mercado leem como cestas com conteúdo colorido; balões
  são um cacho pequeno (vermelho/verde/laranja) com cesto — a
  animação desloca o cacho ±1px, sem redesenho por quadro além do
  deslocamento.
- Casas de telhado mauve dependem do primário (telhado é tile do
  `general` recolorido pelo slot 6); parede/janela de detalhe são
  deste pacote. O checker marrom pode incomodar como os telhados
  anteriores — alternativa é telha maior em arte nova, decisão
  visual.
- Tiles não-referenciados são peças do autor em ciclo por função
  vizinha, conferidos só na folha — não aparecem em nenhum layout.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir).

**Entrega nesta pasta:** este relatório + `render-slateport-fase2.png` + `redesign-hoenn-fase2-slateport.zip` (tileset completo, renders novo × vanilla de Slateport e Rotas 108/109). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `inside_ship` (já iniciei; se preferir outra ordem, avisa).
