#!/usr/bin/env python3
"""
Aplica o Item 10 (1.6.5): revisoes de texto pt-BR + traducao Frontier/Match Call.

Origem (re-derivado dos TSVs em 2026-12-09, ver AUDITORIA-165-NA-18.md §3):
  TSV intermediario da cadeia: v16-mega/build-test/ws/scripts/translations_ptbr_full.tsv
    (SHA-256 156d698a64037f5170455716d779fbb98cb16518889b40cd520e4de151082cb4)
  TSV do commit 222e28f (= main): /tmp/tsv-222e28f-ptbr.tsv
    (SHA-256 324c088cec5d0a6523fb285069dbfef6c0d93fa8554294b945cd772e398f87d9)
  240 linhas divergem entre os dois TSVs; excluidas as 12 categorias da
  Pokedex (src/data/pokemon/pokedex_entries.h), ja EXCLUDED na v1.4 pelo
  limite de 12 caracteres ("MARINHO", "COBRA", ...). Restam 228 linhas
  (file, key, old, new) embutidas abaixo como SUBSTITUTIONS.

  Grupo A (199 linhas): o TSV intermediario ainda tem o texto em ingles e
  o 222e28f traz a traducao pt-BR. Na cadeia-final, 191 ja estao na versao
  nova, 3 ainda estao em ingles e 5 estao numa terceira versao pt-BR (nem
  a intermediaria nem a do 222e28f — traducao anterior, mais longa).
  Grupo B (29 linhas, sem as categorias): revisao pt-BR antigo -> novo.

O QUE ESTE SCRIPT FAZ:
- Para cada linha, localiza o rotulo no arquivo-fonte (.inc/.s: bloco de
  `.string`; .h: `const u8 KEY[] = _("...")`) e compara o texto atual
  com old/new IGNORANDO quebra de linha: a comparacao normaliza os
  escapes (\n, \p, \l, $) e os espacos, porque o TSV registra o texto
  com a quebra do ingles e a arvore re-quebra o pt-BR ao aplicar (ex.:
  "Oh, {PLAYER}?" no TSV vira "Oh,\n{PLAYER}?" na arvore). Sem a
  normalizacao, 168/228 linhas pareceriam divergentes sem ser.
- Se o atual == new: [SKIP] (ja aplicado).
- Se o atual == old: substitui o bloco inteiro pelo new, re-quebrado em
  linhas `.string` de no maximo 32 caracteres em fronteira de palavra
  (estilo dominante da arvore: p95 = 32 chars), preservando os escapes
  estruturais (\n, \p, \l) e o `$` final. [APPLIED]
- Se o atual nao e nem old nem new (terceira versao, 5 linhas do grupo A):
  substitui do mesmo jeito, mas registra como [TERCEIRA-VERSAO] com o
  texto atual impresso, para auditoria. O alvo e a versao do 222e28f
  (main), que e a revisao mais recente; deixar a terceira versao seria
  deixar o item 10 incompleto.
- Fail-high: rotulo ausente/duplicado, arquivo ausente, ou texto atual
  que nao casa com old/new/nem-terceira-versao em .h -> erro, exit 1,
  sem escrever nada naquele arquivo (a escrita so acontece depois que
  TODAS as linhas de um arquivo foram validadas).

O QUE ESTE SCRIPT NAO FAZ:
- Nao toca nas 12 categorias da Pokedex (excluidas; limite de 12 chars).
- Nao toca em nenhum outro arquivo nem em codigo C.
- Nao inventa texto: todo `new` vem do TSV do 222e28f, byte a byte
  (so a quebra em linhas `.string` e re-derivada, e nao muda o texto:
  o motor concatena as `.string` e so os escapes contam).

Uso:
  python3 apply_edu_textos_item10_165.py --repo /caminho/da/arvore --dry-run
  python3 apply_edu_textos_item10_165.py --repo /caminho/da/arvore
  python3 apply_edu_textos_item10_165.py --repo /caminho/da/arvore --check
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MAX_LINE = 32

# (arquivo, chave, old, new) — old/new sao os literais do TSV (com \n, \p,
# \l e `$` final quando houver; as categorias da Pokedex NAO estao aqui).
SUBSTITUTIONS = [
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_RefereesDecidedWinnerTucker', 'Os ARBITROS chegaram a uma decisao!\\pO vencedor e...\\nInacreditavel!\\lO vencedor e nosso proprio AS DO DOMO!\\lE TUCKER!\\pParabens! E muito obrigado!\\nUma salva de palmas para TUCKER, o AS DO DOMO!$', 'Os ARBITROS chegaram\\na uma decisao!\\pO vencedor e...\\nInacreditavel!\\lVenceu nosso AS DO DOMO!\\lTUCKER!\\pParabens! Obrigado!\\nAplaudam TUCKER!$'),
    ('data/maps/BattleFrontier_BattleDomeLobby/scripts.inc', 'BattleFrontier_BattleDomeLobby_Text_ExplainTourneyTree', 'O quadro do torneio, que chamamos\\nde “Arvore”, pode ser consultado\\lna Sala de Espera com qualquer guia.\\pA Arvore do Torneio apresenta varios tipos de informacoes.\\pEntre elas estao os resultados do\\ntorneio anterior, os POKEMON que os\\lTREINADORES possuem e seus estilos\\lde batalha.$', 'O quadro do torneio, chamado\\nde Arvore, fica na Sala de Espera.\\lConsulte qualquer guia por la.\\pA Arvore mostra\\ndados do torneio.\\pInclui resultados do\\ntorneio anterior, POKEMON dos\\lTREINADORES e seus estilos\\lde batalha.$'),
    ('data/maps/BattleFrontier_BattleDomeLobby/scripts.inc', 'BattleFrontier_BattleDomeLobby_Text_NotEnoughValidMonsLv50', 'Com licenca!\\pVoce nao tem tres POKEMON elegiveis.\\pPara entrar, precisa de tres POKEMON\\ndiferentes de Nivel 50 ou inferior.\\pEles tambem devem segurar itens\\nde tipos diferentes.\\pOVOS{STR_VAR_1} nao sao permitidos.\\pVolte para falar comigo quando estiver pronto.$', 'Com licenca!\\pFaltam tres POKEMON validos.\\pTraga tres POKEMON\\ndiferentes, de Nivel 50 ou menos.\\pEles devem segurar itens\\nde tipos diferentes.\\pOVOS{STR_VAR_1} nao sao aceitos.\\pVolte quando estiver pronto.$'),
    ('data/maps/BattleFrontier_BattleDomeLobby/scripts.inc', 'BattleFrontier_BattleDomeLobby_Text_NotEnoughValidMonsLvOpen', 'Com licenca!\\pVoce nao tem tres POKEMON elegiveis.\\pAlem disso, os POKEMON devem segurar\\nitens de tipos diferentes.\\pOVOS{STR_VAR_1} nao sao permitidos.\\pVolte para falar comigo quando estiver pronto.$', 'Com licenca!\\pFaltam tres POKEMON validos.\\pOs POKEMON devem segurar\\nitens de tipos diferentes.\\pOVOS{STR_VAR_1} nao sao aceitos.\\pVolte quando estiver pronto.$'),
    ('data/maps/BattleFrontier_BattleFactoryLobby/scripts.inc', 'BattleFrontier_BattleFactoryLobby_Text_AwardBattlePointsForStreak', 'Em reconhecimento a sua sequencia\\nde sete vitorias, concedemos Pontos de Batalha.$', 'Por sete vitorias seguidas,\\nreceba Pontos de Batalha.$'),
    ('data/maps/BattleFrontier_BattlePikeLobby/scripts.inc', 'BattleFrontier_BattlePikeLobby_Text_OneRoomAwayFromGoal', 'Aaaah! Perdi minha chance!\\nFaltava apenas uma sala para chegar ao fim!\\pNeste lugar, e melhor tomar cuidado\\ncom envenenamento, congelamento e outros efeitos.$', 'Aaaah! Perdi minha chance!\\nFaltava uma sala para vencer!\\pCuidado com veneno,\\ncongelamento e outros efeitos.$'),
    ('data/maps/BattleFrontier_BattlePyramidFloor/scripts.inc', 'BattleFacility_TrainerBattle_PlaceholderText', 'This is a sample message.$', 'Esta e uma mensagem de exemplo.$'),
    ('data/maps/BattleFrontier_BattleTowerBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerBattleRoom_Text_ReadyForOpponent', 'Voce vai enfrentar o oponente no. {STR_VAR_1}.\\nEsta pronto?$', 'Oponente {STR_VAR_1} a seguir.\\nEsta pronto?$'),
    ('data/maps/BattleFrontier_BattleTowerBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerBattleRoom_Text_RecordCouldntBeSaved', 'There was an error of some sort.\\nYour record could not be saved.$', 'Ocorreu algum tipo de erro.\\nSeu registro nao pode ser salvo.$'),
    ('data/maps/BattleFrontier_BattleTowerBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerBattleRoom_Text_SavingPleaseWait', 'Saving your battle data.\\nPlease wait.$', 'Salvando seus dados de batalha.\\nAguarde.$'),
    ('data/maps/BattleFrontier_BattleTowerLobby/scripts.inc', 'BattleFrontier_BattleTowerLobby_Text_FriendChoseDifferentLvlMode', 'Your friend has chosen a different\\nbattle level.$', 'Seu amigo escolheu um nivel\\nde batalha diferente.$'),
    ('data/maps/BattleFrontier_BattleTowerLobby/scripts.inc', 'BattleFrontier_BattleTowerLobby_Text_NotEnoughValidMonsLv50', 'Com licenca!\\pVoce nao tem {STR_VAR_2} POKEMON validos.\\pVoce precisa de {STR_VAR_2} POKEMON diferentes\\nde Nivel 50 ou menos para entrar.\\pEles tambem precisam segurar tipos\\ndiferentes de items.\\pOVOS{STR_VAR_1} nao valem.\\pVolte quando estiver pronto.$', 'Com licenca!\\pFaltam {STR_VAR_2} POKEMON validos.\\pTraga {STR_VAR_2} POKEMON\\ndiferentes, de Nivel 50 ou menos.\\pEles devem segurar itens\\nde tipos diferentes.\\pOVOS{STR_VAR_1} nao valem.\\pVolte quando estiver pronto.$'),
    ('data/maps/BattleFrontier_BattleTowerLobby/scripts.inc', 'BattleFrontier_BattleTowerLobby_Text_NotEnoughValidMonsLvOpen', 'Com licenca!\\pVoce nao tem {STR_VAR_2} POKEMON validos.\\pVoce precisa de {STR_VAR_2} POKEMON diferentes\\npara entrar.\\pEles tambem precisam segurar tipos\\ndiferentes de items.\\pOVOS{STR_VAR_1} nao valem.\\pVolte quando estiver pronto.$', 'Com licenca!\\pFaltam {STR_VAR_2} POKEMON validos.\\pTraga {STR_VAR_2} POKEMON\\ndiferentes para entrar.\\pEles devem segurar itens\\nde tipos diferentes.\\pOVOS{STR_VAR_1} nao valem.\\pVolte quando estiver pronto.$'),
    ('data/maps/BattleFrontier_BattleTowerLobby/scripts.inc', 'BattleFrontier_BattleTowerLobby_Text_SaveGameBeforeShowingIn', 'I will save the game before\\nshowing you in. Please wait.$', 'Vou salvar o jogo antes\\nde leva-lo la. Aguarde.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiBattleRoom_Text_ReadyFor2ndOpponentSet', 'The 2nd set of opponents is next.\\nAre you ready?$', 'A 2a dupla de oponentes e a proxima.\\nEsta pronto?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiBattleRoom_Text_ReadyFor3rdOpponentSet', 'The 3rd set of opponents is next.\\nAre you ready?$', 'A 3a dupla de oponentes e a proxima.\\nEsta pronto?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiBattleRoom_Text_ReadyFor4thOpponentSet', 'The 4th set of opponents is next.\\nAre you ready?$', 'A 4a dupla de oponentes e a proxima.\\nEsta pronto?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiBattleRoom_Text_ReadyFor5thOpponentSet', 'The 5th set of opponents is next.\\nAre you ready?$', 'A 5a dupla de oponentes e a proxima.\\nEsta pronto?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiBattleRoom_Text_ReadyFor6thOpponentSet', 'The 6th set of opponents is next.\\nAre you ready?$', 'A 6a dupla de oponentes e a proxima.\\nEsta pronto?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiBattleRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiBattleRoom_Text_ReadyFor7thOpponentSet', 'The 7th set of opponents is next.\\nAre you ready?$', 'A 7a dupla de oponentes e a proxima.\\nEsta pronto?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_AromaLadyAccept', "I'm honored by your acceptance.\\nI will go register right this instant.$", 'Sinto-me honrada por aceitar.\\nVou registrar agora mesmo.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_AromaLadyIntro', "Pleased to meet you. I'm {STR_VAR_1}.\\nI consider myself an AROMA LADY.$", 'Prazer em conhecer. Sou {STR_VAR_1}.\\nConsidero-me uma DAMA DO AROMA.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_AromaLadyMon1', 'I travel with one {STR_VAR_2}\\nthat uses {STR_VAR_1} and$', 'Viajo com um {STR_VAR_2}\\nque usa {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_AromaLadyMon2Ask', 'one {STR_VAR_2} that uses\\n{STR_VAR_1}.\\pI hope they strike your fancy.\\nWould you care to be my partner?$', 'um {STR_VAR_2} que usa\\n{STR_VAR_1}.\\pEspero que chamem sua atencao.\\nGostaria de ser meu parceiro?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_AromaLadyReject', 'It would be wonderful if we could form\\na tag team the next time we meet.$', 'Seria maravilhoso formarmos\\numa dupla na proxima vez.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BattleGirlAccept', "Why, thanks!\\pI'll get the registration done\\nright now!$", 'Muito obrigado!\\pVou fazer o registro\\nagora mesmo!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BattleGirlIntro', "I'm BATTLE GIRL {STR_VAR_1}!$", 'Sou a LUTADORA {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BattleGirlMon1', "I've been toughening up one\\n{STR_VAR_1}-using {STR_VAR_2} and$", 'Venho fortalecendo um\\n{STR_VAR_2} que usa {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BattleGirlMon2Ask', 'one {STR_VAR_1}-using {STR_VAR_2}!\\pDo you like that combo?\\nHow about you and me join up?$', 'um {STR_VAR_2} que usa {STR_VAR_1}!\\pCurtiu essa combinacao?\\nQue tal nos juntarmos?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BeautyAccept', "Wonderful!\\nI'll get the registration done now!$", 'Maravilhoso!\\nVou fazer o registro agora!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BeautyIntro', "Hello!\\nI'm {STR_VAR_1}, and I'm a BEAUTY!$", 'Ola!\\nSou {STR_VAR_1}, e sou uma BELEZA!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BeautyMon1', "Do you know what I've been raising?\\nOne {STR_VAR_2} with {STR_VAR_1} and$", 'Sabe o que venho criando?\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BeautyMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pWhat do you think?\\nWant to make a tag team together?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pO que acha?\\nQuer formar uma dupla comigo?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BeautyReject', "How disappointing!\\pWe two together--we would've been\\nthe best!$", 'Que decepcao!\\pNos dois juntos -- seriamos\\nos melhores!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BirdKeeperAccept', "Great, thanks!\\nI'll look after the registration!$", 'Otimo, valeu!\\nCuido do registro!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BirdKeeperIntro', "I'm BIRD KEEPER {STR_VAR_1}!$", 'Sou o TREINADOR DE AVES {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BirdKeeperMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}.\\pDon't you think we'd make a decent\\ntag team?$", 'um {STR_VAR_2} com {STR_VAR_1}.\\pNao acha que fariamos uma boa\\ndupla?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BlackBeltAccept', 'Hiyah!\\nI will go register forthwith!$', 'Hiyah!\\nVou registrar imediatamente!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BlackBeltIntro', 'Hiyah!\\nI am BLACK BELT {STR_VAR_1}.$', 'Hiyah!\\nSou o FAIXA PRETA {STR_VAR_1}.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BlackBeltMon1', 'As my companions, I have\\none {STR_VAR_2} using {STR_VAR_1}$', 'Como companheiros, tenho\\num {STR_VAR_2} usando {STR_VAR_1}$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BlackBeltMon2Ask', 'and one {STR_VAR_2} using\\n{STR_VAR_1}.\\pPlease, grant me my wish!\\nAllow me to be your tag partner!$', 'e um {STR_VAR_2} usando\\n{STR_VAR_1}.\\pPor favor, atenda ao meu pedido!\\nPermita-me ser seu parceiro de dupla!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BugManiacAccept', "Okay!\\nUnderstood!\\pI won't be long with the registration!$", 'Beleza!\\nEntendido!\\pNao vou demorar com o registro!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BugManiacIntro', "Hello.\\nI'm {STR_VAR_1}, and I'm a BUG MANIAC!$", 'Ola.\\nSou {STR_VAR_1}, adoro INSETOS!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_BugManiacMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}--\\nthey are what I found.\\pCould I interest you in forming\\na tag team?$', 'um {STR_VAR_2} com {STR_VAR_1} --\\nfoi o que encontrei.\\pQue tal formarmos\\numa dupla?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CollectorAccept', "Oh, yeah!\\pWell, let's not waste any time.\\nI'll go register the two of us.$", 'Isso ai!\\pBem, nao vamos perder tempo.\\nVou registrar nos dois.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CollectorIntro', "Hi, I'm {STR_VAR_1}.\\nI'm a COLLECTOR.$", 'Oi, sou {STR_VAR_1}.\\nSou um COLECIONADOR.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CollectorMon1', 'The jewels in my collection are\\nmy {STR_VAR_2} with {STR_VAR_1} and$', 'As joias da minha colecao sao\\nmeu {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CollectorMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pSwell, huh?\\nWe should be in a team together.$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pSensacional, ne?\\nDevemos formar uma dupla juntos.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerFAccept', "Sounds A-OK!\\nI'd better do the registration.$", 'Tudo certo!\\nMelhor eu fazer o registro.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerFIntro', "I'm COOLTRAINER {STR_VAR_1}!$", 'Sou a TREINADORA {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerFMon1', "The team I've been raising has one\\n{STR_VAR_2} with {STR_VAR_1} and$", 'A equipe que venho treinando tem um\\n{STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerFMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}.\\pDoes that sound okay?\\nHow about we become tag partners?$', 'um {STR_VAR_2} com {STR_VAR_1}.\\pParece bom?\\nQue tal sermos parceiros de dupla?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerMAccept', "Cool!\\nI'll go do the registration in a flash!$", 'Maneiro!\\nVou fazer o registro num instante!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerMIntro', "I'm COOLTRAINER {STR_VAR_1}!$", 'Sou o TREINADOR {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerMMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}.\\nCool, huh?\\pDon't you think it'd be pretty cool\\nif we made a tag team?$", 'um {STR_VAR_2} com {STR_VAR_1}.\\nManeiro, ne?\\pNao acha que seria bem legal\\nse formassemos uma dupla?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CoolTrainerMReject', "I thought that we'd make just\\nthe greatest team ever.$", 'Achei que fariamos\\na maior equipe de todos os tempos.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteFAccept', "Gee, thanks!\\nI'll go register at the counter.$", 'Puxa, valeu!\\nVou registrar no balcao.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteFIntro', "I'm TRIATHLETE {STR_VAR_1}!$", 'Sou a TRIATLETA {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteFMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}!\\nThat's my pair!\\pPlease?\\nWill you form a tag team with me?$", 'um {STR_VAR_2} com {STR_VAR_1}!\\nEssa e a minha dupla!\\pPor favor?\\nQuer formar uma dupla comigo?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteFReject', "We two together, we would've been\\ntough for certain!$", 'Nos dois juntos, seriamos\\nduros na queda com certeza!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteMAccept', "Thank you!\\pI'll go register us, and that's\\nright now!$", 'Obrigado!\\pVou registrar a gente\\nagora mesmo!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteMIntro', "I'm TRIATHLETE {STR_VAR_1}!$", 'Sou o TRIATLETA {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteMMon1', "I've been running with one {STR_VAR_2}\\nthat knows how to use {STR_VAR_1}$", 'Venho correndo com um {STR_VAR_2}\\nque sabe usar {STR_VAR_1}$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteMMon2Ask', "and one {STR_VAR_2} with {STR_VAR_1}!\\pWe could be in a tag team.\\nWouldn't that be great?$", 'e um {STR_VAR_2} com {STR_VAR_1}!\\pPoderiamos formar uma dupla.\\nNao seria demais?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_CyclingTriathleteMReject', "Aww, that's too bad. We would've been\\nthe toughest tag team around!$", 'Ah, que pena. Seriamos\\na dupla mais resistente por aqui!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_DragonTamerAccept', "Okay, I'll give it my best!\\nI'll go register now, all right?$", 'Beleza, vou dar o meu melhor!\\nVou registrar agora, tudo bem?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_DragonTamerIntro', "I'm DRAGON TAMER {STR_VAR_1}!$", 'Sou o DOMADOR DE DRAGOES {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_DragonTamerMon1', "The team I've been toughening up is\\none {STR_VAR_2} with {STR_VAR_1} and$", 'A equipe que venho endurecendo e\\num {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_DragonTamerMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pHow about it?\\nWant to be my partner?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pE ai?\\nQuer ser meu parceiro?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_DragonTamerReject', "You're not going to find many tougher\\npartners than me!$", 'Voce nao vai achar muitos parceiros\\nmais resistentes que eu!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_ExpertFAccept', "Good, good.\\nI'll see to the registration right away.$", 'Muito bem, muito bem.\\nVou cuidar do registro ja.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_ExpertFIntro', "Hello, hello.\\nI'm {STR_VAR_1}, and I'm an EXPERT.$", 'Ola, ola.\\nSou {STR_VAR_1}, e sou uma ESPECIALISTA.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_ExpertFMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}--\\nthey're what I have.\\pWouldn't you like to team up with me?$", 'um {STR_VAR_2} com {STR_VAR_1} --\\ne o que eu tenho.\\pNao gostaria de formar dupla comigo?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_ExpertFReject', 'Perhaps we can form a team the next\\ntime we meet.$', 'Talvez possamos formar uma equipe\\nna proxima vez que nos encontrarmos.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_ExpertMAccept', 'Hm!\\nI shall register us right away!\\lLet us both do our best!$', 'Hm!\\nVou nos registrar agora mesmo!\\lVamos dar o nosso melhor!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_ExpertMIntro', 'Hm!\\nI am {STR_VAR_1}, and an EXPERT am I!$', 'Hm!\\nSou {STR_VAR_1}, e um ESPECIALISTA eu sou!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_ExpertMMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pWhat say you to a tag team with me?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pO que diz de formar uma dupla comigo?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GentlemanAccept', 'Ah, I thank you for your trust.\\nI shall be done with the registration.$', 'Ah, agradeco pela sua confianca.\\nVou concluir o registro.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GentlemanIntro', 'Pleased to meet you.\\nI am {STR_VAR_1}, a GENTLEMAN.$', 'E um prazer conhece-lo.\\nSou {STR_VAR_1}, um CAVALHEIRO.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GentlemanMon1', 'I am accompanied by my trusted\\n{STR_VAR_1}-using {STR_VAR_2} and$', 'Estou acompanhado do meu fiel\\n{STR_VAR_2} que usa {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GentlemanMon2Ask', 'one {STR_VAR_1}-using {STR_VAR_2}.\\pMay I ask you to join me in a tag-team\\npartnership arrangement?$', 'um {STR_VAR_2} que usa {STR_VAR_1}.\\pPosso convida-lo para uma parceria\\nem dupla?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GuitaristAccept', "Yay-hey! Right on!\\nI'll do that registration stuff now!$", 'Isso ai! Mandou bem!\\nVou cuidar desse registro agora!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GuitaristIntro', 'Yay-hey!\\nCall me GUITARIST {STR_VAR_1}!$', 'Isso ai!\\nPode me chamar de GUITARRISTA {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GuitaristMon1', 'Check out my entourage!\\nOne {STR_VAR_2} with {STR_VAR_1} and$', 'Olha so minha turma!\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_GuitaristMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}!\\pYay-hey! Pretty wild, huh?\\nWe'll have to do a duet in a tag team!$", 'um {STR_VAR_2} com {STR_VAR_1}!\\pDemais, ne? Bem radical!\\nVamos fazer um dueto em dupla!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_HexManiacMon1', 'I bear with me one {STR_VAR_1}-using\\n{STR_VAR_2} together with one$', 'Trago comigo um {STR_VAR_2}\\nque usa {STR_VAR_1} junto com um$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_HikerAccept', "Yahoo!\\nI'll go do the registering, then.$", 'Yahoo!\\nVou fazer o registro, entao.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_HikerIntro', "Yahoo!\\nI'm HIKER {STR_VAR_1}!$", 'Yahoo!\\nSou o TRILHEIRO {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_HikerMon1', 'Know what I have with me?\\nMy {STR_VAR_1}-using {STR_VAR_2} and$', 'Sabe o que tenho comigo?\\nMeu {STR_VAR_2} que usa {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_HikerMon2Ask', 'my {STR_VAR_1}-using {STR_VAR_2}!\\pSounds good, eh?\\nWant to form a tag team?$', 'meu {STR_VAR_2} que usa {STR_VAR_1}!\\pParece bom, ne?\\nQuer formar uma dupla?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_HikerReject', "I would've liked to battle with you\\nat my side.$", 'Gostaria de ter batalhado\\nao seu lado.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_KindlerAccept', "All right!\\nI'll get on with the registration.$", 'Beleza!\\nVou cuidar do registro.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_KindlerIntro', "Yo, there!\\nI'm KINDLER {STR_VAR_1}!$", 'E ai!\\nSou o FOGUEIREIRO {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_KindlerMon1', 'You know what my training cooked up?\\nOne {STR_VAR_2} with {STR_VAR_1} and$', 'Sabe o que meu treino aprontou?\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_KindlerMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pWell, what do you say?\\nWant to form a tag team?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pBem, o que me diz?\\nQuer formar uma dupla?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_KindlerReject', "Promise you'll partner up with me\\nthe next time we run into each other.$", 'Prometa que vai formar dupla comigo\\nna proxima vez que nos encontrarmos.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_LadyAccept', 'I thank you sincerely.\\nI shall handle the registration.$', 'Agradeco sinceramente.\\nVou cuidar do registro.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_LadyIntro', 'Glad to make your acquaintance.\\nI am {STR_VAR_1}, a LADY.$', 'E um prazer conhece-lo.\\nSou {STR_VAR_1}, uma DAMA.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_LadyMon1', 'I am accompanied by a team of\\none {STR_VAR_2} with {STR_VAR_1} and$', 'Estou acompanhada por uma equipe de\\num {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_LadyMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}.\\pI hope I meet your approval.\\nFor I wish to have you as my partner.$', 'um {STR_VAR_2} com {STR_VAR_1}.\\pEspero ter a sua aprovacao.\\nPois desejo te-lo como parceiro.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_LadyReject', "I'm sure that you will regret not\\nhaving me as your partner.$", 'Tenho certeza de que vai se arrepender\\nde nao me ter como parceira.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_NinjaBoyAccept', 'Yay!\\nLet me go register!$', 'Oba!\\nDeixa eu ir registrar!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_NinjaBoyIntro', "I'm NINJA BOY {STR_VAR_1}!$", 'Sou o GAROTO NINJA {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_NinjaBoyMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}!\\pLet's be in a tag team together!$", 'um {STR_VAR_2} com {STR_VAR_1}!\\pVamos formar uma dupla juntos!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnBreederFAccept', 'All righty!\\nYou leave the registration to me!$', 'Tudo bem!\\nDeixa o registro comigo!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnBreederFMon2Ask', 'one {STR_VAR_1}-using {STR_VAR_2}.\\pSound interesting?\\nHow about we form a tag team, then?$', 'um {STR_VAR_2} que usa {STR_VAR_1}.\\pInteressante, ne?\\nQue tal formarmos uma dupla, entao?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnBreederFReject', 'You have to team up with me next time,\\nall right?$', 'Voce tem que fazer dupla comigo\\nna proxima, ta bom?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnRangerFAccept', "We'll be at our best!\\nI'll get the registration done quick!$", 'Vamos dar o nosso melhor!\\nVou fazer o registro rapidinho!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnRangerFMon1', 'Let me tell you about my team. I have\\none {STR_VAR_2} with {STR_VAR_1} and$', 'Deixa eu falar da minha equipe. Tenho\\num {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnRangerFMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pHow would you like to form a tag team\\nwith my little posse?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pO que acha de formar uma dupla\\ncom o meu pequeno grupo?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnRangerMAccept', "That's super!\\nI'll deal with the registration now.$", 'Isso e demais!\\nVou cuidar do registro agora.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnRangerMMon1', 'Keeping me company are one\\n{STR_VAR_1}-using {STR_VAR_2} and$', 'Fazendo-me companhia estao um\\n{STR_VAR_2} que usa {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PkmnRangerMMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}!\\pDon't you think we'd make an impressive\\ntag team?$", 'um {STR_VAR_2} com {STR_VAR_1}!\\pNao acha que fariamos uma dupla\\nimpressionante?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PokemaniacAccept', "Good call!\\nI'll register the both of us!$", 'Boa ideia!\\nVou registrar nos dois!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PokemaniacMon1', 'What does a guy like me have?\\nOne {STR_VAR_2} with {STR_VAR_1} and$', 'O que um cara como eu tem?\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PokemaniacMon2Ask', "one {STR_VAR_2} with {STR_VAR_1},\\nthat's what!\\pLet's do it!\\nWe'll stomp around as a tag team!$", 'um {STR_VAR_2} com {STR_VAR_1},\\ne isso ai!\\pVamos nessa!\\nVamos arrasar como uma dupla!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicFAccept', "Thank you.\\nI'll go deal with the registration.$", 'Obrigado.\\nVou cuidar do registro.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicFIntro', "I'm {STR_VAR_1}.\\nI'm a PSYCHIC.$", 'Sou {STR_VAR_1}.\\nSou uma MEDIUN.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicFMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}--\\nthey're my disciples.\\pDoesn't the idea of forming a tag-team\\npartnership intrigue you?$", 'um {STR_VAR_2} com {STR_VAR_1} --\\nsao meus discipulos.\\pA ideia de formarmos uma parceria\\nem dupla nao intriga voce?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicFReject', 'I hope there will be another chance\\nto forge an alliance.$', 'Espero que haja outra chance\\nde selarmos uma alianca.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicMAccept', "Sure thing!\\nI'll take care of the registration!$", 'Pode deixar!\\nVou cuidar do registro!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicMIntro', "I'm PSYCHIC {STR_VAR_1}!$", 'Sou o MEDIUN {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicMMon1', "The twosome I've been raising are\\none {STR_VAR_2} with {STR_VAR_1} and$", 'A dupla que venho treinando e\\num {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicMMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}.\\pWould you like to form a tag team\\nwith me?$', 'um {STR_VAR_2} com {STR_VAR_1}.\\pGostaria de formar uma dupla\\ncomigo?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_PsychicMReject', "If we meet again, that's when I'd like\\nto team up with you.$", 'Se nos encontrarmos de novo, ai sim\\ngostaria de fazer dupla com voce.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RuinManiacAccept', "That's a sound decision!\\nI'll go do the registration paperwork.$", 'Essa e uma decisao sensata!\\nVou fazer a papelada do registro.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RuinManiacIntro', "Want to know who I am?\\nI'm {STR_VAR_1}, the RUIN MANIAC!$", 'Quer saber quem eu sou?\\nSou {STR_VAR_1}, o MANIACO POR RUINAS!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RuinManiacMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pIntriguing, eh?\\nHow about you and I partner up?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pIntrigante, ne?\\nQue tal voce e eu fazermos parceria?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteFAccept', "Good going!\\pI'll be quick and get the registration\\nall done!$", 'Mandou bem!\\pVou ser rapido e deixar o registro\\ntodo pronto!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteFIntro', "Well, hello!\\nI'm TRIATHLETE {STR_VAR_1}!$", 'Ora, ola!\\nSou a TRIATLETA {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteFMon1', 'Want to know what I run with?\\nOne {STR_VAR_2} with {STR_VAR_1} and$', 'Quer saber com quem eu corro?\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteFMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pWell?\\nWant to be in a tag team with me?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pE ai?\\nQuer fazer parte de uma dupla comigo?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteMAccept', "All right!\\nI'll go register in a flash!$", 'Beleza!\\nVou registrar num piscar de olhos!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteMIntro', "Hey, there! My name's {STR_VAR_1}!\\nI'm a TRIATHLETE!$", 'E ai! Meu nome e {STR_VAR_1}!\\nSou um TRIATLETA!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteMMon1', 'I go on runs with my durable team--\\none {STR_VAR_2} with {STR_VAR_1} and$', 'Corro com minha equipe --\\num {STR_VAR_2} e {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_RunningTriathleteMMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\pNot too shabby, huh?\\nWe should be in a tag team together!$', 'um {STR_VAR_2} com {STR_VAR_1}!\\pNada mau, ne?\\nDevemos formar uma dupla juntos!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SailorAccept', "I didn't expect any less!\\nI'll go register now.$", 'Nao esperava menos!\\nVou registrar agora.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SailorIntro', "Ahoy, there!\\nI'm SAILOR {STR_VAR_1}!$", 'Aloha, ai!\\nSou o MARINHEIRO {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SailorMon1', 'Let me show you my pride and joy!\\nOne {STR_VAR_2} with {STR_VAR_1} and$', 'Deixa eu mostrar meu xodo!\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SailorMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}!\\pOf course you're not going to turn\\nme down. We will team up, right?$", 'um {STR_VAR_2} com {STR_VAR_1}!\\pE claro que nao vai me recusar.\\nNos vamos fazer dupla, ne?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SailorReject', "We would've stormed through\\nthe opposition! Too bad!$", 'Teriamos atropelado os adversarios!\\nQue pena!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SchoolKidFAccept', "Ooh, thank you!\\nI'll register at the counter right away!$", 'Oba, obrigado!\\nVou registrar no balcao agora mesmo!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SchoolKidFIntro', "I'm SCHOOL KID {STR_VAR_1}!$", 'Sou a ESTUDANTE {STR_VAR_1}!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SchoolKidFMon1', 'One {STR_VAR_1}-using {STR_VAR_2}$', 'Um {STR_VAR_2} que usa {STR_VAR_1}$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SchoolKidFReject', 'Please?\\nMay I join you the next time?$', 'Por favor?\\nPosso entrar na sua equipe na proxima?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerFAccept', "That's cool!\\nI'll register the two of us.$", 'Legal!\\nVou registrar nos dois.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerFIntro', "Hi, I'm SWIMMER {STR_VAR_1}.$", 'Oi, sou a NADADORA {STR_VAR_1}.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerFMon1', 'One {STR_VAR_1}-using {STR_VAR_2}$', 'Um {STR_VAR_2} que usa {STR_VAR_1}$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerFMon2Ask', "and one {STR_VAR_1}-using\\n{STR_VAR_2} are what I've trained.\\pYou and me, let's make a tag team.$", 'e um {STR_VAR_2} que usa\\n{STR_VAR_1} e o que eu treinei.\\pVoce e eu, vamos formar uma dupla.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerFReject', 'If we meet again, you owe me\\na tag team!$', 'Se nos encontrarmos de novo, voce me deve\\numa dupla!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerMAccept', "Much obliged!\\nI'll get this registration thing done!$", 'Muito obrigado!\\nVou resolver esse registro!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerMIntro', "Hi, there! Hello!\\nI'm {STR_VAR_1}, and I'm a SWIMMER!$", 'Oi, oi! Ola!\\nSou {STR_VAR_1}, e sou um NADADOR!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerMMon1', "Check out what I've been raising!\\nOne {STR_VAR_2} with {STR_VAR_1} and$", 'Olha so o que venho criando!\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerMMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}!\\pSweet, huh?\\nIt'd be sweet to form a team, too!$", 'um {STR_VAR_2} com {STR_VAR_1}!\\pDemais, ne?\\nSeria show formar uma equipe tambem!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmerMReject', "If we meet again, you have to team up\\nwith me. You'll do that, right?$", 'Na proxima, faca dupla\\ncomigo. Combinado?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmingTriathleteMAccept', 'Right on!\\nYou wait while I register, okay?$', 'Isso ai!\\nEspere enquanto eu registro, ok?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmingTriathleteMIntro', "What's happening?\\nI'm {STR_VAR_1}, and I'm a TRIATHLETE.$", 'E ai, beleza?\\nSou {STR_VAR_1}, e sou um TRIATLETA.$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmingTriathleteMMon2Ask', "one {STR_VAR_2} with {STR_VAR_1}!\\pIt'd be neat if we made a tag team\\ntogether, so how about it?$", 'um {STR_VAR_2} com {STR_VAR_1}!\\pSeria legal formarmos uma dupla\\njuntos, entao o que acha?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_SwimmingTriathleteMReject', "I expect you'll let me join you\\nnext time, how's that?$", 'Conto que voce me deixe entrar na sua equipe\\nna proxima, combinado?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_TuberFAccept', "Thank you!\\nI'll go register us now!$", 'Obrigado!\\nVou registrar a gente agora!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_TuberFIntro', "Hi, there!\\nI'm {STR_VAR_1}, and I'm a TUBER!$", 'Oi, oi!\\nSou {STR_VAR_1}, e sou uma BOIADORA!$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_TuberFMon1', "I'll tell you what I have.\\nOne {STR_VAR_2} with {STR_VAR_1} and$", 'Vou te contar o que eu tenho.\\nUm {STR_VAR_2} com {STR_VAR_1} e$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_TuberFMon2Ask', 'one {STR_VAR_2} with {STR_VAR_1}!\\nMay I please be on your tag team?$', 'um {STR_VAR_2} com {STR_VAR_1}!\\nPosso ser da sua dupla, por favor?$'),
    ('data/maps/BattleFrontier_BattleTowerMultiPartnerRoom/scripts.inc', 'BattleFrontier_BattleTowerMultiPartnerRoom_Text_TuberFReject', "If we'd become partners, we could\\nhave been so strong!$", 'Se tivessemos virado parceiros, teriamos\\nficado tao fortes!$'),
    ('data/maps/BattleFrontier_ExchangeServiceCorner/scripts.inc', 'BattleFrontier_ExchangeServiceCorner_Text_GrepaDesc', 'Uma fruta que reduz os\\nPontos de Esforco em DEF. ESP. de um POKEMON.$', 'Fruta reduz Pontos de Esforco\\nde DEF. ESP. do POKEMON.$'),
    ('data/maps/BattleFrontier_ExchangeServiceCorner/scripts.inc', 'BattleFrontier_ExchangeServiceCorner_Text_HondewDesc', 'Uma fruta que reduz os\\nPontos de Esforco em ATQ. ESP. de um POKEMON.$', 'Fruta reduz Pontos de Esforco\\nde ATQ. ESP. do POKEMON.$'),
    ('data/maps/BattleFrontier_ExchangeServiceCorner/scripts.inc', 'BattleFrontier_ExchangeServiceCorner_Text_TamatoDesc', 'Uma fruta que reduz os\\nPontos de Esforco em Velocidade de um POKEMON.$', 'Fruta reduz Pontos de Esforco\\nde Velocidade do POKEMON.$'),
    ('data/maps/BattleFrontier_Lounge1/scripts.inc', 'BattleFrontier_Lounge1_Text_NoTimeForMyAdvice', 'What?\\nYou have no time for my advice?\\pYou should always be eager to learn\\nfrom the experiences of your elders!$', 'O que?\\nNao tem tempo para o meu conselho?\\pVoce deve sempre ter vontade de aprender\\ncom as experiencias dos mais velhos!$'),
    ('data/maps/BattleFrontier_Lounge3/scripts.inc', 'BattleFrontier_Lounge3_Text_YouDontHaveEnoughPoints', "Oh, no, no, no!\\nYou don't have enough Battle Points!\\pI wish you wouldn't monkey around and\\nwaste everyone's time!$", 'Ah, nao, nao, nao!\\nVoce nao tem Pontos de Batalha suficientes!\\pQueria que nao ficasse de brincadeira\\nperdendo o tempo de todo mundo!$'),
    ('data/maps/BattleFrontier_Lounge5/scripts.inc', 'BattleFrontier_Lounge5_Text_NatureGirlEgg', "That's silly! An EGG is asleep!\\nI can't talk to it!$", 'Que bobagem! Um OVO esta dormindo!\\nNao da para conversar com ele!$'),
    ('data/maps/BattleFrontier_Lounge6/scripts.inc', 'BattleFrontier_Lounge6_Text_PromiseIllBeGoodToIt', "Oh, it's adorable!\\nThank you!\\lI promise I'll be good to it!\\pOh! I hope you'll be good to\\nmy {STR_VAR_2}, too!$", 'Oh, ele e adoravel!\\nObrigado!\\lPrometo que vou tratar bem!\\pOh! Espero que voce trate bem\\no meu {STR_VAR_2} tambem!$'),
    ('data/maps/BattleFrontier_Lounge6/scripts.inc', 'BattleFrontier_Lounge6_Text_SkittySoMuchCuterThanImagined', "Giggle!\\nA SKITTY is so much cuter than I had\\limagined. I'm delighted!$", 'Hehehe!\\nUm SKITTY e muito mais fofo do que eu\\limaginava. Estou encantada!$'),
    ('data/maps/BattleFrontier_Lounge8/scripts.inc', 'BattleFrontier_Lounge8_Text_GoingToMakeVolbeatStrong', "I'm going to make VOLBEAT super\\nstrong from this moment on!\\pI hope you do the same with PLUSLE!$", 'Vou deixar o VOLBEAT super\\nforte a partir de agora!\\pEspero que faca o mesmo com o PLUSLE!$'),
    ('data/maps/BattleFrontier_Lounge8/scripts.inc', 'BattleFrontier_Lounge8_Text_MonYouTakeCare', 'Oh, yeah, right on!\\p{STR_VAR_1}, welcome!\\n{STR_VAR_2}, you take care!$', 'Ah, sim, mandou bem!\\p{STR_VAR_1}, seja bem-vindo!\\n{STR_VAR_2}, cuide-se bem!$'),
    ('data/maps/BattleFrontier_OutsideWest/scripts.inc', 'BattleFrontier_OutsideWest_Text_CantFindBattleTower', "I want to go to the BATTLE TOWER,\\nbut I can't find it even though I have\\la map of the BATTLE FRONTIER.\\pThis place is just too big!$", 'Quero ir para a TORRE DE BATALHA,\\nmas nao consigo achar mesmo tendo\\lum mapa da FRONTEIRA DE BATALHA.\\pEste lugar e grande demais!$'),
    ('data/maps/BattleFrontier_OutsideWest/scripts.inc', 'BattleFrontier_OutsideWest_Text_DomeIsHereGrandpa', "Grandpa, over here!\\nThe BATTLE DOME is here!\\lGo get 'em, Grandpa!$", 'Vovo, por aqui!\\nO DOMO DE BATALHA e aqui!\\lVai la, Vovo!$'),
    ('data/maps/BattleFrontier_ScottsHouse/scripts.inc', 'BattleFrontier_ScottsHouse_Text_BerryPocketStuffed', 'Your BERRY POCKET seems to\\nbe stuffed.$', 'Seu BOLSO DE FRUTAS parece\\nestar lotado.$'),
    ('data/maps/BattleFrontier_ScottsHouse/scripts.inc', 'BattleFrontier_ScottsHouse_Text_ComeBackForThisLater', 'Oops, well, if you have too much\\nstuff, come back for this later.$', 'Opa, bem, se voce tem coisas demais,\\nvolte para pegar isso depois.$'),
    ('data/maps/MauvilleCity_House1/scripts.inc', 'MauvilleCity_House1_Text_ImRockSmashDudeTakeThis', 'Nossa!\\pEu ouco as pessoas me chamarem\\nde HOMEM QUEBRA PEDRA mas acho\\nisso uma degradacao. Acho que\\pmereco um pouco mais de\\nrespeito, e nao ser chamado\\nassim. Nao e? Olha,\\po\\pseu POKEMON esta bonito e bem\\pforte. Eu gostei disso! Aqui,\\npegue este HM!$', 'Nossa!\\pEu ouco as pessoas me chamarem\\nde HOMEM ROCK SMASH mas acho\\nisso uma degradacao. Acho que\\pmereco um pouco mais de\\nrespeito, e nao ser chamado\\nassim. Nao e? Olha,\\po\\pseu POKEMON esta bonito e bem\\pforte. Eu gostei disso! Aqui,\\npegue este HM!$'),
    ('data/maps/Route119/scripts.inc', 'Route119_Text_BrendanExplainFly', 'BRENDAN: Use VOAR, e seu\\nPOKEMON te leva a qualquer\\nCIDADE que\\lja visitou. Mas\\pvoce precisa da INSIGNIA DE\\nFORTREE para fazer isso.\\nEnfim,\\peu tenho que seguir em frente.$', 'BRENDAN: Use FLY, e seu\\nPOKEMON te leva a qualquer\\nCIDADE que\\lja visitou. Mas\\pvoce precisa da INSIGNIA DE\\nFORTREE para fazer isso.\\nEnfim,\\peu tenho que seguir em frente.$'),
    ('data/maps/Route119/scripts.inc', 'Route119_Text_ThoughtFlyByCatchingBirdMons', 'Eu pensei... Voce pode voar se\\ncapturar um POKEMON PASSARO, e\\nem\\lseguida agarrar-se a ele\\pde alguma forma. Consegui! E\\num golpe (HM) chamado\\pVOAR! Eu queria ter aprendido\\nisso ha tempo atras...$', 'Eu pensei... Voce pode voar se\\ncapturar um POKEMON PASSARO, e\\nem\\lseguida agarrar-se a ele\\pde alguma forma. Consegui! E\\num golpe (HM) chamado\\pFLY! Eu queria ter aprendido\\nisso ha tempo atras...$'),
    ('data/maps/RustboroCity_PokemonSchool/scripts.inc', 'RustboroCity_PokemonSchool_Text_ScottMetAlreadyCut', 'Ola? Ja nos encontramos antes?\\nEu acho que foi em PETALBURG.\\pEu vou me apresentar. Meu nome\\ne\\pSCOTT. Estive viajando por\\ntoda parte, procurando\\nTREINADORES bons.\\pEu estou procurando muito\\npor... Especialistas em\\nBATALHAS\\pPOKEMON. Entao, o que faz aqui\\nnesta escola? Voce e um\\pTREINADOR, tambem? A primeira\\ncoisa que voce deve fazer e\\nfazer um POKEMON aprender\\pCORTAR. Olha so, alguem nesta\\ncidade tem o HM CORTAR.$', 'Ola? Ja nos encontramos antes?\\nEu acho que foi em PETALBURG.\\pEu vou me apresentar. Meu nome\\ne\\pSCOTT. Estive viajando por\\ntoda parte, procurando\\nTREINADORES bons.\\pEu estou procurando muito\\npor... Especialistas em\\nBATALHAS\\pPOKEMON. Entao, o que faz aqui\\nnesta escola? Voce e um\\pTREINADOR, tambem? A primeira\\ncoisa que voce deve fazer e\\nfazer um POKEMON aprender\\pCUT. Olha so, alguem nesta\\ncidade tem o HM CUT.$'),
    ('data/maps/SSTidalRooms/scripts.inc', 'SSTidalRooms_Text_ExplainSnatch', 'AFANAR se apodera do movimento\\ndo rival para poder\\lusa-lo em seu lugar.$', 'SNATCH se apodera do movimento\\ndo rival para poder\\lusa-lo em seu lugar.$'),
    ('data/maps/SootopolisCity_House1/scripts.inc', 'SootopolisCity_House1_Text_ExplainBrickBreak', 'TM31 contem QUEBRA TELA! E um\\ngolpe tao terrivel que nao\\nconsigo descrever.$', 'TM31 contem BRICK BREAK! E um\\ngolpe tao terrivel que nao\\nconsigo descrever.$'),
    ('data/scripts/secret_base.inc', 'SecretBase_Text_MovingCompletedUseSecretPower', 'Movendo... ...\\p... ... Concluido. Gostaria de\\nusar DANO SECRETO?$', 'Movendo... ...\\p... ... Concluido. Gostaria de\\nusar SECRET POWER?$'),
    ('data/text/match_call.inc', 'MatchCall_BattleDomeText3', "Hey there, {PLAYER}!\\nIt's me, {STR_VAR_1}.\\lHow's it going?\\pI heard you won events {STR_VAR_3} times\\nat the {STR_VAR_2}!\\pMake it one more next time!\\nCatch you soon!$", 'E ai, {PLAYER}!\\nSou eu, {STR_VAR_1}.\\lComo vai?\\pSoube que venceu {STR_VAR_3} vezes\\nno {STR_VAR_2}!\\pTente mais uma vez!\\nAte breve!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleDomeText4', "Hey, {PLAYER}{KUN}.\\n{STR_VAR_1} here.\\pI heard you became the champion\\nat the {STR_VAR_2} {STR_VAR_3} times.\\pSounds like you're working hard.\\nI'll try to keep up!$", 'E ai, {PLAYER}{KUN}.\\nAqui e {STR_VAR_1}.\\pOuvi dizer que voce se tornou campeao\\nno {STR_VAR_2} {STR_VAR_3} vezes.\\pParece que esta pegando pesado.\\nVou tentar acompanhar!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleDomeText5', "Hiya, {PLAYER}{KUN}!\\nIt's {STR_VAR_1}.\\pI heard you won {STR_VAR_3} times\\noutright at the {STR_VAR_2}.\\pI'd better get with it, too!\\nSee you soon!$", 'E ai, {PLAYER}{KUN}!\\nE {STR_VAR_1}.\\pOuvi dizer que voce venceu {STR_VAR_3} vezes\\nde cara no {STR_VAR_2}.\\pMelhor eu me mexer tambem!\\nAte logo!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleDomeText9', "Oh, {PLAYER}{KUN}, hi there!\\nThis is {STR_VAR_1}!\\pI heard! You took the title\\n{STR_VAR_3} times at the {STR_VAR_2}!\\pThat is so cool!\\nI'd better try harder, too!$", 'Oh, {PLAYER}{KUN}, oi!\\nAqui e {STR_VAR_1}!\\pFiquei sabendo! Voce conquistou o titulo\\n{STR_VAR_3} vezes no {STR_VAR_2}!\\pIsso e muito legal!\\nMelhor eu me esforcar mais tambem!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierRecordStreakText13', 'Ah, ola, {PLAYER}{KUN}!\\nAqui e {STR_VAR_1}!\\lEspero que esteja indo bem.\\pDizem que voce venceu {STR_VAR_3} combates seguidos la no {STR_VAR_2}.\\pEu admiro sua energia!\\nAte logo.$', 'Ah, ola, {PLAYER}{KUN}!\\nAqui e {STR_VAR_1}!\\lEspero que esteja bem.\\pVenceu {STR_VAR_3}\\nseguidas no {STR_VAR_2}.\\pAdmiro sua energia!\\nAte logo.$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierRecordStreakText3', 'Oi, {PLAYER}!\\nSou eu, {STR_VAR_1}.\\pOuvi dizer que voce arrasou no\\n{STR_VAR_2}!\\pUma grande sequencia de {STR_VAR_3} vitorias...\\nIsso e um grande recorde, nao e?\\pMelhor eu me organizar tambem!\\nAte logo!$', 'Oi, {PLAYER}!\\nSou {STR_VAR_1}.\\pSoube que arrasou no\\n{STR_VAR_2}!\\pSequencia: {STR_VAR_3} vitorias...\\nE um recorde, nao e?\\pTambem vou me esforcar!\\nAte breve!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierRecordStreakText5', "Hiya, {PLAYER}{KUN}!\\nIt's {STR_VAR_1}.\\pYou were at the {STR_VAR_2}\\nand won {STR_VAR_3} battles in a row?\\lIsn't that something!\\pMe? I'd say I'm coming along.\\nSee you soon!$", 'E ai, {PLAYER}{KUN}!\\nE {STR_VAR_1}.\\pVoce esteve no {STR_VAR_2}\\ne venceu {STR_VAR_3} batalhas seguidas?\\lNao e pouca coisa!\\pEu? Acho que estou pegando o ritmo.\\nAte logo!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierRecordStreakText9', 'Oh, {PLAYER}{KUN}, oi!\\nAqui e {STR_VAR_1}!\\pOuvi! Sua sequencia de {STR_VAR_3} vitorias no\\n{STR_VAR_2}!\\pIsso e muito legal!\\nMelhor eu tentar mais tambem!$', 'Oh, {PLAYER}{KUN}, oi!\\nAqui e {STR_VAR_1}!\\pOuvi! {STR_VAR_3} vitorias seguidas\\nno {STR_VAR_2}!\\pQue legal!\\nVou me esforcar tambem!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierStreakText1', 'Oi! E {STR_VAR_1}.\\nOuvi a notIcia!\\pDzem que voce fez excelente\\nno {STR_VAR_2}.\\pE impressionante, {STR_VAR_3} vitorias seguidas?\\nAte mais!$', 'Oi! Sou {STR_VAR_1}.\\nSoube da noticia!\\pVoce foi bem\\nno {STR_VAR_2}.\\pIncrivel: {STR_VAR_3} seguidas!\\nAte mais!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierStreakText13', 'Ah, ola, {PLAYER}{KUN}!\\nAqui e {STR_VAR_1}!\\lEspero que esteja indo bem.\\pDizem que voce venceu {STR_VAR_3} combates seguidos la no {STR_VAR_2}.\\pEu admiro sua energia!\\nAte logo.$', 'Ah, ola, {PLAYER}{KUN}!\\nAqui e {STR_VAR_1}!\\lEspero que esteja bem.\\pVenceu {STR_VAR_3}\\nseguidas no {STR_VAR_2}.\\pAdmiro sua energia!\\nAte logo.$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierStreakText3', 'Oi, {PLAYER}!\\nSou eu, {STR_VAR_1}.\\pOuvi dizer que voce arrasou no\\n{STR_VAR_2}!\\pUma grande sequencia de {STR_VAR_3} vitorias...\\nIsso e um grande recorde, nao e?\\pMelhor eu me organizar tambem!\\nAte logo!$', 'Oi, {PLAYER}!\\nSou {STR_VAR_1}.\\pSoube que arrasou no\\n{STR_VAR_2}!\\pSequencia: {STR_VAR_3} vitorias...\\nE um recorde, nao e?\\pTambem vou me esforcar!\\nAte breve!$'),
    ('data/text/match_call.inc', 'MatchCall_BattleFrontierStreakText9', 'Oh, {PLAYER}{KUN}, oi!\\nAqui e {STR_VAR_1}!\\pOuvi! Sua sequencia de {STR_VAR_3} vitorias no\\n{STR_VAR_2}!\\pIsso e muito legal!\\nMelhor eu tentar mais tambem!$', 'Oh, {PLAYER}{KUN}, oi!\\nAqui e {STR_VAR_1}!\\pOuvi! {STR_VAR_3} vitorias seguidas\\nno {STR_VAR_2}!\\pQue legal!\\nVou me esforcar tambem!$'),
    ('data/text/match_call.inc', 'MatchCall_BattlePikeText11', 'Ah, {PLAYER}{KUN}.\\nE {STR_VAR_1}.\\pOuvi dizer que voce e o terror\\ndo {STR_VAR_2}?\\pVoce conseguiu passar,  o que, {STR_VAR_3} salas?\\nIsso deve contar para alguma coisa.\\pMe pergunto se posso sempre ser\\num campeao?\\p...E bem impossIvel?\\nBem, tchau!$', 'Ah, {PLAYER}{KUN}.\\nSou {STR_VAR_1}.\\pVoce e o terror\\nda {STR_VAR_2}?\\pPassou por {STR_VAR_3} salas?\\nIsso conta muito.\\pSera que posso ser\\num campeao?\\p...Impossivel?\\nAte mais!$'),
    ('data/text/match_call.inc', 'MatchCall_BattlePikeText3', 'Ei, {PLAYER}!\\nSou eu, {STR_VAR_1}.\\lComo voce esta?\\pOuvi dizer que voce conquistou {STR_VAR_3} salas\\nna {STR_VAR_2}!\\pVou tentar ser ainda melhor\\nna proxima vez! Ate logo!$', 'Ei, {PLAYER}!\\nSou {STR_VAR_1}.\\lComo vai?\\pSoube de {STR_VAR_3} salas\\nna {STR_VAR_2}!\\pVou melhorar na\\nproxima! Ate logo!$'),
    ('data/text/match_call.inc', 'MatchCall_BattlePyramidText12', "Hello, {PLAYER}{KUN}.\\nIt's me, {STR_VAR_1}.\\lAre you keeping well?\\pYou've won through {STR_VAR_3} floors in\\na place named {STR_VAR_2}?\\pThat's quite the tale.\\nSee you!$", 'Ola, {PLAYER}{KUN}.\\nSou eu, {STR_VAR_1}.\\lEsta se cuidando bem?\\pVoce venceu {STR_VAR_3} andares em\\num lugar chamado {STR_VAR_2}?\\pEssa e uma bela historia.\\nAte mais!$'),
    ('data/text/match_call.inc', 'MatchCall_BattlePyramidText3', "Hey there, {PLAYER}!\\nIt's me, {STR_VAR_1}.\\lHow's it going?\\pI heard you climbed {STR_VAR_3} floors\\nin the {STR_VAR_2}!\\pTry to do even better next time!\\nCatch you soon!$", 'E ai, {PLAYER}!\\nSou eu, {STR_VAR_1}.\\lComo estao as coisas?\\pOuvi dizer que voce subiu {STR_VAR_3} andares\\nna {STR_VAR_2}!\\pTente ir ainda melhor na proxima!\\nAte logo!$'),
    ('data/text/match_call.inc', 'MatchCall_BattlePyramidText4', "Hey, {PLAYER}{KUN}.\\n{STR_VAR_1} here.\\pI heard you scaled {STR_VAR_3} floors\\nin the {STR_VAR_2}.\\pI'd better work hard and try\\nto keep up!$", 'E ai, {PLAYER}{KUN}.\\nSou {STR_VAR_1}.\\pSubiu {STR_VAR_3} andares\\nna {STR_VAR_2}?\\pVou treinar para\\nacompanhar!$'),
    ('data/text/match_call.inc', 'MatchCall_BattlePyramidText5', "Hiya, {PLAYER}{KUN}!\\nIt's {STR_VAR_1}.\\pI heard you climbed {STR_VAR_3} floors\\nin the {STR_VAR_2}.\\pI'd better get with it, too!\\nSee you soon!$", 'E ai, {PLAYER}{KUN}!\\nE {STR_VAR_1}.\\pOuvi dizer que voce subiu {STR_VAR_3} andares\\nna {STR_VAR_2}.\\pMelhor eu me mexer tambem!\\nAte logo!$'),
    ('data/text/match_call.inc', 'MatchCall_BattlePyramidText9', "Oh, {PLAYER}{KUN}, hi there!\\nThis is {STR_VAR_1}!\\pI heard! You won your way through\\n{STR_VAR_3} floors in the {STR_VAR_2}!\\pThat is so cool!\\nI'd better try harder, too!$", 'Oh, {PLAYER}{KUN}, oi!\\nAqui e {STR_VAR_1}!\\pFiquei sabendo! Voce abriu caminho por\\n{STR_VAR_3} andares na {STR_VAR_2}!\\pIsso e muito legal!\\nMelhor eu me esforcar mais tambem!$'),
    ('data/text/match_call.inc', 'MatchCall_DifferentRouteBattleRequestText6', "Hey, {PLAYER}{KUN}.\\n{STR_VAR_1} here.\\lI hope you're on top of things.\\pI was thinking I'd like another\\nbattle with you. What do you say?\\pIf you feel like a battle,\\ncome to {STR_VAR_2}.\\pSee you!$", 'E ai, {PLAYER}{KUN}.\\nAqui e {STR_VAR_1}.\\lEspero que esteja mandando bem.\\pEstava pensando que queria outra\\nbatalha com voce. O que acha?\\pSe estiver a fim de batalhar,\\nva ate {STR_VAR_2}.\\pAte mais!$'),
    ('data/text/match_call.inc', 'MatchCall_NegativeBattleText13', "Ah, hello, {PLAYER}{KUN}!\\nThis is {STR_VAR_1}!\\pI hope you've been keeping well.\\pI was in a battle just a little\\nwhile before this.\\p{PLAYER}{KUN}, try to be active like me.\\nSee you again!$", 'Ah, ola, {PLAYER}{KUN}!\\nAqui e {STR_VAR_1}!\\pEspero que esteja se cuidando bem.\\pEstive em uma batalha ha pouco\\ntempo.\\p{PLAYER}{KUN}, tente ser ativo como eu.\\nAte a proxima!$'),
    ('data/text/match_call.inc', 'MatchCall_PositiveBattleText13', "Ah, hello, {PLAYER}{KUN}!\\nThis is {STR_VAR_1}!\\pI hope you've been keeping well.\\nI still have a bounce in my step!\\pWhy, I just won a battle yet again.\\nOh, I won't lose to young people\\lquite yet!\\pSee you again!$", 'Ah, ola, {PLAYER}{KUN}!\\nAqui e {STR_VAR_1}!\\pEspero que esteja se cuidando bem.\\nAinda tenho pique de sobra!\\pAfinal, acabei de vencer mais uma batalha.\\nOh, nao vou perder para os mais jovens\\ltao cedo!\\pAte a proxima!$'),
    ('data/text/match_call.inc', 'MatchCall_SameRouteBattleRequestText11', "Ah, {PLAYER}{KUN}.\\nThis is {STR_VAR_1}.\\pAh, so where you are now is\\n{STR_VAR_2}?\\pWell, then, we just have to have\\na battle, don't you think?\\pI'll wait around for you!\\nSee you real quick!$", 'Ah, {PLAYER}{KUN}.\\nAqui e {STR_VAR_1}.\\pAh, entao onde voce esta agora e\\n{STR_VAR_2}?\\pBem, entao precisamos ter\\numa batalha, nao acha?\\pVou ficar por aqui esperando!\\nAte ja!$'),
    ('data/text/match_call.inc', 'MatchCall_SameRouteBattleRequestText13', "Ah, hello, {PLAYER}{KUN}!\\nThis is {STR_VAR_1}!\\pI hope you've been keeping well.\\nOh, you're near {STR_VAR_2}?\\pSince that's not very far away,\\ncome see me for a battle.\\pI'll wait for you.\\nBye for now.$", 'Ah, ola, {PLAYER}{KUN}!\\nAqui e {STR_VAR_1}!\\pEspero que esteja se cuidando bem.\\nOh, voce esta perto de {STR_VAR_2}?\\pComo nao fica tao longe,\\nvenha me ver para uma batalha.\\pVou esperar por voce.\\nAte mais.$'),
    ('data/text/match_call.inc', 'MatchCall_SameRouteBattleRequestText2', "Hello, {PLAYER}!\\nIt's {STR_VAR_1}.\\pOh? You happen to be around\\n{STR_VAR_2} right now?\\pWould you like to battle now?\\nI'll wait for you! See you!$", 'Ola, {PLAYER}!\\nE {STR_VAR_1}.\\pOh? Por acaso voce esta por\\n{STR_VAR_2} agora?\\pGostaria de batalhar agora?\\nVou esperar por voce! Ate mais!$'),
    ('data/text/match_call.inc', 'MatchCall_SameRouteBattleRequestText3', "Hey there, {PLAYER}!\\nIt's me, {STR_VAR_1}.\\pOh, hey, are you near\\n{STR_VAR_2} right now?\\pHow would you like to battle with\\nme right now?\\pI'm not losing again!\\nI'll be waiting! Catch you soon!$", 'E ai, {PLAYER}!\\nSou eu, {STR_VAR_1}.\\pOh, ei, voce esta perto de\\n{STR_VAR_2} agora?\\pO que acha de batalhar comigo\\nagora mesmo?\\pNao vou perder de novo!\\nVou estar esperando! Ate logo!$'),
    ('data/text/match_call.inc', 'MatchCall_SameRouteBattleRequestText4', "Hey, {PLAYER}{KUN}.\\n{STR_VAR_1} here.\\pWhereabouts are you now?\\nHuh? {STR_VAR_2}?\\pWant to battle now?\\nI'll wait for you. See you!$", 'E ai, {PLAYER}{KUN}.\\nAqui e {STR_VAR_1}.\\pOnde voce anda agora?\\nHuh? {STR_VAR_2}?\\pQuer batalhar agora?\\nVou esperar por voce. Ate mais!$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan1', 'BRENDAN: Hey, {PLAYER}!\\pMR. BRINEY retired as a SAILOR,\\nbut I still see him out on the sea\\lwith his pet PEEKO sometimes.\\pI guess he must love\\nthe sea still.$', 'BRENDAN: Ei, {PLAYER}!\\pO SR. BRINEY se aposentou como MARINHEIRO,\\nmas ainda o vejo no mar\\lcom seu bichinho PEEKO as vezes.\\pAcho que ele ainda ama\\no mar.$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan10', 'BRENDAN: Hi, {PLAYER}!\\nDid you catch the news?\\pThey say CAPT. STERN discovered\\nthe SEAFLOOR CAVERN while on his\\lsubmarine expedition.$', 'BRENDAN: Oi, {PLAYER}!\\nFicou sabendo da novidade?\\pDizem que o CAP. STERN descobriu\\na CAVERNA SUBMARINA durante sua\\lexpedicao de submarino.$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan12', 'BRENDAN: Howdy, {PLAYER}!\\nHow are you holding up?\\pEver found your way to the other\\nside blocked while on the sea?\\pTry diving deep underwater and\\nfollowing trenches at the bottom.\\pWhen you get to the other side,\\ncome up to the surface. Simple!$', 'BRENDAN: E ai, {PLAYER}!\\nComo estao as coisas?\\pJa encontrou o caminho bloqueado\\npara o outro lado no mar?\\pTente mergulhar fundo na agua e\\nseguir as trincheiras no fundo.\\pQuando chegar ao outro lado,\\nsuba para a superficie. Simples!$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan15', "BRENDAN: There isn't a TRAINER in\\nall of HOENN who doesn't know who\\lyou are, {PLAYER}!\\pWhen I tell people that I'm friends\\nwith you, {PLAYER}, they get pretty\\lenvious!$", 'BRENDAN: Nao existe TREINADOR em\\ntoda HOENN que nao saiba quem\\lvoce e, {PLAYER}!\\pQuando digo as pessoas que sou amigo\\nde voce, {PLAYER}, elas ficam bem\\linvejosas!$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan2', "BRENDAN: Hey, {PLAYER}!\\pI don't get how little towns like\\nPETALBURG and DEWFORD have GYMS.\\pI mean, not when the big port of\\nSLATEPORT doesn't have a GYM.\\pWhen they finally build a GYM there,\\nI should apply to be the LEADER.$", 'BRENDAN: Ei, {PLAYER}!\\pNao entendo como cidades pequenas como\\nPETALBURG e DEWFORD tem GINASIOS.\\pQuer dizer, ainda mais quando o grande porto\\nde SLATEPORT nao tem um GINASIO.\\pQuando finalmente construirem um la,\\neu devia me candidatar a LIDER.$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan5', "BRENDAN: {PLAYER}, what's up?\\pHey, I'm out on ROUTE 111 now.\\pI'm going to rest up at an old\\nlady's house north of the desert.\\pIf you're in the area, you should\\nvisit her, too.$", 'BRENDAN: {PLAYER}, qual e a boa?\\pEi, estou na ROTA 111 agora.\\pVou descansar na casa de uma senhora\\nao norte do deserto.\\pSe estiver pela regiao, devia\\nvisitar ela tambem.$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan6', "BRENDAN: Hey, {PLAYER}!\\pDid you know about the MIRAGE\\nTOWER in the desert?\\pThey say, like a mirage, it can be\\nseen only sometimes.\\pI'd like to see that!$", 'BRENDAN: Ei, {PLAYER}!\\pVoce sabia da TORRE MIRAGEM\\nno deserto?\\pDizem que, como uma miragem, ela so\\npode ser vista as vezes.\\pQueria muito ver isso!$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Brendan7', "BRENDAN: Who's this? Oh, {PLAYER}?\\nGuess what? I'm on ROUTE 119 now.\\pThere's a big river here, and\\nit rains all the time.\\pI got soaked to the bone!$", 'BRENDAN: Quem fala? Oh, {PLAYER}?\\nAdivinha? Estou na ROTA 119 agora.\\pTem um rio enorme aqui, e\\nchove o tempo todo.\\pFiquei encharcado ate os ossos!$'),
    ('data/text/match_call.inc', 'MatchCall_Text_May10', 'MAY: Hi, {PLAYER}{KUN}!\\nDid you see the news?\\pThey say CAPT. STERN discovered\\nthe SEAFLOOR CAVERN while on his\\lsubmarine expedition.$', 'MAY: Oi, {PLAYER}{KUN}!\\nViu a novidade?\\pDizem que o CAP. STERN descobriu\\na CAVERNA SUBMARINA durante sua\\lexpedicao de submarino.$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Norman1', "DAD: In RUSTBORO, there's a man\\nthat goes by the odd name of\\lthe CUTTER.\\pIf you're in the area, you should\\npay him a visit.$", 'PAI: Em RUSTBORO, ha um homem\\nconhecido pelo nome estranho de\\lo CORTADOR.\\pSe estiver pela area, devia\\nfazer uma visita a ele.$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Norman5', "DAD: Oh, hi, {PLAYER}!\\pWhat's that? MAGMA EMBLEM?\\nI don't know what that's about.\\pBut with a name like that, it may\\nbe somehow linked to a volcano!$", 'PAI: Oh, oi, {PLAYER}!\\pO que e isso? EMBLEMA MAGMA?\\nNao sei bem do que se trata.\\pMas com um nome desses, pode\\nter alguma ligacao com um vulcao!$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Steven4', "STEVEN: Hello?\\n{PLAYER}{KUN}?\\pI'm involved in a spot of trouble\\nat the SPACE CENTER.\\pI'm sorry, but I can't talk now.\\nBye!$", 'STEVEN: Alo?\\n{PLAYER}{KUN}?\\pEstou metido numa enrascada\\nno CENTRO ESPACIAL.\\pDesculpe, mas nao posso falar agora.\\nTchau!$'),
    ('data/text/match_call.inc', 'MatchCall_Text_Wally1', "WALLY: Oh, {PLAYER}!\\pI've been getting healthier and\\nmore physically fit.\\pI hope I can become a TRAINER like\\nyou soon, {PLAYER}!$", 'WALLY: Oh, {PLAYER}!\\pTenho ficado mais saudavel e\\ncom mais preparo fisico.\\pEspero poder virar um TREINADOR como\\nvoce em breve, {PLAYER}!$'),
    ('data/text/move_tutors.inc', 'MoveTutor_Text_SubstituteTeach', 'Quando eu vejo o vasto mundo\\nem cima desse telhado... Ah,\\pcomo seria... Eu penso em como\\nseria bom se houvesse mais do\\nque uma vida\\lpara desfrutar. Nao... E claro\\nque nao e\\ppossivel. Uma pena... Calma\\nai! Eu\\psei! Voce deseja que o seu\\nPOKEMON aprenda SUBSTITUTO,\\nnao e?$', 'Quando eu vejo o vasto mundo\\nem cima desse telhado... Ah,\\pcomo seria... Eu penso em como\\nseria bom se houvesse mais do\\nque uma vida\\lpara desfrutar. Nao... E claro\\nque nao e\\ppossivel. Uma pena... Calma\\nai! Eu\\psei! Voce deseja que o seu\\nPOKEMON aprenda SUBSTITUTE,\\nnao e?$'),
    ('src/data/text/match_call_messages.h', 'gText_MatchCallCooltrainer_Cristin_Intro2', 'TRAINER!', 'TREINADORA!'),
    ('src/data/text/match_call_messages.h', 'gText_MatchCallCooltrainer_Wilton_Intro2', "TRAINER'S SCHOOL.", 'ESCOLA DE TREINADORES.'),
]

STRING_RE = re.compile(r'^\s*\.string\s+"((?:[^"\\]|\\.)*)"\s*$')
LABEL_RE_TMPL = r'^{key}:{1,2}\s*$'


def norm(text):
    """Normaliza para comparacao: tira escapes estruturais e colapsa espacos."""
    s = text.replace('\\n', ' ').replace('\\p', ' ').replace('\\l', ' ')
    s = s.replace('$', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def split_segments(text):
    """Divide o texto em segmentos, cada um terminando num escape ou em $."""
    segs = []
    buf = ''
    i = 0
    while i < len(text):
        c = text[i]
        if c == '\\' and i + 1 < len(text) and text[i + 1] in 'npl':
            buf += text[i:i + 2]
            segs.append(buf)
            buf = ''
            i += 2
        elif c == '$' and i == len(text) - 1:
            buf += c
            segs.append(buf)
            buf = ''
            i += 1
        else:
            buf += c
            i += 1
    if buf:
        segs.append(buf)
    return segs


def wrap_segment(seg):
    """Re-quebra um segmento em linhas de no max. MAX_LINE chars, em palavra.

    O escape final do segmento (\n, \p, \l ou $) fica so na ultima linha;
    as linhas anteriores nao ganham escape (o motor concatena as .string).
    """
    esc = ''
    core = seg
    if core.endswith('$'):
        esc, core = '$', core[:-1]
    elif len(core) >= 2 and core[-2] == '\\' and core[-1] in 'npl':
        esc, core = core[-2:], core[:-2]
    words = core.split(' ')
    lines = []
    cur = ''
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= MAX_LINE:
            cur += ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur or not lines:
        lines.append(cur)
    # As linhas intermediarias de um segmento NAO terminam em escape no
    # texto original: sem nada aqui, a quebra sumiria com o espaco
    # ("Sala de" + "Espera." = "Sala deEspera."). Cada quebra de
    # re-envoltorio vira um \n, como faz o pipeline de traducao original
    # (o TSV "Oh, {PLAYER}?" vira "Oh,\n" + "{PLAYER}?\n" na arvore).
    out = [ln + '\\n' for ln in lines[:-1]]
    out.append(lines[-1] + esc)
    return out


def render_inc_block(label_line, new_text):
    out = [label_line]
    for seg in split_segments(new_text):
        for ln in wrap_segment(seg):
            out.append('\t.string "' + ln + '"')
    return '\n'.join(out) + '\n'


def extract_inc_block(lines, idx):
    """A partir do indice do rotulo, devolve (texto-juntado, indice-fim)."""
    parts = []
    j = idx + 1
    while j < len(lines):
        m = STRING_RE.match(lines[j])
        if not m:
            break
        parts.append(m.group(1))
        j += 1
    return ''.join(parts), j


def plan_file(path, items):
    """Valida todas as linhas de um arquivo; devolve lista de acoes.

    Acao: (key, status, old_block, new_block) com status em
    SKIP / APPLIED / TERCEIRA-VERSAO. Levanta ValueError em qualquer
    inconsistencia (fail-high, antes de escrever).
    """
    try:
        text = path.read_text(encoding='utf-8')
    except FileNotFoundError:
        raise ValueError(f'Arquivo nao encontrado: {path}')
    lines = text.split('\n')
    actions = []
    for key, old, new in items:
        if str(path).endswith('.h'):
            m = re.search(
                r'const\s+u8\s+' + re.escape(key) + r'\[\]\s*=\s*_\(\"((?:[^\"\\]|\\.)*)\"\)\;',
                text,
            )
            if not m:
                raise ValueError(f'Rotulo nao encontrado em {path}: {key}')
            cur = m.group(1)
            if cur == new:
                actions.append((key, 'SKIP', None, None))
            elif cur == old:
                actions.append((key, 'APPLIED', ('h', m.group(0)),
                                m.group(0).replace('_(\"' + old + '\")', '_(\"' + new + '\")')))
            else:
                raise ValueError(
                    f'Texto atual inesperado em {path} ({key}): {cur!r} '
                    f'(nem old nem new do TSV).'
                )
            continue
        idxs = [i for i, ln in enumerate(lines)
                if re.match(r'^' + re.escape(key) + r':{1,2}\s*$', ln)]
        if len(idxs) != 1:
            raise ValueError(
                f'Rotulo {key} em {path}: esperava 1 ocorrencia, encontrou {len(idxs)}.'
            )
        idx = idxs[0]
        cur, end = extract_inc_block(lines, idx)
        if not cur and end == idx + 1:
            raise ValueError(f'Rotulo {key} em {path} sem linhas .string.')
        if norm(cur) == norm(new):
            actions.append((key, 'SKIP', None, None))
        elif norm(cur) == norm(old):
            actions.append((key, 'APPLIED', (idx, end),
                            render_inc_block(lines[idx], new)))
        else:
            actions.append((key, 'TERCEIRA-VERSAO', (idx, end),
                            render_inc_block(lines[idx], new)))
    return actions


def apply_all(repo, dry_run):
    by_file = {}
    for fpath, key, old, new in SUBSTITUTIONS:
        by_file.setdefault(fpath, []).append((key, old, new))
    counts = {'SKIP': 0, 'APPLIED': 0, 'TERCEIRA-VERSAO': 0}
    changed_files = []
    for fpath in sorted(by_file):
        path = repo / fpath
        actions = plan_file(path, by_file[fpath])
        todo = [a for a in actions if a[1] != 'SKIP']
        for key, status, old_block, new_block in actions:
            counts[status] += 1
            if status == 'TERCEIRA-VERSAO':
                print(f'[TERCEIRA-VERSAO] {fpath}: {key} '
                      f'(texto atual nao e old nem new; convergindo para o 222e28f)')
            elif status == 'APPLIED':
                print(f'[APPLIED] {fpath}: {key}')
            else:
                print(f'[SKIP] {fpath}: {key} (ja na versao nova)')
        if not todo:
            continue
        if dry_run:
            changed_files.append(fpath)
            continue
        content = (repo / fpath).read_text(encoding='utf-8')
        for key, status, span, new_block in todo:
            if isinstance(span, tuple) and span and span[0] == 'h':
                assert content.count(span[1]) == 1, (fpath, key)
                content = content.replace(span[1], new_block)
        lines = content.split('\n')
        # Aplicar os blocos .inc de tras para frente (nao deslocar indices).
        for key, status, span, new_block in sorted(
                [t for t in todo if not (isinstance(t[2], tuple) and t[2] and t[2][0] == 'h')],
                key=lambda a: a[2][0], reverse=True):
            idx, end = span
            lines[idx:end] = new_block.rstrip('\n').split('\n')
        (repo / fpath).write_text('\n'.join(lines), encoding='utf-8', newline='\n')
        changed_files.append(fpath)
    return counts, changed_files


def is_applied(repo):
    by_file = {}
    for fpath, key, old, new in SUBSTITUTIONS:
        by_file.setdefault(fpath, []).append((key, old, new))
    for fpath in sorted(by_file):
        try:
            actions = plan_file(repo / fpath, by_file[fpath])
        except ValueError:
            return False
        if any(a[1] != 'SKIP' for a in actions):
            return False
    return True


def main():
    parser = argparse.ArgumentParser(
        description='Item 10 (1.6.5): revisoes de texto pt-BR + Frontier/Match Call (228 linhas).'
    )
    parser.add_argument('--repo', type=Path, default=Path('.'),
                        help='Raiz da arvore pokeemerald (padrao: diretorio atual).')
    parser.add_argument('--dry-run', action='store_true',
                        help='Mostra o plano sem modificar arquivos.')
    parser.add_argument('--check', action='store_true',
                        help='Retorna 0 se tudo ja estiver na versao nova, 2 se pendente.')
    args = parser.parse_args()
    repo = args.repo.resolve()
    if not (repo / 'data' / 'text').is_dir():
        print(f'[ERRO] Nao parece uma arvore Modern Emerald: falta {repo / "data/text"}',
              file=sys.stderr)
        return 1
    if args.check:
        if is_applied(repo):
            print('[OK] Item 10: as 228 linhas ja estao na versao do 222e28f.')
            return 0
        print('[PENDENTE] Item 10: ainda ha linhas fora da versao do 222e28f.')
        return 2
    try:
        counts, changed_files = apply_all(repo, args.dry_run)
    except ValueError as exc:
        print(f'[ERRO] {exc}', file=sys.stderr)
        return 1
    total = sum(counts.values())
    print(f"\nResumo: {total} linhas — {counts['APPLIED']} aplicadas, "
          f"{counts['TERCEIRA-VERSAO']} terceira-versao convergidas, "
          f"{counts['SKIP']} ja estavam na versao nova; "
          f"{len(changed_files)} arquivos tocados.")
    if args.dry_run:
        print('[DRY-RUN] Nenhuma alteracao gravada.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
