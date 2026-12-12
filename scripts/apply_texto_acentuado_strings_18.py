#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apply_texto_acentuado_strings_18.py - Acentuacao segura de strings (1.8).

Segundo passo da retraducao acentuada da 1.8 (o primeiro e
apply_texto_acentuado_fonte_18.py: glifos ã õ Ã Õ + charmap + larguras).
Base: grafica-18/scratch-texto-acentuado/AVALIACAO-TEXTO-ACENTUADO.md.

O QUE ESTE SCRIPT E - E O QUE ELE NAO E
A retraducao completa (revisar as ~14 mil linhas do TSV, decidir
esta/está, e/é, pode/pôde linha a linha, caixa dos dialogos, cores)
continua sendo etapa propria, registrada no relatorio. Este script e o
caminho pronto e seguro que ja pode entrar: ele acentua SOMENTE
palavras inteiras cujo acento e inequivoco em pt-BR (a forma sem
acento nunca esta certa), dentro de literais de string do jogo,
preservando o padrao de caixa de cada ocorrencia
(voce/Voce/VOCE -> você/Você/VOCÊ).

Por que e seguro:
- 1 caractere -> 1 caractere, e quase todo acento tem a MESMA largura
  da letra base nas 5 fontes latinas (medido em src/fonts.c).
  Excecoes medidas: í tem 6 px em normal/short contra 4 px do i
  (+2 px por í nessas fontes; nas outras tres, 4 = 4) e ç tem 4 px
  em small_narrow contra 5 px do c (-1 px, encolhe). Na arvore
  pos-1.7.4: 91 linhas visuais alargaram, delta maximo +2 px,
  nenhuma cruzou 216 px (caixa de mensagem) nem 109 px (descricao
  de item, FONT_NORMAL; maximo continua 108 px). Nenhum rewrap muda.
  Ao montar a cadeia da 1.8, repetir a varredura de largura como
  gate (textos novos da 1.8 podem ter linha no limite com í).
- So mexe dentro de "..." em data/, src/, include/, gflib/
  (.inc/.s/.c/.h), linha a linha. Comentarios, identificadores e
  codigo ficam intactos.
- Nao mexe em: linhas #include; literais que parecem caminho
  (contem '/' sem espaco, ou terminam em .h/.inc/.png/.pal/.bin);
  src/data/easy_chat/ (palavras em ingles do sistema: GOES, SO...);
  src/data/credits.h (nomes de pessoas); src/rom_header_gf.c
  (string ASCII magica "pokemon emerald version");
  src/data/text/species_names.h e move_names.h (nomes em ingles/
  maiusculas por desenho, decisao da avaliacao).
- Fronteira de palavra estrita: nao casa dentro de outra palavra,
  identificador, placeholder {STR_VAR_1} ou escape (\\n, \\p...).
- Dicionario explicito e fechado (abaixo): palavra fora da lista nao
  e tocada. As palavras terminadas em -cao/-coes/-ao/-oes foram
  medidas na arvore pos-1.7.4 (ocorrencias >= 2 em strings, revisadas
  uma a uma; fora da lista de proposito: goes/does/shoes - ingles;
  takao/miyao/masao/takanao - nomes; lemao - nome inventado de fruta).
  A transformacao delas e mecanica: cao->ção, coes->ções, ao->ão,
  oes->ões.
- Variantes com I maiusculo marcando o acento na traducao atual
  (difIcil, possIvel, inIcio...) tambem sao corrigidas para a forma
  acentuada (difícil, possível, início).

O QUE FICA PARA A RETRADUCAO COMPLETA (nao tocar aqui):
esta/está, e/é, pode/pôde, da/dá, ai/aí, la/lá, se/sê, por/porque,
caixa dos dialogos em maiusculas (intro do Birch etc.), cores por
informacao, e qualquer palavra fora do dicionario.

ORDEM NA CADEIA (obrigatoria):
1. apply_texto_acentuado_fonte_18.py ANTES deste (o preproc falha em
   ã/õ/Ã/Õ sem charmap). Este script confere o charmap e aborta se
   os 4 caracteres nao estiverem mapeados.
2. Este script DEPOIS de todos os scripts que escrevem ou procuram
   texto sem acento (traducao v1.2, revisoes de texto, textos novos
   da 1.8 como tutorial/moveinfo/retratos): ele muda o conteudo das
   strings, entao qualquer ancora textual sem acento de um passo
   posterior quebraria. Lugar recomendado: ultimo passo antes do
   Compile, junto do gate de largura.

Uso: --repo (padrao "."), --dry-run (simula e conta, nao grava),
--check (so valida pre-condicoes e conta, nao grava).
Idempotente: na 2a execucao nenhuma palavra do dicionario resta sem
acento nas strings, entao nada muda (SKIPPED).
"""

import argparse
import collections
import os
import re
import sys

# ---------------------------------------------------------------------------
# Dicionario seguro: forma sem acento -> forma acentuada (minusculas).
# A caixa de cada ocorrencia e reaplicada (minuscula / Capitalizada /
# MAIUSCULAS). Formas mistas fora do padrao (ex.: difIcil) sao tratadas
# pela tabela EXTRA_VARIANTS ou caem para a forma minuscula acentuada
# apenas se listadas la - nunca adivinhamos caixa.
# ---------------------------------------------------------------------------
CORE_WORDS = {
    # pronomes / adverbios / verbos inequivocos
    "voce": "você", "voces": "vocês",
    "nao": "não", "tambem": "também", "entao": "então",
    "ja": "já", "ate": "até", "alem": "além", "apos": "após",
    "atraves": "através", "sera": "será", "serao": "serão",
    "estao": "estão", "sao": "são", "tao": "tão", "quao": "quão",
    "senao": "senão", "so": "só", "tres": "três",
    "alguem": "alguém", "ninguem": "ninguém", "porem": "porém",
    "parabens": "parabéns",
    # substantivos / adjetivos inequivocos
    "facil": "fácil", "dificil": "difícil",
    "possivel": "possível", "impossivel": "impossível",
    "util": "útil", "rapido": "rápido", "unico": "único",
    "publico": "público", "musica": "música", "maquina": "máquina",
    "arvore": "árvore", "agua": "água", "lingua": "língua",
    "forca": "força", "cabeca": "cabeça", "comeco": "começo",
    "preco": "preço", "servico": "serviço", "espaco": "espaço",
    "crianca": "criança", "esperanca": "esperança",
    "mudanca": "mudança", "diferenca": "diferença",
    "presenca": "presença", "distancia": "distância",
    "experiencia": "experiência", "paciencia": "paciência",
    "ciencia": "ciência", "aparencia": "aparência",
    "existencia": "existência", "referencia": "referência",
    "inteligencia": "inteligência", "negligencia": "negligência",
    "resistencia": "resistência", "sequencia": "sequência",
    "noticia": "notícia", "noticias": "notícias",
    "elegancia": "elegância", "tendencias": "tendências",
    "historia": "história", "vitoria": "vitória",
    "inicio": "início", "numero": "número",
    "ultimo": "último", "proximo": "próximo", "proprio": "próprio",
    "area": "área", "mao": "mão", "maos": "mãos",
    "irmao": "irmão", "irmaos": "irmãos",
    "aerea": "aérea", "aereo": "aéreo",
    "bebe": "bebê", "vovo": "vovô",
    # segunda leva medida na arvore pos-1.7.4 (sufixos -ario/-orio/
    # -ico/-ica/-imo/-ima/-ivel e afins, todos inequivocos; fora:
    # seria/varia - verbo no condicional/presente, categoria/ideia/
    # plateia/boia/joia - sem acento na ortografia atual)
    "usuario": "usuário", "usuarios": "usuários",
    "ginasio": "ginásio", "ginasios": "ginásios",
    "nivel": "nível", "niveis": "níveis",
    "proxima": "próxima", "proximas": "próximas", "proximos": "próximos",
    "incrivel": "incrível", "incriveis": "incríveis",
    "otimo": "ótimo", "otima": "ótima", "otimos": "ótimos",
    "vao": "vão", "insignia": "insígnia", "insignias": "insígnias",
    "premio": "prêmio", "premios": "prêmios",
    "vitorias": "vitórias", "historias": "histórias",
    "ultima": "última", "ultimas": "últimas", "ultimos": "últimos",
    "titulo": "título", "titulos": "títulos",
    "saida": "saída", "saidas": "saídas",
    "fabrica": "fábrica", "fabricas": "fábricas",
    "palacio": "palácio", "palacios": "palácios",
    "cupula": "cúpula", "perola": "pérola", "serio": "sério",
    "eletrico": "elétrico", "eletrica": "elétrica",
    "eletricos": "elétricos", "eletricas": "elétricas",
    "psiquico": "psíquico", "psiquica": "psíquica",
    "psiquicos": "psíquicos",
    "critico": "crítico", "fantastico": "fantástico",
    "toxico": "tóxico", "toxicos": "tóxicos",
    "magnifico": "magnífico", "fisico": "físico", "fisicos": "físicos",
    "teleferico": "teleférico", "panico": "pânico",
    "mistico": "místico", "mistica": "mística",
    "magico": "mágico", "magica": "mágica",
    "pratico": "prático", "basico": "básico", "basica": "básica",
    "basicas": "básicas", "metalico": "metálico",
    "tecnica": "técnica", "tecnicas": "técnicas", "unica": "única",
    "acrobatica": "acrobática", "tatica": "tática", "taticas": "táticas",
    "oceanica": "oceânica", "vulcanica": "vulcânica",
    "vulcanicas": "vulcânicas", "estatica": "estática",
    "sismica": "sísmica", "subaquatica": "subaquática",
    "climaticos": "climáticos", "climaticas": "climáticas",
    "servicos": "serviços", "ultrassonicas": "ultrassônicas",
    "maximo": "máximo", "maxima": "máxima", "maximos": "máximos",
    "minimo": "mínimo", "setimo": "sétimo", "lagrimas": "lágrimas",
    "terrivel": "terrível", "terriveis": "terríveis",
    "invisivel": "invisível", "horrivel": "horrível",
    "disponivel": "disponível", "visivel": "visível",
    "invencivel": "invencível", "flexivel": "flexível",
    "lendario": "lendário", "adversario": "adversário",
    "adversarios": "adversários", "secundario": "secundário",
    "extraordinario": "extraordinário", "questionario": "questionário",
    "necessario": "necessário", "necessarios": "necessários",
    "primario": "primário", "cenario": "cenário",
    "solitario": "solitário", "proprietario": "proprietário",
    "varios": "vários", "varias": "várias",
    "laboratorio": "laboratório", "observatorio": "observatório",
    "territorio": "território", "escritorio": "escritório",
    "memoria": "memória",
    "gloria": "glória", "estagio": "estágio", "relogio": "relógio",
    "substancia": "substância", "frequencia": "frequência",
    "excelencia": "excelência", "fosseis": "fósseis",
    "uteis": "úteis", "faceis": "fáceis", "dificeis": "difíceis",
    "incontaveis": "incontáveis", "paineis": "painéis",
    "papeis": "papéis", "ceu": "céu", "chapeu": "chapéu", "veu": "véu",
    # nomes do jogo (POKéMON/POKéDEX ja existem no easy chat e nos
    # nomes de mapa; aqui vale a mesma palavra com a caixa da
    # ocorrencia: POKEMON->POKÉMON, Pokemon->Pokémon)
    "pokemon": "pokémon", "pokedex": "pokédex",
}

# Palavras terminadas em -cao/-coes/-ao/-oes medidas na arvore
# pos-1.7.4 (>= 2 ocorrencias em strings, revisadas). Transformacao
# mecanica do sufixo. Fora de proposito: goes, does, shoes (ingles),
# takao, miyao, masao, takanao (nomes), lemao (fruta inventada).
SUFFIX_WORDS = """
acao aceleracao acoes admiracao adoracao aflicao algodao alteracoes
ambicao animacao apresentacao apresentacoes atencao atencoes atracao
atualizacao avaliacao balao balcao botao botoes caminhao campeao
campeoes cancao capitao cartao cartoes carvao chao chorao circulacao
clarao classificacao classificacoes colecao colisao colisoes coloracao
combinacao combinacoes comemoracao compaixao comparacao competicao
comunicacao concentracao conclusao condicao condicoes conexao
configuracoes confusao construcao coracao coracoes corporacao criacao
dececao decepcao decisao declaracao decoracao decoracoes dedicacao
determinacao dimensoes direcao dissimulacao distincao distracao
diversao dragao dragoes durao duroes edicao emocao emocoes empolgacao
erupcao escuridao especializacao estacao estacoes evasao evolucao
excecao exibicao expedicao expedicoes explicacao exploracao
exploracoes explosao explosoes exposicao exposicoes expressao extincao
ferroes formacao frustracao funcao geracao gratidao guardiao
humilhacao imaginacao impressao impressoes indecisao indicacao
informacao informacoes inscricao inspiracao instalacao instalacoes
instrucoes intencao intencoes investigacao ladrao leao licao licoes
ligacao liquidacao localizacao maldicao manipulacao meditacao milhoes
missao multidao mutacao natacao nocao nutricao observacao obsessao
ocasiao opcao opcoes operacao operacoes opiniao orgao padrao padroes
paixao participacao perfeicao permissao pocao pontuacao porao posicao
precisao preparacao pressao previsoes programacao protecao razao
recepcao reclamacao recuperacao reducao refeicao regiao regioes
relacao reputacao salao saloes satisfacao saudacao saudacoes selecao
sessao situacao situacoes sucessao sugestao superpocao televisao
tensao transmissao trovao trovoes tufao uniao verao verificacao visao
votacao vulcao vulcoes
""".split()


def suffix_accent(word):
    if word.endswith("coes"):
        return word[:-4] + "ções"
    if word.endswith("cao"):
        return word[:-3] + "ção"
    if word.endswith("oes"):
        return word[:-3] + "ões"
    if word.endswith("ao"):
        return word[:-2] + "ão"
    raise ValueError(word)


WORDS = dict(CORE_WORDS)
for _w in SUFFIX_WORDS:
    WORDS.setdefault(_w, suffix_accent(_w))

# Variantes exatas com caixa mista encontradas na traducao atual
# (I maiusculo marcando onde vai o acento).
EXTRA_VARIANTS = {
    "difIcil": "difícil", "dIficil": "difícil",
    "possIvel": "possível", "impossIvel": "impossível",
    "ImpossIvel": "Impossível", "inIcio": "início",
}

EXCLUDE_PREFIXES = (
    "data/text/braille.inc",
    "src/data/easy_chat/",
    "src/data/credits.h",
    "src/rom_header_gf.c",
    "src/data/text/species_names.h",
    "src/data/text/move_names.h",
)
ROOTS = ("data", "src", "include", "gflib")
EXTS = (".inc", ".s", ".c", ".h")

STRING_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')
WORD_RE = re.compile(r"(?<![A-Za-z0-9_\\{])([A-Za-z]+)(?![A-Za-z0-9_])")


def pathlike(s):
    return ("/" in s and " " not in s) or s.endswith(
        (".h", ".inc", ".png", ".pal", ".bin")
    )


def accented_form(word):
    """Forma acentuada preservando a caixa, ou None se nao for do dicionario."""
    if word in EXTRA_VARIANTS:
        return EXTRA_VARIANTS[word]
    low = word.lower()
    if low not in WORDS:
        return None
    acc = WORDS[low]
    if word == low:
        return acc
    if word == low.capitalize():
        return acc.capitalize()
    if word == low.upper():
        return acc.upper()
    return None  # caixa mista nao listada: nao adivinhar


def transform_string(s, counter):
    if pathlike(s):
        return s

    def repl(m):
        word = m.group(1)
        acc = accented_form(word)
        if acc is None or acc == word:
            return word
        counter[word.lower()] += 1
        return acc

    return WORD_RE.sub(repl, s)


def transform_line(line, counter):
    if line.lstrip().startswith("#include"):
        return line
    # So dentro dos literais "..."; o resto da linha fica byte a byte.
    parts = []
    last = 0
    for m in STRING_RE.finditer(line):
        parts.append(line[last:m.start(1)])
        parts.append(transform_string(m.group(1), counter))
        last = m.end(1)
    parts.append(line[last:])
    return "".join(parts)


def check_charmap(root):
    path = os.path.join(root, "charmap.txt")
    if not os.path.isfile(path):
        raise SystemExit(f"FAIL: charmap.txt nao encontrado em {root}")
    text = open(path, encoding="utf-8").read()
    for ch, byte in [("ã", "18"), ("õ", "1F"), ("Ã", "2F"), ("Õ", "30")]:
        if f"'{ch}'" not in text or not re.search(
            r"^'" + ch + r"'\s+=\s+" + byte + r"$", text, re.M
        ):
            raise SystemExit(
                f"FAIL: charmap.txt sem '{ch}' = {byte} - rode "
                "apply_texto_acentuado_fonte_18.py antes deste script"
            )


def main():
    ap = argparse.ArgumentParser(description="Acentuacao segura de strings (1.8)")
    ap.add_argument("--repo", default=".", help="raiz da arvore upstream (padrao: .)")
    ap.add_argument("--dry-run", action="store_true", help="simula e conta, nao grava")
    ap.add_argument("--check", action="store_true", help="so valida e conta, nao grava")
    args = ap.parse_args()
    root = args.repo
    write = not (args.dry_run or args.check)

    check_charmap(root)

    files = []
    for r in ROOTS:
        for dp, _dn, fn in os.walk(os.path.join(root, r)):
            for f in fn:
                if not f.endswith(EXTS):
                    continue
                rel = os.path.relpath(os.path.join(dp, f), root)
                if rel.startswith(EXCLUDE_PREFIXES):
                    continue
                files.append(rel)
    files.sort()

    counter = collections.Counter()
    changed_files = []
    total_lines_changed = 0
    for rel in files:
        path = os.path.join(root, rel)
        with open(path, encoding="utf-8", errors="strict") as fh:
            original = fh.read()
        lines = original.split("\n")
        new_lines = []
        file_counter = collections.Counter()
        for line in lines:
            new = transform_line(line, file_counter)
            if new != line:
                total_lines_changed += 1
            new_lines.append(new)
        new_text = "\n".join(new_lines)
        if new_text != original:
            counter.update(file_counter)
            changed_files.append((rel, new_text))

    total = sum(counter.values())
    print(f"arquivos examinados: {len(files)}")
    print(f"arquivos com mudanca: {len(changed_files)}")
    print(f"linhas alteradas: {total_lines_changed}")
    print(f"ocorrencias acentuadas: {total} ({len(counter)} palavras distintas)")
    for word, n in counter.most_common(15):
        print(f"  {word} -> {WORDS.get(word, EXTRA_VARIANTS.get(word, '?'))}: {n}")
    if total == 0:
        print("SKIPPED: nenhuma palavra do dicionario sem acento nas strings")
        return 0
    if not write:
        print(f"{'CHECK' if args.check else 'DRY-RUN'}: nada gravado")
        return 0
    for rel, new_text in changed_files:
        with open(os.path.join(root, rel), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new_text)
    print(f"OK: {len(changed_files)} arquivo(s) gravado(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
