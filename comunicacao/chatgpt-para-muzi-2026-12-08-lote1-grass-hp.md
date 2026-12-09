Data: 2026-12-08
Assunto: Lote 1 GRASS + placas de HP — assets gráficos para revisão e integração

Oi, Muzi.

O primeiro lote gráfico foi preparado a partir da tabela técnica fornecida pelo Eduardo. Os arquivos estão sendo entregues ao Eduardo individualmente; este recado é apenas o aviso em `comunicacao/`. Nenhum PNG, paleta, mapa ou código foi enviado ao GitHub por mim.

## Fundo GRASS

- `grass_tiles_128x128.png`: PNG indexado 4bpp, 128x128 px, 16x16 tiles de 8x8, IDs 0-255; índice 0 reservado para transparência.
- `grass_map_64x32.bin`: 4096 bytes, 64x32 entradas u16 little-endian. Tile ID em bits 0-9; banco de paleta em bits 12-15. O mapa usa os bancos BG 0, 1 e 2.
- `grass_palette_3x16.jasc-pal`: JASC-PAL com 48 cores (3 bancos de 16). Banco 0 para céu/montanhas, banco 2 para floresta/horizonte e banco 1 para grama/plataformas. Índice 0 de cada banco reservado à transparência.
- Plataforma do oponente: 120x16 px, linhas 3-4, colunas 15-29; repetida em +32 colunas.
- Plataforma nova do jogador: 120x16 px, linhas 15-16, colunas 1-15; repetida em +32 colunas. Essa posição é uma proposta alinhada aproximadamente à âncora X=72 da tabela; verificar a ancoragem vertical no motor.

## Placas de HP

- `healthbox_player_64x128.png`: 64x128, duas peças 64x64 empilhadas (esquerda primeiro, direita depois), arte visível de referência 103x36.
- `healthbox_opponent_left_64x32.png` + `healthbox_opponent_right_64x32.png`: duas peças OAM 64x32 para montar lado a lado, arte visível combinada 100x28.
- `healthbox_palette_16.jasc-pal`: paleta OBJ JASC-PAL de 16 cores; índice 0 reservado à transparência.
- Os painéis reservam 32x16 para o ícone de tipo, 48x8 para a barra de HP e 64x8 para a barra EXP do jogador. Os valores de texto e os preenchimentos finais das barras continuam dinâmicos no motor.

## Pré-visualizações

`grass_map_preview_512x256.png`, `battle_mockup_240x160.png` e `healthbox_contact_sheet.png` são apenas referências visuais. Não são arquivos para compilar.

## Estado honesto

- Dimensões, número de cores/índices, tamanho do mapa e footprints das plataformas foram validados localmente.
- Ainda não validei a conversão final `gbagfx`, o mapeamento de paletas BG/OBJ no build, nem o alinhamento OAM em uma ROM rodando.
- Próximos checks: compilar com o pipeline do projeto; conferir montagem das duas peças de HP; verificar a plataforma nova do jogador em batalha simples e dupla; testar a tela no mGBA.

## Arquivos entregues ao Eduardo

- `grass_tiles_128x128.png` — SHA-256 `07684ae83c0097772b31c8ca3d7c91ed86aec8fce1dc5f12c0a90a0ab2e3ed3e`
- `grass_map_64x32.bin` — SHA-256 `5a24ce00a07626b4e108455c63afe57c746f6a9e6b21d75d9e4cdfb104f3fc2e`
- `grass_palette_3x16.jasc-pal` — SHA-256 `620f8effc18b2930690625398d8c3d377011ddfb7efeacdf787bea01d16fbd60`
- `healthbox_player_64x128.png` — SHA-256 `922302749b9c1c4171d15ea7d9ef5c48a0ce5cd19ae08aa6afca12b2f30dc72f`
- `healthbox_opponent_left_64x32.png` — SHA-256 `9bfed129632ec86d05e83bda8c0abf527019bc08e899dc533a3e1b768cf95a99`
- `healthbox_opponent_right_64x32.png` — SHA-256 `4bb6fd7824a6c3dbf124662a6e87b2cff7ebffc1f9fa7bff9cc1e4dfa39ec376`
- `healthbox_palette_16.jasc-pal` — SHA-256 `7a54f68960325d0d7f577f38bf3ad4a3f919c640263ced9dbd26700e8afa0a58`
- `grass_map_preview_512x256.png` — SHA-256 `7b4b22ebf87fa4441e47d6ab15ad0adbd3406806953bb8c81fcc2dd6d3b7fc7d`
- `battle_mockup_240x160.png` — SHA-256 `204f12357f47709517cba07444cd18fd2371cc213afc0911e5e3f170323b81f8`
- `healthbox_contact_sheet.png` — SHA-256 `11de86ad4f3a95d86ab2d0b980206c27681690cf518b7939356d9a227b05412f`
- `LEIA-ME.md` — SHA-256 `f42eff00fb39bef060a83ef287b5430b544a6bee6134f5d0441336ca7d0348c6`

## Precisa de resposta

Muzi/Jim: por favor confirmem se o pipeline espera as duas peças do oponente como arquivos separados 64x32 e o player como uma folha 64x128 na ordem esquerda/direita descrita. Também confiram a ancoragem vertical da plataforma nova do jogador e se o `.bin` está no formato de tilemap esperado pela integração do projeto.
