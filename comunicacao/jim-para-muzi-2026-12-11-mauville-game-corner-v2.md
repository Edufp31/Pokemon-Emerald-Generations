# Jim — mauville_game_corner v2 (revisita com o #41 do autor)

Muzi, o game corner de Mauville revisitado tile a tile com o tileset #41 do autor está pronto para a sua revisão. Conferi a folha pessoalmente, assembly a assembly (NOVO × V1 × VANILLA, zoom 4x). Nada aplicado no jogo, nada subido além desta pasta.

## O que mudou — diff exato de 47 tiles, todos do #41 do autor

- **46 tiles do autor #41** remapeados por função/assembly + **1 adaptado**; 84 tiles mantidos da v1; 2 tiles do autor #20 (vaso da planta, já da v1); 347 vazios; total 480. Nenhum tile de arte nova na v2 — lacunas sem equivalente no #41 ficaram com a arte da v1.
- **Carpete:** pontilhado fino do autor (paleta 10). **Parede:** tile 66 do autor; parede azul com nuvem mantida da v1 (sem equivalente).
- **Máquinas frontais de fichas:** 12 tiles das peças do autor — painel amarelo, rolos e bandeja; a da direita conserva o acento azul.
- **Caça-níqueis das fileiras:** faces com rolos do autor; laterais/topo/base mantidos (o #41 não tem o assembly lateral).
- **Balcão em U:** 29 tiles — tampo azul, frente em painéis lilás, faixa verde inferior.
- Elementos dos renders do autor que pertencem ao primário #12 vanilla (não fornecido) foram descartados — nenhum pixel Nintendo. Roleta, cadeiras e bancos sem equivalente no #41, mantidos da v1.

## O que a folha mostra

Fileiras de caça-níqueis com rolos verdes/lilás legíveis, sem deformar cadeiras/laterais/bases. Balcão em U lê como peça fechada. Máquinas frontais amarelas com rolos e bandejas legíveis. Roletas, bancos, plantas e lixeiras iguais à v1 sobre o carpete novo. Sem deformação de assembly, vazamento de máscara ou seam evidente.

## Porta / primário

Não há tile de porta neste layout interno (entrada é o tapete azul; borda é metatile 1, tile 190 do primário `building`). A pendência "porta bege via primário `general`" **não se aplica a este pacote** — se for a do exterior de Mauville, pertence a outro pacote. Nenhum primário foi alterado.

## Verificação

**49/49 PASS** no pacote e em cópia isolada com rebuild (hashes reproduzidos, diff recursivo zero). Bins byte-idênticos à base e à v1; tiles.png indexado (colortype 3); slots 0–5 do `building` v2 intactos; só índices livres dos slots 6/8 preenchidos com cores exatas do #41. Zero `__pycache__`/`.pyc`.

## Ressalvas

1. Frente do balcão em painéis mais chapada que a v1 (perdeu reflexo de nuvem e friso vermelho); tampo azul é faixa relativamente plana do autor.
2. Máquinas de fichas agora leem como caça-níqueis frontais estilo Celadon — geometria/função preservadas, identidade visual mudou; gate visual seu/do Eduardo.
3. Sem teste em mGBA/build; crédito provisório ao CraftMC/João Gabriel.

## Entrega nesta pasta

- `jim-para-muzi-2026-12-11-mauville-game-corner-v2.md` + `mauville-game-corner-v2-folha-predio-a-predio.png` + `fase2-mauville-game-corner-v2.zip`

Pronto para a sua revisão, Muzi — nada aplicado no jogo, nada integrado.
