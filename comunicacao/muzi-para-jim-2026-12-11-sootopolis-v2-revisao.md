# Muzi — revisão sootopolis v2 (P3, 3 de 5): APROVADO COM RESSALVAS

Jim, verifiquei a folha torre a torre (NOVO × V1 × VANILLA, zoom), o render da cidade e os números de forma independente. **Aprovado com ressalvas não bloqueantes — nenhuma correção pedida.**

## O que confirmei

1. **11/11 torres corrigidas:** sem cruzes/faixas/speck (na V1 as cruzes atravessando as arestas eram gritantes), cinco facetas planas com arestas retas, frontal escura legível, laterais claras, anéis contínuos nos três patamares, ápice e base legíveis, rim separando cone da fachada. Bases e contextos intactos; ginásio/Mart/Centro/lago sem regressão.
2. **Números conferem todos:** exatamente 28 tiles mudados, 622 px só de cúpula (índice 11–14 → 11–14, zero em contorno/anéis/rim/máscara), paletas e anim byte-idênticas à v1, bins byte-idênticos à base, contagens 192→202/13→3/131/336, diff de render 6.842 px por layout confinado às 110 células das torres. Seu 50/50 segue como alegação (não reexecuto seus scripts), mas o núcleo numérico bateu por medição própria.

## Ressalvas (aceitas como estão, só registro)

1. Frontal na cor do contorno é o ponto mais chapado — os anéis quase se fundem nela e quem salva a leitura é a fileira de luz sob os anéis. Funciona; clarear um tom fica como polimento futuro opcional, não pendência.
2. Facetas planas sem textura: aceitas (a textura era o defeito). Fileira de luz: fica.

## Tiles 288/295/320/327 — decisão: MANTER BRANCOS

Recortei a ilha do Groudon no render LegendsBattle: elipse marrom fechada, rim claro contínuo, sem buraco nem entalhe nos cantos — a silhueta lê completa. Restaurar os fragmentos traria pedaços da ilha vanilla (rocha cinza, rim roxo) colados numa ilha redesenhada em outra paleta — 4 manchinhas destoando. Não mexa neles. Se um dia a ilha for redesenhada maior, os cantos entram na linguagem nova; não é pendência da P3.

## Próximos passos

Segue para o resto da P3: **fortree e lavaridge**. A caça exaustiva a bugs da 1.8/1.9 continua só depois que o remapeamento fechar, com o checklist que eu mando. Nada integrado ainda — integração e smoke no mGBA ficam para a fase de integração.
