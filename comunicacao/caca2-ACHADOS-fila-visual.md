# Item 1 — Fila visual do mGBA (Frontier/Match Call) — ACHADOS

**Data:** 2026-12-09. **Método:** auditoria estática, só leitura. Nada executado, aplicado ou compilado; nada subido.
**Base medida:** `scripts/translations_frontier_full.tsv` da cópia de leitura do repo (`work-continuacao/repo`, commit `888c0342`) — 2.151 linhas, 7.714 segmentos PT.
**Limite da janela (medido no pin `ff218fc`, não estimado):** a caixa de diálogo de campo é `sStandardTextBox_WindowTemplates` (`src/menu.c:84-95`): 27 tiles de largura × 4 de altura; o texto começa em x=0, y=1, em `FONT_NORMAL` (`AddTextPrinterParameterized2`, `src/menu.c:169-190`). **Limite por linha visual: 27 × 8 = 216 px.** A moldura é desenhada FORA da janela (`WindowFunc_DrawDialogueFrame`, `src/menu.c:319+`), então os 216 px são área útil de texto.
**Comportamento do impressor (o ponto central desta frente):** `RenderText` (`gflib/text.c:934+`) **não tem quebra automática de linha** — as únicas quebras são os `\n`/`\l`/`\p` explícitos do texto. `CopyGlyphToWindow` (`gflib/text.c:608`) **corta o glifo na borda da janela** (`glyphWidth = min(largura da janela − currentX, largura do glifo)`). Ou seja: um segmento mais largo que 216 px **não quebra nem rola — é cortado na borda direita**, e o jogador vê o fim da linha faltando. Larguras medidas com `gFontNormalLatinGlyphWidths` (`src/fonts.c:148`) + `charmap.txt` (ex.: `'…' = 0xB0`, `'·' = 0xAF`); nenhum caractere desconhecido nas 7.714 medições.
**Onde as falas aparecem:** todas as 63 são textos `.inc` de `msgbox MSGBOX_DEFAULT` ou descrições do Exchange Corner — que também usam a janela 0 (`AddTextPrinterParameterized2(0, FONT_NORMAL, …)`, `src/field_specials.c:3059-3093`) — ou textos Match Call (`ShowPokenavFieldMessage`, `src/field_message_box.c:80-90`, mesma janela 0). Verificado por classe + checagem pontual de call-sites (ex.: `BattleFrontier_BattlePalaceBattleRoom_Text_SpenserComeSeeMeAgain` em `data/maps/BattleFrontier_BattlePalaceBattleRoom/scripts.inc:274`, `msgbox … MSGBOX_DEFAULT`).

## Achados

### F-01 (ALTO) — 63 segmentos acima de 216 px em 58 linhas: o fim da linha é cortado na borda da caixa
O pior é 237 px (21 px cortados ≈ 3–4 caracteres); o menor da lista é 217 px (1 px). As 7 falas `Lounge2_Text_*IsThere` compartilham o mesmo primeiro segmento cortado ("Um daqueles grandes TREINADORES que o SCOTT", 237 px). 3 dos 63 são descrições do Exchange Corner (`KissPosterDesc` 236 px, `RareCandyDesc` 234 px, `KelpsyDesc`/`QualotDesc` 227 px) e 3 são Match Call (`Brendan1` 228 px, `Brendan2` 230 px, `PositiveBattleText13` 217 px). O resto são falas de NPCs dos lobbies/salas da Frontier. **Como reproduzir:** jogar a Frontier e falar com os NPCs listados (ou abrir o Exchange Corner / receber as ligações Match Call); o fim da linha some na borda direita da caixa. **Sugestão de correção:** re-quebrar cada um dos 63 segmentos em 2 linhas (`\n`) com no máximo ~210 px por linha (margem de segurança), ou encurtar a redação; a lista completa com larguras está na § "Lista dos 63". Não é erro de script de tradução — é o texto traduzido mais largo que a janela.

### F-02 (MÉDIO) — 15 segmentos com variável dinâmica que PODEM passar de 216 px no pior caso realista
Limites usados (medidos no pin): nome de treinador/aprendiz até 10 caracteres ≈ 60 px; `{PLAYER}` até 7 caracteres ≈ 42 px; número de sequência (`STR_VAR_2` dos aprendizes) até 4 dígitos ≈ 24 px; nome de instalação da Frontier até "PIRAMIDE DE BATALHA" ≈ 108 px (`PopulateBattleFrontierFacilityName`, `src/match_call.c:1818`; `STRS_FRONTIER = {STR_TRAINER_NAME, STR_FACILITY_NAME, STR_FRONTIER_STREAK}`, `src/match_call.c:61`; streak é número sem zeros à esquerda, `PopulateBattleFrontierStreak`, `:1822-1832`). Os 15 (pior caso entre parênteses):
- `BattleFrontier_BattleTowerMultiPartnerRoom_Text_Apprentice14Intro` (TSV:781, 129 px fixos → 249 px) e `Apprentice9Intro` (TSV:836, 115 → 235 px) — 2 das 7 falas dos aprendizes, já Q16/pendente de decisão (as outras 5 cabem mesmo no pior caso, exceto `Apprentice9Mon1`/`Apprentice15Mon1` abaixo).
- `Apprentice9Mon1` (TSV:837, 165 → 225 px), `Apprentice15Mon1` (TSV:787, 163 → 223 px), `UnusedApprentice1Mon1` (TSV:1091, 163 → 223 px).
- `GuitaristIntro` (TSV:931, 168 → 228 px), `ExpertMIntro` (TSV:916, 163 → 223 px) — intros de parceiros da Torre.
- `MatchCall_Text_Brawly4` (TSV:1715, 141 → 243 px), `MatchCall_DifferentRouteBattleRequestText11` (TSV:1593, 139 → 241 px), `MatchCall_NegativeBattleText13` (TSV:1609, 132 → 234 px), `MatchCall_PersonalizedText23` (TSV:1634, 127 → 229 px), `MatchCall_PersonalizedText60` (TSV:1675, 127 → 229 px) — todos com `{PLAYER}` (nome de 7 letras).
- `BattleFrontier_ScottsHouse_Text_WelcomeToBattleFrontier` (TSV:1517, 130 → 232 px), `…_HaveThisAsMementoOfOurPathsCrossing` (TSV:1509, 124 → 226 px), `BattleFrontier_ReceptionGate_Text_IfItIsntPlayerYouCame` (TSV:1482, 121 → 223 px) — `{PLAYER}`.
**Como reproduzir:** só com nomes longos (jogador de 7 letras, aprendiz/mentor de 10 letras) — por isso só o mGBA fecha. **Sugestão:** encurtar o texto fixo desses 15 (mesma receita do F-01) ou aceitar o risco (nomes máximos são raros).

### F-03 (BAIXO) — 240 segmentos entre 200 e 216 px: cabem, mas sem margem
Qualquer retoque futuro na tradução (ou um nome 1 caractere mais largo numa variável) empurra esses para fora. Lista não reproduzida aqui (são 240); o critério é mecânico — re-medir após qualquer edição no TSV.

### F-04 (BAIXO) — O arquivo da fila (`textos-16/T4_451_FILA_VISUAL_V165.tsv`) não está nas cópias locais
O TSV citado no `DECISOES_PENDENTES.md` (§2) não existe em nenhuma das cópias de leitura do repo (`work/repo`, `work-continuacao/repo`, `prefixo165/repo165` — só `scripts/`, `docs/`, `assets/`, `config/`, `comunicacao/`). A medição foi refeita a partir de `translations_frontier_full.tsv` (a fonte que alimenta o script da Frontier). **Divergência de contagem:** o `DECISOES_PENDENTES.md` fala em **453 linhas** com segmentos de 37–45 caracteres; nesta cópia são **416 linhas**. Causas prováveis: o item 10 mudou 26 linhas do TSV da Frontier depois desta cópia, e/ou o T4_451 foi gerado sobre a árvore mais nova. Os 63/15/240 acima valem para esta cópia; re-medir contra o TSV atual antes de aplicar correções. Não é bug de jogo — é nota de método.

## Verificado e OK
- **62 segmentos dinâmicos ≥ 37 caracteres cabem mesmo no pior caso** (incluindo todos os textos de streak da Frontier/Match Call: `STR_VAR_3` é número — no máximo 4 dígitos ≈ 24 px — então mesmo o maior fixo, 184 px, fecha em 208 px).
- **4 segmentos acima de 45 caracteres nesta cópia não são achado novo:** 3 são intros de aprendizes (`Apprentice14Intro` 48 ch, `Apprentice4Intro` 47 ch, `Apprentice15Intro` 46 ch — já Q16) e 1 é `sText_CallingDots` (46 ch, só `·` com `{PAUSE 4}` — já A13/excluído).
- **As 7 falas `Lounge2_Text_*IsThere` contam como 7 linhas, mas é 1 só segmento** (o mesmo texto, 237 px) — corrigir uma corrige as 7.
- **Nenhum segmento sem espaço (palavra inquebrável) acima do limite foi encontrado fora dos 63** — o corte é sempre no fim da linha, nunca no meio de uma palavra sem quebra possível (o impressor corta glifo a glifo, sem distinguir palavra).

## Não verificado — precisa de execução (mGBA)
- Confirmação visual dos 63: exatamente quais caracteres somem (o corte é em px, não em caracteres — o último glifo pode aparecer parcial).
- Os 15 dinâmicos com nomes máximos (jogador 7 letras; aprendiz/mentor 10 letras; instalação Pirâmide).
- Os 240 no limite (200–216 px): confirmar que nenhum deles encosta na moldura de forma visível.
- Re-medição contra o `T4_451_FILA_VISUAL_V165.tsv` atual da árvore (não estava nas cópias locais).

## Lista dos 63 segmentos > 216 px (ordem decrescente)
1. TSV:1223 [237px, 43ch] BattleFrontier_Lounge2_Text_ArenaTycoonIsThere — Um daqueles grandes TREINADORES que o SCOTT
2. TSV:1227 [237px, 43ch] BattleFrontier_Lounge2_Text_DomeAceIsThere — Um daqueles grandes TREINADORES que o SCOTT
3. TSV:1234 [237px, 43ch] BattleFrontier_Lounge2_Text_FactoryHeadIsThere — Um daqueles grandes TREINADORES que o SCOTT
4. TSV:1242 [237px, 43ch] BattleFrontier_Lounge2_Text_PalaceMavenIsThere — Um daqueles grandes TREINADORES que o SCOTT
5. TSV:1245 [237px, 43ch] BattleFrontier_Lounge2_Text_PikeQueenIsThere — Um daqueles grandes TREINADORES que o SCOTT
6. TSV:1248 [237px, 43ch] BattleFrontier_Lounge2_Text_PyramidKingIsThere — Um daqueles grandes TREINADORES que o SCOTT
7. TSV:1251 [237px, 43ch] BattleFrontier_Lounge2_Text_SalonMaidenIsThere — Um daqueles grandes TREINADORES que o SCOTT
8. TSV:294 [236px, 43ch] BattleFrontier_BattlePalaceBattleRoom_Text_SpenserComeSeeMeAgain — Meus companheiros e eu estaremos esperando!
9. TSV:1171 [236px, 44ch] BattleFrontier_ExchangeServiceCorner_Text_KissPosterDesc — Um poster grande com uma imagem de SMOOCHUM.
10. TSV:275 [234px, 43ch] BattleFrontier_BattlePalaceBattleRoom_Text_AnnounceArrivalOfSpenser — Com grande celebracao, anunciamos a chegada
11. TSV:308 [234px, 43ch] BattleFrontier_BattlePalaceLobby_Text_ExplainRulesBasics — de formas diferentes conforme sua natureza.
12. TSV:1077 [234px, 44ch] BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmingTriathleteMReject — Conto que voce me deixe entrar na sua equipe
13. TSV:1186 [234px, 44ch] BattleFrontier_ExchangeServiceCorner_Text_RareCandyDesc — instantaneamente o nivel de um Pokemon em 1.
14. TSV:1413 [233px, 43ch] BattleFrontier_OutsideWest_Text_EvviPostBattle — estao ficando mais espertos a cada segundo!
15. TSV:685 [232px, 44ch] BattleFrontier_BattleTowerLobby_Text_DirectYouToBattleRoom — Vou te levar para sua SALA DE BATALHA agora.
16. TSV:1294 [232px, 43ch] BattleFrontier_Lounge3_Text_YouDontHaveEnoughPoints — Voce nao tem Pontos de Batalha suficientes!
17. TSV:46 [231px, 43ch] BattleFrontier_BattleArenaLobby_Text_ExplainSkillRules — com que os golpes dos POKEMON foram usados.
18. TSV:815 [230px, 43ch] BattleFrontier_BattleTowerMultiPartnerRoom_Text_Apprentice5Accept — Espero que voce nao estrague tudo para mim!
19. TSV:1723 [230px, 44ch] MatchCall_Text_Brendan2 — Quer dizer, ainda mais quando o grande porto
20. TSV:1427 [229px, 42ch] BattleFrontier_OutsideWest_Text_Evern — DEFESAS ESPECIAIS sao minha especialidade.
21. TSV:793 [228px, 43ch] BattleFrontier_BattleTowerMultiPartnerRoom_Text_Apprentice16Mon2Ask — Se possivel, gostaria que voce me aceitasse
22. TSV:1716 [228px, 42ch] MatchCall_Text_Brendan1 — O SR. BRINEY se aposentou como MARINHEIRO,
23. TSV:379 [227px, 42ch] BattleFrontier_BattlePikeRoomNormal_Text_CareForBattleWillRestoreMons — Vou restaurar seus POKEMON se voce vencer.
24. TSV:1168 [227px, 42ch] BattleFrontier_ExchangeServiceCorner_Text_KelpsyDesc — Pontos de Esforco em Ataque de um POKEMON.
25. TSV:1184 [227px, 42ch] BattleFrontier_ExchangeServiceCorner_Text_QualotDesc — Pontos de Esforco em Defesa de um POKEMON.
26. TSV:810 [226px, 44ch] BattleFrontier_BattleTowerMultiPartnerRoom_Text_Apprentice4Accept — Hum... Se esta mesmo tudo bem, vou registrar
27. TSV:1243 [226px, 42ch] BattleFrontier_Lounge2_Text_PalaceMavenSilverMons — um POKEMON PREGUICOSO do tipo NORMAL, e um
28. TSV:1244 [226px, 42ch] BattleFrontier_Lounge2_Text_PikeQueenGoldMons — Um POKEMON COBRA DE PRESAS do tipo VENENO,
29. TSV:1246 [226px, 42ch] BattleFrontier_Lounge2_Text_PikeQueenSilverMons — Um POKEMON COBRA DE PRESAS do tipo VENENO,
30. TSV:33 [225px, 41ch] BattleFrontier_BattleArenaBattleRoom_Text_YouLookWeakTakeThingsEasy — Tem certeza de que consegue me enfrentar?
31. TSV:42 [225px, 42ch] BattleFrontier_BattleArenaLobby_Text_ExplainBattleRules — especiais, diferentes das batalhas comuns.
32. TSV:311 [225px, 42ch] BattleFrontier_BattlePalaceLobby_Text_ExplainRulesUnderpowered — nao conseguira mostrar todo seu potencial.
33. TSV:1224 [225px, 41ch] BattleFrontier_Lounge2_Text_ArenaTycoonSilverMons — Um POKEMON CHIFRE UNICO INSETO e LUTADOR,
34. TSV:13 [224px, 42ch] BattleFrontier_BattleArenaBattleRoom_Text_NowFaceTycoon — Sua habilidade e realmente impressionante!
35. TSV:201 [224px, 41ch] BattleFrontier_BattleFactoryLobby_Text_ExplainSinglesChallenge — voce devera disputar uma BATALHA SIMPLES.
36. TSV:363 [224px, 42ch] BattleFrontier_BattlePikeLobby_Text_SnatchedVictoryFromQueen — Voce arrancou a vitoria da RAINHA DO PIQUE
37. TSV:1243 [224px, 42ch] BattleFrontier_Lounge2_Text_PalaceMavenSilverMons — oponente, dizem que ele usa estes POKEMON:
38. TSV:46 [223px, 43ch] BattleFrontier_BattleArenaLobby_Text_ExplainSkillRules — acertar um golpe, a nota de Tecnica nao vai
39. TSV:55 [223px, 41ch] BattleFrontier_BattleArenaLobby_Text_PleaseAcceptBattlePoints — Meu querido desafiante, em reconhecimento
40. TSV:1088 [223px, 43ch] BattleFrontier_BattleTowerMultiPartnerRoom_Text_TuberMReject — E muito ruim voce nao querer formar equipe.
41. TSV:1369 [223px, 42ch] BattleFrontier_Lounge8_Text_YouWillTradeWontYou — Na TORRE DE BATALHA, uma garota mais velha
42. TSV:104 [222px, 42ch] BattleFrontier_BattleDomeBattleRoom_Text_TuckerSilverIntro — Sou a estrela numero 1 do DOMO DE BATALHA!
43. TSV:239 [222px, 43ch] BattleFrontier_BattleFactoryPreBattleRoom_Text_ReadyFor7thOpponent — Finalmente, a setima partida sera a seguir!
44. TSV:307 [222px, 42ch] BattleFrontier_BattlePalaceLobby_Text_ExplainDoubleBattleChallenge — sua natureza e batalhar por conta propria.
45. TSV:313 [222px, 42ch] BattleFrontier_BattlePalaceLobby_Text_ExplainSingleBattleChallenge — sua natureza e batalhar por conta propria.
46. TSV:134 [221px, 42ch] BattleFrontier_BattleDomeLobby_Text_PrevTourneyResultsSinglesLvOpen — Torneio de BATALHA SIMPLES do Nivel Livre.
47. TSV:200 [221px, 40ch] BattleFrontier_BattleFactoryLobby_Text_ExplainOpenLvRules — e os POKEMON dos TREINADORES adversarios
48. TSV:311 [221px, 40ch] BattleFrontier_BattlePalaceLobby_Text_ExplainRulesUnderpowered — Quando nao recebe comandos do TREINADOR,
49. TSV:810 [221px, 43ch] BattleFrontier_BattleTowerMultiPartnerRoom_Text_Apprentice4Accept — Nao acredito que vai me deixar ir com voce!
50. TSV:1235 [221px, 43ch] BattleFrontier_Lounge2_Text_FactoryHeadSilverMons — Deixe-me pensar... Quando ele vai batalhar,
51. TSV:340 [220px, 41ch] BattleFrontier_BattlePalaceLobby_Text_WhatNatureFavorsChippingAway — Eu ficaria surpreso se fosse uma natureza
52. TSV:1062 [220px, 41ch] BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerFReject — Se nos encontrarmos de novo, voce me deve
53. TSV:93 [219px, 41ch] BattleFrontier_BattleDomeBattleRoom_Text_RefereeDecisionPleaseWait — de Batalha exigem uma decisao do ARBITRO.
54. TSV:106 [219px, 40ch] BattleFrontier_BattleDomeBattleRoom_Text_WillDoExpectedAdvanceToFinals — Sera que este TREINADOR vai corresponder
55. TSV:117 [218px, 42ch] BattleFrontier_BattleDomeLobby_Text_DidntSaveBeforeQuitting — Por isso, seu desafio foi desclassificado.
56. TSV:186 [218px, 42ch] BattleFrontier_BattleFactoryBattleRoom_Text_NolandImFactoryHead — se resume a ler livros ou estudar sentado.
57. TSV:314 [218px, 42ch] BattleFrontier_BattlePalaceLobby_Text_FailedToSaveBeforeEndingChallenge — Por isso, seu desafio foi desclassificado.
58. TSV:350 [218px, 42ch] BattleFrontier_BattlePikeLobby_Text_FailedToSaveBeforeQuitting — Por isso, seu desafio foi desclassificado.
59. TSV:1212 [218px, 40ch] BattleFrontier_Lounge1_Text_NoTimeForMyAdvice — Voce deve sempre ter vontade de aprender
60. TSV:104 [217px, 40ch] BattleFrontier_BattleDomeBattleRoom_Text_TuckerSilverIntro — Todos estao ansiosos pela nossa batalha!
61. TSV:651 [217px, 42ch] BattleFrontier_BattleTowerBattleRoom_Text_AnabelYouCameBack — Voce ganhou varias partidas para me ver...
62. TSV:1267 [217px, 40ch] BattleFrontier_Lounge3_Text_ChallengeBattleTowerMulti — desafiar as Salas de BATALHA MULTIPLA da
63. TSV:1687 [217px, 42ch] MatchCall_PositiveBattleText13 — Afinal, acabei de vencer mais uma batalha.
