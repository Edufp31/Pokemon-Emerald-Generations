#!/usr/bin/env python3
"""Apply the v1.5 text-review corrections (CORRIGIDO rows only) to
translations_ptbr_full.tsv (the pt-BR translation table, shipped beside
apply_translation.py in scripts/).

Sources (review CSVs, workspace only, NOT committed):
- revisao_frontier_matchcall_lote_02.csv (Frontier/Match Call, 22 CORRIGIDO)
- revisao_itens_completa_311.csv (item descriptions, 70 CORRIGIDO)
Total applied: 92 corrections. Rows marked OK were NOT changed.

Format trap found in the items CSV (do NOT reintroduce it): 46 of the 70
revised item texts contain REAL newline characters (0x0A) instead of the
literal backslash-n escape the TSV uses. This script embeds the texts
with real newlines already converted to literal "\\n" (2 chars); the TSV
must never contain a real newline inside a field.

Control-code rules (enforced, fail loudly instead of guessing):
- Each correction is matched by (arquivo, identificador) against the TSV.
- The TSV current Portuguese must equal portugues_atual exactly, or the
  row must already equal the revised text (idempotent re-run).
- Hard codes ($, \\p, \\l, \\c, \\v, \\h) must match exactly.
- \\n (line break): for item descriptions (src/data/text/
  item_descriptions.h) the count MAY change, but the revised text must
  have at most 2 (<=3 lines, fits the Bag description box); longest
  revised line is 36 chars, no longer than the current 38. For every
  other file the \\n count may only DECREASE (fewer lines can never
  overflow a message box); the only such row is the Frontier congrats
  text, 2 \\n -> 1 \\n. Its trailing $ was NEVER missing (an earlier
  note misread the \\n diff as a lost $).
- {TOKEN} changes are allowed only as restorations/removals checked
  against the English original: an added token must appear in the
  English text (15x {POKEBLOCK} restored - the v1.2 PT had dropped it);
  a removed token must be absent from the English text (2x {PKMN}
  removed - the v1.2 PT had invented it; English has no {PKMN} there).
- Revised text must be ASCII-only (pt-BR without accents, project rule).
- Manual fix, documented: sBasementKeyDesc revised text said
  "MAUVILLE CITY" in English; corrected to "CIDADE DE MAUVILLE".
- Only the Portuguese column of the matched rows changes; the TSV row
  count (14,259) and every other line are preserved byte-for-byte.
- The 93 over-limit Pokedex-category rows from v1.4 stay EXCLUDED
  (see EXCLUDED_OVERLIMIT below, copied verbatim from the v1.4 script);
  this script still FAILS if the TSV ever contains the over-long form.

Usage:
  python3 apply_text_review_corrections_v15.py [--tsv translations_ptbr_full.tsv] [--dry-run]
Second run is a no-op: exit 0, all rows SKIPPED, file byte-identical.

In the v1.5 workflow the committed TSV already contains these corrections
(this script generated it), so the CI step re-runs this script as a
verification gate (expect: 0 APPLIED / 92 SKIPPED, 93 excluded verified).
The translation step earlier in the same workflow consumes the
already-corrected TSV.
"""

import argparse
import re
import sys
from pathlib import Path

CTRL_RE = re.compile(r"(\$|\\p|\\l|\\n|\\c|\\v|\\h|\{[^}]*\})")
HARD_CODES = {"$", "\\p", "\\l", "\\c", "\\v", "\\h"}
ITEM_DESCRIPTIONS_FILE = "src/data/text/item_descriptions.h"

CORRECTIONS = [
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_GretaBlownAway', 'GRETA: Gaaah! Fui derrotada!\\nMostre seu PASSE DA FRONTEIRA!$', 'GRETA: Gaaah! Fui arrasada!\\nMostre seu PASSE DA FRONTEIRA!$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_GretaLookingForwardToSeeingAgain', 'GRETA: Ei! Ola!\\nVoce finalmente chegou ate mim!\\pEu estava ficando preocupada esperando!\\nEstava mesmo ansiosa para ver\\lvoce de novo!$', 'GRETA: Ei! Ola!\\nVoce finalmente venceu e chegou ate mim!\\pEu ja estava preocupada esperando por voce!\\nEstava mesmo ansiosa para ver\\lvoce de novo!$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_IfWeBattleAgainWontLose', 'Aaaah!\\nIsso e muito irritante!\\pSe batalharmos de novo, nao vou perder!\\nNao se esqueca disso! Tchau!$', 'Aaaah!\\nIsso e de tirar do serio!\\pSe batalharmos de novo, nao vou perder!\\nNao se esqueca disso! Tchau!$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_MonsWillBeRestored', 'Seus POKEMON serao restaurados\\nate recuperarem toda a vida.$', 'Seus POKEMON recuperarao\\ntoda a vida.$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_OpponentStepForward', 'ARBITRO: TREINADOR {STR_VAR_1}!\\nPor favor, venha a frente!$', 'ARBITRO: TREINADOR {STR_VAR_1}!\\nPor favor, de um passo a frente!$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_PlayerStepForward', 'ARBITRO: TREINADOR {PLAYER}!\\nPor favor, venha a frente!$', 'ARBITRO: TREINADOR {PLAYER}!\\nPor favor, de um passo a frente!$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor2ndOpponent', 'Agora, seu segundo oponente!\\nEsta pronto para continuar?$', 'A seguir, seu segundo oponente!\\nEsta pronto para continuar?$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor3rdOpponent', 'Agora, seu terceiro oponente!\\nEsta pronto para continuar?$', 'A seguir, seu terceiro oponente!\\nEsta pronto para continuar?$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor4thOpponent', 'Agora, seu quarto oponente!\\nEsta pronto para continuar?$', 'A seguir, seu quarto oponente!\\nEsta pronto para continuar?$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor5thOpponent', 'Agora, seu quinto oponente!\\nEsta pronto para continuar?$', 'A seguir, seu quinto oponente!\\nEsta pronto para continuar?$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor6thOpponent', 'Agora, seu sexto oponente!\\nEsta pronto para continuar?$', 'A seguir, seu sexto oponente!\\nEsta pronto para continuar?$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_ReadyFor7thOpponent', 'Agora, seu setimo oponente!\\nEsta pronto para continuar?$', 'A seguir, seu setimo oponente!\\nEsta pronto para continuar?$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_WontAllowHalfheartedEffort', 'Nao vou aceitar um esforco pela metade!\\nPrepare-se para levar uma surra!$', 'Nao vou aceitar que voce lute sem empenho!\\nPrepare-se para levar uma surra!$'),
    ('data/maps/BattleFrontier_BattleArenaBattleRoom/scripts.inc', 'BattleFrontier_BattleArenaBattleRoom_Text_YouLookWeakTakeThingsEasy', 'Nao sei como dizer isso, mas...\\nPara ser direto, voce parece bem fraco.\\lTem certeza de que consegue me enfrentar?\\pHmm...\\pTudo bem!\\nVamos comecar devagar!$', 'Nao sei como dizer isso, mas...\\nPara ser direto, voce parece bem fraco.\\lTem certeza de que consegue me enfrentar?\\pHmm...\\pTudo bem!\\nVamos pegar leve no comeco!$'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_BadIdeaToNotAttack', 'Perdi pela decisao do ARBITRO...\\pAcho que nao foi uma boa ideia usar\\napenas golpes defensivos e nao atacar...$', 'Perdi por decisao do ARBITRO...\\pAcho que nao foi uma boa ideia usar\\napenas golpes defensivos, sem atacar...$'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_CongratsOnDefeatingTycoon', 'Uma vitoria conquistada contra a\\nMAGNATA DA ARENA e uma sequencia\\nde sete TREINADORES derrotados!\\pParabens por esse desafio incrivel!$', 'Uma vitoria sobre a MAGNATA DA ARENA\\ne sete TREINADORES derrotados em sequencia!\\pParabens por esse desafio incrivel!$'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_NotEnoughValidMonsLv50', 'Meu querido desafiante!\\pVoce nao tem os tres POKEMON\\nnecessarios para entrar.\\pPara participar, precisa trazer tres\\nPOKEMON de especies diferentes.\\pOs tres devem estar no Nivel 50\\nou abaixo.\\pEles tambem nao podem segurar\\nitens do mesmo tipo.\\pOVOS{STR_VAR_1} nao sao permitidos.\\pQuando estiver preparado,\\nvolte, por favor.$', 'Meu querido desafiante!\\pVoce nao tem os tres POKEMON\\nnecessarios para entrar.\\pPara participar, precisa trazer tres\\nPOKEMON de especies diferentes.\\pOs tres POKEMON devem estar no Nivel 50\\nou inferior.\\pEles tambem nao podem segurar\\nitens do mesmo tipo.\\pOVOS{STR_VAR_1} nao sao permitidos.\\pQuando estiver preparado,\\nvolte, por favor.$'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_OkayToSave', 'Antes de leva-lo a ARENA DE BATALHA,\\nvoce precisa salvar. Tudo bem?$', 'Antes de levar voce ate a ARENA DE BATALHA,\\ne preciso salvar. Tudo bem?$'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_FormerChampHasReturned', 'O antigo campeao esta de volta!\\p$', 'O ex-campeao esta de volta!\\p$'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_LegendHasReturnedDomeAceTucker', 'Senhoras e senhores!\\nMeninos, meninas e POKEMON!\\pFinalmente!\\nFinalmente, a lenda voltou!\\pSim, o nome dessa lenda!\\nNosso proprio AS DO DOMO!\\lNinguem menos que TUCKER!$', 'Senhoras e senhores!\\nMeninos, meninas e POKEMON!\\pFinalmente!\\nFinalmente, a lenda voltou!\\pSim, o nome dessa lenda!\\nO nosso proprio AS DO DOMO!\\lNinguem menos que TUCKER!$'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_NeverLostWhenPowerUnleashed', 'TUCKER: Voce e realmente fantastico!\\pNunca! Jamais perdi nas vezes em que\\nprecisei liberar todo o meu poder.\\pSim, voce e incrivel!\\nMostre seu PASSE DA FRONTEIRA!$', 'TUCKER: Voce e realmente fantastico!\\pNunca! Jamais perdi quando precisei\\nliberar todo o meu poder.\\pSim, voce e incrivel!\\nMostre seu PASSE DA FRONTEIRA!$'),
    ('data/maps/BattleFrontier_BattleDomeBattleRoom/scripts.inc', 'BattleFrontier_BattleDomeBattleRoom_Text_SeeYourFrontierPass', 'TUCKER: As regras sao regras!\\nDeixe-me ver seu PASSE DA FRONTEIRA.$', 'TUCKER: As regras sao regras!\\nMostre-me seu PASSE DA FRONTEIRA.$'),
    ('src/data/text/item_descriptions.h', 'sAguavBerryDesc', 'Se um POKEMON segurar, ira\\nrestaurar PS, mas pode confundir.', 'Se for segurada por um POKEMON,\\nrestaura PS, mas pode causar\\nconfusao.'),
    ('src/data/text/item_descriptions.h', 'sAmuletCoinDesc', 'Um item para um POKEMON segurar.\\nDobra o dinheiro ganho na batalha\\nse o POKEMON participar.', 'Dobra o dinheiro ganho em batalha\\nquando o POKEMON que a segura\\nparticipa da luta.'),
    ('src/data/text/item_descriptions.h', 'sApicotBerryDesc', 'Se um POKEMON segurar, aumenta a\\nDEF. ESP. em um momento de aflicao.', 'Se for segurada por um POKEMON,\\naumenta sua DEF. ESP. quando\\nesta em apuros.'),
    ('src/data/text/item_descriptions.h', 'sAspearBerryDesc', 'Se um POKEMON segurar, ira\\ndescongela-lo em batalha.', 'Se for segurada por um POKEMON,\\nremove o congelamento em batalha.'),
    ('src/data/text/item_descriptions.h', 'sBasementKeyDesc', 'A chave de NOVA MAUVILLE,\\nconstruida sob a CIDADE DE\\nMAUVILLE.', 'A chave de NOVA MAUVILLE,\\nlocalizada sob CIDADE DE MAUVILLE.'),
    ('src/data/text/item_descriptions.h', 'sBeadMailDesc', 'Uma CARTA para ser segurada por\\num POKEMON. Tera a estampa do\\nPOKEMON que a estiver segurando.', 'Uma CARTA com um desenho do\\nPOKEMON que a estiver segurando.'),
    ('src/data/text/item_descriptions.h', 'sBelueBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', '{POKEBLOCK} ingrediente.\\nPlante em solo fofo para\\ncultivar BELUE.'),
    ('src/data/text/item_descriptions.h', 'sBerryPouchDesc', 'Um saco para guardar FRUTAS.\\nFica no compartimento de itens\\nimportantes da MOCHILA.', 'Um recipiente pratico para\\nguardar FRUTAS.'),
    ('src/data/text/item_descriptions.h', 'sBigPearlDesc', 'Uma perola bem grande que brilha\\ncom uma bela cor prateada. Pode\\nser vendida por um preco alto.', 'Uma bela perola grande que pode\\nser vendida por um preco alto.'),
    ('src/data/text/item_descriptions.h', 'sBikeVoucherDesc', 'Leve este vale a LOJA DE\\nBICICLETAS da CIDADE DE CERULEAN\\ne troque por uma bicicleta.', 'Um vale que pode ser trocado por\\numa bicicleta na LOJA DE BICICLETAS.'),
    ('src/data/text/item_descriptions.h', 'sBlackGlassesDesc', 'Item para segurar que\\naumenta o poder de\\ngolpes do tipo DARK.', 'Um item para um POKEMON segurar.\\nAumenta o poder de golpes do tipo\\nDARK.'),
    ('src/data/text/item_descriptions.h', 'sBlueShardDesc', 'Um pequeno caco azul.\\nParece ter vindo de algum tipo de\\nferramenta feita ha muito tempo.', 'Um fragmento de um item antigo.\\nPode ser vendido por pouco.'),
    ('src/data/text/item_descriptions.h', 'sBlukBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', '{POKEBLOCK} ingrediente.\\nPlante em solo fofo para\\ncultivar BLUK.'),
    ('src/data/text/item_descriptions.h', 'sCardKeyDesc', 'Uma chave magnetica que destranca\\nportas na SEDE da COMPANHIA SILPH\\nna CIDADE DE SAFFRON.', 'Uma chave em formato de cartao\\nusada nas portas do escritorio\\nda SILPH CO.'),
    ('src/data/text/item_descriptions.h', 'sCheriBerryDesc', 'Se um POKEMON segurar, ira curar\\nparalisia em batalha.', 'Se for segurada por um POKEMON,\\ncura a paralisia em batalha.'),
    ('src/data/text/item_descriptions.h', 'sChestoBerryDesc', 'Se um POKEMON segurar, ira\\ndesperta-lo em batalha.', 'Se for segurada por um POKEMON,\\nacorda-o em batalha.'),
    ('src/data/text/item_descriptions.h', 'sClawFossilDesc', 'Um fossil de um antigo POKEMON\\nque vivia no fundo do mar. Parece\\nser parte da raiz de uma garra.', 'Um fossil de um POKEMON antigo\\nque vivia no fundo do mar.'),
    ('src/data/text/item_descriptions.h', 'sCoinCaseDesc', 'Um estojo para guardar as\\nFICHAS obtidas no CASSINO.\\nComporta ate 9.999 FICHAS.', 'Um estojo que comporta ate\\n9.999 FICHAS.'),
    ('src/data/text/item_descriptions.h', 'sCornnBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', '{POKEBLOCK} ingrediente.\\nPlante em solo fofo para\\ncultivar CORNN.'),
    ('src/data/text/item_descriptions.h', 'sDeepSeaScaleDesc', 'Item para segurar que\\naumenta a SP. DEF\\nde CLAMPERL.', 'Um item para CLAMPERL segurar.\\nAumenta sua DEF. ESP.'),
    ('src/data/text/item_descriptions.h', 'sDeepSeaToothDesc', 'Item para segurar que\\naumenta a SP. ATK\\nde CLAMPERL.', 'Um item para CLAMPERL segurar.\\nAumenta seu ATQ. ESP.'),
    ('src/data/text/item_descriptions.h', 'sDireHitDesc', 'Aumenta a chance de acerto critico\\ndo POKEMON em batalha. O efeito\\nacaba se o POKEMON for retirado.', 'Aumenta a chance de acerto critico\\ndurante uma batalha.'),
    ('src/data/text/item_descriptions.h', 'sDomeFossilDesc', 'Um fossil de um POKEMON antigo\\nque vivia no fundo do mar.\\nParece parte de uma concha.', 'Um fragmento da concha de um\\nPOKEMON marinho antigo.'),
    ('src/data/text/item_descriptions.h', 'sDreamMailDesc', 'Uma CARTA para ser segurada por\\num POKEMON. Tera a estampa do\\nPOKEMON que a estiver segurando.', 'Uma CARTA com um desenho do\\nPOKEMON que a estiver segurando.'),
    ('src/data/text/item_descriptions.h', 'sDurinBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar DURIN.'),
    ('src/data/text/item_descriptions.h', 'sElixirDesc', 'Restaura os PP de todos os\\nmovimentos de um POKEMON em\\n10 pontos cada.', 'Restaura 10 PP de todos os\\ngolpes de um POKEMON.'),
    ('src/data/text/item_descriptions.h', 'sEnergyPowderDesc', 'Um po amargo\\nque restaura 50\\npontos de HP.', 'Po amargo que restaura\\n50 PS de um POKEMON.'),
    ('src/data/text/item_descriptions.h', 'sEnergyRootDesc', 'Uma raiz bem amarga.\\nRestaura os PS de um POKEMON\\nem 200 pontos.', 'Raiz amarga que restaura\\n200 PS de um POKEMON.'),
    ('src/data/text/item_descriptions.h', 'sEnigmaBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar uma fruta misteriosa.'),
    ('src/data/text/item_descriptions.h', 'sFigyBerryDesc', 'Se um POKEMON segurar, ira\\nrestaurar PS, mas pode confundir.', 'Se for segurada por um POKEMON,\\nrestaura PS, mas pode causar\\nconfusao.'),
    ('src/data/text/item_descriptions.h', 'sGanlonBerryDesc', 'Se um POKEMON segurar, aumenta a\\nDEFESA em um momento de aflicao.', 'Se for segurada por um POKEMON,\\naumenta a DEFESA em um\\nmomento de aperto.'),
    ('src/data/text/item_descriptions.h', 'sGreenShardDesc', 'Um pequeno caco verde.\\nParece ter vindo de algum tipo de\\nferramenta feita ha muito tempo.', 'Fragmento de um objeto antigo.\\nPode ser vendido por pouco.'),
    ('src/data/text/item_descriptions.h', 'sGrepaBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Deixa um POKEMON mais amigavel,\\nmas reduz sua DEF. ESP. base.'),
    ('src/data/text/item_descriptions.h', 'sHM06Desc', 'Um ataque forte\\nque esmaga pedras e\\npode baixar a DEFENSE.', 'Um ataque que esmaga pedras\\ne pode reduzir a DEFESA.'),
    ('src/data/text/item_descriptions.h', 'sHM08Desc', 'Mergulha no 1o\\nturno e ataca\\nno proximo.', 'Mergulha no primeiro turno\\ne ataca no seguinte.'),
    ('src/data/text/item_descriptions.h', 'sHondewBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Deixa um POKEMON mais amigavel,\\nmas reduz seu ATQ. ESP. base.'),
    ('src/data/text/item_descriptions.h', 'sIapapaBerryDesc', 'Se um POKEMON segurar, ira\\nrestaurar PS, mas pode confundir.', 'Se for segurada por um POKEMON,\\nrestaura PS, mas pode causar\\nconfusao.'),
    ('src/data/text/item_descriptions.h', 'sKelpsyBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Deixa um POKEMON mais amigavel,\\nmas reduz seu ATAQUE base.'),
    ('src/data/text/item_descriptions.h', 'sLansatBerryDesc', 'Se um {PKMN} segurar, aumenta a chance\\ncritico em um momento de aflicao.', 'Se for segurada por um POKEMON,\\naumenta a chance de acerto critico\\nem um momento de aperto.'),
    ('src/data/text/item_descriptions.h', 'sLavaCookieDesc', 'Especiaria da CIDADE DE LAVARIDGE.\\nCura todos os problemas de status\\nde um POKEMON.', 'Especialidade local que cura\\ntodos os problemas de status.'),
    ('src/data/text/item_descriptions.h', 'sLeppaBerryDesc', 'Se um POKEMON segurar, ira\\nrestaurar 10 PP em batalha.', 'Se for segurada por um POKEMON,\\nrestaura 10 PP em batalha.'),
    ('src/data/text/item_descriptions.h', 'sMagmaEmblemDesc', 'Um item tipo medalha\\nno formato da marca\\ndo TEAM MAGMA.', 'Medalhao no formato do simbolo\\nda EQUIPE MAGMA.'),
    ('src/data/text/item_descriptions.h', 'sMagoBerryDesc', 'Se um POKEMON segurar, ira\\nrestaurar PS, mas pode confundir.', 'Se for segurada por um POKEMON,\\nrestaura PS, mas pode causar\\nconfusao.'),
    ('src/data/text/item_descriptions.h', 'sMagostBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar MAGOST.'),
    ('src/data/text/item_descriptions.h', 'sMeteoriteDesc', 'Um meteorito que caiu do espaco\\nno MONTE LUA ha muito tempo.\\nE bem irregular e duro.', 'Meteorito encontrado\\nem METEOR FALLS.'),
    ('src/data/text/item_descriptions.h', 'sNanabBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar NANAB.'),
    ('src/data/text/item_descriptions.h', 'sNomelBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar NOMEL.'),
    ('src/data/text/item_descriptions.h', 'sOranBerryDesc', 'Se um POKEMON segurar, ira\\nrestaurar 10 PS em batalha.', 'Se for segurada por um POKEMON,\\nrestaura 10 PS em batalha.'),
    ('src/data/text/item_descriptions.h', 'sPamtreBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar PAMTRE.'),
    ('src/data/text/item_descriptions.h', 'sPechaBerryDesc', 'Se um POKEMON segurar, ira curar\\nenvenenamento em batalha.', 'Se for segurada por um POKEMON,\\ncura envenenamento em batalha.'),
    ('src/data/text/item_descriptions.h', 'sPersimBerryDesc', 'Se um POKEMON segurar, ira\\ntira-lo da confusao em batalha.', 'Se for segurada por um POKEMON,\\ncura confusao em batalha.'),
    ('src/data/text/item_descriptions.h', 'sPetayaBerryDesc', 'Se um POKEMON segurar, aumenta o\\nATQ. ESP. em um momento de aflicao.', 'Se for segurada por um POKEMON,\\naumenta o ATQ. ESP. em um\\nmomento de aperto.'),
    ('src/data/text/item_descriptions.h', 'sPinapBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar PINAP.'),
    ('src/data/text/item_descriptions.h', 'sQualotBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Deixa um POKEMON mais amigavel,\\nmas reduz sua DEFESA base.'),
    ('src/data/text/item_descriptions.h', 'sRabutaBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar RABUTA.'),
    ('src/data/text/item_descriptions.h', 'sRawstBerryDesc', 'Se um POKEMON segurar, ira curar\\nqueimadura em batalha.', 'Se for segurada por um POKEMON,\\ncura queimaduras em batalha.'),
    ('src/data/text/item_descriptions.h', 'sRazzBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar RAZZ.'),
    ('src/data/text/item_descriptions.h', 'sRedFluteDesc', 'Uma flauta de vidro vermelha que\\ntira um POKEMON do estado de\\npaixao.', 'Flauta de vidro vermelha que\\nlivra um POKEMON da atracao.'),
    ('src/data/text/item_descriptions.h', 'sRedShardDesc', 'Um pequeno caco vermelho.\\nParece ter vindo de algum tipo de\\nferramenta feita ha muito tempo.', 'Fragmento de um objeto antigo.\\nPode ser vendido por pouco.'),
    ('src/data/text/item_descriptions.h', 'sRootFossilDesc', 'Um fossil de um antigo POKEMON\\nque vivia no fundo do mar. Parece\\nser parte da raiz de uma planta.', 'Fossil de um POKEMON antigo\\nque vivia no fundo do mar.'),
    ('src/data/text/item_descriptions.h', 'sSitrusBerryDesc', 'Se um POKEMON segurar, ira\\nrestaurar 30 PS em batalha.', 'Se for segurada por um POKEMON,\\nrestaura 30 PS em batalha.'),
    ('src/data/text/item_descriptions.h', 'sSootSackDesc', 'Um saco que coleta cinzas\\nvulcanicas automaticamente\\nao caminhar sobre elas.', 'Saco usado para recolher\\ne guardar cinzas vulcanicas.'),
    ('src/data/text/item_descriptions.h', 'sSootheBellDesc', 'Um item para um POKEMON segurar.\\nUm sino com um som reconfortante\\nque o deixa calmo e amigavel.', 'Item para um POKEMON segurar.\\nSeu som reconfortante ajuda a\\naumentar a amizade.'),
    ('src/data/text/item_descriptions.h', 'sSpelonBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar SPELON.'),
    ('src/data/text/item_descriptions.h', 'sStarfBerryDesc', 'Se um {PKMN} segurar, aumenta muito\\num atributo num momento de aflicao.', 'Se for segurada por um POKEMON,\\naumenta muito um atributo em um\\nmomento de aperto.'),
    ('src/data/text/item_descriptions.h', 'sTamatoBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Deixa um POKEMON mais amigavel,\\nmas reduz sua VELOCIDADE base.'),
    ('src/data/text/item_descriptions.h', 'sWatmelBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar WATMEL.'),
    ('src/data/text/item_descriptions.h', 'sWepearBerryDesc', 'Pode ser moida ate virar po e ser\\nusado como ingrediente em remedios.', 'Ingrediente para {POKEBLOCK}.\\nPlante em solo macio para\\ncultivar WEPEAR.'),
    ('src/data/text/item_descriptions.h', 'sXSpeedDesc', 'Aumenta o atributo de VELOCIDADE\\ndo POKEMON em batalha. O efeito\\nacaba se o POKEMON for retirado.', 'Aumenta a VELOCIDADE durante\\numa batalha.'),
    ('src/data/text/item_descriptions.h', 'sYellowShardDesc', 'Um pequeno caco amarelo.\\nParece ter vindo de algum tipo de\\nferramenta feita ha muito tempo.', 'Fragmento de um objeto antigo.\\nPode ser vendido por pouco.'),
]

EXCLUDED_OVERLIMIT = [
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_AGGRON_categoryName', 'ARMADURA', 'ARMADURA DE FERRO', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_ANORITH_categoryName', 'CAMARAO', 'CAMARAO ANTIGO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_ARIADOS_categoryName', 'PERNA LONGA', 'PERNAS LONGAS', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_ARON_categoryName', 'ARMADURA', 'ARMADURA DE FERRO', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_ARTICUNO_categoryName', 'CONGELANTE', 'CONGELAMENTO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_AZUMARILL_categoryName', 'COELHO AQUA', 'COELHO AQUATICO', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_BALTOY_categoryName', 'BONECO', 'BONECO DE BARRO', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_BEEDRILL_categoryName', 'ABELHA', 'ABELHA VENENOSA', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_BELDUM_categoryName', 'BOLA FERRO', 'BOLA DE FERRO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_CELEBI_categoryName', 'VIAGEM', 'VIAGEM NO TEMPO', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_CHIMECHO_categoryName', 'SINO VENTO', 'SINO DE VENTO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_CLAYDOL_categoryName', 'BONECO', 'BONECO DE BARRO', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_CLEFFA_categoryName', 'ESTRELA', 'FORMA DE ESTRELA', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_CROCONAW_categoryName', 'MANDIBULA', 'MANDIBULA GRANDE', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_CYNDAQUIL_categoryName', 'RATO FOGO', 'RATO DE FOGO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_DEWGONG_categoryName', 'LEAO MAR', 'LEAO-MARINHO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_DITTO_categoryName', 'TRANSFORMA', 'TRANSFORMACAO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_DUNSPARCE_categoryName', 'COBRA TERRA', 'COBRA TERRESTRE', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_DUSTOX_categoryName', 'MARIPOSA', 'MARIPOSA VENENOSA', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_EXPLOUD_categoryName', 'BARULHO', 'BARULHO ALTO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_FARFETCHD_categoryName', 'PATO', 'PATO SELVAGEM', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_FERALIGATR_categoryName', 'MANDIBULA', 'MANDIBULA GRANDE', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_FORRETRESS_categoryName', 'LAGARTA', 'LAGARTA ENSACADA', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_GIRAFARIG_categoryName', 'PESCOCO', 'PESCOCO LONGO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_GLIGAR_categoryName', 'ESCORPIAO', 'ESCORPIAO VOADOR', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_GOLDEEN_categoryName', 'DOURADO', 'PEIXE DOURADO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_GROVYLE_categoryName', 'LAGARTIXA', 'LAGARTO DA MATA', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_HARIYAMA_categoryName', 'GOLPE BRACO', 'GOLPE DE BRACO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_HERACROSS_categoryName', 'CHIFRE', 'CHIFRE UNICO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_HITMONTOP_categoryName', 'PARADA MAO', 'PARADA DE MAO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_HOPPIP_categoryName', 'ALGODAO', 'ERVA-ALGODAO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_HUNTAIL_categoryName', 'MAR FUNDO', 'MAR PROFUNDO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_JYNX_categoryName', 'HUMANA', 'FORMA HUMANA', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_KECLEON_categoryName', 'TROCA COR', 'TROCA DE COR', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_KOFFING_categoryName', 'GAS TOXICO', 'GAS VENENOSO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_KRABBY_categoryName', 'CARANGUEJO', 'CARANGUEJO DE RIO', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_KYOGRE_categoryName', 'BACIA MAR', 'BACIA MARITIMA', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_LAIRON_categoryName', 'ARMADURA', 'ARMADURA DE FERRO', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_LARVITAR_categoryName', 'PELE PEDRA', 'PELE DE PEDRA', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_LEDIAN_categoryName', 'ESTRELAS', 'CINCO ESTRELAS', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_LEDYBA_categoryName', 'ESTRELAS', 'CINCO ESTRELAS', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_LILEEP_categoryName', 'LIRIO MAR', 'LIRIO DO MAR', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_LOTAD_categoryName', 'AQUATICA', 'ERVA AQUATICA', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MANKEY_categoryName', 'MACACO', 'MACACO-PORCO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MARILL_categoryName', 'RATO AQUA', 'RATO AQUATICO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MAROWAK_categoryName', 'GUARDIAO', 'GUARDIAO DE OSSOS', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MARSHTOMP_categoryName', 'PEIXE LAMA', 'PEIXE-DA-LAMA', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MASQUERAIN_categoryName', 'OLHO', 'GLOBO OCULAR', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MEOWTH_categoryName', 'GATO GARRA', 'GATO ARRANHADOR', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_METAGROSS_categoryName', 'PERNA FERRO', 'PERNA DE FERRO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_METANG_categoryName', 'GARRA FERRO', 'GARRA DE FERRO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MEW_categoryName', 'ESPECIE', 'NOVA ESPECIE', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MILTANK_categoryName', 'LEITEIRA', 'VACA LEITEIRA', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MUDKIP_categoryName', 'PEIXE LAMA', 'PEIXE-DA-LAMA', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_NIDORAN_F_categoryName', 'ESPINHO', 'ESPINHO VENENOSO', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_NIDORAN_M_categoryName', 'ESPINHO', 'ESPINHO VENENOSO', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_NIDORINA_categoryName', 'ESPINHO', 'ESPINHO VENENOSO', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_NIDORINO_categoryName', 'ESPINHO', 'ESPINHO VENENOSO', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_NONE_categoryName', 'INDEFINIDO', 'DESCONHECIDO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_ONIX_categoryName', 'COBRA PEDRA', 'COBRA DE PEDRA', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_PELIPPER_categoryName', 'AVE AQUA', 'AVE AQUATICA', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_PERSIAN_categoryName', 'ELEGANTE', 'GATO ELEGANTE', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_PINECO_categoryName', 'LAGARTA', 'LAGARTA ENSACADA', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_PINSIR_categoryName', 'BESOURO', 'BESOURO-CERVO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_PONYTA_categoryName', 'CAVALO FOGO', 'CAVALO DE FOGO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_QUAGSIRE_categoryName', 'PEIXE AQUA', 'PEIXE AQUATICO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_REGIROCK_categoryName', 'PICO PEDRA', 'PICO DE PEDRA', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SEALEO_categoryName', 'ROLA BOLA', 'BOLA ROLANTE', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SEEL_categoryName', 'LEAO MAR', 'LEAO-MARINHO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SEVIPER_categoryName', 'COBRA PRESA', 'COBRA DE PRESAS', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SKARMORY_categoryName', 'AVE ARMADA', 'AVE BLINDADA', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SLOWBRO_categoryName', 'CARANGUEJO', 'CARANGUEJO EREMITA', 19, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SNEASEL_categoryName', 'AFIADA', 'GARRA AFIADA', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SNORUNT_categoryName', 'CHAPEU NEVE', 'CHAPEU DE NEVE', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SPINDA_categoryName', 'MANCHADO', 'PANDA MANCHADO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SQUIRTLE_categoryName', 'TARTARUGA', 'TARTARUGUINHA', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_STANTLER_categoryName', 'CHIFRE', 'CHIFRE GRANDE', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_STEELIX_categoryName', 'COBRA FERRO', 'COBRA DE FERRO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SURSKIT_categoryName', 'PATINADOR', 'PATINADOR DE LAGO', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SWABLU_categoryName', 'PASSARO', 'PASSARO DE ALGODAO', 19, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SWALOT_categoryName', 'BOLSA', 'BOLSA VENENOSA', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_TAILLOW_categoryName', 'ANDORINHA', 'ANDORINHA PEQUENA', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_TAUROS_categoryName', 'TOURO', 'TOURO SELVAGEM', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_TOGEPI_categoryName', 'ESPINHOS', 'BOLA DE ESPINHOS', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_VAPOREON_categoryName', 'BOLHAS', 'JATO DE BOLHAS', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_VENOMOTH_categoryName', 'MARIPOSA', 'MARIPOSA VENENOSA', 18, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_VIGOROTH_categoryName', 'MACACO', 'MACACO SELVAGEM', 16, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_WAILORD_categoryName', 'BALEIA', 'BALEIA FLUTUANTE', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_WEEDLE_categoryName', 'INSETO', 'INSETO PELUDO', 14, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_WEEZING_categoryName', 'GAS TOXICO', 'GAS VENENOSO', 13, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_WOOPER_categoryName', 'PEIXE AGUA', 'PEIXE AQUATICO', 15, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_YANMA_categoryName', 'ASA CLARA', 'ASA TRANSPARENTE', 17, 12),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_ZIGZAGOON_categoryName', 'GUAXINIM', 'GUAXINIM PEQUENO', 17, 12),
]

def main() -> int:
    ap = argparse.ArgumentParser(
        description="Apply v1.5 text-review corrections (CORRIGIDO rows) to the pt-BR TSV."
    )
    ap.add_argument("--tsv", type=Path, default=None,
                    help="translations TSV (default: beside this script)")
    ap.add_argument("--dry-run", action="store_true",
                    help="Report what would change without writing.")
    args = ap.parse_args()

    tsv_path = args.tsv or (Path(__file__).resolve().parent / "translations_ptbr_full.tsv")
    if not tsv_path.is_file():
        print(f"[ERRO] TSV nao encontrado: {tsv_path}", file=sys.stderr)
        return 1

    raw = tsv_path.read_bytes()
    text = raw.decode("utf-8")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    index = {}
    for i, line in enumerate(lines):
        parts = line.split("\t")
        if len(parts) != 5:
            print(f"[ERRO] linha {i + 1} do TSV tem {len(parts)} campos (esperado 5).", file=sys.stderr)
            return 1
        key = (parts[0], parts[1])
        if key in index:
            print(f"[ERRO] chave duplicada no TSV: {key}.", file=sys.stderr)
            return 1
        index[key] = i

    applied = 0
    skipped = 0
    pending = []  # (line_idx, new_line)
    for arquivo, ident, old_pt, new_pt in CORRECTIONS:
        key = (arquivo, ident)
        if key not in index:
            print(f"[ERRO] correcao sem linha no TSV: {key}.", file=sys.stderr)
            return 1
        parts = lines[index[key]].split("\t")
        en_text = parts[2]
        old_toks = CTRL_RE.findall(old_pt)
        new_toks = CTRL_RE.findall(new_pt)
        if [t for t in old_toks if t in HARD_CODES] != [t for t in new_toks if t in HARD_CODES]:
            print(f"[ERRO] codigos de controle rigidos divergem na correcao: {key}.", file=sys.stderr)
            return 1
        if arquivo == ITEM_DESCRIPTIONS_FILE:
            if new_toks.count("\\n") > 2:
                print(f"[ERRO] descricao de item com mais de 2 quebras de linha: {key}.", file=sys.stderr)
                return 1
        elif new_toks.count("\\n") > old_toks.count("\\n"):
            print(f"[ERRO] numero de quebras de linha aumentou na correcao: {key}.", file=sys.stderr)
            return 1
        added = {t for t in new_toks if t.startswith("{")} - {t for t in old_toks if t.startswith("{")}
        removed = {t for t in old_toks if t.startswith("{")} - {t for t in new_toks if t.startswith("{")}
        for t in added:
            if t not in en_text:
                print(f"[ERRO] token {t} adicionado nao existe no ingles: {key}.", file=sys.stderr)
                return 1
        for t in removed:
            if t in en_text:
                print(f"[ERRO] token {t} removido existe no ingles: {key}.", file=sys.stderr)
                return 1
        if any(ord(c) > 127 for c in new_pt):
            print(f"[ERRO] texto revisado com acento/nao-ASCII: {key}.", file=sys.stderr)
            return 1
        i = index[key]
        cur = parts[3]
        if cur == new_pt:
            skipped += 1
        elif cur == old_pt:
            parts[3] = new_pt
            pending.append((i, "\t".join(parts)))
            applied += 1
        else:
            print(f"[ERRO] portugues atual inesperado em {key}:", file=sys.stderr)
            print(f"  TSV:      {cur!r}", file=sys.stderr)
            print(f"  esperado: {old_pt!r}", file=sys.stderr)
            return 1

    # Excluded rows: the TSV must still hold the kept (short) text, never
    # the over-long revised form.
    excluded_ok = 0
    for arquivo, ident, kept_pt, over_pt, need, limit in EXCLUDED_OVERLIMIT:
        key = (arquivo, ident)
        if key not in index:
            print(f"[ERRO] linha excluida sem entrada no TSV: {key}.", file=sys.stderr)
            return 1
        cur = lines[index[key]].split("\t")[3]
        if cur == over_pt:
            print(f"[ERRO] {key}: TSV contem a forma longa ({need} bytes > {limit}) "
                  f"que nao cabe em categoryName[{limit}].", file=sys.stderr)
            return 1
        if cur != kept_pt:
            print(f"[ERRO] {key}: portugues atual inesperado: {cur!r} (esperado {kept_pt!r}).", file=sys.stderr)
            return 1
        excluded_ok += 1

    if args.dry_run:
        print(f"[DRY-RUN] {applied} correcoes seriam aplicadas, {skipped} ja aplicadas (SKIP), "
              f"{excluded_ok} excluidas verificadas (limite de campo).")
        return 0
    for i, new_line in pending:
        lines[i] = new_line
    out = "\n".join(lines) + "\n"
    if out.encode("utf-8") == raw and applied:
        print("[ERRO] inconsistencia interna: mudancas pendentes mas bytes iguais.", file=sys.stderr)
        return 1
    tsv_path.write_bytes(out.encode("utf-8"))
    print(f"[OK] {applied} correcoes aplicadas, {skipped} ja aplicadas (SKIP), "
          f"{excluded_ok} excluidas verificadas (limite de campo), "
          f"total {len(CORRECTIONS)}; TSV com {len(lines)} linhas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
