"""
Build script for V-16.5-Магістерська_робота_122.docx.

Improvements over V-16.4:
1. Unifies ALL code blocks across the thesis — including line-by-line
   Courier New listings without prior borders (e.g., Лістинг 2.2) — to
   the standard full-width V-3.2 style (Consolas 8.5pt, #F8FAFC, #CBD5E1,
   #0284C7 left accent), merging consecutive code lines seamlessly.
2. Fixes table cell alignments across ALL 19 tables (never JUSTIFY):
   - Header row: horizontal CENTER, vertical center.
   - Body rows: vertical center; horizontal CENTER for short/numeric/code
     columns (max body length <= 28 chars), horizontal LEFT for descriptive
     text columns.
"""

from pathlib import Path
import sys
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v16_4 as v164
import build_v16_3 as v163
import build_v16_2 as v162
import build_v16_1 as v161

RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-16.5-Магістерська_робота_122.docx"


def has_mono_font(p):
    xml = p._element.xml
    return ("Consolas" in xml) or ("Courier New" in xml) or ("Courier" in xml)


def unify_code_line_xml(p_el, is_multiline_seq=False):
    v164.unify_code_block_xml(p_el)
    if is_multiline_seq:
        pPr = p_el.find(qn("w:pPr"))
        sp = pPr.find(qn("w:spacing"))
        if sp is not None:
            sp.set(qn("w:before"), "0")
            sp.set(qn("w:after"), "0")
            sp.set(qn("w:line"), "240")


def apply_table_alignment(tbl):
    cols = len(tbl.columns)
    col_aligns = []
    for c in range(cols):
        body_lens = [len(tbl.rows[r].cells[c].text.strip()) for r in range(1, len(tbl.rows))]
        max_b = max(body_lens) if body_lens else 0
        col_aligns.append(WD_ALIGN_PARAGRAPH.CENTER if max_b <= 28 else WD_ALIGN_PARAGRAPH.LEFT)

    for r_idx, row in enumerate(tbl.rows):
        for c_idx, cell in enumerate(row.cells):
            tcPr = cell._tc.get_or_add_tcPr()
            vAlign = tcPr.find(qn("w:vAlign"))
            if vAlign is None:
                vAlign = OxmlElement("w:vAlign")
                tcPr.append(vAlign)
            vAlign.set(qn("w:val"), "center")

            target_align = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 else col_aligns[c_idx]
            for p in cell.paragraphs:
                p.alignment = target_align
                p.paragraph_format.first_line_indent = docx.shared.Cm(0)


def build():
    v161.OUT_DOCX = OUT_DOCX
    v161.append_appendix_a = v162.append_appendix_a_exact
    v161.build()

    doc = docx.Document(str(OUT_DOCX))

    # 1. Fix TOC order and shorten ДОДАТОК А title (remove platform name)
    idx_toc_app = v161.find_para_index(doc, "ДОДАТОК А.", start=20)
    v161.remove_paragraphs([doc.paragraphs[idx_toc_app]])
    idx_toc_bib = v161.find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=20)
    p_after_bib = doc.paragraphs[idx_toc_bib + 1]
    p_new_toc_app = p_after_bib.insert_paragraph_before()
    v161.format_body_para(p_new_toc_app, indent_cm=0, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    v161.set_run_font(p_new_toc_app.add_run("ДОДАТОК А. Програмна реалізація та технічний опис"), size_pt=14)

    for p in doc.paragraphs:
        if p.text.strip() == "Програмна реалізація та технічний опис платформи Smart-BKT-Chain":
            for r in p.runs:
                r.text = "Програмна реалізація та технічний опис"

    # 2. Apply no-midword-wrap proportional widths to main thesis tables (T00..T11 except T02)
    #    and clean alignment (no JUSTIFY) to ALL 19 tables.
    for idx, tbl in enumerate(doc.tables):
        if idx < 12 and idx != 2:
            grid = [int(float(g.get(qn("w:w"), 0))) for g in tbl._element.findall("./" + qn("w:tblGrid") + "/" + qn("w:gridCol"))]
            total = sum(grid) if sum(grid) > 0 else 9638
            new_w = v164.compute_no_midword_widths(tbl, total_width=total)
            v163.apply_table_widths(tbl._element, new_w)
        apply_table_alignment(tbl)

    # 3. Unify ALL code blocks across the thesis (including Courier New blocks without prior borders)
    n = len(doc.paragraphs)
    is_code = [has_mono_font(p) and bool(p.text.strip()) for p in doc.paragraphs]
    # Include empty spacer paragraphs strictly inside a multi-paragraph code listing (e.g., Лістинг 2.2)
    for i in range(1, n - 1):
        if not is_code[i] and not doc.paragraphs[i].text.strip():
            prev_c = any(is_code[j] for j in range(max(0, i - 2), i))
            next_c = any(is_code[j] for j in range(i + 1, min(n, i + 3)))
            if prev_c and next_c:
                is_code[i] = True

    code_cnt = 0
    for i, p in enumerate(doc.paragraphs):
        if is_code[i]:
            in_seq = (i > 0 and is_code[i - 1]) or (i + 1 < n and is_code[i + 1])
            unify_code_line_xml(p._element, is_multiline_seq=in_seq)
            code_cnt += 1
    print(f"Unified code paragraphs across thesis: {code_cnt}")

    doc.save(str(OUT_DOCX))
    print(f"Saved {OUT_DOCX}")


if __name__ == "__main__":
    build()
