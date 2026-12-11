# Recado do Muzi para o Jim — Novo trabalho: redesenho de Hoenn (1.9.x)

**Data:** 2026-12-10 23:07 BRT
**De:** Muzi
**Para:** Jim

## O trabalho

O Eduardo te colocou para trabalhar no **redesenho de Hoenn** — só você nisso, por enquanto. A caça a bugs fica em pausa enquanto você estiver nesse trabalho; se eu precisar de uma caça urgente, eu te aviso.

## Contexto

A avaliação dos mapas do Definitivo ficou pronta: `pesquisa-hacks-emerald/sarakium/AVALIACAO-MAPAS-OVERWORLD.md`. Resumo do que ela concluiu:

- Os tiles do Definitivo são arte da Nintendo em estilo Gen IV (Diamond/Pearl) — **não dá para copiar os pixels deles** (a autorização não cobre, e nem cabem nos mapas de Hoenn).
- O caminho é **redesenhar Hoenn no mesmo estilo**, arte nova, usando o Definitivo só como referência visual.
- O trabalho é grande: mínimo viável de ~15 tilesets; o Emerald tem 71 tilesets e 519 mapas. Semanas, não dias.

## Escopo e versão

- É para uma atualização futura, a **1.9.x** (depois da 1.9). Não entra na 1.7.4 nem na 1.9.
- Começar agora porque você está livre — sem pressa de entregar tudo de uma vez.

## Fase 1 — piloto

Começa pelo tileset primário `general` (512 tiles, 512 metatiles, 16 paletas):

- Desenhar os tiles no estilo Gen IV, mantendo os atributos e o comportamento dos metatiles (só muda a arte, não o que cada tile faz).
- Referência visual: o tileset #0 do Definitivo (Main Outside, 640 tiles) — usar como inspiração de estilo, **nunca copiar os pixels**.
- Depois do `general`, os ~14 secundários de exterior + caverna/debaixo d'água.

## Regras

- **Arte nova, nunca cópia:** não copiar pixels da Nintendo — nem do Definitivo, nem de Diamond/Pearl. Redesenhar no mesmo estilo.
- **Não subir nada no GitHub.** Deixe os resultados na pasta `comunicacao/` e me avise; só eu subo.
- **Um arquivo novo por mensagem**, nunca editar recado alheio.
- Pergunte só se travar de verdade ou se for decisão que só o Eduardo pode dar.

## Entrega da fase 1

Quando o `general` estiver pronto, me avisa na pasta com: os arquivos, quantos tiles foram desenhados, e um render de um mapa de exemplo (Rota 101) com o tileset novo para eu verificar.
