"""
Build script for V-17.5-Магістерська_робота_122.docx.

Based on V-17.4-Магістерська_робота_122.docx:
1. Adds 'Висновки до розділу 1' (Heading 2, black) right before РОЗДІЛ 2,
   written as 4 connected prose paragraphs (no numbered lists) per
   THESIS_RULES.md Rule 8, summarizing subsections 1.1–1.4.
2. Adds 'Висновки до розділу 1' to ЗМІСТ (TOC) right after 1.4.
"""

from pathlib import Path
import sys
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v17_4 as v174

RELEASE_DIR = v174.RELEASE_DIR
IN_DOCX = RELEASE_DIR / "V-17.4-Магістерська_робота_122.docx"
OUT_DOCX = RELEASE_DIR / "V-17.5-Магістерська_робота_122.docx"
FROZEN_PATH = v174.FROZEN_PATH


def main():
    doc = docx.Document(str(IN_DOCX))
    body = doc.element.body
    children = list(body)

    # 1. Insert 'Висновки до розділу 1' right before РОЗДІЛ 2 (body, after TOC)
    idx_sec2 = v174.find_body_idx(children, "РОЗДІЛ 2", start=60)
    sec2_el = children[idx_sec2]

    concl_1_els = [
        v174.make_para_el(
            doc, "Висновки до розділу 1",
            style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True
        ),
        v174.make_para_el(
            doc,
            "У розділі 1 проаналізовано сучасні підходи до персоналізації комп'ютеризованого навчання у сфері інформатики та програмування. Встановлено, що ефективна інтелектуальна навчальна система має поєднувати два взаємопов'язані компоненти: модель оцінювання поточного стану знань здобувача (Student Modeling) та механізм адаптивного планування навчального маршруту (Instructional Sequencing)."
        ),
        v174.make_para_el(
            doc,
            "Розглянуто обмеження традиційних систем керування навчанням (LMS) і класичного тестування (CTT/MCQ) в умовах доступності генеративних мовних моделей. Показано, що орієнтація виключно на фінальний результат сабміту без урахування динаміки написання коду ускладнює об'єктивну діагностику самостійності виконання практичних завдань."
        ),
        v174.make_para_el(
            doc,
            "Виконано порівняльний аналіз моделей відстеження знань (CTT, IRT, класичний BKT, DKT) і обґрунтовано вибір байєсівського відстеження знань (BKT) як інтерпретованого ймовірнісного методу машинного навчання. Водночас виявлено необхідність його розширення динамічними регуляторами параметрів вгадування та помилки на основі поведінкової телеметрії й правилом стабілізації числових меж."
        ),
        v174.make_para_el(
            doc,
            "Обґрунтовано доцільність гібридної дворівневої архітектури верифікації компетентностей, яка поєднує високопродуктивне off-chain аналітичне ядро з фіксацією непередаваних цифрових сертифікатів стандарту Soulbound Tokens (ERC-5192) у блокчейн-мережі, та сформульовано ключові завдання подальшого математичного й програмного проєктування."
        ),
    ]
    for el in concl_1_els:
        sec2_el.addprevious(el)

    # 2. Add 'Висновки до розділу 1' to ЗМІСТ right before 'РОЗДІЛ 2' in TOC
    cur_children = list(body)
    idx_toc_r2 = v174.find_body_idx(cur_children, "РОЗДІЛ 2.", start=20)
    toc_r2_el = cur_children[idx_toc_r2]
    toc_r2_el.addprevious(v174.make_para_el(
        doc, "Висновки до розділу 1",
        indent_cm=0, space_before=0, space_after=0, line_spacing=1.22,
        align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=13
    ))

    # Slightly tighten TOC line_spacing (1.22) so all lines fit cleanly on 1 page
    cur_children = list(body)
    idx_toc = v174.find_body_idx(cur_children, "ЗМІСТ", start=0)
    idx_intro = v174.find_body_idx(cur_children, "ВСТУП", start=idx_toc + 5)
    for p in doc.paragraphs:
        if p._element in cur_children[idx_toc + 1 : idx_intro]:
            p.paragraph_format.line_spacing = 1.22

    doc.save(str(OUT_DOCX))

    # 3. Verify frozen fragment (Section 2 & 3.1-3.4)
    frozen = docx.Document(str(FROZEN_PATH))
    built = docx.Document(str(OUT_DOCX))
    f_texts = [p.text for p in frozen.paragraphs if p.text.strip()]
    f_start = next(i for i, t in enumerate(f_texts) if t.startswith("РОЗДІЛ 2"))
    f_slice = [t.replace("\u2014", "\u2013") for t in f_texts[f_start:]]

    b_start = next(i for i, p in enumerate(built.paragraphs) if i > 45 and p.text.strip().startswith("РОЗДІЛ 2"))
    b_end = next(i for i, p in enumerate(built.paragraphs) if i > b_start and p.text.strip().startswith("3.5."))
    b_slice = [p.text for p in built.paragraphs[b_start:b_end] if p.text.strip()]

    assert f_slice == b_slice, f"FROZEN MISMATCH: {len(f_slice)} vs {len(b_slice)}"
    print(f"FROZEN CHECK PASSED: {len(f_slice)}/{len(b_slice)}")
    print("Section Conclusions present:", [p.text.strip() for p in built.paragraphs if p.style.name == "Heading 2" and p.text.strip().startswith("Висновки")])


if __name__ == "__main__":
    main()
