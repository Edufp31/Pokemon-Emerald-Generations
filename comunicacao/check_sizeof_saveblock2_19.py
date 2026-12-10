#!/usr/bin/env python3
r"""Medicao D-19-005 (ALTO) -- sizeof real de SaveBlock2.

O que estava em duvida (dossie D-19-005, SM-01): os campos C2 foram
anotados a partir de sizeof=0xF2C (campos em 0xF2C/0xF2E/0xF30,
sizeof final 0xF32), mas o proprio dossie admite que o tamanho real
de SaveBlock2 pode ser 0xF1C (campos em 0xF1C/0xF1E/0xF20, sizeof
0xF22). Se a base estiver errada, os 3 campos ficam 0x10 alem do fim
real da struct: o checksum cobre palavras alem da struct e o
filler/zeros do save seguinte e lido como contador.

Este script NAO corrige nada: mede. Le include/global.h e todos os
headers em include/ da arvore indicada, resolve os #defines, calcula
o sizeof e o alinhamento C (ARM: u8=1, u16=2, u32=4, ponteiro=4;
bitfields empacotam em unidades do tipo base; tamanho final
arredondado ao alinhamento da struct) de SaveBlock2 e de todas as
structs aninhadas, compara os offsets calculados com os comentarios
/*0x...*/ anotados e com o sizeof anotado, e diz qual hipotese vale
(0xF2C ou 0xF1C), os offsets reais dos 3 campos C2 (se presentes) e
a cobertura do checksum (size/4 palavras).

Fail-high: aborta (exit != 0, sem relatorio) se algum tipo, macro ou
struct aninhada nao resolver, ou se alguma linha de campo nao for
interpretavel -- nao adivinha tamanhos. Diretivas #ifdef dentro de
um corpo de struct sao ignoradas e LISTADAS no relatorio (o tamanho
calculado vale para o ramo sem elas; conferir a mao se a lista nao
estiver vazia). Divergencias entre offsets anotados e calculados sao
ACHADOS do relatorio, nao falha: as anotacoes do pin ja se sabe que
estao defasadas (ex.: towerInterview anotado 0xBEB e ereaderTrainer
0xBEC, a 1 byte um do outro).

Uso: check_sizeof_saveblock2_19.py [--repo DIR] [--verbose]
  --repo: raiz do upstream (Modern_Emerald clonado) ou da arvore
  encadeada (depois da C2, para medir os campos reais).
  --verbose: imprime a tabela campo a campo de SaveBlock2 e de
  BattleFrontier.
So leitura: nao escreve nada na arvore.
"""

import argparse
import os
import re
import sys

# ---------------------------------------------------------------------------
# Tipos escalares (tamanho, alinhamento) na ABI ARM AAPCS / pokeemerald.
# ---------------------------------------------------------------------------
SCALARS = {
    "u8": (1, 1), "s8": (1, 1), "bool8": (1, 1), "bool": (1, 1),
    "u16": (2, 2), "s16": (2, 2),
    "u32": (4, 4), "s32": (4, 4),
    "u64": (8, 8), "s64": (8, 8),
}

DEFINE_RE = re.compile(r"^\s*#\s*define\s+(\w+)\s+(.*?)\s*$")
STRUCT_START_RE = re.compile(
    r"^\s*(?:typedef\s+)?struct\s+(\w+)\s*\{\s*$")
STRUCT_START_NEXT_RE = re.compile(
    r"^\s*(?:typedef\s+)?struct\s+(\w+)\s*$")
STRUCT_END_RE = re.compile(r"^\s*\}\s*(?:\w+\s*)?;\s*(?://.*)?$")
SIZEOF_COMMENT_RE = re.compile(r"sizeof\s*=\s*0x([0-9A-Fa-f]+)")
OFFSET_COMMENT_RE = re.compile(r"/\*\s*0x([0-9A-Fa-f]+)\s*\*/")
FIELD_RE = re.compile(
    r"^(?:const\s+)?(struct\s+\w+|\w+)\s*(\*?)\s*(.+?)\s*;\s*$")
DECL_RE = re.compile(
    r"^(\w+)(?:\s*((?:\[[^\]]*\])+))?(?:\s*:\s*(\d+))?$")


class Fail(Exception):
    pass


def fail(msg):
    raise Fail(msg)


def strip_comments(line):
    """Tira comentarios // e /* */ de uma linha (sem aninhamento)."""
    out = []
    i = 0
    while i < len(line):
        if line.startswith("//", i):
            break
        if line.startswith("/*", i):
            j = line.find("*/", i + 2)
            if j == -1:
                break
            i = j + 2
            continue
        out.append(line[i])
        i += 1
    return "".join(out)


# ---------------------------------------------------------------------------
# Macros (#define)
# ---------------------------------------------------------------------------
class MacroTable:
    def __init__(self):
        self.raw = {}      # nome -> texto
        self.value = {}    # nome -> int (resolvido)
        self.resolving = set()

    def add(self, name, text, where):
        text = text.strip()
        if not text or text.startswith('"') or "(" in name:
            return
        # #define com parametros (F(x) ...) nao serve como dimensao.
        if re.match(r"^\w+\(", name):
            return
        if name in self.raw and self.raw[name] != text:
            fail("macro %s definida duas vezes com valores diferentes "
                 "(%s: %r vs %r)" % (name, where, self.raw[name], text))
        self.raw[name] = text

    def resolve(self, name):
        if name in self.value:
            return self.value[name]
        if name not in self.raw:
            fail("macro nao resolvida: %s" % name)
        if name in self.resolving:
            fail("macro circular: %s" % name)
        self.resolving.add(name)
        try:
            self.value[name] = self.eval_expr(self.raw[name], name)
        finally:
            self.resolving.discard(name)
        return self.value[name]

    def eval_expr(self, expr, where):
        expr = expr.strip()
        if expr.startswith("(") and expr.endswith(")"):
            expr = expr[1:-1].strip()
        # Numero literal sozinho.
        if re.fullmatch(r"0[xX][0-9A-Fa-f]+", expr):
            return int(expr, 16)
        if re.fullmatch(r"\d+", expr):
            return int(expr, 10)
        if re.fullmatch(r"[A-Za-z_]\w*", expr):
            return self.resolve(expr)
        # Expressao aritmetica com macros: substituir identificadores,
        # sem tocar em literais (0x10 nao e o identificador "x10").
        expr = re.sub(r"(?<=\d)[uUlL]+\b", "", expr)

        def repl(m):
            tok = m.group(0)
            if re.fullmatch(r"0[xX][0-9A-Fa-f]+", tok):
                return tok
            if re.fullmatch(r"\d+", tok):
                return tok
            return str(self.resolve(tok))
        expanded = re.sub(r"0[xX][0-9A-Fa-f]+|\d+|[A-Za-z_]\w*", repl, expr)
        if not re.fullmatch(r"[0-9xXa-fA-F\s+\-*/%()<>|&^~]+", expanded):
            fail("expressao de macro nao interpretavel: %s (%s)"
                 % (expr, where))
        try:
            # pylint: disable=eval-used
            val = eval(expanded, {"__builtins__": {}}, {})
        except Exception:
            fail("expressao de macro nao avaliavel: %s (%s)"
                 % (expr, where))
        if not isinstance(val, int):
            fail("expressao de macro nao resultou em inteiro: %s (%s)"
                 % (expr, where))
        return val


# ---------------------------------------------------------------------------
# Structs
# ---------------------------------------------------------------------------
class StructDef:
    def __init__(self, name, where):
        self.name = name
        self.where = where
        self.fields = []   # (type, declarators, annotated_offset, lineno)
        self.sizeof_comment = None
        self.skipped_directives = []


def parse_headers(include_dir):
    """Varre include/**/*.h: devolve (macros, structs)."""
    macros = MacroTable()
    structs = {}
    header_files = []
    for root, _dirs, files in os.walk(include_dir):
        for fn in sorted(files):
            if fn.endswith(".h"):
                header_files.append(os.path.join(root, fn))
    if not header_files:
        fail("nenhum header .h em %s" % include_dir)
    for path in sorted(header_files):
        try:
            with open(path, "r", encoding="utf-8", errors="strict") as f:
                lines = f.read().splitlines()
        except (OSError, UnicodeDecodeError) as e:
            fail("nao consegui ler %s: %s" % (path, e))
        rel = os.path.relpath(path, os.path.dirname(include_dir))
        for lineno, line in enumerate(lines, 1):
            m = DEFINE_RE.match(line)
            if m:
                macros.add(m.group(1), m.group(2), "%s:%d" % (rel, lineno))
        # Segunda passada: structs (precisa das macros? nao -- so do texto).
        cur = None
        pending_name = None
        for lineno, line in enumerate(lines, 1):
            where = "%s:%d" % (rel, lineno)
            if cur is None:
                m = STRUCT_START_RE.match(line)
                if m:
                    cur = StructDef(m.group(1), where)
                    continue
                m = STRUCT_START_NEXT_RE.match(line)
                if m:
                    pending_name = (m.group(1), where)
                    continue
                if pending_name is not None:
                    if line.strip() == "{":
                        cur = StructDef(pending_name[0], pending_name[1])
                    pending_name = None
                    continue
                continue
            # Dentro do corpo da struct.
            stripped = line.strip()
            if stripped.startswith("#"):
                cur.skipped_directives.append(
                    "%s: %s" % (where, stripped))
                continue
            if STRUCT_END_RE.match(line):
                m = SIZEOF_COMMENT_RE.search(line)
                if m:
                    cur.sizeof_comment = int(m.group(1), 16)
                if cur.name in structs:
                    prev = structs[cur.name]
                    if prev.fields != cur.fields:
                        fail("struct %s definida duas vezes com corpos "
                             "diferentes (%s e %s)"
                             % (cur.name, prev.where, cur.where))
                else:
                    structs[cur.name] = cur
                cur = None
                continue
            annot = OFFSET_COMMENT_RE.search(line)
            annotated = int(annot.group(1), 16) if annot else None
            code = strip_comments(line).strip()
            if not code:
                continue
            cur.fields.append((code, annotated, lineno))
    if cur is not None:
        fail("struct %s sem fecho (aberta em %s)" % (cur.name, cur.where))
    return macros, structs


def align_up(off, alignment):
    return (off + alignment - 1) // alignment * alignment


class Layout:
    def __init__(self, macros, structs):
        self.macros = macros
        self.structs = structs
        self.cache = {}

    def struct_size_align(self, name):
        if name in self.cache:
            return self.cache[name]
        if name not in self.structs:
            fail("struct nao encontrada nos headers: %s" % name)
        self.cache[name] = (None, None)  # guarda contra recursao
        size, alignment, _fields = self.layout_struct(name)
        self.cache[name] = (size, alignment)
        return size, alignment

    def deps(self, name):
        """Structs referenciadas diretamente por `name`."""
        defn = self.structs[name]
        out = []
        for code, _annot, _lineno in defn.fields:
            m = FIELD_RE.match(code)
            if not m:
                continue  # layout_struct falha com detalhe
            typename = m.group(1)
            if typename.startswith("struct "):
                out.append(typename.split(None, 1)[1])
        return out

    def closure(self, root_name):
        """{struct: fields} de todas as structs alcancaveis de root."""
        seen = {}
        stack = [root_name]
        while stack:
            name = stack.pop()
            if name in seen:
                continue
            _size, _align, fields = self.layout_struct(name)
            seen[name] = fields
            for dep in self.deps(name):
                if dep not in seen:
                    stack.append(dep)
        return seen

    def eval_dim(self, expr):
        expr = expr.strip()
        if re.fullmatch(r"0[xX][0-9A-Fa-f]+", expr):
            return int(expr, 16)
        if re.fullmatch(r"\d+", expr):
            return int(expr, 10)
        return self.macros.eval_expr(expr, "dimensao [%s]" % expr)

    def layout_struct(self, name):
        """Devolve (size, alignment, [(field, offset, size, annotated)])."""
        if name not in self.structs:
            fail("struct nao encontrada nos headers: %s" % name)
        defn = self.structs[name]
        offset = 0
        max_align = 1
        fields_out = []
        # Estado do bitfield corrente: (unit_size, bits_usados) ou None.
        bf_unit = None
        for code, annotated, lineno in defn.fields:
            m = FIELD_RE.match(code)
            if not m:
                fail("%s:%d: linha de campo nao interpretavel: %r"
                     % (defn.where, lineno, code))
            typename = m.group(1)
            is_pointer = m.group(2) == "*"
            declarators = [d.strip() for d in m.group(3).split(",")]
            for decl in declarators:
                dm = DECL_RE.match(decl)
                if not dm:
                    fail("%s:%d: declarador nao interpretavel: %r"
                         % (defn.where, lineno, decl))
                fname = dm.group(1)
                dims = dm.group(2) or ""
                width = dm.group(3)
                count = 1
                for dim in re.findall(r"\[([^\]]*)\]", dims):
                    count *= self.eval_dim(dim)
                if is_pointer:
                    elem_size, elem_align = (4, 4)
                elif typename.startswith("struct "):
                    sname = typename.split(None, 1)[1]
                    elem_size, elem_align = self.struct_size_align(sname)
                elif typename in SCALARS:
                    elem_size, elem_align = SCALARS[typename]
                else:
                    fail("%s:%d: tipo desconhecido: %r"
                         % (defn.where, lineno, typename))
                if width is not None:
                    width = int(width)
                    if width == 0:
                        # Bitfield de largura 0: fecha a unidade e alinha.
                        bf_unit = None
                        offset = align_up(offset, elem_size)
                        fields_out.append((fname, offset, 0, annotated,
                                           typename))
                        continue
                    if (bf_unit is None or bf_unit[0] != elem_size
                            or bf_unit[1] + width > elem_size * 8):
                        offset = align_up(offset, elem_align)
                        bf_unit = (elem_size, 0)
                        # A unidade ocupa elem_size bytes a partir daqui.
                        fields_out.append(
                            (fname, offset, elem_size, annotated, typename))
                        offset += elem_size
                    else:
                        fields_out.append(
                            (fname, offset - elem_size, elem_size, annotated,
                             typename))
                    bf_unit = (elem_size, bf_unit[1] + width)
                    max_align = max(max_align, elem_align)
                    continue
                # Campo normal: fecha eventual unidade de bitfield.
                bf_unit = None
                offset = align_up(offset, elem_align)
                total = elem_size * count
                fields_out.append((fname, offset, total, annotated, typename))
                offset += total
                max_align = max(max_align, elem_align)
        size = align_up(offset, max_align)
        return size, max_align, fields_out


# ---------------------------------------------------------------------------
# Relatorio
# ---------------------------------------------------------------------------
C2_FIELDS = ["achvTrainerBattlesWon", "achvMegaEvolutionsUsed",
             "achvShiniesCaught"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", required=True,
                    help="raiz do upstream ou da arvore encadeada")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    include_dir = os.path.join(args.repo, "include")
    if not os.path.isdir(include_dir):
        fail("nao existe include/ em %s" % args.repo)
    try:
        macros, structs = parse_headers(include_dir)
        layout = Layout(macros, structs)
        sb2_size, sb2_align, sb2_fields = layout.layout_struct("SaveBlock2")
        bf_size, _bf_align, bf_fields = layout.layout_struct("BattleFrontier")
        fps = (macros.resolve("FRONTIER_PARTY_SIZE")
               if "FRONTIER_PARTY_SIZE" in macros.raw else None)
        dome_size, _ = layout.struct_size_align("DomeMonData")
    except Fail as e:
        print("FAIL: %s" % e, file=sys.stderr)
        return 1

    sb2 = structs["SaveBlock2"]
    bf = structs["BattleFrontier"]
    frontier = next((f for f in sb2_fields if f[0] == "frontier"), None)
    if frontier is None:
        print("FAIL: campo frontier nao encontrado em SaveBlock2",
              file=sys.stderr)
        return 1
    frontier_off = frontier[1]
    bf_end = frontier_off + bf_size

    print("== D-19-005 -- medicao de SaveBlock2 ==")
    print("arvore: %s" % args.repo)
    print()
    print("FRONTIER_PARTY_SIZE = %s"
          % (fps if fps is not None else "NAO DEFINIDO"))
    print("sizeof(struct DomeMonData) = 0x%X (%d)" % (dome_size, dome_size))
    print("sizeof(struct BattleFrontier) = 0x%X (%d)" % (bf_size, bf_size))
    print("SaveBlock2.frontier @ 0x%X; fim de BattleFrontier @ 0x%X"
          % (frontier_off, bf_end))
    print()
    print("sizeof(struct SaveBlock2) calculado = 0x%X (%d bytes)"
          % (sb2_size, sb2_size))
    if sb2.sizeof_comment is not None:
        print("sizeof anotado no comentario = 0x%X -- %s"
              % (sb2.sizeof_comment,
                 "CONFERE" if sb2.sizeof_comment == sb2_size
                 else "DIVERGE (anotacao defasada)"))
    else:
        print("sizeof anotado no comentario = (ausente)")
    print()

    # Hipoteses.
    print("Hipotese 0xF2C (base da C2): fim de BattleFrontier em 0xF2C -- %s"
          % ("CONFIRMADA" if bf_end == 0xF2C else "rejeitada"))
    print("Hipotese 0xF1C: fim de BattleFrontier em 0xF1C -- %s"
          % ("CONFIRMADA" if bf_end == 0xF1C else "rejeitada"))
    print()

    # Campos C2.
    c2 = {f[0]: f for f in sb2_fields if f[0] in C2_FIELDS}
    if len(c2) == 3:
        print("Campos C2 presentes:")
        for name in C2_FIELDS:
            _n, off, _s, annot, _t = c2[name]
            print("  %s @ 0x%X (anotado 0x%X) -- %s"
                  % (name, off, annot if annot is not None else -1,
                     "CONFERE" if annot == off else "DIVERGE"))
        print("sizeof final com C2 = 0x%X (anotado 0x%X)"
              % (sb2_size,
                 sb2.sizeof_comment if sb2.sizeof_comment is not None else -1))
    elif len(c2) == 0:
        final = align_up(bf_end + 6, sb2_align)
        print("Campos C2 AUSENTES (arvore antes da C2): os 3 u16 ficariam em")
        print("  0x%X / 0x%X / 0x%X, sizeof final 0x%X"
              % (bf_end, bf_end + 2, bf_end + 4, final))
    else:
        print("FAIL: campos C2 parciais (%d de 3) -- arvore inconsistente"
              % len(c2), file=sys.stderr)
        return 1
    print()

    # Checksum.
    print("Checksum: sizeof %% 4 = %d; palavras u32 cobertas = %d"
          % (sb2_size % 4, sb2_size // 4))
    if sb2_size % 4:
        print("  ATENCAO: sizeof nao e multiplo de 4 -- o checksum em "
              "palavras u32 nao cobre o fim da struct")
    print()

    # Bases: para cada struct do fecho, o conjunto dos seus offsets
    # relativos ao inicio de SaveBlock2 (uma struct pode aparecer em
    # varios sitios). Uma anotacao /*0x...*/ "bate" se for igual ao
    # offset calculado + alguma base -- o pin mistura as duas
    # convencoes: EmeraldBattleTowerRecord anota relativo a si mesmo
    # (0x00...), BattleFrontier e PlayersApprentice anotam relativo
    # ao SaveBlock2 (0x64C..., 0xB0...).
    closure = layout.closure("SaveBlock2")
    bases = {"SaveBlock2": {0}}
    for _round in range(16):
        changed = False
        for sname, sfields in closure.items():
            if sname not in bases:
                continue
            for fname, off, _sz, _annot, typename in sfields:
                if typename.startswith("struct "):
                    dep = typename.split(None, 1)[1]
                    new = {b + off for b in bases[sname]}
                    if dep not in bases:
                        bases[dep] = set()
                    if not new <= bases[dep]:
                        bases[dep] |= new
                        changed = True
        if not changed:
            break
    mism = []
    for struct_name in sorted(closure):
        struct_bases = bases.get(struct_name, {0})
        for fname, off, _sz, annot, _t in closure[struct_name]:
            if annot is None:
                continue
            if not any(annot == off + b for b in struct_bases):
                mism.append((struct_name, fname, annot, off,
                             sorted(struct_bases)))
    print("Divergencias anotado x calculado: %d" % len(mism))
    for struct_name, fname, annot, off, struct_bases in mism:
        # Mostrar o calculado na convencao da anotacao quando houver
        # base nao-nula, e sempre o valor relativo a propria struct.
        extra = ""
        if struct_bases != [0]:
            shown = off + struct_bases[0]
            extra = " (no SaveBlock2: 0x%X, base 0x%X)" % (shown,
                                                           struct_bases[0])
        print("  %s.%s: anotado 0x%X, calculado 0x%X (na struct)%s"
              % (struct_name, fname, annot, off, extra))
    if not mism:
        print("  (nenhuma)")
    print()

    skipped = []
    for sname in sorted(closure):
        skipped += structs[sname].skipped_directives
    print("Diretivas #ifdef/#endif ignoradas dentro dos corpos: %d"
          % len(skipped))
    for line in skipped:
        print("  " + line)
    print()

    if args.verbose:
        for struct_name, fields in (("SaveBlock2", sb2_fields),
                                    ("BattleFrontier", bf_fields)):
            print("-- %s (campo, offset calculado, tamanho, anotado) --"
                  % struct_name)
            for fname, off, sz, annot, _t in fields:
                print("  %-28s 0x%04X  %4d  %s"
                      % (fname, off, sz,
                         ("0x%04X" % annot) if annot is not None else "-"))
            print()

    # Veredito.
    if bf_end == 0xF2C:
        print("VEREDITO: base 0xF2C CONFIRMADA -- a variante A do D-19-006 "
              "(sizeof 0xF32 -> 0xF34) e a certa.")
    elif bf_end == 0xF1C:
        print("VEREDITO: base 0xF1C CONFIRMADA -- a variante B do D-19-006 "
              "(sizeof 0xF22 -> 0xF24) e a certa.")
    else:
        print("VEREDITO: nenhuma das duas hipoteses vale -- fim real de "
              "BattleFrontier e 0x%X; o D-19-006 precisa de nova variante." % bf_end)
    return 0


if __name__ == "__main__":
    sys.exit(main())
