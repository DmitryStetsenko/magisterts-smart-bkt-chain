"""
Build script for V-16.3-Магістерська_робота_122.docx.

Based on V-16.2, applying proportional column widths (w:tblGrid + w:tcW + fixed
layout) to all equal-width / poorly-proportioned tables across Sections 1–5
without modifying any text, formulas, images, or Appendix A tables.
"""

from pathlib import Path
import sys
import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v16_2 as v162
import build_v16_1 as v161

RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-16.3-Магістерська_робота_122.docx"


def compute_proportional_widths(tbl, total_width=9638):
    cols = len(tbl.columns)
    weights = []
    for c in range(cols):
        hdr_txt = tbl.rows[0].cells[c].text.strip().replace("\n", " ")
        body_lens = [len(tbl.rows[r].cells[c].text.strip()) for r in range(1, len(tbl.rows))]
        max_body = max(body_lens) if body_lens else 0
        avg_body = sum(body_lens) / len(body_lens) if body_lens else 0
        eff = 0.40 * len(hdr_txt) + 0.40 * max_body + 0.20 * avg_body
        weights.append(max(eff, 8.0) ** 0.72)

    s = sum(weights)
    raw = [int(round(total_width * w / s)) for w in weights]

    # Enforce minimum column width (~1.9 cm = 1080 dxa)
    min_w = 1080
    for i in range(cols):
        if raw[i] < min_w:
            raw[i] = min_w
    # Adjust largest column so sum == total_width
    diff = total_width - sum(raw)
    max_idx = max(range(cols), key=lambda i: raw[i])
    raw[max_idx] += diff
    return raw


def apply_table_widths(tbl_el, widths):
    tblPr = tbl_el.find(qn("w:tblPr"))
    if tblPr is None:
        tblPr = OxmlElement("w:tblPr")
        tbl_el.insert(0, tblPr)

    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:w"), str(sum(widths)))
    tblW.set(qn("w:type"), "dxa")

    tblLayout = tblPr.find(qn("w:tblLayout"))
    if tblLayout is None:
        tblLayout = OxmlElement("w:tblLayout")
        tblPr.append(tblLayout)
    tblLayout.set(qn("w:type"), "fixed")

    tblGrid = tbl_el.find(qn("w:tblGrid"))
    if tblGrid is not None:
        gridCols = tblGrid.findall(qn("w:gridCol"))
        for idx, gc in enumerate(gridCols):
            if idx < len(widths):
                gc.set(qn("w:w"), str(widths[idx]))

    for tr in tbl_el.findall(qn("w:tr")):
        tcs = tr.findall(qn("w:tc"))
        col_idx = 0
        for tc in tcs:
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is None:
                tcPr = OxmlElement("w:tcPr")
                tc.insert(0, tcPr)
            gridSpan_el = tcPr.find(qn("w:gridSpan"))
            span = int(gridSpan_el.get(qn("w:val"), 1)) if gridSpan_el is not None else 1
            w_val = sum(widths[col_idx : col_idx + span])
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = OxmlElement("w:tcW")
                tcPr.insert(0, tcW)
            tcW.set(qn("w:w"), str(w_val))
            tcW.set(qn("w:type"), "dxa")
            col_idx += span


def build():
    # First build V-16.2 into OUT_DOCX, then adjust table widths in place
    v161.OUT_DOCX = OUT_DOCX
    v161.append_appendix_a = v162.append_appendix_a_exact
    v161.build()

    doc = docx.Document(str(OUT_DOCX))
    # Tables T00..T11 are main thesis tables (T02 is already well-proportioned,
    # T12..T18 are Appendix A tables which are already proportioned).
    for idx, tbl in enumerate(doc.tables):
        if idx >= 12 or idx == 2:
            continue
        grid = [int(float(g.get(qn("w:w"), 0))) for g in tbl._element.findall("./" + qn("w:tblGrid") + "/" + qn("w:gridCol"))]
        total = sum(grid) if sum(grid) > 0 else 9638
        new_w = compute_proportional_widths(tbl, total_width=total)
        apply_table_widths(tbl._element, new_w)
        print(f"T{idx:02d}: {grid} -> {new_w}")

    doc.save(str(OUT_DOCX))
    print(f"Saved {OUT_DOCX}")


if __name__ == "__main__":
    build()
