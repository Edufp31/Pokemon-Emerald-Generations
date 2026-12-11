# Fase 2 — secundário `secret_base` (6 variantes, especial)

Redesenho de Hoenn 1.9.x — especial Secret Base. **Não é um
tileset único** (medido na base do pin `ff218fc`, corrige o
inventário): metatiles **compartilhados (324)** e **6
variantes** (`blue_cave`, `brown_cave`, `red_cave`,
`yellow_cave`, `tree`, `shrub`), cada uma com folha
própria de **96 tiles** (128×48) + paletas, em
`variantes/<variante>/`. A raiz do pacote (`tiles.png` +
`palettes/`) é a **blue_cave canônica**, idêntica a
`variantes/blue_cave/` (conferido na verificação) — na
integração, cada variante vai para a sua subpasta de
`data/tilesets/secondary/secret_base/` e os
`metatiles.bin`/`metatile_attributes.bin` da raiz para a
pasta compartilhada. O primário precisou de pacote próprio
(`fase2-secret-base-primario/`, ver abaixo) e os renders
aqui usam o primário novo.

Atlas/render só referência visual — nenhum pixel vanilla
copiado (máscara preservada; divisão interna segue o
papel do índice da base, repintada com cores e grão
novos). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base, drop-in. Nada sobe para o GitHub
por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

**24 layouts** (4 por variante), todos com o primário
`secret_base`. Referenciados: **67 tiles** (66 desenhados
+ o vazio 0), todos L0, sem multi-slot e sem duas
camadas. Entradas próprias só nos slots **6 (1209, 65
tiles — parede/piso/entrada)**, **11 (4 — tile 1 sólido
idx 15)** e **0 (3 — tile vazio 0)**: nenhum tile
desenhado próprio em slot primário. Não-referenciados
desenhados: **16/17** em 5 variantes (provisórios, slot 6
inferido; na yellow_cave são vazios). Vazios: 28 por
variante (yellow 30). As folhas são próprias por variante
(idênticos à blue_cave no mesmo índice: red 83/96, brown/
tree/shrub 34/96, yellow 32/96 — não é uma folha só
recolorida).

**Recolor cruzado / primário:** as entradas primárias nos
metatiles são slots 0 (267, só o vazio 0), 1 (36), 2
(181), 3 (137), 4 (407) e 5 (348) — **452 tiles
desenhados do primário**, a decoração inteira. Nos
layouts em si só aparecem 21 metatiles (parede/piso/
entrada + PC meta 32, pedra 34, arbusto 35; células
primárias 0); os outros **303 metatiles são decoração
colocada dinamicamente** (`ShowDecorationOnMap`) e só
aparecem em jogo — sem o pacote do primário, a base nova
ficaria com decoração vanilla. Bordas: metatile
**secundário 16** nas cavernas (global 528) e
**secundário 8** em tree/shrub (global 520) — não é
metatile primário.

**Animação: nenhuma.** Sem menção a SecretBase em
`src/tileset_anims.c` (discovery vazia), callback NULL
nos headers, sem pasta `anim/` na base nem no pacote.

## Contagem (96 tiles por variante)

| categoria | blue/brown/red/tree/shrub | yellow |
|---|---:|---:|
| arte nova (referenciados) | 66 | 66 |
| arte nova (não-referenciados, provisórios) | 2 | 0 |
| autor override | 0 | 0 |
| vazios (idênticos à base) | 28 | 30 |
| placeholder | 0 | 0 |

Autor CraftMC, uso e descartes: nenhum tile do #0/#20/#41
entra como peça (override 0) — parede de caverna, tronco/
folhagem e piso são assembly próprio por variante; entram
as **cores** dele (slot 6 de cada variante em
`SECRET_BASE_SECONDARY_SEM`, `work/interior_lib.py`).
Crédito provisório ao CraftMC/João Gabriel mantido (tela
de créditos do final do jogo, texto exato a definir).

## Paletas

Slots 0–5 = primário `secret_base` novo (cópia em
`work/primario-secret-base-novo/`). Slot 6 por variante só
com cores do autor #0/#20/#41 (Q3), nos papéis de índice
da base (rampas 2–5 e 6–9, contorno 1, vazio escuro 10,
cinzas 11/12, brilho da entrada 13/14, branco 15);
índice 0 = backdrop da base da variante. Slots 7–15 =
cópia da base de cada variante (sem entradas, exceto o
tile 1 no slot 11, sólido idx 15 preto — continua preto).
Aproximações Q3 declaradas: teal da blue_cave vira
azul-acinzentado/navy (sem teal no autor); piso da
red_cave lê malva-terracota em vez do salmão vanilla;
verde-escuro de tree/shrub aproxima pelo verde do #0.

## Renders

3x novo × vanilla dos **24 layouts** na raiz
(`render-<variante><n>-novo/vanilla.png`; principal:
`render-blue-cave1-novo.png`), todos com o primário novo.
Folhas de metatiles/tiles novos e vanilla, montagem das 6
variantes (layout 1), montagem dos 24 e seams (piso,
parede, entrada, bordas, PC, pedra, arbusto) em `work/`,
conferidos visualmente: cada variante lê na sua cor
(azul, marrom, vermelho-malva, amarelo, tronco verde,
arbusto verde), PC/pedra/arbusto legíveis, sem xadrez de
placeholder. A decoração em si está provada nas folhas de
metatiles e no pacote do primário — nos layouts vazios
ela não aparece (é colocada em jogo).

## Verificações

`work/verificacao.py`: **82/82 PASS** — 6 variantes
128×48 índices 0–15, vazios/máscara idênticos, não-ref
16/17 (yellow nenhum), paletas (0–5 = primário novo, slot
6 só cores do autor, 7–15 cópia da base, quantizáveis
15-bit), raiz = blue_cave, bins byte-idênticos
(metatiles `db444734c2fe…`, atributos `09956d3e76e3…`),
entradas por slot medidas (secundárias 0:3/6:1209/11:4,
primárias 0:267/1:36/2:181/3:137/4:407/5:348), slot 0
próprio só vazio, 452 tiles desenhados do primário,
contagem soma 96/variante, placeholder/matcher/fallback/
override 0, mapeamentos TSV (97 linhas × 6), 24 layouts
4/variante, 48 renders 3x nas dimensões certas, 324
metatiles/67 referenciados, usados 21/nunca 303, bordas
secundário 16/8, células primárias 0, sem animação,
paletas do #41 no pacote, seams e montagens presentes.
**Autocontida**: base, autor (#0/#20/#41) e primário novo
copiados para `work/`; build + verificação rodados de
cópia isolada em `/tmp`, **82/82 PASS**, `tiles.png`
(raiz e variantes), renders novos e bins idênticos aos do
pacote; libs sem caminhos absolutos. Build reproduzível:
`work/build_secret_base.py` (base em `work/fetch_base.py`,
exploração em `work/explora.py` + `work/exploracao-base.md`,
mapeamentos `work/mapeamento-<variante>.tsv`, stats
`work/stats-secret_base-final.json` +
`work/stats-exploracao.json`, libs `work/interior_lib.py`
+ `work/lib2.py`).

## Ressalvas honestas

- Override 0 — só cores do autor; a divisão interna dos
  tiles segue o papel do índice da base com grão esparso
  nas rampas, como nos pacotes recentes. Linguagem
  simplificada: parede/piso mantêm o padrão da base com
  cores novas, sem redesenho de trama.
- Tiles sólidos (1 idx 15 preto, 26 idx 11, 66 idx 12)
  mantêm o índice da base — a cor muda só pela paleta.
- 16/17 provisórios (slot 6 inferido, nenhum metatile
  usa) e 303 metatiles de decoração conferidos só pelas
  folhas em `work/` e pelo pacote do primário.
- Q3: blue_cave sem teal, red_cave malva em vez de
  salmão, verdes de tree/shrub aproximados (ver Paletas).
- Sem teste em mGBA/build — renders offline não provam
  paleta carregada, colocação de decoração nem
  comportamento em jogo. Integração precisa mapear
  `variantes/<v>/` para as subpastas do upstream (a raiz
  blue_cave é só canônica do pacote).

## Próximo da fila

`secret_base` secundário + primário fechados — especiais
restantes são de outro produtor (`unused_1/2`,
`inside_of_truck`); o `battle_pyramid` continua parado
aguardando decisão do Edu e não foi tocado.

**Entrega nesta pasta:** relatório + render principal + zip completo do `secret-base`. Secundário com as 6 variantes (raiz = blue_cave canônica); verificação 82/82 inclusive isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
