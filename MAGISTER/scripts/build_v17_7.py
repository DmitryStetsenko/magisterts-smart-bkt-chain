"""
Build script for V-17.7-Магістерська_робота_122.docx.

Converts all inline mathematical variables with underscore subscripts
(e.g., P(G_t), P(S_t), C_trust, P(L_0), R_paste, T_first_key, θ_mastery,
barC_trust, barP_L) across ALL prose paragraphs and table cells into
proper Word subscripts (run.font.subscript = True), while leaving code
blocks, URLs, file names, and UPPER_CASE / snake_case code identifiers untouched.
"""

from copy import deepcopy
from pathlib import Path
import re
import docx
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
IN_DOCX = RELEASE_DIR / "V-17.6-Магістерська_робота_122.docx"
OUT_DOCX = RELEASE_DIR / "V-17.7-Магістерська_робота_122.docx"

# Exact math base -> subscript mapping (only genuine mathematical symbols)
MATH_SUB_RE = re.compile(
    r"(?<![A-Za-z0-9_])"
    r"(barC|barP|Δt|[CEGHILNPRSTVYhuvwtβθτ])"
    r"_(\{[A-Za-z0-9+\-]+\}|[A-Za-z0-9+\-]+(?:_[A-Za-z0-9]+)?)"
)

CODE_BLACKLIST = {
    "addr_student", "id_module", "t_calc_ignore",  # addr_student/id_module are Solidity var names
}


def clone_rpr(src_run):
    rPr = src_run._element.find(qn("w:rPr"))
    return deepcopy(rPr) if rPr is not None else None


def append_run_like(p_el, rPr_template, text, subscript=False):
    r_el = docx.oxml.OxmlElement("w:r")
    if rPr_template is not None:
        rPr = deepcopy(rPr_template)
        if subscript:
            va = rPr.find(qn("w:vertAlign"))
            if va is None:
                va = docx.oxml.OxmlElement("w:vertAlign")
                rPr.append(va)
            va.set(qn("w:val"), "subscript")
        r_el.append(rPr)
    elif subscript:
        rPr = docx.oxml.OxmlElement("w:rPr")
        va = docx.oxml.OxmlElement("w:vertAlign")
        va.set(qn("w:val"), "subscript")
        rPr.append(va)
        r_el.append(rPr)

    t_el = docx.oxml.OxmlElement("w:t")
    if text.startswith(" ") or text.endswith(" "):
        t_el.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t_el.text = text
    r_el.append(t_el)
    p_el.append(r_el)


def process_paragraph(p):
    xml = p._element.xml
    # Skip code blocks
    if "Consolas" in xml or "Courier" in xml or "0284C7" in xml or "F8FAFC" in xml:
        return 0

    # Quick check if any run has a math subscript candidate
    if not any("_" in r.text for r in p.runs):
        return 0

    # Reconstruct runs cleanly (only touching runs that contain math subscripts,
    # leaving oMath, comment refs, and unrelated runs in their exact XML positions)
    count = 0
    for r in list(p.runs):
        txt = r.text
        if not txt or "_" not in txt:
            continue
        # Skip URLs or file paths
        if "http" in txt or ".ts" in txt or ".py" in txt or ".js" in txt or ".md" in txt:
            continue
        matches = list(MATH_SUB_RE.finditer(txt))
        if not matches:
            continue

        r_el = r._element
        parent = r_el.getparent()
        if parent is None or parent.tag != qn("w:p"):
            continue
        rPr_tpl = clone_rpr(r)

        new_els = []
        pos = 0
        changed = False
        for m in matches:
            full = m.group(0)
            if full in CODE_BLACKLIST:
                continue
            base, sub = m.group(1), m.group(2)
            # Clean braces / inner underscore in subscript
            if sub.startswith("{") and sub.endswith("}"):
                sub = sub[1:-1]
            sub = sub.replace("_", " ")
            if base == "barC":
                base = "C\u0304"
            elif base == "barP":
                base = "P\u0304"

            if m.start() > pos:
                new_els.append((txt[pos : m.start()], False))
            new_els.append((base, False))
            new_els.append((sub, True))
            pos = m.end()
            changed = True
            count += 1

        if not changed:
            continue
        if pos < len(txt):
            new_els.append((txt[pos:], False))

        # Insert new runs in place of r_el
        idx = list(parent).index(r_el)
        temp_p = docx.oxml.OxmlElement("w:p")
        for seg_txt, is_sub in new_els:
            if seg_txt:
                append_run_like(temp_p, rPr_tpl, seg_txt, subscript=is_sub)
        for offset, nr in enumerate(list(temp_p)):
            temp_p.remove(nr)
            parent.insert(idx + offset, nr)
        parent.remove(r_el)

    return count


def main():
    doc = docx.Document(str(IN_DOCX))
    total_replaced = 0

    for p in doc.paragraphs:
        total_replaced += process_paragraph(p)

    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    total_replaced += process_paragraph(p)

    doc.save(str(OUT_DOCX))
    print(f"Converted inline underscore subscripts: {total_replaced}")
    print(f"Saved {OUT_DOCX}")


if __name__ == "__main__":
    main()
