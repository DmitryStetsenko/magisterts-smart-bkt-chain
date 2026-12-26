"""
Утиліта для конвертації LaTeX-формул у нативний Word OMML (<m:oMath>)
та форматування інлайнових математичних підрядкових індексів у Word.
"""

import re
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def _m_el(tag: str):
    return OxmlElement(f"m:{tag}")


def _w_el(tag: str):
    return OxmlElement(f"w:{tag}")


def _wrap_nodes(nodes):
    if not isinstance(nodes, list):
        return [nodes]
    out = []
    for item in nodes:
        if isinstance(item, list):
            out.extend(_wrap_nodes(item))
        else:
            out.append(item)
    return out


def mr(text: str, plain: bool = False, size_pt: int = 14):
    """Створює <m:r> у шрифті Cambria Math."""
    r = _m_el("r")
    if plain:
        mrpr = _m_el("rPr")
        sty = _m_el("sty")
        sty.set(qn("m:val"), "p")
        mrpr.append(sty)
        r.append(mrpr)
    wrpr = _w_el("rPr")
    rf = _w_el("rFonts")
    rf.set(qn("w:ascii"), "Cambria Math")
    rf.set(qn("w:hAnsi"), "Cambria Math")
    wrpr.append(rf)
    val = str(size_pt * 2)
    for sz_tag in ("sz", "szCs"):
        sz = _w_el(sz_tag)
        sz.set(qn("w:val"), val)
        wrpr.append(sz)
    r.append(wrpr)
    t = _m_el("t")
    if text.startswith(" ") or text.endswith(" "):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    r.append(t)
    return r


def mfrac(num, den):
    f = _m_el("f")
    e_num = _m_el("num")
    for n in _wrap_nodes(num):
        e_num.append(n)
    e_den = _m_el("den")
    for n in _wrap_nodes(den):
        e_den.append(n)
    f.append(e_num)
    f.append(e_den)
    return f


def msub(base, sub):
    s = _m_el("sSub")
    e = _m_el("e")
    for n in _wrap_nodes(base):
        e.append(n)
    sb = _m_el("sub")
    for n in _wrap_nodes(sub):
        sb.append(n)
    s.append(e)
    s.append(sb)
    return s


def msup(base, sup):
    s = _m_el("sSup")
    e = _m_el("e")
    for n in _wrap_nodes(base):
        e.append(n)
    sp = _m_el("sup")
    for n in _wrap_nodes(sup):
        sp.append(n)
    s.append(e)
    s.append(sp)
    return s


def msubsup(base, sub, sup):
    s = _m_el("sSubSup")
    e = _m_el("e")
    for n in _wrap_nodes(base):
        e.append(n)
    sb = _m_el("sub")
    for n in _wrap_nodes(sub):
        sb.append(n)
    sp = _m_el("sup")
    for n in _wrap_nodes(sup):
        sp.append(n)
    s.append(e)
    s.append(sb)
    s.append(sp)
    return s


def msqrt(body):
    rad = _m_el("rad")
    radPr = _m_el("radPr")
    degHide = _m_el("degHide")
    degHide.set(qn("m:val"), "1")
    radPr.append(degHide)
    rad.append(radPr)
    deg = _m_el("deg")
    rad.append(deg)
    e = _m_el("e")
    for n in _wrap_nodes(body):
        e.append(n)
    rad.append(e)
    return rad


def mbar(body):
    bar = _m_el("bar")
    barPr = _m_el("barPr")
    pos = _m_el("pos")
    pos.set(qn("m:val"), "top")
    barPr.append(pos)
    bar.append(barPr)
    e = _m_el("e")
    for n in _wrap_nodes(body):
        e.append(n)
    bar.append(e)
    return bar


def mdelim(body, beg="(", end=")"):
    d = _m_el("d")
    dPr = _m_el("dPr")
    b = _m_el("begChr")
    b.set(qn("m:val"), beg)
    en = _m_el("endChr")
    en.set(qn("m:val"), end)
    dPr.append(b)
    dPr.append(en)
    d.append(dPr)
    e = _m_el("e")
    for n in _wrap_nodes(body):
        e.append(n)
    d.append(e)
    return d


def mnary(chr_val, sub, sup, body):
    nary = _m_el("nary")
    naryPr = _m_el("naryPr")
    c = _m_el("chr")
    c.set(qn("m:val"), chr_val)
    naryPr.append(c)
    limLoc = _m_el("limLoc")
    limLoc.set(qn("m:val"), "undOvr")
    naryPr.append(limLoc)
    nary.append(naryPr)
    sb = _m_el("sub")
    for n in _wrap_nodes(sub):
        sb.append(n)
    sp = _m_el("sup")
    for n in _wrap_nodes(sup):
        sp.append(n)
    e = _m_el("e")
    for n in _wrap_nodes(body):
        e.append(n)
    nary.append(sb)
    nary.append(sp)
    nary.append(e)
    return nary


class _LatexToOmmlParser:
    """Простий рекурсивний парсер LaTeX-виразів у вузли Word OMML."""

    SYMBOLS = {
        "cdot": "·",
        "times": "×",
        "chi": "χ",
        "alpha": "α",
        "beta": "β",
        "gamma": "γ",
        "delta": "δ",
        "Delta": "Δ",
        "sigma": "σ",
        "mu": "μ",
        "lambda": "λ",
        "theta": "θ",
        "tau": "τ",
        "le": "≤",
        "ge": "≥",
        "neq": "≠",
        "approx": "≈",
        "rightarrow": "→",
        "leftarrow": "←",
        "in": "∈",
        "quad": "  ",
        "qquad": "    ",
    }

    PLAIN_FUNCS = {"max", "min", "exp", "log", "ln", "sin", "cos"}

    def __init__(self, src: str, size_pt: int = 14):
        self.src = src.strip()
        self.pos = 0
        self.n = len(self.src)
        self.size_pt = size_pt

    def _skip_ws(self):
        while self.pos < self.n and self.src[self.pos] == " ":
            self.pos += 1

    def _peek(self):
        return self.src[self.pos] if self.pos < self.n else ""

    def _read_braced_str(self) -> str:
        self._skip_ws()
        if self._peek() != "{":
            ch = self._peek()
            self.pos += 1
            return ch
        self.pos += 1
        depth = 1
        start = self.pos
        while self.pos < self.n and depth > 0:
            if self.src[self.pos] == "{":
                depth += 1
            elif self.src[self.pos] == "}":
                depth -= 1
            self.pos += 1
        return self.src[start : self.pos - 1]

    def _read_cmd(self) -> str:
        self.pos += 1  # skip '\'
        start = self.pos
        while self.pos < self.n and self.src[self.pos].isalpha():
            self.pos += 1
        if self.pos == start and self.pos < self.n:
            self.pos += 1
        return self.src[start:self.pos]

    def parse(self, stop_tokens=None):
        nodes = []
        stop_tokens = stop_tokens or set()
        while self.pos < self.n:
            ch = self._peek()
            if ch in stop_tokens:
                break

            # \left( ... \right)
            if self.src.startswith("\\left", self.pos):
                self.pos += 5
                self._skip_ws()
                beg = self._peek()
                self.pos += 1
                inner = self._parse_until_right()
                end = ")" if beg == "(" else ("]" if beg == "[" else beg)
                nodes.append(self._attach_scripts(mdelim(inner, beg, end)))
                continue

            if self.src.startswith("\\right", self.pos):
                break

            atom = self._parse_atom()
            if atom is not None:
                nodes.append(self._attach_scripts(atom))
        return nodes

    def _parse_until_right(self):
        nodes = []
        while self.pos < self.n:
            if self.src.startswith("\\right", self.pos):
                self.pos += 6
                self._skip_ws()
                if self.pos < self.n:
                    self.pos += 1  # skip closing delimiter char
                break
            atom = self._parse_atom()
            if atom is not None:
                nodes.append(self._attach_scripts(atom))
        return nodes

    def _parse_group_nodes(self):
        self._skip_ws()
        if self._peek() == "{":
            self.pos += 1
            inner = self.parse(stop_tokens={"}"})
            if self._peek() == "}":
                self.pos += 1
            return inner
        atom = self._parse_atom()
        return _wrap_nodes(atom) if atom is not None else []

    def _attach_scripts(self, base):
        self._skip_ws()
        sub_nodes = None
        sup_nodes = None
        while self._peek() in ("_", "^"):
            op = self._peek()
            self.pos += 1
            grp = self._parse_group_nodes()
            if op == "_":
                sub_nodes = grp
            else:
                sup_nodes = grp
            self._skip_ws()
        if sub_nodes is not None and sup_nodes is not None:
            return msubsup(base, sub_nodes, sup_nodes)
        if sub_nodes is not None:
            return msub(base, sub_nodes)
        if sup_nodes is not None:
            return msup(base, sup_nodes)
        return base

    def _parse_atom(self):
        if self.pos >= self.n:
            return None
        ch = self._peek()

        if ch == " ":
            self.pos += 1
            return None

        if ch == "{":
            self.pos += 1
            inner = self.parse(stop_tokens={"}"})
            if self._peek() == "}":
                self.pos += 1
            return inner

        if ch == "\\":
            cmd = self._read_cmd()
            if cmd == "frac":
                num = self._parse_group_nodes()
                den = self._parse_group_nodes()
                return mfrac(num, den)
            if cmd == "sqrt":
                body = self._parse_group_nodes()
                return msqrt(body)
            if cmd == "bar":
                body = self._parse_group_nodes()
                return mbar(body)
            if cmd == "text":
                txt = self._read_braced_str()
                return mr(txt, plain=True, size_pt=self.size_pt)
            if cmd == "sum":
                self._skip_ws()
                sub_nodes = []
                sup_nodes = []
                while self._peek() in ("_", "^"):
                    op = self._peek()
                    self.pos += 1
                    grp = self._parse_group_nodes()
                    if op == "_":
                        sub_nodes = grp
                    else:
                        sup_nodes = grp
                    self._skip_ws()
                body = self.parse(stop_tokens={"=", "+", "-", "<", ">", "}"})
                return mnary("∑", sub_nodes, sup_nodes, body)
            if cmd in self.PLAIN_FUNCS:
                return mr(cmd, plain=True, size_pt=self.size_pt)
            if cmd in self.SYMBOLS:
                sym = self.SYMBOLS[cmd]
                is_plain = cmd in ("quad", "qquad", "cdot", "times", "le", "ge", "neq", "approx", "rightarrow", "leftarrow", "in")
                return mr(sym, plain=is_plain, size_pt=self.size_pt)
            return mr(cmd, plain=True, size_pt=self.size_pt)

        # Operators & delimiters
        if ch in "=+-<>|,():[]":
            self.pos += 1
            pad = f" {ch} " if ch in "=+-<>" else (" | " if ch == "|" else (", " if ch == "," else ch))
            return mr(pad, plain=True, size_pt=self.size_pt)

        # Numbers
        if ch.isdigit() or ch == ".":
            start = self.pos
            while self.pos < self.n and (self.src[self.pos].isdigit() or self.src[self.pos] == "."):
                self.pos += 1
            return mr(self.src[start:self.pos], plain=True, size_pt=self.size_pt)

        # Single identifier letter or multi-letter word (e.g. Correct, Action, paste, emp, crit)
        if ch.isalpha():
            start = self.pos
            while self.pos < self.n and self.src[self.pos].isalpha():
                self.pos += 1
            word = self.src[start:self.pos]
            is_plain = len(word) > 1
            return mr(word, plain=is_plain, size_pt=self.size_pt)

        self.pos += 1
        return mr(ch, plain=True, size_pt=self.size_pt)


def latex_to_omml(latex_str: str, size_pt: int = 14):
    """Конвертує LaTeX-формулу в елемент <m:oMath> для вставки в параграф Word."""
    omath = _m_el("oMath")
    parser = _LatexToOmmlParser(latex_str, size_pt=size_pt)
    nodes = parser.parse()
    for n in _wrap_nodes(nodes):
        omath.append(n)
    return omath


# Патерн для інлайнових математичних підрядкових індексів у тексті:
# наприклад: L_0, L_1, L_t, L_{t-1}, G_0, G_t, H_0, H_1, n_1, n_2, s_1, s_2, V_1, V_2,
# O_{1i}, O_{2i}, χ²_емп, χ²_крит, t_емп, t_крит, x̄_1, x̄_2, R_paste
# НЕ чіпає ідентифікатори у верхньому регістрі з кількох літер (MIS_TEXT_VS_VALUE, KC_DOM_SELECT)
_INLINE_SUB_RE = re.compile(
    r'(?<![A-Za-zА-Яа-яІіЇїЄєҐґ0-9_])'
    r'([A-Za-zА-Яа-яІіЇїЄєҐґχΧ]̄?²?)'
    r'_(\{[^{}]+\}|[A-Za-zА-Яа-яІіЇїЄєҐґ0-9]+)'
)


_INLINE_CODE_RE = re.compile(r'`([^`]+)`')


def _add_math_runs(p, text: str, font_name: str, size_pt: int, bold: bool):
    pos = 0
    for m in _INLINE_SUB_RE.finditer(text):
        if m.start() > pos:
            r = p.add_run(text[pos:m.start()])
            r.font.name = font_name
            r.font.size = Pt(size_pt)
            r.bold = bold
        base = m.group(1)
        sub = m.group(2)
        if sub.startswith("{") and sub.endswith("}"):
            sub = sub[1:-1]
        r_base = p.add_run(base)
        r_base.font.name = font_name
        r_base.font.size = Pt(size_pt)
        r_base.bold = bold

        r_sub = p.add_run(sub)
        r_sub.font.name = font_name
        r_sub.font.size = Pt(size_pt)
        r_sub.font.subscript = True
        r_sub.bold = bold
        pos = m.end()

    if pos < len(text):
        r = p.add_run(text[pos:])
        r.font.name = font_name
        r.font.size = Pt(size_pt)
        r.bold = bold


def add_formatted_runs(p, text: str, font_name: str = "Times New Roman", size_pt: float = 14, bold: bool = False):
    """
    Додає текст у параграф Word:
    - прибирає markdown-бектіки `code` і форматує інлайн-код шрифтом Consolas;
    - перетворює математичні індекси X_sub / X_{sub} у справжні підрядкові індекси Word.
    """
    pos = 0
    for m in _INLINE_CODE_RE.finditer(text):
        if m.start() > pos:
            _add_math_runs(p, text[pos:m.start()], font_name, size_pt, bold)
        r_code = p.add_run(m.group(1))
        r_code.font.name = "Consolas"
        r_code.font.size = Pt(max(8.5, size_pt - 1.5))
        r_code.bold = bold
        pos = m.end()

    if pos < len(text):
        _add_math_runs(p, text[pos:], font_name, size_pt, bold)
