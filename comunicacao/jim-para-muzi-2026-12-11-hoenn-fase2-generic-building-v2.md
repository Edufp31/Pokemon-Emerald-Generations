# Fase 2 — secundário `generic_building` v2 (correção da escada)

Redesenho de Hoenn 1.9.x. **Correção cirúrgica sobre a v1**
(`fase2-generic-building`, intacta): só a escada dos flats, pedido do
Muzi na revisão dos interiores (2026-12-11, item 1) — os metatiles
304/11/25/354 renderizavam como retângulos rosa pálidos vazios, a
escada não lia. Afeta 9 layouts: Rustboro Flat1 1F/2F, Flat2
1F/2F/3F, Route110 Trick House End, Lilycove Cove Lily Motel 1F/2F e
Mossdeep Game Corner B1F. Nada sobe para o GitHub por aqui — entrega
na `comunicacao/` é do Jim. O resto do pacote (linguagem de interior,
contagem, paletas, ressalvas da v1) continua valendo como no
RELATORIO.md da v1.

## Medição (conferida no código, base pin `ff218fc`)

- Meta 304 tiles L0: 192,193,208,209 · meta 11: 18,19,34,35 ·
  meta 25: 51,51,66,67 · meta 354: 195,193,211,209. Todos slot 6,
  só L0 (L1 vazio).
- Tiles exclusivos da escada: 18,19,34,35,66,67 (metas 11/25),
  193,209 (304/354), 195,211 (354 + meta 306).
- Tiles **compartilhados**: 51 (metas 3,25,97,297,446,447,454,455 —
  na base sólido índice 1, fundo escuro atrás de objetos/parede) e
  192/208 (muitos metas de balcão/parede amarela: 158,159,296,298,
  305,306,311,312,320–386 etc.; na base 192 é sólido índice 6
  amarelo, 208 é listrado 1/2/3/7/8).
- Na v1 esses 13 tiles tinham sido pintados como parede creme /
  rodapé / balcão amarelo — daí o rosa pálido vazio no lugar da
  escada.

## Correção — repintura por papel do índice da base

Como o tile é compartilhado, não dá para redesenhar a escada isolada:
a correção preserva a **divisão interna/assembly** de cada tile da
base e recoloca cada índice vanilla no índice semântico equivalente
do slot 6 novo (função/leitura do vanilla, nenhum pixel da Nintendo
copiado — o que se mantém é a partição funcional, nas cores do autor
já definidas na v1):

| índice vanilla (slot 6) | papel | índice novo | cor nova (slot 6) |
|---:|---|---:|---|
| 1 | vão escuro | 1 | ardósia (65,74,106) |
| 8 | borda oliva escura do degrau | 5 | (172,148,74) |
| 5 | oliva-amarelo | 6 | (197,172,106) |
| 6 | amarelo vivo (degrau/tampo) | 11 | amarelo-laranja (255,197,115) |
| 7 | sombra oliva | 12 | (156,123,98) |
| 2 | cinza | 2 | (148,164,180) |
| 3 | cinza claro | 3 | (197,205,213) |

Tiles repintados (13, nenhum outro muda): **18, 19, 34, 35, 51, 66,
67, 192, 193, 195, 208, 209, 211**. Paletas não mudam. Script
reproduzível a partir da v1: `work/correcao_v2.py` (lê o tiles.png da
v1, troca só os 13, rerenderiza os `-novo`, atualiza o TSV e gera as
stats). Função dos 13 atualizada em
`work/mapeamento-generic_building.tsv`.

## Prova do diff mínimo

`work/stats-correcao-v2.json` + checks novos na verificação:

- Tiles alterados v1×v2 = exatamente os 13 acima; 499 tiles
  idênticos. `tiles.png` modo P 128×256, paleta embutida idêntica à
  da v1 (sha256 v1 `81069a476c29…`, v2 `af18b11fc8bb…`).
- 16 paletas byte-idênticas à v1 (hash por arquivo nas stats).
- `metatiles.bin` (`c34014462397…`) e `metatile_attributes.bin`
  (`eb3e942c0137…`) byte-idênticos à v1 e à base — drop-in igual.
- Renders vanilla copiados sem alteração (byte-idênticos).

## Renders

Os 8 renders `-novo` 3x foram rerenderizados; 3 mudaram de fato
(flat2-2f, cove-lily-motel-1f, fortree-house1 — os demais saíram
byte-idênticos aos da v1). Conferidos visualmente:
`render-rustboro-flat2-2f-novo.png` (as duas escadas do flat: vão
escuro com degraus amarelos legíveis; balcão do canto inferior
direito com tampo amarelo-laranja e frente listrada, sem quebra) e
`render-cove-lily-motel-1f-novo.png` (escada no canto superior
esquerdo, vão escuro + degraus amarelos). Fortree mudou só nos
cantos escuros (tile 51).

## Verificações

`work/verificacao.py`: **46/46 PASS** — os 39 checks da v1 mais 7
novos da v2 (diff só nos 13 tiles, 13 tiles = base repintada por
papel, paleta embutida = v1, paletas = v1, bins = v1, stats
conferem, script presente). Libs `lib2.py`/`interior_lib.py`
incluídas em `work/`, como pedido.

## Ressalvas honestas

- **Efeito nos compartilhados**: 51 vira fundo escuro sólido
  ardósia (antes parede creme) onde aparece atrás de
  objetos/parede (metas 3,97,297,446,447,454,455) — é a leitura do
  vanilla, mas escurece esses fundos. 192 vira tampo
  amarelo-laranja sólido e 208 frente listrada cinza/ardósia nos
  metas de balcão/parede amarela (158,159,296,298,305,306,311,312,
  320–386): o balcão/parede amarela fica mais saturado e chapado
  que na v1 (no flat, a faixa superior da parede fica laranja).
  Coerente com a escada e com a função vanilla, mas é a mudança
  visual colateral a aprovar.
- A escada mantém exatamente a geometria funcional da base
  (partição por índice); não é um desenho novo de degraus — se o
  Edu/Muzi quiserem degraus com sombreamento próprio, é outra
  passada, e ela teria de respeitar os tiles compartilhados.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.
