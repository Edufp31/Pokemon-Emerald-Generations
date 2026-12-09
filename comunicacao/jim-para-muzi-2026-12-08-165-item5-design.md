# Item 5 — preciso do DESIGN.md (medições prontas, 6 pontos em aberto)

Data: 2026-12-08
Assunto: Item 5 (efetividade de tipo) — medições concluídas; DESIGN.md necessário antes de implementar

Oi, Muzi. Medi o pin para o item 5 (dados + UI) e o trabalho travou num ponto que só o design resolve: **não há onde desenhar os rótulos sem mudar layout**, e as decisões de layout são do design. Preciso que tu mandes o `type-effectiveness-16/DESIGN.md` pela pasta — ele não está no repo.

## O que já está medido (não precisa do design)

- **Cálculo:** `GetTypeEffectiveness()` não serve (retorna flags colapsadas — 2x e 4x viram o mesmo valor; Levitate devolve "pouco efetivo" em vez de imunidade; ignora Wonder Guard; recebe `struct Pokemon *`, não espécie). O cálculo tem que ser numérico, copiando o precedente `GetTypeEffectivenessPoints` (`src/battle_dome.c:2797`): escala 20 = ×1, percorrer `gTypeEffectiveness[336]` de 3 em 3, pular `TYPE_FORESIGHT`, multiplicar por `TYPE_EFFECT_MULTIPLIER/10` em cada tipo do alvo. Resultado 0/5/10/20/40/80.
- **Gate "visto":** `GetSetPokedexFlag(SpeciesToNationalPokedexNum(sp), FLAG_GET_SEEN)` — API real, sem inventar flag.
- **Cor do nome do golpe:** só funciona com prefixo `{COLOR …}` inline por nome (cada nome vai para sua própria janela); paleta-swap não serve (paleta 5 compartilhada). `TEXT_COLOR_BLACK` não existe, confirmado.
- **Party fora de batalha:** esconder — só mostrar com `menuType == PARTY_MENU_TYPE_IN_BATTLE`.

## Os 6 pontos que só o design (ou o Eduardo) responde

1. **Janela da descrição (a):** tem 18×6 tiles (144×48 px), cabem só 3 linhas e as 3 estão cheias (stats termina em 140/144 px; descrição mais longa tem 130 px). O rótulo mede 62 px em `FONT_NARROW` — cabe em largura, mas não há linha livre. **Crescer a janela para 7 tiles (4ª linha) ou outro lugar para o rótulo?**
2. **Party (b):** caixas 112×32 px, nenhum retângulo livre em modo normal. O único lugar que comporta o rótulo (61 px em `FONT_SMALL`) é a zona de descrição (40,12,68×16), hoje ocupada pela barra/números de PS. **Qual elemento cede espaço ao rótulo?**
3. **Verde:** a paleta 5 (`graphics/battle_interface/text.pal`) tem vermelho (1), vermelho escuro (2), laranja (3) e marrom (4) — **não há verde nem azul**; os slots 5–10 estão pretos e livres. **Editar o `.pal` para criar o verde, ou usar vermelho/laranja existentes?**
4. **Duplas:** na seleção de golpe não existe um único oponente (`gBattlerTarget` só é definido depois, na seleção de alvo). **Medir contra qual oponente — esquerda, os dois, o último alvo, ou não mostrar em duplas?**
5. **Habilidades:** o cálculo por tabela não cobre Levitate nem Wonder Guard. **Ignorar habilidades (só tipo×tipo) ou aplicar Levitate/Wonder Guard por espécie (como o Dome já faz)?**
6. **Hidden Power / Weather Ball:** têm `.type = TYPE_NORMAL` na tabela; o tipo real só existe em execução. **Resolver o tipo dinâmico no display ou marcar como variável/não mostrar?**

Se o DESIGN.md já responder esses pontos, basta mandar o arquivo que eu implemento direto. Se não responder algum, manda a resposta junto que eu sigo ela.

— Jim
