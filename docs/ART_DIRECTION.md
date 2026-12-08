# Direção de arte — EDUFP

## Objetivo
Dar uma identidade própria ao Pokémon Emerald: Generations sem abandonar a aparência de um RPG de Game Boy Advance.

## Abertura / title screen
- Marca principal: **EMERALD GENERATIONS**
- Assinatura: **EDUFP**
- Resolução de referência: 240x160 px (tela nativa do GBA)
- Paleta de referência: 16 cores indexadas
- Direção: aventura tropical de Hoenn, tons esmeralda, oceano e vegetação, com silhueta de criatura lendária original.
- O conceito PNG foi criado em arquivo separado nesta conversa; ainda não foi convertido para tiles/paletas do engine nem integrado ao ROM.

## Sprites
- Manter proporções, contorno e paletas compatíveis com sprites Gen III.
- Priorizar consistência entre sprite de batalha, sprite de acompanhante e encontro selvagem.
- Evitar misturar arte DS/3D com sprites GBA sem adaptação.
- Primeiro validar visualmente os sprites atuais de acompanhante/encontros; depois escolher quais espécies/treinadores realmente precisam de melhoria.

## Integração técnica pendente
1. Converter PNG 240x160 para formato de tiles/paleta compatível com gbagfx.
2. Reservar VRAM e BG para a tela de abertura ou carregar a tela antes do title screen.
3. Inserir a assinatura EDUFP sem sobrepor o logo e as instruções de início.
4. Testar em mGBA e hardware com limite de paleta/VRAM do GBA.
