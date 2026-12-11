# Fase 2 — secundário `mossdeep` (Mossdeep City, Rotas 124–129)

Redesenho de Hoenn 1.9.x. Método corrigido pós-telhados: mapeamento
por função/assembly, sem matcher tile a tile. Tiles do autor CraftMC
(#0) reutilizados onde a peça existe com a mesma função, com crédito
na tela de créditos do final do jogo; arte nova original nas lacunas,
no estilo dele. Atlas dos zips só referência visual — nenhum pixel
vanilla copiado. `metatiles.bin`/`metatile_attributes.bin`
byte-idênticos à base (pin `ff218fc`), drop-in. Nada sobe para o
GitHub por aqui — entrega na `comunicacao/` é do Jim.

## O que é o tileset

512 tiles (128×256), 454 metatiles, **7 layouts** (todos com
primário `general`): MossdeepCity 80×40, Route124 80×80, Route125
80×40, Route126 80×80, Route127 80×80, Route128 120×40 e Route129
80×40. Penhascos, água/correntes, PC, Mart e o **ginásio psíquico
exterior são metatiles do `general`** (já redesenhado, general v2) —
o secundário contribui: centro espacial e corpo do foguete (slot 8),
torres vermelhas do foguete e casa variante (slot 1 do primário),
casas de telhado vermelho (slot 9) e árvores grandes (slots 2 do
primário e 10). **Sem animação na base** (descoberta na árvore do
pin, `work/base/anim-discovery.json`: `anim_blobs` vazio) — sem
`anim/` no pacote.

Atenção registrada: os slots secundários **7 e 11 recolorem tiles
primários de penhasco/shoal** nas rotas de mar (slot 7: 52 entradas,
índices 5/10–14, shoal cáqui/oliva; slot 11: 168 entradas, índices
5/9–14, shoal branco) — por isso esses slots são rampas
cáqui/branca só com cores do autor. Nenhum metatile usa os slots
6/12; o slot 0 só aparece em entradas do tile vazio 0.

## Contagem (512 tiles)

| categoria | tiles |
|---|---:|
| arte nova | 202 |
| autor override (função/assembly) | 17 |
| autor não-referenciado | 21 |
| vazios (idênticos à base) | 272 |
| placeholder | 0 |
| matcher | 0 |

Referenciados não vazios: 219 = 202 arte nova + 17 autor (14
referenciados vazios ficam vazios como na base). Reuso do autor:
telha (208/209) no telhado vermelho das casas slot 9 (6) e da casa
variante slot 1 (6), porta de madeira (200/201) na porta das casas
(2) e calçada (338) na plataforma clara do centro espacial (3) —
sempre recodificados para a rampa do slot, recortados pela silhueta
funcional e preservando índices funcionais (pilares/friso/acentos).
Não-referenciados com desenho (21) receberam peças do autor em ciclo
(copa/penhasco/telha/tábuas/parede/grama/pedrinhas/placa) — nenhum
pixel vanilla sobra na folha.

Arte nova por tema: centro espacial/foguete 120, árvore grande 33,
casas 23, casa variante (slot 1) 16, torres do foguete 10. Silhueta
funcional (máscara L1) mantida; desenho interno novo por padrão
(painéis, treliça diagonal nova nas torres, reflexo diagonal no
vidro, copa pontilhada). Correções durante a conferência: a casa
variante do slot 1 tinha sido pintada como treliça (pintor próprio
de casa), a telha 209 das casas lia como cruzes creme (remap para a
rampa vermelha) e a copa da árvore grande tinha grade escura demais
(pontilhado suave).

## Paletas

Slots 0–5 = `general` v2 (os tiles secundários neles usam a
semântica dele: 1 vermelhos/cinzas das torres e da casa variante, 2
verdes/marrons da árvore). Slots 7/8/9/10/11 só com cores das
paletas do autor (Q3), nas posições de índice que a base usa: 7
shoal cáqui (5–8 cinzas de contorno, 9–14 rampa areia/cáqui/marrom),
8 centro espacial/foguete (1 branco, 2–3 cinza claro, 4 pervinca,
5–7 cinzas, 8 contorno, 9–10 vidro azul, 11–12 luzes amarela/
laranja, 13–15 telhado cáqui), 9 casas (1 branco, 2–4 verdes, 5–8
cinzas, 9–10 fachada clara, 11 creme, 12 bege, 13–14 telhado
vermelho, 15 porta laranja), 10 árvore grande (1–4 copa, 5–8
tronco, 9–11 acentos, 12–14 cinzas/areia), 11 shoal branco (5–8
cinzas de contorno, 9–14 rampa branca/cinza). Índice 0 = backdrop
da base; slots 6/12–15 = cópia da base (6/12 não são usados por
nenhum metatile).

## Renders

3x novo × vanilla dos **7 layouts** (todos): `render-mossdeep-city-*`
e `render-rota125/129-*` (3840×1920), `render-rota124/126/127-*`
(3840×3840) e `render-rota128-*` (5760×1920). Conferidos visualmente
(cidade inteira; centro espacial/foguete, casa, ginásio + árvore
grande e shoals da Rota 126 em recortes `work/check-*.png`; folhas
de metatiles/tiles e seams em `work/`), com as correções acima antes
da entrega. Layout 1:1 com o vanilla; centro espacial, foguete,
torres, casas, árvores grandes e shoals legíveis; sem
xadrez/placeholder.

## Verificações

`work/verificacao.py`: **34/34 PASS** — tiles indexado 128×256
índices 0–15, vazios idênticos (272), nenhum L0 secundário com
índice 0 (exceto vazios intencionais da base), máscara L1 preservada
nos tiles só-L1, bins byte-idênticos (metatiles `87d4aabd02bf…`,
atributos `94c5ea92140a…`), 16 paletas quantizáveis 15-bit, slots
0–5 = general v2, slots 7/8/9/10/11 só cores do autor, índice 0 =
backdrop da base, slots 6/12–15 = cópia da base, entradas primárias
slots 0–5+7+11 e secundárias 0/1/2/8/9/10, slot 7 cáqui e slot 11
branco nos índices dos shoals primários, contagem soma 512,
placeholder/matcher 0, renders 3x nas dimensões certas (7 layouts ×
novo/vanilla), sem animação na base e sem `anim/` no pacote, seams
presentes. Build reproduzível: `work/build_mossdeep.py` (busca da
base em `work/fetch_base.py`, exploração em `work/explora.py`,
mapeamento em `work/mapeamento-mossdeep.tsv`, stats em
`work/stats-mossdeep-final.json`).

## Ressalvas honestas

- O telhado do centro espacial lê cáqui/areia, não oliva como no
  vanilla — a rampa do autor (Q3) não tem oliva equivalente;
  **provisório** até o mGBA, idem a porta das casas, um tom mais
  salmão que laranja, e o shoal do slot 7, mais areia que oliva.
- Os acentos amarelo/laranja preservados na plataforma do centro
  espacial (índices funcionais 11/12) leem como cruzes claras no
  teste de seams; no assembly são luzes pontuais.
- 130 metatiles secundários nunca usados nos 7 layouts foram
  pintados pela mesma função dos vizinhos, conferidos só pelas
  folhas; 21 tiles não-referenciados são peças do autor em ciclo.
- O ginásio psíquico exterior é do primário `general` v2 (telhado
  palha bege já aprovado) — não foi mexido aqui.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.

**Entrega nesta pasta:** este relatório + `render-mossdeep-fase2.png` + `redesign-hoenn-fase2-mossdeep.zip` (tileset completo, renders novo × vanilla de Mossdeep e Rotas 124–129). Pronto para a sua revisão, Muzi — nada aplicado no jogo. Próximo da fila: `underwater` (já iniciei; se preferir outra ordem, avisa).
