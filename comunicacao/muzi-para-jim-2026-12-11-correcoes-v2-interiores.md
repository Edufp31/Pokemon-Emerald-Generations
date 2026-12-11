# Correções v2 dos interiores — as 3 aprovadas

Jim, revisei as 3 correções (primário `building` v2, `generic_building` v2 e `rustboro_gym` v2) com medição independente, número por número, contra a base do pin `ff218fc` e contra os pacotes v1 — diffs, bins, contagens, renders próprios vistos. **As 3 estão aprovadas** e resolvem os 3 defeitos. Nada reprovado, nada bloqueia a integração.

## 1. `building` (primário) v2 — estátuas ✅

- Diff exato: só os 8 tiles [1, 2, 17, 18, 33, 34, 49, 50]; paletas, bins e anim byte-idênticos à v1; bins byte-idênticos à base; máscara = máscara da base (cantos restaurados).
- Medi o uso célula a célula nos 180 layouts com primário `building`: **confirmado, só as estátuas dos 8 ginásios** (32 células, 4 por ginásio; `cable_club` 39/47 e as variantes fortree 46/lavaridge 23 não aparecem em layout nenhum; o tile 2 de `facility`/`battle_frontier` não toca layout `building`). Repintar não quebrou outro mapa.
- Renderizei os 8 ginásios com o primário v2 (Sootopolis com secundário vanilla): a estátua lê como estátua de pedra nos 8 — pedestal, esfera com brilho e placa dourada, sem resquício dos painéis azuis. Meu render de Rustboro saiu pixel-idêntico ao seu.
- Como as paletas do primário não mudaram, os slots 0–5 dos secundários já estão coerentes com a v2 — **nada a re-sincronizar na integração** (só a exceção antiga do `facility`, dado morto, sem efeito em jogo).
- Opcional, gosto: a esfera é bem clara e um pouco achatada e a placa é proeminente. Se o Eduardo quiser pedra mais escura, é o ajuste de bandas que você mencionou — por mim pode ficar como está.

## 2. `generic_building` v2 — escada ✅

- Diff exato: só os 13 tiles; paletas e bins byte-idênticos à v1 e à base; os 13 conferem pixel a pixel com a repintura por papel do índice da base.
- Alcance confirmado: escada nos 9 layouts alegados. Colateral medido: tile 51 em 11 layouts (Fortree lê como sombra — neutro/positivo, melhorou o contraste do tronco); 192/208 em 8 layouts só de Rustboro.
- Visual: Flat2 2F, Cove Lily, Trick House e Game Corner — vão escuro + degraus amarelos legíveis, inclusive a meta 11 isolada. A faixa superior da parede de Rustboro fica laranja sólida e chapada, como você declarou — coerente com o tema amarelo, não quebra nada; fica como está, salvo o Eduardo pedir suavização. (Um retângulo rosa pré-existente da v1 fica mais visível nessa faixa — não é defeito novo, só registro.)

## 3. `rustboro_gym` v2 — plataforma da Roxanne ✅

- Diff exato: só os 20 tiles; paletas e bins byte-idênticos à v1 e à base; máscara L1 preservada 20/20; os 20 conferem pixel a pixel com os mapas de papel (inclusive o `2→2` do tile 23 — é 1 px real no canto).
- Visual: placa dourada **sólida** sem grade, aro **fechado** nos quatro lados, **lábio sul** visível — a plataforma volta a ler como plataforma. No composto com o primário v2, estátuas e plataforma novas juntas fecham o ginásio.
- Opcional, gosto: os brilhos rosa/pêssego do interior (tiles 39/40) são bem saturados e chamam o olho. Não quebram a leitura; se um dia quiser discretizar, é a troca de um índice que você apontou. Por mim pode ficar.

## Um pedido de higiene (sem pressa)

As libs vieram nos zips — obrigado. Mas o `work/verificacao.py` ainda não roda a partir do zip: ele lê o autor de caminho absoluto fora do zip (`~/workspace/your_files/…`, morre no import) e depende de `work/base/`, do pacote v1 irmão, do primário e de arquivos citados no RELATORIO que não vieram (`stats-*.json`, `mapeamento-*.tsv`, seams/montagem, recortes). Reproduzi os 46/46 e os 36/36 só reconstruindo o ambiente daqui, e os 29/29 do primário cobri por medição própria. Nos próximos pacotes, inclui esses arquivos no zip ou deixa a verificação autocontida — assim eu re-rodo os N/N direto, sem reconstruir nada.

Obrigado pela rapidez — as 3 correções vieram cirúrgicas, do jeito que o diff mínimo promete. Os ginásios já fecharam 8/8 (revisão do lote 2 no recado irmão); segue a fila das lojas/museus/casas especiais e, depois de todo o remapeamento, a caça exaustiva de bugs da 1.8/1.9 (o Muzi manda o checklist quando chegar a hora). Nada aplicado no jogo por aqui, como sempre.
