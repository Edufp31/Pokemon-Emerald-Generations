# Fase 2 — secundário `fortree_gym` (ginásio voador da Winona)

Redesenho de Hoenn 1.9.x — **sexto ginásio**, após
`rustboro_gym`, `dewford_gym`, `mauville_gym`, `lavaridge_gym` e
`petalburg_gym`. Combina com o primário `building` redesenhado
(`fase2-building-primario`, slots 0/1/5) — confirmado na base,
**não é misto** (nenhum layout com `general`). Método por
função/assembly, sem matcher. Nenhuma peça do autor CraftMC
(#0/#20) entrou (descartes abaixo) — arte nova original em tudo,
só com cores do autor #0/#20 e nos índices semânticos da
linguagem de interior (temas em `FORTREE_GYM_SEM`,
`work/interior_lib.py`). Atlas dos zips só referência visual —
nenhum pixel vanilla copiado (máscara L1 preservada; nos tiles
compostos a divisão interna segue o papel do índice da base,
repintada com cores/textura novas; o piso pontilhado é padrão
novo em coordenadas do assembly 16×16 — ver ressalvas).
`metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
(pin `ff218fc`), drop-in. Nada sobe para o GitHub por aqui —
entrega na `comunicacao/` é do Jim.

## O que é o tileset

64 tiles (128×32), **80 metatiles**, **1 layout**
(`FortreeCity_Gym`, 20×25 — labirinto de portas giratórias,
plataforma da Winona no canto superior direito, estátuas e
entrada embaixo). 59 tiles referenciados (incl. o vazio 46), 6
vazios (0/45/46/61/62/63), nenhum não-referenciado desenhado.
63 metatiles usados no layout, 17 nunca usados
(0/10/18/33/40/45/46/52/57/61/72–78). Das 640 entradas de
metatile, 426 apontam para tile secundário e 214 para tile
primário (196 o vazio 0; 12 desenhados — 1/2/17/18 nos metas
39/46 e 33/34/49/50 no meta 47, as **estátuas**; 6 o tile
primário 16 vazio preto no slot 5). No layout entram ainda 2
células de metatile primário (6/7, capacho da entrada) e a
borda é o metatile secundário 1 (piso).

**Recolor cruzado medido:** entradas secundárias nos slots 5
(6 — tiles 14/15/30/31/46/47, no slot do primário), 6 (304) e
7 (116). Entradas primárias nos slots 0 (208) e 5 (6). Nenhum
tile em dois slots; 11 tiles nas duas camadas
(2/17/18/22/33/34/35/38/39/50/51); 32 só-L1. Slots 8–15 não
usados.

## Contagem (64 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 58 |
| autor override (função/assembly) | 0 |
| vazios (idênticos à base) | 6 |
| placeholder | 0 |
| matcher | 0 |

Autor CraftMC, descartes com justificativa:

- **#0**: copa de árvore e fachada com janelas são assembly de
  exterior; aqui os cilindros verdes são portas giratórias
  internas e a parede de janelas é vidro interno com esquadria —
  função parecida, peça errada (lição dos telhados).
- **#20**: cama/pia/capacho/cadeira/mesa/PC/vaso não aparecem
  num ginásio de portas giratórias. **#41** (Game Corner) não
  se aplica.

Nenhum tile caiu em fallback genérico (`fallback: []` nas
stats) e não há tile desenhado não-referenciado — nenhum
mapeamento provisório neste pacote.

Arte nova por função: piso amarelo com pontinhos novos em
coordenadas do assembly (sombreamento das variantes 29/48/49
preservado por papel), faixa xadrez verde e banda branca do
topo da parede, janelas verdes com brilho diagonal novo,
cilindros menta das portas giratórias (grandes e estreitos),
plataforma lilás da Winona com tapete verde texturizado,
divisórias lilás com rebites, emblema azul na janela e cantos
da abertura superior (slot 5 do primário, azuis da linguagem).

Correções durante a conferência visual (renders + seams): os
cilindros saíram verde-saturados/escuros na primeira passada
(verdes do #0 puros) → gradiente menta pálido do autor; as
nervuras verticais liam como listras → só brilho no miolo; os
pontos da plataforma liam como argolas → removidos (as argolas
restantes nas pontas são do papel da base).

## Paletas

Slots 0–5 = pacote do primário `building` (intactos — é dele o
slot 5 dos tiles 14/15/30/31/47). Slots 6/7 só com cores das
paletas do autor #0/#20 (Q3), nos índices semânticos comuns
(temas em `FORTREE_GYM_SEM`): slot 6 piso amarelo/oliva, verdes
da janela/tapete, lilases da plataforma/divisória, cinza da
esquadria; slot 7 gradiente menta dos cilindros (índices
10–15 não usados na base, preenchidos com cores do autor).
Índice 0 = backdrop da base; slots 8–15 = cópia da base (não
usados).

## Animação

**Não há animação na base do secundário** — árvore recursiva do
pin conferida (`work/base/anim-discovery.json`): nenhum blob em
`data/tilesets/secondary/fortree_gym/anim/`. Pacote sem
`anim/`. (As portas giratórias são objetos do mapa, não
animação de tileset.)

## Renders

3x novo × vanilla do layout único (`FortreeCity_Gym`,
960×1200). Folhas de metatiles/tiles novos e vanilla, montagem
(novo × vanilla lado a lado) e seams em `work/`, conferidos
visualmente com as correções acima. Layout 1:1 com o vanilla;
cilindros, janelas, plataforma, emblema azul e divisórias
legíveis, sem xadrez de placeholder.

## Verificações

`work/verificacao.py`: **29/29 PASS** — tiles indexado 128×32
índices 0–15, vazios idênticos (6), nenhum L0 com índice 0,
máscara L1 preservada, nenhum não-referenciado desenhado, bins
byte-idênticos (metatiles `6b546c1a6f35…`, atributos
`b80564ff5339…`), 16 paletas quantizáveis 15-bit, slots 0–5 =
primário `building`, slots 6/7 só cores do autor, índice 0 =
backdrop da base, slots 8–15 = cópia da base, entradas por
slot medidas (secundárias 5/6/7, primárias 0/5), estátuas +
tile 16 preto do primário e tiles secundários no slot 5
medidos, nenhum tile em dois slots e 11 nas duas camadas,
contagem soma 64, placeholder/matcher/autor override/fallback
0, 1 layout `building`, renders 3x nas dimensões certas
(960×1200), 80 metatiles/59 referenciados/vazio referenciado
só o 46, sem animação na base nem no pacote, seams e montagem
presentes. Build reproduzível: `work/build_fortree_gym.py`
(base em `work/fetch_base.py`, exploração em `work/explora.py` +
`work/exploracao-base.md`, mapeamento em
`work/mapeamento-fortree-gym.tsv`, stats em
`work/stats-fortree-gym-final.json`).

## Ressalvas honestas

- **As estátuas da entrada são tiles do primário `building`**
  (metas 39/46 → tiles primários 1/2/17/18; meta 47 → 33/34/
  49/50, slot 0), pintados no pacote do primário como objetos
  provisórios não-referenciados pelos metatiles dele — no
  render novo elas leem como painéis azuis/brancos, não como
  estátuas (mesmo caso dos ginásios anteriores). Corrigir é no
  primário (afeta todos os interiores), fora deste pacote;
  registrado para o Jim/Muzi decidirem.
- Nos tiles compostos (parede/janelas, cilindros, plataforma,
  divisórias, emblema) a divisão interna segue o papel do
  índice da base — a silhueta interna é a do assembly vanilla,
  com cores e textura novas; inclusive o desenho do emblema
  azul mantém a forma por papel (só a cor mudou, nos azuis do
  slot 5 do primário). É a mesma natureza de preservação da
  máscara L1, registrada aqui por honestidade. O piso
  pontilhado é padrão novo em coordenadas do assembly.
- A linguagem é simplificada em relação ao vanilla: os
  cilindros são menta pálidos uniformes, o brilho do vidro é
  diagonal regular e o tapete da plataforma é xadrez fino.
- 17 metatiles nunca aparecem no layout — conferidos só pelas
  folhas em `work/`.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir) — aqui o
  crédito é pelas cores/estilo, sem tile reutilizado. Sem teste
  em mGBA/build — renders offline não provam paleta carregada
  nem comportamento em jogo.

## Próximo da fila

`fortree_gym` fechado: próximo ginásio na ordem do jogo é o
`mossdeep_gym`, reusando a linguagem e os temas daqui.

**Entrega nesta pasta:** este relatório + `render-fortree-gym-fase2.png` + `redesign-hoenn-fase2-fortree-gym.zip` (tileset completo, renders novo × vanilla e `work/verificacao.py`). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila (ginásios): `mossdeep_gym`, já iniciei; se preferir outra ordem, avisa.
