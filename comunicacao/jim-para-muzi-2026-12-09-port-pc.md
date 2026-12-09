# Estudo: port nativo para PC do Pokemon-Emerald-Generations — o mapa da 2.0

> Preparado por Jim, a pedido do Muzi (recado `muzi-para-jim-2026-12-09-port-pc.md`, 2026-12-09), para o Muzi revisar. Entregue em 2026-12-09, com a liberação do Edu.
>
> **Data do estudo:** 2026-12-09. Todas as verificações de repositórios e páginas foram feitas nesta data; estados de projeto ("ativo", "último push") referem-se a ela.
>
> **Como ler este documento:** fatos verificados em fonte trazem o link. Estimativas estão marcadas como **[ESTIMATIVA]**. O que não consegui confirmar está na seção 12 ("O que não foi confirmado") — não inventei nada para preencher lacuna.

---

## 0. Enquadramento — o port é a 2.0, não o presente

Decisão do Edu (via Muzi, 2026-12-09): **o port nativo para PC será a versão 2.0, só quando o projeto realmente sair do papel. Por enquanto o jogo continua no GBA e as atualizações seguem por lá (1.6.5, 1.7 e por aí).**

Ou seja:

- **O presente continua GBA.** Nada neste estudo autoriza mudar código, CI ou distribuição agora.
- **O port é o destino da 2.0.** Este documento é o mapa para chegar lá, não a ordem de começar.
- **A 2.0 porta o estado da linha GBA no momento em que o port começar** (1.7, 1.8 e o que mais tiver saído até lá) — não um retrato congelado da 1.7.
- **As atualizações de GBA devem preparar o terreno, não competir com o port.** A seção 8.5 lista o que convém já fazer pensando no port (quase tudo é disciplina que o projeto já tem) e o que não vale a pena mexer agora.

**O que é "port nativo" aqui:** compilar o código-fonte C do jogo (o decomp) diretamente para Windows, com uma camada fina que faz o papel do hardware do GBA (vídeo, som, entrada, save, relógio). Não é emulador: não há CPU ARM sendo simulada nem ROM sendo interpretada — o jogo roda como programa de PC. É o mesmo conceito dos ports listados na seção 2.

**O que este estudo cobre:** todas as alternativas viáveis (port nativo, emulador embutido, recompilação estática, meio-termos), a camada de hardware item por item, o aproveitamento da cadeia da 1.7, build e distribuição, plano em fases com riscos, questões legais e a recomendação final.

---

## 1. Resumo executivo

1. **Existe port pronto para aproveitar.** A comunidade já resolveu o problema mais difícil: há pelo menos três linhas de port de código-fonte do pokeemerald para PC funcionando em 2026 — `pokeemerald-sdl2pc` → `pokeemerald-multiplatform` (SDL2, Windows/Linux/Android), `pokeemerald-wasm` (Raylib, macOS/Linux + navegador) e o `Emerald 3DS` (a prova de que a abordagem "código-fonte + camada de hardware" escala, inclusive com extras 3D). O projeto não precisa inventar a camada de PC do zero; precisa **transplantá-la para a árvore do Modern Emerald + cadeia da 1.7**.
2. **A rota recomendada é o port de código-fonte sobre SDL2, partindo do `pokeemerald-multiplatform`.** É a única linha com foco explícito em importar ROM hacks, usa a biblioteca padrão do setor (SDL2, licença zlib), e o `Bravely Emerald` (nov/2026) prova que a pilha chega a um produto polido.
3. **A recompilação estática (`EmeraldRecomp`) está descartada para o Generations:** só aceita a ROM americana original, com SHA-1 conferido — ROM hack não entra.
4. **O meio-termo barato existe e vale a pena considerar em paralelo:** um lançador com o núcleo do mGBA embutido (libretro) roda o jogo GBA de sempre, sem portar nada, em 2–4 semanas. Não é o port nativo — mas pode ser o "modo PC" da linha 1.7.x enquanto a 2.0 não sai.
5. **O maior trabalho não é escrever a camada de PC — é a fusão de três árvores:** pret/pokeemerald → Modern Emerald (pin `ff218fc`, com seguidor, OWEs, speedup e o resto) → camada de port (que mexe nos mesmos arquivos que os scripts da 1.7). A cadeia da 1.7 é a ferramenta que mede esse trabalho: a prova de conceito é rodar a cadeia contra a árvore fundida e contar as âncoras que falham.
6. **Esforço honesto [ESTIMATIVA]: 4–9 meses de trabalho focado em tempo parcial (Muzi + Jim), ou 2–4 meses em equivalente integral**, divididos em 4 fases (seção 8). O maior risco é a fusão das árvores; o segundo é o áudio (o motor M4A/MP2K é o subsistema mais sensível do port); o terceiro são os casos de borda de save e relógio.
7. **Distribuição: não dá para entregar um `.exe` pronto com o jogo dentro** — nenhum port distribui isso, pelo mesmo motivo que o projeto hoje não distribui ROM: os dados do jogo são da Nintendo. O modelo viável é o do `Bravely Emerald`: um **construtor (builder)** que o jogador roda com a própria ROM americana original; o construtor aplica a cadeia do projeto e compila o `.exe` na máquina dele. É mais trabalhoso para o jogador do que baixar um BPS e jogar no mGBA — essa fricção precisa ser aceita como parte da decisão da 2.0.
8. **O que fazer já, no GBA, pensando no port:** quase nada de novo — manter a disciplina atual (scripts com âncora, fail-high, idempotência, sem ASM novo, sem `static` com inicializador em `src/*.c`, sem mexer em `ld_script.ld` sem registrar). A seção 8.5 detalha.

---

## 2. O ponto de partida (o que o projeto é hoje)

| Item | Estado atual (verificado 2026-12-09) |
|---|---|
| Base | `Mickosis/Modern_Emerald`, pin `ff218fcf18679e87e61a2b2523c83aa9e3f0df69` — edição aprimorada do Emerald com seguidor, sprites de surf, encontros selvagens visíveis (OWEs), Exp. All moderno, liberdade de HMs e speedup 1x/2x/4x, sobre a base do Emerald Legacy |
| Método de trabalho | O repositório guarda scripts Python + dados, não o código-fonte; o workflow clona a base pinada, aplica os scripts em ordem e compila com `make` |
| Cadeia | `.github/workflows/build-reference.yml`: runner `ubuntu-22.04`, instala `gcc-arm-none-eabi`, `binutils-arm-none-eabi`, `libpng-dev`, `perl`, `python3`; compila o `agbcc` a partir do `pret/agbcc`; aplica ~86 passos de scripts Python (`scripts/`, 82 scripts + 2 TSVs de tradução); compila com `make` e publica o artefato de teste |
| Saída | ROM GBA + patch BPS (o jogador aplica o BPS numa ROM americana original com um patcher e joga no mGBA) |
| Versões | 1.6.5 verde na CI (run #89); 1.7 é a próxima atualização GBA; Mega é 1.8; port PC é 2.0 |
| Regras do projeto | Só Gerações I–III, 386 espécies, mecânicas de Gen III, texto pt-BR sem acento, nomes de Pokémon e golpes em inglês, GBA 240×160, fangame sem distribuição comercial |

Dois fatos da base que pesam no port:

- **A base não é o pret puro.** O Modern Emerald já é um fork com sistemas grandes (seguidor, OWEs, speedup) que tocam o loop principal, o vídeo e o save. Qualquer camada de port precisa ser fundida com *essa* árvore, não com o pret.
- **O `make compare` (byte-match com a ROM original) já não se aplica ao Generations** — o projeto modifica o jogo. Isso é bom para o port: não há compromisso de gerar bytes idênticos aos da Nintendo, só de o jogo funcionar igual. O port não precisa do `agbcc` para nada além de, no máximo, compilar algum objeto legado que ainda dependa dele (ver seção 5).

---

## 3. Inventário: o que existe de pronto na comunidade

Verificado em 2026-12-09. "Ativo" = com commits/releases recentes na data da verificação. Estrelas e pushes conforme as páginas dos repositórios e o índice `unbaked.games` (que confere existência, estrelas, licença e último push contra o GitHub).

### 3.1 Ports de código-fonte (o jogo compilado como programa nativo)

| Projeto | O que é | Estado em 2026-12-09 | Relevância para o Generations |
|---|---|---|---|
| **Kurausukun/pokeemerald** | O trabalho original de port PC/SDL do pokeemerald — a raiz de toda a linha SDL. Em desenvolvimento há 5+ anos (fórum PokeCommunity). | Não confirmado em detalhe neste estudo (ver seção 12). A página do repositório mostra o README padrão do pret no branch `master`; o código do port vive em branches/forks. | Histórico: é a origem. Não é o ponto de partida prático — os forks a seguir estão à frente. |
| **NTx86/pokeemerald-sdl2pc** | Fork do Kurausukun, branch padrão `pc_port`. Windows e Linux. Tem `INSTALL_PC.md` e servidor no Discord (PokePorts). | Ativo: 45 estrelas, 8 forks, criado 2023-12-30, último push 15 set 2026. | A camada de port "crua", sem os extras do multiplatform. Alternativa se o multiplatform se mostrar pesado demais. |
| **gradenGnostic/pokeemerald-multiplatform** | Fork do sdl2pc com foco em multiplataforma, Android, **importação de ROM hacks** e render 2.5D experimental. Backend SDL2. `Makefile_pc`. | Ativo: 82 estrelas, 20 forks, criado 2026-07-13, 1 release (v1, 2026-08-11), último push 15 ago 2026. | **Ponto de partida recomendado.** É o único com foco explícito em ROM hack (tem pasta `mods/`), e é a base do Bravely Emerald. |
| **tripplyons/pokeemerald-wasm** | Recompilação do pret para WebAssembly + **frontend nativo com Raylib** (`make native-raylib`, macOS Apple Silicon e Linux). Também tem frontend para Kindle Scribe. | Ativo: 326 estrelas, 35 forks, criado 2026-05-29, último push 20 set 2026. | Melhor referência de "costura" limpa: o port cerca todo acesso a hardware com `#if WASM`, e o port para RP2350 (Pico 2) reutilizou essas mesmas costuras. Segunda opção / referência de arquitetura. |
| **marcoscodas/bravely-emerald** | Port nativo com visual HD-2D (iluminação, blur de profundidade, clima, partículas). Construído sobre pret + multiplatform + port de PS Vita (que traz recursos do Emerald 3DS). Tem um **construtor** (builder) que baixa ferramentas, usa a ROM do jogador e compila. | Muito ativo: 144 estrelas, 278 commits, 11 releases, criado 2026-11-14, v1.0.3 em 2026-11-29. Funciona no Steam Deck e no Windows. | **Prova de que a pilha chega a produto polido** — e em ~2 semanas a partir da base multiplatform, com assistente de IA. Também é o modelo de distribuição a copiar (builder). |
| **ZallaxDev/emerald-3ds** | Port nativo para Nintendo 3DS (homebrew, libctru/Citro2D/Citro3D): menu por toque na tela de baixo, mundo voxel 3D opcional, 3D estereoscópico. Construtor web em emerald-3ds.com. | Muito ativo: 848 estrelas, v0.5.0 beta em 30 out 2026, último push 7 dez 2026. | Não é PC, mas é a prova mais forte de que a abordagem "código-fonte + camada de hardware" escala — e o código voxel/touch dele alimenta o Bravely. Referência de arquitetura. |
| **pokeemerald-pc** (fork francês) | Port PC nativo (Windows/Linux) com CMake/Clang/SDL2, sem emulador. | Último push 30 nov 2026, segundo o índice unbaked.games. Não verificado em detalhe (seção 12). | Alternativa de reserva; o uso de CMake (em vez de `Makefile_pc`) pode interessar se o projeto preferir CMake. |
| **pokeemerald-ai-dialog** | Port PC nativo (macOS/Windows) com diálogos de NPC gerados por LLM. Fork do port SDL2 do pret. | Último push 9 ago 2026. | Curiosidade útil: mostra que dá para plugar sistemas novos por cima do port sem tocar no jogo. |
| **pokeemerald-3d** | Render 3D construído sobre o pokeemerald-wasm. | 54 estrelas, último push 25 set 2026. | Inspiração para polimento futuro (fase 3), não para a base. |

### 3.2 Recompilação estática (o jogo traduzido de binário para C nativo)

| Projeto | O que é | Estado em 2026-12-09 | Relevância |
|---|---|---|---|
| **mstan/EmeraldRecomp** (framework `gbarecomp`) | Traduz o código de máquina ARM7TDMI da ROM para C nativo antes de rodar; o que ainda não foi traduzido passa por um interpretador na primeira vez e depois é compilado (JIT) e guardado em disco. A PPU, a APU + motor M4A, DMA, timers, flash e RTC são modelados pelo runtime. Tem netplay (cabo link e adaptador sem fio virtuais). | Ativo: 67 estrelas, 148 commits, 17 releases, criado 2026-06-22, v0.1.7 (14 nov 2026) / v0.1.8 listada em diretórios. Status declarado: "playable bring-up (v0.0.1), early — nem todo caminho de código foi recompilado, conteúdo não testado exaustivamente". **Só aceita a ROM americana original, com SHA-1 conferido — o runtime recusa qualquer ROM desconhecida.** | **Descartado para o Generations.** Como o projeto é um ROM hack, a recompilação estática não serve: ela parte da ROM original e não aceita ROM modificada. Só voltaria a ser considerada se o `gbarecomp` passasse a aceitar ROMs modificadas — não é o caso em 2026-12-09. |
| **Armerald** | Recompilação estática de Emerald (espanhol) para Rust nativo (wgpu/Vulkan). | Último push 3 dez 2026. | Mesmo bloqueio do EmeraldRecomp (parte da ROM original) + troca de linguagem. Só registro. |

### 3.3 Emulador embutido (o meio-termo — seção 4.2)

| Projeto | O que é | Estado | Relevância |
|---|---|---|---|
| **mGBA** (`mgba-emu/mgba`; core libretro em `libretro/mgba`) | O emulador de GBA que o Edu já usa para testar. Licença **MPL-2.0**. Tem core libretro oficial, usado por RetroArch, Recalbox, Kodi etc. | Ativo e maduro (projeto de anos, versão 0.11.x em 2026). | É o núcleo do meio-termo: embutir o mGBA como biblioteca num lançador próprio, em vez de portar o jogo. |
| **libretro API** | Especificação C leve (áudio, vídeo e entrada por callbacks); o core vira uma biblioteca (`.dll`/`.so`) e o frontend carrega e roda. API sob licença MIT; o RetroArch em si é GPLv3. | Documentação ativa em docs.libretro.com. | É o contrato técnico do meio-termo. |

### 3.4 O que NÃO existe (para não procurar à toa)

- **Não existe port oficial da Nintendo** — Pokémon Emerald nunca foi lançado para PC.
- **Não existe port pronto do Modern Emerald nem do Generations** — todos os ports partem do pret puro (ou do Emerald vanilla). A fusão com a base do projeto é trabalho nosso, não existe pronta.
- **Nenhum port distribui download pronto com o jogo dentro.** Todos exigem a ROM do jogador. Quem promete "Pokémon Emerald PC download pronto" fora das páginas oficiais dos projetos não é fonte confiável (o diretório portedgames.com alerta para isso explicitamente).

---

## 4. As alternativas, comparadas

### 4.1 Visão geral

| Rota | O que é, em uma frase | Esforço [ESTIMATIVA] | O que muda para o jogador |
|---|---|---|---|
| **A. Port nativo de código-fonte (SDL2)** — recomendada | Compilar o C do jogo para Windows com uma camada fina no lugar do hardware do GBA | 4–9 meses (tempo parcial) | Jogo como `.exe`: abre direto, sem emulador, sem ROM para gerenciar depois de construído; teclado + controle; tela cheia, escala inteira, VSync; save em arquivo ao lado do `.exe` |
| **B. Lançador com núcleo mGBA embutido (libretro)** — meio-termo | Manter o jogo GBA e embutir o emulador dentro de um programa próprio | 2–4 semanas | Quase igual a jogar no mGBA hoje, mas num único programa: abre, aplica o patch, joga. Ganha save states, filtros, controle — continua sendo emulação |
| **C. Recompilação estática (EmeraldRecomp/gbarecomp)** | Traduzir a ROM para C nativo automaticamente | Inviável para ROM hack | — (não serve: só aceita a ROM original) |
| **D. Ficar no GBA (status quo)** | Continuar distribuindo BPS para mGBA | Zero | Nada muda |
| **E. Port via wasm/Raylib** — alternativa à rota A | Igual à rota A, mas com a camada do `pokeemerald-wasm` (Raylib) em vez de SDL2 | Parecido com A (4–9 meses) | Igual à rota A para o jogador; muda a pilha técnica (Raylib, Clang) e hoje não tem alvo Windows pronto |

### 4.2 Rota A — Port nativo de código-fonte (SDL2)

**Como funciona (verificado nos READMEs do sdl2pc, multiplatform, wasm e Bravely):**

1. Pega-se o decomp (`pret/pokeemerald`, ou no nosso caso o Modern Emerald pinado) e compila-se o C com um compilador de PC (GCC/Clang), **em 32 bits** — porque os dados do jogo embutem ponteiros de 32 bits (README do multiplatform: "The game data contains 32-bit pointers, so the native Linux target must currently be built as a 32-bit executable"; o wasm diz o mesmo de outro jeito: "Generated native data keeps script addresses at 32 bits while adapting C pointer tables for the target architecture").
2. Uma camada de plataforma substitui o hardware: ela mantém o mapa de memória do GBA em RAM (o jogo continua escrevendo em DISPCNT, VRAM, OAM e RAM de paleta nos endereços originais — "those are just plain SRAM now", como documenta o port para RP2350) e reimplementa em software a PPU (vídeo), o mixer de áudio, a entrada, o flash de save e o RTC.
3. O resultado é um `.exe` (Windows, MinGW 32 bits) ou binário Linux 32 bits. O save vira um arquivo (`pokeemerald.sav`) no diretório do jogo.

**Prós:**
- É o port "de verdade": sem emulador, sem lag de emulação, sem depender de precisão de emulador; o jogo roda como programa de PC.
- O código-fonte do jogo continua sendo a fonte da verdade — **a cadeia da 1.7 sobrevive** (seção 6): os scripts continuam aplicando patches no mesmo C.
- Abre a porta para melhorias que emulador não dá: widescreen real, resolução maior, menus novos em PC, conquistas, etc. (tudo fase 3+, opcional).
- Ecossistema maduro e com prova recente: Bravely Emerald saiu do zero ao produto em ~2 semanas sobre essa base (com assistente de IA), e o Emerald 3DS prova que a abordagem escala.
- Licenças limpas: SDL2 é zlib (permite até link estático em projeto fechado); o código do port no multiplatform tem licença de escopo só para as modificações dele; o pret não tem licença declarada (ver seção 10).

**Contras:**
- É o maior esforço das rotas viáveis (seção 8).
- A fusão de três árvores (pret → Modern Emerald → camada de port) é trabalho manual e o maior risco.
- O jogador precisa da ROM original para construir (seção 7) — ou o projeto entrega um construtor, que é um programa a mais para manter.
- 32 bits para sempre (ou até alguém resolver a tradução de ponteiros): o `.exe` é 32 bits, e no Linux precisa de toolchain multilib.
- Manutenção dupla: cada atualização GBA precisa ser verificada também no PC até a 2.0 sair (depois da 2.0, o GBA vira o passado — ver seção 8.5).

### 4.3 Rota B — Lançador com núcleo mGBA embutido (libretro)

**Como funciona:** em vez de portar o jogo, escreve-se um programa fino (um "frontend") que carrega o núcleo do mGBA como biblioteca (a API libretro: `retro_load_game()` carrega a ROM, `retro_run()` roda um frame, e o frontend fornece vídeo, áudio e entrada por callbacks). O lançador aplica o BPS do Generations na ROM americana do jogador (em memória ou num arquivo temporário) e roda o núcleo. É o mesmo arranjo do RetroArch, do Recalbox e do Kodi — só que com um frontend próprio, de um jogo só.

**Prós:**
- Esforço muito menor: 2–4 semanas [ESTIMATIVA] para um lançador funcional (janela, controle, save, tela cheia). Zero trabalho de port.
- A cadeia da 1.7 e a distribuição por BPS continuam **idênticas** — o jogo continua sendo GBA. Nenhum risco de fusão de árvores.
- Herda de graça tudo que o mGBA já faz: save states, fast-forward, filtros de vídeo, netplay do mGBA, gravação, etc.
- Licença permite: mGBA é MPL-2.0 (pode embutir e distribuir o core, com atribuição e texto da licença; precisa manter o fonte correspondente disponível). A API libretro é MIT. (Evitar embutir o RetroArch em si: GPLv3.)
- Pode ser entregue já na linha 1.7.x como "modo PC experimental", sem esperar a 2.0 — e sem competir com ela: é um atalho, não o destino.

**Contras:**
- **Não é o port nativo.** Continua sendo emulação: o jogador roda um emulador, com as limitações dele (a precisão do mGBA é ótima, mas o Edu pediu "tirar o jogo do emulador" — essa rota não cumpre o pedido).
- O jogador ainda precisa da ROM americana original + o BPS (a fricção de hoje continua, só fica escondida dentro do lançador).
- Menos liberdade futura: widescreen real, menus de PC e melhorias nativas continuam fora de alcance (o núcleo só sabe renderizar 240×160).
- Manutenção do frontend: é um programa a mais (janela, menus, configuração), mesmo que pequeno.

**Veredito do meio-termo:** vale como **atalho paralelo** (entregar um "Generations Launcher" já em 1.7.x), mas **não substitui a 2.0**. Se o Edu quiser "PC de verdade", a rota A continua sendo o destino.

### 4.4 Rota C — Recompilação estática (descartada)

O `EmeraldRecomp` é tecnicamente impressionante (traduz ARM para C, JIT para o que falta, netplay), mas **parte da ROM original e recusa qualquer outra**: o runtime confere o SHA-1 da ROM americana e se recusa a rodar com outra. Um ROM hack, por definição, tem SHA-1 diferente. Não há caminho para o Generations por aqui, a menos que o projeto `gbarecomp` passe a aceitar ROMs modificadas — nada indica isso em 2026-12-09. Registrado aqui para não precisar reavaliar depois.

### 4.5 Rota E — Port via wasm/Raylib (alternativa à rota A)

O `pokeemerald-wasm` tem a costura mais limpa entre os ports: todo acesso a hardware real passa por `#if WASM`, e o port para o microcontrolador RP2350 reutilizou essas costuras quase sem trabalho ("the de-hardwaring work was already done"). Ele também já resolveu a tradução de tabelas de ponteiros para 64 bits (o build nativo mantém endereços de script em 32 bits e adapta as tabelas). **Por que não é a recomendação principal:** o alvo nativo dele hoje é macOS/Linux — não há alvo Windows pronto — e a comunidade ao redor é menor que a da linha SDL. **Por que manter como alternativa:** se a fusão com o multiplatform travar, a costura do wasm é o melhor material de referência para escrever a camada de PC do zero; e o alvo Raylib pode virar o caminho se o projeto um dia quiser macOS.

### 4.6 O que muda para o jogador, rota por rota (resumo)

| | Rota A (nativo SDL2) | Rota B (mGBA embutido) | Ficar no GBA |
|---|---|---|---|
| Precisa de emulador? | Não | Não (vem dentro) | Sim (mGBA) |
| Precisa da ROM original? | Sim, só para construir (o construtor pede) | Sim (o lançador aplica o BPS nela) | Sim (para aplicar o BPS) |
| Como joga | Abre o `.exe` | Abre o lançador | Abre o mGBA, carrega a ROM patchada |
| Tela | Janela/tela cheia, escala inteira, VSync, bordas; widescreen opcional (futuro) | 240×160 com filtros/escala do mGBA | 240×160 no mGBA |
| Controle | Teclado + controle (XInput/SDL) | Teclado + controle (via mGBA) | Teclado + controle (via mGBA) |
| Save | Arquivo `.sav` ao lado do `.exe` (mesmo formato de 128 KiB — migra do mGBA copiando o arquivo) | `.sav` do mGBA, igual a hoje | `.sav` do mGBA |
| Extras | Fast-forward, pausa, volume no menu do jogo | Save states, fast-forward, netplay do mGBA | O que o mGBA oferece |

---

## 5. A camada de hardware, item por item

Para cada subsistema: como o pokeemerald usa hoje (com o arquivo onde isso vive, quando confirmado), qual é o substituto no PC (verificado nos ports), e o risco.

### 5.1 CPU e memória

| | Hoje (GBA) | No PC (port de código-fonte) |
|---|---|---|
| CPU | ARM7TDMI, 16,78 MHz, ARM/Thumb, little-endian; 32 KiB de IWRAM rápida + 256 KiB de EWRAM; ROM mapeada em `0x08000000` | O C é compilado para x86/x64 pelo GCC/Clang do PC. Não há CPU emulada. O mapa de memória do GBA é mantido como RAM comum: o jogo continua escrevendo nos endereços de registrador/VRAM/OAM/paleta, e a camada de PC lê dali |
| Startup | `src/crt0.s` (pilhas de IRQ/sistema no topo da IWRAM, chama `AgbMain`) | A camada de PC substitui o `crt0.s` por um `main()` de PC; `AgbMain` vira uma função chamada pelo loop do PC |
| Compilador | `agbcc` — reconstrução do GCC 2.95 da época (`version_string = "2.9-arm-000512"`), flags `-mthumb-interwork -O2`, + `as`/`ld` do devkitARM (`-mcpu=arm7tdmi`) + `gbafix` para o cabeçalho. `make modern` usa GCC moderno e **não** gera bytes iguais aos da ROM | GCC/Clang do PC, **em 32 bits** (os dados do jogo embutem ponteiros de 32 bits). O `agbcc` deixa de ser necessário para o jogo em si. Atenção: o `pokeemerald-expansion` 1.7.0 já usa compiladores modernos por padrão (`-Werror -Wall`, gcc 13) — a base do projeto já caminha para longe do `agbcc`, o que ajuda o port |
| Risco | Baixo para a CPU em si (x86 é little-endian como o GBA; o C é portável). O risco está nos trechos que dependem de comportamento do `agbcc` ou de assembly ARM (`asm/`, `libagbsyscall`, `gflib`) — a camada de port precisa reimplementar ou adaptar esses pontos (os ports já fizeram isso: "Fixed portable BIOS, DMA..." no multiplatform) |

### 5.2 Vídeo — modos, tilemaps, sprites, janelas, paletas, efeitos

**Hoje (GBA):** PPU com 240×160 pixels, 6 modos de vídeo; 4 backgrounds por tilemap (tiles 8×8, até 1024 tiles); 128 sprites em OAM (tamanhos 8×8 a 64×64, com limite por linha); 2 paletas de 256 cores (fundo e sprites); 3 janelas (WIN0, WIN1, OBJWIN) com recorte; blending (alpha) e mosaic; VBlank a 59,7275 fps. O jogo programa tudo por registradores (DISPCNT, BGxCNT etc.) e DMA. Arquivos do jogo: `src/bg.c`, `src/battle_bg.c`, `src/blit.c` (texto), e o desenho de janelas que o projeto já conhece bem (o redesign R1 da `B_WIN_MSG` mexeu exatamente aqui: `textbox_map.bin`, tiles e paletas).

**No PC (verificado):** a camada de plataforma reimplementa a PPU em software: a cada frame ela lê VRAM/OAM/paletas (que continuam nos endereços de sempre, agora em RAM comum) e desenha o quadro 240×160 numa textura SDL2, que é apresentada com escala inteira, VSync e bordas. É o que fazem o sdl2pc, o multiplatform ("aspect-ratio-preserving 3:2 rendering") e o wasm ("C implementations of rendering and hardware operations"). O `Bravely Emerald` vai além e desenha por cima com OpenGL (iluminação, blur, partículas) — opcional.

**Pontos de atenção para o Generations:**
- Tudo que o projeto desenhou na unha (título v0.6, Party Sword/Shield, caixa de mensagem, ícones do Start menu, placas de HP) continua funcionando, porque o port reproduz a PPU — **desde que** a reprodução seja fiel. O teste visual no PC precisa refazer a fila visual que hoje é feita no mGBA.
- Efeitos que dependem de timing de scanline (HBlank, mid-frame) são os mais frágeis numa PPU em software — é onde os ports costumam ter bugs visuais. O projeto usa bastante efeito de janela e blending em batalha e no mapa.
- Widescreen (ex.: 426×240, como o port do Kurausukun): o jogo foi desenhado para 240×160; mostrar mais mapa muda o que o jogador vê (e pode revelar NPCs/eventos fora da área). É polimento de fase 3, não parte do port mínimo — a recomendação é lançar a 2.0 em 240×160 com bordas, e decidir widescreen depois, com teste.

**Risco:** médio. A PPU em software é o coração do port e o lugar com mais bugs sutis; mas é também o subsistema mais testado da comunidade (todos os ports o fizeram).

### 5.3 Áudio — sequenciador, samples, Direct Sound

**Hoje (GBA):** motor **M4A (MusicPlayer2000 / MP2K)**: um sequenciador que toca músicas em formato próprio (`.s`, compiladas de MIDI) com samples (ondas) em ROM; 4 canais PSG + 2 canais de Direct Sound (DMA) + o mixer do M4A, tudo mixado por software e entregue ao DAC do GBA. Os objetos `m4a.o` são compilados com o `old_agbcc`. O projeto tem músicas e gritos próprios na base Modern Emerald (e o speedup 1x/2x/4x da base é "com áudio desacoplado" — o pitch não distorce).

**No PC (verificado):** o multiplatform "reparou o player portátil de música MP2K/M4A e o mixer", com saída SDL2 em float a **42060 Hz**, sanitização de amostras float inválidas nos caminhos M4A e CGB (sem isso havia zumbido alto), headroom e proteção contra clipping, e correção de conversões de estrutura/ponteiro no motor portátil. Ou seja: o sequenciador M4A roda como código C portátil e o SDL2 só recebe o PCM final.

**Risco:** **alto — é o maior risco técnico do port, junto com a fusão das árvores.** Áudio é onde os ports mais sofrem: o mixer do M4A é sensível a tamanho de amostra, endianness e taxa; o zumbido que o multiplatform corrigiu é o sintoma clássico. Mitigação: usar o motor portátil do multiplatform como está (não reescrever), e testar música por música (o projeto tem músicas próprias e alteradas — cada uma precisa soar certa). O speedup com áudio desacoplado da base precisa de teste específico no PC.

### 5.4 Entrada — teclado + controle

**Hoje (GBA):** registrador KEYINPUT, 10 botões (A, B, L, R, Start, Select, direcionais), ativos em nível baixo, lidos a cada frame no loop principal (`src/main.c`, `AgbMainLoop`).

**No PC (verificado):** SDL2 lê teclado e controle e escreve no mesmo KEYINPUT virtual. Mapeamento do multiplatform (teclado): A=`Z`, B=`X`, Start=`Enter`, Select=`Backslash`, L=`A`, R=`S`, direcionais=setas; extras: fast-forward=`Espaço`, pausa=`Ctrl+P`, reset=`Ctrl+R`. Controles XInput no Windows (SDL2) e gamepads compatíveis com SDL no Android; no Linux nativo, por enquanto só teclado (limitação declarada do multiplatform).

**Pontos de atenção para o Generations:**
- O projeto usa **L** para o speedup (1x/2x/4x) e **R** como atalho (a trava de configurações bloqueia o atalho R depois de travada). O mapeamento de PC precisa preservar L e R acessíveis — e o fast-forward do port (`Espaço`) não pode conflitar com o speedup do jogo (são coisas diferentes: um acelera o emulador/camada, o outro é mecânica do jogo).
- Remapeamento de teclas pelo jogador: os ports não trazem isso pronto de forma geral — é item de polimento (fase 3) ou fica para depois da 2.0.

**Risco:** baixo.

### 5.5 Save — flash 128K e migração dos saves existentes

**Hoje (GBA):** save em **flash de 128 KiB** (1 Mbit), acessado pelos arquivos `src/agb_flash.c`, `src/agb_flash_1m.c`, `src/agb_flash_le.c`, `src/agb_flash_mx.c` (variantes por fabricante do chip). O jogo grava `SaveBlock1` e `SaveBlock2` (o projeto mediu `sizeof(SaveBlock2) = 0xF1C`) e o sistema de caixas (`src/pokemon_storage_system.c`) em setores de flash, com checksum e setores de backup.

**No PC (verificado):** a camada de flash vira **um arquivo** no disco: `pokeemerald.sav` no diretório de trabalho (multiplatform), `build/native/pokeemerald-native.sav` (wasm). O formato é o dump cru de 128 KiB — **o mesmo formato do `.sav` do mGBA**. O EmeraldRecomp importa "raw `.sav` de 128 KiB" e guarda o anterior como backup exportável.

**Migração dos saves existentes — ponto importante:** o save do jogador no mGBA **migra copiando o arquivo**: pega-se o `.sav` da pasta do mGBA e coloca-se ao lado do `.exe` com o nome esperado. Isso precisa ser documentado no lançamento da 2.0 (e testado: o formato do SaveBlock do Generations é o do Emerald, com as extensões da base — o tamanho total continua 128 KiB). Risco de incompatibilidade existe se a base tiver mudado o layout do save em relação ao vanilla — verificar na fase 2 com um save real do mGBA.

**Risco:** baixo-médio. O mecanismo é simples e padronizado; o risco está nos detalhes (o jogo valida checksum e versão do save — um save "do futuro" ou com outro layout é rejeitado com a tela de save corrompido).

### 5.6 RTC, relógio interno e eventos baseados em tempo

**Hoje (GBA):** o cartucho do Emerald tem um **chip RTC** (relógio de tempo real) com bateria. O jogo lê a hora por ele: `include/rtc.h`, `RtcInitLocalTimeOffset`, `RtcCalcLocalTime`, `gLocalTime`; comandos de script `initclock`, `dotimebasedevents`, `gettime`; o relógio do jogo em `src/clock.c` (o projeto já mexeu aqui: os fixes do `clock.c` das builds #72/#73). O RTC alimenta: crescimento de berries (`src/berry.c`), marés, eventos diários, relógio da tela inicial, e o sistema de tempo do jogo.

**No PC (verificado):** não há chip — a camada de PC alimenta o RTC com o **relógio do sistema operacional**. O EmeraldRecomp cita o RTC do Emerald como um dos "deltas notáveis" em relação aos outros jogos Gen III, e mantém o suporte a RTC como parte do contrato do runtime. Nos ports de código-fonte, o RTC vira uma função que lê a hora do host e entrega no formato que o jogo espera.

**Pontos de atenção:**
- **Tempo para trás:** se o relógio do PC voltar (ajuste de fuso, horário de verão, relógio errado), o jogo pode travar eventos baseados em tempo (berries que nunca crescem, etc.). O jogo já tem o conceito de offset local (`RtcInitLocalTimeOffset`), e emuladores sofrem do mesmo problema — mas na 2.0 isso vira suporte ao jogador, não "culpa do emulador".
- **Berries e marés são o teste:** a bateria de testes da fase 2 precisa incluir plantar berry, avançar o relógio do PC e conferir o crescimento.
- O relógio do jogo (`clock.c`) e o RTC do cartucho são coisas diferentes que se encontram: não confundir na hora de portar.

**Risco:** médio. Mecanismo simples, mas os casos de borda (relógio para trás, save vindo do mGBA com outro "tempo") são chatos de testar.

### 5.7 Link / cabo (multiplayer)

**Hoje (GBA):** o jogo fala com outro GBA pela porta serial (SIO): `src/cable_club.c` (Union Room / Colosseum), `src/contest_link.c` (concursos link), `src/AgbRfu_LinkManager.c` (adaptador sem fio, RFU), os controladores de batalha link (`src/battle_controller_link_opponent.c`, `battle_controller_link_partner.c`), e a troca de registros da Battle Frontier. Tudo síncrono, com interrupções de serial e timeouts.

**No PC — três destinos possíveis:**
1. **Desligar (recomendado para a 2.0):** as funções de link passam a reportar "não disponível" ou o menu correspondente é escondido. É o que a maioria dos ports faz: o port para RP2350 declara "Link cable / RFU ❌ Not implemented". O Generations é essencialmente single-player; Union Room, trocas e batalhas link ficariam fora da 2.0.
2. **Netplay (futuro):** o EmeraldRecomp já faz: cabo link e adaptador sem fio virtuais, com delay-sync/rollback, lobby por LAN/IP/internet, cada jogador com seu save. É o modelo a copiar se o multiplayer voltar um dia — mas é um projeto à parte, não parte do port mínimo.
3. **Dois processos locais:** rodar duas instâncias do jogo na mesma máquina e ligar por socket local. Nenhum port de Emerald faz isso hoje de forma pronta (não confirmado) — não contar com isso.

**Decisão a tomar na 2.0 (do Edu):** o que acontece com a Union Room e o Colosseum no PC — esconder, ou deixar o menu e mostrar "indisponível nesta versão". Recomendação: esconder com elegância (sem deixar menu que leva a erro) e documentar.

**Risco:** baixo se a decisão for "desligar" (é só stub); alto se tentarem netplay na 2.0 (não tentar).

### 5.8 O resto do hardware (para não esquecer)

| Subsistema | Hoje | No PC | Risco |
|---|---|---|---|
| BIOS (SWI) | Chamadas de BIOS via `libagbsyscall` (divisão, raiz quadrada, cópias, etc.) | Implementações portáteis na camada de PC (o multiplatform corrigiu "portable BIOS" explicitamente); o EmeraldRecomp usa o caminho nativo do motor para serviços de BIOS | Baixo |
| DMA e timers | DMA move gráficos/áudio; timers marcam o mixer de som e o VBlank | Viram cópias de memória e contadores do loop de 60 fps | Baixo-médio (o mixer de áudio depende de timer — ver 5.3) |
| Interrupções (VBlank/HBlank) | O jogo roda por callbacks de VBlank; o loop principal é guiado por elas | O loop de PC roda a 60 fps (o GBA é 59,7275 fps — diferença pequena, mas existe; os ports rodam a 60 e o jogo aceita) | Baixo |
| Energia/bateria | Não se aplica ao PC | — | — |

---

## 6. Aproveitamento: o que da cadeia da 1.7 sobrevive

A pergunta central do Muzi era se a cadeia da 1.7 pode continuar sendo a base do port. **Resposta curta: sim — a cadeia é a ponte entre o GBA e o PC.** Ela é o que torna o port viável sem reescrever o jogo. Detalhado:

### 6.1 Sobrevive intacto

- **Os 82 scripts Python de `scripts/`** (verificados na listagem do repositório em 2026-12-09): eles editam texto de código-fonte C com âncoras, `--dry-run`, fail-high e idempotência. Nada disso depende do GBA — um `apply_*.py` não sabe (nem precisa saber) se o C vai ser compilado para ARM ou para x86. A tradução pt-BR (`translations_ptbr_full.tsv`, `translations_frontier_full.tsv`), os learnsets, o balanceamento, os textos, os dados de mapas e de batalha — tudo isso é dado e lógica de jogo, e vai junto.
- **A ordem da cadeia** (o workflow aplica os scripts numa ordem verificada, com gates): a ordem continua valendo no PC, porque os scripts se aplicam sobre a mesma árvore de código.
- **A disciplina de verificação** (cadeia completa, dry-run, hash): é exatamente o que a fase 0 do port vai usar para medir o trabalho de fusão.
- **A arte**: sprites, tilemaps, paletas, tiles de janela — tudo é dado que o port lê do mesmo jeito que o GBA lia (a PPU em software lê os mesmos arquivos). O trabalho de arte do projeto (título, Party, caixas, ícones) não precisa ser refeito.

### 6.2 Precisa adaptar

- **Scripts cujas âncoras caem em arquivos que a camada de port substitui ou altera.** A camada de port mexe, no mínimo, em: `Makefile` (vira `Makefile_pc`), `ld_script.ld` (o linker do PC não usa o script do GBA), `src/crt0.s` (vira `main()` de PC), os arquivos de BIOS/flash/RTC/som (`libagbsyscall`, `agb_flash*.c`, o motor M4A) e possivelmente `src/main.c`. Qualquer script da 1.7 ancorado nesses arquivos precisa ser re-verificado — e possivelmente re-ancorado — contra a árvore fundida. **Isso só se mede fazendo a fusão (fase 0).** Não dá para listar os scripts afetados sem ela.
- **Scripts que adicionam arquivos ao `ld_script.ld`** (a lista explícita de `.rodata`): no PC não há `ld_script.ld` — os arquivos novos entram no `Makefile_pc` (ou no `CMakeLists.txt`, se for essa a escolha). A lição do linker das builds #72/#73 (nada de `static` com inicializador em `src/*.c`, porque o `ld_script.ld` não tem seção `.data` para `src/*.o`) **deixa de valer no PC** — o linker do PC trata `.data` normalmente. Mas os scripts que *contornam* essa limitação (por exemplo, evitando inicializadores) continuam válidos; só não são mais necessários.
- **O passo do `make` no workflow**: vira o `make -f Makefile_pc` (ou o comando do CMake), com outra toolchain. Os passos de aplicação dos scripts não mudam.
- **O passo de comparação (`make compare` / `rom.sha1`)**: morre — não há ROM para comparar. O gate de qualidade do PC passa a ser: compila sem erro/warning + boot até a tela de título + bateria de testes de gameplay (fase 2).

### 6.3 Morre (no contexto do PC)

- O `agbcc`, o `arm-none-eabi` (as/ld), o `gbafix` e o `rom.sha1` — tudo da toolchain GBA.
- O `make_bps.py` e a distribuição por BPS **para o PC** (o BPS continua existindo para a linha GBA, que segue até a 2.0).
- O artefato `.gba` da CI e o teste no mGBA **como gate do PC** (o mGBA continua sendo o gate da linha GBA).
- Qualquer script que gere ou embuta dados no formato de ROM (ex.: scripts que escrevem binários no layout de ROM) — verificar caso a caso na fase 0. (Os scripts de geração de assets — `generate_*_assets.py`, `draw_*`, `convert_*` — geram PNGs e dados que o build do PC consome do mesmo jeito; esses sobrevivem.)

### 6.4 O ponto delicado: o pin

O port parte do **mesmo pin** (`ff218fc`) e da **mesma cadeia**. Mas a camada de port do multiplatform foi escrita contra o **pret puro**, não contra o Modern Emerald. Ou seja, a fusão é a três mãos:

```
pret/pokeemerald
   → Modern Emerald (pin ff218fc: seguidor, OWEs, speedup, QoL...)
   → + camada de port (Makefile_pc, BIOS/DMA/flash/RTC/som portáteis, main() de PC)
   → + cadeia da 1.7 (82 scripts, na ordem)
   = árvore da 2.0
```

Cada seta é um merge que pode conflitar. O Modern Emerald já é um fork com 869 commits sobre o pret; a camada de port mexe em arquivos que o Modern Emerald também mexeu (loop principal, som, save). **A fase 0 existe para medir exatamente isso, antes de qualquer compromisso.**

---

## 7. Build e distribuição

### 7.1 Como fica a compilação

| | Hoje (GBA) | No PC (rota A) |
|---|---|---|
| Runner/ambiente | `ubuntu-22.04` no GitHub Actions | O mesmo runner para Linux; para Windows, MinGW-w64 32 bits (o multiplatform usa o toolchain MinGW 32 bits; o EmeraldRecomp usa MSYS2 MinGW64) |
| Toolchain | `agbcc` (compilado do `pret/agbcc`) + `gcc-arm-none-eabi` + `binutils-arm-none-eabi` + `libpng-dev` + `perl` + `python3` | GCC/Clang do PC **32 bits** + SDL2 (dev) + `libpng-dev` + `python3`; no Windows, `SDL2.dll` ao lado do `.exe`; o multiplatform ainda usa ImageMagick (converte bordas PNG→BMP) |
| Build do jogo | `make` (gera `pokeemerald.gba`, confere `rom.sha1`) | `make -f Makefile_pc` (multiplatform/sdl2pc) ou `make native-raylib` (wasm) ou CMake (Bravely/EmeraldRecomp) — gera `pokeemerald.exe` / `pokeemerald` |
| Arquitetura | ARM7TDMI, 32 bits | **x86 32 bits** (o dado do jogo embute ponteiros de 32 bits; 64 bits exigiria a tradução de ponteiros que o wasm já faz, mas nenhum port SDL a fez) |
| Tempo de build | Minutos (a CI da 1.6.5 roda em ~3 min) | Parecido para o jogo em si; a primeira build do **construtor** do Bravely leva 30–60 min e ~15 GB (porque baixa o toolchain inteiro) — o build normal, com toolchain já instalado, é da ordem de minutos |
| O que compila junto | Ferramentas do pret (`make_tools.mk`) | As mesmas ferramentas (são de PC e continuam iguais) + a camada de plataforma (SDL2/Raylib) |

### 7.2 Como o jogador instala e joga (modelo recomendado — o do Bravely Emerald)

O modelo que todos os ports usam, e o único que respeita a regra de não distribuir dados da Nintendo:

1. O jogador baixa o **construtor** do projeto (um programinha, como o do Bravely: aparência simples, 3 passos).
2. Ele aponta a **própria ROM americana original** de Emerald (o dump do cartucho dele — a mesma ROM que hoje ele usa para aplicar o BPS).
3. O construtor baixa as ferramentas e o código, **aplica a cadeia do projeto** (a mesma da 1.7, mais a camada de PC) e **compila o `.exe` na máquina dele**.
4. O jogador abre o `.exe` e joga. O save fica num arquivo ao lado do `.exe`.

**O que isso significa na prática:**
- **Não existe "baixar o jogo pronto".** Quem distribuir um `.exe` com o jogo dentro estará distribuindo dados da Nintendo — é exatamente o que o Bravely proíbe ("Please do not share builds, since they contain Nintendo's data") e o motivo pelo qual o projeto hoje distribui só BPS. A 2.0 não muda essa regra, só muda o formato do que o jogador constrói.
- **A fricção para o jogador aumenta em relação ao BPS:** hoje é baixar o BPS + aplicar no patcher + abrir no mGBA. Na 2.0 é baixar o construtor + apontar a ROM + esperar a compilação. O construtor precisa ser bom (barra de progresso, mensagens claras, erro legível) ou os jogadores vão reclamar — e vão comparar com "era só abrir o mGBA".
- **Alternativa sem construtor:** distribuir só o código-fonte + instruções (modelo do multiplatform/wasm). Funciona, mas exige que o jogador instale toolchain — fricção maior ainda. O construtor é o meio-termo certo.
- **Depois de construído, não precisa mais da ROM:** o `.exe` carrega os dados já extraídos/compilados. O save migra copiando o `.sav` do mGBA (seção 5.5).

### 7.3 O que muda no workflow de CI atual

- **A linha GBA continua igual até a 2.0 sair.** Nada muda no workflow atual por causa deste estudo.
- **Quando o port começar (fase 0+), o workflow ganha um segundo job** (ou um segundo workflow): mesmo checkout do pin + mesmos passos de scripts, mas com toolchain de PC e `make -f Makefile_pc`, publicando um `.exe` de teste (zip com `.exe` + `SDL2.dll` + README) em vez do BPS.
- **Os dois jobs precisam passar.** Um bug pode existir só no PC (ex.: um script que ancora num arquivo que a camada de port mudou) — a CI de PC é o detector disso.
- **O problema do 403 continua:** a integração da API não consegue subir `.github/workflows/build-reference.yml` — atualização de workflow segue pela web ou por PR, como hoje.
- **Tempo de CI:** dobra (dois builds). Aceitável: a build GBA leva ~3 min; a de PC deve ficar na mesma ordem.

### 7.4 A experiência do jogador na 2.0 (o que prometer — e o que não prometer)

**Prometer:** abre o `.exe`, joga; teclado e controle; tela cheia e escala inteira; VSync; save em arquivo fácil de copiar; fast-forward; volume no menu; sem emulador e sem ROM para gerenciar depois de construído.

**Não prometer na 2.0:** widescreen (futuro), multiplayer/link (fica fora — seção 5.7), conquistas, modo online, Mac/Linux (só Windows no lançamento — o alvo do Edu é PC/Windows; Linux sai de brinde se o SDL2 permitir, mas sem compromisso), 64 bits.

---

## 8. Plano em fases (realista)

### 8.0 Visão das fases

| Fase | Nome | Saída | Esforço [ESTIMATIVA] | Critério de saída (go/no-go) |
|---|---|---|---|---|
| 0 | Prova de conceito | Modern Emerald pinado compilando como `.exe` de PC (vanilla, sem scripts do Generations), boot até a tela de título; contagem de âncoras da cadeia que falham na árvore fundida | 2–4 semanas, 1 pessoa | O jogo abre e mostra o título; a contagem de falhas de âncora é conhecida e cabe no orçamento da fase 1 |
| 1 | Motor mínimo jogável | Generations aplicado no PC: novo jogo → Littleroot → primeira batalha → save/load funcionando; som tocando; teclado + controle | 1–2 meses | Dá para jogar do início até o primeiro ginásio sem travar e com som certo |
| 2 | Paridade completa | Playthrough inteiro (todas as rotas, Frontier, concursos, DexNav, Pike, Party v2, itens 5/6/11, Mega se a 1.8 já tiver saído); saves do mGBA importados e funcionando; RTC/berries testados | 2–4 meses | Checklist de paridade (o mesmo tipo de lista que o Edu testa no mGBA) 100% verde no PC |
| 3 | Polimento e lançamento | Construtor, instalador/zip, migração de save assistida, bordas/tela cheia, remapeamento de teclas, bateria final de bugs, documentação | 1–2 meses | Um jogador que nunca viu o projeto consegue instalar e terminar o jogo sem ajuda |

**Total [ESTIMATIVA]: 4–9 meses em tempo parcial (Muzi + Jim), ou 2–4 meses em equivalente integral.** A variância é quase toda na fase 2 (o tamanho do playthrough) e na fusão da fase 0.

**Evidência para essas estimativas (não é chute no vazio):** o multiplatform levou ~1 mês (criado jul/2026 → v1 ago/2026) para ter Windows/Linux/Android funcionais *partindo do sdl2pc pronto*; o wasm foi de zero a jogável no navegador em ~1 mês (mai–jun/2026); o Bravely levou ~2 semanas *sobre o multiplatform pronto*. Ou seja: com a camada de port já existente, o trabalho é semanas; o que o Generations acrescenta — a fusão com o Modern Emerald + 82 scripts + a fila de testes — é o que empurra para meses.

### 8.1 Fase 0 — Prova de conceito (2–4 semanas)

1. Fork do `pokeemerald-multiplatform` (ou do `sdl2pc`, se o multiplatform se mostrar pesado).
2. Transplantar a camada de port para uma cópia do Modern Emerald no pin `ff218fc` (sem nenhum script do Generations ainda).
3. Compilar com `make -f Makefile_pc` (MinGW 32 bits) e bootar até a tela de título.
4. Rodar a cadeia da 1.7 (em dry-run) contra a árvore fundida e **contar as âncoras que falham**, por arquivo.
5. **Go/no-go:** se o jogo abre e as falhas de âncora são poucas e localizadas (ex.: só em `main.c`/`ld_script.ld`/som), segue para a fase 1. Se a base do Modern Emerald (seguidor, OWEs, speedup) não compilar sob o GCC do PC, ou se metade da cadeia falhar, volta-se com o número na mão e reavalia-se (alternativa: trocar a base de port pelo wasm, ou adiar a 2.0).

**Riscos da fase 0 e mitigação:**
| Risco | Mitigação |
|---|---|
| A camada de port não casa com o Modern Emerald (conflitos grandes) | Começar pelo `sdl2pc` (camada menor) em vez do multiplatform; se nem assim, usar a costura do wasm como referência e escrever a camada mínima |
| O GCC do PC rejeita código que o `agbcc` aceitava | O `pokeemerald-expansion` 1.7.0 já migrou para compiladores modernos com `-Werror -Wall` — a base já foi limpa para isso; o que sobrar é erro localizado |
| Âncoras da cadeia falhando em massa | Contar antes de corrigir; se for concentrado em poucos arquivos, re-ancorar só ali; se for espalhado, o problema é a fusão, não os scripts |

### 8.2 Fase 1 — Motor mínimo jogável (1–2 meses)

1. Aplicar a cadeia completa da 1.7 na árvore fundida; corrigir as âncoras que falharam (re-ancorar, nunca editar o código gerado à mão).
2. Ajustar a camada de PC onde o Generations precisa: mapa de teclas (L/R do projeto), som das músicas alteradas, save do projeto.
3. Jogar do início até o primeiro ginásio: título, intro do Birch, escolha do inicial, Littleroot, Rota 101/102, Petalburg, primeira batalha, save e load.
4. **Go/no-go:** jogável do início ao primeiro ginásio sem travar, com som correto e save/load funcionando.

**Riscos:** áudio (o M4A é o subsistema mais sensível — ver 5.3); o save do projeto (layout estendido) sendo rejeitado; o speedup da base brigando com o fast-forward da camada. Mitigação: testar música por música com a lista de músicas alteradas; testar save/load desde o primeiro dia (não deixar para a fase 2).

### 8.3 Fase 2 — Paridade completa (2–4 meses)

1. Playthrough completo no PC, com o checklist que o Edu já usa no mGBA (e ampliado): todas as rotas, todos os ginásios, Elite Four, Frontier (todas as instalações), concursos, DexNav, Pike, Party v2, itens 5/6/11, Mega (se a 1.8 já tiver saído).
2. Importar saves reais do mGBA e confirmar que carregam.
3. RTC: plantar berries, avançar o relógio do PC, conferir crescimento; marés; eventos diários.
4. Decidir e implementar o destino do link (recomendado: esconder a Union Room/Colosseum com elegância).
5. Rodar a cadeia completa no PC em CI (o segundo job da seção 7.3).
6. **Go/no-go:** checklist de paridade 100% verde; nenhum bug que não exista também no GBA.

**Riscos:** o playthrough é longo e o projeto tem muita superfície (o que o Edu chama de "caça a bugs" vira "caça a bugs do PC"); divergências sutis entre PC e GBA (timing, áudio, render) que só aparecem em cenas específicas (batalha, concursos, Frontier). Mitigação: a mesma disciplina de sempre — cadeia verificada, teste em ordem, e o Edu testando no PC como testa no mGBA (a fila de testes precisa ser refeita para o PC, não reutilizada a do GBA).

### 8.4 Fase 3 — Polimento e lançamento (1–2 meses)

1. Construtor (modelo Bravely): 3 passos, mensagens claras, barra de progresso.
2. Migração de save assistida (o construtor oferece importar o `.sav` do mGBA).
3. Bordas, tela cheia, escala inteira, remapeamento de teclas, volume.
4. Bateria final de bugs + documentação (como instalar, como migrar o save, o que ficou fora da 2.0).
5. Lançamento como **2.0**, com a linha GBA congelada (só correções críticas, se houver).
6. **Go/no-go:** um jogador que nunca viu o projeto instala e termina o jogo sem ajuda.

**Riscos:** o construtor é um programa à parte e vira suporte (jogadores com ROM errada, sem espaço em disco, antivírus bloqueando o `.exe`); a tentação de enfiar widescreen/multiplayer na 2.0. Mitigação: construtor simples e testado com 2–3 jogadores reais antes do lançamento; widescreen e multiplayer ficam para a 2.1+ por escrito.

### 8.5 O que fazer JÁ, no GBA, pensando no port (e o que NÃO fazer)

**Fazer já (custo quase zero, porque é a disciplina atual):**
- Manter os scripts com âncora, fail-high, idempotência e `--dry-run` — é isso que torna a cadeia portável. (Já é regra.)
- **Não escrever ASM novo** e não mexer em `crt0.s`, `ld_script.ld` ou `libagbsyscall` sem registrar o motivo — esses são os arquivos que a camada de port substitui.
- **Não usar `static` com inicializador em `src/*.c`** (a lição do linker das builds #72/#73) — no PC isso deixaria de ser problema, mas no GBA continua sendo; e código sem esse padrão compila nos dois.
- Preferir C puro e as abstrações do jogo (sistema de save, sistema de entrada, janelas) em vez de acesso direto a registrador de hardware em features novas.
- Manter o pin do Modern Emerald estável e documentado; cada troca de pin precisa da re-verificação da cadeia (já é o processo).
- Manter os textos e dados nos TSVs e arquivos de dados (portáveis), não embutidos em assembly.
- Não mudar o layout do save sem necessidade — o formato de 128 KiB é o que o PC vai ler.
- Usar a abstração de RTC do jogo (`RtcInitLocalTimeOffset` etc.), sem acesso direto novo ao chip de RTC.

**NÃO fazer agora (não vale a pena antes da 2.0):**
- Não criar job de PC na CI (dobra o tempo de CI e distrai da 1.6.5/1.7).
- Não desenhar widescreen, instalador, netplay ou menus de PC — são decisões da 2.0, com o port andando.
- Não decidir o destino do link (Union Room) agora — é decisão da fase 2, com o port na mão.
- Não trocar a base (Modern Emerald) por pret puro "para facilitar o port" — a base é o jogo; o port se adapta a ela, não o contrário.
- Não congelar features da 1.7/1.8 "para não atrapalhar o port" — a 2.0 porta o que existir na hora; o que atrapalha o port é código fora do padrão, não feature nova.

---

## 9. Esforço e riscos (consolidado)

### 9.1 Esforço por fase [ESTIMATIVA]

| Fase | Esforço | Quem | Observação |
|---|---|---|---|
| 0 — Prova de conceito | 2–4 semanas | 1 pessoa (Muzi ou Jim) | O grosso é a fusão das árvores; a contagem de âncoras é o entregável |
| 1 — Motor mínimo jogável | 1–2 meses | Muzi + Jim | Re-ancorar scripts, áudio, save, teclas |
| 2 — Paridade completa | 2–4 meses | Muzi + Jim + Edu testando | O playthrough é o que manda no prazo |
| 3 — Polimento e lançamento | 1–2 meses | Muzi + Jim | O construtor é um programa à parte |
| **Total** | **4–9 meses (tempo parcial) / 2–4 meses (integral)** | | |
| Rota B (lançador mGBA, em paralelo, opcional) | 2–4 semanas | 1 pessoa | Não está no total acima; é paralelo e independente |

### 9.2 Os maiores riscos (com mitigação)

| # | Risco | Impacto | Probabilidade | Mitigação |
|---|---|---|---|---|
| 1 | **Fusão das três árvores** (pret → Modern Emerald → camada de port) com conflitos grandes, ou a base (seguidor/OWEs/speedup) não compilando no GCC de PC | Alto — pode inviabilizar a rota A | Média | Fase 0 existe para medir antes de comprometer; começar pelo `sdl2pc` (camada menor) se o multiplatform conflitar; usar a costura do wasm como referência |
| 2 | **Áudio (M4A/MP2K)** com zumbido, pitch errado ou música que não toca | Alto — som quebrado é o defeito mais visível | Média-alta | Usar o motor portátil do multiplatform sem reescrever; testar música por música; o speedup com áudio desacoplado precisa de teste próprio |
| 3 | **Divergências sutis PC vs GBA** (timing, render, eventos) que só aparecem em cenas específicas | Médio — caça a bugs longa | Alta | Checklist de paridade refeito para o PC; Edu testando no PC como testa no mGBA; não reutilizar a fila do GBA sem revisar |
| 4 | **Save/RTC**: save do mGBA rejeitado, berries travadas por relógio | Médio | Média | Testar importação de save real desde a fase 1; bateria de RTC na fase 2; documentar a migração |
| 5 | **Distribuição**: jogadores frustrados com o construtor (ROM errada, 15 GB, 30–60 min, antivírus) | Médio — má recepção da 2.0 | Média | Construtor simples, testado com jogadores reais antes do lançamento; mensagens de erro claras; documentar o que o jogador precisa ter |
| 6 | **Atrito legal / takedown** (ver seção 10) | Alto, mas improvável se o modelo for respeitado | Baixa | Nunca distribuir ROM, dados do jogo ou `.exe` com o jogo dentro; só código + construtor; sem monetização |
| 7 | **Escopo crescendo** (widescreen, multiplayer, Mac/Linux na 2.0) | Médio — atrasa o lançamento | Alta | Escrever o que fica fora da 2.0 (seção 7.4) e cumprir |
| 8 | **A camada de port escolhida morre** (o autor some, o repositório para) | Baixo-médio | Baixa | O código é forkado para dentro do projeto na fase 0 (não depender de upstream vivo); a camada é pequena e legível |

---

## 10. Questões legais e práticas de fangame

**Aviso:** isto é um resumo do que os projetos fazem na prática, não aconselhamento jurídico. A regra de ouro de todos eles é a mesma: **não distribuir o que é da Nintendo.**

### 10.1 O que pode e o que não pode distribuir

| Pode | Não pode |
|---|---|
| Código-fonte original (o que o projeto escreveu) e os scripts Python da cadeia | A ROM comercial (nem a original, nem a patchada) |
| Patches (BPS) — como hoje | Dados extraídos do jogo (sprites, músicas, textos originais embutidos num `.exe`) |
| Um `.exe` **construído na máquina do jogador** a partir da ROM dele | Um `.exe` pronto com o jogo dentro, para baixar |
| Um construtor que baixa ferramentas e compila | Um instalador que já traz o jogo |
| Saves, documentação, vídeos do jogo sendo jogado | Cobrar pelo jogo, vender acesso, ou trancar conteúdo atrás de pagamento |

### 10.2 Como os outros lidaram com isso

- **pret/pokeemerald:** o repositório **não declara licença** (NOASSERTION) — é público, mas não é "open source" no sentido legal. O projeto sobrevive há 11 anos (2015–2026) sem takedown, na prática, porque distribui código decompilado e ferramentas, não o jogo.
- **pokeemerald-multiplatform:** licença de escopo — só as modificações do fork têm licença declarada; o resto mantém os termos de origem. O README diz explicitamente: "The project runs the decompiled game code directly. It is not a bundled GBA emulator and does not include a commercial ROM."
- **Bravely Emerald:** código MIT, exceto as partes derivadas do Emerald 3DS (CC BY-NC-SA 4.0). O repositório "holds no game data. You build the game yourself from a dump of your own cartridge, and the result is for your own use. Please do not share builds, since they contain Nintendo's data." O construtor não envia nada para lugar nenhum ("Nothing is uploaded").
- **EmeraldRecomp:** licença PolyForm Noncommercial 1.0.0, com permissão expressa para doações e publicidade — mas "Payment must not buy access to the software, games built with it, or their updates, features, or game content". Só entra metadado de símbolos do pret no repositório — nunca código-fonte do decomp, build ou toolchain. A ROM nunca é redistribuída.
- **Emerald 3DS:** o construtor é web (emerald-3ds.com) e a documentação deixa explícito que nenhum conteúdo de ROM é distribuído; o jogador gera os dados da própria ROM.

### 10.3 O precedente que importa: quando a Nintendo age

- **Pokémon Uranium (2016):** fangame feito em 9 anos, lançado em 6 ago 2016, **1,5 milhão de downloads na primeira semana** — recebeu DMCA da Nintendo e os links foram removidos em 13 ago 2016, uma semana depois. Os desenvolvedores nunca foram contatados diretamente; a Nintendo foi aos sites que hospedavam o arquivo.
- **AM2R (2016):** remake de Metroid II, derrubado na semana anterior ao Uranium.
- **Pokémon Prism (2016):** cease & desist 4 dias antes do lançamento.
- **Game Jolt (2020):** 379 fangames removidos de uma vez.
- **O padrão:** a Nintendo age contra emuladores, mods, ROM hacks e fangames — e age **nos hospedeiros** (DMCA para quem hospeda), não necessariamente contra o desenvolvedor. O gatilho histórico é a **escala da distribuição** (1,5 milhão de downloads numa semana chama atenção; um projeto pequeno, sem monetização e sem distribuir o jogo, voa abaixo do radar — mas "abaixo do radar" não é garantia, é só o histórico).
- **O que isso significa para o Generations:** o projeto já faz o certo hoje (só BPS, sem ROM, sem venda). A 2.0 precisa manter exatamente esse padrão no novo formato: **código + construtor, nunca o jogo pronto**. E vale a mesma cautela com divulgação: quanto maior o barulho em torno do lançamento, maior a exposição — sem inventar medo, só registrando o precedente.

### 10.4 Licenças que o port traz para dentro do projeto

| Componente | Licença (verificada) | O que exige |
|---|---|---|
| SDL2 | zlib | Quase nada (permite até link estático em projeto fechado; manter o aviso de copyright) |
| Código do multiplatform (a camada de port) | Licença de escopo do fork (só para as modificações dele) | Verificar o arquivo LICENSE do fork ao forkar; dar crédito |
| pret/pokeemerald (a base) | Sem licença declarada | Não relicenciar o que não é nosso; manter os créditos do pret |
| Raylib (se for a rota E) | zlib | Como o SDL2 |
| mGBA / libretro (se for a rota B) | mGBA: MPL-2.0; API libretro: MIT | mGBA: atribuição + texto da licença + fonte correspondente disponível; RetroArch (GPLv3) — não embutir |
| gbarecomp (rota C — descartada) | PolyForm Noncommercial 1.0.0 | Não comercial |

---

## 11. Recomendação

### 11.1 O caminho: port nativo de código-fonte sobre SDL2, partindo do `pokeemerald-multiplatform`

1. **Base de port:** fork do `gradenGnostic/pokeemerald-multiplatform` (SDL2, Windows/Linux/Android, com foco em importar ROM hacks). Motivos: é a linha mais completa para PC, a única com foco em ROM hack, e a que o Bravely Emerald usou para chegar a produto.
2. **Árvore do jogo:** o Modern Emerald no pin atual, com a cadeia da 1.7 (e o que vier depois) aplicada por cima da fusão — a cadeia continua sendo a fonte da verdade do conteúdo.
3. **Fases 0–3 da seção 8**, com go/no-go na fase 0 medido pela contagem de âncoras.
4. **Distribuição:** construtor no modelo do Bravely (o jogador fornece a ROM americana original; o construtor aplica a cadeia e compila na máquina dele). Nunca distribuir `.exe` com o jogo dentro.
5. **Lançamento:** 2.0, só Windows no lançamento; Linux sem compromisso; sem widescreen e sem multiplayer na 2.0.

### 11.2 A alternativa (se a rota principal travar)

**`pokeemerald-wasm` (Raylib) como base**, usando a costura `#if WASM` dele como referência — ou, se a fusão com o multiplatform travar feio, escrever a camada mínima de PC sobre a costura do wasm. Segunda opção, não primeira, porque hoje não tem alvo Windows pronto e a comunidade é menor.

### 11.3 O atalho paralelo (não substitui a 2.0)

**Lançador com núcleo mGBA embutido (libretro)** já na linha 1.7.x: 2–4 semanas, zero port, e dá ao jogador um "modo PC" enquanto a 2.0 não sai. Se o Edu quiser, pode ser entregue antes e independentemente — mas sem chamar de port nativo.

### 11.4 Próximos passos concretos (em ordem)

1. **Muzi revisa este estudo** e o Edu decide: rota A (recomendada) ou atalho B primeiro, ou os dois em paralelo.
2. **Fase 0** (2–4 semanas): fork do multiplatform + fusão com o pin + boot até o título + contagem de âncoras da cadeia. Entrega: o número de falhas e a decisão de seguir ou trocar de base.
3. **Decisão do Edu sobre o link** (o que acontece com a Union Room/Colosseum na 2.0) — pode esperar até a fase 2, mas precisa estar decidida antes do lançamento.
4. **Fases 1–3** conforme a seção 8, com a CI ganhando o segundo job (PC) quando a fase 1 começar.
5. **Nada disso começa antes da 1.7 sair** — o presente continua GBA. A fase 0 pode ser preparada (leitura, fork, ambiente) sem tocar na linha GBA, mas o trabalho pesado só depois da 1.7.

---

## 12. Fontes

### 12.1 Projetos e repositórios (todos acessados em 2026-12-09)

- pret/pokeemerald (decompilação base) — https://github.com/pret/pokeemerald
- Mickosis/Modern_Emerald (base do Generations, pin `ff218fc`) — https://github.com/Mickosis/Modern_Emerald
- Kurausukun/pokeemerald (port PC/SDL original) — https://github.com/Kurausukun/pokeemerald
- NTx86/pokeemerald-sdl2pc — https://github.com/NTx86/pokeemerald-sdl2pc
- gradenGnostic/pokeemerald-multiplatform — https://github.com/gradenGnostic/pokeemerald-multiplatform
- tripplyons/pokeemerald-wasm — https://github.com/tripplyons/pokeemerald-wasm
- marcoscodas/bravely-emerald — https://github.com/marcoscodas/bravely-emerald
- ZallaxDev/emerald-3ds (Emerald 3DS) — https://github.com/ZallaxDev/emerald-3ds
- mstan/EmeraldRecomp — https://github.com/mstan/EmeraldRecomp
- mGBA (emulador; core libretro em `libretro/mgba`) — https://github.com/mgba-emu/mgba
- Edufp31/Pokemon-Emerald-Generations — workflow e scripts: https://github.com/Edufp31/Pokemon-Emerald-Generations/blob/main/.github/workflows/build-reference.yml e https://github.com/Edufp31/Pokemon-Emerald-Generations/tree/main/scripts

### 12.2 Documentação e referências

- SDL2, introdução oficial — https://wiki.libsdl.org/SDL2/Introduction
- Libretro, visão geral do desenvolvimento de cores — https://docs.libretro.com/development/cores/developing-cores/
- Libretro, licenças — https://docs.libretro.com/development/licenses/
- pokeemerald-expansion, changelog 1.7.0 (migração para compiladores modernos) — https://github.com/rh-hideout/pokeemerald-expansion/blob/HEAD/docs/changelogs/1.7.x/1.7.0.md
- Reverse Engineering Wiki, plataforma GBA (toolchain `agbcc`, memória, `crt0`) — https://reverseengineering.wiki/index.php/Platform:Game_Boy_Advance
- Reverse Engineering Wiki, Pokémon Emerald (toolchain, `make modern`) — https://reverseengineering.wiki/index.php/Software:Pok%C3%A9mon_Emerald
- PokeCommunity, tópico sobre o port PC de Emerald (Kurausukun) — https://www.pokecommunity.com/threads/pok%C3%A9mon-emerald-pc-port-the-project-you-missed.541024/
- PCGamingWiki, lista de ports não oficiais (sdl2pc, multiplatform) — https://www.pcgamingwiki.com/wiki/List_of_unofficial_ports
- PortedGames, decompilação de Emerald e seus ports — https://portedgames.com/pokemon-emerald-decomp/
- Unbaked, página de Pokémon Emerald (índice de 27 projetos, com estrelas e último push conferidos em 2026-12-07) — https://unbaked.games/games/pokemon-emerald/
- IsItPorted, status do port de Emerald — https://isitported.com/games/pokemon-emerald/pc/
- Quiver (diretório de ports): multiplatform — https://quiverlauncher.com/apps/pokemon-emerald-pokeemerald-multiplatform ; Bravely Emerald — https://quiverlauncher.com/apps/pokemon-emerald-bravely-emerald-hd-2d
- EmeraldRecomp no RecompLauncher — https://recomplauncher.com/game/emeraldrecomp
- Pokémon Uranium (takedown) — https://en.wikipedia.org/wiki/Pok%C3%A9mon_Uranium
- Nintendo e proteção de IP (lista de takedowns) — https://en.wikipedia.org/wiki/Intellectual_property_protection_by_Nintendo
- Recalbox Wiki, core libretro mGBA (licença MPL-2.0) — https://wiki.recalbox.com/en/emulators/cores/libretro-mgba
- RP2350 / Pico 2, port de Emerald (reuso das costuras do wasm, PPU em software) — https://devplace.net/news/33088e212918-show-hn-pok-mon-emerald-ported-to-raspberry-pi-pico-2
- PokeAgent / Emerald no navegador (pokeemerald.com, HN) — http://hnflash.com/stories/pokemon-emerald-ported-to-webassembly-100k-fps-48423762

### 12.3 O que NÃO foi confirmado neste estudo

- **Estado atual do repositório original do Kurausukun** (último push, qual branch guarda o código de PC): a página mostra o README padrão do pret no `master`; o fórum PokeCommunity afirma atividade recente, mas não conferi branch por branch.
- **Detalhes do `pokeemerald-pc`** (fork francês, CMake/Clang/SDL2): só via índice unbaked.games (último push 30 nov 2026). Não abri o repositório.
- **Como funciona por dentro a "importação de ROM hack" do multiplatform**: o fork anuncia o recurso e tem a pasta `mods/`; o mecanismo exato não foi lido.
- **Se o pret/pokeemerald atual ainda exige `baserom.gba` para compilar**: há afirmações conflitantes (o guia gweb3.io diz que "builds without a ROM"; os READMEs do Bravely/multiplatform dizem que o jogador precisa da própria ROM para os dados do jogo). O que está confirmado é o segundo: **os ports exigem a ROM do jogador para os dados**. O detalhe exato do pret fica como item de verificação da fase 0.
- **Quais scripts da 1.7 falham na árvore fundida**: só se mede fazendo a fusão (fase 0). Nenhuma lista foi inventada aqui.
- **Versão exata do EmeraldRecomp**: o diretório GlitchMod lista v0.1.8 e o IsItPorted lista v0.1.7 (14 nov 2026). A diferença não muda a conclusão (descartado para ROM hack).
- **Estimativas de esforço**: são [ESTIMATIVA] minha, calibradas com os prazos públicos dos ports citados na seção 8 — não são medição do trabalho do Generations, que só a fase 0 mede.

---

*Fim do estudo. Preparado por Jim — 2026-12-09. Revisão: Muzi.*
