# Fase 2 — secundário `unused_2` (especial sem layout)

Redesenho de Hoenn 1.9.x — especial `unused_2`. Medido na
base do pin `ff218fc`: **secundário** (`.isSecondary = TRUE`,
`.callback = NULL` em `src/data/tilesets/headers.h`), **160
tiles** (128×80), **58 metatiles**, **0 layouts** usando
`gTileset_Unused2` dos 442 do pin — confirma o inventário
(160 tiles, 85 referenciados, 58 metatiles, sem layout).
**Sem primário associado medido** e sem bordas de layout
para medir; o primário é só **inferido** (ver abaixo).
Referências ao símbolo nos arquivos buscados: headers 5,
graphics 2, metatiles 2, `tileset_anims.c` 2
(`work/base/referencias.json`).

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara preservada; divisão interna segue o papel do
índice da base, repintada com cores e grão novos).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à
base, drop-in. Nada sobe para o GitHub por aqui — entrega na
`comunicacao/` é do Jim.

## O que é o tileset

**85 tiles desenhados, todos referenciados** (nenhum
não-referenciado desenhado), 75 vazios. Entradas próprias:
**slot 1 (204)** e **slot 11 (4** — tile 16 sólido índice 15,
paleta toda preta na base: bloco de vazio, metatile 8).
Entradas primárias: slot 1 (244, maioria o vazio 0), slot 3
(8) e slot 5 (4); tiles primários desenhados citados:
**170, 171** (slot 3, metatiles 42/43/50/51 camada 1),
**229** (slot 5, 50/51), **262, 278** (slot 1, 42/43) e
**337** (slot 1, metatiles 35/36 inteiros). Sem multi-slot;
tiles 1, 2, 112, 128 nas duas camadas. Metatiles todos
vazios: 0, 31, 37–40, 48. Atributos variados (comportamentos
`0x40`–`0x48`, `0x65`, `0x67` nos metatiles de seta/painel;
resto `0x0` — medidos em `work/stats-exploracao.json`, sem
interpretar uso).

Função aparente (provisório, sem nome de mapa inventado):
setas triangulares vermelhas/azuis em painéis (tiles 1–24),
piso xadrez claro (32/33 e entorno), painéis/paredes com
faixas verticais vermelhas/azuis, círculos vermelho/azul
(42–45, 58–61), espirais/quadrados decorativos (70–73) e
placa vermelha (102/103/118, metatiles 56/57). A folha foi
redesenhada por essas funções aparentes; qualquer uso real
continua **não confirmado**.

**Primário inferido e recolor cruzado.** As paletas 1–5 da
base são idênticas às do primário `general` (índices 1–15;
slot 0 idem exceto o índice 8) — a arte própria vive no
slot 1, que em jogo seria a paleta 1 **do primário**
pareado. Logo o pareamento pretendido era provavelmente o
`general`, mas isso é inferência de paleta, não medição de
layout. Consequência declarada: os slots 1/3/5 deste pacote
**não são** os do `general` novo (cópia em
`work/primario-general-v2/` para comparação) — o slot 1 novo
do general mudou os papéis dos índices 8/9/10/15 (azul vira
marrom/verde), então parear este tileset com o general novo
sem remapear índices quebraria as setas azuis. Na integração
futura é preciso decidir: remapear os índices 8/10 da folha
para os papéis novos, ou tratar os slots 1/3/5 daqui como
paletas próprias do especial. Os renders de metatiles usam
os tiles primários citados do `general` **vanilla** só como
contexto provisório, com as paletas deste pacote (novo) e da
base (vanilla); metatiles vazios aparecem na cor de backdrop
do slot 1.

**Animação órfã (discovery declarada).** `tileset_anims.c`
declara 2 quadros INCBIN na raiz da pasta (`0.4bpp`,
`1.4bpp`; fontes `0.png` 8×16 e `1.png` 8×24, este com o
terceiro tile vazio; índices 5–9), mas **sem array, sem
`InitTilesetAnim_Unused2`, sem callback e sem destino**
medidos — destino desconhecido, não inferido. Quadros
redesenhados no slot 1 (papéis compatíveis, provisório) e
entregues em `anim/0.png`/`1.png` (indexados, mesmo
tamanho/máscara), para a raiz de
`data/tilesets/secondary/unused_2/` na integração.

## Contagem (160 tiles)

| categoria | tiles |
|---|---:|
| arte nova (referenciados) | 85 |
| arte nova (não-referenciados, provisórios) | 0 |
| autor override | 0 |
| vazios (idênticos à base) | 75 |
| placeholder | 0 |

Tiles sólidos (16 idx 15, 32/33 piso xadrez) mantêm o índice
da base — a cor muda só pela paleta nova, para o xadrez não
sujar com grão. Autor CraftMC, uso e descartes: nenhum tile
do #0/#20/#41 entra como peça (override 0) — entram as
**cores** dele nos slots 1/3/5 (`UNUSED_2_SEM`,
`work/interior_lib.py`). Crédito provisório ao
CraftMC/João Gabriel mantido (tela de créditos do final do
jogo, texto exato a definir).

## Paletas

Slots 1, 3 e 5 redesenhados só com cores do autor
#0/#20/#41 (Q3), nos papéis de índice da base (slot 1:
branco, rampa azul-acinzentada, cinzas, azul-marinho, azuis
9/10, rampa vermelha 11–14; slot 3: branco/cinzas,
verde-azulado 6/7, marrom-acinzentado 8–14; slot 5 como o 1
com rampa amarela 11–14); índice 0 = backdrop da base.
Demais slots = cópia da base (0/2/4 sem entradas; 6–11
magenta/preto, 12–14 preto, 15 sem entradas; slot 11 preto
mantém o bloco de vazio). Aproximações Q3 declaradas:
vermelho da rampa 11–14 lê mais fechado/alaranjado que o
vanilla; azul das setas (9/10) mais saturado; o
verde-azulado do slot 3 aproxima pelo verde do #0.

## Renders

Folha 3× novo × vanilla na raiz:
`render-folha-tiles-novo.png` (principal),
`render-folha-metatiles-novo.png` e os vanilla
correspondentes; quadros em `render-anim-quadros-novo.png` ×
vanilla. Conferidos visualmente: setas vermelhas/azuis,
xadrez, painéis com faixas, círculos, espirais e placa
legíveis, sem xadrez de placeholder. Folhas rotuladas,
montagem e seams (xadrez, parede, bloco vermelho, faixa,
círculo, placa) em `work/`.

## Verificações

`work/verificacao.py`: **28/28 PASS** — tiles.png 128×80
índices 0–15, vazios/máscara idênticos, sólidos com índice
da base, paletas (slots 1/3/5 só cores do autor, resto cópia
da base, quantizáveis 15-bit), bins byte-idênticos
(metatiles `769d7b47241a…`, atributos `c2ce3255b48d…`),
entradas próprias 1:204/11:4 e primárias 1:244/3:8/5:4,
tiles primários citados 170/171/229/262/278/337, multi-slot
nenhum/duas camadas 1, 2, 112, 128, 160/58/85 referenciados/
não-ref 0, contagem soma 160, placeholder/matcher/fallback/
override 0, mapeamento TSV (161 linhas), 0 layouts/callback
NULL, animação órfã (2 quadros, sem array/Init/callback/
destino), `anim/0–1.png` modo P máscara preservada, paletas
do #41 e `primario-general-v2/` no pacote, paletas 1–5 da
base = general (slot 0 exceto índice 8), renders 3× nas
dimensões certas, seams/montagem presentes.
**Autocontida**: base, autor (#0/#20/#41) e
`primario-general-v2/` copiados para `work/`; build +
verificação rodados de cópia isolada em `/tmp`, **28/28
PASS**, `tiles.png`, `anim/` e bins idênticos aos do pacote;
libs sem caminhos absolutos. Build reproduzível:
`work/build_unused_2.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamento `work/mapeamento-unused_2.tsv`, stats
`work/stats-unused_2-final.json` + `work/stats-exploracao.json`,
libs `work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles segue o papel do índice da base com grão esparso nas
  rampas, como nos pacotes recentes. Linguagem simplificada,
  sem redesenho de trama.
- Primário `general` é **inferido** das paletas, não medido;
  o recolor cruzado com o general novo está **em aberto**
  (índices 8/10) e precisa de decisão na integração — este
  pacote não é drop-in silencioso nesse pareamento.
- Funções aparentes provisórias; destino da animação não
  medido (quadros órfãos na base e no pacote).
- Sem teste em mGBA/build — renders offline não provam
  paleta carregada nem comportamento em jogo (não há layout
  para testar).

## Próximo da fila

`unused_1` e `unused_2` fechados. `inside_of_truck` é de
outro produtor e o `battle_pyramid` continua parado
aguardando decisão do Edu — nenhum dos dois foi tocado.

**Entrega nesta pasta:** relatório + render principal + zip completo do `unused-2`. Verificação 28/28 inclusive isolada; primário general inferido, pareamento futuro declarado no relatório. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
