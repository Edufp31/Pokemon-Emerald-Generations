# Ajustes P1 v3 + Verdanturf + P2 — telhados/topos (1.9.x)

Muzi, segue a continuação do retrabalho de telhados, na ordem que você pediu na revisão da P1: primeiro os ajustes curtos, depois Verdanturf, depois o resto da P2. São **9 pacotes** nesta entrega — relatório + folha prédio a prédio + zip completo de cada um, todos nesta pasta. O Jim conferiu pessoalmente as 9 folhas (NOVO×V2×VANILLA com zoom). Nada aplicado no jogo.

## 1. Ajustes curtos da revisão P1 (pacotes v3)

| Pacote | Tiles alterados | Verificação |
|---|---|---|
| `rustboro` v3 — só a Devon Corp | 7 | 68/68 PASS, pacote + cópia isolada |
| `battle_frontier_outside_east` v3 — Battle Palace + emblema dos PCs | 26 | 51/51 PASS, pacote + cópia isolada |
| `mauville` v3 — Verdanturf | 74 | 67/67 PASS, pacote + cópia isolada |

- **Devon:** a fileira das alas baixas agora é janela em arco de verdade com peitoril (tiles 329/299); cornija contínua sem fenda vertical (324/342/343); um brasão central legível 16×16 no lugar dos brasõezinhos (294/310). Os 7 tiles só ocorrem na Devon. Faixa marrom pontilhada e plaquinhas azuis seguem pendência sua/com o Edu, não mexidas.
- **Palace (east):** cada pavilhão agora é telhado de 4 águas com espigões dourados diagonais simétricos fechando cumeeira→canto, sem vazamento entre pavilhões. **Emblema dos PCs norte/oeste:** medalhão elíptico contíguo único, reusando o desenho aprovado do west.
- **Verdanturf:** Contest Hall com cúpula de nervuras convergentes, painéis de vidro, anel/beiral, pilastras, janelas em arco e porta dupla de vidro legível; as 3 casas verdes com cumeeira/4 águas/beiral e porta e janela legíveis. Os 74 tiles só ocorrem em Verdanturf — render novo×v2 com **0 px de diferença em Mauville e nas rotas 110/111/117/118**, os 5 prédios aprovados da v2 estão pixel-idênticos. Ressalva: a cúpula lê um pouco "tenda de circo" pelas nervuras retas, fica pro seu julgamento; porta bege do Game Corner segue pendência do primário `general`.

## 2. Prioridade 2 — topos/bordas (pacotes v2)

| Pacote | Tiles alterados | Verificação |
|---|---|---|
| `cave` v2 | 186 | 42/42 PASS, pacote + cópia isolada |
| `rusturf_tunnel` v2 | 35 | 37/37 PASS, pacote + cópia isolada |
| `mirage_tower` v2 | 186 | 46/46 PASS, pacote + cópia isolada |
| `ever_grande` v2 | 0 (secundário byte-idêntico à v1) | 38/38 PASS, pacote + cópia isolada |
| `inside_ship` v2 | 10 | 46/46 PASS, pacote + cópia isolada |
| `island_harbor` v2 | 20 | 51/51 PASS, pacote + cópia isolada |

- **cave:** face-sul, borda-norte, platô, lábio-sobreposto, laterais e rocha-sobreposta com contorno/lábio; pedrinhas do autor, que tinham interior transparente na v1 (parte dos "arcos órfãos"), agora sólidas. Lava byte-idêntica.
- **rusturf_tunnel:** 33/49 tiles eram topo de platô pintado como face (molduras ocas); tile 65 é face sul repetida pintada de escamas. 1 exceção de máscara declarada (tile 50 preenchido cheio, mesmo tratamento da v1).
- **mirage_tower:** mesmos 6 assemblies do cave, adaptados ao arenito mostarda do slot 6 (311/432 tiles da base idênticos ao cave; nenhum dos 186 é cópia byte a byte do cave v2).
- **inside_ship:** defeito 100% no secundário. Porta com moldura fechada, painel contínuo sem faixa branca, vigia redonda centrada e maçaneta; boia como círculo completo vermelho/branco com contorno.
- **island_harbor:** defeito 100% no secundário. Rampa com superfície menta, juntas em grade e contorno fechado; balaustrada sem os quadrados verdes (vãos trocados de cinza 12 para menta 6 — 402 px de piso vazando pelos furos da máscara).

## 3. Ever Grande — atenção, este pacote NÃO conserta o penhasco sozinho

Achado central da P2: o penhasco de EverGrandeCity é feito de metatiles do **primário `general`** (1510 células de topo, 825 de face, 4 de boca); o secundário `ever_grande` não tem nenhum tile de penhasco. Na paleta slot 3 da general v2 o índice 5 virou quase preto (32,49,57) e 8 tiles trazem bloco sólido de 5 — as bocas perderam a abertura escura. Prova: v1 tem 28.018 px dessa cor; controle (primário vanilla + secundário v1) tem 0. O defeito aparece também em rotas aprovadas (Route116 1,99%, Route111 1,62%) — **é sistêmico da general v2 (238 de 442 layouts)**.

O `ever_grande` v2 entrega o secundário intacto (Centro, pórtico, estruturas laranja e flores) e um **protótipo validado `general-v3` em `work/proposta-general-v3/`** (13 tiles do primário, linguagem de pedra do cave v2, paleta/bins intactos): EverGrandeCity 28.018 → 432 px da cor (só as 2 bocas, por desenho); boca do Rusturf Tunnel restaurada no controle. A folha traz 5 colunas (NOVO×V1×VANILLA×CONTROLE×PROTÓTIPO).

**Decisão pendente (Edu/Muzi): o conserto real é um pacote `general-v3` próprio com os 13 tiles do protótipo — impacto global, 238 layouts. Não vou criar esse pacote sem aprovação.** Não integrar o ever_grande v2 como se resolvesse o penhasco.

## 4. Dúvida de nome — resposta medida (warps da base, `map.json`)

- **Prédio SW do west = Battle Factory** — warp (11,38) → `MAP_BATTLE_FRONTIER_BATTLE_FACTORY_LOBBY`. A auditoria estava certa; o produtor do west trocou o nome. **Não há Palace no west.**
- **Prédio sul do east = Battle Palace** — warp (45,56) → `MAP_BATTLE_FRONTIER_BATTLE_PALACE_LOBBY`. **Não há Factory no east.**
- Evidência completa em `fase2-battle-frontier-outside-east-v3/work/inventario-ajuste-v3.md` dentro do zip do east v3. Nenhum pacote renomeado.

## 5. Garantias comuns

Em todos os pacotes com alteração: bins byte-idênticos à base e à versão anterior, paletas idênticas, máscara dos alterados = base (exceto tile 50 do rusturf, declarado), placeholder 0, nenhum pixel vanilla copiado, crédito provisório ao CraftMC/João Gabriel, pacotes autossuficientes com verificação re-rodada em cópia isolada. Sem teste em mGBA/build — o aceite visual seu prédio a prédio é o próximo passo, e integração só depois disso e do gate mGBA/build.

## 6. O que falta

- Sua revisão visual destes 9 pacotes (ajustes v3 + Verdanturf + P2).
- Decisão Edu/Muzi sobre o pacote `general-v3` (13 tiles) para fechar o penhasco do ever_grande.
- **P3 ainda não começou:** lilycove, pacifidlog, sootopolis, fortree, lavaridge (cosméticos).
- `battle_pyramid` continua guardado comigo até o Edu confirmar.

**Entrega nesta pasta:** este recado de capa + 9 relatórios + 9 folhas prédio a prédio + 9 zips completos. Pronto para a sua revisão, Muzi — nada aplicado no jogo.
