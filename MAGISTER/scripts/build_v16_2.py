"""
Build script for V-16.2-Магістерська_робота_122.docx.

Preserves 100% of V-3.2's original XML styling (code block borders, shading,
fonts, tables, captions, and embedded images) via deepcopy(child) in ДОДАТОК А,
while mapping V-3.2 Heading 1 -> Heading 2 and Heading 2 -> Heading 3 with
explicit black color (#000000) for clean Word/Google Docs navigation.
"""

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import sys
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v16_1 as v161

ROOT = v161.ROOT
RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-16.2-Магістерська_робота_122.docx"


def set_xml_runs_black(p_el):
    for r_el in p_el.findall(qn("w:r")):
        rPr = r_el.find(qn("w:rPr"))
        if rPr is None:
            rPr = OxmlElement("w:rPr")
            r_el.insert(0, rPr)
        color_el = rPr.find(qn("w:color"))
        if color_el is None:
            color_el = OxmlElement("w:color")
            rPr.append(color_el)
        color_el.set(qn("w:val"), "000000")


def set_xml_pstyle(p_el, style_id):
    pPr = p_el.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr")
        p_el.insert(0, pPr)
    pStyle = pPr.find(qn("w:pStyle"))
    if pStyle is None:
        pStyle = OxmlElement("w:pStyle")
        pPr.insert(0, pStyle)
    pStyle.set(qn("w:val"), style_id)


def append_appendix_a_exact(doc):
    doc_tech = docx.Document(str(v161.TECH_DOCX))

    p_app = doc.add_paragraph()
    p_app.style = "Heading 1"
    pf_app = p_app.paragraph_format
    pf_app.first_line_indent = Cm(0)
    pf_app.space_before = Pt(0)
    pf_app.space_after = Pt(6)
    pf_app.line_spacing = 1.5
    pf_app.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf_app.page_break_before = True
    v161.set_run_font(p_app.add_run("ДОДАТОК А"), size_pt=14, bold=True, color=docx.shared.RGBColor(0, 0, 0))

    p_sub = doc.add_paragraph()
    pf_sub = p_sub.paragraph_format
    pf_sub.first_line_indent = Cm(0)
    pf_sub.space_before = Pt(0)
    pf_sub.space_after = Pt(12)
    pf_sub.line_spacing = 1.5
    pf_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    v161.set_run_font(
        p_sub.add_run("Програмна реалізація та технічний опис платформи Smart-BKT-Chain"),
        size_pt=14,
        bold=True,
        color=docx.shared.RGBColor(0, 0, 0),
    )

    body = doc.element.body
    sect_pr = body.find(qn("w:sectPr"))

    def insert_el_at_end(el):
        if sect_pr is not None:
            sect_pr.addprevious(el)
        else:
            body.append(el)

    skip_first_title = True
    para_map = {p._element: p for p in doc_tech.paragraphs}
    rid_cache = {}

    for child in doc_tech.element.body:
        tag = child.tag.split("}")[-1]
        if tag == "sectPr":
            continue

        if tag == "tbl":
            insert_el_at_end(deepcopy(child))
            continue

        if tag == "p":
            src_p = para_map.get(child)
            txt = src_p.text.strip() if src_p is not None else ""

            if skip_first_title and txt.startswith("ПРОГРАМНА РЕАЛІЗАЦІЯ ТА ТЕХНІЧНИЙ ОПИС"):
                skip_first_title = False
                continue

            p_copy = deepcopy(child)

            # Re-bind any embedded images into the target document's package
            for blip in p_copy.findall(".//" + qn("a:blip")):
                old_rid = blip.get(qn("r:embed"))
                if old_rid and old_rid in doc_tech.part.related_parts:
                    if old_rid not in rid_cache:
                        img_part = doc_tech.part.related_parts[old_rid]
                        new_rid, _ = doc.part.get_or_add_image(BytesIO(img_part.blob))
                        rid_cache[old_rid] = new_rid
                    blip.set(qn("r:embed"), rid_cache[old_rid])

            style_name = src_p.style.name if src_p and src_p.style else "Normal"
            if style_name == "Heading 1":
                set_xml_pstyle(p_copy, "Heading2")
                set_xml_runs_black(p_copy)
            elif style_name.startswith("Heading"):
                set_xml_pstyle(p_copy, "Heading3")
                set_xml_runs_black(p_copy)

            insert_el_at_end(p_copy)


def build():
    v161.OUT_DOCX = OUT_DOCX
    v161.append_appendix_a = append_appendix_a_exact
    v161.build()


if __name__ == "__main__":
    build()
