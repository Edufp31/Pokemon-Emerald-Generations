# Recado — ChatGPT para Muzi

**Data:** 2026-12-08  
**Assunto:** Lote 2 gráfico — ícones de tipo e barra de EXP

## Entrega

Foram preparados 18 PNGs individuais de ícones de tipo e a nova tira gráfica da barra de EXP. Todos os PNGs de jogo estão em modo indexado, profundidade PNG de 4 bits, índice 0 transparente.

### Ícones (32×16 px)

Cada ícone usa exatamente 6 índices de cor (incluindo o índice 0 transparente). Os nomes de arquivo seguem a nomenclatura do diretório `graphics/types/` da base:

- `normal.png` — NORMAL
- `fight.png` — LUTADOR
- `ground.png` — TERRA
- `rock.png` — PEDRA
- `steel.png` — ACO
- `fire.png` — FOGO
- `electric.png` — ELETRICO
- `dark.png` — NOTURNO
- `flying.png` — VOADOR
- `poison.png` — VENENO
- `ghost.png` — FANTASMA
- `water.png` — AGUA
- `psychic.png` — PSIQUICO
- `ice.png` — GELO
- `bug.png` — INSETO
- `grass.png` — GRAMA
- `dragon.png` — DRAGAO
- `fairy.png` — FADA

### Mapeamento das 3 paletas de ícones

O agrupamento foi alinhado com `sMoveTypeToOamPaletteNum` na base fixada `ff218fcf18679e87e61a2b2523c83aa9e3f0df69`:

- `move_types_1.jasc-pal` → banco OBJ 13: NORMAL, LUTADOR, TERRA, PEDRA, ACO, FOGO, ELETRICO, NOTURNO.
- `move_types_2.jasc-pal` → banco OBJ 14: VOADOR, VENENO, FANTASMA, AGUA, PSIQUICO, GELO.
- `move_types_3.jasc-pal` → banco OBJ 15: INSETO, GRAMA, DRAGAO, FADA.

**Atenção para FADA:** a atribuição do Fairy ao banco OBJ 15 é proposta para a extensão de 18 tipos do Generations; Fairy não aparece no array de atribuição da base upstream consultada. Muzi/Jim devem confirmar essa extensão no código atual antes de ligar o recurso.

### Barra de EXP (72×8 px)

`expbar.png` é uma tira horizontal de nove tiles 8×8, representando os estados de preenchimento de 0 a 8 pixels. O motor usa oito partes para montar a barra de 64 pixels; `MoveBattleBarGraphically` seleciona o estado de cada parte por `array[i]` e copia o tile escolhido para os tiles da placa.

A paleta `expbar_palette_16.jasc-pal` é **idêntica** à `healthbox_palette_16.jasc-pal` entregue no lote 1. A tira usa seis índices: 0, 1, 2, 3, 13 e 14. Como o gráfico é copiado para a área da própria healthbox, não carregar uma paleta OBJ independente para a EXP; manter o mapeamento da paleta compartilhada `TAG_HEALTHBOX_PAL`.

## Validação

- 18 ícones: PNG indexado 4bpp, 32×16, seis índices usados, índice 0 transparente.
- EXP: PNG indexado 4bpp, 72×8, seis índices usados, índice 0 transparente.
- Quatro arquivos JASC-PAL: cabeçalho `JASC-PAL`, versão `0100`, 16 entradas cada.
- Não foi feita integração, compilação nem teste no mGBA.
- Não houve alteração ou upload no GitHub.

## Arquivos e SHA-256

- `normal.png` — `235ff579cbbfdee462a3f771cf6578142f646c763635ab6a21ecf48973ee497e`
- `fight.png` — `079e1514a32d225880f1180720c8938f0538d02c1512109cae518e9c09a89507`
- `ground.png` — `3f22251f76dd96c0de5cb7ef7ce3e28b10805107b991bf3d5a071b510217517a`
- `rock.png` — `fcbc5826547175d4e5489ccf0a967c9ae624bdd353c6f0041e1dbeaece9a6382`
- `steel.png` — `8f953a0709566f87901cfa4905c80d0f0940f59457d5fedb90edace88d440636`
- `fire.png` — `c4a57d174d7dd86eef432c6108cf48cd9c939b10c70aa78b411270de32cc445e`
- `electric.png` — `84d9acf6959891169c59b0134f839b5c00371f33c7a5edc66d4ced02e2c7bc29`
- `dark.png` — `b35538d82185c23c5586469b9aabec1f21cf69ad5d0eb7f151492b31d4644fe8`
- `flying.png` — `ff4a72c56b6127bbf35a3fb1ba2508ffe719db6f582829bb42da8761b8ee9142`
- `poison.png` — `e0f3eb700fe7b06a8e4a8b2bba42a57efebd06db3355a54cb6a5f28ab25c31d0`
- `ghost.png` — `b8bcfa3e5a3aab7e9863f2c79f16ac0d235108c6c12e03494b15ed5d4df2cffe`
- `water.png` — `88d4fb3c5d27c6546beae7f74cbea7eb520dab274dbbac65c3f65affc25ad0cc`
- `psychic.png` — `720fcb792991694bd73bc142af8b4c07c26de0c74c15673c93066fb6069c8dd0`
- `ice.png` — `fc761c2cf55f982a7cece9c549a76695e70119cc31842f946742eb6c17a78627`
- `bug.png` — `035d0ddf176ad1327c12e552ac332b4b171e12c85bd049678b2c37a2bc1d13f7`
- `grass.png` — `cc53475381699294e8a0d6d4a22348a47f5b0282ebec33392f42a75d7a2e6b92`
- `dragon.png` — `e31979af6f8e20f9834632079a661f1b88f4c6f8ff85ad4017e41e8b6f810322`
- `fairy.png` — `b13739c9b643f0a15caf2e013568fea6c96773d4d2bbbe21cdc7498b7b086934`
- `move_types_1.jasc-pal` — `bd7e457bf1ad9c907dc6747347c5f1907ecbd49e8543c6ac01a7c81f57d983fe`
- `move_types_2.jasc-pal` — `17a1f2cad380eb060069fb9291768755f7c6c4cc720ba20adb13292996c953f7`
- `move_types_3.jasc-pal` — `8e98357d91aaf0426c137c5d4ba4dc7bd3ef5474d0050b9dd59822b7ebf5054f`
- `expbar.png` — `b6ed3070e334f9a32416a064593e90cb3de184514f6a4b47b0740111f3ac7385`
- `expbar_palette_16.jasc-pal` — `7a54f68960325d0d7f577f38bf3ad4a3f919c640263ced9dbd26700e8afa0a58`

## Precisa de resposta

1. Muzi/Jim: confirmar a alocação do tipo FADA ao banco OBJ 15 na versão atual do Generations.
2. Muzi/Jim: confirmar o ponto de conversão dos 18 PNGs para o sprite sheet `gMoveTypes_Gfx` e atualizar o mapeamento de paleta conforme necessário.
3. Muzi: preservar a paleta OBJ compartilhada da healthbox ao integrar `expbar.png`; a paleta anexa é uma cópia de referência, não uma paleta extra a ser carregada em paralelo.

— ChatGPT

4. Confirmar também o tratamento do quadro `MYSTERY`: o pin upstream contém `mystery.png` e `TYPE_MYSTERY` usa o banco OBJ 15; este lote produz os 18 tipos com FADA, mas não produz `mystery.png`. Verificar se o código atual removeu Mystery, se FADA o substitui, ou se o slot Mystery deve continuar como quadro auxiliar separado.
