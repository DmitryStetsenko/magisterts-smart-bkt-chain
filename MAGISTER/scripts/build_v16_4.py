"""
Build script for V-16.4-Магістерська_робота_122.docx.

Improvements over V-16.3:
1. TOC (ЗМІСТ) order fixed:
   ЗАГАЛЬНІ ВИСНОВКИ -> ДЕКЛАРУВАННЯ -> СПИСОК -> ДОДАТОК А.
   Removed platform name 'Smart-BKT-Chain' from ДОДАТОК А title in TOC and
   body subtitle so ЗМІСТ fits cleanly on one page without wrapping.
2. Tables (T00..T11): enforced minimum column width based on the longest
   single word in each column so words like 'Платформа' / 'архітектури'
   never wrap mid-word by a single letter.
3. Code blocks across the ENTIRE thesis (Sections 1–5 and ДОДАТОК А):
   unified to full-width (indent left=0, right=0, firstLine=0), Consolas 8.5pt
   (sz=17), #F8FAFC shading, #CBD5E1 border + #0284C7 left accent border.
"""

from pathlib import Path
import re
import sys
import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v16_3 as v163
import build_v16_2 as v162
import build_v16_1 as v161

RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-16.4-Магістерська_робота_122.docx"


def compute_no_midword_widths(tbl, total_width=9638):
    cols = len(tbl.columns)
    min_ws = []
    weights = []
    for c in range(cols):
        all_texts = [tbl.rows[r].cells[c].text.strip() for r in range(len(tbl.rows))]
        # Longest single token (split on whitespace, /, -, etc. only whitespace matters for Word wrap)
        words = []
        for txt in all_texts:
            words.extend(re.split(r"[\s/]+", txt))
        max_word_len = max((len(w) for w in words if w), default=4)
        # ~125 dxa per char at 11-12pt bold + 340 dxa cell padding
        min_w = max(1050, int(max_word_len * 128 + 340))
        min_ws.append(min_w)

        hdr_len = len(all_texts[0].replace("\n", " "))
        body_lens = [len(t) for t in all_texts[1:]]
        max_body = max(body_lens) if body_lens else 0
        avg_body = sum(body_lens) / len(body_lens) if body_lens else 0
        eff = 0.35 * hdr_len + 0.45 * max_body + 0.20 * avg_body
        weights.append(max(eff, 8.0) ** 0.72)

    if sum(min_ws) >= total_width:
        scale = total_width / sum(min_ws)
        raw = [int(round(w * scale)) for w in min_ws]
    else:
        rem = total_width - sum(min_ws)
        s_w = sum(weights)
        raw = [min_ws[i] + int(round(rem * weights[i] / s_w)) for i in range(cols)]

    diff = total_width - sum(raw)
    max_idx = max(range(cols), key=lambda i: raw[i])
    raw[max_idx] += diff
    return raw


def unify_code_block_xml(p_el):
    """Apply full-width V-3.2 code block styling + Consolas 8.5pt (sz=17)."""
    pPr = p_el.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr")
        p_el.insert(0, pPr)

    # Remove old spacing, ind, jc, pBdr, shd
    for tag in ("w:spacing", "w:ind", "w:jc", "w:pBdr", "w:shd"):
        old = pPr.find(qn(tag))
        if old is not None:
            pPr.remove(old)

    sp = OxmlElement("w:spacing")
    sp.set(qn("w:line"), "264")
    sp.set(qn("w:lineRule"), "auto")
    sp.set(qn("w:before"), "80")
    sp.set(qn("w:after"), "120")
    pPr.append(sp)

    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), "0")
    ind.set(qn("w:right"), "0")
    ind.set(qn("w:firstLine"), "0")
    pPr.append(ind)

    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "left")
    pPr.append(jc)

    pBdr = OxmlElement("w:pBdr")
    for side, sz, space, col in [
        ("top", "4", "4", "CBD5E1"),
        ("left", "12", "6", "0284C7"),
        ("bottom", "4", "4", "CBD5E1"),
        ("right", "4", "4", "CBD5E1"),
    ]:
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), sz)
        b.set(qn("w:space"), space)
        b.set(qn("w:color"), col)
        pBdr.append(b)
    pPr.append(pBdr)

    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F8FAFC")
    pPr.append(shd)

    for r_el in p_el.findall(qn("w:r")):
        rPr = r_el.find(qn("w:rPr"))
        if rPr is None:
            rPr = OxmlElement("w:rPr")
            r_el.insert(0, rPr)
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        rFonts.set(qn("w:ascii"), "Consolas")
        rFonts.set(qn("w:hAnsi"), "Consolas")
        rFonts.set(qn("w:cs"), "Consolas")

        for tag in ("w:sz", "w:szCs"):
            sz_el = rPr.find(qn(tag))
            if sz_el is None:
                sz_el = OxmlElement(tag)
                rPr.append(sz_el)
            sz_el.set(qn("w:val"), "17")  # 8.5 pt

        col_el = rPr.find(qn("w:color"))
        if col_el is None:
            col_el = OxmlElement("w:color")
            rPr.append(col_el)
        col_el.set(qn("w:val"), "000000")


def is_code_paragraph(p):
    xml = p._element.xml
    txt = p.text.strip()
    if not txt:
        return False
    has_mono = ("Consolas" in xml) or ("Courier New" in xml)
    has_box = ("w:pBdr" in xml) or ("w:shd" in xml)
    return has_mono and has_box


def build():
    v161.OUT_DOCX = OUT_DOCX
    v161.append_appendix_a = v162.append_appendix_a_exact
    v161.build()

    doc = docx.Document(str(OUT_DOCX))

    # 1. Fix TOC order and shorten ДОДАТОК А title (remove platform name)
    idx_toc_app = v161.find_para_index(doc, "ДОДАТОК А.", start=20)
    idx_toc_bib = v161.find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=20)
    p_toc_app = doc.paragraphs[idx_toc_app]
    # Remove the misplaced ДОДАТОК А TOC entry before ДЕКЛАРУВАННЯ
    v161.remove_paragraphs([p_toc_app])
    # Re-find СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ in TOC and insert ДОДАТОК А right AFTER it
    idx_toc_bib = v161.find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=20)
    p_after_bib = doc.paragraphs[idx_toc_bib + 1]
    p_new_toc_app = p_after_bib.insert_paragraph_before()
    v161.format_body_para(p_new_toc_app, indent_cm=0, line_spacing=1.5, align=docx.enum.text.WD_ALIGN_PARAGRAPH.LEFT)
    v161.set_run_font(p_new_toc_app.add_run("ДОДАТОК А. Програмна реалізація та технічний опис"), size_pt=14)

    # Also remove platform name from ДОДАТОК А subtitle in body
    for p in doc.paragraphs:
        if p.text.strip() == "Програмна реалізація та технічний опис платформи Smart-BKT-Chain":
            for r in p.runs:
                r.text = "Програмна реалізація та технічний опис"

    # 2. Apply no-midword-wrap proportional widths to main thesis tables (T00..T11 except T02)
    for idx, tbl in enumerate(doc.tables):
        if idx >= 12 or idx == 2:
            continue
        grid = [int(float(g.get(qn("w:w"), 0))) for g in tbl._element.findall("./" + qn("w:tblGrid") + "/" + qn("w:gridCol"))]
        total = sum(grid) if sum(grid) > 0 else 9638
        new_w = compute_no_midword_widths(tbl, total_width=total)
        v163.apply_table_widths(tbl._element, new_w)
        print(f"T{idx:02d}: {grid} -> {new_w}")

    # 3. Unify ALL code blocks across the entire thesis to wide V-3.2 style (Consolas 8.5pt, full width)
    code_cnt = 0
    for p in doc.paragraphs:
        if is_code_paragraph(p):
            unify_code_block_xml(p._element)
            code_cnt += 1
    print(f"Unified code blocks across thesis: {code_cnt}")

    doc.save(str(OUT_DOCX))
    print(f"Saved {OUT_DOCX}")


if __name__ == "__main__":
    build()
