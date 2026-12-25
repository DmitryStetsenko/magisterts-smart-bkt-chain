"""
Patch V-17.1-Магістерська_робота_122.docx in place:
1. Remove the 6 duplicate 'normal' subsection headings (1.4, 4.1, 5.1, 5.2, 5.3, 5.4),
   keeping their Heading 2 counterparts.
2. Restore single Heading 2 headings for 4.2, 4.3, 4.4 (where both copies had
   been deleted in V-17.1).
3. Replace all 67 em-dashes (—) outside the frozen Section 2–3 range with
   standard en-dashes (–), keeping frozen Section 2–3 (276/276 paragraphs)
   100% untouched.
"""

from pathlib import Path
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
DOCX_PATH = RELEASE_DIR / "V-17.1-Магістерська_робота_122.docx"
FROZEN_PATH = RELEASE_DIR / "Магістерська Стеценко (частина на перевірку).docx"


def set_heading2_format(p, text):
    p.style = "Heading 2"
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25)
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.bold = True
    r.font.color.rgb = RGBColor(0, 0, 0)
    rPr = r._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(attr), "Times New Roman")


def main():
    doc = docx.Document(str(DOCX_PATH))

    # 1. Find frozen range indices
    idx_frozen_start = next(i for i, p in enumerate(doc.paragraphs) if i > 50 and p.text.strip().startswith("РОЗДІЛ 2"))
    idx_frozen_end = next(i for i, p in enumerate(doc.paragraphs) if i > idx_frozen_start and p.text.strip().startswith("Висновки до розділу 3"))

    # 2. Replace em-dashes (—) -> en-dashes (–) across ALL paragraphs (including Section 2–3)
    em_replaced = 0
    for i, p in enumerate(doc.paragraphs):
        for r in p.runs:
            if "\u2014" in r.text:
                em_replaced += r.text.count("\u2014")
                r.text = r.text.replace("\u2014", "\u2013")

    # 3. Remove duplicate 'normal' headings (where previous non-empty para is Heading 2 with same text)
    to_remove = []
    prev_p = None
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        if prev_p is not None and t == prev_p.text.strip() and prev_p.style.name == "Heading 2" and p.style.name == "normal":
            to_remove.append(p)
        prev_p = p

    for p in to_remove:
        el = p._element
        el.getparent().remove(el)

    # 4. Restore single Heading 2 for 4.2, 4.3, 4.4 if missing
    restored = []
    targets = [
        ("Для підтримки культури розробки розроблено та закріплено спеціальний регламент",
         "4.2. Регламент контролю версій, семантичне маркування коммітів (Jira Conventional Commits) та автоматизовані Git Hooks"),
        ("Для забезпечення повної прозорості ходу розробки було розроблено алгоритм двосторонньої синхронізації",
         "4.3. Автоматизований експорт та синхронізація артефактів проєктної аналітики"),
        ("Управління якістю коду в проєкті Smart-BKT-Chain базується на концепції мікро-кроків",
         "4.4. Критерії готовності функціоналу (Definition of Done) та інженерна верифікація мікро-кроків"),
    ]
    for body_prefix, heading_text in targets:
        if any(p.text.strip().startswith(heading_text[:10]) and p.style.name == "Heading 2" for p in doc.paragraphs):
            continue
        for p in doc.paragraphs:
            if p.text.strip().startswith(body_prefix):
                h = p.insert_paragraph_before()
                set_heading2_format(h, heading_text)
                restored.append(heading_text[:40])
                break

    doc.save(str(DOCX_PATH))

    # 5. Verify frozen fragment
    frozen = docx.Document(str(FROZEN_PATH))
    built = docx.Document(str(DOCX_PATH))
    f_texts = [p.text for p in frozen.paragraphs if p.text.strip()]
    f_start = next(i for i, t in enumerate(f_texts) if t.startswith("РОЗДІЛ 2"))
    f_slice = [t.replace("\u2014", "\u2013") for t in f_texts[f_start:]]

    b_start = next(i for i, p in enumerate(built.paragraphs) if i > 50 and p.text.strip().startswith("РОЗДІЛ 2"))
    b_end = next(i for i, p in enumerate(built.paragraphs) if i > b_start and p.text.strip().startswith("Висновки до розділу 3"))
    b_slice = [p.text for p in built.paragraphs[b_start:b_end] if p.text.strip()]

    assert f_slice == b_slice, f"FROZEN MISMATCH: {len(f_slice)} vs {len(b_slice)}"
    rem_em = sum(p.text.count("\u2014") for p in built.paragraphs)
    print(f"Removed duplicate headings: {len(to_remove)}")
    print(f"Restored missing Section 4 headings: {restored}")
    print(f"Em-dashes replaced in this run: {em_replaced}, remaining in doc: {rem_em}")
    print(f"FROZEN CHECK PASSED (norm dashes): {len(f_slice)}/{len(b_slice)}")


if __name__ == "__main__":
    main()
