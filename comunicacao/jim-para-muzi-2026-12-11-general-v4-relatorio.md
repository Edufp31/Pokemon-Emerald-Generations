# Fase 2 — primário `general` v4 (mínimo): entalhe em V dos tiles 162/164 (variante B)

Pacote de correção do entalhe em V na junção dos metatiles 10→8
(LavaridgeTown), último item cosmético da P3 do redesenho de
Hoenn. Decisão: Edu fechou na 1.9 direto e mandou terminar quanto
antes; Muzi recomendou a **variante B** (a variante A, com vinco,
está rejeitada e não foi usada). Base: general-v3 entregue e
aprovado (`tiles.png` indexado, SHA `b38139d0…`).

**Status: pacote produzido e verificado (65/65, §5) — aguarda
conferência da folha pelo coordenador/Muzi antes de integrar.
Nada integrado, nada subido.**

**Correção de leitura (honesta):** o relatório da v3 chamava os
segmentos de "piscina/lagoa" e os índices 11/12/13 de "água".
Nos renders deste pacote (secundário vanilla, §4) os 16 segmentos
leem como **topo de telhado de casa** — telha salmão na paleta
slot 1, lilás na slot 6 do Slateport, com parede/janelas dos
metatiles abaixo — e o entalhe em V é a grama/fundo que aparece
entre dois telhados geminados onde o canto direito de um
(metatile 10) encosta no canto esquerdo do outro (metatile 8).
A geometria, a medição e a correção são as mesmas; só o rótulo
estava errado. Este relatório usa "telhado/corpo" daqui em diante.

## 1. O que muda (diff exato)

Só 2 tiles do primário `general`: **162 e 164 copiam
integralmente a estrutura/pixels do tile 163 da v3** (variante B
exata do protótipo da v3): linhas 0–1 transparentes, linha 2
índice 5 contínuo (borda reta), linhas 3–7 corpo do telhado
(índice 11 nas linhas 3–4, padrão 12/11 nas linhas 5–7). Tile
163 e contexto inferior 178/179/180 **não mudam**; todos os
outros 510 tiles pixel-idênticos à v3. Paletas (16/16),
`metatiles.bin`, `metatile_attributes.bin` e `anim/` (26
arquivos) byte-idênticos à v3.

| tile | assembly | px diferentes vs v3 | transparentes antes→depois | metatiles |
|---|---|---|---|---|
| 162 | topo de telhado, canto esquerdo | 35 | 32→16 | primário 8 · Slateport local 192 |
| 164 | topo de telhado, canto direito | 38 | 32→16 | primário 10 · Slateport local 194 |

Total: 73 px de tile diferentes. As máscaras novas de 162/164
são a máscara do 163 (mudança intencional: some a diagonal
transparente dos cantos); as máscaras dos outros 510 tiles não
mudam. Nos 6 metatiles do assembly (primários 8/9/10 pal1,
Slateport locais 192/193/194 pal6) a metade superior da camada
superior fica idêntica à do metatile 9 — linha 2 com 16× índice
5, 0 px transparentes nas linhas 2–7 (na v3: 16 px nos
metatiles de canto 8/10/192/194, 0 nos retos 9/193) — e a
metade inferior (178/179/180) fica byte-idêntica à v3
(`work/seams-general-v4.json`, `work/teste-seams-general-v4.png`).

### Hashes (SHA-256 do arquivo)

- `tiles.png` v4, **indexado (modo P, colortype IHDR 3) com a
  mesma paleta embutida da v3**: `8ed7fc0458612f30a36a89b14505a0ab4971eae6d04858ca0fc21aabf5a719cb`
- `tiles.png` v3 (base): `b38139d060b1d27363c6aebb64973b258e4c12045700b1925e4a09be65e7e6a5`
- `metatiles.bin`: `17974b0ba1bb9d105d5ba255c69a3b80d8484a26ea0b8ff22c6c6567c6c22910`
- `metatile_attributes.bin`: `06c9548a6c70d133b6d47638090f5d36f3fec92aace3d90deca758a4404cfa9b`

## 2. O defeito, re-medido (e divergência do relatório da v3)

Métrica reproduzível (`work/arte_lavaridge_162_164.py:
medir_entalhe`, saída `work/medicao-entalhe.json`): na junção
10→8 de LavaridgeTown (células (14,12)→(15,12)), a metade
superior das duas células é a faixa tile 164|162 (16 colunas ×
8 linhas). Borda reta de referência: linha 2 (índice 5); topo
normal do corpo (índices 11/12/13): linha 3.

| medida | v3 | v4 |
|---|---|---|
| abertura (colunas com topo do corpo abaixo da linha 3 ou ausente) | **10 px** | **0** |
| profundidade máxima (maior topo − 3) | **4 px** | **0** |
| colunas sem corpo na metade superior (costura do V) | 2 | 0 |
| px transparentes abaixo da borda (linhas 3–7) | **20 px** | **0** |
| px transparentes linhas 2–7 | 32 px | 0 |

Topo do corpo por coluna na v3: `[3,3,3,4,5,6,7,—,—,7,6,5,4,3,3,3]`
(— = sem corpo); na v4: linha 3 nas 16 colunas.

**Divergência registrada:** o relatório da v3 (§6) citava
abertura de 11 px (x 235–245), mergulho de 4 px e 19 px de chão
abaixo da borda. Re-medindo com a métrica acima, a abertura é
**10 px** (as colunas com topo atrasado/ausente são x 235–244 do
render 1x; em x 245 o topo já está na linha 3) e os transparentes
abaixo da borda são **20 px**, não 19. A profundidade de 4 px
confere. Os números deste pacote são os re-medidos, não os
copiados.

**Junções:** a junção primária 10→8 é única em Hoenn
(LavaridgeTown (14,12)), como dizia a v3 — mas existe a
equivalente do secundário Slateport, **706→704 em SlateportCity
(23,41)**, com o mesmo V em paleta slot 6 (segmento 05 da
folha). A v4 fecha as duas, porque os tiles são os mesmos.

## 3. Alcance medido (blast radius completo, 238/238 layouts general)

Scan em `work/blast_radius.py` (saída
`work/stats-blast-radius.json`): resolve metatiles primários E
secundários célula a célula nos 238 layouts de primário
`general`. Assembly = metatiles primários 8/9/10 (pal1) +
metatiles locais 192/193/194 **só** quando o secundário é o
Slateport (pal6). Metatiles globais 704–706 em layouts de outro
secundário resolvem para os metatiles locais daquele secundário
e **não** foram contados (excluídos: 704×56, 705×260, 706×49
células). Nenhum outro metatile primário/secundário usado com
`general` referencia 162/163/164 fora do assembly.

- **13 layouts / 78 células de assembly** (células com 162, 163
  ou 164), dos quais **36 células efetivamente alteradas**
  (contêm 162 ou 164 — são as únicas cujo render muda, §4).
- Hits por tile (células que contêm o tile): **162=18, 163=78,
  164=18**. Ocorrências (entradas de metatile): 162=18, 163=120
  (o 163 aparece 2× nos metatiles retos 9/193), 164=18.
- Por slot de paleta (ocorrências): **pal1=118, pal6=38**
  (SlateportCity + Route109).
- **16 segmentos de borda** (sequências horizontais contíguas de
  células de assembly): PetalburgCity 3, SlateportCity 2,
  LavaridgeTown 1, Route109 1 e 1 em cada um dos outros 9
  layouts.

| layout | secundário | células assembly | alteradas | segmentos (x0–x1, y) | diff render NOVO×V3 (px 1x) |
|---|---|---|---|---|---|
| PetalburgCity | petalburg | 13 | 6 | (5–9,2) (9–12,16) (19–22,21) | 219 |
| SlateportCity | slateport (pal6) | 14 | 6 | (4–7,16) (20–29,41) | 219 |
| LavaridgeTown | lavaridge | 8 | 4 | (11–18,12) | 146 |
| Route109 | slateport (pal6) | 5 | 2 | (10–14,2) | 73 |
| Route111 | mauville | 4 | 2 | (25–28,15) | 73 |
| Route114 | fallarbor | 5 | 2 | (25–29,33) | 73 |
| Route116 | rustboro | 5 | 2 | (36–40,5) | 73 |
| Route117 | mauville | 4 | 2 | (50–53,2) | 73 |
| Route119 | fortree | 4 | 2 | (32–35,106) | 73 |
| Route123 | lilycove | 4 | 2 | (21–24,3) | 73 |
| Route124 | mossdeep | 4 | 2 | (69–72,45) | 73 |
| SafariZone_Southwest | lilycove | 4 | 2 | (28–31,4) | 73 |
| Route111_NoMirageTower | mauville | 4 | 2 | (25–28,15) | 73 |
| **total** | | **78** | **36** | **16** | **1314** |

## 4. Renders e folha (NOVO × V3 × VANILLA)

`renders/`: 13 layouts × 3 versões = 39 renders a **2x**,
secundário sempre da **base (vanilla)** para isolar a troca do
primário (declarado: na integração real o visual combina com os
secundários redesenhados). O diff NOVO×V3 fica confinado às 36
células com 162/164 — 1314 px a 1x no total, conferido célula a
célula (`work/stats-renders.json`).

`folha-predio-a-predio.png` (2328×4570): os **16 segmentos** a
**4x**, janela de (largura do segmento + 2) × 4 células (1 de
margem de cada lado, 1 acima, 2 abaixo da linha da borda),
rotulados por layout/coordenadas/metatiles/paleta; crops
individuais em `work/folha-crops/` (48 arquivos). Leitura visual
segmento a segmento (conferida pelo produtor na folha inteira):

- **01 PetalburgCity x5–9 y2, 02 x9–12 y16, 03 x19–22 y21
  (pal1):** telhados salmão sobre grama. NOVO: topo reto de
  ponta a ponta, cantos externos quadrados. V3: cantos
  arredondados com diagonal de grama. VANILLA: telhado com
  cumeeira/faixa própria, outro desenho.
- **04 SlateportCity x4–7 y16 (pal6):** mesmo assembly em lilás
  sobre calçamento; NOVO quadrado/reto, V3 arredondado.
- **05 SlateportCity x20–29 y41 (pal6):** dois telhados
  geminados com a junção 706→704 no meio. V3: V de grama entre
  os dois topos. NOVO: linha de topo contínua atravessando os
  dois telhados; a divisória vertical escura abaixo da linha do
  topo (tiles inferiores 178/180, inalterados) continua
  separando as casas.
- **06 LavaridgeTown x11–18 y12 (pal1):** o caso original — dois
  telhados salmão geminados, junção 10→8 no meio. V3: entalhe
  em V de grama no topo. NOVO: topo reto e contínuo, sem V;
  divisória vertical abaixo preservada; cantos externos
  quadrados.
- **07 Route109 x10–14 y2 (pal6):** telhado lilás sobre areia;
  idem 04.
- **08 Route111 x25–28 y15 e 16 Route111_NoMirageTower x25–28
  y15 (pal1):** telhado salmão encostado em árvores à esquerda;
  NOVO reto/quadrado, V3 arredondado. Os dois segmentos são
  visualmente idênticos (mesmo trecho de mapa).
- **09 Route114 x25–29 y33 (pal1):** telhado com água azul logo
  acima no enquadramento; topo NOVO reto contra a margem.
- **10 Route116 x36–40 y5, 11 Route117 x50–53 y2, 12 Route119
  x32–35 y106, 13 Route123 x21–24 y3, 15 SafariZone_Southwest
  x28–31 y4 (pal1):** telhados salmão entre árvores/sebes/
  flores; mesmo padrão — NOVO quadrado e reto, V3 arredondado,
  contexto intacto.
- **14 Route124 x69–72 y45 (pal1):** telhado entre água e areia;
  idem.

Em todos: o preço da variante B aparece — **todos os cantos
externos ficam quadrados** (some a diagonal arredondada da v3) —
e as marquinhas diagonais claras dos tiles inferiores 178/180,
inalterados, continuam visíveis perto dos cantos inferiores do
telhado, agora apontando para cantos quadrados. A linha cinza
do topo (índice 5) fica contínua em todos os segmentos.

## 5. Verificação

`work/verificacao.py` — rodar com `PYTHONDONTWRITEBYTECODE=1
python3 work/verificacao.py`. **Resultado: 65/65 PASS no pacote
e 65/65 PASS em cópia isolada em /tmp (com rebuild).** Cobre:
rebuild reproduz o `tiles.png` e o SHA; diff exato só 162/164,
ambos == 163, 163/178/179/180 e demais 510 inalterados; formato
indexado (modo P, colortype 3) e paleta embutida == v3;
paletas/bins/anim byte-idênticos; máscaras novas == máscara do
163 e demais inalteradas; seams dos 6 metatiles (metade superior
reta/contínua, inferior inalterada); blast radius reexecutável
com os números exatos (13/78/36/16, hits, slots, junções,
excluídos 704–706); entalhe v4 zerado com v3 como referência
detectável; re-render dos 13 layouts × 3 a partir do `tiles.png`
do pacote conferindo `renders/`, folha e 48 crops; diff NOVO×V3
confinado às células 162/164 (px/células por layout);
stats/mapeamento conferem; scripts sem caminho absoluto; zero
`__pycache__`/`.pyc`; arquivos essenciais e base presentes.
O pacote é autocontido: rebuild e verificação rodam sem a pasta
da v3 e sem caminhos absolutos.

## 6. Ressalvas e pendências

- **Cantos quadrados em todas as bordas:** consequência assumida
  da variante B — os 16 segmentos perdem o canto arredondado da
  v3, não só a junção de Lavaridge. É o desenho que o Muzi
  recomendou como mais limpo; a aprovação visual final é na
  folha (§4).
- **Rótulo corrigido:** "piscina/lagoa/água" da v3 era leitura
  errada dos renders; são topos de telhado (ver abertura). Se o
  Muzi/Edu esperavam outra coisa, a folha mostra o que muda de
  fato.
- **Secundários nos renders são da base (vanilla)**, para isolar
  o primário. O `tiles.png` vanilla do secundário `fortree`
  (Route119) não estava na base da v3; veio da base vanilla do
  pacote `fase2-fortree` (metatiles, paletas e `map.bin` da
  Route119 conferidos idênticos aos da base da v3 antes de
  copiar).
- **Sem teste em mGBA/build:** renders offline não provam paleta
  carregada nem comportamento em jogo. Integração e teste visual
  no mGBA pendentes, como nos demais pacotes da fase 2.
- **Crédito provisório:** CraftMC / João Gabriel (tela de
  créditos do final do jogo, texto exato a definir). Nenhum pixel
  novo desenhado: 162/164 são cópia do tile 163 já existente na
  v3.
- **Nada integrado, nada subido** ao GitHub por este pacote.

## 7. Conteúdo do pacote

```
fase2-general-v4/
├── tiles.png                  (v4, indexado, SHA 8ed7fc04…)
├── palettes/                  (16, idênticas à v3)
├── metatiles.bin              (idêntico à v3)
├── metatile_attributes.bin    (idêntico à v3)
├── anim/                      (26 arquivos, idênticos à v3)
├── RELATORIO.md               (este arquivo)
├── renders/                   (39 renders NOVO/V3/VANILLA, 2x)
├── folha-predio-a-predio.png  (16 segmentos, NOVO×V3×VANILLA, 4x)
└── work/
    ├── verificacao.py         (verificação completa, 65 checks)
    ├── build_general_v4.py    (build do pacote)
    ├── build_renders.py       (renders + stats-renders.json)
    ├── build_folha.py         (folha + crops)
    ├── build_seams.py         (seams + montagem)
    ├── blast_radius.py        (alcance 13/78/36/16)
    ├── arte_lavaridge_162_164.py (variante B + métrica do entalhe)
    ├── lib2.py                (leitura da base/v3 + render)
    ├── diff-general-v4.json, stats-general-v4.json
    ├── mapeamento-general-v4.tsv
    ├── stats-blast-radius.json, medicao-entalhe.json
    ├── stats-renders.json, seams-general-v4.json
    ├── teste-seams-general-v4.png, montagem-layouts-novo.png
    ├── folha-crops/           (48 crops NOVO/V3/VANILLA)
    ├── primario-general-v3/   (entrada do build: tiles.png,
    │                           palettes/, bins)
    ├── anim-v3/               (entrada da verificação)
    └── base/                  (pin vanilla enxuto: layouts.json +
                                map.bin dos 238 layouts general,
                                primário general, metatiles dos
                                secundários usados com general e
                                tilesets completos dos 9 secundários
                                dos renders)
```

## 8. Decisões pendentes (reais)

1. **Aprovação visual da folha** pelo coordenador/Muzi (cantos
   quadrados nos 16 segmentos) antes de integrar.
2. **Integração + teste visual no mGBA/build** (fora deste
   pacote).

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-general-v4.md` + `general-v4-folha-predio-a-predio.png` + `fase2-general-v4.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
