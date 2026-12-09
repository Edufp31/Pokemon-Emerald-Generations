#!/usr/bin/env python3
"""Apply the ChatGPT text-review corrections (CORRIGIDO rows only) to
translations_ptbr_full.tsv (the pt-BR translation table, shipped beside
apply_translation.py in scripts/).

Source of the corrections (review CSVs, workspace only, NOT committed):
- tabela_revisao_lote_1.csv (Frontier, 2 CORRIGIDO)
- revisao_pokedex_lote_1_avaliacoes_birch.csv (21 CORRIGIDO)
- revisao_pokedex_lote_2_categorias.csv (105 CORRIGIDO, of which 93 EXCLUDED, see below)
- revisao_pokedex_lote_3_descricoes.csv (84 CORRIGIDO)
Total applied: 119 corrections. Rows marked OK were NOT changed. The pending
Frontier / Match Call rest review is NOT included: no corrections are
invented for rows ChatGPT has not reviewed yet.

EXCLUDED (93 Pokedex-category rows, NOT applied): ChatGPT's revised
category names are longer than the fixed struct field categoryName[12]
(12 bytes incl. NUL) in src/data/pokemon/pokedex_entries.h, e.g. AGGRON
"ARMADURA DE FERRO" needs 18 bytes. apply_translation.py fails loudly on
such an overflow (it would break the build under -Werror), and its rule is
that the fix is always to shorten the translation. These 93 rows therefore
keep the v1.2 shortened text (e.g. "ARMADURA"). They are listed in
EXCLUDED_OVERLIMIT below and this script FAILS if the TSV ever contains the
over-long form for one of them. Re-review must shorten each to <=11 chars;
do not widen the struct field without an explicit decision (it changes
struct layout). The 12 category corrections that fit ARE applied.

Rules (enforced, fail loudly instead of guessing):
- Each correction is matched by (arquivo, identificador) against the TSV.
- The TSV's current Portuguese must equal portugues_atual exactly, or the
  row must already equal the revised text (idempotent re-run). Any other
  current value is an error and nothing is written.
- Control codes ($, \\p, \\l, \\n, {TOKENS}, ...) must be identical
  between portugues_atual and portugues_revisado.
- Revised text must be ASCII-only (pt-BR without accents, project rule).
- Only the Portuguese column of the matched rows changes; the TSV row
  count (14,259) and every other line are preserved byte-for-byte.

Usage:
  python3 apply_text_review_corrections.py [--tsv translations_ptbr_full.tsv] [--dry-run]
Second run is a no-op: exit 0, all rows SKIPPED, file byte-identical.

In the v1.4 workflow the committed TSV already contains these corrections
(this script generated it), so the CI step re-runs this script as a
verification gate (expect: 0 APPLIED / 119 SKIPPED, 93 excluded verified).
The translation step earlier in the same workflow consumes the
already-corrected TSV.
"""

import argparse
import re
import sys
from pathlib import Path

CTRL_RE = re.compile(r"(\$|\\p|\\l|\\n|\\c|\\v|\\h|\{[^}]*\})")

# (arquivo, identificador, portugues_atual, portugues_revisado)
CORRECTIONS = [
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_BagFullReturnForPrize', 'Oh?\\nParece que sua BOLSA esta cheia.\\pEsvazie um pouco de espaco e\\nvolte para receber seu premio.$', 'Oh?\\nParece que sua BOLSA esta cheia.\\pLibere espaco e\\nvolte para receber seu premio.$'),
    ('data/maps/BattleFrontier_BattleArenaLobby/scripts.inc', 'BattleFrontier_BattleArenaLobby_Text_LandingHitsWorked', 'Venci na avaliacao!\\pAcertar golpes no POKEMON adversario\\ncom consistencia funcionou!$', 'Venci na avaliacao!\\pAcertar golpes no POKEMON adversario\\ncom consistencia deu certo!$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_AreYouCurious', 'PROF. BIRCH: Ah, {PLAYER}{KUN}!\\pVoce gostaria de saber como\\na sua POKEDEX esta agora?$', 'PROF. BIRCH: Ah, {PLAYER}{KUN}!\\pVoce quer saber como a sua\\nPOKEDEX esta indo?$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_Cancel', 'Hm? Voce nao pegou POKEMON o suficiente\\npara fazer valer a pena.$', 'Hm? Ah, voce ainda nao capturou POKEMON suficientes\\npara que valha a pena.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_DexCompleted', 'Parabens!\\nSeu POKEDEX esta completo!$', 'Parabens!\\nSua POKEDEX esta completa!$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan10', 'Va mais para areas com grama e procure\\npor POKEMON com mais cuidado.$', 'Explore mais areas com grama e procure\\nPOKEMON com mais atencao.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan100', 'Ja visitou a SAFARI ZONE?\\pOuvi dizer que ha POKEMON que\\nso podem ser pegos la.$', 'Ja visitou a SAFARI ZONE?\\pOuvi dizer que alguns POKEMON\\nso podem ser capturados la.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan110', 'Voce finalmente chegou\\na marca de 100 especies.\\pEste e um POKEDEX impressionante!$', 'Voce finalmente atingiu\\na marca de 100 especies.\\pEsta e uma POKEDEX impressionante!$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan120', 'Pode haver POKEMON que podem ser\\nencontrados usando ROCK SMASH.$', 'Talvez haja POKEMON que voce possa\\nencontrar usando ROCK SMASH.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan130', 'Voce devia pegar mais POKEMON\\npor meio de trocas com outros.$', 'Voce deveria conseguir mais POKEMON\\nfazendo trocas com outras pessoas.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan160', 'As vezes, alguns POKEMON aparecem\\nem grande numero, como surtos.\\pNao perca oportunidades como\\nessas.$', 'As vezes, alguns POKEMON aparecem\\nem grandes quantidades, como em surtos.\\pNao perca oportunidades como\\nessas.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan170', 'Da para ter uma otima ideia sobre\\nos POKEMON da regiao de HOENN\\lolhando a sua POKEDEX.$', 'Da para conhecer muito bem os\\nPOKEMON da regiao de HOENN\\lolhando sua POKEDEX.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan180', 'Eu diria que voce ja se qualifica\\ncomo PROFESSOR POKEMON, e um bom\\lprofessor, ainda por cima!$', 'Eu diria que voce ja pode ser considerado\\num PROFESSOR POKEMON, e dos\\lbons, ainda por cima!$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan190', 'Com uma POKEDEX tao completa,\\nvoce e um profissional de verdade!$', 'Com uma POKEDEX tao completa,\\nvoce ja e um verdadeiro profissional!$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan30', 'Alguns POKEMON so aparecem em\\ncertas areas.\\lVoce precisa ser persistente.$', 'Alguns POKEMON so aparecem em\\ncertas areas.\\lVoce precisa ter persistencia.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan40', 'Bem, podia ter mais quantidade,\\nmas ja esta parecendo uma\\lPOKEDEX.$', 'Bem, ainda faltam muitos POKEMON,\\nmas isso ja esta com cara de\\lPOKEDEX.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan50', 'Esta indo muito bem.\\nContinue se esforcando.$', 'Esta indo muito bem.\\nContinue assim.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan60', 'Voce esta usando alguma VARA?\\nHa muitos POKEMON no mar.$', 'Voce esta usando VARAS de pesca?\\nHa muitos POKEMON no mar.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan70', 'Em vez de so pegar POKEMON,\\nque tal fazer eles evoluirem tambem?$', 'Em vez de apenas capturar POKEMON,\\nque tal evolui-los tambem?$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan80', 'Isso vai ser uma POKEDEX\\nfantastica.\\lE o que estou sentindo.$', 'Esta sera uma POKEDEX\\nfantastica.\\lE essa e a impressao que tenho.$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_LessThan90', 'Voce coletou tudo isso…\\nSeu talento e incrivel!$', 'Voce ja coletou tudo isso...\\nSeu talento e notavel!$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_OnANationwideBasis', 'Hmhm...\\nEm ambito nacional...\\pVoce ja viu {STR_VAR_1} POKEMON,\\ne voce pegou {STR_VAR_2} POKEMON...$', 'Hmhm...\\nConsiderando todo o pais...\\pVoce ja viu {STR_VAR_1} POKEMON\\ne capturou {STR_VAR_2} POKEMON...$'),
    ('data/text/pokedex_rating.inc', 'gBirchDexRatingText_SoYouveSeenAndCaught', 'Hmhm...\\pEntao, voce ja viu {STR_VAR_1} POKEMON,\\ne voce pegou {STR_VAR_2} POKEMON...$', 'Hmhm...\\pEntao, voce ja viu {STR_VAR_1} POKEMON\\ne capturou {STR_VAR_2} POKEMON...$'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_ALTARIA_categoryName', 'ZUMBIDO', 'CANTO'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_BAGON_categoryName', 'CABECA', 'CABECA DURA'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_BARBOACH_categoryName', 'BIGODE', 'BIGODES'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_DELCATTY_categoryName', 'DISCRETA', 'ELEGANTE'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_DUSCLOPS_categoryName', 'CHAMADO', 'ACENO'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_GROWLITHE_categoryName', 'FILHOTE', 'CACHORRINHO'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_KANGASKHAN_categoryName', 'PAIS', 'PROGENITOR'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_MISDREAVUS_categoryName', 'GRITO', 'GRITO AGUDO'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_RAYQUAZA_categoryName', 'ALTO CEU', 'CEU ALTO'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_SPINARAK_categoryName', 'FIO', 'FIO CUSPIDO'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_TANGELA_categoryName', 'VINHA', 'TREPADEIRA'),
    ('src/data/pokemon/pokedex_entries.h', 'NATIONAL_DEX_WURMPLE_categoryName', 'VERME', 'MINHOCA'),
    ('src/data/pokemon/pokedex_text.h', 'gAerodactylPokedexText', 'AERODACTYL e um POKEMON da era\\ndos dinossauros. Foi regenerado do DNA\\nextraido de ambar. Imagina-se que era\\no rei dos ceus.', 'AERODACTYL e um POKEMON da era\\ndos dinossauros. Foi recriado a partir de DNA\\nextraido de ambar. Acredita-se que tenha sido\\no rei dos ceus.'),
    ('src/data/pokemon/pokedex_text.h', 'gAggronPokedexText', 'Seus chifres de ferro crescem um\\npouco de cada vez. Servem para saber\\na idade do AGGRON. Os sulcos na armadura\\nsao marcas de batalha, com orgulho.', 'Seus chifres de ferro crescem\\naos poucos. Eles ajudam a determinar\\na idade do AGGRON. Os sulcos na armadura\\nsao marcas de batalhas que ele exibe com orgulho.'),
    ('src/data/pokemon/pokedex_text.h', 'gAipomPokedexText', 'Sua cauda termina num apendice habil\\ncomo uma mao. Mas como usa tanto a\\ncauda, as maos de verdade de AIPOM\\nficaram bem desajeitadas.', 'Sua cauda termina num apendice habil,\\nsemelhante a uma mao. Mas, como usa tanto a\\ncauda, as maos verdadeiras de AIPOM\\nficaram bastante desajeitadas.'),
    ('src/data/pokemon/pokedex_text.h', 'gAltariaPokedexText', 'Ele canta com uma linda voz soprano.\\nVoa entre nuvens brancas no ceu azul.\\nLanca bolas de fogo bem quentes\\npela boca.', 'Cantarola com uma bela voz de soprano.\\nVoa entre nuvens brancas no ceu azul.\\nLanca bolas de fogo muito quentes\\npela boca.'),
    ('src/data/pokemon/pokedex_text.h', 'gAmpharosPokedexText', 'Ele emite tanta luz que pode ser\\nvisto ate do espaco. Antigamente as\\npessoas usavam sua luz para trocar\\nsinais com outros distantes.', 'Emite tanta luz que pode ser visto\\nate do espaco. Antigamente, as pessoas\\nusavam sua luz para enviar sinais umas as\\noutras a grandes distancias.'),
    ('src/data/pokemon/pokedex_text.h', 'gAnorithPokedexText', 'Foi ressuscitado de um fossil com o\\npoder da ciencia. Nada ondulando as\\noito asas laterais. Eram pes que se\\nadaptaram a vida no mar.', 'Foi ressuscitado de um fossil usando o\\npoder da ciencia. Nada ondulando as\\noito asas laterais, que eram patas\\nadaptadas a vida no mar.'),
    ('src/data/pokemon/pokedex_text.h', 'gArbokPokedexText', 'Este POKEMON tem uma forca de\\nconstricao terrivel. Pode ate achatar\\ntambores de aco. Depois que enrola o\\ncorpo no inimigo, nao ha fuga.', 'Este POKEMON tem uma forca de constricao\\nimpressionante. Pode ate achatar tambores\\nde aco. Quando envolve o corpo em torno\\nda presa, escapar e impossivel.'),
    ('src/data/pokemon/pokedex_text.h', 'gAriadosPokedexText', 'Seus pes tem garrinhas que permitem\\nandar em tetos e paredes verticais. Ele\\nprende o inimigo com teia fina e forte\\nde seda.', 'As pontas de suas patas tem pequenas garras\\ncurvas que permitem andar por tetos e\\nparedes verticais. Prende a presa com uma\\nteia de seda fina e resistente.'),
    ('src/data/pokemon/pokedex_text.h', 'gAzurillPokedexText', 'Sua cauda, cheia de nutrientes,\\ne bem elastica como bola de borracha. Em\\ndias de sol, se juntam na beira da agua\\ne brincam espirrando.', 'Sua cauda, repleta de nutrientes,\\ne saltitante como uma bola de borracha. Em\\ndias de sol, eles se reunem a beira da agua\\ne se divertem espirrando agua.'),
    ('src/data/pokemon/pokedex_text.h', 'gBagonPokedexText', 'Mesmo pequeno, este POKEMON e muito\\npoderoso, pois seu corpo e um feixe de\\nmusculos. Da cabecadas com seu cranio\\ncomo ferro.', 'Mesmo pequeno, este POKEMON e muito\\npoderoso, pois seu corpo e formado por\\nmusculos. Ataca com cabecadas usando seu\\ncranio duro como ferro.'),
    ('src/data/pokemon/pokedex_text.h', 'gBaltoyPokedexText', 'Um BALTOY se move girando sobre seu\\npe unico. Foi retratado em murais nas\\nparedes de uma cidade outrora agitada\\nde uma era antiga.', 'Um BALTOY se move girando sobre seu\\nunico pe. Foi retratado em murais que\\ndecoravam as paredes de uma cidade\\nmovimentada da antiguidade.'),
    ('src/data/pokemon/pokedex_text.h', 'gBanettePokedexText', 'Uma boneca de pelucia abandonada virou\\neste POKEMON. Dizem que vivem em lixoes\\ne vagam procurando as criancas\\nque os jogaram fora.', 'Uma boneca de pelucia abandonada se tornou\\neste POKEMON. Dizem que ele vive em lixoes\\ne vagueia a procura das criancas\\nque o jogaram fora.'),
    ('src/data/pokemon/pokedex_text.h', 'gBlazikenPokedexText', 'Aprende artes marciais com socos\\ne chutes. A cada alguns anos, suas penas\\nvelhas queimam e penas novas e macias\\ncrescem no lugar.', 'Aprende artes marciais que usam socos\\ne chutes. A cada poucos anos, suas penas\\nvelhas queimam, e penas novas e macias\\ncrescem em seu lugar.'),
    ('src/data/pokemon/pokedex_text.h', 'gBreloomPokedexText', 'Espalha esporos dos buracos na tampa\\nda cabeca. Adora climas quentes e umidos.\\nCome arvores e plantas de\\ncampos e florestas.', 'Espalha esporos pelos buracos no chapeu\\nda cabeca. Adora climas quentes e umidos.\\nAlimenta-se de arvores e plantas em\\ncampos e florestas.'),
    ('src/data/pokemon/pokedex_text.h', 'gCarvanhaPokedexText', 'CARVANHA atacam navios em cardumes,\\nafundando-os. Dizem ser um POKEMON\\nmuito cruel, mas ele foge timido assim\\nque fica sozinho.', 'CARVANHA atacam navios em cardumes,\\nfazendo-os afundar. Dizem que e um POKEMON\\nmuito feroz, mas foge timidamente assim\\nque se ve sozinho.'),
    ('src/data/pokemon/pokedex_text.h', 'gChanseyPokedexText', 'CHANSEY poem ovos nutritivos todo\\ndia. Os ovos sao tao deliciosos que sao\\ndevorados ate por quem perdeu\\no apetite.', 'CHANSEY poe ovos muito nutritivos todos\\nos dias. Eles sao tao deliciosos que ate\\npessoas sem apetite os devoram\\ncom vontade.'),
    ('src/data/pokemon/pokedex_text.h', 'gCharmeleonPokedexText', 'Sem piedade, suas garras afiadas destroem\\nos inimigos. Se encontra um inimigo forte,\\nfica agitado e a chama da cauda\\nbrilha em branco azulado.', 'Sem piedade, suas garras afiadas destroem\\nos inimigos. Se encontra um adversario forte,\\nfica agitado, e a chama de sua cauda\\nadquire um brilho branco-azulado.'),
    ('src/data/pokemon/pokedex_text.h', 'gChimechoPokedexText', 'Voam muito ativamente quando chega a\\nestacao quente. Comunicam-se com sete\\ngritos diferentes e\\ndistintos.', 'Voam muito ativamente quando chega a\\nestacao quente. Comunicam-se entre si\\nusando sete chamados diferentes e\\nfacilmente distinguiveis.'),
    ('src/data/pokemon/pokedex_text.h', 'gClefablePokedexText', 'Um CLEFABLE usa as asas para pular\\nleve, como se voasse. Seu passo elastico\\npermite ate andar sobre a agua. Em noites\\nde lua cheia, passeia nos lagos.', 'Um CLEFABLE usa as asas para saltar\\ncom leveza, como se estivesse voando. Seu\\npasso elastico permite ate andar sobre a agua.\\nEm noites tranquilas de luar, passeia nos lagos.'),
    ('src/data/pokemon/pokedex_text.h', 'gCombuskenPokedexText', 'Da 10 chutes por segundo.\\nSeu forte instinto de luta o faz\\ncontinuar atacando ate o\\noponente desistir.', 'Desfere 10 chutes por segundo.\\nSeu forte instinto de luta o faz\\ncontinuar atacando ate que o\\noponente desista.'),
    ('src/data/pokemon/pokedex_text.h', 'gCyndaquilPokedexText', 'Solta chamas das costas para se proteger.\\nO fogo queima forte se o POKEMON esta\\nbravo. Quando cansado, falha\\ncom combustao incompleta.', 'Solta chamas das costas para se proteger.\\nO fogo queima com intensidade quando o\\nPOKEMON fica bravo. Quando esta cansado,\\na chama falha por combustao incompleta.'),
    ('src/data/pokemon/pokedex_text.h', 'gDelcattyPokedexText', 'Em vez de um lar fixo,\\nprocura lugares confortaveis\\npara dormir. E noturno e\\nfica ativo ao entardecer.', 'Em vez de ter um esconderijo fixo,\\nprocura habitualmente lugares confortaveis\\npara dormir. E noturno e fica ativo\\nao entardecer.'),
    ('src/data/pokemon/pokedex_text.h', 'gDeoxysPokedexText', 'Um POKEMON que sofreu mutacao de um\\nvirus extraterrestre exposto a um raio\\nlaser. O orgao cristalino no peito\\nparece ser seu cerebro.', 'Um POKEMON que surgiu da mutacao de um\\nvirus extraterrestre exposto a um raio\\nlaser. O orgao cristalino em seu peito\\nparece ser seu cerebro.'),
    ('src/data/pokemon/pokedex_text.h', 'gDiglettPokedexText', 'DIGLETT sao criados em muitas fazendas.\\nO motivo e simples: onde cavam, o solo\\nfica perfeitamente arado para cultivar\\ncolheitas deliciosas.', 'DIGLETT sao criados na maioria das fazendas.\\nO motivo e simples: onde quer que cavem,\\ndeixam o solo perfeitamente arado para o\\ncultivo de colheitas deliciosas.'),
    ('src/data/pokemon/pokedex_text.h', 'gDragonitePokedexText', 'Pode dar a volta ao mundo em apenas 16\\nhoras. E um POKEMON bondoso que guia\\nnavios perdidos em tempestades\\npara a seguranca da terra.', 'Pode dar a volta ao mundo em apenas 16\\nhoras. E um POKEMON bondoso que guia\\nnavios perdidos em meio a tempestades\\nate a seguranca de terra firme.'),
    ('src/data/pokemon/pokedex_text.h', 'gDustoxPokedexText', 'E um POKEMON noturno que voa\\nde campos e montanhas atraido\\npor postes a noite. Solta po\\nbem toxico das asas.', 'E um POKEMON noturno que voa dos campos\\ne montanhas atraido pelas luzes dos postes\\na noite. Solta um po muito toxico\\npelas asas.'),
    ('src/data/pokemon/pokedex_text.h', 'gEkansPokedexText', 'Um EKANS se enrola em espiral ao\\ndescansar. Essa posicao permite reagir\\nrapido a um inimigo de qualquer direcao\\ncom a cabeca erguida.', 'Um EKANS se enrola em espiral ao\\ndescansar. Essa posicao permite reagir\\nrapidamente a inimigos de qualquer direcao,\\nameacando-os com a cabeca erguida.'),
    ('src/data/pokemon/pokedex_text.h', 'gElectabuzzPokedexText', 'Quando uma tempestade se aproxima, compete\\ncom outros para subir em lugares provaveis\\nde serem atingidos por raios. Algumas cidades\\nusam ELECTABUZZ no lugar de para-raios.', 'Quando uma tempestade se aproxima, disputa\\ncom outros para subir em locais altos que\\nprovavelmente serao atingidos por raios. Algumas\\ncidades usam ELECTABUZZ como para-raios.'),
    ('src/data/pokemon/pokedex_text.h', 'gEnteiPokedexText', 'ENTEI encarna a paixao do magma.\\nAcredita-se que nasceu na erupcao de um\\nvulcao. Solta fogo que consome\\ntudo que toca.', 'ENTEI personifica a paixao do magma.\\nAcredita-se que nasceu na erupcao de um\\nvulcao. Solta chamas que consomem\\ntudo o que tocam.'),
    ('src/data/pokemon/pokedex_text.h', 'gExeggcutePokedexText', 'Sao seis ovos que cuidam uns dos outros.\\nOs ovos se atraem e giram. Quando as\\nrachaduras aumentam, esta perto\\nda evolucao.', 'Sao seis ovos que cuidam uns dos outros.\\nEles se atraem e giram. Quando surgem cada\\nvez mais rachaduras, significa que estao\\nperto de evoluir.'),
    ('src/data/pokemon/pokedex_text.h', 'gFarfetchdPokedexText', 'Sempre e visto com um galho de planta.\\nAparentemente, ha galhos bons e ruins.\\nEste POKEMON as vezes briga com outros\\npor bons galhos.', 'Sempre e visto com um galho de planta.\\nAparentemente, existem galhos bons e ruins.\\nEste POKEMON as vezes briga com outros\\npor galhos de sua preferencia.'),
    ('src/data/pokemon/pokedex_text.h', 'gFeebasPokedexText', 'FEEBAS vivem em lagos cheios\\nde ervas. Por sua aparencia\\nbem simples, parece que poucos\\nTRAINERS o criam.', 'FEEBAS vivem em lagoas infestadas\\npor ervas daninhas. Por sua aparencia\\nmuito desgrenhada, parece que poucos\\nTRAINERS se dao ao trabalho de cria-los.'),
    ('src/data/pokemon/pokedex_text.h', 'gFlaaffyPokedexText', 'A qualidade de sua la muda para gerar\\neletricidade estatica forte com pouca\\nla. As partes nuas e lisas da pele sao\\nprotegidas contra eletricidade.', 'Sua la gera uma forte carga estatica\\nmesmo em pequena quantidade. Quanto maior\\na carga acumulada, mais brilha a lampada\\nna ponta de sua cauda.'),
    ('src/data/pokemon/pokedex_text.h', 'gGengarPokedexText', 'A noite, sua sombra na rua pode de\\nrepente te ultrapassar. Na verdade e um\\nGENGAR passando correndo, fingindo\\nser sua sombra.', 'No meio da noite, sua sombra projetada\\npor um poste pode de repente ultrapassar voce.\\nNa verdade, e um GENGAR correndo a sua frente,\\nfingindo ser sua sombra.'),
    ('src/data/pokemon/pokedex_text.h', 'gGoldeenPokedexText', 'Na primavera, cardumes de GOLDEEN\\npodem ser vistos subindo quedas e rios.\\nCausa dano enorme com seu\\nunico chifre.', 'Na primavera, cardumes de GOLDEEN\\npodem ser vistos subindo cachoeiras e rios.\\nCausa danos enormes com seu\\nunico chifre.'),
    ('src/data/pokemon/pokedex_text.h', 'gGolduckPokedexText', 'Um GOLDUCK e um nadador habil.\\nAs vezes treina com nadadores de\\ncompeticao. Usa poderes psiquicos quando\\na testa brilha com luz.', 'Um GOLDUCK e um nadador habilidoso.\\nAs vezes, treina com nadadores de\\ncompeticao. Usa poderes psiquicos quando\\nsua testa reluz.'),
    ('src/data/pokemon/pokedex_text.h', 'gGorebyssPokedexText', 'Um GOREBYSS suga os fluidos da presa\\npor sua boca fina e tubular. Sua cor rosa\\nclara fica viva quando\\ntermina de se alimentar.', 'Um GOREBYSS suga os fluidos corporais das\\npresas por sua boca fina e tubular. Seu corpo\\nrosa-claro ganha uma cor mais viva quando\\ntermina de se alimentar.'),
    ('src/data/pokemon/pokedex_text.h', 'gGrimerPokedexText', 'Nascido do lodo poluido do mar, a comida\\nfavorita de GRIMER e qualquer coisa suja.\\nAlimentam-se de aguas residuais de\\nfabricas.', 'GRIMER nasce do lodo poluido no mar.\\nSua comida favorita e qualquer coisa suja.\\nAlimenta-se de aguas residuais bombeadas\\npelas fabricas.'),
    ('src/data/pokemon/pokedex_text.h', 'gGrowlithePokedexText', 'Seu olfato excelente garante que este\\nPOKEMON nao esqueca nenhum cheiro,\\nnao importa o que seja. Usa o olfato\\npara sentir as emocoes dos outros.', 'Seu olfato excepcional faz com que este\\nPOKEMON jamais esqueca qualquer cheiro,\\nseja qual for. Ele usa esse sentido para\\ndetectar as emocoes dos outros.'),
    ('src/data/pokemon/pokedex_text.h', 'gGulpinPokedexText', 'O suco gastrico deste POKEMON pode\\ndigerir ate ferro velho. Num so gole,\\nengole algo do seu proprio\\ntamanho.', 'O suco gastrico deste POKEMON pode\\ndigerir ate sucata de ferro. Num so gole,\\nele consegue engolir algo do seu proprio\\ntamanho.'),
    ('src/data/pokemon/pokedex_text.h', 'gGyaradosPokedexText', 'E um POKEMON muito cruel e violento.\\nQuando humanos comecam a lutar, ele\\naparece e queima tudo com\\nchamas bem quentes.', 'E um POKEMON extremamente feroz e violento.\\nQuando humanos comecam a lutar, ele aparece\\ne reduz tudo a cinzas com chamas\\nintensamente quentes.'),
    ('src/data/pokemon/pokedex_text.h', 'gHeracrossPokedexText', 'Juntam-se nas florestas buscando a seiva\\ndoce das arvores. E todo coberto por uma\\ncarapaca dura como aco. Orgulha-se do chifre,\\nque usa para jogar inimigos longe.', 'Os HERACROSS se reunem nas florestas em\\nbusca da seiva doce das arvores. Sao cobertos\\npor uma carapaca dura como aco e se orgulham\\ndo chifre, que usam para arremessar inimigos.'),
    ('src/data/pokemon/pokedex_text.h', 'gHitmontopPokedexText', 'Sua tecnica de chutar girando e\\numa mistura notavel de ataque e\\ndefesa. HITMONTOP andam mais rapido\\ngirando do que caminhando.', 'Sua tecnica de chutar enquanto gira e\\numa mistura notavel de ataque e\\ndefesa. HITMONTOP se deslocam mais rapido\\ngirando do que caminhando.'),
    ('src/data/pokemon/pokedex_text.h', 'gHoppipPokedexText', 'Este POKEMON flutua com o vento.\\nSe sente ventos fortes se aproximando,\\num HOPPIP une as folhas com outros\\npara nao ser levado.', 'Este POKEMON flutua com o vento.\\nSe sente ventos fortes se aproximando,\\num HOPPIP une suas folhas as de outros\\npara evitar ser levado.'),
    ('src/data/pokemon/pokedex_text.h', 'gIvysaurPokedexText', 'Para sustentar o bulbo, as pernas de\\nIVYSAUR ficam fortes. Se passar mais tempo\\ndeitado ao sol, o botao logo floresce\\numa flor grande.', 'Para sustentar seu bulbo, as pernas de\\nIVYSAUR ficam fortes. Se passar mais tempo\\ndeitado ao sol, o broto logo se abrira em\\numa flor grande.'),
    ('src/data/pokemon/pokedex_text.h', 'gJumpluffPokedexText', 'JUMPLUFF viajam com ventos quentes do\\nsul para cruzar o mar e voar para terras\\ndistantes. Este POKEMON pousa quando encontra\\nar frio enquanto flutua.', 'JUMPLUFF pegam carona nos ventos quentes\\ndo sul para cruzar o mar e chegar a terras\\ndistantes. Este POKEMON pousa ao encontrar\\nar frio enquanto flutua.'),
    ('src/data/pokemon/pokedex_text.h', 'gKabutopsPokedexText', 'KABUTOPS nadava para cacar presas.\\nAparentemente, estava evoluindo de viver\\nna agua para viver em terra, como mostram\\nas mudancas nas guelras e pernas.', 'KABUTOPS nadava submerso para cacar\\npresas. Ao que tudo indica, estava passando\\nde uma vida na agua para uma vida em terra,\\ncomo mostram as mudancas nas guelras e pernas.'),
    ('src/data/pokemon/pokedex_text.h', 'gKangaskhanPokedexText', 'Se encontrar um KANGASKHAN jovem\\nbrincando sozinho, nunca tente pega-lo.\\nA mae do bebe estara por perto e\\nficara muito furiosa.', 'Se encontrar um KANGASKHAN jovem\\nbrincando sozinho, nunca tente captura-lo.\\nUm dos pais do filhote certamente estara por perto\\ne ficara furioso.'),
    ('src/data/pokemon/pokedex_text.h', 'gKoffingPokedexText', 'De perto, voce pode ver,\\natraves de sua pele fina, os\\ngases toxicos girando dentro.\\nExplode ao menor estimulo.', 'Ao se aproximar de um KOFFING, voce pode\\nver, atraves de sua pele fina, os gases\\ntoxicos girando em seu interior. Ele explode\\nao menor estimulo.'),
    ('src/data/pokemon/pokedex_text.h', 'gLanturnPokedexText', 'As esferas de luz em suas costas sao\\nmuito brilhantes. Formam-se de parte de\\nsua barbatana dorsal. Este POKEMON ilumina\\na escuridao do mar profundo.', 'As esferas luminosas em suas costas sao\\nmuito brilhantes. Elas se formam a partir de\\nparte de sua barbatana dorsal. Este POKEMON\\nilumina a escuridao dos mares profundos.'),
    ('src/data/pokemon/pokedex_text.h', 'gLileepPokedexText', 'Disfarca-se de alga balancando os\\ntentaculos. Presas que chegam perto demais\\nsao engolidas inteiras. Foi extinto\\nha 100 milhoes de anos.', 'Disfarca-se de alga marinha fazendo seus\\ntentaculos balancarem. Presas desavisadas\\nque chegam perto demais sao engolidas inteiras.\\nA especie foi extinta ha 100 milhoes de anos.'),
    ('src/data/pokemon/pokedex_text.h', 'gLinoonePokedexText', "E muito rapido se correr em linha reta.\\nAo ver presas de lagoa debaixo d'agua,\\npula rapido e as pega com\\nsuas garras afiadas.", "E extremamente rapido quando precisa correr\\nem linha reta. Ao avistar presas debaixo\\nd'agua em lagoas, salta rapidamente e as\\ncaptura com suas garras afiadas."),
    ('src/data/pokemon/pokedex_text.h', 'gLotadPokedexText', 'Este POKEMON vive em lagos\\nde agua limpa. Carrega POKEMON\\npequenos pelo lago\\nna folha larga da cabeca.', 'Este POKEMON vive em lagos de agua limpa.\\nE conhecido por transportar POKEMON pequenos\\nsobre a folha larga de sua cabeca,\\nde um lado a outro do lago.'),
    ('src/data/pokemon/pokedex_text.h', 'gMachampPokedexText', 'E impossivel se defender de socos e\\ngolpes de seus quatro bracos. Seu espirito\\nde luta se acende ao enfrentar\\num oponente dificil.', 'E impossivel se defender dos socos e golpes\\nde carate desferidos por seus quatro bracos.\\nSeu espirito de luta aumenta quando enfrenta\\num oponente dificil.'),
    ('src/data/pokemon/pokedex_text.h', 'gMagikarpPokedexText', 'Seus musculos de natacao sao fracos, e\\ne levado facil pela correnteza. Onde a agua\\nacumula, veem-se muitos MAGIKARP\\ndepositados pelo fluxo.', 'Seus musculos de natacao sao fracos, por isso\\ne facilmente levado pela correnteza. Em locais\\nonde a agua se acumula, muitos MAGIKARP\\nsao deixados ali pelo fluxo.'),
    ('src/data/pokemon/pokedex_text.h', 'gMareepPokedexText', 'Sua la fofa se esfrega e cria carga\\nestatica. Quanto mais energia acumulada,\\nmais brilha a lampada na ponta\\nda cauda.', 'Sua la fofa gera eletricidade estatica\\npelo atrito. Quanto mais energia se acumula,\\nmais intensamente brilha a lampada\\nna ponta de sua cauda.'),
    ('src/data/pokemon/pokedex_text.h', 'gMarshtompPokedexText', 'Suas pernas traseiras fortes permitem\\nficar em pe. Como enfraquece se a pele\\nresseca, retem liquidos brincando\\nna lama.', 'Suas pernas traseiras fortes permitem\\nque fique de pe. Como enfraquece quando a\\npele resseca, recupera a umidade brincando\\nna lama.'),
    ('src/data/pokemon/pokedex_text.h', 'gMedititePokedexText', 'Medita por horas todo dia. Com treino\\nrigoroso e dedicado de yoga, temperou seu\\npoder espiritual tanto que\\npode voar.', 'Medita por horas todos os dias. Com um\\ntreino rigoroso e dedicado de yoga, aperfeicoou\\ntanto seu poder espiritual que\\nconsegue voar.'),
    ('src/data/pokemon/pokedex_text.h', 'gMisdreavusPokedexText', 'Um MISDREAVUS assusta pessoas com um\\ngrito assustador de choro. Parece usar suas\\nesferas vermelhas para absorver o medo\\ndos inimigos como alimento.', 'Um MISDREAVUS assusta pessoas com um\\ngrito sinistro, parecido com um soluco. Parece\\nusar suas esferas vermelhas para absorver o medo\\ndos inimigos como alimento.'),
    ('src/data/pokemon/pokedex_text.h', 'gMrMimePokedexText', 'Um MR. MIME e mestre em pantomima. Pode\\nconvencer outros de que algo invisivel\\nexiste de verdade. Uma vez acreditado, o\\nobjeto imaginario se torna real.', 'Um MR. MIME e mestre em pantomima. Pode\\nconvencer os outros de que algo invisivel\\nrealmente existe. Quando acreditam nisso, o\\nobjeto imaginario se torna real.'),
    ('src/data/pokemon/pokedex_text.h', 'gNidokingPokedexText', 'A cauda grossa de um NIDOKING tem um\\npoder destrutivo enorme, capaz de derrubar\\numa torre de transmissao de metal. Depois\\nque se enfurece, nada o para.', 'A cauda grossa de um NIDOKING tem poder\\ndestrutivo suficiente para derrubar uma torre\\nde transmissao de metal. Quando entra em\\nfuria, nada consegue impedi-lo.'),
    ('src/data/pokemon/pokedex_text.h', 'gNidoqueenPokedexText', 'E habil em lancar inimigos com investidas\\nusando seu corpo duro e escamoso. Este\\nPOKEMON e mais forte quando\\ndefende seus filhotes.', 'E habil em lancar inimigos para longe com\\ninvestidas de seu corpo duro e escamoso.\\nEste POKEMON atinge sua maior forca quando\\nesta defendendo os filhotes.'),
    ('src/data/pokemon/pokedex_text.h', 'gNumelPokedexText', 'Um NUMEL guarda magma fervendo na corcova\\nnas costas. E um POKEMON resistente que pode\\ncarregar 220 libras. Serve humanos\\nno trabalho ha muito tempo.', 'Um NUMEL guarda magma fervente na corcova\\nde suas costas. E um POKEMON resistente que\\npode carregar uma carga de 220 libras. Ha muito\\ntempo, ajuda os humanos em seus trabalhos.'),
    ('src/data/pokemon/pokedex_text.h', 'gPelipperPokedexText', 'Passa raspando o topo das ondas ao voar.\\nAo ver uma presa, usa seu bico grande para\\npega-la com agua. Protege\\nseus ovos no bico.', 'Voa rente a superficie das ondas. Ao avistar\\numa presa, usa seu bico grande para recolhe-la\\njunto com a agua. Protege seus ovos\\nem seu bico.'),
    ('src/data/pokemon/pokedex_text.h', 'gPersianPokedexText', 'Os seis bigodes ousados de um PERSIAN\\nsentem o movimento do ar para saber o que\\nha por perto. Fica docil se for\\nsegurado pelos bigodes.', 'Os seis bigodes proeminentes de um PERSIAN\\npercebem os movimentos do ar para detectar\\no que ha por perto. Ele fica docil quando\\nalguem o segura pelos bigodes.'),
    ('src/data/pokemon/pokedex_text.h', 'gRapidashPokedexText', 'Costuma galopar tranquilo nos campos\\ne planicies. Mas quando um RAPIDASH fica\\nserio, suas crinas de fogo ardem e ele\\ngalopa ate 150 mph.', 'Costuma trotar tranquilamente pelos campos\\ne planicies. Mas, quando um RAPIDASH fica\\nserio, suas crinas de fogo se inflamam\\nenquanto galopa a ate 150 mph.'),
    ('src/data/pokemon/pokedex_text.h', 'gRelicanthPokedexText', 'Um POKEMON que se achava extinto. A\\nespecie nao mudou de forma ha 100 milhoes\\nde anos. Anda no fundo do mar\\nusando as barbatanas peitorais.', 'Um POKEMON que se acreditava estar extinto.\\nA especie nao muda de forma ha 100 milhoes\\nde anos. Desloca-se pelo fundo do mar\\nusando as nadadeiras peitorais.'),
    ('src/data/pokemon/pokedex_text.h', 'gRemoraidPokedexText', 'Um REMORAID usa os musculos do abdomen\\npara expelir com forca a agua engolida e\\nabater presas voadoras. Ao se aproximar a\\nevolucao, desce os rios.', 'Um REMORAID usa os musculos do abdomen\\npara expelir com forca a agua que engoliu\\ne derrubar presas voadoras. Quando esta perto\\nde evoluir, segue rio abaixo.'),
    ('src/data/pokemon/pokedex_text.h', 'gRoseliaPokedexText', 'Uma ROSELIA que bebe agua de nascente\\nrica em nutrientes floresce com flores lindas.\\nO aroma das flores faz os\\ninimigos ficarem descuidados.', 'Uma ROSELIA que bebe agua de nascente\\nrica em nutrientes floresce com belas flores.\\nO aroma delas faz seus inimigos\\nbaixarem a guarda.'),
    ('src/data/pokemon/pokedex_text.h', 'gSceptilePokedexText', 'Na selva, seu poder nao tem igual.\\nEste POKEMON cuida de arvores e plantas.\\nRegula a temperatura do corpo\\ntomando sol.', 'Na selva, seu poder nao tem igual.\\nEste POKEMON cultiva cuidadosamente arvores\\ne plantas. Regula a temperatura do corpo\\ntomando sol.'),
    ('src/data/pokemon/pokedex_text.h', 'gSeakingPokedexText', 'Faz buracos em pedras no leito dos\\nriachos. Esta e uma ideia esperta que impede\\nque seus ovos sejam atacados ou\\nlevados pela correnteza.', 'Faz buracos em grandes pedras no leito dos\\nriachos. Essa estrategia inteligente impede\\nque seus ovos sejam atacados ou\\narrastados pela correnteza.'),
    ('src/data/pokemon/pokedex_text.h', 'gSeelPokedexText', 'SEEL cacam em mares gelados cobertos\\nde gelo. Ao precisar respirar, faz um\\nburaco no gelo com a parte pontuda\\nda cabeca.', 'SEEL cacam presas em mares congelados.\\nQuando precisa respirar, abre um buraco no\\ngelo com a parte pontuda e saliente\\nda cabeca.'),
    ('src/data/pokemon/pokedex_text.h', 'gSeviperPokedexText', 'SEVIPER e ZANGOOSE sao rivais eternos.\\nResponde a agilidade de um ZANGOOSE com\\nsua cauda como espada, que tambem solta\\num veneno horrivel.', 'SEVIPER e ZANGOOSE sao rivais eternos.\\nSEVIPER combate a agilidade impressionante\\nde ZANGOOSE com sua cauda em forma de espada,\\nque tambem expele veneno.'),
    ('src/data/pokemon/pokedex_text.h', 'gSlowbroPokedexText', 'Sua cauda tem um SHELLDER bem preso\\ncom uma mordida. Por isso, a cauda nao pode\\nmais ser usada para pescar. Isso o obriga\\na nadar e cacar presas a contragosto.', 'Sua cauda tem um SHELLDER firmemente preso\\npor uma mordida. Por isso, ela nao pode mais\\nser usada para pescar. Isso o obriga a nadar\\ne cacar presas a contragosto.'),
    ('src/data/pokemon/pokedex_text.h', 'gSolrockPokedexText', 'A energia solar e a fonte do poder\\ndeste POKEMON. Em dias de sol, grupos de\\nSOLROCK se alinham para o sol\\ne absorvem sua luz.', 'A energia solar e a fonte do poder\\ndeste POKEMON. Em dias ensolarados, grupos\\nde SOLROCK se alinham de frente para o sol\\ne absorvem sua luz.'),
    ('src/data/pokemon/pokedex_text.h', 'gStaryuPokedexText', 'Junta-se com outros a noite e faz seu\\nnucleo vermelho brilhar com as estrelas.\\nPode regenerar membros se forem\\narrancados do corpo.', 'Reune-se com outros a noite e faz seu\\nnucleo vermelho piscar no ritmo das estrelas\\ncintilantes. Pode regenerar membros\\nse forem arrancados do corpo.'),
    ('src/data/pokemon/pokedex_text.h', 'gSwinubPokedexText', 'Procura comida esfregando o focinho no\\nchao. Sua comida favorita e um cogumelo\\nque cresce sob a grama seca. As vezes\\ndesenterra fontes termais.', 'Revira o solo com o focinho em busca\\nde comida. Seu alimento favorito e um\\ncogumelo que cresce sob a grama seca.\\nAs vezes, desenterra fontes termais.'),
    ('src/data/pokemon/pokedex_text.h', 'gTeddiursaPokedexText', 'Lambe suas palmas adocicadas por ficarem\\nmergulhadas em mel. Um TEDDIURSA faz seu\\nproprio mel misturando frutas e polen\\ncoletados por BEEDRILL.', 'Lambe as patas, que ficam doces depois\\nde serem mergulhadas em mel. Um TEDDIURSA\\nfaz seu proprio mel misturando frutas e polen\\ncoletados por BEEDRILL.'),
    ('src/data/pokemon/pokedex_text.h', 'gUmbreonPokedexText', 'UMBREON evoluiu com a energia da lua.\\nEsconde-se na escuridao e espera os inimigos\\nse moverem. Os aneis do corpo brilham\\nquando pula para atacar.', 'UMBREON evoluiu apos ser exposto aos pulsos\\nde energia da lua. Esconde-se na escuridao\\ne espera os inimigos se moverem. Os aneis\\ndo corpo brilham quando salta para atacar.'),
    ('src/data/pokemon/pokedex_text.h', 'gVileplumePokedexText', 'Nas estacoes em que produz mais polen,\\no ar ao redor de um VILEPLUME fica amarelo\\ncom o po ao andar. O polen e bem\\ntoxico e causa paralisia.', 'Nas estacoes em que produz mais polen,\\no ar ao redor de um VILEPLUME fica amarelo\\ncom o po que ele espalha ao caminhar. O polen\\ne altamente toxico e causa paralisia.'),
    ('src/data/pokemon/pokedex_text.h', 'gVolbeatPokedexText', 'Com as lanternas acesas, VOLBEAT voam\\nem enxame, desenhando formas geometricas no\\nceu noturno. Mudam de ninho se a agua\\ndo lago ficar suja.', 'Com as luzes da cauda acesas, VOLBEAT voam\\nem enxame, desenhando formas geometricas no\\nceu noturno. Mudam seus ninhos se a agua\\ndo lago fica suja.'),
    ('src/data/pokemon/pokedex_text.h', 'gWartortlePokedexText', 'Sua cauda grande e coberta de pelo grosso\\ne rico que escurece com a idade. Os\\narranhoes em seu casco sao prova da\\nresistencia deste POKEMON em batalha.', 'Sua grande cauda tem pelagem espessa\\ne abundante, que escurece com a idade.\\nOs arranhoes em seu casco provam sua\\nresistencia em batalha.'),
    ('src/data/pokemon/pokedex_text.h', 'gWeezingPokedexText', 'Diluindo seus gases toxicos com um\\nprocesso especial, extrai-se o perfume da\\nmais alta qualidade. Para WEEZING, gases\\nde lixo sao o maior banquete.', 'Ao diluir seus gases toxicos por um processo\\nespecial, e possivel extrair um perfume da\\nmais alta qualidade. Para WEEZING, os gases\\nque emanam do lixo sao um banquete.'),
    ('src/data/pokemon/pokedex_text.h', 'gWynautPokedexText', 'Um WYNAUT adora comer frutas doces.\\nColhe frutas com destreza usando seus bracos\\ncomo orelhas. Juntam-se em pomares, atraidos\\npelo aroma.', 'Os WYNAUT adoram comer frutas doces.\\nColhem frutas com destreza usando os bracos\\nsemelhantes a orelhas. Reunem-se em pomares,\\natraidos pelo aroma.'),
]

# (arquivo, identificador, portugues_atual_kept, portugues_revisado_overlong, need_bytes, limit)
# NOT applied: revised text overflows the fixed struct field. Guard only.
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
        description="Apply ChatGPT text-review corrections (CORRIGIDO rows) to the pt-BR TSV."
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
        if CTRL_RE.findall(old_pt) != CTRL_RE.findall(new_pt):
            print(f"[ERRO] codigos de controle divergem na correcao: {key}.", file=sys.stderr)
            return 1
        if any(ord(c) > 127 for c in new_pt):
            print(f"[ERRO] texto revisado com acento/nao-ASCII: {key}.", file=sys.stderr)
            return 1
        i = index[key]
        parts = lines[i].split("\t")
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
