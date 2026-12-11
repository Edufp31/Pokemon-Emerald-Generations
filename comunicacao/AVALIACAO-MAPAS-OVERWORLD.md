# Avaliação — adaptar os mapas/overworld do FireRed Definitivo para o Generations

**Data:** 2026-12-10/11 (BRT).
**Pergunta do Eduardo (22:57 BRT):** Pallet Town é muito bonita graficamente — dá para adaptar no mapa e nos sprites?
**Decisão do Eduardo (22:58 BRT):** a adaptação fica para uma atualização **FUTURA (1.9.x)**, a decidir depois — não entra na 1.9.
**Escopo desta avaliação:** só avaliar e reportar. Nada foi aplicado, nada foi copiado para o jogo, nenhuma CI.

## Veredito em uma frase

**Dá para adaptar, tecnicamente é simples — mas NÃO copiando os tiles do Definitivo:** os tiles do mapa dele são arte da Nintendo (estilo Gen IV, de Diamond/Pearl), não arte original do autor, então a autorização não os cobre; e mesmo que cobrisse, eles não cabem nos mapas de Hoenn. O caminho é **redesenhar Hoenn no mesmo estilo** (arte nova, usando o Definitivo só como referência visual) — um trabalho grande de pixel art, para a 1.9.x. Os sprites de overworld (jogador/NPCs) não dá para adaptar: são os do Fire Red vanilla, e nem são os personagens de Hoenn.

## 1. O que existe na ROM — tilesets

Tabela de tilesets em `0x2D4A94`, **40 entradas** (0–39): 2 primários (#0 e #12) e 38 secundários. Nomes vanilla (guia AdvanceMap):

| # | Tileset | Onde está | Situação |
|---|---|---|---|
| **0** | **Main Outside (primário — todo o exterior: cidades, rotas, florestas)** | tiles `0xEA1D68` e paletas `0xEA1B68`, **na expansão** | **TROCADO** — 640 tiles (20.480 bytes) |
| 1 | Pallet Town / Rota 1 | vanilla | original FR |
| 2 | Viridian City / Rotas 2, 22 | vanilla | original FR |
| 3 | Pewter City / Rota 3 | vanilla | original FR |
| 4 | Cerulean City / Rotas 4, 5, 9, 24, 25 | vanilla | original FR |
| 5 | Lavender Town / Rotas 8, 10, 12–14 | vanilla | original FR |
| 6 | Vermilion City / SS Anne / Rotas 6, 11 | vanilla | original FR |
| 7 | Celadon City / Rotas 7, 16–18 | vanilla | original FR |
| 8 | Fuchsia City / Safari Zone / Rotas 15, 19 | vanilla | original FR |
| 9 | Cinnabar Island / Rotas 20, 21S | vanilla | original FR |
| 10 | Indigo Plateau / Rota 23 | vanilla | original FR |
| 11 | Saffron City | vanilla | original FR |
| 12 | Main Inside (primário — interiores) | vanilla | original FR |
| 13 | PokéMart | vanilla | original FR |
| 14 | PokéCenter | vanilla | original FR |
| 15 | Mt. Moon / Victory Road / cavernas | vanilla | original FR |
| 17 | Museu de Pewter / casas | vanilla | original FR |
| 18 | Cable Club | vanilla | original FR |
| 19 | Bike Shop | vanilla | original FR |
| **20** | **Casa do jogador / casas com cozinha** | tiles `0xEA99F4` e paletas `0xEA97F4`, **na expansão** | **TROCADO** — 63 tiles (2.016 bytes) |
| 21 | Laboratório do Oak / Cinnabar Lab | vanilla | original FR |
| 22–41 | Ginásios, S.S. Anne, Viridian Forest, cavernas, etc. | vanilla | original FR |

**Só 2 dos 40 tilesets foram trocados.** Todo o resto é o Fire Red vanilla, intocado.

### O que a troca do #0 prova (medido na ROM)

- **Tiles e paletas na expansão** (`0xEA1D68` / `0xEA1B68`): o autor re-inseriu a arte lá de propósito — não é relocação em massa (só 2 de 40 entradas apontam para a expansão).
- **Metatiles (`0x29F6C8`), atributos (`0x070155`) e callback de animação (`0x082A1EC8`) na área vanilla:** o layout dos mapas e o comportamento (o que é andável, água, etc.) não mudaram — a troca foi **só de pixels + paletas**, um re-skin puro. Os mapas de Kanto continuam os mesmos; só a arte mudou.
- **A imagem vanilla do #0 sumiu da ROM:** só existem dois blobs de 20.480 bytes na ROM inteira — o #0 novo e o #12 (Main Inside). Sem a imagem vanilla para comparar byte a byte, a conclusão "trocado" se apoia na localização (expansão) + no visual (abaixo).
- **Render conferido** (`scratch-mapas/tileset0_pal0.png`, `tileset0_pal2.png`): árvores grandes e redondas em camadas, tufos densos de mato, caminho de terra — **o traço é o de Diamond/Pearl**. Os prédios (PokéCenter, ginásio, casas de telhado vermelho) mantêm as formas do Fire Red — eles vêm dos secundários, que são vanilla. É exatamente o que aparece no print de Pallet Town que o Eduardo mandou: casas e laboratório iguais aos do Fire Red, grama/árvores/flores novas.

### Origem do #0: Gen IV (Nintendo), não do autor

- **Veredito: os tiles do mapa derivam dos jogos Gen IV (Diamond/Pearl/Platinum) da Nintendo.** É o conjunto conhecido da comunidade ("tiles Gen IV para Fire Red"): arte da Nintendo adaptada para o formato GBA. O trabalho do autor foi escolher, converter e montar — não desenhar os tiles do zero.
- **Confiança:** alta para "derivado de Gen IV" (o formato das árvores redondas em camadas é inconfundível, e o inventário do vídeo concluiu o mesmo); média para "pixel idêntico ao de DP" (não dá para comparar byte a byte sem uma ROM de DP — e não vamos buscar uma).
- **Consequência legal: NÃO coberto pela autorização.** A autorização do CraftMC cobre só "sprites ou artes ORIGINAIS" dele. Tiles portados de Diamond/Pearl são propriedade intelectual de terceiros (Nintendo) — fora do escopo dela, mesmo com crédito.
- **Ressalva honesta:** o Eduardo ouviu no vídeo que o autor "refez todos os sprites" — isso vale para os sprites de Pokémon (e é a palavra dele, aceita). Para os tiles de mapa, a evidência na ROM aponta para porte de Gen IV, não para desenho original. Se ele quiser certeza absoluta, só perguntando ao autor.
- **Tileset #20 (casa do jogador):** trocado (63 tiles, na expansão), mas o render (`scratch-mapas/tileset20_players_house_pal0.png`) mostra móveis com as formas do Fire Red vanilla (cama, mesa com PC, TV). Não deu para confirmar se os pixels mudaram — os únicos outros blobs do mesmo tamanho (2.016 bytes) na ROM diferem dele, mas podem nem ser o #20 vanilla. Impacto visual pequeno de qualquer forma: é um único interior.

## 2. Sprites de overworld (jogador, NPCs)

Banco clássico de overworld em `0x3A3BB0`, **153 entradas** (o vanilla tem 154; a última é um sprite 64×64):

- **0 structs na expansão, 0 tabelas de imagens na expansão, 0 dos 1.803 frames na expansão.** Toda a pixel art está na área vanilla, no lugar original.
- **Render conferido** (`scratch-mapas/ow0_red_down.png`): o Red de pé, de frente — pose clássica do Fire Red.
- **Veredito: os sprites de overworld são 100% Fire Red vanilla (Nintendo), sem nenhuma modificação.** Nem o jogador nem os NPCs foram redesenhados.
- Dois detalhes de engine (não de arte): a tabela de ponteiros (`gObjectEventGraphicsInfoPointers`, `0x39FDB0` no vanilla) e os cabeçalhos de paleta (`0x3A5158`) foram **apagados** (`0xFF`) — a CFRU moveu o sistema de overworld para carregamento dinâmico. A arte em si não mudou de lugar nem de pixel.
- **O seguidor (Bulbasaur estilo BW no vídeo, quadro 206 s)** é um sistema à parte da CFRU, com sprites de overworld de Black/White (Nintendo). Não está no banco clássico e o armazenamento exato dele não foi localizado nesta avaliação (não há um bloco limpo de blobs do tamanho de frames de seguidor na expansão).
- **Para o Generations, nada a aproveitar aqui:** os OWs do Definitivo são os do Fire Red — outros personagens (Red, NPCs de Kanto), outro jogo. O Generations usa os OWs do Emerald (Brendan/May/NPCs de Hoenn). Se o Eduardo quiser OWs mais bonitos, o caminho é redesenhar os de Hoenn no mesmo estilo, não copiar os de Kanto.

## 3. O que seria preciso para adaptar (lado Emerald)

### O tamanho de Hoenn

O Emerald (pin Modern Emerald) tem **71 tilesets**: 3 primários (`building`, `general`, `secret_base`) e 68 secundários. São **519 mapas** em `data/maps/`. Medido na árvore local:

- Primário `general`: `tiles.png` 128×256 = **512 tiles**, `metatiles.bin` 8.192 bytes = **512 metatiles** (16 bytes cada), **16 paletas**.
- Secundários: **24.208 tiles** no total.
- Secundários de exterior (os que dão o visual das cidades/rotas): Rustboro, Dewford, Fallarbor, Fortree, Lilycove, Mauville, Mossdeep, Petalburg, Slateport, Sootopolis, Ever Grande, Pacifidlog, Lavaridge, mais `cave`, `underwater`, etc. — cerca de 14.

### Formato: igual — o trabalho é arte, não conversão

Os tilesets de Fire Red e de Emerald são da mesma família: tiles 4bpp comprimidos em LZ77, paletas de 16 cores, metatiles de 16 bytes (2 camadas de 2×2 tiles). **Não há conversão de formato a fazer** — as ferramentas do projeto (PNG → 4bpp, `metatiles.bin`, paletas) já fazem isso.

O que impede copiar os tiles do Definitivo:

1. **Não cabem:** o #0 dele tem 640 tiles numa ordem de Kanto; o `general` do Emerald tem 512 tiles noutra ordem, com outro arranjo de metatiles. Colar os pixels dele no nosso `general` quebraria todos os mapas (árvore viraria telhado, etc.).
2. **Faltam biomas:** Hoenn tem praia, deserto, vulcão, Fortree (cidade nas árvores), debaixo d'água — nada disso existe nos tiles de Kanto.
3. **Não é dele:** os tiles são da Nintendo (Gen IV) — fora da autorização.

### Passos (para a 1.9.x, quando o Eduardo decidir)

1. **Arte nova no estilo Gen IV, para Hoenn** — redesenhar os tiles (o maior trabalho): no mínimo o primário `general` + os ~14 secundários de exterior + `cave`/`underwater` (o visual completo de fora). Depois, se quiser, interiores (Centros, lojas, casas, ginásios). Modelo de produção: lotes para o Gemini, como os das Megas — um lote por tileset ou por bioma, com referência visual do Definitivo.
2. **Metatiles refeitos por tileset** — o arranjo tile→metatile tem que ser reconstruído para a arte nova; os **atributos** (andável, surf, etc.) ficam iguais, porque o layout dos mapas não muda.
3. **Paletas novas** (16 cores por paleta, no padrão GBA) e **tiles animados** refeitos (água, flores — ficam em `general/anim/`).
4. **Integração pela cadeia de scripts** do projeto (mesmo modelo das outras artes) e **teste visual mapa a mapa** no mGBA — pelo menos todos os exteriores; o ideal é varrer os 519 mapas.

### Estimativa de tamanho

- **Mínimo viável (só o exterior): ~15 tilesets** — é o maior trabalho de arte do projeto até aqui, maior que o redesenho das 26 Megas. São semanas de produção de pixel art (lotes) + integração + testes, não dias.
- **Completo (71 tilesets):** bem maior — interiores, ginásios, Frontier, etc.
- **Sprites de overworld:** fora deste trabalho — redesenhar os OWs de Hoenn seria outro projeto de arte, separado (e o seguidor nem existe no Generations — é mecânica nova, não só arte).

## 4. O que a autorização cobre aqui

| Item | Origem | Coberto pela autorização? |
|---|---|---|
| Tileset #0 (exterior, estilo Gen IV) | Nintendo (Diamond/Pearl, adaptado) | **NÃO** — arte de terceiros |
| Tileset #20 (casa do jogador) | provavelmente Nintendo (formas vanilla) | **NÃO** (e sem confirmação de mudança) |
| Demais 38 tilesets | Nintendo (Fire Red vanilla) | **NÃO** |
| Sprites de overworld (Red, NPCs) | Nintendo (Fire Red vanilla) | **NÃO** |
| Seguidor (sprites BW) | Nintendo (Black/White) | **NÃO** |
| **O estilo / a direção de arte** | — | **SIM, como referência** — olhar e redesenhar no mesmo estilo é o caminho legal, igual ao das Megas |

**Caminho legal:** redesenhar os tiles de Hoenn **no mesmo estilo Gen IV**, usando o Definitivo só como referência visual (olhar, não copiar pixel). É o mesmo modelo que já está sendo usado nos sprites de Mega. Crédito ao autor só cabe se alguma arte original dele for de fato usada — nos mapas, não há nenhuma confirmada.

## 5. Arquivos desta avaliação

- `sarakium/scratch-mapas/tilesets.json` — os 40 tilesets com ponteiros e região (VAN/EXP).
- `sarakium/scratch-mapas/ow_entries.json` — as 153 entradas do banco de overworld.
- `sarakium/scratch-mapas/tileset0_pal0.png` … `tileset0_pal6.png` — o tileset #0 renderizado (uma imagem por paleta).
- `sarakium/scratch-mapas/tileset12_vanilla_pal0.png` — o #12 (Main Inside, vanilla) para comparação.
- `sarakium/scratch-mapas/tileset20_players_house_pal0.png` … `pal3.png` — o tileset #20.
- `sarakium/scratch-mapas/ow0_red_down.png`, `ow0_red_walk.png`, `ow1_32x32.png`, `ow2_npc.png` — amostras do banco de overworld (paleta categórica, só a forma).
- Scripts: `sarakium/scratch-mapas/parse_tilesets2.py`, `compare_primary.py`, `find_vanilla0.py`, `compare20_render.py`, `parse_ow4.py`, `scan_ow_table.py`, `scan_ow_table2.py`.

## 6. Pendências / limites

- Sem a imagem vanilla do tileset #0 (apagada da ROM), não dá para medir **quais** tiles mudaram e quantos — só que a arte inteira foi re-inserida na expansão e que o visual é Gen IV.
- Sem uma ROM de Diamond/Pearl (não vamos buscar), não dá para afirmar que os tiles são pixel a pixel iguais aos de DP — só que derivam de lá (visual + inventário do vídeo).
- O armazenamento dos sprites do seguidor (CFRU) não foi localizado.
- Os 153 vs 154 OWs do banco clássico: uma entrada a menos que o vanilla — diferença de 1, sem impacto (provavelmente uma entrada removida/alterada pela CFRU, ou o validador parou num formato diferente no fim do banco).
