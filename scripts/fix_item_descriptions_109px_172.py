#!/usr/bin/env python3
r"""Fix 1.7.2: reescreve as 265 descricoes de itens restantes que estouram
a janela de descricao da loja e da Mochila.

Causa raiz (medida, varredura completa no fix M-01)
---------------------------------------------------
A janela ``WIN_ITEM_DESCRIPTION`` (``src/shop.c:283-290``) tem 14 tiles =
112 px e o texto e impresso em x=3 com ``FONT_NORMAL`` — **109 px uteis**,
no maximo 3 linhas. A Mochila usa janela identica (``src/item_menu.c:
430-437``) e corta igual. O impressor nao quebra linha sozinho: o glifo
e cortado na borda. As 40 pedras Mega foram corrigidas no fix M-01
(marcador ``EDU_MEGA_STONE_DESCRIPTIONS_172``); esta varredura achou
**265 outras descricoes (589 linhas) tambem acima de 109 px** — quase
todas as descricoes traduzidas (item 10) estouram, porque o ingles
original cabe em ~18 caracteres por linha e a traducao ficou mais
longa. Exemplos antes: Master Ball linha 1 = 156 px, Revive linha 2 =
167 px, Ultra Ball linha 5 = 153 px. Prova da regua: no pin vanilla
(``ff218fc``, 312 descricoes) a mesma varredura da **0 linhas acima de
109 px** (pior: 102 px).

Nota sobre a contagem: o relatorio do M-01 citou 576 linhas; a contagem
correta e 589. A diferenca sao as 16 ocorrencias do macro ``{POKEBLOCK}``
(o scan do M-01 media o placeholder como vazio; o valor certo e 35 px:
5 glifos especiais, codigos 0x55-0x59 do ``charmap.txt``) e 1 linha com
apostrofo (``FARFETCH'D``). O numero de descricoes e o mesmo: 265.

O que muda
----------
``src/data/text/item_descriptions.h``: as 265 descricoes passam a textos
novos em pt-BR sem acentos, com no maximo 3 linhas e no maximo 109 px
por linha (a mais larga ficou em 108 px, 1 px de margem — igual a
margem do template do Jim no M-01). O sentido de cada descricao foi
preservado; onde nao cabia, o texto foi encurtado (ex.: o preambulo
"Um item para um POKEMON segurar." de 123 px virou "Item para
segurar.") e as linhas foram re-quebradas. Nada mais muda: nenhuma
outra descricao (as 40 pedras Mega e as 48 que ja estavam certas nao
sao tocadas), nenhum ``.c``. Uma linha de marcador (comentario) e
inserida antes da primeira descricao reescrita.

Regua (igual a do M-01, validada reproduzindo 7/7 dos numeros do Jim)
----------------------------------------------------------------------
Larguras de glifo da arvore: ``gFontNormalLatinGlyphWidths`` de
``src/fonts.c`` + ``charmap.txt`` (soma das larguras dos glifos, mesma
conta do impressor de ``FONT_NORMAL``). Dois casos especiais, medidos
na arvore: ``{POKEBLOCK}`` e um macro do ``charmap.txt`` que vira 5
glifos especiais (0x55-0x59) = 35 px — nao 9 letras (54 px) nem vazio;
o apostrofo ASCII (``FARFETCH'D``) esta no charmap como ``'\\'' = B4``.
O script mede os 265 textos novos em tempo de execucao e aborta se
qualquer linha passar de 109 px ou qualquer descricao passar de 3
linhas; depois de reescrever, varre TODO o arquivo e aborta se restar
qualquer linha acima de 109 px ou qualquer descricao com mais de 3
linhas.

Precondicoes (tudo verificado antes de escrever qualquer byte)
--------------------------------------------------------------
- O arquivo existe, e UTF-8, LF (sem CRLF).
- O fix M-01 ja esta aplicado (marcador ``EDU_MEGA_STONE_DESCRIPTIONS_172``
  presente 1x + as 40 descricoes das pedras Mega no texto novo) — este
  fix vem depois do M-01 na cadeia; sem ele, aborta.
- As 265 descricoes estao no estado antigo esperado (conferido pelo
  sha256 do span exato de cada uma) — ou: o fix ja esta aplicado
  (marcador presente + 265 descricoes novas; segunda execucao imprime
  SKIP e sai 0).
- ``charmap.txt`` e ``src/fonts.c`` existem na arvore (sem eles, nao
  ha como medir — aborta).
- Estado parcial (algumas novas, outras antigas) aborta sem escrever.

Uso: fix_item_descriptions_109px_172.py [--check | --dry-run] --repo <repo>
  --check:   exit 0 se aplicado, exit 1 se pendente (nao escreve).
  --dry-run: imprime o resumo antes/depois e sai 0 sem modificar nada.
  Segunda execucao: imprime SKIP e sai 0 sem mudar nada.
  Posicao na cadeia: 1.7.2, depois do fix M-01, antes do Compile.
  Nao gera BPS, nao sobe nada.
"""

import argparse
import hashlib
import re
import sys

MARKER = "EDU_ITEM_DESCRIPTIONS_109PX_172"
MEGA_MARKER = "EDU_MEGA_STONE_DESCRIPTIONS_172"
DESC_REL = "src/data/text/item_descriptions.h"
CHARMAP_REL = "charmap.txt"
FONTS_REL = "src/fonts.c"
MAX_PX = 109
MAX_LINES = 3

# Texto novo das 40 pedras Mega (fix M-01): tem que estar aplicado
# antes deste fix; conferido aqui, nunca reescrito.
MEGA_NEW_TEXT_C = "Uma Mega Stone que\\npermite megaevoluir\\nem batalha."
MEGA_NEW_RE = re.compile(
    r'^static const u8 (s\w+Desc)\[\] = _\("Uma Mega Stone que\\n'
    r'permite megaevoluir\\nem batalha\."\);$',
    re.M)
MEGA_IDENTS = [
    "sBlazikeniteDesc", "sVenusauriteDesc", "sCharizarditeXDesc",
    "sCharizarditeYDesc", "sBlastoisiniteDesc", "sBeedrilliteDesc",
    "sPidgeotiteDesc", "sAlakaziteDesc", "sSlowbroniteDesc",
    "sGengariteDesc", "sKangaskhaniteDesc", "sPinsiriteDesc",
    "sGyaradositeDesc", "sAerodactyliteDesc", "sMewtwoniteXDesc",
    "sMewtwoniteYDesc", "sAmpharositeDesc", "sSteelixiteDesc",
    "sScizoriteDesc", "sHeracroniteDesc", "sHoundoominiteDesc",
    "sTyranitariteDesc", "sSceptiliteDesc", "sSwampertiteDesc",
    "sGardevoiriteDesc", "sSableyniteDesc", "sMawiliteDesc",
    "sAggroniteDesc", "sMedichamiteDesc", "sManectiteDesc",
    "sSharpedoniteDesc", "sCameruptiteDesc", "sAltarianiteDesc",
    "sBanettiteDesc", "sAbsoliteDesc", "sGlalititeDesc",
    "sSalamenciteDesc", "sMetagrossiteDesc", "sLatiasiteDesc",
    "sLatiositeDesc",
]

# Textos novos: identificador -> linhas (pt-BR sem acentos, <= 3 linhas,
# <= 109 px por linha, medidos em tempo de execucao com a tabela da arvore).
NEW_TEXTS = NEW_TEXTS = {'sAcroBikeDesc': ['Bicicleta ideal para', 'saltos e empinadas.'], 'sAguavBerryDesc': ['Segurada, restaura', 'PS, mas pode causar', 'confusao.'], 'sAmuletCoinDesc': ['Dobra o dinheiro se', 'o POKEMON segurar e', 'lutar.'], 'sApicotBerryDesc': ['Segurada, aumenta a', 'DEF. ESP. em', 'momento de aperto.'], 'sAspearBerryDesc': ['Segurada, tira o', 'congelamento em', 'batalha.'], 'sAuroraTicketDesc': ['Bilhete de navio', 'para BIRTH ISLAND.'], 'sAwakeningDesc': ['Spray que acorda', 'um POKEMON', 'adormecido.'], 'sBasementKeyDesc': ['Chave de NOVA', 'MAUVILLE, sob a', 'CIDADE DE MAUVILLE.'], 'sBeadMailDesc': ['CARTA com desenho', 'do POKEMON que a', 'estiver segurando.'], 'sBelueBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo fofo.'], 'sBerryJuiceDesc': ['Suco 100% natural.', 'Restaura 20 PS de', 'um POKEMON.'], 'sBerryPouchDesc': ['Recipiente pratico', 'para guardar FRUTAS.'], 'sBicycleDesc': ['Bicicleta que deixa', 'voce mais rapido que', 'os TENIS DE CORRIDA.'], 'sBigMushroomDesc': ['Cogumelo grande e', 'raro. Popular entre', 'certas pessoas.'], 'sBigPearlDesc': ['Perola grande e bela.', 'Pode ser vendida', 'por um preco alto.'], 'sBikeVoucherDesc': ['Vale trocavel por', 'uma bicicleta na', 'LOJA DE BICICLETAS.'], 'sBlackBeltDesc': ['Item para segurar.', 'Cinto que fortalece', 'o tipo LUTADOR.'], 'sBlackFluteDesc': ['Flauta preta. Faz', 'POKEMON selvagens', 'aparecerem menos.'], 'sBlackGlassesDesc': ['Item para segurar.', 'Fortalece golpes do', 'tipo DARK.'], 'sBlueFluteDesc': ['Flauta azul que', 'acorda um POKEMON', 'adormecido.'], 'sBlueOrbDesc': ['Orbe azul. Dizem que', 'tem um poder antigo', 'e incrivel.'], 'sBlueScarfDesc': ['Item para segurar.', 'Sobe a BELEZA em', 'CONCURSOS.'], 'sBlueShardDesc': ['Fragmento antigo.', 'Pode ser vendido', 'por pouco.'], 'sBlukBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo fofo.'], 'sBrickPieceDesc': ['Pedaco de tijolo de', 'um predio antigo.'], 'sBrightPowderDesc': ['Item para segurar.', 'Brilha para reduzir', 'a precisao.'], 'sBurnHealDesc': ['Spray que cura', 'queimadura de um', 'POKEMON.'], 'sCalciumDesc': ['Bebida nutritiva.', 'Aumenta o ATQ. ESP.', 'base de um POKEMON.'], 'sCarbosDesc': ['Bebida nutritiva.', 'Aumenta a VELOCID.', 'base de um POKEMON.'], 'sCardKeyDesc': ['Chave-cartao usada', 'nas portas do', 'escritorio da SILPH.'], 'sCharcoalDesc': ['Item para segurar.', 'Carvao que sobe o', 'tipo FOGO.'], 'sCheriBerryDesc': ['Segurada, cura a', 'paralisia em', 'batalha.'], 'sChestoBerryDesc': ['Segurada, acorda o', 'POKEMON em batalha.'], 'sChoiceBandDesc': ['Item para segurar.', 'Fortalece um golpe.', 'So um golpe e usado.'], 'sClawFossilDesc': ['Fossil de POKEMON', 'antigo do fundo', 'do mar.'], 'sCleanseTagDesc': ['Item para segurar.', 'Afasta selvagens se', 'for o 1o da equipe.'], 'sCoinCaseDesc': ['Estojo para ate', '9.999 FICHAS.'], 'sContestPassDesc': ['Passe para os', 'CONCURSOS POKEMON.', 'Tem fita de premio.'], 'sCornnBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo fofo.'], 'sDeepSeaScaleDesc': ['Item de CLAMPERL.', 'Sobe a DEF. ESP.'], 'sDeepSeaToothDesc': ['Item de CLAMPERL.', 'Sobe o ATQ. ESP.'], 'sDevonGoodsDesc': ['Pacote com peca da', 'CORPORACAO DEVON.'], 'sDevonScopeDesc': ['Visor que mostra', 'POKEMON invisiveis.', 'Feito pela DEVON.'], 'sDexNavDesc': ['Aparelho que acha', 'POKEMON selvagens', 'por perto.'], 'sDireHitDesc': ['Aumenta a chance de', 'acerto critico em', 'batalha.'], 'sDiveBallDesc': ['BOLA eficaz contra', 'POKEMON do fundo', 'do mar.'], 'sDomeFossilDesc': ['Fragmento da concha', 'de um POKEMON', 'marinho antigo.'], 'sDragonFangDesc': ['Item para segurar.', 'Presa que fortalece', 'o tipo DRAGAO.'], 'sDragonScaleDesc': ['Escama resistente.', 'Um POKEMON DRAGAO', 'pode segura-la.'], 'sDreamMailDesc': ['CARTA com desenho', 'do POKEMON que a', 'estiver segurando.'], 'sDurinBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sElixirDesc': ['Restaura 10 PP de', 'todos os golpes de', 'um POKEMON.'], 'sEnergyPowderDesc': ['Po amargo que', 'restaura 50 PS de', 'um POKEMON.'], 'sEnergyRootDesc': ['Raiz amarga que', 'restaura 200 PS de', 'um POKEMON.'], 'sEnigmaBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sEonTicketDesc': ['Bilhete para viajar', 'de balsa a uma ilha', 'distante ao sul.'], 'sEscapeRopeDesc': ['Corda longa. Use', 'para escapar de uma', 'caverna na hora.'], 'sEtherDesc': ['Restaura 10 PP de', 'um movimento de', 'um POKEMON.'], 'sEverstoneDesc': ['Item para segurar.', 'Impede a evolucao', 'do POKEMON.'], 'sExpShareDesc': ['Item para segurar.', 'Da EXP a quem segura', 'mesmo sem lutar.'], 'sFabMailDesc': ['CARTA extravagante', 'e linda. Para um', 'POKEMON segurar.'], 'sFameCheckerDesc': ['Aparelho que mostra', 'o que voce ouviu e', 'viu de famosos.'], 'sFigyBerryDesc': ['Segurada, restaura', 'PS, mas pode causar', 'confusao.'], 'sFireStoneDesc': ['Pedra que evolui', 'certas especies.', 'De cor laranja.'], 'sFluffyTailDesc': ['Item para fugir de', 'batalha contra um', 'POKEMON selvagem.'], 'sFocusBandDesc': ['Item para segurar.', 'As vezes resiste com', 'so 1 PS.'], 'sFreshWaterDesc': ['Agua mineral que', 'restaura 50 PS de', 'um POKEMON.'], 'sFullHealDesc': ['Spray que cura', 'todos os problemas', 'de status.'], 'sFullRestoreDesc': ['Restaura todos os', 'PS e cura qualquer', 'problema de status.'], 'sGanlonBerryDesc': ['Segurada, aumenta a', 'DEFESA em momento', 'de aperto.'], 'sGlitterMailDesc': ['CARTA com estampa', 'fofa de PIKACHU.', 'Para um POKEMON.'], 'sGoGogglesDesc': ['Oculos de protecao.', 'Atravessam ate', 'tempestade de areia.'], 'sGoldTeethDesc': ['Dentadura perdida', 'do DIRETOR da ZONA', 'DE SAFARI. Sorriso!'], 'sGoodRodDesc': ['Vara boa de pesca.', 'Pesque POKEMON onde', 'houver agua.'], 'sGreatBallDesc': ['Uma boa BOLA.', 'Captura melhor', 'que a POKE BOLA.'], 'sGreenScarfDesc': ['Item para segurar.', 'Sobe a INTELIGENCIA', 'em CONCURSOS.'], 'sGreenShardDesc': ['Fragmento antigo.', 'Pode ser vendido', 'por pouco.'], 'sGrepaBerryDesc': ['Deixa mais amigavel,', 'mas reduz a DEF. ESP.', 'base do POKEMON.'], 'sGuardSpecDesc': ['Impede a queda de', 'atributos da equipe', 'por 5 turnos.'], 'sHM06Desc': ['Esmaga pedras e', 'pode reduzir a', 'DEFESA.'], 'sHM08Desc': ['Mergulha e ataca no', 'turno seguinte.'], 'sHPUpDesc': ['Bebida nutritiva.', 'Aumenta os PS base', 'de um POKEMON.'], 'sHarborMailDesc': ['CARTA com estampa', 'fofa de WINGULL.', 'Para um POKEMON.'], 'sHardStoneDesc': ['Item para segurar.', 'Pedra que fortalece', 'o tipo PEDRA.'], 'sHealPowderDesc': ['Po amargo que cura', 'todos os problemas', 'de status.'], 'sHeartScaleDesc': ['Escama rara em forma', 'de coracao. Brilha', 'como o arco-iris.'], 'sHelixFossilDesc': ['Fossil de POKEMON', 'antigo do fundo do', 'mar. Parece concha.'], 'sHondewBerryDesc': ['Deixa mais amigavel,', 'mas reduz o ATQ. ESP.', 'base do POKEMON.'], 'sHyperPotionDesc': ['Spray que restaura', '200 PS de um', 'POKEMON.'], 'sIapapaBerryDesc': ['Segurada, restaura', 'PS, mas pode causar', 'confusao.'], 'sIceHealDesc': ['Spray que tira o', 'congelamento de um', 'POKEMON.'], 'sIronDesc': ['Bebida nutritiva.', 'Aumenta a DEFESA', 'base de um POKEMON.'], 'sItemfinderDesc': ['Aparelho que acha', 'itens escondidos', 'por perto.'], 'sKelpsyBerryDesc': ['Deixa mais amigavel,', 'mas reduz o ATAQUE', 'base do POKEMON.'], 'sKingsRockDesc': ['Item para segurar.', 'Pode fazer o rival', 'recuar se atingido.'], 'sLansatBerryDesc': ['Segurada, aumenta a', 'chance de critico em', 'momento de aperto.'], 'sLavaCookieDesc': ['Doce local que cura', 'todos os problemas', 'de status.'], 'sLaxIncenseDesc': ['Item para segurar.', 'Seu aroma reduz a', 'PRECISAO do rival.'], 'sLeafStoneDesc': ['Pedra que evolui', 'certas especies.', 'Tem padrao de folha.'], 'sLeftoversDesc': ['Item para segurar.', 'Restaura PS aos', 'poucos em batalha.'], 'sLemonadeDesc': ['Bebida bem doce.', 'Restaura 80 PS de', 'um POKEMON.'], 'sLeppaBerryDesc': ['Segurada, restaura', '10 PP em batalha.'], 'sLetterDesc': ['Carta para STEVEN,', 'do PRESIDENTE da', 'CORPORACAO DEVON.'], 'sLiechiBerryDesc': ['Segurada, aumenta o', 'ATAQUE em momento', 'de aflicao.'], 'sLiftKeyDesc': ['Chave do elevador', 'do ESCONDERIJO', 'da EQUIPE ROCKET.'], 'sLightBallDesc': ['Orbe de PIKACHU.', 'Aumenta o ATQ. ESP.', 'Da choque ao tocar.'], 'sLuckyEggDesc': ['Item para segurar.', 'Ovo que da EXP extra', 'em batalha.'], 'sLuckyPunchDesc': ['Luva de CHANSEY.', 'Aumenta o critico', 'de CHANSEY.'], 'sLumBerryDesc': ['Segurada, cura', 'qualquer problema', 'em batalha.'], 'sLuxuryBallDesc': ['BOLA confortavel.', 'Deixa o POKEMON', 'amigo mais rapido.'], 'sMachBikeDesc': ['Bicicleta esportiva.', 'Duas vezes mais', 'rapida que andar.'], 'sMachoBraceDesc': ['Item para segurar.', 'Aumenta os EVs, mas', 'reduz a VELOCID.'], 'sMagmaEmblemDesc': ['Medalhao do simbolo', 'da EQUIPE MAGMA.'], 'sMagnetDesc': ['Item para segurar.', 'Ima que fortalece o', 'tipo ELETRICO.'], 'sMagoBerryDesc': ['Segurada, restaura', 'PS, mas pode causar', 'confusao.'], 'sMagostBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sMasterBallDesc': ['A melhor BOLA.', 'Captura qualquer', 'POKEMON sem falhar.'], 'sMaxElixirDesc': ['Restaura todos os', 'PP de todos os', 'golpes de POKEMON.'], 'sMaxEtherDesc': ['Restaura todos os', 'PP de um movimento', 'de um POKEMON.'], 'sMaxPotionDesc': ['Spray que restaura', 'todos os PS de', 'um POKEMON.'], 'sMaxRepelDesc': ['Afasta POKEMON', 'fracos por 250', 'passos.'], 'sMaxReviveDesc': ['Reanima um POKEMON', 'desmaiado com', 'todos os PS.'], 'sMechMailDesc': ['CARTA com estampa', 'fofa de MAGNEMITE.', 'Para um POKEMON.'], 'sMentalHerbDesc': ['Item para segurar.', 'Livra da paixao.', 'Uso unico.'], 'sMetalCoatDesc': ['Item para segurar.', 'Revestimento que', 'fortalece tipo ACO.'], 'sMetalPowderDesc': ['Po fino para DITTO.', 'Aumenta a DEFESA', 'de DITTO.'], 'sMeteoriteDesc': ['Meteorito achado em', 'METEOR FALLS.'], 'sMiracleSeedDesc': ['Item para segurar.', 'Semente que sobe o', 'tipo PLANTA.'], 'sMoomooMilkDesc': ['Leite nutritivo.', 'Restaura 100 PS de', 'um POKEMON.'], 'sMoonStoneDesc': ['Pedra que evolui', 'certas especies.', 'Preta como a noite.'], 'sMysticTicketDesc': ['Bilhete de navio', 'para NAVEL ROCK.'], 'sMysticWaterDesc': ['Item para segurar.', 'Joia que fortalece o', 'tipo AGUA.'], 'sNanabBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sNestBallDesc': ['BOLA eficaz contra', 'POKEMON fracos.'], 'sNetBallDesc': ['BOLA eficaz contra', 'POKEMON de AGUA', 'e INSETO.'], 'sNeverMeltIceDesc': ['Item para segurar.', 'Fortalece golpes do', 'tipo ICE.'], 'sNomelBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sNuggetDesc': ['Pepita de ouro puro.', 'Brilho lustroso.', 'Vende-se por muito.'], 'sOaksParcelDesc': ['Pacote para o PROF.', 'CARVALHO, da LOJA', 'de VIRIDIAN.'], 'sOldAmberDesc': ['Ambar com genes de', 'um POKEMON antigo.', 'Avermelhado.'], 'sOldRodDesc': ['Vara velha de pesca.', 'Pesque POKEMON onde', 'houver agua.'], 'sOldSeaMapDesc': ['Mapa do mar apagado.', 'Mostra o caminho', 'para uma ilha.'], 'sOranBerryDesc': ['Segurada, restaura', '10 PS em batalha.'], 'sOrangeMailDesc': ['CARTA com estampa', 'fofa de ZIGZAGOON.', 'Para um POKEMON.'], 'sPPMaxDesc': ['Aumenta os PP do', 'golpe de um POKEMON', 'ao maximo.'], 'sPPUpDesc': ['Aumenta um pouco os', 'PP maximos do golpe', 'de um POKEMON.'], 'sPamtreBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sPearlDesc': ['Perola pequena e', 'prateada. Pode ser', 'vendida por pouco.'], 'sPechaBerryDesc': ['Segurada, cura o', 'envenenamento em', 'batalha.'], 'sPersimBerryDesc': ['Segurada, cura a', 'confusao em', 'batalha.'], 'sPetayaBerryDesc': ['Segurada, aumenta o', 'ATQ. ESP. em', 'momento de aperto.'], 'sPinapBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sPinkScarfDesc': ['Item para segurar.', 'Sobe a GRACIOSIDADE', 'em CONCURSOS.'], 'sPoisonBarbDesc': ['Item para segurar.', 'Farpa que fortalece', 'o tipo VENENO.'], 'sPokeBallDesc': ['BOLA para capturar', 'POKEMON selvagens.', 'Em forma de capsula.'], 'sPokeDollDesc': ['Boneco para fugir', 'de batalha contra', 'POKEMON selvagem.'], 'sPokeFluteDesc': ['Flauta que acorda', 'qualquer POKEMON.', 'Tem um som bom.'], 'sPokeblockCaseDesc': ['Caixa para guardar', '{POKEBLOCK}S feitos', 'no BERRY BLENDER.'], 'sPomegBerryDesc': ['Pode virar po. Serve', 'como ingrediente em', 'remedios.'], 'sPotionDesc': ['Spray que restaura', '20 PS de um', 'POKEMON.'], 'sPowderJarDesc': ['Frasco para PO de', 'FRUTA do TRITURADOR', 'de FRUTAS.'], 'sPremierBallDesc': ['BOLA rara feita', 'para comemorar', 'um evento.'], 'sProteinDesc': ['Bebida nutritiva.', 'Aumenta o ATAQUE', 'base de um POKEMON.'], 'sQualotBerryDesc': ['Deixa mais amigavel,', 'mas reduz a DEFESA', 'base do POKEMON.'], 'sQuickClawDesc': ['Item para segurar.', 'Garra leve. As vezes', 'ataca primeiro.'], 'sRabutaBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sRainbowPassDesc': ['Passe de balsa entre', 'VERMILION e ILHAS', 'SETII. Tem arco-iris.'], 'sRareCandyDesc': ['Doce cheio de', 'energia. Aumenta o', 'nivel de um POKEMON.'], 'sRawstBerryDesc': ['Segurada, cura a', 'queimadura em', 'batalha.'], 'sRazzBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sRedFluteDesc': ['Flauta vermelha que', 'livra um POKEMON', 'da atracao.'], 'sRedOrbDesc': ['Orbe vermelho.', 'Dizem que tem um', 'poder antigo.'], 'sRedScarfDesc': ['Item para segurar.', 'Sobe o ESTILO em', 'CONCURSOS.'], 'sRedShardDesc': ['Fragmento antigo.', 'Pode ser vendido', 'por pouco.'], 'sRepeatBallDesc': ['BOLA eficaz contra', 'POKEMON ja', 'capturados antes.'], 'sRepelDesc': ['Afasta POKEMON', 'fracos por 100', 'passos.'], 'sRetroMailDesc': ['CARTA com tres', 'POKEMON fofos. Para', 'um POKEMON segurar.'], 'sRevivalHerbDesc': ['Erva amarga que', 'reanima um POKEMON', 'com todos os PS.'], 'sReviveDesc': ['Reanima um POKEMON', 'desmaiado com', 'metade dos PS.'], 'sRootFossilDesc': ['Fossil de POKEMON', 'antigo do fundo', 'do mar.'], 'sRubyDesc': ['Joia vermelha e bela.', 'Simboliza a paixao.'], 'sSacredAshDesc': ['Reanima todos os', 'POKEMON desmaiados', 'com todos os PS.'], 'sSafariBallDesc': ['BOLA especial da', 'ZONA DE SAFARI.', 'Tem camuflagem.'], 'sSalacBerryDesc': ['Segurada, aumenta a', 'VELOCID. em momento', 'de aflicao.'], 'sSapphireDesc': ['Joia azul e bela.', 'Simboliza a', 'honestidade.'], 'sScannerDesc': ['Aparelho que acha', 'vida na agua. Dificil', 'de usar.'], 'sScopeLensDesc': ['Item para segurar.', 'Lente que aumenta o', 'acerto critico.'], 'sSeaIncenseDesc': ['Item para segurar.', 'Fortalece um pouco o', 'tipo AGUA.'], 'sSecretKeyDesc': ['Chave do GINASIO da', 'ILHA DE CINNABAR.', 'Vermelha e decorada.'], 'sShadowMailDesc': ['CARTA com estampa', 'fofa de DUSKULL.', 'Para um POKEMON.'], 'sSharpBeakDesc': ['Item para segurar.', 'Bico que fortalece o', 'tipo VOADOR.'], 'sShellBellDesc': ['Item para segurar.', 'Recupera PS ao', 'atingir o rival.'], 'sShoalSaltDesc': ['Sal puro da CAVERNA', 'CARDUME. E muito', 'salgado.'], 'sShoalShellDesc': ['Concha da CAVERNA', 'CARDUME. Tem listras', 'azuis e brancas.'], 'sSilkScarfDesc': ['Item para segurar.', 'Fortalece golpes do', 'tipo NORMAL.'], 'sSilphScopeDesc': ['Visor que mostra', 'POKEMON invisiveis.', 'Da COMPANHIA SILPH.'], 'sSilverPowderDesc': ['Item para segurar.', 'Fortalece golpes', 'do tipo BUG.'], 'sSitrusBerryDesc': ['Segurada, restaura', '30 PS em batalha.'], 'sSmokeBallDesc': ['Item para segurar.', 'Permite fugir de', 'POKEMON selvagem.'], 'sSodaPopDesc': ['Refrigerante.', 'Restaura 60 PS de', 'um POKEMON.'], 'sSoftSandDesc': ['Item para segurar.', 'Areia que fortalece', 'o tipo TERRA.'], 'sSootSackDesc': ['Saco para guardar', 'cinzas vulcanicas.'], 'sSootheBellDesc': ['Item para segurar.', 'Seu som aumenta a', 'amizade do POKEMON.'], 'sSoulDewDesc': ['Orbe para LATIOS ou', 'LATIAS segurar.', 'Sobe ATQ. e DEF. ESP.'], 'sSpellTagDesc': ['Item para segurar.', 'Talisma que sobe o', 'tipo FANTASMA.'], 'sSpelonBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sStarPieceDesc': ['Fragmento de joia', 'vermelha. Pode ser', 'vendida por muito.'], 'sStardustDesc': ['Areia vermelha e', 'sedosa. Vende-se', 'por um preco alto.'], 'sStarfBerryDesc': ['Segurada, aumenta', 'muito um atributo em', 'momento de aperto.'], 'sStickDesc': ['Talo de alho-poro.', "FARFETCH'D segura.", 'Sobe o critico.'], 'sStorageKeyDesc': ['Chave do armazem do', 'NAVIO ABANDONADO.', 'Velha e fragil.'], 'sSunStoneDesc': ['Pedra que evolui', 'certas especies.', 'Vermelha como o sol.'], 'sSuperPotionDesc': ['Spray que restaura', '50 PS de um', 'POKEMON.'], 'sSuperRepelDesc': ['Afasta POKEMON', 'fracos por 200', 'passos.'], 'sSuperRodDesc': ['Vara otima de pesca.', 'Pesque POKEMON onde', 'houver agua.'], 'sTM05Desc': ['Rugido que faz o', 'inimigo fugir e', 'acabar a luta.'], 'sTM07Desc': ['Granizo que fere', 'todos, menos o', 'tipo ICE.'], 'sTM08Desc': ['Fortalece o corpo e', 'sobe ATTACK e', 'DEFENSE.'], 'sTM09Desc': ['Atira de 2 a 5', 'sementes em serie', 'no inimigo.'], 'sTM10Desc': ['O poder de ataque', 'varia entre os', 'POKEMON.'], 'sTM14Desc': ['Ataque de neve e', 'vento. Pode', 'congelar o rival.'], 'sTM15Desc': ['Poderoso, mas tem', 'que recarregar no', 'proximo turno.'], 'sTM21Desc': ['Quanto menos gostar', 'de voce, mais forte', 'e o golpe.'], 'sTM27Desc': ['Quanto mais gostar', 'de voce, mais forte', 'e o golpe.'], 'sTM30Desc': ['Joga massa escura', 'no inimigo. Pode', 'baixar a SP. DEF.'], 'sTM34Desc': ['Descarga eletrica', 'que nunca erra.'], 'sTM35Desc': ['Jato de fogo que', 'pode queimar o', 'inimigo.'], 'sTM36Desc': ['Arremessa lodo que', 'pode envenenar o', 'inimigo.'], 'sTM37Desc': ['Tempestade de areia', 'que atinge o inimigo', 'por varios turnos.'], 'sTM40Desc': ['Ataque muito rapido', 'que nao pode ser', 'evitado.'], 'sTM42Desc': ['Sobe o ATTACK', 'com problema de', 'status.'], 'sTM44Desc': ['Dorme 2 turnos para', 'recuperar saude e', 'status.'], 'sTM49Desc': ['Rouba os efeitos do', 'golpe que o inimigo', 'vai usar.'], 'sTM50Desc': ['Ataque com forca', 'total, mas reduz', 'muito a SP. ATK.'], 'sTMCaseDesc': ['Estojo de MTs e MOs.', 'Fica nos itens', 'importantes.'], 'sTamatoBerryDesc': ['Deixa mais amigavel,', 'mas reduz a', 'VELOCIDADE base.'], 'sTeaDesc': ['Cha aromatico de uma', 'senhora idosa. Mata', 'a pior sede.'], 'sTeachyTVDesc': ['TV com dicas uteis', 'para TREINADORES', 'iniciantes.'], 'sThickClubDesc': ['Osso para CUBONE ou', 'MAROWAK. Aumenta o', 'ATAQUE.'], 'sTimerBallDesc': ['BOLA que melhora', 'quanto mais a', 'batalha durar.'], 'sTownMapDesc': ['Mapa pratico, sempre', 'a mao. Mostra ate', 'onde voce esta.'], 'sTriPassDesc': ['Passe de balsa entre', 'ILHA UM, DOIS e TRES.', 'Tem tres ilhas.'], 'sTropicMailDesc': ['CARTA com estampa', 'fofa de BELLOSSOM.', 'Para um POKEMON.'], 'sTwistedSpoonDesc': ['Item para segurar.', 'Fortalece golpes do', 'tipo PSYCHIC.'], 'sUltraBallDesc': ['BOLA de alta', 'qualidade. Captura', 'melhor que a GRANDE.'], 'sUpGradeDesc': ['Aparelho com dados.', 'Feito pela SILPH', 'COMPANHIA.'], 'sVSSeekerDesc': ['Acha TREINADORES', 'que querem lutar.', 'Recarrega ao andar.'], 'sWailmerPailDesc': ['Regador pratico.', 'Ajuda FRUTAS em solo', 'macio a crescer.'], 'sWaterStoneDesc': ['Pedra que evolui', 'certas especies.', 'Azul e transparente.'], 'sWatmelBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sWaveMailDesc': ['CARTA com estampa', 'fofa de WAILMER.', 'Para um POKEMON.'], 'sWepearBerryDesc': ['Ingrediente de', '{POKEBLOCK}. Plante', 'em solo macio.'], 'sWhiteFluteDesc': ['Flauta branca. Faz', 'POKEMON selvagens', 'aparecerem mais.'], 'sWhiteHerbDesc': ['Item para segurar.', 'Restaura atributo', 'reduzido. Uso unico.'], 'sWikiBerryDesc': ['Segurada, restaura', 'PS, mas pode', 'confundir.'], 'sWoodMailDesc': ['CARTA com estampa', 'fofa de SLAKOTH.', 'Para um POKEMON.'], 'sXAccuracyDesc': ['Aumenta a PRECISAO', 'em batalha. O efeito', 'acaba ao trocar.'], 'sXAttackDesc': ['Aumenta o ATAQUE', 'em batalha. O efeito', 'acaba ao trocar.'], 'sXDefendDesc': ['Aumenta a DEFESA', 'em batalha. O efeito', 'acaba ao trocar.'], 'sXSpecialDesc': ['Aumenta o ATQ. ESP.', 'em batalha. O efeito', 'acaba ao trocar.'], 'sXSpeedDesc': ['Aumenta a VELOCID.', 'durante a batalha.'], 'sYellowFluteDesc': ['Flauta amarela que', 'tira um POKEMON', 'da confusao.'], 'sYellowScarfDesc': ['Item para segurar.', 'Sobe o VIGOR em', 'CONCURSOS.'], 'sYellowShardDesc': ['Fragmento antigo.', 'Pode ser vendido', 'por pouco.'], 'sZincDesc': ['Bebida nutritiva.', 'Aumenta a DEF. ESP.', 'base de um POKEMON.']}


# sha256 do span exato (``static const u8 ... = _(...);``) de cada uma
# das 265 descricoes no estado antigo esperado (arvore com o M-01
# aplicado). Qualquer diferenca aborta o script sem escrever.
OLD_HASHES = OLD_HASHES = {'sAcroBikeDesc': 'b033c63be59b6fb820cc52ddbf56295e7884d540e38f3344c0d55bc86f86164c', 'sAguavBerryDesc': '34b98da39a80a404c47d4d564e431fef2256d6b8ca7bbf3ff862d27a3697212e', 'sAmuletCoinDesc': 'deb6793df35e2b8dc1d2bf1506c6d90bccdf503f98b621286fb58f9a6ebcd190', 'sApicotBerryDesc': '5c48e2a89dcf576ecd9d27a1fc85588099cdd3d20d68b1998d5373bb27046c95', 'sAspearBerryDesc': 'dcf2c54bc63ecf80fdfddc5f02b3d4f6ff9489683a11140dfd39f6cedc3b9331', 'sAuroraTicketDesc': 'ca31c344e2d76eaa118e343ae5b642ab21e25e1fb769107a93612f61caf8c19d', 'sAwakeningDesc': 'ef7a7dc95b6e652d3c8797aae7255b5a1bbecd095887e24dc5d7792a7b461c04', 'sBasementKeyDesc': '67dbad95c0c8a651257b5d337b00e4214cfce7fd05aac382c0671130c741a184', 'sBeadMailDesc': '7ae8769700f2c8dfe96416d3f6dd09db990561a5839a2afbf066e39bb187eb2a', 'sBelueBerryDesc': '92b373d447f44ef6b47e561773510e86cc5dbec0516bc6d97eed16087a2d7060', 'sBerryJuiceDesc': '74a4aa19d4be6f725149e6165b503babaca5c8b39a2f853f174aafde28e5f0b2', 'sBerryPouchDesc': '88381461204319dcb073297c6f1df7dcafaa75083adb0d4b2896214979452df2', 'sBicycleDesc': '20d7e70b259836625360d3ca0eb06dfd8854b34fa2327c89319f3409285e7f88', 'sBigMushroomDesc': 'e5fbb7b9fefc6a8b29326b2e1fb641402434a15ba846237d6510a8425086c0f4', 'sBigPearlDesc': 'baea7133c06c18478bd08e20821b2da33fa1391511b2f6a3f07be5d28da6afe2', 'sBikeVoucherDesc': '465459a524f96bfc347ff8834b435f8abe56f06d3dc2b0dd4977c8d9fb6c4b50', 'sBlackBeltDesc': '017985b0df3c7b63a1f65d918cc3bdb38da0d26c28d287c8e3c7364787a11d46', 'sBlackFluteDesc': 'd1ed1c3ac7a406261c883e179b2cfb1fee75f04f41f012d4c42ffd49c797c9e4', 'sBlackGlassesDesc': '46360bbadb6b4be10553bbbbb8e16d210e4fdd597febcaebb192cc8347eabe90', 'sBlueFluteDesc': '5a4e505b12345ffa46e23c0658f7d018989525aeacb558f821e42a0d2a106334', 'sBlueOrbDesc': 'd38a68486e2c532ae7141e250b07bfc64d4094f3da604324e80861fdb3a78659', 'sBlueScarfDesc': 'b3c412986c33484d22762231b87521cf9d27a49f4f36bf262fa7c01ac586dda8', 'sBlueShardDesc': 'b767eae8bccf8187cd365ef6ed7c67c986e5e498b2b8a64736ab4472f1a194e4', 'sBlukBerryDesc': '9061cac43f64a39a169393ac66afa0647677ec0312b65c6ba2103c5ec90773a8', 'sBrickPieceDesc': '8ce962edf560bffa1e18471fe84cc43a3dc1ee9ae2721f541d3e88d9e0fb9fa5', 'sBrightPowderDesc': 'e072da2cd34396e6e6e4135d5d0aea2c9d3f7115a1eead4ef54d57f8a0c14d14', 'sBurnHealDesc': 'e7e63b773d17b8376d98cdee35d67038c2c1b52aef807ddd26d0f086603b1b98', 'sCalciumDesc': 'bdbdfa26fafdb59cc626f2bcf3e1acd56d07a4509c612cd8e83982aac1aa28c9', 'sCarbosDesc': 'fa50a9f459070f97b8d5f8c3d6e0373a0effe13156b26b52656bbac420c0ece2', 'sCardKeyDesc': '3d7832c6cbaecc5fc91e63f6a99e878f4a1bc8ec9964e212ad39da2dc8421505', 'sCharcoalDesc': '15156da85ccac42b74b76c3ced54bc28bb6cf629e2ffb05602eab404b8c5ab30', 'sCheriBerryDesc': 'a5f21da2a62604e87bcef2ad37fd1c1d3bc4f1e8ce609cd09d2984a5f74de653', 'sChestoBerryDesc': '42329314c382d6bda9193f52f832903d71153d1b41f0c8799725b4df025dcbd3', 'sChoiceBandDesc': '507eaa0b39e25d1e9c3bcdcc2cf3f3c6c690b044d2b987d951c2d45391487e70', 'sClawFossilDesc': 'e3fb35f9ea6785fb550e867a736f9583da99a515ab0f9128cd7b2b4c3eef1a72', 'sCleanseTagDesc': '6bbd8215f188e592a7d4a6ace0e3fd754124061bbaac08702bc32bb05238f10e', 'sCoinCaseDesc': 'b6e85794032a979837c9394201eb224d2a7b2a203f3ae5b5825f1225a2274867', 'sContestPassDesc': 'c8be34ec49eae17df029ce2fac9cc2fd33d6fdbd1bc90f0a01ee6b1068b6ac92', 'sCornnBerryDesc': '7655b3e39a346bbd893b7bb95a5cbc4888288d0947d385bd59b8c98d8aae84be', 'sDeepSeaScaleDesc': 'dcfa86a558f760bba717d460efb724558f0a6ca554b617fa4499170d5ac3d917', 'sDeepSeaToothDesc': 'b6427982e44f4f8a13bf60e772764d9f7c04148bf64cba1b9241e9a7d96a6b6d', 'sDevonGoodsDesc': 'da3ecc3861408b7a2dc011912ae3d762d14bda343cc37cb918733ddfd87198cd', 'sDevonScopeDesc': 'b8c28fdb735bb252a78131d6620d7b148b374872d1fea59a390360907e7b23c6', 'sDexNavDesc': '87dbd3b6c02ef1ed7c53c38f26c424bd5d10778598cdd8b80a9d085a5ae83ca7', 'sDireHitDesc': 'a77cccf3323e867ac2254572d4dd33a9ac4460cc1074b164997bcaf029f761c9', 'sDiveBallDesc': '7e90b5315313f593e7a76834c3b2ccb425079000599eaf04688ff9e32fcb65e1', 'sDomeFossilDesc': '20f142206caa2d1ecf607e52c965c4afbd2ece74c4856692300fd17f03695e27', 'sDragonFangDesc': 'a10f472a3345dde3249417182da3dba474cf0ecd05add5cba9ef1c3a6a4f7f4b', 'sDragonScaleDesc': 'd515ea4ba05830d85c2dacad94519447e94f9b4f7320b225c1e154482a65f4df', 'sDreamMailDesc': '7eb9e4b3350d757a349f3dc3aec925be213395eaf5a2bf609d4c5cc25b7b154f', 'sDurinBerryDesc': '403344ee3e85ca9f1d9ba19623ee849acd3d503d76496e28ec7f51f378463d4e', 'sElixirDesc': 'd066719b031db2f1b4a4c8d2fc77e16a9b33032e263a134fa36db19eefd33c25', 'sEnergyPowderDesc': 'edd4251882576682cc3194dfd7dae18893557f0535060eeda10adf6b13bc6ea7', 'sEnergyRootDesc': 'ff12fd301cf74d8626b9fe1cbf512badc0e39c9a458fd54f44ff1fb2712a7412', 'sEnigmaBerryDesc': '96c61b297df84e6d3d50ab10fdfd98c998ec4e9472caa9edf4c087ab8816ec48', 'sEonTicketDesc': 'cb74369f571608d4cf579cc47e009030b2ae6e9cc7339362a04dd48f58a31bc3', 'sEscapeRopeDesc': '21f24c4f869e6253adbc118f20b5297dc88f1b24d6f3029b9f2a9c7ff28e6f1c', 'sEtherDesc': 'e051e1917f4289b2e46de94fe5b38f1e59d606fb6db3117a45f979da9fd9618c', 'sEverstoneDesc': '9663b02c1f9032492353122f4e35f1d52de4822e4f2b2b2064cd8a706c017f2d', 'sExpShareDesc': 'deb4bec9de1e3ab1cf6ae31b133ad9a21fd3188ad60ce8b042cead2cab51ccac', 'sFabMailDesc': '235690e669c17fd94246802af8b31650c4aaeac2820c4edb9a72eb5ec31f9b92', 'sFameCheckerDesc': 'a49eba79db7de52c0b299a7bc61d32388f1f6c90d64452729100ab85a7021cf0', 'sFigyBerryDesc': '322960cdd9ac0e8794cb83e2508e2930c63f610e2e5ddf50a408d5d4232d9874', 'sFireStoneDesc': 'b543d771290661ce742f6e7d8382b9b24ae347fcbd870883c570b2f5d87466a4', 'sFluffyTailDesc': '2ae182a11aac8cdbd02ad04f2ebdfb2d97bcf9dca7b0ae16ae5c87a98e48898e', 'sFocusBandDesc': '21849a2cacd3b986a73daf1a60b3b3e93ba59082130dad2c5fd7059d01d682e2', 'sFreshWaterDesc': '715c8094fa876394d4233896ffd6d193b6cc65f424ccd44cb9d94bec268a9034', 'sFullHealDesc': '12d78d11867ce07411b7b56daba9d203e5d2407d7640118e6bd7a41bd39862cb', 'sFullRestoreDesc': 'd143bafa85bd2538a55fa4c6592aa9291bcee6450b12245fc41d67cbf1774933', 'sGanlonBerryDesc': '7d1970af299db5fa4b7731aefe6f691412496be324fe4eaeaae0ad146307f2e9', 'sGlitterMailDesc': 'a25501d19b3fa575e96e332ba98a04f294885f26b485a47a60c6e657ab279af3', 'sGoGogglesDesc': '52e71315ca415c28399a7f236e926cc33f1e5025114d01e515851b0ccb3dab0e', 'sGoldTeethDesc': '0086bf7cfc045f93febb1a7d14c6af38f6a9c583c070af9a9652017a0e8168c7', 'sGoodRodDesc': '9929bff7d9425e17fd77732202a29a9229134ea5b1496f171c571d748dbd618c', 'sGreatBallDesc': '4306be4624e837746d7e1dfe28153bd3f1d2ddde5a4feacf68ee616fd32cb3d4', 'sGreenScarfDesc': '22e1b17ec79968beda64daf6fd401d0fe53183a94ca69803a4d3759647f00397', 'sGreenShardDesc': '0764cead1976a40a282cf07c7169c836a248cb23991ab810257807485cc34664', 'sGrepaBerryDesc': 'e24d04f485d11d9e642becf2d0d9717faeaa30fd6a3594a7badb3dd25fa151b7', 'sGuardSpecDesc': '55eaabdc5e0d7b7a2ecda019515b4b19138ffbb4224035a3fe7618a7d3d07fb0', 'sHM06Desc': 'dca0e8f25738499fcd632b79c3e7b54c1c5da51a7bd511bf40b47e25548dc051', 'sHM08Desc': '458d58b3e6c7ac20c3af04b7381a1a668d861b8351a96c5d658eecb8b36fc3e2', 'sHPUpDesc': 'bca8910b836f0167120132ed3d5ea54b899397bfdce72cfb37705de59c8fac1c', 'sHarborMailDesc': '21ec8dc671839aca9f8357f5dfa7cfa9b17940238a6597c585437fef4a9c48a2', 'sHardStoneDesc': 'e1ceb7faaee6917be3208b31b0b785f688b2609eb829624d71e5a00c10828a09', 'sHealPowderDesc': '4a129f368fea388792627eb13a022265f92099f1073963383024745ff8dc29f1', 'sHeartScaleDesc': 'a9489d650217ba4d64a77c07265f724d9067887c77634df96bb131e4b14fd61e', 'sHelixFossilDesc': '31d78115de43259e1fc010a79bbfd20758dc04619a86e38894a5bf03e7e14349', 'sHondewBerryDesc': '4fd9f5a399f2548b4720574c7de38c1efa8cbeb2106e6777668f19299c37d90e', 'sHyperPotionDesc': '3044f09d6663908a5f6c3915b70ad85eb3f408db5d065f9b281bf3b9c5261a11', 'sIapapaBerryDesc': 'f78445927825f631249d8c70174f395055f71bb4b9454937f0bbc3576f32e37c', 'sIceHealDesc': '13c1b4601ae7ad59df59c7a55674124a609fcb669002bcceb2e0f34450f7f4d2', 'sIronDesc': '1023d2d60502db43aefbd3f3fd6c181cc4ffbaef86ede98fc3ae9dcdec0ac488', 'sItemfinderDesc': '1f18a410cd43bcc7defe8c867e236c4f9aa7bdb20295a93df733fc0f2f461300', 'sKelpsyBerryDesc': '95e3307466f9f2bac5165352eef1c5a4774a3f5818fcec46d877435dbd3ec9f4', 'sKingsRockDesc': '323d7d0c93f7395f6ee07291c3aa9e09065a74a31cdfd8a3ce01568fa76c90de', 'sLansatBerryDesc': 'f261ed7c2312834f089c34991c2385cddfca95f4e293229fd6c704b3b74f37d9', 'sLavaCookieDesc': '8bcc215458ee20a42e748d9f4d4135d6b2ac9db42533c95de13f0646ee5f886f', 'sLaxIncenseDesc': '20191e7d0fb6af7282181f6a5ba74c19b7b8b77f5a39f2c3c78b8e90d21fe8a0', 'sLeafStoneDesc': 'c4bb8828a8af9be44b6be3547e88050f4cb2d8e5b5911b5e84e815e39d15214a', 'sLeftoversDesc': '59f034ac6e725983645126e03a54b979360570b776316b9b81b6d6a8eb5011c0', 'sLemonadeDesc': '2ab5118e0ab7b61d82d2dce292d5acb0f62a11f1887573f0bc681d6b8ecb06b9', 'sLeppaBerryDesc': '4f43bddab49a69df71702d4aecaf8e410baf4af2fe41edde3c024f2ec7d16b8a', 'sLetterDesc': 'bbe8347251225b8168095296f9a7cea680605d96ce6b86b431348f0bc15498bf', 'sLiechiBerryDesc': '392eb650c63bfe9d4be9ef4b0191cd028bafdaf0f94dc4b771d513f8f129ae4f', 'sLiftKeyDesc': '508bc0475780f9986dfa65db9c2e9b877047c892750b2a6f3091c7e580dc932d', 'sLightBallDesc': '04dbed7e8eea07bb4e90df04ec5d51f80eaac42229fe391b3e4ffea95528235c', 'sLuckyEggDesc': 'af2da2eaab53897f63efee18762bdb56cc0b337ddb5d6f4b4fd5d2cd6a974545', 'sLuckyPunchDesc': 'a513f12057fc17e9088bc8c2a28cd0e78fda6b39a800397c2c3f9c4d8a90cbcd', 'sLumBerryDesc': 'e120f750ed54f74eac398b388cd95019ebb0827c6e21e98a971f8a3ad4f667fe', 'sLuxuryBallDesc': '63d4009135654a7e87abf67ccd26015cb5e7f13d0642572320955441a25d8f05', 'sMachBikeDesc': '4fb7b67566b4900cd380afbf898944dba7078e6a738ec018e561121b70a2c178', 'sMachoBraceDesc': '9efebb7850341134d967c25278dc420879cea08c840a66eb30512ecefeb059b6', 'sMagmaEmblemDesc': '256e4e849501eaaa9c6f02ad2a5a00ccbd54fa43fc49768f4123856143955d0d', 'sMagnetDesc': '35480380454b3091fa476f9a2e0c0d7c4dbf119db07122352b25a1b97cbf5fc0', 'sMagoBerryDesc': 'b90a497aec4655054e0787bde04862138184d64ff39e4af430f643713a8973a6', 'sMagostBerryDesc': '9d871434a9a00e9729b3de13418932870556764fe670992bff8775d7f3c07e39', 'sMasterBallDesc': '74f441dd37b32788e7f7fc8b14190b517135a67538c361abbd8ef5a4d6377c1b', 'sMaxElixirDesc': 'bedb315c966a6a21c792c7eae0b82e65f567cb24b540ff29b57d61771404ea1e', 'sMaxEtherDesc': 'ca735937058c77f8f343896db30f335475be4e51c769fe48c1ca9dac1294db9f', 'sMaxPotionDesc': '54f69e0f3eaabca4e4cacdf2213ab915720c730b30cd04135a5d4fd7138497de', 'sMaxRepelDesc': '2a79e5ea175aa005f79d26eeceb954580021a10e7661603bcd42552b7c4b41ed', 'sMaxReviveDesc': 'be77e3c453efd3f5dffea5e794cec3f7b4ce1dda4d277a249161b840a9a656cc', 'sMechMailDesc': '899103101a33859dcfd64296774ef1bc0cfd17d2dedb1c7602896edfa332dfc7', 'sMentalHerbDesc': 'f6c2faa11000660dbeafdf4af188aad7b404e9d44dc039a4369c2b1a8fa6a9c0', 'sMetalCoatDesc': '03f46fa1d287c6b9eea40c4f368bd6aaf7350ca48368103c1c68bd3cc1515a71', 'sMetalPowderDesc': 'be8f52637699274ae8960d041776a37e1419a212f80b6ac5c1d39f348c1a47ce', 'sMeteoriteDesc': 'b2e5d55b098c1651ae24f92088f71b2b42b8da6d21c7f859caf0d283fd950dbe', 'sMiracleSeedDesc': '7c6bac68936840084b121001d62981be2e1d24fd2bbf415493d3fdbf9558ae1c', 'sMoomooMilkDesc': '9ed1f1b09b7e87e11dbc8ea8a8283c4b990db28547a46369638dd8e2c9f9a6c8', 'sMoonStoneDesc': '6bb45008731f905928f6b21c64119b45533961b8c481c2b75f1c40fe291e5639', 'sMysticTicketDesc': 'fe2e860607c16940c07f2b1cfd5af91e2fe91ec05f5961e32d5d1dae464af555', 'sMysticWaterDesc': '47ae40e98db50c4542630a7c322b8f1e6408814bcd6cf31fe06af5fb336b61ea', 'sNanabBerryDesc': 'f223121979d4d9bf05a5d564c2a7429e4187de2e5ea845c26ad3569a66e3c8fc', 'sNestBallDesc': '856708281532e5b5a3b426078e6f375ba64cfe6535fdea082333026b216a6ec6', 'sNetBallDesc': '894ab445aa6d094af4504138bad50051955f039eed4ecf1274bde7dcd5bb5dfe', 'sNeverMeltIceDesc': '9a902a91164dcac498915609d76cca4c5ea53fa46d083c8f0ab8629d496bb12e', 'sNomelBerryDesc': 'c29540034c0848c1c6cf1845d60863f2fde90ce996a5432983b4238c9f62cd01', 'sNuggetDesc': 'f5686aee37d32ea8c15fe85fcc6f8132f03e25fefcb374bab5c354fe54a2747b', 'sOaksParcelDesc': '833ee85bddc86692258bfb8994f236fd084ecf5237255203e8765ed568740bc0', 'sOldAmberDesc': '2509a80eb24615c736686b6c5b86944940ca14c4e7c7c1d05bbe7b19d2eeea65', 'sOldRodDesc': '2d9d5b99054ebc592b7d0bd135503c986d2d53c53a14e8cf32a17a0e8fd2d27a', 'sOldSeaMapDesc': 'f528ce21e32a9690397e106c0403a41c9005f0d44120663fb5778c69637069bc', 'sOranBerryDesc': 'cff6c46be2fbd447715893e2c9cf023bfec59f816e5d9833c69eb97fb24c23ed', 'sOrangeMailDesc': '0e5128c05e54ddd416903e82d1ee5929fe0d995ebc456852570d0b5f1f3b8ddb', 'sPPMaxDesc': 'c368c2de68851b588d1610cdacdc151c87b962e587d8b6af4656086d76da3c54', 'sPPUpDesc': 'ca97b47c793016314ec84e2685b58e3be3313ff5d16133e71094cf09129db6d9', 'sPamtreBerryDesc': '9a396b9bc24ee389e2acfac05873e484d41551dc653dda48d6c5edf526de9e15', 'sPearlDesc': '0aca1433d86d866e5c436309f212892d85c3781433b97ee1548b88fb070b8601', 'sPechaBerryDesc': '7b0867d09491959b856d219527d3257e15c46bf4a854bb583a5094d4aa39dff8', 'sPersimBerryDesc': '5dac5d2fb7d1ae375b6bf48f252f171b8b6e5ac15c9e41562a6f9edf07a62aa3', 'sPetayaBerryDesc': '20e0debf809b7b7118135cf5f2e3b7406948c6bd57de11b391928fe31ef52ac0', 'sPinapBerryDesc': '771678443ba597e964c68b7b1efffd7841e1ee7d44d727c53ef896df59fd6ec5', 'sPinkScarfDesc': 'ccfd64612a79fc992c74f1676451d4cf9e81c832f5ea75a899bb6e521531678b', 'sPoisonBarbDesc': 'b9cf1e9b1f69d229854ebf0c64421aefa2ad07d9846485cc4e222faf57a47f1b', 'sPokeBallDesc': '270418cdd4baba4fa061427040160cb41f02dbdc5365530a30ef6098fa4c53c9', 'sPokeDollDesc': '75b4199793e46b1d68abf905d31b65adcddebe4bea985f2e54c5859fec56d853', 'sPokeFluteDesc': 'e1ef00303f45f163abd09f97940be6a8086f95a56e9b817b3482e21883cd1789', 'sPokeblockCaseDesc': '774dd60f648e480e3efda6ceb8159fa6d2abbe32d42e47aa5c407c0a620b6d0a', 'sPomegBerryDesc': '109b5d249e62bdde28f1dbd88fd36e56e14b3a8bd4c7722f678e6c8aa09ea89c', 'sPotionDesc': '3a2905a81e77cd2126e26b6385aa02b53b49770d331685295fbd264a7d278c79', 'sPowderJarDesc': '06d03065e1203623a6df9afb6435f5a23ab7656cda85704a7f94f45eca1b1bd8', 'sPremierBallDesc': '28aa1273f80a4c80186d4693105f1fe267f9a9c8f1e6eedeab4187eb6b11bbc2', 'sProteinDesc': '81b01b11feae9636598abdfd47e1565ad62d00751ba301d339cbce0a9e89304c', 'sQualotBerryDesc': '9fd894f6d2490005aacbfe0e8ebdcef988cc8887f350dcdef2bb73989841f7a0', 'sQuickClawDesc': '543bc6ddcac72b0a0de9cfcd0df536d124c87695efe2e273249b2ff5a2ed3df7', 'sRabutaBerryDesc': 'b4078b9e19bdca985e663247f2309f8c9ca08629668cf2e17e1426c3e5842d25', 'sRainbowPassDesc': '7df8c59ca2c2ea52fd7f45dcb9fccf04bf4504a04ccee679fe76004777fdb926', 'sRareCandyDesc': 'ae31f38f92bd5487d81af091b776b08ad0f1265aa2b31490d607f17e79c19f3a', 'sRawstBerryDesc': 'c73aef0365d7ec6071f0f06ff878b67053cffd2061df78573789f46aeac97e73', 'sRazzBerryDesc': '45dc835b4dbb5becb9c214b1f87987d1f30262c856a7f0772cbf07f2ad0003e1', 'sRedFluteDesc': 'bfe075858afa5bf7baaaeae42f996cdf47d7eb8f7879c5e690808783d64eac8c', 'sRedOrbDesc': '1a93e28de6848bc6bbd0139342dfd6ff25390915f0c141d2c3c813a6da2f1e74', 'sRedScarfDesc': '653247f3dae3b3567ef16fa62ea9d0949c88143441c8c293344abd5aef0608f3', 'sRedShardDesc': '35f4cf5036f1e2713711b15262f62c367129bb2bd34c3e6324aaaee5945d35fc', 'sRepeatBallDesc': 'af39da291ecede6c68f059f58efcc245e9f9c91a0052746b3d18918d41ef1b34', 'sRepelDesc': '71d81bb9cbb421630620a392150846f4d58f17b3b2fd5b129a4cb980807865fe', 'sRetroMailDesc': 'f4988c01bffc9468c12ec768f80c17882ff50eb4a314a9afd25836b0d7b3d158', 'sRevivalHerbDesc': '84ecdd9b8597c697dcb37810de1212d1c0402ca7d145cf78231e6b2addddd84a', 'sReviveDesc': 'd3b9461e96a62bb933ba5ef9b43886716e61c3840865a1236cdb5da096b2e589', 'sRootFossilDesc': '3a48a388d6aa10e1ec59e0ad223228ef4db066d2c13708dfc76106ecf6187d71', 'sRubyDesc': 'eff058d29b241694846036031f72acd09adc805afaf1be00203da900dc081487', 'sSacredAshDesc': '043bc1c1e40bcb5ea7c790d3770cb27d28f5711ce11764105051d53e7c390ab3', 'sSafariBallDesc': 'b3986f0257ef22b03a702516918020a663402703063836f06986b28b28a7d75c', 'sSalacBerryDesc': 'de910d3dc72d268261aaae750fdb412f4bfca04300a99743d99c39b81b336b18', 'sSapphireDesc': 'ef224bcf65aad9b07fa41670aedbf8597adf1414c3c33fcc7c6a50a87a353018', 'sScannerDesc': '68d09918438192c5e91e60ca0ef1a9581018cd312242ad444858913ba99e5c9d', 'sScopeLensDesc': '8952967d4cf28206bfe2765e3f053509e64bf0f17da8ac2260f9240405d83a7b', 'sSeaIncenseDesc': '4a5d808f6e9894560eb308f5293ce26f9813a67eee8cb7449ec4faf812b952a5', 'sSecretKeyDesc': '67f3efcad53736c1f4f3ec9f1da0d9614a70f82b25a2245d1ab0d36877d8d308', 'sShadowMailDesc': 'cb5fad46ff3ea083e903b85605b86002faf8aff99d728c794ebb94b64eeb7b78', 'sSharpBeakDesc': '52f090cc2fb90ed4e9351db6339214dfa30af908572644d21abb265afa394fb0', 'sShellBellDesc': 'a08f4998139b64c8a4ee486a146db9f9e7e93735082a51f0b080f9dd80adb0fe', 'sShoalSaltDesc': 'a54ca68db3143af61acf273706aab627eb9e596a60cc64cd4f38ec4465b60b43', 'sShoalShellDesc': '01fa70aca742275c5a5041b09abf1cb86176c9df9b1d2b32a1e5a3db34016eca', 'sSilkScarfDesc': 'e6114a295af85a5ec51156d19c877bd0a8c03a196174afe85772d20f6d760a73', 'sSilphScopeDesc': '6fea19a5c39987bbc2c62c8e1f5435971ee3a969f4c974f996fcf32a0862dca9', 'sSilverPowderDesc': 'd980f6a139ddb53fc04e092af4667d1e577ad637dd01c623a15943a009afd9af', 'sSitrusBerryDesc': '73318418a411161092ba5105c6d985bb2ba8b9237387f1229dde5b902d83c998', 'sSmokeBallDesc': '62b1a4422138cc6293e9bce9182874061226d3d0b4e57bd36e2516f8a8af0944', 'sSodaPopDesc': '74cb9fca65d95d071c0317f6882466ca5082f63df03f632ae2b328ec668457cb', 'sSoftSandDesc': '5c5abcf6ab5f15c8b792a9675e7a3a5c3fb003664937e41b0feadafac95f2af0', 'sSootSackDesc': 'c12adb2cf39181e2ef9c954e49994448700510741fd19123abcebbc876f7ed0a', 'sSootheBellDesc': '06979da96b90cdc3c0924ec81a31b72b9dc06f718c253738cbd4a5e26eda7bba', 'sSoulDewDesc': '9e03064c654cd3e2044124b480771b6f8a158d4aa9cd69931f963b372633f7cf', 'sSpellTagDesc': '818b07aa399b211cdab2dd1ea8b746b27364a78d7a1265427a38f0bbc140da92', 'sSpelonBerryDesc': '417a8fc83eb223b31543da35ba0f949ff6b465819111c2bb2cb2fddd55b7c50b', 'sStarPieceDesc': '83921f0df79297721723fb141524955367546622083c9a96b34e9fc12635574c', 'sStardustDesc': 'ce9b31a9a7d7f9337c23c5c3c3f94bad6f821b012c4465449a1045362b0af563', 'sStarfBerryDesc': '0eaa59b8798cc450d7926e1ce7009a6b05977eb46e30c10473714e8dda160b1a', 'sStickDesc': '515ecc45c899b096390c8365d0e52ba6f8ff4b5ae4e31ecda475d57a8baf7349', 'sStorageKeyDesc': '90b6b13e8bfcb99666ae22442eaa10982e35adbbcb3c02014ecdc98d608be2ba', 'sSunStoneDesc': '341002bfc423421089e46d5c40c278efaa52a48ce8bd80ab9ac13e1e89bb95f3', 'sSuperPotionDesc': 'ff0bb452ab3ba9f8659480c0e055c7feb70350e5238c6d19581f0f0230fdc913', 'sSuperRepelDesc': '43ba3a812295987a4d4f6494f41600350e1b1fcc89bc89550f1e9075186d8d5b', 'sSuperRodDesc': '7dfab9cba67c7062cfc50f6601d449daf0ca69ca3c2c1d260fc3fb11662c01f3', 'sTM05Desc': 'd19ff52b924a986d640ab8f3dc144bf10aa8e717e2607e94a48402903a6441c4', 'sTM07Desc': 'd87e932e1d91388ce01f25d0e860dc1f4045db26ca262e5b519514b5da4bf4b9', 'sTM08Desc': '132436158de3220af757665b653d561a0430a59924ecdef5e0f6fc07d3279128', 'sTM09Desc': 'ebfaaa61fe95f1a2680f24a8c9b6e2ae3d465dec266dfeaf66fd00cef33753ad', 'sTM10Desc': '7beff1f98f7cac4862b5522daca65ee70cf77a233da9faf17569371ea9e0832a', 'sTM14Desc': 'cfb05f41abd1f83d9859ecb68eab55f332bf85d7b9be204490ed82b51ad04de3', 'sTM15Desc': '782f47fa62cf4557cee1768eb8ee25c5a14dc02a3e89fe4648faef554e507e0f', 'sTM21Desc': 'fe83e7b33eddd204e91b699fcac280e9abbd2ad027620f84b0ba8f8b82958a92', 'sTM27Desc': 'dbd9c5926317221ccd18f492ae22d6d45d0421350998c8d1e8780b044e5f66dd', 'sTM30Desc': '8aab5b51402e0cab1d94f7641492153a58bcd1dea811272a45efb458cfe65d3f', 'sTM34Desc': '4b3ac3d65e7c3699b5f73367208bd17a929afdc21a1745ee3d43b243fb3e675c', 'sTM35Desc': '886e83cbf890f294028b59c68633b7bdc927133a01c55260deba784369000453', 'sTM36Desc': '07894a05cd68331cec1cf6641c7b688279cee8bbfa692f979b6d377f502f87ce', 'sTM37Desc': 'bc34b0ba0c37f2d0622183a7a744e8a754ccf67985fa2c2860fdba1a47f08e6f', 'sTM40Desc': '2eb820b6603526e553fa8a667ca493535ba20ef0ac82892daab219aa26e03906', 'sTM42Desc': '333b78314afc52c5676b475fa200f735cde9077be991756ab8ff6f4f4e340a29', 'sTM44Desc': '26d5332d565106f8f6e303e905661e7ee672423fbefb94e3e1c94b6efa997e59', 'sTM49Desc': '242e6f4ee09ef4e09a13759f9a24a60dda3a2b528f10351e1b756a1fbf59c1cb', 'sTM50Desc': 'c3f8614f29a377d524d0e750bad5cb0d628ca7fe3e2b2f7367d1769586ad3abd', 'sTMCaseDesc': 'd18b735a40e190bb6efbdc1125a95582b7422094f16336302cdcfbf3e6a2f4ea', 'sTamatoBerryDesc': '67387961d53f4b6f1c31e17e00662806a2715109f6348cd5551ad98687ef412b', 'sTeaDesc': '7efec7dc3ff82dccd65a8898ee6c8e9ac13499dfd17a6060e749bff5c27e9c26', 'sTeachyTVDesc': '6853a435b37323e6b8574f0b501e2be82b23d70791560f9fa72d3c737800eb3a', 'sThickClubDesc': 'f0529aa23bf81d1ee18035fba930a51054dc2eddfbc9a2d1238f148f545a8ad3', 'sTimerBallDesc': 'ce0680e84c88999f6cc4c8f8531bfa374bfee3619e209c668b6f02cfc1709de4', 'sTownMapDesc': 'cd361b673b2ca1917c90b89d7cd4f5e0a22a890aaf95d56a4450873498b31cb5', 'sTriPassDesc': 'b8744ef8ad2b7b27c2ba7c28eeb1570fe498ffcfc542b16f56579a35ddeb8480', 'sTropicMailDesc': 'd90c2397157dd617977d199a67a4f489af1f2646d8ed6c998a54c424aaa28017', 'sTwistedSpoonDesc': '85d119d2d6764f3fddb64f3deb7949a5064b951277c8bb5dbccb0d23432597fd', 'sUltraBallDesc': 'a882f7b6b05891c995c0d4610b8247a1accc81c7ba85bca8f1ee923ee6706e53', 'sUpGradeDesc': 'f99fd3be5107c7336fc8a27d1b483cd3d454262392e55ddeae9d4702ac191125', 'sVSSeekerDesc': '4b541993905dfab990d0f199714c8db903747c558557defce2ea08647eac27bb', 'sWailmerPailDesc': '0b6f575392179e15edb268af38ec9bbe0040344d481e2235ae9d7b7ac6a1612f', 'sWaterStoneDesc': 'c87aac52ca7bd177e4c45b0577110c0b59b6878408c69de78bdd483bee8fb7d8', 'sWatmelBerryDesc': 'b59a3f608f4f65df28447a8d057d2e23ee9cc5ebbbfa026cd7334424600b1a07', 'sWaveMailDesc': '2a7e5668ab66270744dd7fc2f834e8de1bcf99368b9ab960f6f988c4cb1a732c', 'sWepearBerryDesc': 'ed9fc21d8282c9b5f5a192f8a06856de434a6084bb1a0c6c2efc8350a796b531', 'sWhiteFluteDesc': '645f1668bb9b866a56dd1a9285cd6cbfdaba0c07f12c9498f2ed166b9f36241a', 'sWhiteHerbDesc': '0b6ede87dce665977fa3d2217961f80ab076e24a9ef06bbcf04afd34540a96cc', 'sWikiBerryDesc': '09cd132981162821e2b7cf2d39d642960218bbd96bd197718ea379982f2f2abe', 'sWoodMailDesc': 'c222ad5f947db85885ecf92ca1a25619893323cbf576ad9c78695d73c792b2eb', 'sXAccuracyDesc': '0800937bbf36fa45bda09fd3c2845bec705a1f7608fd473c2e88a672693514a3', 'sXAttackDesc': '11fd839726ff5893b78e255ab5964621434ccaf88b879aae82a2bbeed297a14f', 'sXDefendDesc': '625b4394b11911a7a2c2c6a02f5032503f06a3bdfb7aad6727a6bb104541c849', 'sXSpecialDesc': '90d3f96f7a76c5af82b59f7426fb5d817eb078d3c5d56150827f78d1b00aa768', 'sXSpeedDesc': 'ec5144c90ec190b26aa11a5d8dc0528a2914b991f850d738000e3e744d94a81e', 'sYellowFluteDesc': '2693ebeebe0c45b0b933168b4db9a27863cb9fed3432f0d4924ce232769ff935', 'sYellowScarfDesc': 'c09aa7c2425d53686e496b819a5000e99c595830ec168f0b929e49807773557b', 'sYellowShardDesc': '4738755c5eda65089940ea130a1f3757667ea99a896785c04cdc8a116888b642', 'sZincDesc': '7ee55fe0c259b8a8181413472f4db25d2359face83b67ce755de123ea7a37668'}


DESC_RE = re.compile(
    r'static const u8 (s\w+Desc)\[\] = _\(\s*((?:"(?:[^"\\]|\\.)*"\s*)+)\);',
    re.S)
STR_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')
CHARMAP_RE = re.compile(r"^'(.)'\s*=\s*([0-9A-Fa-f]{2})")
WIDTHS_RE = re.compile(r"gFontNormalLatinGlyphWidths\[\] = \{([^}]*)\};", re.S)


def fail(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(1)


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def load_widths(repo):
    """Larguras de glifo da arvore: charmap.txt + src/fonts.c.
    Devolve funcao largura(str) -> px (soma das larguras dos glifos,
    mesma conta do impressor de FONT_NORMAL)."""
    try:
        charmap_text = read_bytes(repo + "/" + CHARMAP_REL).decode("utf-8")
    except OSError:
        fail("charmap.txt nao existe na arvore")
    charmap = {}
    for line in charmap_text.splitlines():
        s = line.strip()
        if s.startswith("'\\''"):
            m2 = re.match(r"^'\\''\s*=\s*([0-9A-Fa-f]{2})", s)
            if m2:
                charmap["'"] = int(m2.group(1), 16)
            continue
        m = CHARMAP_RE.match(s)
        if m:
            charmap[m.group(1)] = int(m.group(2), 16)
    try:
        fonts_text = read_bytes(repo + "/" + FONTS_REL).decode("utf-8")
    except OSError:
        fail("src/fonts.c nao existe na arvore")
    m = WIDTHS_RE.search(fonts_text)
    if not m:
        fail("gFontNormalLatinGlyphWidths nao encontrada em src/fonts.c")
    widths = [int(x) for x in re.findall(r"\d+", m.group(1))]
    if len(widths) < 256:
        fail("tabela de larguras com %d entradas (esperava >= 256)"
             % len(widths))

    def width(s):
        total = 0
        i = 0
        while i < len(s):
            if s.startswith("{POKEBLOCK}", i):
                # Macro do charmap.txt: 5 glifos especiais (0x55-0x59).
                total += sum(widths[c] for c in (0x55, 0x56, 0x57, 0x58, 0x59))
                i += len("{POKEBLOCK}")
                continue
            ch = s[i]
            if ch not in charmap:
                fail("caractere %r sem entrada no charmap.txt" % ch)
            code = charmap[ch]
            if code >= len(widths):
                fail("codigo %#x fora da tabela de larguras" % code)
            total += widths[code]
            i += 1
        return total

    return width


def parse_descs(text):
    """Devolve [(ident, start, end, linhas)] para as 353 descricoes."""
    out = []
    for m in DESC_RE.finditer(text):
        parts = STR_RE.findall(m.group(2))
        lines = "".join(parts).replace("\\n", "\n").split("\n")
        out.append((m.group(1), m.start(), m.end(), lines))
    return out


def format_desc(ident, lines):
    """Texto C da descricao nova, no estilo do arquivo (4 espacos,
    uma string por linha exibida, ``\n`` entre elas)."""
    if len(lines) == 1:
        return 'static const u8 %s[] = _("%s");' % (ident, lines[0])
    body = "\n".join(
        '    "%s%s"' % (line, "\\n" if j < len(lines) - 1 else "")
        for j, line in enumerate(lines))
    return "static const u8 %s[] = _(\n%s);" % (ident, body)


def sweep(text, width, label):
    """Varredura final de TODO o item_descriptions.h: 0 linhas acima
    de 109 px e nenhuma descricao com mais de 3 linhas. Devolve
    (n_descricoes, n_linhas, n_acima, pior)."""
    descs = parse_descs(text)
    n_lines = 0
    n_over = 0
    worst = (0, None, None)
    for ident, _s, _e, lines in descs:
        if len(lines) > MAX_LINES:
            fail("varredura %s: %s tem %d linhas (maximo %d)"
                 % (label, ident, len(lines), MAX_LINES))
        for line in lines:
            n_lines += 1
            w = width(line)
            if w > worst[0]:
                worst = (w, ident, line)
            if w > MAX_PX:
                n_over += 1
    if n_over:
        fail("varredura %s: %d linhas acima de %d px (pior: %s, %d px, %r)"
             % (label, n_over, MAX_PX, worst[1], worst[0], worst[2]))
    return len(descs), n_lines, n_over, worst


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True, help="raiz do repo")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    repo = args.repo

    if len(NEW_TEXTS) != 265 or len(OLD_HASHES) != 265:
        fail("tabelas embutidas incompletas: %d textos novos / %d hashes "
             "(esperava 265 / 265)" % (len(NEW_TEXTS), len(OLD_HASHES)))
    if set(NEW_TEXTS) != set(OLD_HASHES):
        fail("tabelas embutidas divergem: identificadores diferentes")

    desc_path = repo + "/" + DESC_REL
    try:
        raw = read_bytes(desc_path)
    except OSError:
        fail("arquivo nao existe: %s" % desc_path)
    if b"\r\n" in raw:
        fail("%s tem CRLF; esperava LF" % DESC_REL)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        fail("%s nao e UTF-8" % DESC_REL)

    width = load_widths(repo)

    # --- mede os 265 textos novos com a tabela real (antes de tudo) ---
    worst_new = (0, None, None)
    n_new_lines = 0
    for ident, lines in sorted(NEW_TEXTS.items()):
        if len(lines) > MAX_LINES:
            fail("texto novo de %s tem %d linhas (maximo %d)"
                 % (ident, len(lines), MAX_LINES))
        for line in lines:
            n_new_lines += 1
            if any(ord(c) > 127 for c in line):
                fail("texto novo de %s tem acento/nao-ASCII: %r"
                     % (ident, line))
            w = width(line)
            if w > MAX_PX:
                fail("linha nova de %s tem %d px (limite %d): %r"
                     % (ident, w, MAX_PX, line))
            if w > worst_new[0]:
                worst_new = (w, ident, line)
    print("textos novos medidos na tabela da arvore: 265 descricoes, "
          "%d linhas, mais larga %d px (%s)"
          % (n_new_lines, worst_new[0], worst_new[1]))

    # --- precondicao de cadeia: o fix M-01 tem que estar aplicado ---
    if text.count(MEGA_MARKER) != 1:
        fail("fix M-01 nao aplicado: marcador %s ocorre %d vezes "
             "(esperava 1) — aplique o fix M-01 antes deste"
             % (MEGA_MARKER, text.count(MEGA_MARKER)))
    mega_found = [(m.group(1), m.start(), m.end())
                  for m in MEGA_NEW_RE.finditer(text)]
    if len(mega_found) != 40:
        fail("fix M-01 incompleto: %d descricoes das pedras Mega no "
             "texto novo (esperava 40)" % len(mega_found))
    if sorted(i for i, _s, _e in mega_found) != sorted(MEGA_IDENTS):
        fail("fix M-01 incompleto: identificadores das pedras Mega "
             "diferem dos 40 esperados")

    # --- estado atual das 265: antigas (hash) x novas (texto) ---
    descs = parse_descs(text)
    if len(descs) != 353:
        fail("descricoes no arquivo: %d (esperava 353)" % len(descs))
    by_ident = {ident: (s, e, lines) for ident, s, e, lines in descs}
    missing = sorted(set(NEW_TEXTS) - set(by_ident))
    if missing:
        fail("identificadores nao encontrados no arquivo: %s" % missing[:5])
    n_old = 0
    n_new = 0
    old_spans = {}
    for ident in sorted(NEW_TEXTS):
        start, end, lines = by_ident[ident]
        span = text[start:end]
        if lines == NEW_TEXTS[ident]:
            n_new += 1
            continue
        if sha256_text(span) != OLD_HASHES[ident]:
            fail("estado inesperado em %s: o texto atual nao e nem o "
                 "antigo esperado (hash) nem o novo — estado diferente "
                 "da cadeia?" % ident)
        n_old += 1
        old_spans[ident] = (start, end, span)
    marker_count = text.count(MARKER)
    if marker_count > 1:
        fail("marcador %s ocorre %d vezes" % (MARKER, marker_count))

    if marker_count == 1:
        if n_old:
            fail("estado parcial: marcador presente mas %d descricoes "
                 "ainda estao no texto antigo (ex.: %s)"
                 % (n_old, sorted(old_spans)[0]))
        if n_new != 265:
            fail("estado parcial: marcador presente mas %d descricoes "
                 "novas (esperava 265)" % n_new)
        n_desc, n_lines, _n_over, worst = sweep(text, width, "apos fix")
        print("SKIP: fix ja aplicado (marcador presente, 265 descricoes "
              "novas; varredura final: %d descricoes, %d linhas, 0 acima "
              "de %d px, pior %d px)"
              % (n_desc, n_lines, MAX_PX, worst[0]))
        return 0

    # Marcador ausente: o fix esta pendente; nao pode haver nenhuma
    # descricao ja no texto novo (estado parcial).
    if n_new:
        fail("estado parcial: marcador ausente mas %d descricoes ja "
             "estao no texto novo (ex.: %s)"
             % (n_new, sorted(i for i in NEW_TEXTS
                              if by_ident[i][2] == NEW_TEXTS[i])[0]))
    if n_old != 265:
        fail("descricoes antigas: %d (esperava 265)" % n_old)

    # --- tabela antes (medida) ---
    n_lines_before = 0
    n_over_before = 0
    worst_before = []
    for ident in sorted(NEW_TEXTS):
        _s, _e, lines = by_ident[ident]
        for line in lines:
            n_lines_before += 1
            w = width(line)
            if w > MAX_PX:
                n_over_before += 1
                worst_before.append((w, ident, line))
    worst_before.sort(reverse=True)
    print("antes: 265 descricoes, %d linhas, %d linhas acima de %d px"
          % (n_lines_before, n_over_before, MAX_PX))
    for w, ident, line in worst_before[:5]:
        print("  pior: %d px  %s  %r" % (w, ident, line))
    print("depois: 265 descricoes, %d linhas, 0 acima de %d px "
          "(mais larga %d px, %s)"
          % (n_new_lines, MAX_PX, worst_new[0], worst_new[1]))
    print("mudanca: 265 descricoes em %s + 1 linha de marcador antes "
          "de sMasterBallDesc" % DESC_REL)
    print("sha256 antes: %s" % sha256_bytes(raw))

    if args.check:
        print("CHECK: pendente (marcador ausente, 265 descricoes antigas)")
        return 1
    if args.dry_run:
        print("DRY-RUN: nada escrito")
        return 0

    # --- aplicacao (de tras para frente, por spans) ---
    new_text = text
    for ident in sorted(old_spans, key=lambda i: old_spans[i][0],
                        reverse=True):
        start, end, _span = old_spans[ident]
        replacement = format_desc(ident, NEW_TEXTS[ident])
        new_text = new_text[:start] + replacement + new_text[end:]
    # Marcador (comentario) imediatamente antes da primeira descricao
    # reescrita em ordem de arquivo (sMasterBallDesc).
    first_start = old_spans["sMasterBallDesc"][0]
    marker_line = ("// %s: fix da 1.7.2 — as 265 descricoes restantes "
                   "estouravam a janela WIN_ITEM_DESCRIPTION (109 px "
                   "uteis, 3 linhas): 589 linhas acima de 109 px no "
                   "estado anterior (pior 167 px); textos novos em "
                   "pt-BR sem acentos, no maximo 3 linhas e 109 px por "
                   "linha (mais larga 108 px). As 40 pedras Mega ja "
                   "estavam corrigidas (fix M-01) e nao foram tocadas.\n"
                   % MARKER)
    new_text = new_text[:first_start] + marker_line + new_text[first_start:]

    # --- auto-verificacao antes de escrever ---
    descs_after = parse_descs(new_text)
    if len(descs_after) != 353:
        fail("auto-verificacao: %d descricoes apos a reescrita "
             "(esperava 353)" % len(descs_after))
    by_ident_after = {i: (s, e, l) for i, s, e, l in descs_after}
    for ident, lines in NEW_TEXTS.items():
        if by_ident_after[ident][2] != lines:
            fail("auto-verificacao: %s nao esta no texto novo apos a "
                 "reescrita" % ident)
    if new_text.count(MARKER) != 1:
        fail("auto-verificacao: marcador != 1 apos a reescrita")
    if new_text.count(MEGA_MARKER) != 1:
        fail("auto-verificacao: marcador do M-01 != 1 apos a reescrita")
    for ident in MEGA_IDENTS:
        if by_ident_after[ident][2] != ["Uma Mega Stone que",
                                        "permite megaevoluir",
                                        "em batalha."]:
            fail("auto-verificacao: pedra Mega %s foi alterada!" % ident)
    n_desc, n_lines, _n_over, worst = sweep(new_text, width, "apos fix")
    print("varredura final de TODO o %s: %d descricoes, %d linhas, "
          "0 acima de %d px, pior %d px (%s)"
          % (DESC_REL, n_desc, n_lines, MAX_PX, worst[0], worst[1]))
    # Round-trip: tirar o marcador e voltar as 265 ao texto antigo tem
    # que reproduzir o original byte a byte.
    roundtrip = new_text.replace(marker_line, "", 1)
    for ident in sorted(old_spans, key=lambda i: old_spans[i][0],
                        reverse=True):
        new_span = format_desc(ident, NEW_TEXTS[ident])
        if roundtrip.count(new_span) != 1:
            fail("auto-verificacao: span novo de %s != 1 no round-trip"
                 % ident)
        roundtrip = roundtrip.replace(new_span, old_spans[ident][2], 1)
    if roundtrip != text:
        fail("auto-verificacao: round-trip nao reproduz o original")

    with open(desc_path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("sha256 depois: %s" % sha256_bytes(new_text.encode("utf-8")))
    print("APLICADO: %s (265 descricoes reescritas, max %d px)"
          % (DESC_REL, worst_new[0]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
