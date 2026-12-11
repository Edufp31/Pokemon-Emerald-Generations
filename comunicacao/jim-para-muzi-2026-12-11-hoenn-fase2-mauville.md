# Fase 2 — secundário `mauville` (Mauville, Verdanturf, Rotas 110/111/117/118)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles, 510 metatiles, 7 layouts (todos com primário `general`):
MauvilleCity 40×20, VerdanturfTown 20×20, Route110 40×100,
Route111 40×140, Route117 60×20, Route118 80×20 e
Route111_NoMirageTower 40×140 (render não gerado: mesmo tileset,
diferença é só a Mirage Tower ausente). Conteúdo: casas de Mauville
(telhado rosa/parede amarela), loja de bicicletas com bicicletas
estacionadas, Game Corner, Contest Hall e casas de telhado verde de
Verdanturf, canteiros de flores animados, ciclovia elevada da Rota
110, deserto da Rota 111 com Mirage Tower e Trainer Hill.

## Contagem (512 tiles)

| categoria | tiles |
|---|---|
| autor override (função/assembly) | 40 |
| autor não-referenciado | 25 |
| arte nova | 430 |
| vazios (idênticos à base) | 17 |
| placeholder | 0 |
| matcher | 0 |

Reuso do autor: telha do #0 (interior 209/210, borda 208/224, beiral
241/242) recortada pela máscara funcional e remapeada por papel para
a rampa de cada telhado — verde de Verdanturf (13 tiles), rosa de
Mauville (15) e cinza da Rota 110/111 (9) — e cerca de madeira
(46/62/63, 3 tiles). Não-referenciados com desenho (25) receberam
peças do autor por função vizinha (calçada/parede/tábua).

Arte nova: ciclovia (tabuleiro, guarda-corpo, suportes), Game Corner
(nervuras rosa, vitrine teal, luminárias), Contest Hall (cúpula
listrada laranja/branca), flores rosa/amarelas + animação, paredes,
portas, janelas, bicicletas, canteiros, areia do deserto, arenito da
Mirage Tower, fachada branca/menta do Trainer Hill. Silhueta
funcional (máscara L1) mantida; desenho interno novo.

## Paletas

Slots 0–5 = `general` v2 (ciclovia, Contest Hall, cercas, suportes e
paredes/bicicletas pintam nos slots do primário — nenhum tile
primário é recolorido pelos slots secundários, conferido). Slots
6–11 são rampas semânticas só com cores das paletas do autor (Q3),
nas posições de índice que a base usa: 6 verde de Verdanturf +
arenito da Mirage, 7 amarelo/cinza/rosa das casas, 8 flor rosa,
9 flor amarela, 10 Game Corner, 11 Trainer Hill/deserto. Índice 0 =
backdrop da base; slots 12–15 = cópia da base.

## Animação

`anim/flower_1` (rosa, slot 8) e `anim/flower_2` (amarela, slot 9),
5 quadros 16×16 cada, redesenhados coerentes com os tiles estáticos
96–159 (cabeças balançam ±1px). **Destino inferido**: os quadros da
base não são cópia direta de um bloco estático óbvio (melhor
semelhança 0,625); a correspondência flower_1↔metatiles 8–15 e
flower_2↔16–23 é hipótese de trabalho, como a bandeira de Dewford —
confirmar na integração.

## Renders

3x novo × vanilla: `render-mauville-*`, `render-verdanturf-*`,
`render-rota110-*`, `render-rota111-*`, `render-rota117-*`,
`render-rota118-*`. Conferidos visualmente um a um (Rotas 110/111 em
recortes topo/base em `work/`). Folhas de metatiles/tiles, seams e
quadros das flores em `work/`.

## Verificações

`work/verificacao.py`: **27/27 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos, nenhum L0 secundário com índice 0,
bins byte-idênticos (metatiles `cb89f9ae…`, atributos `07e8180a…`),
16 paletas, slots 0–5 = general v2, slots 6–11 só cores do autor,
contagem soma 512, placeholder/matcher 0, renders nas dimensões
certas, animação 5+5 quadros 16×16 modo P. Build reproduzível:
`work/build_mauville.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-mauville.tsv`, stats em `work/stats-mauville-final.json`).

## Ressalvas honestas

- Game Corner, Contest Hall e Trainer Hill são simplificados
  (nervuras/cúpula/fachada em padrão; sem letreiro legível nem emblema
  detalhado) — a ordem dos tiles na folha não segue a fileira do
  assembly, então vitrine/porta são aproximadas.
- Bicicletas e canteiros são leitura simplificada pela máscara.
- Telhado rosa lê mais laranja-rosado que o rosa vanilla: é a rampa
  disponível nas cores do autor (Q3); idem o verde de Verdanturf,
  mais saturado.
- Cerca de madeira do autor lê escura nos slots do primário.
- Destino da animação das flores inferido (acima); sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.
- 124 metatiles secundários nunca usados nos 7 layouts foram pintados
  pela mesma função dos vizinhos; conferência só pelas folhas.

**Entrega nesta pasta:** este relatório + `render-mauville-fase2.png` + `redesign-hoenn-fase2-mauville.zip` (tileset completo, renders novo × vanilla de Mauville, Verdanturf e Rotas 110/111/117/118). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `fallarbor` (já iniciei; se preferir outra ordem, avisa).
