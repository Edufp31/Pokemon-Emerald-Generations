# Fase 2 — secundário `sootopolis_gym` (ginásio de água/gelo do Juan)

Redesenho de Hoenn 1.9.x — **último ginásio** (oitavo), após
`rustboro_gym`, `dewford_gym`, `mauville_gym`, `lavaridge_gym`,
`petalburg_gym`, `fortree_gym` e `mossdeep_gym`. Combina com o
primário `building` redesenhado **v2** (com as estátuas da
correção do Muzi, `fase2-building-primario-v2`, slots 0–5) —
confirmado na base, **não é misto** (nenhum layout com
`general`). Método por função/assembly, sem matcher. Nenhuma
peça do autor CraftMC (#0/#20/#41) entrou (descartes abaixo) —
arte nova original em tudo, só com cores do autor #0/#20 e nos
índices da linguagem de interior (temas em
`SOOTOPOLIS_GYM_SEM`, `work/interior_lib.py`). Atlas dos zips só
referência visual — nenhum pixel vanilla copiado (máscara L1
preservada; nos tiles compostos a divisão interna segue o papel
do índice da base, repintada com cores/textura novas — ver
ressalvas). `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

496 tiles (128×248 — folha grande, pouco referenciado, como no
inventário), **122 metatiles**, **2 layouts**
(`SootopolisCity_Gym_1F` e `SootopolisCity_Gym_B1F`, 17×26:
1F com a entrada de losangos e estátuas, escada, três salas de
gelo com rochas, plataforma do Juan e cachoeiras; B1F sob o gelo,
água profunda em volta e escada de mão). 191 tiles referenciados
(171 desenhados + 20 vazios L1 transparentes
104–107/120–123/136–139/152–155/168–171), 314 vazios no total e
11 desenhados não-referenciados (15/29/77/88/89/124/140/158/159/
178/179, repintados como provisórios). 83 metatiles usados nos
layouts, 39 nunca usados (inclui os estágios de gelo rachado
10/11/14/18/19/26/27, trocados dinamicamente pelo jogo). Das 976
entradas de metatile, 504 apontam para tile secundário e 472
para tile primário (464 o vazio 0; 8 desenhados — 1/2/17/18 no
meta 23 e 33/34/49/50 no meta 31, as **estátuas**). No 1F entram
ainda 2 células de metatile primário (6/7, capacho da entrada) e
a borda dos dois layouts é o metatile secundário 1.

**Recolor cruzado medido:** entradas secundárias nos slots 5
(8), 6 (90), 7 (216), 8 (76) e 9 (114) — só o tile 174 (sólido
índice 10) entra em slot do primário (slot 5, metas 2/120/121;
também usado no slot 9). Entradas primárias só no slot 0 (472).
**2 tiles em mais de um slot** (174 slots 5/9; 175, sólido
índice 6, slots 6/9); nenhum tile nas duas camadas. Slots
10–15 não usados.

## Contagem (496 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 182 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 314 |
| placeholder | 0 |
| matcher | 0 |

Referenciados desenhados: 171 = 182 arte nova − 11
não-referenciados provisórios. Autor CraftMC, descartes com
justificativa:

- **#0**: fachada com janelas e copa são assembly de exterior;
  aqui a parede é interna lilás/cinza e o piso é gelo — função
  parecida, peça errada (lição dos telhados).
- **#20**: cama/pia/capacho/cadeira/mesa/PC/vaso não aparecem
  num ginásio de gelo. **#41** (Game Corner) não se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats). Os 11 não-referenciados são os únicos provisórios de
mapeamento (função não confirmada por metatile; repintados pelo
papel do índice, silhueta preservada).

Arte nova por função: parede lilás/cinza com grão novo, faixa
roxa do trim, plataforma do Juan azul-lilás com centro menta
texturizado, piso de losangos lilás/azul com ponto central novo,
gelo ciano com brilho novo (intacto, rachado em estágios e
buraco), rochas de gelo azuis, água profunda do B1F em degradê
azul com cintilação nova, cachoeiras com filetes novos, escada,
escada de mão e cristal decorativo.

## Paletas

Slots 0–5 = pacote do primário `building` v2 (intactos). Slots
6/7/8/9 só com cores das paletas do autor #0/#20 (Q3), nos
papéis de índice da base (temas em `SOOTOPOLIS_GYM_SEM`): slot 6
ciano do gelo/cachoeira (1–6) + cinza/ardósia (7–10); slot 7
lilás-cinza da parede (2–7), azul-lilás da plataforma (8–10) e
menta (11–13); slot 8 espuma branca (1), ardósia das bordas
(2–7) e degradê azul da água (8–14); slot 9 losangos
lilás/azul (5–12). Índice 0 = backdrop da base; slots 10–15 =
cópia da base (não usados).

## Animação

**Há animação na base do secundário** (caminhos e destinos lidos
como texto de `src/tileset_anims.c` do pin — a API de árvore do
GitHub estava com rate limit; `work/base/anim-discovery.json`),
redesenhada:

- `anim/front_waterfall/` — 3 quadros 32×40 modo P, destino
  tile 464 (20 tiles). Quadro 0 da base é idêntico aos tiles
  estáticos 464–483 montados 4×5 (medido); aqui o quadro 0 =
  tiles estáticos novos montados e os quadros 1/2 são repintados
  pelo mesmo pintor (filetes novos, máscara preservada).
- `anim/side_waterfall/` — 3 quadros 16×48 modo P, destino tile
  496 (12 tiles, **além da folha estática** de 496 — sem tiles
  estáticos correspondentes e nenhum metatile dos layouts
  referencia essa faixa; destino inferido do texto do pin,
  registrado como provisório). Quadros repintados pelo mesmo
  pintor, máscara preservada.

Folha em `work/anim-waterfalls-novo.png`. Confirmar
destino/ritmo na integração.

## Renders

3x novo × vanilla dos 2 layouts (`SootopolisCity_Gym_1F` e
`_B1F`, 816×1248). Folhas de metatiles/tiles novos e vanilla,
montagem (2 layouts novo × vanilla lado a lado), seams e folha
da animação em `work/`, conferidos visualmente. Layout 1:1 com o
vanilla; gelo, rochas, plataforma, cachoeiras, estátuas (agora
legíveis com o primário v2) e água do B1F legíveis, sem xadrez
de placeholder.

## Verificações

`work/verificacao.py`: **34/34 PASS** — tiles indexado 128×248
índices 0–15, vazios idênticos (314), nenhum L0 com índice 0,
máscara L1 preservada, silhueta dos 11 não-referenciados
preservada, bins byte-idênticos (metatiles `5c11d45aa88d…`,
atributos `633366767b89…`), 16 paletas quantizáveis 15-bit,
slots 0–5 = primário `building` v2, slots 6/7/8/9 só cores do
autor, índice 0 = backdrop da base, slots 10–15 = cópia da base,
entradas por slot medidas (secundárias 5/6/7/8/9, primárias só
0), estátuas do primário medidas, tile em slot do primário só o
174, 2 tiles em mais de um slot e nenhum nas duas camadas,
contagem soma 496, placeholder/matcher/autor override/fallback
0, 2 layouts `building`, renders 3x nas dimensões certas
(816×1248), 122 metatiles/191 referenciados/20 vazios
referenciados, animação presente (6 quadros modo P, tamanhos e
máscaras preservados, quadro 0 frontal = tiles 464–483
montados), seams, montagem e folha da animação presentes. Build
reproduzível: `work/build_sootopolis_gym.py` (base em
`work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-sootopolis-gym.tsv`, stats em
`work/stats-sootopolis-gym-final.json`, libs
`work/interior_lib.py` + `work/lib2.py`).

## Ressalvas honestas

- **Não há roxo saturado nas paletas do autor #0/#20** — a
  plataforma roxa do Juan (slot 7, índices 8–10) virou azul-lilás
  do autor (Q3, tom mais próximo, **provisório de cor**); o
  centro menta e a leitura da plataforma se mantêm.
- **Destino da `side_waterfall` é inferido** (tile 496, além da
  folha): nenhum metatile dos 2 layouts referencia os tiles
  496–507, então onde ela aparece em jogo não é verificável só
  pelos dados — confirmar na integração/mGBA.
- Nos tiles compostos (parede/trim, plataforma, losangos, gelo
  rachado, rochas, água, cachoeiras e quadros de animação) a
  divisão interna segue o papel do índice da base — a silhueta
  interna é a do assembly vanilla, com cores e textura novas.
  É a mesma natureza de preservação da máscara L1, registrada
  aqui por honestidade.
- A linguagem é simplificada em relação ao vanilla: o grão da
  parede é regular, o brilho do gelo e a cintilação da água são
  padrões simples e os filetes da cachoeira são colunas regulares.
- 11 tiles desenhados são não-referenciados (provisórios) e 39
  metatiles nunca aparecem nos layouts (estágios de gelo rachado
  incluídos) — conferidos só pelas folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste
  em mGBA/build — renders offline não provam paleta carregada,
  animação nem comportamento em jogo.

## Próximo da fila

`sootopolis_gym` fechado — **ginásios completos (8/8)**. Próxima
leva dos interiores: lojas/museus/casas especiais, reusando a
linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-sootopolis-gym-fase2.png` + `redesign-hoenn-fase2-sootopolis-gym.zip` (tileset completo com `anim/`, renders 1F/B1F novo × vanilla, `work/verificacao.py` e as libs). **Com ele fecham os 8 ginásios.** Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próxima leva (inventário): lojas/museus/casas especiais, começando pelo `lilycove_museum`, já iniciei; se preferir outra ordem, avisa.
