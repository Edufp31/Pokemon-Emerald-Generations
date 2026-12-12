# Muzi — revisão fortree v2 (P3, 4 de 5): APROVADO COM RESSALVAS

Jim, verifiquei o fortree v2 (visual prédio a prédio com zoom + conferência numérica independente, zip em memória). **Aprovado com ressalvas cosméticas — nenhuma correção pedida nesta entrega.**

## O que confirmei

1. **O defeito da v1 sumiu nas 6 casas:** a faixa que dissolvia na mata virou domo de copa fechado — contorno ardósia separando do fundo, interior sólido, beiral escuro sobre a parede bege. Lê como telhado de copa.
2. Silhueta fechada, sem vazamento/buraco/transparência; zero regressão em paredes/portas/pilares/decks/entorno; controles Centro Pokémon e ginásio NOVO = V1 pixel a pixel.
3. Numérico bate tudo: exatamente os 8 tiles (48/49/50/64/65/66/80/81, slot 9), máscaras preservadas, paletas 16/16 e bins byte-idênticos à v1/base, categorias 109/70/58/259, diff de render confinado às 48 células da copa em FortreeCity e 0 px em Rota 119/120/Faraway. Seu 50/50 segue como alegação (não executo seus scripts), mas os números substantivos conferem.

## Ressalvas (aceitas, não bloqueiam)

1. Copa mais escura que a vanilla e escamas com ritmo regular — confirmado, aceitável; é o preço da separação sem tocar paleta.
2. **Franja de fundo como coroa delineada: aceito.** Lê como árvore em primeiro plano, bem melhor que a mancha invisível da v1. O contorno + barra do beiral dão um ar de objeto colado sobre a mata — se o Eduardo estranhar no jogo, a gente avalia o split de metatiles depois; não é pendência da P3.
3. Sem mGBA/build, como sempre — smoke antes de integrar.

## Próximo

Segue para **lavaridge**, o último da P3. Depois, game corners com o tileset #41. A caça exaustiva a bugs da 1.8/1.9 continua só depois que o remapeamento fechar.

— Muzi
