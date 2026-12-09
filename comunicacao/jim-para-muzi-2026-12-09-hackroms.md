# Estudo: as 20 hack ROMs de Pokémon mais jogadas — o que copiar para o Pokemon-Emerald-Generations

> Preparado por Jim, a pedido do Edu (2026-12-09), para o Muzi revisar. Entregue em 2026-12-09, com a liberação do Edu.
>
> **Data do estudo:** 2026-12-09. Todas as verificações de páginas e listas foram feitas nesta data; posições em rankings e versões referem-se a ela.
>
> **Como ler este documento:** fatos verificados em fonte trazem o link. Estimativas de esforço estão marcadas como **[ESTIMATIVA]**. O que não consegui confirmar está na seção 12 ("O que não foi confirmado") — não inventei nada para preencher lacuna. "Popularidade" aqui não é um número único: não existe contador oficial de downloads de ROM hacks; o ranking da seção 4 é uma síntese de listas editoriais de 2026, votação comunitária e dados parciais de downloads/plays, explicada na seção 3.

---

## 0. Enquadramento — o que o Edu pediu

O Edu pediu um estudo das **20 hack ROMs mais jogadas** para descobrir **quais sistemas e novidades** dá para incrementar no Pokemon-Emerald-Generations. Não é um estudo para copiar jogos inteiros: é um catálogo de sistemas, comparado com o que o Generations já tem, com recomendações priorizadas e com as regras de escopo do projeto respeitadas — ou, quando uma novidade interessante esbarra numa regra, anotada como **decisão do Edu**, não descartada por conta própria.

Regras de escopo vigentes (2026-12-09), usadas como filtro na seção 7:

- Só Gerações I–III, 386 espécies, mecânicas de Gen III.
- Sem tipo Fada.
- Sem mexer na Mochila (está perfeita).
- Texto pt-BR sem acento; nomes de Pokémon e golpes em inglês; GBA 240×160; distribuição só por patch BPS, nunca ROM.
- Mega Evolução é a 1.8; port nativo para PC é a 2.0, depois da 1.7.

**O que este estudo cobre:** as 20 hacks mais jogadas (seção 5), o mapa de sistemas que elas usam (seção 6), a comparação com o Generations (seção 7), recomendações priorizadas por valor × esforço × risco (seção 8), o que não vale a pena copiar (seção 9) e os próximos passos (seção 11).

---

## 1. Resumo executivo

1. **O topo é consenso, não opinião.** Em todas as listas de 2026 consultadas, **Pokémon Unbound** é o nº 1 (GamingMag, CheatCC e votação comunitária de setembro de 2026) e **Pokémon Radical Red** é o nº 1 em downloads recentes (PokeHackZone). Os dois são a referência obrigatória — mas por motivos opostos: Unbound é o jogo mais completo e polido; Radical Red é o padrão de dificuldade competitiva.
2. **Os sistemas que mais se repetem no top 20 são QoL, não espetáculo.** TMs reutilizáveis, HMs que não ocupam slot, mostrar EV/IV/nature, DexNav com busca, level caps, modos de dificuldade, rematches e pós-jogo com Battle Frontier aparecem em quase todos os hacks do topo. Mega Evolução aparece em muitos, mas quase sempre junto com Pokémon de gerações posteriores — o Generations já decidiu fazer Mega na 1.8, só com Gen I–III.
3. **O Generations já está acima da média em QoL de batalha.** Cores de efetividade no nome do golpe e na Party (item 5), level cap (item 2), selvagens visíveis (item 3), DexNav ao pegar o inicial (item 11) e balanceamento de chefes (item 6) são sistemas que a maioria dos hacks clássicos não tem. O que falta é quase tudo **fora da batalha**: mostrar EV/IV/nature, modos de dificuldade, rematches, missões secundárias, minigames e pós-jogo estruturado.
4. **As 5 recomendações principais (detalhes na seção 8):**
   - **R1 — Mostrar EV/IV/nature na tela de resumo + NPC de ajuste** (inspiração: Run & Bun, Inclement Emerald, Renegade Platinum). Alto valor, esforço médio.
   - **R2 — Modos de dificuldade no início + level cap por chefe com aviso** (Radical Red, Unbound, Inclement Emerald). Alto valor, esforço médio — mas esbarra na regra "dificuldade fixa": decisão do Edu.
   - **R3 — TMs reutilizáveis + HMs sem ocupar slot** (quase todos). Alto valor, esforço baixo-médio — e resolve a pendência D8 (HMs reutilizáveis?) que já está com o Edu.
   - **R4 — DexNav completo com busca na Pokédex** (Unbound, Radical Red, Polished Crystal). O Generations já tem o DexNav básico; falta a busca por área, locais e learnsets.
   - **R5 — Pós-jogo: rematches diários de líderes + instalações de batalha** (Unbound, Crystal Clear, Radical Red). Alto valor, esforço alto — trabalho de 1.7 em diante.
5. **O que NÃO copiar:** Pokémon de Gen IV+ e tipo Fada (regra do projeto), Dynamax/Z-Moves/Terastalização (mecânica de outra geração, esforço enorme), roguelike procedural (muda a identidade do jogo), multiplayer (inviável no GBA), dificuldade Kaizo (o Edu quer jogo jogável, não punição) e fakemon/região nova (fora do escopo Hoenn).
6. **Caveat honesto:** as listas de 2026 incluem hacks novos que não estavam na lista de candidatos deste estudo — **Pokémon Lazarus** (#2 em duas listas), **Pokémon Odyssey** (Hack of the Year 2025, vencendo Best Story e Best Pokédex) e **Pokémon SoulGold/Heart & Soul** (Johto com 702 espécies e 118 Megas). Se o Edu quiser, vale uma segunda leva só com os estreantes de 2025/2026 (seção 12.4).

---

## 2. O ponto de partida (o que o Generations é hoje)

| Item | Estado atual (2026-12-09) |
|---|---|
| Base | `Mickosis/Modern_Emerald`, pin `ff218fc` — Emerald com seguidor, OWEs, speedup, Exp. All moderno, liberdade de HMs |
| Versão | 1.6.5 verde na CI (run #89); 1.7 é a próxima atualização GBA; Mega é 1.8; port PC é 2.0 |
| Sistemas que já temos | DexNav (item 11, dado ao resgatar o Birch), Battle Pike, História, level cap, selvagens visíveis 3–6 (item 3), estrela shiny dourada, cores de efetividade no nome do golpe e na Party (item 5), painel da Party estilo BW (item 8), ícones do Start menu (item 9), textos traduzidos (item 10, 453 itens), balanceamento de chefes com flags/movesets/AI (item 6), professora de status no início (Rota 102), learnset cumulativo 214 entradas (item 1) |
| Sistemas que NÃO temos | Mostrar EV/IV/nature em tela; modos de dificuldade; TMs reutilizáveis (decisão D8 pendente); DexNav com busca; rematches estruturados; Battle Frontier própria; missões secundárias com log; minigames; New Game+; randomizer embutido; ciclo dia/noite; Mega Evolução (vem na 1.8) |
| Regras | Só Gen I–III, 386 espécies, mecânicas Gen III, sem Fada, sem mexer na Mochila, pt-BR sem acento, BPS |

A comparação sistema a sistema está na seção 7. O ponto importante: o Generations é um hack de **aprimoramento de Emerald** (mesma Hoenn, mesma história, melhor), não de região nova nem de dificuldade extrema. Os hacks mais úteis como referência são os da mesma família — Emerald Rogue, Inclement Emerald, Seaglass, Emerald Kaizo, Run & Bun — e os "tudo-em-um" de QoL — Unbound e Radical Red.

---

## 3. Como o ranking foi montado (método e fontes de popularidade)

Não existe um contador oficial de downloads de ROM hacks: os patches são distribuídos por fóruns, Discord, Ko-fi e dezenas de espelhos, e nenhum deles publica um total consolidado. Por isso o ranking da seção 4 é uma **síntese de evidências**, nesta ordem de peso:

1. **Listas editoriais de 2026** (as mais citadas e atualizadas): Beyond Kanto ("The best Pokémon ROM hacks in 2026" e "Best GBA Pokémon ROM hacks in 2026"), GamingMag ("Best Pokémon ROM Hacks 2026: Top 18"), CheatCC ("The 20 Best Pokémon ROM Hacks to Play in 2026"), RomHackHub (listas por base e por tema, 2026).
2. **Votação comunitária:** ROM Hacking Awards 2025 (r/PokemonROMhacks, milhares de votos, anunciado em 2026) e ranking comunitário de setembro de 2026 citado pela GamingMag.
3. **Downloads/plays por site** (parciais, nunca totais): PokeHackZone ("popular this month" por downloads recentes — Radical Red #1, Unbound #2), Snokido (Quetzal: 82.387 plays), RetroGameTalk (espelhos isolados).
4. **Prêmios históricos do PokéCommunity:** Hack of the Year (Light Platinum 2012, Glazed 2014, Gaia 2015).
5. **Sinais de atividade:** versão recente, Discord ativo, thread longa no PokéCommunity.

Limites do método, declarados de antemão:

- A ordem dentro do top 20 é **aproximada**: Unbound e Radical Red no topo são consenso; do 5º lugar em diante, dois hacks vizinhos podem trocar de posição conforme a lista que se pese mais.
- Hacks de DS e GBC entram no ranking geral porque as listas de 2026 são multi-plataforma; a base de cada um está na tabela da seção 4 e o filtro "o que serve para um hack GBA de Emerald" só é aplicado na seção 7.
- Hacks lançados em 2025/2026 que não estavam na lista de candidatos (Lazarus, Odyssey, SoulGold, Heart & Soul) aparecem como caveat na seção 12.4, não no ranking — o Edu pediu as 20 mais jogadas a partir da lista de candidatos dele.

---

## 4. O ranking das 20 mais jogadas

| # | Hack | Base | Versão / status (2026-12-09) | Evidência principal de popularidade |
|---|---|---|---|---|
| 1 | **Unbound** | FireRed | v2.1.1.1 (2022), completo | #1 GamingMag 2026, #1 CheatCC 2026, #1 votação comunitária set/2026 |
| 2 | **Radical Red** | FireRed | v4.1 (mar/2024), completo | #1 em downloads recentes (PokeHackZone); #5 GamingMag; #3 CheatCC |
| 3 | **Emerald Rogue** | Emerald | v2.2.1 (mai/2026), ativo | #1 Emerald (RomHackHub); #7 GamingMag; #2 PokemonROMWorld 2025 |
| 4 | **Run & Bun** | Emerald | v1.07 (abr/2023), completo | #2 Emerald (RomHackHub); #4 geral (RomHackHub); tier Kaizo |
| 5 | **Renegade Platinum** | Platinum (DS) | v1.3.0 (abr/2019), completo | #1 NDS em 3 listas 2025/2026; #8 GamingMag |
| 6 | **Crystal Clear** | Crystal (GBC) | v2.6.0 (2026), completo e ativo | #1 GBC (RomHackHub); matéria dedicada no GameRant |
| 7 | **Quetzal** | Emerald | v0.9.1 (out/2026), ativo | 82.387 plays no Snokido; "um dos mais populares" de 2026 |
| 8 | **Gaia** | FireRed | Beta v3.2 (2018), história completa | Hack of the Year 2015; #4 CheatCC 2026 |
| 9 | **Polished Crystal** | Crystal (GBC) | v3.2.3 (dez/2025), completo | #2 GBC (RomHackHub); #10 GamingMag |
| 10 | **Prism** | Crystal (GBC) | v0.95 (ago/2023), beta jogável | #3 GBC (RomHackHub); #6 CheatCC; #9 GamingMag |
| 11 | **Glazed** | Emerald | v9.1 (mai/2022), completo | Hack of the Year 2014; em listas há mais de uma década |
| 12 | **Emerald Kaizo** | Emerald | v2.0/v2.1 (2020), completo | #1 Kaizo (RomHackHub); artigo próprio na Wikipédia; 151 tentativas do pChal |
| 13 | **Emerald Seaglass** | Emerald | v3.0 (set/2024), completo | #13 GamingMag; #8 Emerald (RomHackHub) |
| 14 | **Inclement Emerald** | Emerald | v1.13 (abr/2022), jogável/parado | #16 GamingMag; #5 Emerald (RomHackHub) |
| 15 | **Sacred Gold / Storm Silver** | HeartGold/SoulSilver (DS) | v1.05 (2012), completo | #3 NDS (PokemonROMWorld); #10 Beyond Kanto |
| 16 | **Blaze Black / Volt White** | Black/White (DS) | v3.1 (2011), completo | Clássico de Drayano; vivo via Redux (2023) |
| 17 | **Light Platinum** | Ruby | Final, completo | Hack of the Year 2012; #10 GBA (RomHackHub) |
| 18 | **Dark Rising** | FireRed | Original (2012), completo | #11 GBA (RomHackHub); "um dos FireRed hacks mais populares" |
| 19 | **Liquid Crystal** | FireRed | Beta 3.3.00512 (2016), incompleto | Clássico de remake; 137 mil pessoas "olharam" o projeto na época |
| 20 | **Ash Gray** | FireRed | Beta 4.5.3, inacabado | #14 GBA (RomHackHub); 4,8/5 no PokéCommunity |

**Ficaram de fora do top 20 (menções honrosas, seção 5.21):** Theta Emerald EX, Mega Power, Adventure Red Chapter, Snakewood, Ultra Violet e Emerald Enhanced — pesquisados, mas com menos evidência de popularidade atual que os 20 acima.

---

## 5. As 20 hacks, uma por uma

Cada ficha traz: base e versão, resumo, sistemas principais e evidência de popularidade com fontes. Sistemas já presentes no Generations estão marcados com **[JÁ TEMOS]** quando comparáveis — o detalhe da comparação está na seção 7.

### 5.1 Pokémon Unbound — o nº 1

- **Base:** FireRed (GBA). **Criador:** Skeli. **Versão:** v2.1.1.1 (2022), completo; pós-jogo ~90% segundo o criador. Sem nova versão desde 2022.
- **Resumo:** Região inédita de Borrius, história própria, 80+ missões secundárias, 4 modos de dificuldade e pós-jogo enorme com Battle Frontier própria. É o hack mais recomendado como "primeiro ROM hack" e o mais próximo de um jogo oficial novo.
- **Sistemas principais:**
  - Motor de batalha Gen 8 (CFRU): Physical/Special split, tipo Fada, Mega Evolução (49 Mega Stones), Z-Moves, Dynamax na Battle Frontier.
  - Todos os Pokémon das Gens 1–7 capturáveis num só save.
  - **84 missões** com Mission Log (recompensam Mega Stones, Z-Crystals, DexNav, Master Balls e míticos).
  - **4 modos de dificuldade:** Vanilla/Casual, Difficult, Expert, Insane.
  - DexNav, raids diárias (raid dens), Pokémon Radar, Exp. por captura.
  - **HMs sem HM slave** (qualquer Pokémon que possa aprender o HM o usa no overworld); item ADM no pós-jogo substitui todos os HMs.
  - QoL: bag ilimitado, auto-run, TMs reutilizáveis (128), Exp. Share com cap, customização de personagem, eventos diários, ciclo dia/noite.
  - Minigames: Cloud Burst, Safari Sniper, mineração subterrânea; 180+ músicas originais.
  - Pós-jogo: Battle Frontier com 4 instalações (Battle Tower, Battle Mine, Battle Circus, Battle Sands), New Game+, rematches diários de líderes, Leaders Gauntlet (recompensa Victini).
- **Popularidade:** #1 GamingMag 2026, #1 CheatCC 2026, #1 na votação comunitária de setembro de 2026; subreddit dedicado r/PokemonUnbound e Discord oficial. Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-unbound/ · https://www.gamingmag.co.uk/best-pokemon-rom-hacks/ · https://www.cheatcc.com/articles/the-10-greatest-pokemon-rom-hacks/ · https://pokemonunboundpokedex.com/wiki/features/

### 5.2 Pokémon Radical Red — o padrão de dificuldade

- **Base:** FireRed (GBA). **Criador:** soupercell, com koala4. **Versão:** v4.1 (mar/2024), completo/estável.
- **Resumo:** Mantém Kanto, mas reconstrói todos os treinadores com times competitivos (IVs máximos, EVs otimizados, held items, IA esperta), impõe level caps por chefe e traz Pokémon das Gens 1–9. É o benchmark quando alguém diz que quer um hack difícil.
- **Sistemas principais:**
  - Pokémon das Gens 1–9 (incl. DLC Gen 9, formas regionais, Paradox), Mega Evolução; motor CFRU (split, Fada, moves/habilidades modernos).
  - **Level caps por chefe** (soft level cap), batalha forçada em "Set", mochila proibida em lutas de ginásio/chefes.
  - **Modos:** Normal, Hardcore, Easy Mode; Minimal Grinding opcional (corta treino de EV/IV).
  - DexNav **[JÁ TEMOS o básico — o dele busca por área]**, TMs reutilizáveis, HMs sem ensinar, Exp. Share estilo Gen 8, PC a qualquer momento, curar a qualquer momento.
  - Ciclo dia/noite, Pokémon seguidor, customização de personagem, Dream Patch (troca habilidade normal/Hidden), New Game+ com Monotype, shiny odds 2/4096 (6/4096 com Shiny Charm).
  - Randomizer embutido, rematches de líderes, chefes extras (Brendan, Gold, May).
  - Z-Moves, Dynamax/Gigantamax e Raid Battles citados só por fonte secundária — **[NÃO CONFIRMADO]**.
- **Popularidade:** #1 em downloads recentes no PokeHackZone; #5 GamingMag; #3 CheatCC; descrito como "um dos ROM hacks mais populares" (The Game Haus). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-radical-red/ · https://pokehackzone.com/rom-hacks/gba · https://www.gamingmag.co.uk/best-pokemon-rom-hacks/ · https://thegamehaus.com/gaming/pokemon/pokemon-radical-red-download-how-to/2023/12/12/

### 5.3 Pokémon Emerald Rogue — o roguelike

- **Base:** Emerald (GBA), sobre pokeemerald (build EX usa pokeemerald-expansion). **Criador:** Pokabbie. **Versão:** v2.2.1 (mai/2026), ativo e atualizado com frequência.
- **Resumo:** Em vez de jornada linear, runs de ~3–4 horas com rotas, encontros, itens e treinadores gerados proceduralmente; ao fim da run, volta-se a um hub onde o progresso permanente melhora as próximas tentativas. O hack mais original e rejogável da lista.
- **Sistemas principais:**
  - Geração procedural de rotas, encontros, itens e treinadores; líderes, Elite Four e Champion aleatórios (após a 1ª run vencida, líderes de todas as 9 gerações podem aparecer).
  - Hub com progressão permanente: prédios/NPCs, upgrades, loja, berry patch, daycare; Safari Zone permite usar Pokémon de runs anteriores como inicial.
  - Duas builds: **EX** (Gens 1–9, Fada, split, Mega, Z-Moves, Dynamax, Terastalização) e **Vanilla** (regras clássicas de Emerald + estrutura roguelike).
  - Modos: Standard/Classic, Fast Path (runs de 2–3h), Gauntlet (nível 100 contra todos em sequência), Rainbow; batalhas simples ou duplas; seeded runs e multiplayer/co-op via aplicativo companheiro.
  - Permadeath padrão (Pokémon desmaiado é removido; perder o time encerra a run).
  - QoL: TMs reutilizáveis, Pokémon seguidor, IVs/EVs clarificados, evoluções por troca simplificadas, shiny ~1/100, customização de personagem, potion brewing, Battle Simulator.
- **Popularidade:** #1 Emerald (RomHackHub); #7 GamingMag; #2 PokemonROMWorld 2025; 21.784 downloads só no RomsFun (um site, não o total). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-emerald-rogue/ · https://www.pokeharbor.com/2022/08/pokemon-emerald-rogue/ · https://www.gamingmag.co.uk/best-pokemon-rom-hacks/

### 5.4 Pokémon Run & Bun — o Kaizo justo

- **Base:** Emerald (GBA). **Criador:** dekzeh. **Versão:** v1.07 (abr/2023), completo, sem updates desde então.
- **Resumo:** Dificuldade nível Kaizo de Emerald, inspirado em Emerald Kaizo e Radical Red. Hoenn redesenhada, ordem da jornada mudada, quase 500 batalhas reconstruídas à mão. A história continua a de Emerald — a proposta é transformar cada luta de chefe num quebra-cabeça, com level caps e sem grinding.
- **Sistemas principais:**
  - Pokémon da Gen 1 à Gen 8 com mecânicas de batalha da Gen 8; Mega Evolução.
  - **Level caps atrelados aos chefes [JÁ TEMOS level cap]**; **EVs removidos completamente**; **IVs visíveis na tela de resumo**.
  - NPC em todo Pokémon Center que relembra golpes, maximiza IVs e troca natures (por um preço).
  - Endless Candy e repelente liga/desliga — foco em planejar, não em grindar.
  - Sem necessidade de HMs para atravessar o mapa; field effects em locais especiais.
  - Trades únicas, move tutors, lendários vagantes; documentação completa de locais, itens e times.
- **Popularidade:** #2 Emerald (RomHackHub); #4 geral (RomHackHub); tier Kaizo no Beyond Kanto; "o hack que jogadores de Nuzlocke usam para se provar". Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-run-and-bun/ · https://www.pokeharbor.com/2023/05/pokemon-run-bun/ · https://romhackhub.com/lists/best-emerald-rom-hacks/

### 5.5 Pokémon Renegade Platinum — o "Platinum como deveria ser"

- **Base:** Platinum (DS). **Criador:** Drayano. **Versão:** v1.3.0 (abr/2019), completo.
- **Resumo:** Mantém Sinnoh, mas corrige as queixas do original: todos os 493 Pokémon, tipo Fairy, dados atualizados até Ultra Sun/Ultra Moon, chefes muito mais duros e documentação completa. Considerado um dos melhores jogos para Nuzlocke.
- **Sistemas principais:**
  - Todos os 493 Pokémon obteníveis; todos os 4 conjuntos de iniciais; Pokédex mostra a localização correta dos selvagens.
  - Tipo Fairy; buffs e retypes próprios; patch Classic remove as mudanças próprias.
  - Treinadores refeitos com IA de chefes; Elite Four e Campeã sorteiam 1 de 4 times; níveis até ~70 na Elite Four.
  - Evoluções por troca removidas (nível ou item como pedra).
  - QoL (a lista mais longa do top 20): TMs efetivamente infinitas, nature mostrada como "Brave (+Atk, -Spe)", shiny 1/512, patch SpeedUp opcional, bicicleta e Poké Radar desde o início, Move Relearner e tutors gratuitos reunidos, pesca sempre dá encontro, ciclos de ovo zerados, NPC que treina níveis ou EVs, obstáculos de HM removidos onde possível.
  - Eventos novos: extra da Equipe Galactic, míticos, batalhas com Lucas/Dawn.
- **Popularidade:** #1 NDS em 3 listas 2025/2026 (RomHackHub, PokemonROMWorld, Operation iDroid); #8 GamingMag; "provavelmente o jogo de Nuzlocke mais recomendado em qualquer plataforma". Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-renegade-platinum/ · https://www.beyondkanto.com/rom-hacks/best-ds-pokemon-rom-hacks/ · https://pokemonromworld.com/blog/best-nds-pokemon-rom-hacks

### 5.6 Pokémon Crystal Clear — o mundo aberto

- **Base:** Crystal (GBC). **Criador:** ShockSlayer. **Versão:** v2.6.0 (2026, verificável fora do Discord; download oficial só pelo Discord), completo e ativamente atualizado.
- **Resumo:** Transforma Crystal em mundo aberto total: escolha o inicial, o personagem e a cidade inicial em Johto ou Kanto, explore as duas regiões livremente, 16 ginásios em qualquer ordem com dificuldade escalonada por número de insígnias.
- **Sistemas principais:**
  - **Mundo aberto:** sem travas de HM, sem barreiras de enredo; Magnet Train e Fast Ferry gratuitos; HMs retrabalhados.
  - **24 starters** à escolha; **6 personagens jogáveis** com customização de cores.
  - **16 ginásios em qualquer ordem** com level scaling por insígnias; rematches de ginásio; nova Elite Four com rematch mais forte.
  - Todos os 251 Pokémon de Gen 1–2 capturáveis.
  - Pokémon seguidor com interações; Advanced Dex (locais, learnsets, stats); **sistema de casas** (comprar e decorar casas em qualquer cidade; House Key teleporta para casa).
  - Move tutors (egg moves, TMs de Gen 1, moves futuros); chaining para shinies; banco com depósito automático; save pós-batalha.
  - QoL: bicicleta e Headbutt sem precisar do golpe; múltiplos designs de bag; menus rápidos.
  - Mecânicas de batalha Gen 2 puras: sem split, habilidades, Mega ou Dynamax.
- **Popularidade:** #1 GBC (RomHackHub); #1 "Best GBC ROM Hacks 2026" (Operation iDroid); #12 GamingMag; matéria dedicada no GameRant. Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-crystal-clear/ · https://gamerant.com/pokemon-crystal-clear-open-world-game-best-rom-hack/ · https://romhackhub.com/lists/best-gbc-pokemon-rom-hacks/

### 5.7 Pokémon Quetzal — o "tudo-em-um"

- **Base:** Emerald (GBA). **Criador:** TenmaRH. **Versão:** v0.9.1 (out/2026), em desenvolvimento pré-1.0, mas com conteúdo principal completo. Disponível em inglês, espanhol e **pt-BR**.
- **Resumo:** O hack maximalista de Emerald: três regiões completas, Pokémon das Gens 1–9 (mais iniciais da Gen 10), todas as mecânicas modernas de batalha e multiplayer opcional para até 4 jogadores. Começou em 2020 como "Pokémon Emerald Multiplayer".
- **Sistemas principais:**
  - **Três regiões completas** (Kanto, Johto, Hoenn), cada uma com sua Liga; troca de aventura via MISC → TRAVEL; times/recursos compartilhados ou independentes.
  - Pokémon das Gens 1–9 + iniciais da Gen 10 (1.025 Pokémon segundo o PokeEmerald); formas regionais Alolan/Galarian/Hisuian/Paldean.
  - **Todas as mecânicas modernas:** Mega Evolução (incl. novas de Legends: Z-A e Mega permanente), Z-Moves, Dynamax, Gigantamax, Terastalização.
  - **Multiplayer 1–4 jogadores** (local/online): ver outros jogadores no mapa, batalhas, co-op contra treinadores, trocas de qualquer lugar.
  - Pokémon seguidor de **0 a 6**; **113 personagens jogáveis**; jogar como qualquer Pokémon; **84 starters**; 113 Battle Helpers.
  - DexNav **[JÁ TEMOS o básico]**; selvagens visíveis no overworld **[JÁ TEMOS]**; montarias (montar qualquer Pokémon); PC em qualquer lugar; PC com 67 boxes.
  - EXP Share All; level-up gratuito anti-grind; 30 quests; caça a lendários no pós-jogo; Battle Frontier funcional.
  - 3 variantes de shiny ("Radiant") + taxa de shiny ajustável; **5 níveis de dificuldade**; modos Normal, Random (randomizer embutido), Cheats e Nuzlocke; rematches repetíveis; Move Tutor no menu da party; HMs não obrigatórios; teleporte estilo Fly.
- **Popularidade:** descrito como "um dos ROM hacks de GBA mais populares"; **82.387 plays no Snokido** (avaliação 95/100, 1.018 avaliações); #1 na categoria "Playing with friends" (PokeEmerald). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://pokemonquetzal.net/ · https://pokemonquetzal.net/features/ · https://www.snokido.com/game/pokemon-quetzal · https://gbacodes.com/pokemon-quetzal/

### 5.8 Pokémon Gaia — o clássico de região nova

- **Base:** FireRed (GBA). **Criador:** Spherical Ice. **Versão:** Beta v3.2 (nov/2018); história principal completa (8 ginásios, Elite Four, Campeão), sem pós-jogo; v4 planejada sem data [NÃO CONFIRMADO se ainda está em desenvolvimento].
- **Resumo:** Aventura clássica numa região nova, Orbtus, terra de ruínas antigas e terremotos, com o Professor Redwood e os Regis. O hack "clássico bem-feito": região nova, história original e mecânicas modernas sobre FireRed, sem ser hack de dificuldade.
- **Sistemas principais:**
  - Nova região Orbtus (100 áreas); Mega Evolução com 30 Mega Stones escondidas; tipo Fada; Physical/Special split.
  - Pokémon da Gen 1 à Gen 6; moves, habilidades e movesets fiéis a Omega Ruby/Alpha Sapphire; itens competitivos modernos.
  - Dive com mapas subaquáticos, Rock Climb, Hidden Grottoes, Secret Temples.
  - Bug-Catching Contest, Battle Marsh (estilo Battle Maison); TMs reutilizáveis; correr dentro de prédios; EXP ao capturar; sprites 64×64 estilo DS; músicas originais.
  - Iniciais incomuns: Yanma, Swinub e Tangela.
- **Popularidade:** **Hack of the Year 2015 (PokéCommunity)**; #4 CheatCC 2026; #8 GBA (RomHackHub); thread de 2015 com 380.302 visualizações. Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://www.pokemongaia.com/ · https://www.cheatcc.com/articles/the-10-greatest-pokemon-rom-hacks/ · https://romhackhub.com/lists/best-gba-pokemon-rom-hacks/

### 5.9 Pokémon Polished Crystal — o Crystal modernizado

- **Base:** Crystal (GBC), sobre a disassembly `pret/pokecrystal` (código aberto). **Criador:** Rangi42 e equipe. **Versão:** v3.2.3 (dez/2025), completo; builds regular, faithful e debug.
- **Resumo:** "Como seria Crystal se a Game Freak o refizesse hoje, ainda no GBC": importa tipos, habilidades, split, novas evoluções e formas regionais, restaura conteúdo cortado, adiciona áreas originais e muito QoL — tudo em hardware GBC.
- **Sistemas principais:**
  - Physical/Special split, tipo Fairy, habilidades, natures; **391 Pokémon únicos** (289 espécies + 46 variantes regionais + 56 formas cosméticas), todos capturáveis num só jogo.
  - 73 novos golpes, **75 TMs reutilizáveis** e 31 move tutors.
  - **New Game setup customizável:** ligar/desligar natures e habilidades; escolher o sistema de EV (sem limite, limite moderno de 510, ou EVs desligados).
  - Battle engine refeita; overworld a 60 FPS; clima visível; Pokédex estilo HGSS (base stats, egg groups, mapa de encontros).
  - PC redesenhado; QoL: always-run, Repel contínuo, no-exp opcional, bag expandida, lendários desmaiados renascem após a Elite Four, evoluções por troca sem outro jogador.
  - Mapas refeitos e novos (Celadon University, Yellow Forest, Lucky Island); pós-jogo com rematches e evento após vencer Red.
- **Popularidade:** #2 GBC (RomHackHub); #10 GamingMag; #3 "Best GBC ROM Hacks 2026" (Operation iDroid). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-polished-crystal/ · https://raw.githubusercontent.com/rjd1922/polishedcrystal/master/README.md · https://www.gamingmag.co.uk/best-pokemon-rom-hacks/

### 5.10 Pokémon Prism — o ambicioso de GBC

- **Base:** Crystal (GBC). **Criador original:** Koolboyman; continuado pela RainbowDevs. **Versão:** v0.95 build 0254 Hotfix 5 (ago/2023), beta jogável; v0.96 em desenvolvimento.
- **Resumo:** Você é Prism, filho(a) de Lance, na região industrial de Naljo (maior que Johto, 10 cidades) — obcecada por industrialização a qualquer custo. Famoso também pela história: recebeu cease and desist da Nintendo em 21/12/2016, dias antes do lançamento; a build vazou no 4chan e a equipe retomou o desenvolvimento.
- **Sistemas principais:**
  - Nova região Naljo + pós-jogo em Rijon, Johto, Kanto e Tunod — até **6 regiões** e **20 insígnias**.
  - 253 Pokémon (Gens 1–4), incluindo Sylveon e fakemon lendários; Naljo Dex com ordem própria.
  - **Três novos tipos:** Gas, Sound e Fairy (a maioria das fontes) — o RomHackHub lista Gas, Sound e Abnormal **[NÃO CONFIRMADO qual é o terceiro tipo]**.
  - **Trechos jogando como um Pokémon** (começando com Larvitar) para desbloquear segredos.
  - **Trainer Abilities / crafting:** minerar, fundir e criar itens (incl. joias); pular abismos; explorar o subterrâneo.
  - Sistema Gold Tokens (80–100, número exato [NÃO CONFIRMADO]); novo sistema de relógio (dias, meses e anos, não tempo real); minigames; áreas side-scrolling; 12 opções de treinador com cores personalizáveis.
- **Popularidade:** #3 GBC (RomHackHub); #6 CheatCC; #9 GamingMag; #2 "Best GBC ROM Hacks 2026" (Operation iDroid). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-prism/ · https://rijon.fandom.com/wiki/Pok%C3%A9mon_Prism · https://www.cheatcc.com/articles/the-10-greatest-pokemon-rom-hacks/

### 5.11 Pokémon Glazed — o gigante de três regiões

- **Base:** Emerald (GBA). **Criador original:** redriders180 (Lucbui); continuação por TrainerX493. **Versão:** v9.1 (mai/2022), completo; o criador original declarou a v8.6.3 como final dele. Removido do PokéCommunity em 28/02/2024 após pedido de takedown.
- **Resumo:** Um dos hacks mais longos já feitos: três regiões — Tunod (nova), Johto (retrabalhada) e o arquipélago Rankor — numa história em que o mundo Pokémon e o mundo real começam a colidir. Run completa: 40+ horas.
- **Sistemas principais:**
  - Três regiões; **cinco iniciais** (todos capturáveis depois); Pokémon de Sinnoh, Unova e Kalos.
  - Physical/Special split; tipo Fada; Dream World Pokémon; rematches de treinadores e de todos os Líderes.
  - Lendários de Kanto a Sinnoh + 8 de Unova; Mega Evolução em versões posteriores (detalhe [NÃO CONFIRMADO]).
  - TMs reutilizáveis; Running Shoes desde o início; v9.1: movepools refeitos, críticos 1,5x, shiny 1/4096, ovos sempre no nível 1, Hidden Power mostra o tipo.
  - Variante **Blazed Glazed**: IA mais difícil, menos dinheiro inicial, adições da Gen 6.
- **Popularidade:** **Hack of the Year 2014 (PokéCommunity)**; #9 GBA (RomHackHub); #27 Top 50 PokeCoders 2026; "presente nas listas de recomendação há mais de uma década"; 14.688 downloads só no RetroGameTalk (um site, não o total). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-glazed/ · https://www.pokemoncoders.com/best-pokemon-rom-hacks/ · https://retrogametalk.com/repo/gba-roms/pokemon-glazed/

### 5.12 Pokémon Emerald Kaizo — o original da dificuldade extrema

- **Base:** Emerald (GBA). **Criador:** SinisterHoodedFigure. **Versão:** v2.0 com correção v2.1 (mar/2020), completo. (Um guia afirma existir uma "1.1" de fev/2026 — **[NÃO CONFIRMADO]**, nenhuma outra fonte confirma.)
- **Resumo:** O hack Kaizo original de Emerald: mesma história e Hoenn, mas treinadores, ginásios, encontros e níveis reconstruídos para transformar cada batalha importante num exame de preparação. Famoso como referência de Hardcore Nuzlocke.
- **Sistemas principais:**
  - **Sem itens em batalha** (só held items); inimigos também não usam itens; **ginásios com 6 Pokémon**; Liga no nível 100.
  - Todos os 386 Pokémon das Gens 1–3 capturáveis, sem troca; encontros reescritos em 125+ zonas.
  - Movepools alterados; Rare Candies baratos antes da Elite Four (o criador afirma que grinding de EVs não é necessário).
  - Evoluções facilitadas: pedras à venda em Fallarbor; Umbreon/Espeon por Moon/Sun Stone; ingressos de eventos para lendários.
  - Mecânica Gen III pura: sem split, sem Fada, sem Mega — citado explicitamente pelas fontes.
- **Popularidade:** #1 Kaizo (RomHackHub); #11 Emerald (RomHackHub); artigo próprio na Wikipédia; em 2021 o streamer pChal completou um Hardcore Nuzlocke após **151 tentativas e ~1 ano**. Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://en.wikipedia.org/wiki/Pok%C3%A9mon_Emerald_Kaizo · https://pokepatched.com/hacks/pokemon-emerald-kaizo/ · https://romhackhub.com/lists/best-kaizo-pokemon-rom-hacks/

### 5.13 Pokémon Emerald Seaglass — o aconchegante

- **Base:** Emerald (GBA). **Criador:** Nemo622 (mesmo autor do Lazarus). **Versão:** v3.0 (set/2024), completo; distribuído pelo Ko-fi do criador.
- **Resumo:** Um "remake aconchegante" de Emerald: mesma história e Hoenn, mas gráficos redesenhados num estilo suave inspirado em GBC, motor modernizado e conteúdo secundário lúdico (pinball, mergulho, poço de desejos). Dificuldade próxima à do original, com Hard Mode opcional.
- **Sistemas principais:**
  - Overhaul visual completo estilo GBC (desligável); novos sprites de líderes, Elite Four e Frontier Brains.
  - Todos os Pokémon das Gens 1–3 + evoluções cross-gen (Roserade, Mamoswine, Farigiraf) e algumas espécies mais novas.
  - Physical/Special split e tipo Fada (base: pokeemerald-expansion).
  - **Pokémon seguidor** (escolha o seguidor no menu do time); DexNav **[JÁ TEMOS o básico]**; Pokédex aprimorada (métodos de evolução e learnsets).
  - Minigames/eventos: pinball (itens raros e ovos de Alola), competição de mergulho (Scuba Safari), Wishing Well em Rustboro (gacha: Wishing Stars por Pokémon aleatórios de nível 1).
  - Rebalanceamento de fracos com novos tipos/movesets (ex.: Noctowl Fantasma/Voador, Sceptile Grama/Dragão).
  - QoL: HMs não ocupam slots; auto-run com R; livro de configurações no quarto (Hard Mode opcional, soft level cap por padrão); menu de cheats; editor de EV/IV na Battle Frontier; Battle Tent e Battle Factory.
- **Popularidade:** #13 GamingMag; #14 PokeCoders Top 50; #9 Magfone; #8 Emerald (RomHackHub); "highly popular" (CheckpointDB); 9,3 mil plays só no EmulatorGamer (um site). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-emerald-seaglass/ · https://www.gamingmag.co.uk/best-pokemon-rom-hacks/ · https://www.pokemoncoders.com/best-pokemon-rom-hacks/

### 5.14 Pokémon Inclement Emerald — o difícil e justo

- **Base:** Emerald (GBA), sobre pokeemerald (um dos primeiros hacks sérios de decomp). **Criador:** Buffel Saft. **Versão:** v1.13 (abr/2022); jogável do início ao pós-jogo, mas parado sem release nova há 3+ anos. Base declarada do Elite Redux.
- **Resumo:** Um Emerald mais difícil e justo, inspirado nos hacks do Drayano: mesma história e mapa, mas quase tudo que se enfrenta mudou — maioria dos não-lendários das Gens 1–7 capturável, escolha de inicial de qualquer região, Mega Evolução com Megas customizadas.
- **Sistemas principais:**
  - Maioria dos não-lendários das Gens 1–7; 8 encontros de grama por rota + extras em árvores, areia e berries.
  - **3 modos de dificuldade:** Normal, Hard (treinadores com EVs até 510) e Challenge (Hard + sem itens em batalha e sem Shift); level cap com escala de treinadores/selvagens **[JÁ TEMOS level cap]**.
  - Mega Evolução, incluindo Megas customizadas (Milotic, Flygon); sem Z-Moves.
  - Moves, habilidades, itens e mecânicas das Gens 4–7; clima retrabalhado; 100 TMs reutilizáveis, 8 HMs, 143 tutor moves; sistema alternativo de HMs.
  - Pokédex in-game com base stats, learnsets e egg moves; NPCs que alteram EV, IV e Nature; Exp. Share customizado; Poke Vial (cura em qualquer lugar); bag com stacks de 999; autorun.
  - Rematches diários no pós-jogo. **Battle Frontier e Trainer Hill INACESSÍVEIS** (confirmado). DexNav citado só por fonte não confiável — **[NÃO CONFIRMADO]**.
- **Popularidade:** #16 GamingMag; #5 Emerald (RomHackHub); #7 GBA (RomHackHub); "a melhor forma de jogar Emerald" para alguns fãs (ScreenRant). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-inclement-emerald/ · https://www.beyondkanto.com/rom-hacks/best-emerald-rom-hacks/ · https://screenrant.com/pokemon-rom-hacks-better-than-main-games/

### 5.15 Pokémon Sacred Gold / Storm Silver — o "HGSS difícil"

- **Base:** HeartGold (Sacred Gold) / SoulSilver (Storm Silver), DS. **Criador:** Drayano. **Versão:** v1.05 (jun/2012), completo. Sucessor anunciado (Aurora Crystal, 2023) sem versão lançada confirmada.
- **Resumo:** Mantém Johto + Kanto completos, mas com todos os 493 Pokémon das Gens 1–4 capturáveis, National Dex desde o início, líderes e Elite Four com times de 6 e IA melhor, curva mais alta e lutas-bônus.
- **Sistemas principais:**
  - Todos os 493 Pokémon num playthrough, quase todos antes da primeira Elite Four; National Dex ao receber a Pokédex.
  - Ginásios e Elite Four com times completos de 6; treinadores refeitos; batalhas extras (Ethan/Lyra, Cynthia, Steven); Arceus como "chefe final".
  - Mudanças em moves, habilidades, tipos e TMs (patch Complete); patch Classic mantém os dados originais.
  - Evoluções por troca substituídas por métodos solo; curva de selvagens mais alta; novos eventos ao longo de Johto e Kanto.
  - Sem tipo Fairy (só em mod não oficial), sem Mega/Z-Moves/Dynamax, sem level caps impostos.
- **Popularidade:** #3 NDS (PokemonROMWorld); #3/#4 NDS (RomHackHub); #10 Beyond Kanto 2026; muito jogado em Nuzlocke. Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/lists/best-nds-pokemon-rom-hacks/ · https://pokemonromworld.com/blog/best-nds-pokemon-rom-hacks · https://www.beyondkanto.com/rom-hacks/best-ds-pokemon-rom-hacks/

### 5.16 Pokémon Blaze Black / Volt White — o primeiro overhaul de Drayano

- **Base:** Black (Blaze Black) / White (Volt White), DS. **Criador:** Drayano. **Versão:** v3.1 (dez/2011), completo. Não confundir com Blaze Black 2 / Volt White 2 nem com o Redux (2023).
- **Resumo:** Mantém Unova, mas quebra a restrição de só haver Pokémon novos da Gen 5 até o pós-jogo: todos os 649 Pokémon das Gens 1–5 num único save, sem troca. Todos os treinadores refeitos, curva mais íngreme. O modelo que Drayano refinou depois em Sacred Gold/Storm Silver e Renegade Platinum.
- **Sistemas principais:**
  - Todos os 649 Pokémon antes da Elite Four; lendários das 5 gerações como encontros selvagens de 1%.
  - Todas as tabelas de encontros reescritas; todos os treinadores refeitos; mais batalhas Double, Triple e Rotation.
  - 600+ movesets de level-up editados; Dream World abilities; evoluções por troca alteradas para item/nível.
  - Pós-jogo: rematches de líderes disfarçados no leste de Unova; patches Full (muda stats/moves/habilidades) e Clean (só encontros, treinadores, evoluções e itens).
- **Popularidade:** #5 NDS (RomHackHub, na forma Blaze Black 2/Volt White 2); o Beyond Kanto 2026 recomenda o Redux como versão atual de Gen 5. Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-blaze-black/ · https://romhackguides.com/hacks/blaze-black-volt-white/ · https://www.beyondkanto.com/rom-hacks/best-pokemon-rom-hacks/

### 5.17 Pokémon Light Platinum — o pioneiro de região nova

- **Base:** Ruby (GBA) — **não é Platinum de DS**, apesar do nome. **Criador:** WesleyFG. **Versão:** Final, completo (data da versão Final [NÃO CONFIRMADO]; última citada: mai/2017). Variantes: Light Platinum Plus e Mega Light Platinum; remake separado para DS com demo em abr/2026.
- **Resumo:** Um dos hacks clássicos mais influentes: duas regiões novas, Zhery e Lauren, 16 ginásios no total e duas ligas. A história começa com um sonho de Arceus, Dialga, Palkia e Giratina; o jogador entende a língua secreta de Alpha. Após virar Campeão, há o Pokémon World Championship.
- **Sistemas principais:**
  - Duas regiões originais com ginásios, Elite Four e liga próprios; tiles e sprites novos.
  - Pokémon da Gen 1 à Gen 5, todos os lendários; Safari Zone com 4 ambientes; honey trees.
  - Pokémon World Championship como evento pós-Campeão.
  - Versão Plus: physical/special split, mais Pokémon e moves — com bug conhecido no evento final (contorno: mover o save para a versão Final).
  - A versão Final original NÃO tem split nem modos de dificuldade nem level caps — a dificuldade vem da duração da jornada.
- **Popularidade:** **Hack of the Year 2012 (PokéCommunity)**; #10 GBA (RomHackHub); #12 GBA 2025 (PokemonROMWorld); "o hack que mostrou a muitos jogadores o que um jogo feito por fãs poderia ser". Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-light-platinum/ · https://romhackhub.com/lists/pokemon-rom-hacks-new-regions/ · https://poketeca.com.br/en/hack/pokemon-light-platinum/

### 5.18 Pokémon Dark Rising — o clássico sombrio de FireRed

- **Base:** FireRed (GBA). **Criadores:** DarkRisingGirl e DarkRisingKid. **Versão:** original de 2012, completo. Edições paralelas: Kaizo edition (SinisterHoodedFigure) e Remake 2026 (Lord Lucario, 650+ Pokémon, Mega).
- **Resumo:** Troca Kanto pela Core Region e o tom alegre por história sombria: desastres climáticos, sonho profético, vilão conhecido só como V. Lembrado pelo mistério da trama e pelos líderes com Pokémon "chefes".
- **Sistemas principais:**
  - Nova região Core Region, 8 ginásios, vilão V; starters do tipo Dragão (trio exato diverge entre fontes — **[NÃO CONFIRMADO]**).
  - 386 Pokémon (Gens 1–5 no Pokédex de FireRed); golpes mais novos (Shadow Claw, Roost, Scald); Dream World abilities; egg moves aprendidos por level-up.
  - Ginásios com Pokémon assinatura que o jogador não pode capturar; Nurse Joy e Doctor Roy em todo Center, com duplas opcionais para EXP.
  - Cameos do anime (Ash, Misty, Brock); dificuldade alta; Elite Four com time nível 99–100 no pós-jogo (relato de jogadores, [NÃO CONFIRMADO por fonte oficial]).
  - O original NÃO tem split nem Mega (só no Dark Rising 2 e no remake 2026).
- **Popularidade:** #11 GBA (RomHackHub); #8 FireRed (RomHackHub); "um dos FireRed hacks mais populares já feitos"; thread original com 114+ páginas no PokéCommunity. Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-dark-rising/ · https://www.generationamiga.com/2026/08/08/pokemon-dark-rising-remake-gets-new-maps-mega-evolutions-and-650-pokemon/ · https://romhackhub.com/lists/best-gba-pokemon-rom-hacks/

### 5.19 Pokémon Liquid Crystal — o remake de Crystal em GBA

- **Base:** FireRed (GBA). **Criador:** linkandzelda. **Versão:** Live Beta 3.3.00512 (set/2016), **incompleto**; sem data de versão final. Há quem considere o projeto abandonado, mas não há encerramento oficial confirmado.
- **Resumo:** Remake completo de Crystal refeito no motor de FireRed, com gráficos de GBA, música remasterizada e a jornada Johto → Kanto reconstruída, mais as Orange Islands como terceira região. Hack de nostalgia/visual, não de dificuldade.
- **Sistemas principais:**
  - Johto e Kanto redesenhados em estilo GBA; Orange Islands com ginásios e enredo próprios (parte que parece incompleta).
  - Ciclo dia/noite com RTC (com relatos de bugs); clima que muda com as estações; novas áreas escondidas; música remasterizada.
  - TMs reutilizáveis e Running Shoes em ambientes internos (fontes secundárias).
  - Sem split nem tipo Fada; Pokédex diverge entre fontes (Gen I–V vs. Gen I–III) — **[NÃO CONFIRMADO]**.
- **Popularidade:** ~15.000 downloads da beta 3.1 no lançamento e 137.000 pessoas que "ao menos olharam" o projeto (Game Developer, números da época); 46.447 downloads só no RetroGameTalk (um espelho). Downloads totais atuais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-liquid-crystal/ · https://www.gamedeveloper.com/design/five-year-pok-mon-crystal-remake-project-needs-your-feedback · https://retrogametalk.com/repo/gba-roms/pokemon-liquid-crystal/

### 5.20 Pokémon Ash Gray — o anime jogável

- **Base:** FireRed (GBA). **Criador:** metapod23. **Versão:** Beta 4.5.3, **inacabado** — a história para no meio das Orange Islands. Patch comunitário não oficial "Unofficial v1.0" (jul/2026) corrige bugs, sem continuar a história.
- **Resumo:** Você é Ash Ketchum e joga a 1ª temporada do anime episódio por episódio, de Pallet Town até a Liga Índigo e parte das Orange Islands. Começa com um Pikachu teimoso, sem inicial tradicional.
- **Sistemas principais:**
  - 116 eventos + 2 de filme, seguindo os episódios em ordem; Pikachu seguidor que recusa a Pokébola e a Thunder Stone.
  - HMs substituídos por ferramentas: machado (Cut), jangada (Surf), picareta (Rock Smash), teletransporte por computador (Fly), Climb Kit, Whirlpuller.
  - Batalhas roteirizadas do anime: derrota forçada contra Brock, Pikachu recusando lutar contra Misty, Charizard desobedecendo.
  - Ciclo dia/noite e calendário (fonte secundária — **[NÃO CONFIRMADO por fonte primária]**).
  - Sem split, Fada ou Mega — mecânica Gen III de FireRed; sem DexNav, raids, roguelike, randomizer ou Battle Frontier confirmados.
- **Popularidade:** #14 GBA (RomHackHub); #9 "10 Best Pokemon ROM Hacks Of All Time" (PokeCoders); avaliação 4,8/5 no PokéCommunity ("um dos maiores hacks já feitos"). Downloads totais [NÃO CONFIRMADO].
- **Fontes:** https://romhackhub.com/hacks/pokemon-ash-gray/ · https://www.pokemoncoders.com/best-pokemon-rom-hacks-of-all-time/ · https://www.pokecommunity.com/showthread.php?t=317471

### 5.21 Menções honrosas (pesquisados, fora do top 20)

| Hack | Base | Por que ficou fora do top 20 | O que ele ensina mesmo assim |
|---|---|---|---|
| Theta Emerald EX | Emerald | Abandonado desde 2017; não aparece nas listas de 2026 | Hoenn com 721 Pokémon e Megas — prova de que "Pokédex gigante" não segura popularidade sozinha |
| Mega Power | Emerald | #39 PokeCoders; nicho de história | História guiada com 3 regiões; Mega Mewtwo sem Mega Stone; Exp. Share estilo Gen VI desligável |
| Adventure Red Chapter | FireRed | Beta 15 (2020), Vol. 1 final, Vol. 2 em dev. | Adaptação de mangá em capítulos; item Lens (ver EV/IV); dia/noite + RTC; level cap 255 |
| Snakewood | Ruby | Cult classic de 2010, nicho (e polêmico) | Fakemon e humor negro vendem fama, não retenção; versão Improved (2024) mostra o valor de QoL retroativo |
| Ultra Violet | FireRed | Nicho de colecionador, fora das listas 2025/2026 | "Todos os 386 num save só" é uma proposta forte e barata — e o Generations já a cumpre em parte |
| Emerald Enhanced | Emerald | Sem posição em ranking nas fontes consultadas; versão divergente | Mundo aberto + autoscaling + facções + NG+ + conquistas — o "theme park" de Emerald, útil como catálogo de ideias para pós-1.7 |

---

## 6. Mapa de sistemas — quem tem o quê

Legenda: ● tem · ◐ tem em parte / variante · ○ não tem (ou não confirmado nas fontes) · — não se aplica à base.

| Sistema | Unbound | Radical Red | Rogue | Run & Bun | Reneg. Plat. | Crystal Clear | Quetzal | Gaia | Polished | Prism | Glazed | Kaizo | Seaglass | Inclement | SG/SS | BB/VW | Light Plat. | Dark Rising | Liquid Cr. | Ash Gray |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mega Evolução | ● | ● | ● (EX) | ● | ○ | ○ | ● | ● | ○ | ○ | ◐ | ○ | ○ | ● | ○ | ○ | ◐ (variante) | ◐ (remake) | ○ | ○ |
| Tipo Fada | ● | ● | ● (EX) | ● | ● | ○ | ● | ● | ● | ◐ | ● | ○ | ● | ● | ○ | ○ | ○ | ○ | ○ | ○ |
| Physical/Special split | ● | ● | ● (EX) | ● | ● | ○ | ● | ● | ● | ○ | ● | ○ | ● | ● | ● | ● | ◐ (Plus) | ○ | ○ | ○ |
| DexNav / busca | ● | ● | ○ | ○ | ○ | ● (Adv. Dex) | ● | ○ | ● (Dex) | ○ | ○ | ○ | ● | ◐ | ○ | ○ | ○ | ○ | ○ | ○ |
| Pokémon seguidor | ○ | ● | ● | ○ | ○ | ● | ● (0–6) | ○ | ○ | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ● (Pikachu) |
| Ciclo dia/noite | ● | ● | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ● | ● | ○ | ○ | ● | ◐ |
| Modos de dificuldade | ● (4) | ● (3) | ● (5) | ○ | ○ | ○ | ● (5) | ○ | ○ | ○ | ○ | ○ | ◐ (Hard) | ● (3) | ○ | ○ | ○ | ○ | ○ | ○ |
| Level cap por chefe | ○ | ● | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ◐ (soft) | ● | ○ | ○ | ○ | ○ | ○ | ○ |
| TMs reutilizáveis | ● | ● | ● | ○ | ● | ● | ● | ● | ● | ○ | ● | ○ | ● | ● | ● | ● | ○ | ○ | ● | ○ |
| HMs sem slot / sem HM slave | ● | ● | ● | ● | ● | ● | ● | ○ | ○ | ○ | ○ | ○ | ● | ● | ○ | ○ | ○ | ○ | ○ | ● (ferramentas) |
| Mostrar EV/IV/nature | ● | ● | ● | ● (IV) | ● | ○ | ● | ○ | ○ | ○ | ○ | ○ | ● (editor) | ● | ○ | ○ | ○ | ○ | ○ | ○ |
| Rematches | ● | ● | ○ | ○ | ○ | ● | ● | ○ | ○ | ○ | ● | ○ | ○ | ● | ● | ● | ○ | ○ | ○ | ○ |
| Battle Frontier / instalações | ● (4) | ○ | ○ | ○ | ○ | ○ | ● | ◐ (Marsh) | ○ | ○ | ○ | ○ | ◐ (Tent/Factory) | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Randomizer embutido | ○ | ● | ○ | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| New Game+ | ● | ● | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Minigames | ● | ○ | ○ | ○ | ○ | ○ | ○ | ● | ○ | ● | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Missões com log | ● (84) | ○ | ○ | ○ | ○ | ○ | ● (30) | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Mundo aberto / ordem livre | ○ | ○ | ○ | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Roguelike / runs | ○ | ○ | ● | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |
| Multiplayer | ○ | ○ | ◐ (app) | ○ | ○ | ○ | ● (1–4) | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ |

Leitura rápida da tabela: **TMs reutilizáveis e HMs sem slot são quase universais no topo**; **mostrar EV/IV/nature** aparece em metade do top 10; **modos de dificuldade e level cap** são marca dos hacks de desafio; **missões com log, minigames e mundo aberto** são raros e caros — só os projetos maiores os têm.

---

## 7. Comparação com o Generations — o que já temos, o que falta, o que esbarra nas regras

### 7.1 O que já temos (e está no nível do top 20)

| Sistema | No Generations | Equivalente no top 20 |
|---|---|---|
| Cores de efetividade no nome do golpe e na Party | Item 5 (SUPER laranja, POUCO vermelho, SEM EFEITO cinza) | Nenhum hack do top 20 faz isso do mesmo jeito — é diferencial nosso |
| Level cap | Item 2 | Radical Red, Run & Bun, Inclement Emerald |
| Selvagens visíveis 3–6 | Item 3 | Quetzal, Modern Emerald (base) |
| DexNav (básico, dado ao resgatar o Birch) | Item 11 | Unbound, Radical Red, Seaglass, Quetzal |
| Estrela shiny dourada | Item 4 | — (detalhe de polimento nosso) |
| Painel da Party estilo BW | Item 8 | — (visual nosso) |
| Balanceamento de chefes (flags, movesets, AI) | Item 6 | Radical Red, Drayano (Renegade/Sacred/Blaze) |
| Textos traduzidos (453 itens) | Item 10 | Quetzal (pt-BR oficial) é o único do top 20 com pt-BR |
| Mega Evolução | Planejada para a 1.8 (41 formas) | Unbound, Radical Red, Inclement, Quetzal, Seaglass (não tem) |

### 7.2 O que falta — e se encaixa no escopo Gen I–III / GBA

| Sistema que falta | Quem tem no top 20 | Encaixe no nosso escopo |
|---|---|---|
| Mostrar EV/IV/nature na tela de resumo | Run & Bun (IV visível), Renegade Platinum (nature "Brave +Atk -Spe"), Inclement Emerald, Radical Red | **Encaixa total.** Gen III puro, só UI + dados que já existem no save |
| NPC de ajuste de IV/nature/EV (Move Relearner, tutor, ajuste) | Run & Bun (NPC no Center), Inclement (NPCs de EV/IV/nature), Renegade (NPC que treina níveis/EVs), Radical Red (tutors) | **Encaixa total.** É QoL de pós-jogo, sem mudar mecânica |
| Modos de dificuldade no início | Unbound (4), Radical Red (3), Inclement (3), Quetzal (5) | **Encaixa, com decisão do Edu** — hoje a dificuldade é fixa por regra dele |
| TMs reutilizáveis | Quase todos (Unbound, Radical Red, Rogue, Gaia, Polished, Renegade...) | **Encaixa total.** Decisão D8 já está com o Edu (HMs também?) |
| HMs sem ocupar slot / sem HM slave | Unbound (ADM), Radical Red, Seaglass, Renegade, Crystal Clear | **Encaixa total.** A base Modern Emerald já tem liberdade de HMs; falta só tirar o slot |
| DexNav completo com busca (área, locais, learnsets) | Unbound, Radical Red, Polished Crystal (Dex estilo HGSS), Quetzal | **Encaixa total.** Evolução do DexNav que já temos |
| Rematches de líderes/treinadores (diários ou repetíveis) | Unbound (diários), Crystal Clear, Radical Red, Glazed, Quetzal | **Encaixa total.** Conteúdo de pós-jogo barato em texto + times |
| Battle Frontier própria / instalações de batalha | Unbound (4 instalações), Seaglass (Tent/Factory), Gaia (Battle Marsh) | **Encaixa, esforço alto.** A Frontier vanilla existe na base; instalações novas são trabalho grande |
| Ciclo dia/noite com encontros que mudam | Unbound, Radical Red, Liquid Crystal, Ash Gray | **Encaixa, esforço médio.** O RTC do GBA já existe; falta ligar encontros/visuais ao relógio |
| Minigames e conteúdo secundário leve | Unbound (mineração, Safari Sniper), Seaglass (pinball, mergulho, gacha), Prism (minigames), Gaia (Bug-Catching Contest) | **Encaixa, esforço baixo-médio.** Um minigame por versão é o ritmo certo |
| Missões secundárias com log | Unbound (84), Quetzal (30) | **Encaixa, esforço alto.** É o sistema que mais alonga o jogo sem tocar na história principal |
| New Game+ / randomizer embutido | Unbound, Radical Red, Quetzal | **Encaixa, esforço médio.** Randomizer embutido é o mais barato dos dois |
| Pokémon seguidor expandido (escolher o seguidor) | Seaglass (escolha no menu), Quetzal (0–6) | **Encaixa total.** A base já tem seguidor; falta a escolha |
| Pokédex com locais, learnsets e busca | Polished Crystal, Inclement Emerald, Seaglass | **Encaixa total.** É a evolução natural do item 10 (textos) |
| Shiny rate ajustável / Shiny Charm | Radical Red (odds 2/4096), Seaglass (Shiny Charm), Quetzal (ajustável) | **Encaixa total.** Barato, popular, sem risco |

### 7.3 O que falta — e esbarra numa regra (decisão do Edu, não descarte)

| Novidade interessante | Quem tem | Onde esbarra | O que o Edu precisa decidir |
|---|---|---|---|
| Tipo Fada | Unbound, Radical Red, Gaia, Glazed, Seaglass, Polished, Renegade... (quase todos) | Regra: sem tipo Fada, mecânicas Gen III | Manter sem Fada (o plano da Mega 1.8 já prevê "sem tipo Fada") ou abrir exceção só para a tabela de tipos? |
| Pokémon de Gen IV+ (até Gen 9) | Quase todos do top 10 | Regra: só Gen I–III, 386 espécies | Manter 386 ou abrir uma "leva" futura (ex.: evoluções cross-gen como Roserade/Mamoswine, que o Seaglass usa)? |
| Dynamax / Z-Moves / Terastalização | Unbound, Radical Red [NÃO CONFIRMADO], Quetzal, Rogue EX | Mecânica de outra geração + esforço enorme + quebra o escopo Gen III | Não é para a 1.7 nem 1.8; anotado só como "nunca" ou "2.0"? |
| Dificuldade Kaizo (sem itens em batalha, ginásios com 6) | Emerald Kaizo, Run & Bun, Radical Red (Hardcore) | O Edu quer jogo jogável, não punição; dificuldade hoje é fixa | Os modos de dificuldade (R2) resolvem isso sem impor Kaizo a todo mundo |
| Roguelike / runs procedurais | Emerald Rogue | Muda a identidade do jogo (Hoenn linear vira runs) | Não cabe no Generations; no máximo um modo separado, muito depois |
| Multiplayer (2–4 jogadores) | Quetzal | Inviável no cartucho GBA; só faria sentido no port PC (2.0) | Anotar para a 2.0, não para o GBA |
| Região nova / segunda região | Unbound, Gaia, Glazed, Light Platinum, Quetzal, Prism | Fora do escopo: o jogo é Hoenn | Não é para o Generations; a "segunda região" do projeto é o port PC, não Kanto |
| Fakemon / formas regionais novas | Snakewood, Prism, Quetzal | Fora do escopo Gen I–III | Não; as "formas" do projeto são as Mega da 1.8 |
| Mundo aberto (ginásios em qualquer ordem) | Crystal Clear, Emerald Enhanced | Muda a progressão de Hoenn inteira (level scaling em tudo) | Decisão grande, para depois da 1.7, se um dia |

### 7.4 O que o Generations faz que o top 20 quase não faz

- **Texto pt-BR completo** (item 10): só o Quetzal tem pt-BR oficial no top 20. É um diferencial real para o público brasileiro — vale destacar na divulgação.
- **Cores de efetividade no nome do golpe e na Party** (item 5): nenhum hack do top 20 documenta esse sistema. É original do projeto.
- **Cadeia de build com scripts verificados** (86 passos, fail-high, md5): nenhum hack do top 20 publica esse nível de processo — é vantagem de manutenção, não de jogador, mas é o que permite ao projeto receber sistemas novos sem quebrar os antigos.

---

## 8. Recomendações priorizadas (valor × esforço × risco)

Escala: valor (quanto o jogador sente), esforço [ESTIMATIVA] em tempo de trabalho focado, risco (chance de quebrar a cadeia ou o jogo). Ordem = prioridade sugerida, não ordem de execução obrigatória.

### R1 — Mostrar EV/IV/nature na tela de resumo + NPC de ajuste

- **O que é:** na tela de resumo do Pokémon, mostrar os valores de EV e IV e a nature com seus efeitos (+Atk, -Spe), como fazem Renegade Platinum e Run & Bun; e um NPC (no Centro Pokémon, como no Run & Bun) que relembra golpes, maximiza IVs e troca natures por preço.
- **Inspiração:** Run & Bun, Inclement Emerald, Renegade Platinum, Radical Red.
- **O que muda no jogo:** o jogador competitivo/casual entende o próprio time sem ferramenta externa; o NPC tira o grinding de breeding do caminho.
- **Esforço [ESTIMATIVA]:** médio — 2 a 4 semanas (UI da tela de resumo + NPC + textos pt-BR). Os dados já existem no save; é quase só apresentação.
- **Riscos:** baixo. Não toca em batalha nem em save; o risco é só de layout na tela de 240×160.
- **Dependências:** nenhuma. Pode entrar na 1.7.

### R2 — Modos de dificuldade no início + level cap por chefe com aviso

- **O que é:** na criação do save, o jogador escolhe Normal / Difícil / Desafio (nomes a decidir), como Unbound (4 modos) e Inclement Emerald (3); no Difícil/Desafio, treinadores ganham EVs e o level cap por chefe passa a ser mostrado antes da luta (o Radical Red mostra o cap do próximo chefe).
- **Inspiração:** Unbound, Radical Red, Inclement Emerald, Quetzal.
- **O que muda no jogo:** quem acha o jogo fácil tem onde ir sem o projeto virar Kaizo; quem joga casual não é afetado.
- **Esforço [ESTIMATIVA]:** médio — 3 a 5 semanas (tela de escolha, flags por modo, ajuste de times de chefes por modo, textos).
- **Riscos:** médio. Toca no balanceamento do item 6 (os times de chefes foram desenhados para dificuldade única); cada modo multiplica o teste no mGBA.
- **Dependências:** decisão do Edu — hoje a dificuldade é fixa por regra dele. Sem essa decisão, não começa.
- **Observação:** o level cap do item 2 já existe; aqui o trabalho é expor o cap ao jogador e variar os times por modo.

### R3 — TMs reutilizáveis + HMs sem ocupar slot

- **O que é:** TMs não se gastam ao ensinar (como em quase todo o top 20) e HMs podem ser usados no mapa sem ocupar slot de golpe (como Unbound/Seaglass/Radical Red).
- **Inspiração:** praticamente todo o top 20 (ver tabela da seção 6).
- **O que muda no jogo:** some a pior fricção do Emerald vanilla: guardar TM rara com medo de gastar e carregar HM slave.
- **Esforço [ESTIMATIVA]:** baixo-médio — 1 a 3 semanas. TM reutilizável é flag + texto; HM sem slot já tem precedente na base (liberdade de HMs do Modern Emerald).
- **Riscos:** baixo. Não toca em batalha; o risco é o jogador ficar forte demais cedo — mitigado pelo level cap que já existe.
- **Dependências:** decisão D8, já pendente com o Edu (HMs também devem ser reutilizáveis ou só TMs?). Resolve a pendência ao implementar.

### R4 — DexNav completo com busca na Pokédex

- **O que é:** evoluir o DexNav do item 11 para o padrão Unbound/Radical Red: buscar Pokémon por área, ver locais de encontro, learnsets e métodos de evolução na Pokédex (estilo HGSS, como no Polished Crystal), e mostrar o Pokémon procurado no mapa.
- **Inspiração:** Unbound, Radical Red, Polished Crystal, Quetzal, Seaglass.
- **O que muda no jogo:** o jogador para de consultar guia externo para completar a Pokédex; o DexNav vira ferramenta de caça, não só um item que se ganha no início.
- **Esforço [ESTIMATIVA]:** médio — 3 a 6 semanas (UI de busca + dados de locais/learnsets + textos pt-BR).
- **Riscos:** médio-baixo. É muito texto e dado; o risco é dado errado (local que não existe), mitigável com a cadeia de verificação do projeto.
- **Dependências:** nenhuma de código; depende de dados (locais de encontro) que o item 10 já organiza.

### R5 — Pós-jogo: rematches diários de líderes + instalações de batalha

- **O que é:** depois de virar Campeão, líderes de ginásio com rematches diários e times mais fortes (Unbound, Crystal Clear, Radical Red) e uma ou duas instalações de batalha no estilo Battle Frontier (Unbound tem 4; Seaglass tem Battle Tent e Battle Factory).
- **Inspiração:** Unbound, Crystal Clear, Radical Red, Glazed, Quetzal.
- **O que muda no jogo:** o jogo ganha vida depois dos créditos — hoje o pós-jogo do Generations é o da Frontier vanilla, que o Inclement Emerald nem consegue abrir.
- **Esforço [ESTIMATIVA]:** alto — 6 a 10 semanas (times de rematch + regras de instalação + textos + testes).
- **Riscos:** médio-alto. É o maior trabalho desta lista; toca em scripts de eventos e em balanceamento.
- **Dependências:** R2 ajuda (times por dificuldade); item 6 (balanceamento) é a base. Trabalho de 1.7 em diante, não para a 1.6.5.

### R6 — Ciclo dia/noite com encontros que mudam

- **O que é:** relógio interno (RTC) comandando dia/noite no mapa e encontros diferentes por período, como Unbound (dia 5h–19h59) e Radical Red.
- **Inspiração:** Unbound, Radical Red, Liquid Crystal.
- **O que muda no jogo:** Hoenn ganha uma camada de vida e de caça (Pokémon noturnos/diurnos) sem mudar a história.
- **Esforço [ESTIMATIVA]:** médio — 3 a 5 semanas (paletas por período + tabelas de encontro por período + RTC).
- **Riscos:** médio. O RTC do GBA é sensível (o Liquid Crystal tem relatos de bugs no relógio); precisa de teste no mGBA real, não só na cadeia.
- **Dependências:** nenhuma. Pode entrar na 1.7 ou 1.8.

### R7 — Minigames e conteúdo secundário leve (um por versão)

- **O que é:** um minigame ou evento secundário por versão — pinball (Seaglass), mineração subterrânea (Unbound), Bug-Catching Contest (Gaia), poço de desejos estilo gacha (Seaglass) — com recompensas em itens raros e ovos.
- **Inspiração:** Seaglass, Unbound, Gaia, Prism.
- **O que muda no jogo:** dá motivo para voltar a cidades antigas; é o conteúdo "fofo" que os jogadores lembram e recomendam.
- **Esforço [ESTIMATIVA]:** baixo-médio por minigame — 1 a 3 semanas cada.
- **Riscos:** baixo. Sistemas isolados, sem tocar em batalha ou save.
- **Dependências:** nenhuma. Ideal para encher uma versão menor (patch) sem risco.

### R8 — Missões secundárias com log

- **O que é:** quadro de missões com registro (Mission Log), como as 84 missões do Unbound e as 30 quests do Quetzal, recompensando itens, pedras e encontros.
- **Inspiração:** Unbound, Quetzal.
- **O que muda no jogo:** é o sistema que mais alonga o jogo sem tocar na história principal; dá motivo para explorar Hoenn inteira.
- **Esforço [ESTIMATIVA]:** alto — 6 a 12 semanas (sistema de log + missões escritas em pt-BR + recompensas + testes).
- **Riscos:** médio. Muito texto para traduzir/revisar; o risco é missão com condição impossível (mitigável com a cadeia).
- **Dependências:** R4 (a Pokédex com locais ajuda as missões de caça). Trabalho de 1.8 em diante.

### R9 — Pokémon seguidor com escolha + New Game+ / randomizer embutido

- **O que é:** (a) escolher qual Pokémon da party segue no mapa (Seaglass; a base já tem seguidor); (b) ao zerar, New Game+ e/ou randomizer embutido de selvagens (Radical Red, Quetzal).
- **Inspiração:** Seaglass, Quetzal, Radical Red, Unbound.
- **O que muda no jogo:** (a) charme e personalização; (b) rejogabilidade sem precisar de ferramenta externa.
- **Esforço [ESTIMATIVA]:** baixo (a) — 1 semana; médio (b) — 2 a 4 semanas.
- **Riscos:** baixo. O seguidor já existe na base; o randomizer mexe só nas tabelas de encontro.
- **Dependências:** nenhuma.

### R10 — Shiny Charm / taxa de shiny ajustável + Pokédex com locais

- **O que é:** Shiny Charm ao completar a Pokédex (Seaglass) ou taxa ajustável (Quetzal), junto com a Pokédex mostrando locais e learnsets (R4).
- **Inspiração:** Seaglass, Quetzal, Radical Red.
- **O que muda no jogo:** a caça a shiny vira objetivo de fim de jogo, com recompensa visível.
- **Esforço [ESTIMATIVA]:** baixo — 1 a 2 semanas.
- **Riscos:** baixo.
- **Dependências:** R4 (a Pokédex com locais é o pré-requisito natural).

---

## 9. O que NÃO vale a pena copiar — e por quê

| Ideia | Quem tem | Por que não copiar |
|---|---|---|
| Pokémon de Gen IV–IX (dex de 700–1.025) | Quetzal, Radical Red, Rogue EX, Inclement | Esbarra na regra Gen I–III/386; cada espécie nova é sprite, paleta, learnset, texto e teste — o custo explode e o jogo deixa de ser "Emerald melhorado" |
| Tipo Fada | Quase todos | Regra do projeto; e a tabela de tipos Gen III é parte da identidade do jogo (o plano da Mega 1.8 já prevê "sem tipo Fada") |
| Dynamax / Z-Moves / Terastalização | Unbound, Quetzal, Rogue EX | Mecânica de outra geração, esforço enorme (animações, UI, IA), zero aderência ao escopo Gen III |
| Roguelike / runs procedurais | Emerald Rogue | Muda a identidade do jogo: Hoenn linear vira runs; é outro jogo, não uma atualização do Generations |
| Multiplayer 1–4 jogadores | Quetzal | Inviável no cartucho GBA; só faria sentido no port PC (2.0), e lá é outro projeto |
| Dificuldade Kaizo imposta a todo mundo | Emerald Kaizo | O Edu quer jogo jogável; Kaizo como modo opcional (R2) resolve sem punir quem joga casual |
| Região nova / segunda região | Unbound, Gaia, Glazed, Quetzal | Fora do escopo Hoenn; o custo (mapas, história, textos) é de um jogo novo |
| Fakemon / formas regionais inventadas | Snakewood, Prism, Quetzal | Fora do escopo; as "formas" do projeto são as Mega da 1.8 |
| Mundo aberto total (ginásios em qualquer ordem) | Crystal Clear, Emerald Enhanced | Exige level scaling em tudo (treinadores, selvagens, história) — reescreve a progressão de Hoenn; decisão para muito depois, se um dia |
| Crafting / mineração / profissões | Prism, Unbound, Emerald Enhanced | Sistemas isolados que pedem UI, itens e economia próprios; o retorno por esforço é baixo comparado a R1–R5 |
| Sistema de casas / imóveis | Crystal Clear, Emerald Enhanced | Charme caro: mapas, decoração, save — e não é o que o jogador do Generations pede |
| 113 personagens jogáveis / jogar como Pokémon | Quetzal | Espetáculo sem retorno de gameplay; cada personagem é sprite, paleta e texto |

---

## 10. Esforço e riscos (consolidado)

| Recomendação | Valor | Esforço [ESTIMATIVA] | Risco | Versão sugerida |
|---|---|---|---|---|
| R1 — EV/IV/nature visível + NPC | Alto | Médio (2–4 sem) | Baixo | 1.7 |
| R2 — Modos de dificuldade | Alto | Médio (3–5 sem) | Médio | 1.7 (se o Edu aprovar) |
| R3 — TMs reutilizáveis + HMs sem slot | Alto | Baixo-médio (1–3 sem) | Baixo | 1.7 |
| R4 — DexNav completo + Pokédex com busca | Alto | Médio (3–6 sem) | Médio-baixo | 1.7 |
| R5 — Rematches + instalações de batalha | Alto | Alto (6–10 sem) | Médio-alto | 1.7 em diante |
| R6 — Dia/noite | Médio | Médio (3–5 sem) | Médio | 1.7 ou 1.8 |
| R7 — Minigame por versão | Médio | Baixo-médio (1–3 sem) | Baixo | Qualquer patch |
| R8 — Missões com log | Alto | Alto (6–12 sem) | Médio | 1.8 em diante |
| R9 — Seguidor com escolha + NG+/randomizer | Médio | Baixo-médio (1–4 sem) | Baixo | 1.7 |
| R10 — Shiny Charm + taxa ajustável | Médio | Baixo (1–2 sem) | Baixo | 1.7 |

Riscos gerais que valem para todas as recomendações:

- **Cadeia:** cada sistema novo é um ou mais scripts na cadeia de 86 passos; o projeto já sabe fazer isso, mas cada script novo precisa de âncora, fail-high e teste na cadeia — sem isso, vira o que aconteceu nos passos 40/56/58 da 1.6.5.
- **Texto pt-BR:** todo sistema novo traz textos; o item 10 mostrou que texto novo quebra script antigo quando muda valor guardado. Qualquer recomendação com muito texto (R4, R5, R8) precisa de revisão de TSV junto.
- **Teste no mGBA:** sistemas de RTC (R6) e de UI (R1, R4) só se provam no emulador real, com o Edu testando — a cadeia não vê pixel nem relógio.
- **Escopo:** o maior risco não é técnico, é de escopo — cada "só mais um sistema" empurra a 1.7 para frente. Por isso a seção 11 propõe um pacote fechado para a 1.7, não a lista inteira.

---

## 11. Recomendação — o que fazer com este estudo

1. **Pacote da 1.7 (proposta): R1 + R3 + R4 + R9(a) + R10.** São os cinco de esforço baixo-médio e risco baixo, todos dentro do escopo, e juntos cobrem o que o jogador mais sente falta: entender o próprio time, não gastar TM à toa, caçar com o DexNav, escolher o seguidor e ter motivo para caçar shiny. Nada disso precisa de decisão de escopo do Edu — só de atribuição (Jim/Muzi) e de teste no mGBA.
2. **Decisões do Edu (duas, antes de qualquer trabalho):** (a) modos de dificuldade (R2) — manter a dificuldade fixa ou abrir Normal/Difícil/Desafio?; (b) D8 — HMs reutilizáveis junto com as TMs (R3)? A (b) já estava pendente; a (a) é nova e condiciona o R2 e parte do R5.
3. **Pós-jogo (R5) e missões (R8) vão para o planejamento da 1.8, junto com a Mega.** São os trabalhos grandes; começar um deles antes da 1.7 sair espalha o foco — e o Edu já pediu foco total e rapidez na 1.6.5.
4. **Dia/noite (R6) e minigame (R7):** um minigame por patch é o ritmo barato para manter o jogo vivo entre versões grandes; dia/noite entra quando houver uma versão com folga de teste no mGBA (o RTC precisa do Edu testando de verdade).
5. **Não abrir:** Gen IV+, Fada, Dynamax/Z-Moves/Tera, roguelike, multiplayer no GBA, região nova, fakemon — seção 9. Se o Edu quiser revisitar algum, que seja decisão explícita dele, não deriva deste estudo.
6. **Segunda leva (se o Edu quiser):** os estreantes de 2025/2026 fora da lista de candidatos — Lazarus, Odyssey, SoulGold, Heart & Soul, Elite Redux, Emerald Imperium — merecem uma checagem própria, porque as listas de 2026 os colocam no topo e eles podem ter sistemas que este estudo não viu.

---

## 12. Fontes

### 12.1 Listas e rankings de 2026 (método da seção 3)

- Beyond Kanto, "The best Pokémon ROM hacks in 2026" — https://www.beyondkanto.com/rom-hacks/best-pokemon-rom-hacks/
- Beyond Kanto, "Best GBA Pokémon ROM hacks in 2026" — https://www.beyondkanto.com/rom-hacks/best-gba-pokemon-rom-hacks/
- GamingMag, "Best Pokémon ROM Hacks 2026: Top 18 Fan-Made Games" — https://www.gamingmag.co.uk/best-pokemon-rom-hacks/
- CheatCC, "The 20 Best Pokémon ROM Hacks to Play in 2026" — https://www.cheatcc.com/articles/the-10-greatest-pokemon-rom-hacks/
- RomHackHub, listas de melhores hacks (geral, GBA, Emerald, FireRed, GBC, NDS, Kaizo, Mega, regiões novas) — https://romhackhub.com/lists/best-pokemon-rom-hacks/
- PokeHackZone, "Popular this month" por downloads recentes — https://pokehackzone.com/rom-hacks/gba
- PokemonROMWorld, "Best Pokemon ROM Hacks 2025 (Ranked)" — https://pokemonromworld.com/blog/best-pokemon-rom-hacks-2025
- Rebit, "Pokémon ROM Hacking Awards 2025: Winners" (r/PokemonROMhacks) — https://rebit.cc/blog/pokemon-rom-hacking-awards-2025-winners
- RetroDodo, "Thousands Vote For The Greatest Pokémon ROM Hacks Ever Made" — https://retrododo.com/thousands-vote-for-the-greatest-pokemon-rom-hacks-ever-made/

### 12.2 Fontes por hack (principais; a lista completa por ficha está na seção 5)

- Unbound: https://romhackhub.com/hacks/pokemon-unbound/ · https://pokemonunboundpokedex.com/wiki/features/
- Radical Red: https://romhackhub.com/hacks/pokemon-radical-red/ · https://thegamehaus.com/gaming/pokemon/pokemon-radical-red-download-how-to/2023/12/12/
- Emerald Rogue: https://romhackhub.com/hacks/pokemon-emerald-rogue/ · https://www.pokeharbor.com/2022/08/pokemon-emerald-rogue/
- Run & Bun: https://romhackhub.com/hacks/pokemon-run-and-bun/ · https://www.pokeharbor.com/2023/05/pokemon-run-bun/
- Renegade Platinum: https://romhackhub.com/hacks/pokemon-renegade-platinum/ · https://fredericdlugi.github.io/platinum-renegade-wiki/
- Crystal Clear: https://romhackhub.com/hacks/pokemon-crystal-clear/ · https://gamerant.com/pokemon-crystal-clear-open-world-game-best-rom-hack/
- Quetzal: https://pokemonquetzal.net/ · https://pokemonquetzal.net/features/ · https://www.snokido.com/game/pokemon-quetzal
- Gaia: https://www.pokemongaia.com/ · https://www.pokecommunity.com/threads/elimination-round-2015.359226/page-2
- Polished Crystal: https://romhackhub.com/hacks/pokemon-polished-crystal/ · https://raw.githubusercontent.com/rjd1922/polishedcrystal/master/README.md
- Prism: https://romhackhub.com/hacks/pokemon-prism/ · https://rijon.fandom.com/wiki/Pok%C3%A9mon_Prism
- Glazed: https://romhackhub.com/hacks/pokemon-glazed/ · https://retrogametalk.com/repo/gba-roms/pokemon-glazed/
- Emerald Kaizo: https://en.wikipedia.org/wiki/Pok%C3%A9mon_Emerald_Kaizo · https://pokepatched.com/hacks/pokemon-emerald-kaizo/
- Seaglass: https://romhackhub.com/hacks/pokemon-emerald-seaglass/ · https://www.pokemoncoders.com/best-pokemon-rom-hacks/
- Inclement Emerald: https://romhackhub.com/hacks/pokemon-inclement-emerald/ · https://www.beyondkanto.com/rom-hacks/best-emerald-rom-hacks/
- Sacred Gold / Storm Silver: https://pokemonromworld.com/blog/best-nds-pokemon-rom-hacks · https://romhackhub.com/lists/best-nds-pokemon-rom-hacks/
- Blaze Black / Volt White: https://romhackhub.com/hacks/pokemon-blaze-black/ · https://romhackguides.com/hacks/blaze-black-volt-white/
- Light Platinum: https://romhackhub.com/hacks/pokemon-light-platinum/ · https://poketeca.com.br/en/hack/pokemon-light-platinum/
- Dark Rising: https://romhackhub.com/hacks/pokemon-dark-rising/ · https://www.generationamiga.com/2026/08/08/pokemon-dark-rising-remake-gets-new-maps-mega-evolutions-and-650-pokemon/
- Liquid Crystal: https://romhackhub.com/hacks/pokemon-liquid-crystal/ · https://www.gamedeveloper.com/design/five-year-pok-mon-crystal-remake-project-needs-your-feedback
- Ash Gray: https://romhackhub.com/hacks/pokemon-ash-gray/ · https://www.pokecommunity.com/showthread.php?t=317471

### 12.3 O que NÃO foi confirmado neste estudo

- **Números totais de downloads, membros de Discord/Reddit e visualizações de YouTube** de praticamente todos os hacks: nenhuma fonte pública confiável publica esses totais. Os únicos números citados são parciais (um site, um espelho, uma época) e estão marcados como tal no texto.
- **A ordem exata do ranking dentro do top 20** (seção 4): é uma síntese de listas que divergem entre si; Unbound e Radical Red no topo são consenso, mas vizinhos do meio da tabela podem trocar de posição conforme a fonte pesada.
- **Versões e datas divergentes entre fontes:** Light Platinum Final (data da versão Final); Ultra Violet v1.22 (2018 vs. 2025); Emerald Kaizo ("1.1 / fev 2026" isolada vs. v2.1 de 2020); Crystal Clear (v2.5.11 vs. v2.6.0); Polished Crystal v3.2.3 (12 vs. 17/dez/2025); Seaglass v3.0 (ago vs. set/2024); Emerald Enhanced (linha v11 com sub-versões até v11.025); Quetzal (contagem de starters por versão: 70+, 76, 84).
- **Conteúdo divergente entre fontes:** Prism (terceiro tipo novo: Fairy vs. Abnormal); Dark Rising (trio de starters); Radical Red (Z-Moves/Dynamax/Raids só em fonte secundária); Inclement Emerald (DexNav e Battle Frontier citados por fonte não confiável, contra fontes oficiais); Adventure Red Chapter (Mega Evolução listada por alguns sites, ausente na lista do RomHackHub); Mega Power (base Emerald confirmada apesar de texto do EmulatorHacks dizer FireRed); Emerald Enhanced (Mega Evolução e Ultra Beasts só em fontes secundárias).
- **Estimativas de esforço (seção 8 e 10):** são [ESTIMATIVA] calibradas com o ritmo do projeto (scripts Python + cadeia) e com o tamanho dos sistemas descritos — não são medição do trabalho do Generations, que só a implementação mede.
- **Status de desenvolvimento de hacks parados:** Gaia v4, Dark Rising 2, Prism v0.96, Sacred Gold v2.0/Aurora Crystal e Liquid Crystal (abandonado ou não) não tiveram encerramento ou nova versão confirmados nas fontes consultadas.

### 12.4 O que ficou de fora e merece uma segunda leva

As listas de 2026 colocam no topo hacks que não estavam na lista de candidatos deste estudo e, por isso, não foram pesquisados a fundo aqui: **Pokémon Lazarus** (Emerald, região grega, #2 em GamingMag e CheatCC, Best Graphics no ROM Hacking Awards 2025), **Pokémon Odyssey** (FireRed, Hack of the Year 2025, Best Story e Best Pokédex), **Pokémon SoulGold** (Emerald, Johto com 702 espécies e 118 Megas, #2 Beyond Kanto), **Pokémon Heart & Soul** (Emerald, Johto fiel a HGSS, v2.0 ago/2026) e **Pokémon Elite Redux / Emerald Imperium** (Emerald, dificuldade e Pokédex expandida; Imperium venceu Best Difficulty em 2025). Se o Edu quiser, a segunda leva cobre esses seis com as mesmas fichas da seção 5.

---

*Fim do estudo. Preparado por Jim — 2026-12-09. Revisão: Edu.*
