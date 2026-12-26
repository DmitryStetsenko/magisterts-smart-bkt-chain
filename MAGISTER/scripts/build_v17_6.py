"""
Build script for V-17.6-Магістерська_робота_122.docx.

Standardizes ALL numbered mathematical formulas across the entire thesis:
1. Converts all 31 plain-text numbered equations into native Word OMML (<m:oMath>)
   equations using Cambria Math 14pt, proper fractions (<m:f>), subscripts (<m:sSub>),
   superscripts (<m:sSup>), summations (<m:nary>), square roots (<m:rad>),
   delimiters (<m:d>), and overbars (<m:bar>).
2. Fixes all LaTeX/parser artifacts in Section 2 & 3 formulas:
   - ≤ft( -> proper parentheses
   - mid -> |
   - quad -> proper spacing
   - barC_trust / barP_L -> overbar C_trust / P_L
   - parallel -> ||
   - Merges split formula (2.17) (p[236]+p[237]) into a single equation.
3. Enforces standard two-level tab stops on ALL 38 numbered formula paragraphs
   (including existing OMML formulas 1.3–1.5 and 2.1–2.2):
   - alignment = LEFT, first_line_indent = 0
   - tab_stops = [CENTER @ 8.5 cm, RIGHT @ 17.0 cm]
   - structure = '\t' + formula + '\t' + '(X.Y)'
"""

from pathlib import Path
import re
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
IN_DOCX = RELEASE_DIR / "V-17.5-Магістерська_робота_122.docx"
OUT_DOCX = RELEASE_DIR / "V-17.6-Магістерська_робота_122.docx"

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def m_el(tag):
    return OxmlElement(f"m:{tag}")


def w_el(tag):
    return OxmlElement(f"w:{tag}")


def mr(text, plain=False):
    r = m_el("r")
    if plain:
        mrpr = m_el("rPr")
        sty = m_el("sty")
        sty.set(qn("m:val"), "p")
        mrpr.append(sty)
        r.append(mrpr)
    wrpr = w_el("rPr")
    rf = w_el("rFonts")
    rf.set(qn("w:ascii"), "Cambria Math")
    rf.set(qn("w:hAnsi"), "Cambria Math")
    wrpr.append(rf)
    for sz_tag in ("sz", "szCs"):
        sz = w_el(sz_tag)
        sz.set(qn("w:val"), "28")  # 14pt
        wrpr.append(sz)
    r.append(wrpr)
    t = m_el("t")
    if text.startswith(" ") or text.endswith(" "):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    r.append(t)
    return r


def wrap_nodes(nodes):
    if not isinstance(nodes, list):
        return [nodes]
    out = []
    for item in nodes:
        if isinstance(item, list):
            out.extend(wrap_nodes(item))
        else:
            out.append(item)
    return out


def msub(base, sub):
    s = m_el("sSub")
    e = m_el("e")
    for n in wrap_nodes(base):
        e.append(n)
    sb = m_el("sub")
    for n in wrap_nodes(sub):
        sb.append(n)
    s.append(e)
    s.append(sb)
    return s


def msup(base, sup):
    s = m_el("sSup")
    e = m_el("e")
    for n in wrap_nodes(base):
        e.append(n)
    sp = m_el("sup")
    for n in wrap_nodes(sup):
        sp.append(n)
    s.append(e)
    s.append(sp)
    return s


def msubsup(base, sub, sup):
    s = m_el("sSubSup")
    e = m_el("e")
    for n in wrap_nodes(base):
        e.append(n)
    sb = m_el("sub")
    for n in wrap_nodes(sub):
        sb.append(n)
    sp = m_el("sup")
    for n in wrap_nodes(sup):
        sp.append(n)
    s.append(e)
    s.append(sb)
    s.append(sp)
    return s


def mfrac(num, den):
    f = m_el("f")
    n = m_el("num")
    for x in wrap_nodes(num):
        n.append(x)
    d = m_el("den")
    for x in wrap_nodes(den):
        d.append(x)
    f.append(n)
    f.append(d)
    return f


def md(inner, beg="(", end=")"):
    d = m_el("d")
    dpr = m_el("dPr")
    bc = m_el("begChr")
    bc.set(qn("m:val"), beg)
    ec = m_el("endChr")
    ec.set(qn("m:val"), end)
    dpr.append(bc)
    dpr.append(ec)
    d.append(dpr)
    e = m_el("e")
    for x in wrap_nodes(inner):
        e.append(x)
    d.append(e)
    return d


def mrad(inner):
    rad = m_el("rad")
    rpr = m_el("radPr")
    dh = m_el("degHide")
    dh.set(qn("m:val"), "1")
    rpr.append(dh)
    rad.append(rpr)
    rad.append(m_el("deg"))
    e = m_el("e")
    for x in wrap_nodes(inner):
        e.append(x)
    rad.append(e)
    return rad


def msum(sub, sup, body):
    nary = m_el("nary")
    npr = m_el("naryPr")
    chr_el = m_el("chr")
    chr_el.set(qn("m:val"), "∑")
    npr.append(chr_el)
    nary.append(npr)
    sb = m_el("sub")
    for x in wrap_nodes(sub):
        sb.append(x)
    sp = m_el("sup")
    for x in wrap_nodes(sup):
        sp.append(x)
    e = m_el("e")
    for x in wrap_nodes(body):
        e.append(x)
    nary.append(sb)
    nary.append(sp)
    nary.append(e)
    return nary


def mbar(inner):
    b = m_el("bar")
    bpr = m_el("barPr")
    pos = m_el("pos")
    pos.set(qn("m:val"), "top")
    bpr.append(pos)
    b.append(bpr)
    e = m_el("e")
    for x in wrap_nodes(inner):
        e.append(x)
    b.append(e)
    return b


def omath(*nodes):
    om = m_el("oMath")
    for n in nodes:
        for x in wrap_nodes(n):
            om.append(x)
    return om


def P_fn(*inner):
    return [mr("P"), md(list(inner))]


def build_equations():
    """Return dict mapping formula number '(X.Y)' -> <m:oMath> element."""
    eqs = {}

    # (1.1) X = T + E
    eqs["(1.1)"] = omath(mr("X = T + E"))

    # (1.2) P(Y_ij = 1 | θ_i) = c_j + (1 - c_j) / (1 + exp(-a_j(θ_i - b_j)))
    eqs["(1.2)"] = omath(
        P_fn(msub(mr("Y"), mr("ij")), mr(" = 1 | "), msub(mr("θ"), mr("i"))),
        mr(" = "), msub(mr("c"), mr("j")), mr(" + "),
        mfrac(
            [mr("1 − "), msub(mr("c"), mr("j"))],
            [mr("1 + "), mr("exp", plain=True), md([mr("−"), msub(mr("a"), mr("j")), md([msub(mr("θ"), mr("i")), mr(" − "), msub(mr("b"), mr("j"))])])]
        )
    )

    # (1.6) h_t = tanh(W_hh h_{t-1} + W_xh x_t + b_h), y_t = σ(W_hy h_t + b_y)
    eqs["(1.6)"] = omath(
        msub(mr("h"), mr("t")), mr(" = "), mr("tanh", plain=True),
        md([msub(mr("W"), mr("hh")), msub(mr("h"), mr("t−1")), mr(" + "), msub(mr("W"), mr("xh")), msub(mr("x"), mr("t")), mr(" + "), msub(mr("b"), mr("h"))]),
        mr(",  "),
        msub(mr("y"), mr("t")), mr(" = σ"),
        md([msub(mr("W"), mr("hy")), msub(mr("h"), mr("t")), mr(" + "), msub(mr("b"), mr("y"))])
    )

    # (1.7) P(L_t | Y_t = 1) = (0.15 · 0.90) / (0.15 · 0.90 + 0.85 · 0.20) = 0.135 / (0.135 + 0.170) ≈ 0.443
    eqs["(1.7)"] = omath(
        P_fn(msub(mr("L"), mr("t")), mr(" | "), msub(mr("Y"), mr("t")), mr(" = 1")),
        mr(" = "),
        mfrac([mr("0.15 · 0.90", plain=True)], [mr("0.15 · 0.90 + 0.85 · 0.20", plain=True)]),
        mr(" = "),
        mfrac([mr("0.135", plain=True)], [mr("0.135 + 0.170", plain=True)]),
        mr(" ≈ 0.443", plain=True)
    )

    # (1.8) P(L_{t+1}) = 0.443 + (1 - 0.443) · 0.20 = 0.554
    eqs["(1.8)"] = omath(
        P_fn(msub(mr("L"), mr("t+1"))),
        mr(" = 0.443 + (1 − 0.443) · 0.20 = 0.554", plain=True)
    )

    # (1.9) P(L_1) = (0.50 · 0.10) / (0.50 · 0.10 + 0.50 · 0.80) = 0.05 / 0.45 ≈ 0.111
    eqs["(1.9)"] = omath(
        P_fn(msub(mr("L"), mr("1"))),
        mr(" = "),
        mfrac([mr("0.50 · 0.10", plain=True)], [mr("0.50 · 0.10 + 0.50 · 0.80", plain=True)]),
        mr(" = "),
        mfrac([mr("0.05", plain=True)], [mr("0.45", plain=True)]),
        mr(" ≈ 0.111", plain=True)
    )

    # (2.3) P(L_{t+1}^raw) = P(L_t | Y_t) + (1 - P(L_t | Y_t)) · P(T)
    eqs["(2.3)"] = omath(
        P_fn(msubsup(mr("L"), mr("t+1"), mr("raw", plain=True))),
        mr(" = "),
        P_fn(msub(mr("L"), mr("t")), mr(" | "), msub(mr("Y"), mr("t"))),
        mr(" + "),
        md([mr("1 − "), P_fn(msub(mr("L"), mr("t")), mr(" | "), msub(mr("Y"), mr("t")))]),
        mr(" · "), P_fn(mr("T"))
    )

    # (2.4) ∂P(L_t|Y_t=1)/∂P(G_t) = - ... / [...]^2
    eqs["(2.4)"] = omath(
        mfrac(
            [mr("∂"), P_fn(msub(mr("L"), mr("t")), mr(" | "), msub(mr("Y"), mr("t")), mr(" = 1"))],
            [mr("∂"), P_fn(msub(mr("G"), mr("t")))]
        ),
        mr(" = −"),
        mfrac(
            [P_fn(msub(mr("L"), mr("t−1"))), md([mr("1 − "), P_fn(msub(mr("L"), mr("t−1")))]), md([mr("1 − "), P_fn(msub(mr("S"), mr("t")))])],
            [msup(md([P_fn(msub(mr("L"), mr("t−1"))), md([mr("1 − "), P_fn(msub(mr("S"), mr("t")))]), mr(" + "), md([mr("1 − "), P_fn(msub(mr("L"), mr("t−1")))]), P_fn(msub(mr("G"), mr("t")))], beg="[", end="]"), mr("2"))]
        )
    )

    # (2.5) ∂P(L_t|Y_t=1)/∂P(G_t) < 0, ∀ P(L_{t-1}) ∈ (0; 1)
    eqs["(2.5)"] = omath(
        mfrac(
            [mr("∂"), P_fn(msub(mr("L"), mr("t")), mr(" | "), msub(mr("Y"), mr("t")), mr(" = 1"))],
            [mr("∂"), P_fn(msub(mr("G"), mr("t")))]
        ),
        mr(" < 0,  ∀ "), P_fn(msub(mr("L"), mr("t−1"))), mr(" ∈ (0; 1)")
    )

    # (2.6) ∂P(L_t|Y_t=0)/∂P(S_t) = ... > 0
    eqs["(2.6)"] = omath(
        mfrac(
            [mr("∂"), P_fn(msub(mr("L"), mr("t")), mr(" | "), msub(mr("Y"), mr("t")), mr(" = 0"))],
            [mr("∂"), P_fn(msub(mr("S"), mr("t")))]
        ),
        mr(" = "),
        mfrac(
            [P_fn(msub(mr("L"), mr("t−1"))), md([mr("1 − "), P_fn(msub(mr("L"), mr("t−1")))]), md([mr("1 − "), P_fn(msub(mr("G"), mr("t")))])],
            [msup(md([P_fn(msub(mr("L"), mr("t−1"))), P_fn(msub(mr("S"), mr("t"))), mr(" + "), md([mr("1 − "), P_fn(msub(mr("L"), mr("t−1")))]), md([mr("1 − "), P_fn(msub(mr("G"), mr("t")))])], beg="[", end="]"), mr("2"))]
        ),
        mr(" > 0")
    )

    # (2.7) P(L_{t+1}) = max(P_min, min(P_max, P(L_{t+1}^raw)))
    eqs["(2.7)"] = omath(
        P_fn(msub(mr("L"), mr("t+1"))),
        mr(" = "), mr("max", plain=True),
        md([msub(mr("P"), mr("min", plain=True)), mr(", "), mr("min", plain=True), md([msub(mr("P"), mr("max", plain=True)), mr(", "), P_fn(msubsup(mr("L"), mr("t+1"), mr("raw", plain=True)))])])
    )

    # (2.8)-(2.13) numeric clamping trace
    eqs["(2.8)"] = omath(
        P_fn(msub(mr("L"), mr("1")), mr(" | "), msub(mr("Y"), mr("1")), mr(" = 1")),
        mr(" = "), mfrac([mr("0.05 · 0.90", plain=True)], [mr("0.05 · 0.90 + 0.95 · 0.15", plain=True)]),
        mr(" = "), mfrac([mr("0.045", plain=True)], [mr("0.045 + 0.1425", plain=True)]),
        mr(" ≈ 0.240", plain=True)
    )
    eqs["(2.9)"] = omath(
        P_fn(msub(mr("L"), mr("2"))),
        mr(" = 0.240 + (1 − 0.240) · 0.20 = 0.392", plain=True)
    )
    eqs["(2.10)"] = omath(
        P_fn(msub(mr("L"), mr("2")), mr(" | "), msub(mr("Y"), mr("2")), mr(" = 1")),
        mr(" = "), mfrac([mr("0.392 · 0.90", plain=True)], [mr("0.392 · 0.90 + 0.608 · 0.15", plain=True)]),
        mr(" = "), mfrac([mr("0.3528", plain=True)], [mr("0.3528 + 0.0912", plain=True)]),
        mr(" ≈ 0.795", plain=True)
    )
    eqs["(2.11)"] = omath(
        P_fn(msub(mr("L"), mr("3"))),
        mr(" = 0.795 + (1 − 0.795) · 0.20 = 0.836", plain=True)
    )
    eqs["(2.12)"] = omath(
        P_fn(msub(mr("L"), mr("3")), mr(" | "), msub(mr("Y"), mr("3")), mr(" = 1")),
        mr(" = "), mfrac([mr("0.836 · 0.90", plain=True)], [mr("0.836 · 0.90 + 0.164 · 0.15", plain=True)]),
        mr(" = "), mfrac([mr("0.7524", plain=True)], [mr("0.7524 + 0.0246", plain=True)]),
        mr(" ≈ 0.968", plain=True)
    )
    eqs["(2.13)"] = omath(
        P_fn(msub(mr("L"), mr("4"))),
        mr(" = "), mr("min", plain=True), md([mr("0.999, 0.968 + (1 − 0.968) · 0.20", plain=True)]),
        mr(" = 0.974", plain=True)
    )

    # (2.14) E_t = <Δt_solve, WPM, N_backspaces, N_paste, R_paste, T_first_key, R_blur>
    eqs["(2.14)"] = omath(
        msub(mr("E"), mr("t")), mr(" = "),
        md([
            mr("Δ"), msub(mr("t"), mr("solve", plain=True)), mr(", "),
            mr("WPM", plain=True), mr(", "),
            msub(mr("N"), mr("backspaces", plain=True)), mr(", "),
            msub(mr("N"), mr("paste", plain=True)), mr(", "),
            msub(mr("R"), mr("paste", plain=True)), mr(", "),
            msub(mr("T"), mr("first_key", plain=True)), mr(", "),
            msub(mr("R"), mr("blur", plain=True))
        ], beg="⟨", end="⟩")
    )

    # (2.15) P(G_t) = P(G_base) + (P(G_max) - P(G_base)) / (1 + exp(-12 · (R_paste - 0.50)))
    eqs["(2.15)"] = omath(
        P_fn(msub(mr("G"), mr("t"))), mr(" = "),
        P_fn(msub(mr("G"), mr("base", plain=True))), mr(" + "),
        mfrac(
            [P_fn(msub(mr("G"), mr("max", plain=True))), mr(" − "), P_fn(msub(mr("G"), mr("base", plain=True)))],
            [mr("1 + "), mr("exp", plain=True), md([mr("−12 · "), md([msub(mr("R"), mr("paste", plain=True)), mr(" − 0.50")])])]
        )
    )

    # (2.16) P(S_t) = P(S_base) + β_s · (1 - exp(-(Δt_solve / τ_norm))) · (N_backspaces / (N_keystrokes + 1))
    eqs["(2.16)"] = omath(
        P_fn(msub(mr("S"), mr("t"))), mr(" = "),
        P_fn(msub(mr("S"), mr("base", plain=True))), mr(" + "),
        msub(mr("β"), mr("s")), mr(" · "),
        md([mr("1 − "), mr("exp", plain=True), md([mr("−"), mfrac([mr("Δ"), msub(mr("t"), mr("solve", plain=True))], [msub(mr("τ"), mr("norm", plain=True))])])]),
        mr(" · "),
        mfrac([msub(mr("N"), mr("backspaces", plain=True))], [msub(mr("N"), mr("keystrokes", plain=True)), mr(" + 1")])
    )

    # (2.17) C_trust = w_1·ψ(WPM) + w_2·(1 - R_paste) + w_3·φ(T_first_key) + w_4·(1 - R_blur)
    eqs["(2.17)"] = omath(
        msub(mr("C"), mr("trust", plain=True)), mr(" = "),
        msub(mr("w"), mr("1")), mr(" · ψ"), md([mr("WPM", plain=True)]), mr(" + "),
        msub(mr("w"), mr("2")), mr(" · "), md([mr("1 − "), msub(mr("R"), mr("paste", plain=True))]), mr(" + "),
        msub(mr("w"), mr("3")), mr(" · φ"), md([msub(mr("T"), mr("first_key", plain=True))]), mr(" + "),
        msub(mr("w"), mr("4")), mr(" · "), md([mr("1 − "), msub(mr("R"), mr("blur", plain=True))])
    )

    # (2.18) ψ(WPM) = exp(-((WPM - 65)^2 / (2 · 35^2)))
    eqs["(2.18)"] = omath(
        mr("ψ"), md([mr("WPM", plain=True)]), mr(" = "),
        mr("exp", plain=True),
        md([mr("−"), mfrac([msup(md([mr("WPM", plain=True), mr(" − 65")]), mr("2"))], [mr("2 · "), msup(mr("35"), mr("2"))])])
    )

    # (2.19) φ(T_first_key) = 1 / (1 + exp(-0.1 · (T_first_key - 5)))
    eqs["(2.19)"] = omath(
        mr("φ"), md([msub(mr("T"), mr("first_key", plain=True))]), mr(" = "),
        mfrac(
            [mr("1")],
            [mr("1 + "), mr("exp", plain=True), md([mr("−0.1 · "), md([msub(mr("T"), mr("first_key", plain=True)), mr(" − 5")])])]
        )
    )

    # (2.20) Pred(v_curr) = {u ∈ V | (u, v_curr) ∈ E}
    eqs["(2.20)"] = omath(
        mr("Pred", plain=True), md([msub(mr("v"), mr("curr", plain=True))]), mr(" = "),
        md([mr("u ∈ V | "), md([mr("u, "), msub(mr("v"), mr("curr", plain=True))]), mr(" ∈ E")], beg="{", end="}")
    )

    # (2.21) u_remedy = argmin_{u ∈ Pred(v_curr)} P(L_u)
    eqs["(2.21)"] = omath(
        msub(mr("u"), mr("remedy", plain=True)), mr(" = "),
        msub(mr("argmin", plain=True), [mr("u ∈ "), mr("Pred", plain=True), md([msub(mr("v"), mr("curr", plain=True))])]),
        mr(" "), P_fn(msub(mr("L"), mr("u")))
    )

    # (2.22) ∀ v ∈ V_module : P(L_v) ≥ θ_mastery,  θ_mastery = 0.85
    eqs["(2.22)"] = omath(
        mr("∀ v ∈ "), msub(mr("V"), mr("module", plain=True)), mr(" : "),
        P_fn(msub(mr("L"), mr("v"))), mr(" ≥ "), msub(mr("θ"), mr("mastery", plain=True)),
        mr(",   "), msub(mr("θ"), mr("mastery", plain=True)), mr(" = 0.85")
    )

    # (2.23) \bar{C}_trust = (1/M) ∑_{i=1}^M C_trust^(i) ≥ 0.75
    eqs["(2.23)"] = omath(
        msub(mbar(mr("C")), mr("trust", plain=True)), mr(" = "),
        mfrac([mr("1")], [mr("M")]),
        msum([mr("i = 1")], [mr("M")], [msubsup(mr("C"), mr("trust", plain=True), md([mr("i")]))]),
        mr(" ≥ 0.75")
    )

    # (2.24) H_audit = keccak256(abi.encodePacked(addr_student, id_module, \bar{P}_L, \bar{C}_trust, timestamp, nonce))
    eqs["(2.24)"] = omath(
        msub(mr("H"), mr("audit", plain=True)), mr(" = "),
        mr("keccak256", plain=True),
        md([
            mr("abi.encodePacked", plain=True),
            md([
                msub(mr("addr"), mr("student", plain=True)), mr(", "),
                msub(mr("id"), mr("module", plain=True)), mr(", "),
                msub(mbar(mr("P")), mr("L")), mr(", "),
                msub(mbar(mr("C")), mr("trust", plain=True)), mr(", "),
                mr("timestamp", plain=True), mr(", "),
                mr("nonce", plain=True)
            ])
        ])
    )

    # (3.1) H_code = sha256(code || taskId || studentId)
    eqs["(3.1)"] = omath(
        msub(mr("H"), mr("code", plain=True)), mr(" = "),
        mr("sha256", plain=True),
        md([mr("code || taskId || studentId", plain=True)])
    )

    # (В.1) RMSE = sqrt((1/N) ∑_{i=1}^N (Y_i - P(Y_i = 1))^2)
    eqs["(В.1)"] = omath(
        mr("RMSE", plain=True), mr(" = "),
        mrad([
            mfrac([mr("1")], [mr("N")]),
            msum([mr("i = 1")], [mr("N")], [msup(md([msub(mr("Y"), mr("i")), mr(" − "), P_fn(msub(mr("Y"), mr("i")), mr(" = 1"))]), mr("2"))])
        ])
    )

    # (В.2) MAE = (1/N) ∑_{i=1}^N |Y_i - P(Y_i = 1)|
    eqs["(В.2)"] = omath(
        mr("MAE", plain=True), mr(" = "),
        mfrac([mr("1")], [mr("N")]),
        msum([mr("i = 1")], [mr("N")], [md([msub(mr("Y"), mr("i")), mr(" − "), P_fn(msub(mr("Y"), mr("i")), mr(" = 1"))], beg="|", end="|")])
    )

    return eqs


def apply_standard_formula_tabs(p):
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.space_before = Pt(4)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.5
    pf.tab_stops.clear_all()
    pf.tab_stops.add_tab_stop(Cm(8.5), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Cm(17.0), WD_TAB_ALIGNMENT.RIGHT)


def make_tab_run():
    r = w_el("r")
    rpr = w_el("rPr")
    rf = w_el("rFonts")
    rf.set(qn("w:ascii"), "Times New Roman")
    rf.set(qn("w:hAnsi"), "Times New Roman")
    rpr.append(rf)
    for sz_tag in ("sz", "szCs"):
        sz = w_el(sz_tag)
        sz.set(qn("w:val"), "28")
        rpr.append(sz)
    r.append(rpr)
    r.append(w_el("tab"))
    return r


def make_num_run(num_str):
    r = w_el("r")
    rpr = w_el("rPr")
    rf = w_el("rFonts")
    rf.set(qn("w:ascii"), "Times New Roman")
    rf.set(qn("w:hAnsi"), "Times New Roman")
    rpr.append(rf)
    for sz_tag in ("sz", "szCs"):
        sz = w_el(sz_tag)
        sz.set(qn("w:val"), "28")
        rpr.append(sz)
    r.append(rpr)
    t = w_el("t")
    t.text = num_str
    r.append(t)
    return r


def main():
    doc = docx.Document(str(IN_DOCX))
    eqs = build_equations()

    # 1. Merge split formula (2.17) (p[236] + p[237])
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip().startswith("C_trust = w_1") and i + 1 < len(doc.paragraphs) and "(2.17)" in doc.paragraphs[i + 1].text:
            el_next = doc.paragraphs[i + 1]._element
            el_next.getparent().remove(el_next)
            # Tag p with '(2.17)' so loop below replaces it cleanly
            p.text = "\tC_trust\t(2.17)"
            break

    # 2. Standardize every numbered formula paragraph
    converted = 0
    standardized_existing = 0
    for p in doc.paragraphs:
        m = re.search(r"(\(\d+\.\d+\)|\(В\.\d+\)|\(А\.\d+\))\s*$", p.text.rstrip())
        if not m:
            continue
        num_str = m.group(1)
        p_el = p._element

        if num_str in eqs:
            # Replace paragraph content with: \t + <m:oMath> + \t + (X.Y)
            for child in list(p_el):
                if child.tag != qn("w:pPr"):
                    p_el.remove(child)
            apply_standard_formula_tabs(p)
            p_el.append(make_tab_run())
            p_el.append(eqs[num_str])
            p_el.append(make_tab_run())
            p_el.append(make_num_run(num_str))
            converted += 1
        elif "<m:oMath" in p_el.xml:
            # Existing OMML equation (1.3-1.5, 2.1-2.2): extract oMath(s), rebuild clean \t + oMath + \t + (X.Y)
            omaths = list(p_el.findall(qn("m:oMath")))
            for child in list(p_el):
                if child.tag != qn("w:pPr"):
                    p_el.remove(child)
            apply_standard_formula_tabs(p)
            p_el.append(make_tab_run())
            for om in omaths:
                p_el.append(om)
            p_el.append(make_tab_run())
            p_el.append(make_num_run(num_str))
            standardized_existing += 1
        else:
            # Code-like expression (1.10, А.1, А.2): ensure clean \t + expr + \t + (X.Y)
            raw_expr = p.text[: m.start()].strip()
            for child in list(p_el):
                if child.tag != qn("w:pPr"):
                    p_el.remove(child)
            apply_standard_formula_tabs(p)
            p_el.append(make_tab_run())
            p_el.append(make_num_run(raw_expr))
            p_el.append(make_tab_run())
            p_el.append(make_num_run(num_str))

    doc.save(str(OUT_DOCX))
    print(f"Converted to native OMML: {converted}")
    print(f"Standardized existing OMML: {standardized_existing}")
    print(f"Saved {OUT_DOCX}")


if __name__ == "__main__":
    main()
