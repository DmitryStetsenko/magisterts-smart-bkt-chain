"""
Build script for V-17.1-Магістерська_робота_122.docx.

Based on V-17.0 (clean, no comments/revisions), adding the published article [50]
from 'Збірник ФКНМФЕ 2026.pdf' (pp. 128–129) to:
- ВСТУП (Апробація результатів роботи та публікації, count -> 50 sources)
- ЗАГАЛЬНІ ВИСНОВКИ (reference [49, 50] on BKT + telemetry adaptation)
- СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ (item 50, formatted per ДСТУ 8302:2015,
  with line_spacing=1.35 and keep_together=True to prevent orphan lines).
"""

from pathlib import Path
import sys
import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v17_0 as v170
import build_v16_6 as v166
import build_v16_1 as v161

RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-17.1-Магістерська_робота_122.docx"
TMP_V171 = RELEASE_DIR / "_tmp_v17_1.docx"


def build():
    # Build V-16.6 base into TMP_V171 first
    v166.OUT_DOCX = TMP_V171
    v166.build()

    doc = docx.Document(str(TMP_V171))

    # 1. Update ВСТУП references to [49, 50], approbation text, and 50 sources
    idx_intro = v161.find_para_index(doc, "ВСТУП", start=50)
    idx_sec1 = v161.find_para_index(doc, "РОЗДІЛ 1", start=idx_intro)
    for p in doc.paragraphs[idx_intro + 1 : idx_sec1]:
        t = p.text
        if "актуальним прикладним завданням [49]." in t:
            for r in p.runs:
                r.text = r.text.replace("[49].", "[49, 50].")
        elif "типових концептуальних оман [49]." in t:
            for r in p.runs:
                r.text = r.text.replace("[49].", "[49, 50].")
        elif "Апробація результатів роботи та публікації." in t:
            # Replace body run text (keep bold prefix intact)
            for r in p.runs:
                if not r.bold:
                    r.text = (
                        "Основні положення та результати дослідження представлено на X Всеукраїнській "
                        "науково-практичній Інтернет-конференції молодих учених та студентів «Новітні "
                        "інформаційно-комунікаційні технології в освіті» (IICTE-2026, м. Полтава, "
                        "26–27 листопада 2026 р.), а також у науковому збірнику факультету комп'ютерних "
                        "наук, математики, фізики та економіки ПНПУ імені В. Г. Короленка. За темою роботи "
                        "опубліковано наукову статтю [50] та тези доповіді [49], результати також "
                        "обговорено на семінарах кафедри математичного аналізу та інформатики (2026 р.)."
                    )
        elif "із 49 найменувань" in t:
            for r in p.runs:
                r.text = r.text.replace("49 найменувань", "50 найменувань")

    # 2. Update ЗАГАЛЬНІ ВИСНОВКИ to cite [49, 50] accurately
    idx_concl = v161.find_para_index(doc, "ЗАГАЛЬНІ ВИСНОВКИ", start=400)
    idx_ai = v161.find_para_index(doc, "ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ", start=idx_concl)
    for p in doc.paragraphs[idx_concl + 1 : idx_ai]:
        t = p.text
        if t.startswith("2. Удосконалено модель Bayesian Knowledge Tracing"):
            for r in p.runs:
                r.text = r.text.replace("[49].", "[49, 50].")
        elif t.startswith("Теоретичні положення та модель динамічної персоналізації"):
            for r in p.runs:
                r.text = (
                    "Теоретичні положення та модель динамічної персоналізації освітніх траєкторій "
                    "висвітлено у науковій статті [50] й апробовано на конференції IICTE-2026 "
                    "(м. Полтава, 2026 р.) [49]."
                )

    # 3. Insert item 50 into СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ before ДОДАТОК А
    idx_bib = v161.find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=400)
    idx_app_a = v161.find_para_index(doc, "ДОДАТОК А", start=idx_bib)
    anchor_app_a = doc.paragraphs[idx_app_a]

    p_50 = anchor_app_a.insert_paragraph_before()
    v161.format_body_para(p_50, indent_cm=1.25, line_spacing=1.35, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    v161.set_run_font(
        p_50.add_run(
            "50. Стеценко Д. В. Використання Bayesian Knowledge Tracing та поведінкової аналітики "
            "для оцінювання алгоритмічної компетентності. Збірник наукових праць викладачів, "
            "аспірантів, магістрантів і студентів факультету комп’ютерних наук, математики, фізики "
            "та економіки / ПНПУ імені В. Г. Короленка ; редкол.: Т. М. Барболіна (голов. ред.) "
            "та ін. Полтава, 2026. С. 128–129."
        ),
        size_pt=14,
    )

    # Normalize spacing on all 50 bibliography entries to prevent orphan lines
    for p in doc.paragraphs[idx_bib + 1 : idx_app_a + 1]:
        if p.text.strip():
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.35
            p.paragraph_format.widow_control = True
            p.paragraph_format.keep_together = True

    doc.save(str(TMP_V171))

    # 4. Strip all comments and revision history into OUT_DOCX
    v170.strip_comments_and_revisions(TMP_V171, OUT_DOCX)
    TMP_V171.unlink(missing_ok=True)
    print(f"Saved clean {OUT_DOCX}")


if __name__ == "__main__":
    build()
