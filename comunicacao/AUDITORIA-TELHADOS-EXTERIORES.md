# Auditoria de telhados — exteriores fase 2 (Jim)

Data: 2026-12-11. Motivo: Eduardo, olhando as folhas antes/depois por cima (13:55 BRT), disse "tem muito erro, muito erro e é sempre no telhado". A verificação anterior (`VERIFICACAO-EXTERIORES-FASE2.md`) tinha registrado que "o defeito dos telhados não se repetiu". Esta auditoria refez a conferência visual área por área, com recortes ampliados nearest-neighbor (2×–6×) dos telhados, ANTES (vanilla pin `ff218fc`) contra DEPOIS, nas 23 áreas exteriores.

**Veredito: o Eduardo tem razão.** A verificação anterior mediu bins/paletas/contagens e racionalizou os telhados planos como "linguagem do autor"; visualmente, em metade das áreas o telhado perdeu a forma. Não é um tile quebrado aqui e ali: é um padrão sistemático (seção 3).

## 1. Resumo por área

| Área | Classe | O que está errado (ou certo) |
|---|---|---|
| general (Petalburg) | OK | Grade uniforme, faixas de 4 águas simétricas, beirais e quinas fecham (3 casas, ginásio, Centro, Mart). Grade "waffle" é estilo. |
| dewford | OK | Idem nas 3 casas azuis, Centro e ginásio. |
| fallarbor | **erro claro** | Contest Hall: faixas azul-claras só nas listras brancas da cúpula, interrompidas a cada listra laranja; silhueta ondulada em degraus (3 corcovas); saia vermelha desalinhada. Casas amarelas NW/SW: faixa lateral direita e beiral salmão/rosa (paleta do telhado vermelho) sobre telha amarela, lado esquerdo sem faixa de 4 águas, quinas quadradas, faixa terminando em dente. Casa SW: telescópio virou bloco verde de painéis de parede cortando a grade a meio telhado. Centro/Mart OK. |
| lavaridge | cosmético leve | Entalhe em V com grama entre os telhados das casas gêmeas (antes encostavam). Centro/Mart/ginásio OK. |
| sootopolis | cosmético | Cones das torres com cruzes claras atravessando as arestas das facetas (forma/ponta/base corretas; repete em todas). Planos/ginásio/Mart/Centro sem quebra. |
| underwater | sem telhado | Rota 126 submersa, nenhum prédio. |
| battle-frontier-east | **erro claro** | Pyramid achatada (degraus sumiram, barras vermelhas parando no meio da face, entrada virou lingueta); Palace e Arena viraram placas de tábuas amarelas/marrons sem cumeeira/beiral, entrada apagada, fragmentos flutuando; grade azul de janelas plantada no meio do telhado vermelho em 2 prédios (norte e oeste do Palace). |
| battle-frontier-west | **erro claro** | Dome com contorno recortado, arcos laterais virando pilhas de tiles com janelas embutidas, barras pretas cruzando o beiral; Factory em tábuas amarelas com faixas quebradas e telhado branco fundido em placa; janela azul no telhado do prédio da entrada sul. |
| fortree | cosmético | Copas das 6 casas na árvore achatadas em faixa verde-clara que se confunde com o fundo (sem tile quebrado). PC/Mart/gym OK. |
| mauville | **erro claro** | Game Corner é o pior: listras invadem a fachada, faixas verdes com quadrados pretos cortando o prédio, riscos diagonais, entrada sem porta. Casas laranja (NE/centro/SE) sem cumeeira/beiral/borda, porta virando listras sem contorno, quadrado vermelho solto na borda, "escadas" verticais deslocadas na fachada SE. Telhado cinza SE sem ameia/moldura. |
| lilycove | cosmético | 6 casas azuis com padrão íntegro mas sem cumeeira/beiral/contorno (retângulo cortado reto, padrão continua nos pilares); casa amarela monocromática lavada. Contest Hall, telhado cinza e casa vermelha OK. |
| mossdeep | OK | Padrão vermelho denso, mas cumeeira, beiral e quinas fecham em todas as casas; Centro Espacial, gym, PC e Mart coerentes. |
| cave (Granite Cave) | **erro claro** (sem telhado) | Paredes/topos: lajes marrons de ponta quadrada flutuando sobre piso azul, quinas que não fecham, arcos órfãos sobre o piso, platô oco cortado reto. |
| inside-ship (S.S. Tidal) | **erro claro** (sem telhado) | Parede superior: faixa bege corta a porta (vira "T" amarelo sem moldura) e corta as boias salva-vidas ao meio (metade inferior vira semicírculo verde). |
| rusturf-tunnel | **erro claro** (sem telhado) | Bordas de penhasco: molduras marrons ocas flutuando sobre piso creme, arcos órfãos, costuras claras horizontais, bloco elevado em forma de "a" sem topo. |
| island-harbor | **erro claro** no cais | Corniça do prédio contínua/alinhada (só cosmético; superfície do telhado não visível), mas a rampa central se dissolve em listras verdes dentro da água sem borda e quadrados verdes sobrepõem os balaústres. |
| mirage-tower | **erro claro** (sem telhado) | Paredes viram lajes mostarda lisas sem canto; borda do platô some (dois quartos de cúpula isolados nos cantos, topo bege com notch quadrado); pedras viram arcos órfãos. |
| ever-grande | telhados OK; **erro claro** nos penhascos | Centro Pokémon, pórtico da Liga e estruturas laranja corretos. Topos/faces de penhasco com grade regular de quadrados pretos sobre a pedra; boca da caverna preenchida pelo padrão. |
| pacifidlog | cosmético | 5 cúpulas alinhadas (silhueta/beiral/remate fecham), mas grade reta de cruzes verde-limão + xadrez sobre a superfície curva, sombreamento invertido, beiral mudando de cor no meio. Igual nas 5 = sistemático. Centro OK (plano gradeado deslocado à direita). |
| rustboro | **erro claro, grave** | Em quase todos os prédios comuns, telhado e fachada se fundem numa placa plana bege/mostarda sem contorno, cumeeira, beiral ou textura; janelas viram tracinhos/manchas sobre a placa; faixa marrom pontilhada vaza pela direita e por baixo; tiles azuis/brancos escapam em diagonal fora das quinas. Afeta Devon (NW), casa NE, prédio comprido do oeste, casa e prédio do leste-meio, casa ao lado do Centro, prédio alto do SW e os dois do SE. Exceções coerentes: Ginásio, Centro, Mart. |
| slateport | **erro claro** localizado | Contest Hall virou bloco de listras verticais vermelhas/brancas sem contorno, topo entalhado, entrada sumida; Museu com ripas verticais até o chão, sem beiral; armazém do porto funde telhado+fachada em placa cinza com costura horizontal e porta sumida; casa verde do oeste com tile de telha vazando no meio da fachada; topo do farol virou oval branco estrangulado com tampa verde. Cosméticos: barracas do mercado achatadas, faixa verde sobre a junta das geminadas do sul. OK: estaleiro, casa NW, Centro/Mart. |
| meteor-falls | OK / n.a. | Sem construção nem telhado. |
| navel-rock | OK / n.a. | Sem construção nem telhado. |

**Contagem: 6 OK (incl. 3 sem telhado), 5 cosméticos, 12 com erro claro.**

## 2. Evidência

Recortes pareados ANTES/DEPOIS ampliados, todos lidos em visão, em `antes-depois/auditoria-telhados/`:

- `findings-grupo-a.md` (general, dewford, fallarbor, lavaridge, sootopolis, underwater) + 36 recortes em `grupo-a/` — principais: `z-fallarbor-contest.png`, `z-fallarbor-casa-sw.png`, `z-fallarbor-casa-nw.png`, `z-lavaridge-gemeas-costura.png`, `z-sootopolis-torres-ne.png`.
- `findings-grupo-b.md` (frontier east/west, fortree, mauville, lilycove, mossdeep) + 53 arquivos em `grupo-b/` — principais: `battle-frontier-east-casa-janela-telhado-norte-antes-sobre-depois-4x.png`, `battle-frontier-east-piramide-antes-sobre-depois-4x.png`, `battle-frontier-west-dome-antes-sobre-depois-4x.png`, `mauville-game-corner-antes-sobre-depois-4x.png`, `mauville-casas-se-antes-sobre-depois-4x.png`.
- `findings-grupo-c.md` (cave, inside-ship, rusturf, island-harbor, mirage, ever-grande) + 25 recortes em `grupo-c/` — principais: `cave-plataforma-esq.png`, `inside-ship-cabine-boia.png`, `rusturf-tunnel-plato-central.png`, `mirage-tower-plato-topo.png`, `ever-grande-penhasco-central.png`.
- `findings-grupo-d.md` (pacifidlog, rustboro, slateport, meteor-falls, navel-rock) + 23 recortes em `grupo-d/` — principais: `rustboro-01-devon-noroeste.png`, `rustboro-03-casa-oeste-meio.png`, `slateport-01-contest-hall.png`, `slateport-05-armazem-porto.png`, `pacifidlog-02-cabana-ne.png`.

Conferência cruzada do coordenador nas imagens inteiras de rustboro, mauville e cave: defeitos confirmados a olho nu, sem zoom.

## 3. Causa comum (sistemático)

Não são 12 acidentes independentes. O padrão que se repete:

1. **Tile genérico substituindo o assembly inteiro.** Nos prédios que não usam o módulo novo de Centro/Mart/ginásio (esses estão coerentes em todas as áreas), o telhado vira um retângulo de padrão repetido — quadriculado, listras ou tábuas — que apaga cumeeira, beiral, contorno e a separação telhado/fachada, e às vezes invade a fachada e apaga porta/janela (Rustboro, Mauville, Frontier, Slateport, Fallarbor). Janela azul plantada no meio do telhado (Frontier leste/oeste) e faixa salmão de outra paleta (Fallarbor) são a mesma classe: tile trocado sem respeitar a função do tile original no metatile.
2. **Prédios especiais/grandes são os piores** (Devon, Game Corner, Contest Halls, Dome/Pyramid/Palace/Arena/Factory, Museu, armazém): quanto mais o prédio original dependia de tiles únicos de forma, mais o padrão genérico destrói a leitura.
3. **Áreas naturais/interiores de caverna têm a mesma doença nos topos/bordas** (cave, rusturf, mirage, ever-grande, inside-ship): laje de ponta quadrada, arco órfão, piso cortando a borda, grade de quadrados pretos — troca de tileset/paleta sem preservar a semântica de topo/canto/face do penhasco.
4. **Onde o módulo é fechado, está certo:** general v2 (Petalburg), dewford e mossdeep provam que o método funciona quando o assembly de telhado (grade + faixas de 4 águas + beiral) é desenhado como conjunto. O problema é onde só a textura foi trocada.

Conclusão prática: não é "retocar telhado por telhado" — é refazer os assemblies de telhado dos prédios comuns/especiais dos tilesets afetados (rustboro, mauville, slateport, fallarbor, battle_frontier_outside_east/west primeiro; lilycove/pacifidlog/sootopolis/fortree/lavaridge como cosmético depois) e os topos de penhasco/parede de cave, rusturf_tunnel, mirage_tower, ever_grande e inside_ship, preservando cumeeira/beiral/quina/contorno e a separação com a fachada. Antes de integrar qualquer exterior, render visual aprovado prédio a prédio — a medição numérica (bins byte-idênticos) não pega esse defeito, porque o layout não muda, só a arte dos tiles.

## 4. Rascunho de recado ao Jim

RASCUNHO — NÃO ENVIAR (o Muzi principal revisa e envia)

> Jim, o Eduardo olhou as folhas antes/depois e apontou erro nos telhados. Refiz a conferência visual com zoom, área por área — ele tem razão, e a minha verificação anterior falhou nisso (medi bins/paletas e chamei telhado plano de linguagem do autor). Auditoria completa com recortes em `AUDITORIA-TELHADOS-EXTERIORES.md` (te mando os recortes junto).
>
> Resumo: 6 áreas OK (Petalburg/general, Dewford, Mossdeep + 3 sem telhado), 5 cosméticas (Lavaridge, Sootopolis, Fortree, Lilycove, Pacifidlog) e 12 com erro claro. Os graves: Rustboro (prédios comuns viraram placa bege sem contorno/cumeeira/beiral, janelas viraram mancha, tiles escapando das quinas), Mauville (Game Corner e casas laranja), Battle Frontier leste/oeste (Pyramid/Palace/Arena/Dome/Factory achatados, janela azul no meio do telhado), Slateport (Contest Hall, Museu, armazém, farol), Fallarbor (cúpula do Contest e casas amarelas com faixa salmão de outra paleta). E a mesma doença nos topos de penhasco/parede de cave, rusturf, mirage, ever-grande e inside-ship.
>
> O padrão é um só: onde o prédio não usa o módulo novo de Centro/Mart/ginásio (esses estão bons em todo lugar), o telhado virou retângulo de padrão repetido que apaga cumeeira/beiral/contorno e funde com a fachada. Petalburg/Dewford/Mossdeep mostram que funciona quando o assembly é desenhado como conjunto.
>
> Pedido: refazer os assemblies de telhado dos prédios comuns/especiais — prioridade rustboro, mauville, slateport, fallarbor e frontier east/west; depois os cosméticos (lilycove, pacifidlog, sootopolis, fortree, lavaridge) e os topos de cave/rusturf/mirage/ever-grande/inside-ship. Critério de aceite novo: render visual prédio a prédio aprovado por mim antes de integrar — bin byte-idêntico não pega esse defeito. Nada do que já foi aprovado numericamente muda; é retrabalho de arte, não de layout.
>
> Sem pressa de responder se estiver nos especiais — mas esses exteriores não integram como estão.
