# Fase 2 — secundário `lilycove` (Lilycove City, Rotas 121/122/123, Safari Zone)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

432 tiles (128×216), 351 metatiles, **10 layouts** (todos com
primário `general`): LilycoveCity 80×40, Route121 80×20, Route122
40×40, Route123 140×20 e as 6 áreas da Safari Zone (NW/N/SW/S/NE/SE,
40×40). Árvores, penhascos grandes, PC, cerca e água são metatiles
do `general` (já redesenhado, general v2) — o secundário contribui:
Contest Hall e casas de telhado azul (slot 8), department store
(slot 5 do primário + toldos slot 1), prédio amarelo e pontes
brancas do Safari (slot 5), prédio vermelho de telhado cinza e porto
de telhado laranja (slot 1), farol (slot 7), rochas (slot 3 do
primário), píer/shoal cinza (slot 0 do primário) e o telhado plano
compartilhado Contest/Safari (tiles multi slot 5/9). **Sem animação
na base** (descoberta na árvore do pin,
`work/base/anim-discovery.json`: `anim_blobs` vazio) — sem `anim/`
no pacote.

Atenção registrada: tiles primários 0/2/3 são usados com o slot 9
(34 entradas, chão índices 12–14), ou seja, **o slot 9 recolore chão
do primário** — por isso os índices 12/13/14 desse slot são
bege/menta/verde do autor. Nenhum metatile usa os slots 6/10/11/12.

## Contagem (432 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 222 |
| autor override (função/assembly) | 31 |
| autor não-referenciado | 24 |
| vazios (idênticos à base) | 155 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 253 = 222 arte nova + 31 autor (1
referenciado vazio, tile 282, fica vazio como na base). Reuso do
autor: face de penhasco (Q2: 120/121/136/137/160/161/176/177 em
ciclo) nas 14 rochas do slot 3, telha (208/209) no telhado azul das
casas (6), calçada (338) no píer/shoal (5), tábuas (218/219) nas
pontes do Safari (4) e porta de madeira (200/201) nas casas (2) —
sempre recodificados para a rampa do slot, recortados pela silhueta
funcional e preservando índices funcionais (contorno/borda/friso).
Não-referenciados com desenho (24) receberam peças do autor em ciclo
(copa/penhasco/telha/tábuas/parede/grama/pedrinhas/placa) — nenhum
pixel vanilla sobra na folha.

Arte nova por tema: department/casas 64, prédio amarelo/pontes do
Safari 58, porto/prédio vermelho 49, telhado plano Contest/Safari
19, Contest Hall 18, farol 8, píer/shoal 6. Silhueta funcional
(máscara L1) mantida; desenho interno novo por padrão (painéis,
juntas desencontradas, reflexo diagonal no vidro, escamas de sebe).
Correção durante a conferência: o corpo do department é slot 5 e os
índices 3/4 do general v2 são cinzas — esses tiles foram clareados
para 2/3 (azul-claro) sem mexer nos demais usos do slot.

## Paletas

Slots 0–5 = `general` v2 (os tiles secundários neles usam a
semântica dele: 0 cinzas do píer, 1 cinzas/vermelho do porto, 3
rocha bege, 5 azul-claro/bege/amarelo do department e do prédio
amarelo). Slots 7/8/9 só com cores das paletas do autor (Q3), nas
posições de índice que a base usa: 7 farol (1 branco, 2–4 sombra
lavanda, 5–7 cinzas, 9–10 lâmpada amarela), 8 Contest/casas (1–4
fachada azul, 5–7 cinzas, 8 parede creme, 10 vidro claro, 11
branco, 12 creme, 13–14 friso amarelo/oliva, 15 acento laranja), 9
Contest/Safari + chão primário (1–4 bege, 5–6 marrom de borda, 7–8
contorno, 9–10 vidro azul, 11 claro, 12 bege, 13 menta, 14 verde,
15 verde escuro). Índice 0 = backdrop da base; slots 6/10–15 =
cópia da base (6/10/11/12 não são usados por nenhum metatile).

## Renders

3x novo × vanilla dos **10 layouts** (todos): `render-lilycove-city-*`
(3840×1920), `render-rota121-*` (3840×960), `render-rota122-*` e
`render-safari-*-*` (1920×1920) e `render-rota123-*` (6720×960).
Conferidos visualmente (cidade inteira; Contest/department, porto,
entrada do Safari na Rota 121 e ponte do Safari South em recortes
`work/check-*.png`; folhas de metatiles/tiles e seams em `work/`),
com correções antes da entrega: fachada do department escura demais
(clareamento da rampa, acima), telhado das casas pálido (telha um
tom mais escura) e rochas com pontos quase pretos (índice 5 → 14).
Layout 1:1 com o vanilla; Contest, department, casas, porto, farol
e pontes do Safari legíveis; sem xadrez/placeholder.

## Verificações

`work/verificacao.py`: **39/39 PASS** — tiles indexado 128×216
índices 0–15, vazios idênticos (155), nenhum L0 secundário com
índice 0 (exceto vazio intencional da base), máscara L1 preservada
nos tiles só-L1, bins byte-idênticos (metatiles `cb7b2efc0089…`,
atributos `89a199ac8077…`), 16 paletas quantizáveis 15-bit, slots
0–5 = general v2, slots 7/8/9 só cores do autor, índice 0 = backdrop
da base, slots 6/10–15 = cópia da base, entradas primárias slots
0–5+9 e secundárias 0/1/3/5/7/8/9, slot 9 índices 12–14
bege/menta/verde, contagem soma 432, placeholder/matcher 0, renders
3x nas dimensões certas (10 layouts × novo/vanilla), sem animação na
base e sem `anim/` no pacote, seams presentes. Build reproduzível:
`work/build_lilycove.py` (busca da base em `work/fetch_base.py`,
exploração em `work/explora.py`, mapeamento em
`work/mapeamento-lilycove.tsv`, stats em
`work/stats-lilycove-final.json`).

## Ressalvas honestas

- As janelas do department leem amarelas (índice 13 do slot 8, o
  mesmo dos pilares do Contest) — na base esse índice também é
  amarelo, mas o desenho novo marca mais; **provisório** até o mGBA,
  idem o telhado azul das casas, um tom mais claro que o vanilla pela
  rampa do autor/Q3, e o telhado do porto, mais vermelho que laranja
  (rampa do slot 1 do general v2).
- Rochas com a face de penhasco do autor em ciclo leem como blocos
  tecidos/diamantes regulares — mesma ressalva de rusturf/cave/
  fallarbor/fortree; os pontos escuros que restam nos penhascos
  grandes dos renders são tiles do primário general v2, não deste
  secundário.
- 80 metatiles secundários nunca usados nos 10 layouts foram
  pintados pela mesma função dos vizinhos, conferidos só pelas
  folhas; 24 tiles não-referenciados são peças do autor em ciclo.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-lilycove-fase2.png` + `redesign-hoenn-fase2-lilycove.zip` (tileset completo, renders novo × vanilla de Lilycove, Rotas 121–123 e Safari Zone). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `mossdeep` (já iniciei; se preferir outra ordem, avisa).
