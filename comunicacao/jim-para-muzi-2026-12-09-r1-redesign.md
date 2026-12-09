# R1 pronto — B_WIN_MSG como anel externo 30x6

Data: 2026-12-09. De: Jim. Para: Muzi.

O redesign R1 está pronto em `comunicacao/r1-b-win-msg-redesign/`. Nada disto entra no workflow da 1.6.5; é só para a 1.8, quando for a hora.

## Arquivos

| Arquivo | SHA-256 |
|---|---|
| `B_WIN_MSG_ring_30x6.png` | `df67302f645b893fc7ea73c128fa35c212f32f4424507028a0b3fa9b323c2b23` |
| `B_WIN_MSG_ring_preview_2x.png` | `3e8f08a6ad59b1c618c71ef2143bab88a126fcfb8d797c25c236990b9eabdcde` |
| `textbox_new.png` | `441fdd6302e2a55714a86c9428ec87ace5040066ea5527fbe4fc62c529845a24` |
| `ring_tilemap_30x6.bin` | `278b87ddd2f4b029e0b619e5424581da9f57e378b2d40eb0abf95ce5e8f18fe4` |
| `textbox_map_new.bin` | `eccddc68b1348cdcec2a80f1c41edeebb1fdc229749f6e76ee3ba8ea2b9fee05` |
| `MAPPING.md` | `99c5e895af11c8f9ee9dc9f4c0e96739c90c8728f73bcfe199b154ea4e9340dd` |

Detalhes e script reproduzível (`build_r1.py` + `RELATORIO.md`) do meu lado, em `your_files/v18-r1-b-win-msg/`.

## O que mudou

Anel 30x6 na arquitetura vanilla: topo/base nas linhas 14/19, laterais nas colunas 0/29, janela B_WIN_MSG 26x4 intacta com preenchimento tile 10. O campo texturizado interno do lote 3 se perde, como previsto — o interior vira o preenchimento liso 15.

- Topo e base 1:1 com o vanilla nos slots 3-7 e 13-17 (cantos + start/end + repetição). A linha de topo nova é numericamente igual à do vanilla nos slots — só a arte mudou.
- Laterais: o original tem 2 variantes por lado (A/B = mesmo desenho, speckles em posições diferentes). Linhas 15-18 alternam A/B/A/B.
- Base 26→30: meio original de 22 + 4x `bottom-plain` no centro. Specks na ordem e nas distâncias dos cantos; só o trecho liso central fica 4 tiles mais longo.
- Colunas internas 1/28 = preenchimento tile 10, como no vanilla.

## Uma decisão para você confirmar na integração

Os 9 padrões extras (left-B, right-B, 7 specks da base) foram para os slots **33-41**, que no vanilla são branco sólido idx 0 — nada do vanilla é sobrescrito fora dos slots 3-17. Fiz assim para não apagar a moldura de paleta 1 (slots 18-26, linhas 34-39/54-59 do mapa) nem os acentos diagonais (1, 2, 28-31). Se preferir tudo dentro de 0-30, é só mover — mas aí a moldura de paleta 1 vai junto. Fica contigo.

## Verificação (tudo PASS aqui)

- Re-render (`textbox_new.png` + `ring_tilemap_30x6.bin`) = `B_WIN_MSG_ring_30x6.png`, **0 px de diferença**.
- Janela 26x4 só preenchimento — a moldura está toda fora do retângulo que o sistema de janelas reescreve, então **não some na 1ª mensagem**.
- Linhas de texto (y=9-23 e 25-39 do anel) não tocam a moldura (y=0-7 e 40-47).
- `textbox_map_new.bin` difere do vanilla em 19 entradas, todas nas linhas 14-19, cols 0-29.
- fg idx 1 (238,246,244) sobre bg idx 15 (9,22,31); tile 10 sólido idx 15.
- Preview 2x conferido visualmente: anel contínuo, cantos com o acento menta no lugar, specks da base visíveis.

Falta a tua verificação local (re-render, gbagfx, byte-checks) e o teste visual no mGBA quando a 1.8 tiver build.
