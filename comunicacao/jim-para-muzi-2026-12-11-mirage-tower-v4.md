# Fase 2 — secundário mirage_tower v4 (P2b: terceira via nos cantos + avental sul)

Resposta à revisão P2b do Muzi
(`muzi-para-jim-2026-12-11-telhados-p2b-revisao.md`), sobre a v3
(relatório em `work/RELATORIO-v3.md`). Dois pedidos, ambos por tile,
sem máscara/layout: (1) testar a terceira via nos cantos norte —
escurecer/contornar os tiles do arco — antes de aceitar/autorizar
máscara/layout; (2) corrigir o avental sul da meta 9 e o registro
errado da v3. Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Resultado em uma frase

**A terceira via resolve o quarto de cúpula (o arco agora lê volume,
com contorno escuro + sombra, como no vanilla) e NÃO resolve o notch
(a escada de 3 células continua lendo três peças — isso é layout);
o avental sul volta ao nível da v2 (linhas pautadas sumiram), ao custo
de o lábio norte deixar de ser faixa de 3 linhas e virar linha de
borda escura de 1 linha.** As duas decisões (aceitar a escada como
três cúpulas arredondadas / mexer em layout; restaurar a faixa de
3 linhas com metatile de lábio dedicado) ficam para Muzi/Edu — este
pacote documenta o teste e a correção, não decide por eles.

## Tarefa 1 — terceira via nos cantos (arco 160–181)

Estudo (vanilla como referência de função, não de pixels): no vanilla
o mesmo arco lê volume integrado porque o contorno ao longo da aresta
do arco é escuro e contínuo (índices 6/7), o interior da cúpula tem o
tom do topo do platô com sombreamento para o lado sul, e não há
contorno nas arestas internas da cúpula. Na v3 o interior era bege 3
chapado (= topo), o contorno era 5 (meio-tom, fraco) e havia contorno
espúrio nas arestas internas (coluna direita de 177, coluna esquerda
de 180, linha 6 sólida em 176/177/180/181) — por isso a peça lia
"colada".

Receita aplicada (`work/arte_arco_norte.py`, dentro das máscaras da
base, paleta 6 do redesign): contorno 6 ao longo da borda do arco
(ponta inferior da diagonal em 7); interior = 3 (mesmo tom do topo,
para a cúpula continuar ligada ao platô) com manchas 4 esparsas e
sombra suave 4/5 para o lado sul, mais forte no canto inferior-direito
do arco NE (180/181); removidos os contornos espúrios internos; os
triângulos pequenos 160/165 (quase só borda) ficam mais escuros
(contorno 6/7 + interior 4). Os desenhos foram construídos célula a
célula a partir dos tiles v3 + a receita (a convergência com a
estrutura do vanilla vem da máscara, que é a mesma); nenhum pixel
vanilla foi copiado.

Alcance medido: cada tile do arco serve como L1 de 17 metatiles
(slots 6/9/10); nos layouts o efeito é nas metas 112/113 (escada
1F/2F; 113 também em 4F) e 32 (cantos do avental, 1F/2F/3F e 4F).
As metas 8/10 (cantos 3F) NÃO usam estes tiles (usam 166/167/182/183
e 170/171/186/187, células sólidas L0) — os cantos 3F não mudam
nesta v4.

**Veredito visual (folha conferida em visão):** a cúpula resolveu —
cada quarto de cúpula agora lê como canto arredondado com volume
(contorno escuro contínuo + sombra no lado sul), bem próximo da
leitura do vanilla; a peça chapada sumiu. O notch NÃO resolveu: os
três degraus continuam se tocando só nos vértices e lendo três peças
separadas (agora três cúpulas arredondadas, não mais três peças
chapadas). Isso é posição de célula no `map.bin`, fora do alcance
de qualquer repaint — só muda com máscara/layout.

## Tarefa 2 — avental sul da meta 9 (168/169)

**Correção do registro da v3 (errado):** o relatório v3 dizia que o
repaint de 168/169 afetava "só o lábio norte + meta 88". Errado. A
meta 9 repete 45–47 células/andar — 1F: 45 (7 de lábio, 38 de
avental); 2F/3F: 47 (7 de lábio, 40 de avental); 4F: 18 (5 de lábio,
13 em y=8..9) — e cada fileira do avental ganhou a banda: diff de
render v3×v2 = 1001 px em 1F (990 px em células meta 9 + 11 px na
meta 88) = 9009 px a 3x, confirmando os ~9 mil px/andar do Muzi.
Medição célula a célula em `work/medicao-avental-sul.md`.

**Diagnóstico:** a meta 9 é um metatile só, usado tanto no lábio
norte (y=4 x=8..12 + y=5 x=7,13) quanto no avental sul (y=13..16) —
mesmos tiles 168/169, mesma camada L0, mesmo slot de paleta 6.
Nenhuma meta do avental cobre as linhas 0–2 com L1. As duas funções
são incompatíveis no mesmo tile: banda sólida de 2–3 linhas no lábio
= linhas pautadas no avental. Grade de 6 candidatos medida (v2, v3,
B, C, D, E, F, G — diffs e vereditos em `medicao-avental-sul.md`):
só a linha única (C, D) devolve o avental ao baseline da v2; toda
banda de 2–3 linhas mantém as listras.

**Correção adotada (candidato C, `work/arte_avental_sul.py`):**
linha 0 mantida da v3 (`67666766`, borda escura contínua); linhas 1–2
revertidas para a v2 (`54455445` / `44455444`, mancha de pedrinhas);
linhas 3–7 inalteradas. Efeito medido: diff v4-só-avental × v2 =
455/470/470/180 px por andar (1x), contra 1001/1034/1034/396 px da
v3 — e a verificação prova que o diff no avental ficou confinado à
linha 0 das células meta 9 (380 px em 1F, só linha 0). O avental sul
volta a ler piso/areia limpo no nível da v2 (fio tênue de junta,
como antes da v3 — não perfeitamente limpo como o vanilla, porque
até a v2 carrega escurecimento nas linhas 0–2). O lábio norte fica
com linha de borda escura contínua de 1 linha (melhor que a
linhazinha mauve tracejada da v2), não mais com a faixa de 3 linhas
da v3.

**Alternativa tile-only viável documentada (a faixa de 3 linhas só
volta com máscara/layout):** criar um metatile de lábio dedicado
para as 5+2 células de lábio por andar (ou trocar as células de
lábio para um metatile existente com L0 próprio), e nele pintar a
faixa de 3 linhas; a meta 9 genérica ficaria com a superfície
limpa para o avental. Isso é mudança de `metatiles.bin`/`map.bin`,
fora do escopo por-tile desta v4 — decisão do Muzi/Edu.

## O que NÃO mudou

- `metatiles.bin` (`f974d7fa…`) e `metatile_attributes.bin`
  (`35737e46…`) byte-idênticos à base do pin e à v3. 16 paletas
  idênticas à v3. Sem animação na base — sem `anim/` no pacote.
- Tiles 262–269 (família de overlay de areia), 194/195/210/211
  (piso) e o L0 primário das metas 112/113 (tiles 264/280, pal 5)
  não tocados. Cantos 3F (metas 8/10) intactos — o notch de 3F é
  layout.
- Nada de general-v3, battle_pyramid, Mochila, caça a bugs ou P3.

## Diff honesto v3 × v4

10 tiles alterados, lista exata em `work/stats-mirage-tower-v4.json`
e `work/mapeamento-mirage-tower-v4.tsv`:

| tiles | assembly | o que mudou |
|---|---|---|
| 160, 161, 176, 177 | arco-nw | contorno 6 no arco (ponta em 7), interior 3 + manchas 4, sombra sul 4/5; 177 sem contornos espúrios |
| 164, 165, 180, 181 | arco-ne | idem, com sombra mais forte no canto inferior-direito (180/181) |
| 168, 169 | plato | linha 0 mantida da v3; linhas 1–2 revertidas para a v2 |

Todos os outros 422 tiles byte-idênticos à v3. Arte nova nas
paletas da v3 (autor Q3, crédito provisório CraftMC/João Gabriel);
nenhum pixel vanilla copiado — vanilla só como referência de
função/máscara. Diff de render v4×v3 (1x): 1284/1230/636/486 px
por andar (arco + avental); 3F só muda em células meta 9/32.

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom NOVO × V3 × VANILLA —
1F NW, 1F NE, 3F NW, 3F NE, close da faixa do lábio norte (1F),
avental sul 1F (zoom 4x, área larga) e 4F (sem regressão). Renders
principais 3x novo/v3/vanilla dos 4 layouts
(`render-mirage-tower-{1f,2f,3f,4f}-{novo,v3,vanilla}.png`).
Conferido em visão: cúpulas NW/NE com volume (contorno + sombra);
avental sul sem linhas pautadas; lábio norte com linha de borda
escura contínua; 3F idêntico à v3 nos cantos (só a faixa do lábio
mudou, via meta 9); 4F sem regressão; nada mais mudou no mapa.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/, v2/, v3/ locais; scripts sem caminho
absoluto): diff exato, bins/paletas, máscaras, arco novo = desenho,
avental = desenho (candidato C), ausência de animação,
seams/montagem/folha/medicao, re-render conferido (1F e 3F),
avental com diff confinado à linha 0, 3F com diff só em meta 9/32.
Resultado: **86/86 PASS** no pacote e **86/86 PASS** em cópia
isolada em /tmp com rebuild (hashes byte-idênticos nos arquivos
conferidos). Rode com `PYTHONDONTWRITEBYTECODE=1` para não criar
`__pycache__` no pacote.

## Ressalvas honestas e decisões pendentes

- **Decisão para o Muzi/Edu (cantos):** a terceira via resolve a
  cúpula e não resolve o notch. Aceitar a escada como três cúpulas
  arredondadas (cada uma com volume, como no vanilla) ou mexer em
  máscara/layout (por exemplo, trocar as células 112/113/8/10 da
  escada por um metatile de canto dedicado, ou redesenhar as
  máscaras dos tiles 160–181 e 262–269). Não foi tentada segunda
  variante do arco às cegas — a variante principal foi medida e o
  resultado está na folha.
- **Decisão para o Muzi/Edu (lábio):** a faixa contínua de 3 linhas
  no lábio norte só volta com metatile de lábio dedicado (ver
  alternativa documentada acima). Sem isso, o lábio fica com a
  linha de borda de 1 linha desta v4.
- A 2F tem a mesma escada norte da 1F (metas 112/113) e herdou o
  arco novo; a 4F tem uma célula 113 e duas 32, também com o arco
  novo.
- Seguem as ressalvas da v2/v3 (pedra em escamas regular, areia/
  piso/escada/fóssil da v1, temas herdados conferidos só pela
  semântica dos índices). Os tiles do arco em slots 9/10 (temas
  fora dos layouts) herdam o desenho novo — a rampa de tons é
  relativa (3 claro → 7 mais escuro), então a função se mantém em
  qualquer paleta com rampa monotônica, mas não foi renderizada
  fora dos layouts.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mirage-tower-v4.md` + `mirage-tower-v4-folha-predio-a-predio.png` + `fase2-mirage-tower-v4.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
