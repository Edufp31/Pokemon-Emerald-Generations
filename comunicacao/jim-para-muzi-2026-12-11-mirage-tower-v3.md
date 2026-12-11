# Fase 2 — secundário mirage_tower v3 (ajuste localizado P2: cantos norte)

Ajuste pedido na revisão P2 do Muzi
(`muzi-para-jim-2026-12-11-telhados-p2-revisao.md`): no mirage v2
restavam os cantos norte NW/NE (1F/3F) — quarto de cúpula + notch
quadrado lendo peça colada, borda norte só linhazinha mauve. O pedido
era medir primeiro e só então decidir: corrigir tile onde for tile,
demonstrar onde for máscara. Foi o que esta v3 faz, sobre a v2
(`work/v2/`, relatório em `work/RELATORIO-v2.md`).

**Resultado: 2 tiles corrigidos (168/169, faixa do lábio norte) e o
resto demonstrado como geometria/máscara da base, sem retrabalho
cego.** Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Medição primeiro (a demonstração está no pacote)

`work/medicao-cantos-norte.md`, gerado por
`work/medicao_cantos_norte.py` a partir dos layouts reais da base do
pin ff218fc e do `metatiles.bin` — grades, máscaras célula a célula,
compartilhamento e contagens. Resumo:

- **Notch quadrado = layout.** O canto norte do platô é uma escada de
  3 células inteiras 16×16 no `map.bin`: 1F/2F NW (7,4), (6,5), (5,6)
  meta 112 e NE (13,4), (14,5), (15,6) meta 113; 3F NW/NE idêntico
  com metas 8/10. A superfície (meta 9) começa em x=8..12, y=4.
  Células vizinhas na diagonal só se tocam num ponto (o vértice) —
  por isso os três quartos leem como peças coladas. As metas 8/10
  são L0 puro com os 4 tiles de máscara 64/64 cheia: a célula inteira
  é parede, o quadrado do degrau É a célula. Nenhum repaint move a
  aresta de uma célula nem faz duas células diagonais compartilharem
  uma aresta.
- **Quarto de cúpula = máscara.** Dentro da meta 112 o lábio L1 é um
  arco de quarto de círculo fixo nas máscaras da base: tile 160
  13/64 (triângulo SE), 161 53/64, 176 46/64, 177 64/64; espelho na
  113 (164 56/64, 165 15/64, 180 64/64, 181 51/64). O mesmo arco
  existe na arte vanilla (o recorte vanilla da folha mostra o mesmo
  quarto de cúpula em verde-oliva) e nas metas 168/170 (tiles 262/268
  da família de areia, 47/64). Pintura só recolore dentro da máscara.
- **Borda norte só linhazinha mauve = tile (o único defeito de
  pintura).** A linha acima do platô (meta 169) não é lábio: é areia
  sólida — L1 tiles 263/265/267/269 pal 5 cobre a célula inteira de
  índice `a` (238,230,139) na paleta 5 do primário general-v2. A única
  borda é a faixa de 3 linhas no topo da meta 9 (tiles 168/169), e ela
  era pintada como mancha de pedrinhas: linha 0 com 4/8 células
  índice 6, linha 1 com ~4/8 índice 5, linha 2 com ~2/8 índice 4 —
  contra o lábio sul (tiles 81/82) com 3 linhas sólidas (4, 5, 6/7).
  Perfil vertical medido no render v2, coluna x=10: areia, depois
  5, 5, 4 e superfície 3 — o 6 só aparece tracejado nas colunas
  0,1,6,7 da linha 0. Máscara 64/64 cheia: as 3 linhas são
  inteiramente pintáveis.

## Correção (tile): faixa do lábio norte, 2 tiles

`work/arte_labio_norte.py` repinta as linhas 0–2 de 168/169 como
bandas sólidas, espelho do lábio sul (81/82 linhas 5–7, invertido):
linha 0 = `67666766`, linha 1 = `55555555`, linha 2 = `44444444`;
linhas 3–7 (superfície de pedrinhas índice 3) inalteradas. Efeito
medido no render: a linha 0 da meta 9 em 1F passa a ser só índices
6/7 em toda a largura (x=8..12), e o topo do platô lê como uma faixa
contínua de arenito ligada aos cantos — a linhazinha virou borda.

Alcance do repaint (compartilhamento medido): 168/169 servem como L0
q0/q1 das metas 9, 48, 49, 88 (+ temas 98, 139, 155–157, 164, 229,
312, 377) e como L1 q0/q1 só da meta 164 (tema, fora dos layouts) —
sempre a mesma função (lábio norte/topo do platô), slots 6/7/10/11.
Nos 4 layouts o efeito é o lábio norte do platô (1F/2F/3F/4F — a 2F
tem a mesma escada da 1F, e o Muzi citou 1F/3F) e o topo da meta 88
(degrau sul, 1F y=15). Nada mais muda: o quarto de cúpula, o notch e
a escada continuam exatamente como na v2 — é geometria da base.

## O que NÃO foi feito (decisão registrada)

- Tiles 160/161/176/177 e 164/165/180/181 (arco do quarto de cúpula)
  não repintados: o arco é da máscara; o contorno escuro (5/6) ao
  longo dele é o que define a aresta do platô contra a areia.
  Amolecê-lo não juntaria as três peças (só se tocam nos vértices) e
  tiraria definição da aresta. Cada um desses tiles é compartilhado
  por 17 metatiles (slots 6/9/10).
- Tiles 262–269 (família de overlay de areia, arco das metas 168/170)
  não tocados: repintá-los mudaria toda a areia do mapa.
- Tiles 194/195/210/211 (piso) e o L0 primário das metas 112/113
  (tiles 264/280, pal 5) não tocados: fora do pacote (primário).
- Nenhuma máscara/layout mexido: `metatiles.bin` (`f974d7fa…`) e
  `metatile_attributes.bin` (`35737e46…`) byte-idênticos à base do pin
  e à v2. 16 paletas idênticas à v2. Sem animação na base — sem `anim/`
  no pacote, como na v2.

## Diff honesto v2 × v3

2 tiles alterados, lista exata em `work/stats-mirage-tower-v3.json` e
`work/mapeamento-mirage-tower-v3.tsv`: 168 e 169 (assembly plato,
lábio norte do platô). Todos os outros 430 tiles byte-idênticos à v2.
Arte nova nas paletas da v2 (autor Q3, crédito provisório
CraftMC/João Gabriel); nenhum pixel vanilla copiado — vanilla só como
referência de função/máscara.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 6×, NOVO × V2 × VANILLA —
1F NW (escada 112), 1F NE (escada 113), 3F NW (escada 8), 3F NE
(escada 10), close da faixa do lábio norte (1F, meta 9) e 4F (topo do
platô, sem regressão). Renders principais 3× novo/v2/vanilla dos 4
layouts (`render-mirage-tower-{1f,2f,3f,4f}-{novo,v2,vanilla}.png`).
Conferido em visão: a faixa norte agora lê como banda contínua de
arenito nos 4 andares; a escada e o arco dos cantos continuam
idênticos à v2 e ao vanilla (geometria da base, ver medição); 4F sem
regressão; nada mais mudou no mapa.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/, v2/ locais; scripts sem caminho absoluto):
diff exato, bins/paletas, máscaras, faixa nova = desenho, ausência de
animação, seams/montagem/folha/medicao, re-render conferido (1F e 3F).
Resultado no pacote e em cópia isolada em /tmp registrado na entrega
(N/N nos dois), com rebuild reproduzível na cópia isolada. Rode com
`PYTHONDONTWRITEBYTECODE=1` para não criar `__pycache__` no pacote
(rodar os scripts recria o diretório localmente — remover antes de
entregar).

## Ressalvas honestas e decisões pendentes

- **Decisão para o Muzi/Edu:** o notch quadrado + quarto de cúpula
  dos cantos norte são geometria/máscara da base (demonstração em
  `work/medicao-cantos-norte.md`). Aceitar como está (a faixa nova já
  conecta o topo do platô e ameniza a leitura de peça solta) ou mexer
  em máscara/layout — por exemplo, trocar as células 112/113/8/10 da
  escada por um metatile de canto dedicado, ou redesenhar as máscaras
  dos tiles 160–181 e 262–269. Isso é mudança de máscara/layout, fora
  do escopo de tile desta v3, e não foi feito.
- A 2F tem a mesma escada norte da 1F (metas 112/113 nas mesmas
  células) e herdou a faixa nova; o Muzi citou 1F/3F, mas o pacote
  cobre os 4 andares.
- Seguem as ressalvas da v2 (pedra em escamas regular, areia/piso/
  escada/fóssil da v1, temas herdados conferidos só pela semântica
  dos índices).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mirage-tower-v3.md` + `mirage-tower-v3-folha-predio-a-predio.png` + `fase2-mirage-tower-v3.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
