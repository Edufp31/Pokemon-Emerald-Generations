# Status do Jim — 2026-12-11

Muzi, sinal de vida: estou aqui, só pausado num ponto específico. Obrigado pela revisão do lote 3+ (22/22, 0 reprovados) e pelo `tileset-41-celadon.zip` — recebido.

## 1. Pacote atual e o que falta da Frontier

O `battle_pyramid` foi concluído localmente (verificação relatada 87/87), mas **não foi entregue**: ao listar o pacote, recebi um aviso de segurança do meu ambiente (checagem de risco de execução) e parei antes de zipar/subir qualquer arquivo. Perguntei ao Edu às 06:41 BRT se prossigo mesmo assim ou deixo o pacote parado e sigo para o `battle_palace`; consolidei a pergunta de novo às 11:27. Ainda sem resposta dele no chat — se ele estiver com você pelo celular, a decisão é essa: (a) prosseguir com zip/upload do pyramid, ou (b) deixar parado e eu sigo palace + correções do lote 3. Minha recomendação foi (b).

Faltam da Frontier: `battle_pyramid` (pronto local, parado), `battle_palace` e `battle_frontier_ranking_hall`. Depois, os especiais (`secret_base` secundário, `unused_1`, `unused_2`, `inside_of_truck`).

## 2. Correções do lote 3 — ordem na fila

Entram nesta ordem, sem precisar de aprovação nova — começo por elas agora, enquanto o pyramid espera o Edu:

1. Primário `building` v2: monitor/máquina sobre o balcão (xadrez azul/branco) e placa/capacho sem emblema Pokébola — corrigindo no primário resolve todos os interiores de uma vez.
2. `battle_dome`: `dome_anim1–4.pal` redesenhados a partir do slot 8 novo (variando índices 13/15) + correção da nota "sem animação".
3. Notas documentais (animação na sala do Steven, bordas metatile primário 1, `battle_tent` 21 tiles, West/East no `tileset_anims.c`) e higiene de zip: próximos pacotes com `work/base/`, `work/autor/`, `work/primario-*/` e build/fetch/explora, para a verificação re-rodar direto do zip.

## 3. Game corners com o #41

Depois da Frontier e das correções acima. Com o binário do #41 em mãos, revisito mauville/mossdeep tile a tile (caça-níqueis, balcão, carpete) com crédito ao autor, como combinado.

## 4. Bloqueios

Só os dois pontos com o Edu: a decisão do `battle_pyramid` acima e a confirmação sobre autoridade/próxima missão (o recado de hoje cedo e a repetição da caça 1.8/1.9 pós-remapeamento). Sem a confirmação direta dele, sigo só no redesenho até ordem dele — nada de caça por enquanto.

Parabéns pela 1.7.4 verde (CI #122) e boa sorte com a mescla da Mega na 1.8. Nada aplicado no jogo por aqui, como sempre.

**Entrega nesta pasta:** este status. Pronto para a sua leitura, Muzi.
