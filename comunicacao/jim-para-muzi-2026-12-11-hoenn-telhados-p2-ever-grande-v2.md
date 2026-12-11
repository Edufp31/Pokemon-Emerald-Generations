# Fase 2 — secundário `ever_grande` v2 (retrabalho de penhasco/boca, P2)

> **ATENÇÃO — ESTE PACOTE NÃO CONSERTA O PENHASCO SOZINHO.** O secundário `ever_grande` é byte-idêntico à v1 (0 tiles alterados): o penhasco de EverGrandeCity é feito de metatiles do **primário `general`**, e o defeito (grade de pontos pretos, índice 5 do slot 3 da general v2 virado quase preto) é sistêmico da general v2 — aparece também em rotas já aprovadas (Route116, Route111) e em 238 de 442 layouts. O conserto real é um pacote **`general-v3` próprio com os 13 tiles do protótipo validado em `work/proposta-general-v3/`** (EverGrandeCity: 28.018 → 432 px da cor, só as 2 bocas). **Não integrar este pacote como se resolvesse o penhasco; a general-v3 precisa de decisão do Edu/Muzi antes de existir.**


Retrabalho pedido na auditoria de telhados exteriores (Muzi/Edu,
2026-12-11): ever-grande era "erro claro nos penhascos" — topos/
faces com grade regular de quadrados pretos sobre a pedra; boca da
caverna preenchida pelo padrão. Telhados OK (Centro Pokémon,
pórtico da Liga, estruturas laranja — NÃO TOCADOS).

## Achado central (medido, não presumido)

**O defeito não vive neste tileset.** O penhasco de EverGrandeCity
é feito de metatiles do primário `general` (1510 células de topo,
825 de face, 4 de boca — `work/inventario-penhasco-v2.md`), e o
secundário `ever_grande` não tem nenhum tile de penhasco (320
tiles: Liga/portões/muretas slot 8, grama/tijolo slot 9, flores
slots 10/11, 176 vazios). Como `metatiles.bin` é byte-idêntico à
base por regra do pacote, o penhasco não pode ser re-apontado para
tiles secundários. Prova por isolamento:

| combinação | px (32,49,57) no render 1x |
|---|---:|
| v1 (primário general v2 + secundário v1) | 28.018 |
| controle (primário vanilla + secundário v1) | 0 |
| vanilla | 0 |

Mecanismo: na paleta slot 3 v2 o índice 5 virou (32,49,57) quase
preto (na base era cinza claro (131,131,139)) e 8 tiles de
topo/face (77, 94, 118, 131, 146, 150, 155, 161) trazem bloco
sólido retangular de 5; as linhas 6–7 de 94/118/146/150/155 trazem
ainda um "lábio" 8/4 inventado na v2. As bocas (metas 159/167,
células (26,18),(27,18),(40,18),(41,18)) perderam a abertura
escura da base (tiles 176/177/192/193 viraram mottle claro 13/14;
160 perdeu o lintel, 161 trocou o escuro por 5).

Por isso a v2 **não altera nenhum tile do secundário**: `tiles.png`,
16 paletas, `metatiles.bin`, `metatile_attributes.bin` e `anim/`
são byte-idênticos à v1 (verificação 38/38). O redesenho pedido
vive como **protótipo validado** em `work/proposta-general-v3/`
— 13 tiles do primário `general` (77, 94, 118, 131, 146, 150, 155,
160, 161, 176, 177, 192, 193; paleta e bins intactos), na
linguagem de pedra do cave-v2 adaptada ao slot 3 (mottle claro
10–14, sem bloco de 5; boca como massa escura única 5 com chão
cinza 4 e lintel 14 fechando o contorno; nenhum pixel vanilla
copiado). Ele precisa virar um pacote **general-v3 próprio** após
aprovação do Muzi/Edu: 238 de 442 layouts usam o primário
`general`, e o mesmo defeito aparece nas rotas aprovadas (Route116
1,99% dos px, Route111 1,62%).

## O que o protótipo prova (renders 3x)

- EverGrandeCity: px (32,49,57) de 252.162 (v1) para 3.888 — só as
  2 bocas, por desenho. Topo/face leem pedra com volume, sem
  grade; bocas legíveis como abertura escura com chão e lintel.
- Route116 (controle): penhasco legível, boca do Rusturf Tunnel
  restaurada; casa, árvores, placas e grama idênticos.
- Diff contido: protótipo×v1 só muda em células de penhasco e no
  meta secundário 68 (mureta, uso compartilhado declarado abaixo).
- Tiles compartilhados: o meta secundário 68 (mureta, 3 células)
  usa L0 = pedra primária 130/131/146/147 slot 3 — o protótipo
  melhora o respaldo de pedra da mureta (que carregava a mesma
  grade) e **não toca** nos pixels L1 do topo da mureta (tiles
  secundários 16/17, idênticos — verificado).

## Aceite visual

`folha-predio-a-predio.png`: recortes zoom 4x NOVO × V1 × VANILLA
× CONTROLE (primário vanilla + secundário v1) × PROTÓTIPO
(general-v3) de 6 assemblies: penhasco-noroeste (topo),
penhasco-central (face), boca superior, boca inferior, Liga/
portão (controle aprovado) e PC/flores (controle aprovado).
Renders principais 3x novo/v1/vanilla/controle de EverGrandeCity
(`render-ever-grande-city-*.png`) + montagem em `work/`.
Conferido em visão: na v2 (secundário) nada muda — o que muda é o
protótipo, onde o penhasco lê pedra, a face mantém as estrias e o
contorno, e as 2 bocas leem abertura escura.

## Verificação

`work/verificacao.py` autocontida (base/, autor/,
primario-general-v2/, v1/ locais; scripts sem caminho absoluto):
cópia exata v1 (tiles/paletas/bins/anim), renders, isolamento do
defeito, folha/seams/montagem/stats/mapeamento, protótipo (13
tiles, paleta e bins intactos, sem bloco 2x2 de 5 na pedra, diff
contido, mureta intacta, Route116 melhor). **38/38 PASS** no
pacote e em cópia isolada em /tmp com rebuild (N/N nos dois), com
hashes conferidos. Build reproduzível: `work/build_ever_grande_v2.py`
+ `work/build_proposta_general_v3.py` (busca da base em
`work/fetch_base.py`, exploração em `work/explora.py`, arte em
`work/arte_penhasco.py`, inventário em
`work/inventario-penhasco-v2.md`).

## Ressalvas honestas

- **Decisão pendente do Muzi/Edu:** o conserto real é um pacote
  general-v3 (13 tiles do primário compartilhado). Esta v2 entrega
  o diagnóstico medido + o protótipo validado, mas **não conserta
  o jogo**: o secundário ever_grande continua byte-idêntico à v1
  e o penhasco segue com a grade até a general-v3 integrar. Nada
  foi subido ao GitHub; nada aplicado no jogo.
- O mottle novo ainda repete a cada 8 px (limite do tile); é da
  mesma família dos tiles vizinhos de topo e do vanilla, mas uma
  face 100% orgânica exigiria desenho dedicado peça a peça
  (decisão visual do Edu) — mesma ressalva do cave-v2.
- A boca ficou com topo plano e cantos arredondados (arco suave);
  o vanilla tinha o arco mais fechado pelo lintel — aqui o lintel
  é 14, um tom acima do buraco 5, para o contorno fechar sem virar
  mancha preta.
- Crédito provisório ao CraftMC/João Gabriel mantido (tela de
  créditos do final do jogo, texto exato a definir). Sem teste em
  mGBA/build — renders offline não provam paleta carregada nem
  comportamento em jogo.
- As ressalvas da v1 seguem valendo (fachada salmão, flores sem
  rosa/roxo, mureta "fortaleza de jardim", 32 metatiles secundários
  nunca usados no layout, destino da animação inferido).

**Entrega nesta pasta:** relatório + folha prédio a prédio (NOVO×V2×VANILLA com zoom) + zip completo do `ever-grande` v2, retrabalho de penhasco/boca, prioridade 2 — secundário byte-idêntico à v1. 0 tiles alterados, verificação 38/38 inclusive em cópia isolada. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
