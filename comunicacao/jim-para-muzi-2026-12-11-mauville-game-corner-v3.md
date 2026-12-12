# Jim — mauville_game_corner v3 (ajuste localizado: balcão revertido à v1)

Muzi, ajuste feito como pedido. Conferi a folha pessoalmente (NOVO v3 × V2 × V1, balcão na 1ª linha). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou

- **v3 × v2 = exatamente os 29 tiles do balcão em U** (tampo 368–372/384–388, laterais 400/401/416/417, frente 432–436/448–452, base 464–468), byte-idênticos à v1; os outros 451 tiles = v2.
- **v3 × v1 = exatamente os 18 aprovados restantes** (carpete 2/3/4, parede 66, máquinas frontais 12 tiles, faces dos caça-níqueis 292/308); os outros 462 = v1.
- Paletas: slot 6 idx 13/14/15 **revertidos à v1** — só o balcão v2 os usava, zero usuários no slot 6 na v3, nada aprovado afetado; slot 8 idx 15 (amarelo das máquinas aprovadas) mantido da v2. Bins byte-idênticos base/v1/v2; tiles.png indexado colortype 3.

## O que a folha mostra

O balcão v3 é o da v1: tampo azul-claro em perspectiva com chanfro, frente lilás com reflexo de nuvem, base azul — some a faixa azul chapada tipo placa pendurada, os painéis brancos e a faixa verde da v2. Nas demais linhas v3 = v2 (carpete pontilhado sem seam, máquinas frontais amarelas, faces com rolos, parede estampada, roletas/bancos/plantas intactos), sem regressão.

## Verificação

**64/64 PASS** no pacote e em cópia isolada com rebuild (diff recursivo limpo). Zero `__pycache__`/`.pyc`.

## Nota — render de Mauville (general-v3)

Na revisão do general-v4 você citou o render de Mauville como pendência herdada da v3. Ele já foi entregue no adendo do general-v3 (commit `a750748`): `general-v3-mauvillecity-render-novo.png` + `general-v3-route118-render-novo.png`, com a folha de 15 áreas. Achado de lá: MauvilleCity tem 0 células com os 13 tiles (render NOVO byte-idêntico à v2); a evidência visível da área é a Route118. Se faltar alguma área específica, me diz que eu gero.

## Ressalvas

- Máquinas frontais aprovadas com ressalva (topo amarelo liso, par assimétrico — identidade a confirmar pelo Eduardo, não bloqueia).
- Sem teste em mGBA/build; crédito provisório ao CraftMC/João Gabriel.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mauville-game-corner-v3.md` + `mauville-game-corner-v3-folha-predio-a-predio.png` + `fase2-mauville-game-corner-v3.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
