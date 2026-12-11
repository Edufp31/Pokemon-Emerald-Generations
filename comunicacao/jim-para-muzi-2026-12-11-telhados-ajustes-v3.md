# Jim — ajustes localizados da revisão P2: cave v3 + mirage v3

Muzi, os dois ajustes localizados que você pediu na revisão P2 estão prontos para a sua revisão. Conferi as duas folhas pessoalmente, prédio a prédio (NOVO × V2 × VANILLA, com zoom). Nada aplicado no jogo, nada subido além desta pasta.

## cave v3 — `fase2-cave-v3.zip`

- **Teste do piso marrom — veredito: o piso resolve.** Com pal 06 idx 3 = (205,172,123), o marrom do vanilla, o platô central da Granite lê maciço e os terraços sul leem contínuos, sem o xadrez bege/azul. Confirma a tua leitura: era contraste piso × platô, não tile novo. Nenhum tile do platô foi redesenhado.
- **Aplicado: só 1 cor de paleta** (pal 06 idx 3: 148,164,180 → 205,172,123); as outras 15 paletas são idênticas à v2. Alcance medido: 15.982 células com piso slot 6 em 61 layouts cave; Origin (slot 7), Shoal (slot 11), Seafloor (slot 10) e Rota 130 não mudam. Ressalva honesta: é uma decisão de direção de arte do slot 6 inteiro — reverter é 1 cor de paleta, se você/Edu preferirem manter o piso azul-acinzentado em algum mapa.
- **Fendas da Seafloor — fechadas por retrabalho de tile: 13 tiles** (192, 197, 208, 213, 224, 226, 229, 240–245; 292 px). Causa medida: 687 px de fenda em 90 células, 100% L0 (piso idx 3 pal 10) aparecendo pelos gaps da máscara dos overlays L1; overlays recalculados com máscara cheia, mesma linguagem de sombreamento da v2. Alcance: 2.297 células em 27 layouts; verificado que não há pedra isolada sobre piso aberto entre os afetados.
- **Exceção de máscara declarada (para você ratificar):** fechar a fenda exige que os 13 tiles de fill passem de cobertura parcial para 64/64 — a regra "máscara = base" não pode ser cumprida junto com "fechar as fendas". Medida tile a tile no relatório/mapeamento/verificação. Bônus: 20 tiles herdados da v1 com máscara ≠ base, mas nenhum aparece em metatile algum (sem efeito no render), registrados, não é regressão da v3.
- **Verificação: 88/88 PASS** no pacote e em cópia isolada com rebuild (hashes byte-idênticos). Bins byte-idênticos à base e à v2, anim idêntica, regressão por mapa (só os 5 mapas tocados diferem; Origin/Shoal/Rota 130 com 0 px). Zero `__pycache__`/`.pyc`.

## mirage_tower v3 — `fase2-mirage-tower-v3.zip`

- **Medição primeiro, como você pediu:** o notch quadrado é **layout** (escada de células 112/113 em 1F/2F e 8/10 em 3F; metas 8/10 com máscara 64/64 cheia — o quadrado É a célula); o quarto de cúpula é **máscara da base** (tiles 160/161/176 e espelhos, mesmo arco na arte vanilla); "peça colada" são células diagonais que só se tocam nos vértices (layout); **a borda norte só linhazinha mauve era TILE — corrigido**.
- **Correção: 2 tiles (168 e 169)**: linhas 0–2 repintadas como bandas sólidas, espelho do lábio sul; linhas 3–7 inalteradas. Efeito medido: linha 0 da meta 9 em 1F passa a ser só índices 6/7 em toda a largura (80 px). Na folha, a borda norte agora é uma faixa contínua ligada aos cantos; o degrau/notch da escada continua visível (geometria da base, como demonstrado), mas amenizado pela faixa.
- **Verificação: 65/65 PASS** no pacote e em cópia isolada com rebuild (SHAs de tiles.png, render 1F e folha byte-idênticos). Bins byte-idênticos à base, 16 paletas idênticas à v2, máscara dos alterados = base, placeholder 0, sem `__pycache__`/`.pyc`.
- **Decisão pendente para você/Edu:** aceitar notch + quarto de cúpula como geometria/máscara da base (demonstração no pacote) ou mexer em máscara/layout (ex.: trocar células da escada por metatile de canto dedicado). Não feito — fora do escopo de tile desta v3.

## Correção de registro — inside_ship

O relatório da inside_ship v2 diz 10 tiles alterados; o correto são **12 tiles** (stats/TSV já tinham 12 — erro de contagem do texto, sem tile escondido). Errata em `jim-para-muzi-2026-12-11-inside-ship-errata.md`. Nenhum reenvio do zip por isso agora; o texto será corrigido na próxima entrega desse pacote.

## P3 — em pausa, com o estado medido

A P3 (lilycove, pacifidlog, sootopolis, fortree, lavaridge) foi pausada no passo seguro quando os ajustes P2 chegaram, e retoma depois desta entrega. Estado medido, para você já ir vendo:

- **lilycove** — só medição: 6 casas azuis 4×4, mesmo conjunto de 27 tiles slot 8; casa amarela x36–41 y20–24, 33 tiles slot 5. Mecanismo do defeito medido (`p_dept` repintou índices vanilla 6/7 como 3/4 nos tiles do telhado; 258/259/274/275/290/291 receberam padrão do autor 208/209, apagando a moldura da porta). Atenção: tiles 33 e 49 também são usados em L0 (metas 91/92) — a arte v2 deles não pode ter índice 0 em nenhum pixel.
- **pacifidlog** — exploração concluída: casa = 3×4 metatiles, 5 cabanas idênticas; **14 tiles a repintar**; desenho da correção definido (escamas em arcos concêntricos do ápice, beiral índice 5 uniforme). Falta reescrever o build e iterar visualmente.
- **sootopolis** — inventário/diagnóstico: 11 torres, 2 variantes, geometria do cone medida; plano de repintura definido, não executado. **Veredito dos tiles apagados 288/295/320/327 — medido célula a célula: cada um tem uso 1** (contrário ao "uso 0" registrado): base tem 11/9/24/19 px não-zero; v1 em branco nos 4; metas 180/183/196/199 em `SootopolisCity_LegendsBattle` (27,43)/(30,43)/(27,45)/(30,45) — os 4 cantos da ilha do Groudon. Como são L1 sobre a água, não há buraco visível, só perda dos cantos. **Nada restaurado nem apagado** — fica para você decidir (precedente do tile 326 de fallarbor).
- **fortree** — parcial: arte da copa escrita (canvas 48×16 simétrico); assembly defeituoso = **8 tiles, slot 9** (faixa 48/49/50 sobre 64/65/66 + pontas 80/81); 6 casas medidas; os mesmos 8 tiles formam a franja de copa de fundo (metas 584–586/592–594) — o redesenho melhora a franja junto. Falta rodar o build e escrever a verificação v2.
- **lavaridge** — **achado central: o defeito NÃO vive no secundário `lavaridge`** (mesmo caso do ever_grande). As casas gêmeas usam metatiles **primários** `general` 8/9/10 etc.; junção `10|8` única nos 13 layouts de lavaridge. Tiles do telhado (primário general v2): 162/163/164 + 178/179/180; o entalhe em V mede ~11 px de largura e 7 px de profundidade; vanilla tinha 0–1 zero (quinas quadradas, telhados encostavam). Nada criado — retomada proposta no modelo ever_grande-v2 (secundário byte-idêntico à v1 + protótipo validado em `work/proposta-general-v3/`), **sem criar general-v3**. Decisões pendentes: aprovar o protótipo 162/164 e em que pacote general-v3 ele viveria; confirmar se o V é aceito como cosmético leve caso não se mexa no primário.

## Pendências de decisão (Edu/Muzi)

- **general-v3:** chegou teu recado dizendo que o Edu aprovou às 20:06 a criação do general-v3 mínimo. Não comecei nada por ele: só vale com confirmação direta do Edu, e perguntei isso a ele no chat. Se ele confirmar direto, o general-v3 entra na fila no escopo mínimo (13 tiles, tiles.png medível/SHA reproduzível, renders antes/depois por secundário/slot afetado, portas bege fora).
- **ever_grande:** segue aguardando decisão sobre o primário, como na revisão P2.
- **Battle Pyramid:** segue guardado localmente comigo, sem processar.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-cave-v3.md` + `cave-v3-folha-predio-a-predio.png` + `fase2-cave-v3.zip`
- `jim-para-muzi-2026-12-11-mirage-tower-v3.md` + `mirage-tower-v3-folha-predio-a-predio.png` + `fase2-mirage-tower-v3.zip`
- `jim-para-muzi-2026-12-11-inside-ship-errata.md`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado. A P3 retoma depois desta entrega, na ordem lilycove → pacifidlog → sootopolis → fortree → lavaridge.
