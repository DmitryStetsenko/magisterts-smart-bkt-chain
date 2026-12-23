"""
Build script for V-16.2-Магістерська_робота_122.docx.

Based on build_v16_1.py, fixing Appendix A heading styles so all sections
(Heading 2) and subsections (Heading 3) inside ДОДАТОК А (Heading 1) form
proper hierarchical navigation in Word and Google Docs, while keeping
'Навчальний простір первинної дидактики' as 'normal' (bold) so it does not
create an unnumbered subsection in navigation.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v16_1 as v161

ROOT = v161.ROOT
RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-16.2-Магістерська_робота_122.docx"


def append_appendix_a_with_headings(doc):
    from copy import deepcopy
    from io import BytesIO
    import docx
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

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
    v161.set_run_font(p_app.add_run("ДОДАТОК А"), size_pt=14, bold=True, color=RGBColor(0, 0, 0))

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

            blips = child.findall(".//" + qn("a:blip"))
            if blips:
                for blip in blips:
                    r_id = blip.get(qn("r:embed"))
                    if r_id and r_id in doc_tech.part.related_parts:
                        img_part = doc_tech.part.related_parts[r_id]
                        p_img = doc.add_paragraph()
                        pf_img = p_img.paragraph_format
                        pf_img.first_line_indent = Cm(0)
                        pf_img.space_before = Pt(6)
                        pf_img.space_after = Pt(3)
                        pf_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        pf_img.keep_with_next = True
                        p_img.add_run().add_picture(BytesIO(img_part.blob), width=Cm(15.5))
                if not txt:
                    continue

            if not txt:
                continue

            style_name = src_p.style.name if src_p and src_p.style else "Normal"
            p_xml = child.xml
            is_code = ("Consolas" in p_xml or "Courier" in p_xml) and ("w:shd" in p_xml or "\n" in src_p.text)
            is_caption = txt.startswith("Мал. ") or txt.startswith("Рисунок ") or txt.startswith("Таблиця ")

            p_new = doc.add_paragraph()
            if style_name == "Heading 1":
                p_new.style = "Heading 2"
                pf = p_new.paragraph_format
                pf.first_line_indent = Cm(1.25)
                pf.space_before = Pt(12)
                pf.space_after = Pt(6)
                pf.line_spacing = 1.5
                pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                pf.keep_with_next = True
                v161.set_run_font(p_new.add_run(txt), size_pt=14, bold=True, color=RGBColor(0, 0, 0))
            elif style_name.startswith("Heading"):
                p_new.style = "Heading 3"
                pf = p_new.paragraph_format
                pf.first_line_indent = Cm(1.25)
                pf.space_before = Pt(10)
                pf.space_after = Pt(4)
                pf.line_spacing = 1.5
                pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                pf.keep_with_next = True
                v161.set_run_font(p_new.add_run(txt), size_pt=14, bold=True, color=RGBColor(0, 0, 0))
            elif is_code:
                pf = p_new.paragraph_format
                pf.first_line_indent = Cm(0)
                pf.left_indent = Cm(0.5)
                pf.right_indent = Cm(0.5)
                pf.space_before = Pt(4)
                pf.space_after = Pt(6)
                pf.line_spacing = 1.15
                pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "F8F9FA")
                p_new._element.get_or_add_pPr().append(shd)
                v161.set_run_font(p_new.add_run(src_p.text), name="Consolas", size_pt=9.5, color=RGBColor(0x1E, 0x29, 0x3B))
            elif is_caption:
                pf = p_new.paragraph_format
                pf.first_line_indent = Cm(0)
                pf.space_before = Pt(2)
                pf.space_after = Pt(6)
                pf.line_spacing = 1.15
                pf.alignment = WD_ALIGN_PARAGRAPH.CENTER if (txt.startswith("Мал.") or txt.startswith("Рисунок")) else WD_ALIGN_PARAGRAPH.LEFT
                v161.set_run_font(p_new.add_run(txt), size_pt=12, bold=txt.startswith("Таблиця"))
            else:
                v161.format_body_para(p_new, indent_cm=1.25, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
                if src_p.runs:
                    for r in src_p.runs:
                        if not r.text:
                            continue
                        r_new = p_new.add_run(r.text)
                        v161.set_run_font(r_new, size_pt=14, bold=bool(r.bold), italic=bool(r.italic))
                else:
                    v161.set_run_font(p_new.add_run(txt), size_pt=14)


def build():
    v161.OUT_DOCX = OUT_DOCX
    v161.append_appendix_a = append_appendix_a_with_headings
    v161.build()


if __name__ == "__main__":
    build()
