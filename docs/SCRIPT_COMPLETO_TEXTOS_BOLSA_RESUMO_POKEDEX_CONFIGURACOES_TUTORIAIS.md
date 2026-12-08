# SCRIPT COMPLETO DE TEXTOS — SISTEMAS RESTANTES
## Pokemon Emerald: Generations

**Escopo:** textos da Bolsa, Resumo, Pokedex, abas das Configuracoes e tutoriais iniciais.
**Responsavel pelo codigo e integracao:** Muzi/Gemini.
**Este documento entrega textos; nao altera codigo, arte, ordem ou funcionamento.**

---

## 1. Bolsa — abas

| Nome original (ingles) | Texto pt-BR | Linha de ajuda pt-BR |
|---|---|---|
| ITEMS | ITENS | Veja e use os itens guardados na sua Bolsa. |
| MEDICINE | MEDICAMENTOS | Veja os itens usados para recuperar ou tratar seus Pokemon. |
| POKE BALLS | POKEBOLAS | Escolha uma Pokebola para tentar capturar um Pokemon. |
| TMs & HMs | TMs/HMs | Veja as maquinas que ensinam golpes aos seus Pokemon. |
| KEY ITEMS | ITENS-CHAVE | Acesse itens importantes para continuar sua jornada. |

## 1.1. Bolsa — roda de itens do SELECT

| Nome original (ingles) | Texto pt-BR |
|---|---|
| No item registered | Nenhum item registrado no SELECT. |
| Register item | Item registrado no SELECT. |

**Observacao de uso:** a primeira mensagem aparece quando o jogador tenta usar a roda sem ter registrado um item. A segunda confirma o registro do item escolhido. Nao criar uma nova funcao para o SELECT.

---

## 2. Resumo completo — abas

| Nome original (ingles) | Texto pt-BR | Linha de ajuda pt-BR |
|---|---|---|
| INFO | INFO | Veja os dados gerais e as informacoes deste Pokemon. |
| ABILITIES | HABILIDADES | Veja a habilidade e o efeito dela neste Pokemon. |
| MOVES | GOLPES | Veja os golpes que este Pokemon conhece. |

## 2.1. Resumo — atributos, IV e EV

| Nome original (ingles) | Texto pt-BR |
|---|---|
| HP | HP |
| ATTACK | ATQ |
| DEFENSE | DEF |
| SPECIAL ATTACK | ATQ ESP |
| SPECIAL DEFENSE | DEF ESP |
| SPEED | VEL |
| INDIVIDUAL VALUES (IVs) | IV |
| EFFORT VALUES (EVs) | EV |

## 2.2. Resumo — renomear

| Nome original (ingles) | Texto pt-BR |
|---|---|
| RENAME | RENOMEAR |

---

## 3. Pokedex — abas e filtros

O pedido nao especifica os nomes das abas principais da Pokedex. Abaixo ficam rotulos sugeridos para organizar os filtros solicitados, sem adicionar filtros ou funcoes.

| Nome original (ingles) | Texto pt-BR | Linha de ajuda pt-BR |
|---|---|---|
| SEARCH | BUSCAR | Encontre um Pokemon usando um dos filtros disponiveis. |
| FILTER BY NAME | POR NOME | Encontre um Pokemon pelo nome da especie. |
| FILTER BY NUMBER | POR NUMERO | Encontre um Pokemon pelo numero na Pokedex. |
| FILTER BY TYPE | POR TIPO | Veja Pokemon de um tipo especifico. |
| FILTER BY REGION | POR REGIAO | Veja Pokemon de uma regiao especifica. |

---

## 4. Configuracoes — abas do menu

As 13 opcoes de configuracao ja possuem seus proprios textos em documento anterior. Esta secao cobre somente os nomes e as ajudas das tres abas.

| Nome original (ingles) | Texto pt-BR | Linha de ajuda pt-BR |
|---|---|---|
| GENERAL | GERAL | Ajuste as preferencias gerais do jogo. |
| BATTLE | BATALHA | Ajuste as preferencias relacionadas as batalhas. |
| GAME | JOGO | Ajuste as opcoes que afetam sua experiencia de jogo. |

---

## 5. Mensagens de ajuda — tutoriais iniciais

| Nome original (ingles) | Texto pt-BR |
|---|---|
| Open the menu | Pressione START para abrir o menu. |
| Use the Bag | Abra a Bolsa pelo menu para consultar e usar seus itens. |
| Register an item to SELECT | Selecione um item compativel na Bolsa e registre-o no SELECT para acessa-lo rapidamente. |
| View your party | Abra POKEMON no menu para ver os Pokemon do seu Grupo. |

---

## 6. Regras obrigatorias para integracao

- Todo texto em pt-BR deve ficar **sem acentos**.
- Manter nomes de golpes em ingles.
- Manter nomes de especies em ingles, sem traducao.
- Nao mudar a ordem nem a funcao das opcoes existentes.
- Nao reativar MISTERIO nem seletor de dificuldade.
- Nao adicionar ciclo dia/noite, intro aleatoria, dificuldade, Nuzlocke ou randomizador.
- Nao criar mecanicas novas. As mensagens do SELECT apenas comunicam o registro e a ausencia de item registrado.
- Preservar codigos de controle, placeholders, limites de caracteres e identificadores reais existentes.
- Os nomes de identificadores em ingles nesta tabela sao referencias textuais; a Muzi/Gemini deve localizar os identificadores reais no projeto.
- A secao da Pokedex usa rotulos sugeridos porque o pedido nao informou os nomes exatos das abas principais. Confirmar a estrutura ja implementada antes de integrar.
- Nao enviar nada diretamente ao repositorio. A Muzi revisa e integra os textos.

