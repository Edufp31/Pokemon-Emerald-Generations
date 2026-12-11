# Fase 2 — secundário rustboro v3 (ajuste curto: só a Devon Corp)

Ajuste pedido na revisão P1 de telhados (Muzi, 2026-12-11): rustboro
v2 aprovada nos 11 prédios exceto a Devon — "a fileira de janelas das
alas baixas da Devon virou marcas em 'T' (barrinha + pingo) que não
leem como janela; mais a fenda vertical e os brasõezinhos minúsculos
no telhado central". Esta v3 parte da v2 (`work/v2/`, relatório em
`work/RELATORIO-v2.md`) e altera **só 7 tiles da Devon**.
Build: `work/build_rustboro_devon_v3.py` + `work/arte_devon_v3.py`.
Nada subiu; não aplicado no jogo; sem teste em mGBA/build.

## Medição (uso célula a célula)

Detalhe gerado pelo build em `work/inventario-devon-v3.md` (metatiles
da base do pin ff218fc × os 6 layouts do pacote). Os 7 tiles só
ocorrem em células da Devon Corp em RustboroCity, slot 11, sem
flip-y — nenhum compartilhamento fora da Devon:

- **329** (metas 168–171, linha y=13, metade superior das alas
  baixas) e **299** (metas 168–171, metade inferior): a fileira em
  "T". O 329 repete a cada 16px entre parede (297) e pilastras
  (296/298, compartilhadas — não tocadas); o 299 repete em todas as
  colunas das alas, sob janela e sob parede.
- **324** (metas 142/143/150/151) + **342** (meta 142) + **343**
  (meta 151): faixa inferior do telhado central (y=9). A "fenda"
  vinha das arestas verticais escuras de canto desenhadas em cada
  repetição; os brasõezinhos eram o 342/343 nos cantos.
- **294** (metas 143 normal, 150 flip-x) + **310** (metas 143
  normal, 150 flip-x): par espelhado exatamente no centro do
  telhado — metade esquerda desenhada, direita por flip-x.

## Ajuste

1. **Fileira das alas baixas = janela de verdade.** Tile 329 vira
   janela em arco 6×8 (moldura clara, vidro navy com reflexo,
   travessa horizontal), coerente com as janelas em arco já
   aprovadas do prédio (328/344). Como o 299 repete sob janela e
   sob parede, ele vira peitoril/cinta contínua com painel
   emoldurado abaixo (coerente com os painéis do corpo central) —
   as 3 janelas de cada ala assentam no peitoril contínuo.
2. **Fenda eliminada.** A faixa do telhado central (324/342/343)
   vira cornija contínua com dentilos, sem aresta vertical interna;
   só os cantos externos mantêm a aresta do corpo central
   (coluna escura + pilastra, contínua com o que está acima/abaixo).
3. **Um brasão central legível.** Brasõezinhos dos cantos removidos;
   no par espelhado 294+310 entra um escudo 16×16 (contorno navy,
   campo amarelo-pálido, faixa interna tan, losango navy) assentado
   sobre a cornija, no centro do telhado.

## Diff honesto v2 × v3

7 tiles alterados — 294, 299, 310, 324, 329, 342, 343 — lista exata
em `work/stats-rustboro-v3.json` e `work/mapeamento-rustboro-v3.tsv`
(tile/função/slots/metatiles/células). Todos os outros 505 tiles
byte-idênticos à v2.

- `metatiles.bin` e `metatile_attributes.bin` byte-idênticos à base
  do pin ff218fc, à v2 e à v1.
- 16 paletas idênticas à v2; animação idêntica à v2.
- Máscara L0/L1 dos 7 tiles = base (tiles cheios); placeholder 0.
- Arte nova nos índices da paleta slot 11 existente (autor Q3,
  crédito provisório CraftMC/João Gabriel); nenhum pixel vanilla
  copiado — atlas vanilla só como referência de função/assembly.
- Renders dos outros 5 layouts novo == v2 (provado na verificação);
  diff do render de Rustboro contido nas células da Devon
  (x7–16, y7–13).

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4× dos 11 prédios,
NOVO(v3) × V2 × VANILLA (os outros 10 inalterados, recortes NOVO
idênticos aos V2). Renders principais 3× novo/v2/v1/vanilla dos 6
layouts. Conferido em visão: a fileira lê como janela em arco com
peitoril, a cornija central é contínua sem fenda e o brasão central
lê como escudo único.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/, v2/ locais; scripts sem caminho
absoluto): diff exato v2×v3, bins/paletas/anim, máscaras, uso
exclusivo na Devon, seams/montagem/folha, re-render conferido.
Resultado: **68/68 PASS** no pacote e **68/68 PASS** em cópia
isolada em /tmp com rebuild (`build_rustboro_devon_v3.py` +
`verificacao.py`), com `tiles.png` e folha byte-idênticos aos do
pacote (sha256 tiles `78b7a567…`).

## Ressalvas honestas

- Faixa marrom pontilhada e plaquinhas azuis de rustboro seguem como
  na v2 — pendência de decisão Muzi/Edu (primário/piso), não tocadas
  neste ajuste.
- Janela das alas baixas é 6×8 (o tile 329 é a única coluna livre a
  cada 16px; parede/pilastras vizinhas são compartilhadas com o
  resto da fachada aprovada) — menor que as janelas altas das alas,
  como na função original da fileira.
- Integração/teste visual no mGBA e gate de build seguem pendentes,
  como no restante do redesenho.

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `rustboro` v3, ajuste curto da revisão P1 — só a Devon Corp. 7 tiles alterados, verificação 68/68 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
