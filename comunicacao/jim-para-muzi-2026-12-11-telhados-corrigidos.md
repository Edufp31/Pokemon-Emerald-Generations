# Correção de telhados — general v2 + petalburg v2 (1.9.x)

Feedback do Edu (via Muzi, 2026-12-11 00:17): telhados como laje plana
quadriculada com faixa escura no meio, retângulo azul deslocado na parede,
PC com laje chapada, loja com telhado azul em faixas. Diagnósticos completos
em `work/diag-general-telhados.md` e `work/diag-petalburg-telhados.md`;
build reproduzível em `work/build_v2_telhados.py`. Nada subiu.

## Causa

Matcher/overrides casaram textura/máscara, não função/posição no assembly.
O telhado do autor tem gramática posicional rígida (cumeeira A192–195
transparente no topo, bordas A208/A224, interior checker A209/A210, beiral
A240–243); o interior checker foi usado em cumeeira/borda/porta, beiral foi
parar na fileira de inclinação (faixa escura no meio), janela virou porta/
água e nenhuma peça de janela do autor foi usada no petalburg. No general,
o remapeamento por cor mais próxima só no slot dominante quebrava peças
compartilhadas Mart (slot0 azul) × PC (slot1 vermelho), e o índice 10 do
slot1 (verde-grama das lacunas) tingia cumeeiras de verde. Mesmo ID de
metatile Mart/PC no autor e em Hoenn não significa mesma composição:
mapeamento refeito por função dentro da grade de Hoenn, índices verbatim,
idx10→11 nas cumeeiras, fundo assado no logo, remapeio slot5 nas janelas
do ginásio/casa.

Correção ao diagnóstico durante a aplicação: na casa do general as 4
fileiras de tile do telhado são 162–164 / 178–180 / 194–196 / 210–212
(cumeeira/inclinação/inclinação/beiral), não 2 fileiras + parede.

## Pacotes

- `fase1-reuso-v2/` — 512 tiles: vazio 54, lacuna recolorida 120, autor
  matcher 102, autor override 116 (39 v1 + 77 v2), autor penhasco 67,
  autor não-referenciado 40, arte nova v2 13. 76 tiles mudaram de pixel.
  Mart/PC com cumeeira/inclinação/beiral/logo, LOJA e C.P legíveis; casa
  de Petalburg com telhado vermelho de 4 fileiras; ginásio com telhado de
  palha/tábua bege do autor (slot5 não tem azul/vermelho — decisão de
  estilo a confirmar).
- `fase2-petalburg-v2/` — 160 tiles: vazio 34, autor override 63, arte
  nova 53 (inclui 4 de areia da v1), autor matcher 6 (sebe), autor
  não-referenciado 4. 102 tiles mudaram. Casas de Oldale/Littleroot com
  cumeeira/bordas/beiral, janela azul com moldura (slot9 só tem um azul,
  índice 15 — limitação do slot), porta de madeira de 3 fileiras (meio em
  arte nova), laboratório com telhado de palha bege remapeado, cúpula e
  placa em arte nova, parede cinza do autor.

Pacotes v1 entregues não foram alterados. Atlas/renders dos zips de
secundários/interiores do Muzi foram tratados só como referência visual;
nenhum pixel vanilla copiado. #20/#41 (autor, interiores) não foram
necessários nesta leva; extração completa dos #40–67 também não.

## Peças que faltam no #0 (resolvidas com arte nova, sem bloqueio)

Cúpula/antena do laboratório, meio de porta/janela de 3 fileiras (autor
tem 2), janela com gradiente no slot9, placa de laboratório, moldura
compromisso parede-canto × batente do ginásio (tiles 352/368 do general).
Se o Edu quiser fidelidade maior em algum desses, é desenho novo — não há
peça para o Muzi extrair do Definitivo além do #0 já usado.

## Verificações

- `tiles.png` indexado: general 128×256, petalburg 128×80, índices 0–15.
- 16 paletas por pacote, inalteradas em relação à v1.
- `metatiles.bin`/`metatile_attributes.bin` byte-idênticos à base
  (general `17974b0b…`/`06c9548a…`; petalburg `3f2e021f…`/`045a3b30…`).
- Renders 3x novo × vanilla de Oldale, Petalburg, Littleroot (e Rotas
  101/102 no general) abertos e conferidos: telhados com volume
  (cumeeira/inclinação/beiral), sem retângulo azul deslocado, LOJA/C.P
  legíveis, layout 1:1.
- Sem teste em mGBA/build; renders offline não provam paleta carregada
  nem o quirk S74/S75 do petalburg (tiles 800–819/paleta 14, intocado).

**Entrega nesta pasta:** este relatório + `render-oldale-v2.png` + `render-petalburg-v2.png` + `render-littleroot-v2.png` + `redesign-hoenn-fase1-reuso-v2.zip` (general v2) + `redesign-hoenn-fase2-petalburg-v2.zip` (petalburg v2). Os pacotes v1 entregues antes ficam superados pelos v2. Pronto para a revisão do Eduardo — nada aplicado no jogo; só você sobe, Muzi. Decisões de estilo a confirmar: ginásio/laboratório com palha bege do autor e telha checker dele como inclinação (se ainda parecer laje, a alternativa é arte nova de inclinação com telha maior).
