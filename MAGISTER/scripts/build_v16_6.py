"""
Build script for V-16.6-Магістерська_робота_122.docx.

Improvements over V-16.5:
1. Accurate IICTE-2026 approbation placement in ЗАГАЛЬНІ ВИСНОВКИ:
   - Removed the misleading IICTE-2026 reference from point 5 (which reports
     RMSE, AUC-ROC, and Polygon gas costs not included in [49]).
   - Added an accurate closing sentence referencing IICTE-2026 [49] specifically
     for the theoretical model and dynamic personalization approach.
2. Eliminated 1-2 line orphan spillovers onto trailing pages:
   - Tightened ЗАГАЛЬНІ ВИСНОВКИ so all 5 points + approbation fit cleanly
     without spilling 2 lines onto a new page.
   - Normalized spacing (space_before=0, space_after=0) on СПИСОК ВИКОРИСТАНИХ
     ДЖЕРЕЛ items and enabled widow_control so item [49] does not spill
     2 lines onto an almost blank page before ДОДАТОК А.
"""

from pathlib import Path
import sys
import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_v16_5 as v165
import build_v16_4 as v164
import build_v16_3 as v163
import build_v16_2 as v162
import build_v16_1 as v161

RELEASE_DIR = v161.RELEASE_DIR
OUT_DOCX = RELEASE_DIR / "V-16.6-Магістерська_робота_122.docx"


def build():
    v161.OUT_DOCX = OUT_DOCX
    v161.append_appendix_a = v162.append_appendix_a_exact
    v161.build()

    doc = docx.Document(str(OUT_DOCX))

    # 1. Fix TOC order and shorten ДОДАТОК А title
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

    # 2. Tighten ЗАГАЛЬНІ ВИСНОВКИ & fix IICTE-2026 [49] accuracy so no 2-line spillover occurs
    idx_concl = v161.find_para_index(doc, "ЗАГАЛЬНІ ВИСНОВКИ", start=400)
    idx_ai = v161.find_para_index(doc, "ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ", start=idx_concl)
    anchor_ai = doc.paragraphs[idx_ai]
    old_concl = doc.paragraphs[idx_concl + 1 : idx_ai]

    tight_concl = [
        "У кваліфікаційній роботі розв'язано прикладне завдання підвищення об'єктивності оцінювання навичок програмування та персоналізації освітніх траєкторій шляхом створення платформи з елементами штучного інтелекту:",
        "1. Проаналізовано підходи до моделювання знань (CTT, IRT, класичний BKT, DKT) та визначено обмеження оцінювання лише фінального результату за доступності генеративного ШІ.",
        "2. Удосконалено модель Bayesian Knowledge Tracing завдяки динамічному регулюванню параметра вгадування за інтегральним коефіцієнтом довіри (темп набору, вставки, паузи осмислення) та правилу числових границь (нижня межа 0.05) [49].",
        "3. Розроблено алгоритм адаптивного підбору завдань на графі пререквізитів (Skill DAG) із тактичним відступом при серії помилок, Сократівськими підказками та картками типових концептуальних оман [49].",
        "4. Реалізовано програмний комплекс Smart-BKT-Chain (бекенд apps/api, портали apps/study, apps/student, apps/teacher, apps/admin на каркасі AppShellLayout, смарт-контракт SoulboundCertificate у мережі Polygon PoS, логування EventLogger і модульні тести; див. додаток А).",
        "5. Експериментальна перевірка підтвердила зниження похибки прогнозування знань (RMSE з 0.382 до 0.214), зростання AUC-ROC (з 0.748 до 0.871), зменшення випадків безпідставного зарахування при копіюванні коду та низьку вартість фіксації сертифіката.",
        "Теоретичні положення та модель динамічної персоналізації освітніх траєкторій апробовано на конференції IICTE-2026 (м. Полтава, 2026 р.) [49].",
    ]
    for txt in tight_concl:
        p = v161.insert_body_before(anchor_ai, txt)
        p.paragraph_format.widow_control = True
    v161.remove_paragraphs(old_concl)

    # 3. Compact СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ spacing so [49] does not spill 2 lines onto a new page
    idx_bib = v161.find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=400)
    idx_app_a = v161.find_para_index(doc, "ДОДАТОК А", start=idx_bib)
    for p in doc.paragraphs[idx_bib + 1 : idx_app_a]:
        if p.text.strip():
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.4
            p.paragraph_format.widow_control = True
            p.paragraph_format.keep_together = True

    # 4. Apply proportional table widths (no midword wrap) + clean alignment (no JUSTIFY)
    for idx, tbl in enumerate(doc.tables):
        if idx < 12 and idx != 2:
            grid = [int(float(g.get(qn("w:w"), 0))) for g in tbl._element.findall("./" + qn("w:tblGrid") + "/" + qn("w:gridCol"))]
            total = sum(grid) if sum(grid) > 0 else 9638
            new_w = v164.compute_no_midword_widths(tbl, total_width=total)
            v163.apply_table_widths(tbl._element, new_w)
        v165.apply_table_alignment(tbl)

    # 5. Unify ALL code blocks across the thesis
    n = len(doc.paragraphs)
    is_code = [v165.has_mono_font(p) and bool(p.text.strip()) for p in doc.paragraphs]
    for i in range(1, n - 1):
        if not is_code[i] and not doc.paragraphs[i].text.strip():
            prev_c = any(is_code[j] for j in range(max(0, i - 2), i))
            next_c = any(is_code[j] for j in range(i + 1, min(n, i + 3)))
            if prev_c and next_c:
                is_code[i] = True

    for i, p in enumerate(doc.paragraphs):
        if is_code[i]:
            in_seq = (i > 0 and is_code[i - 1]) or (i + 1 < n and is_code[i + 1])
            v165.unify_code_line_xml(p._element, is_multiline_seq=in_seq)

    doc.save(str(OUT_DOCX))
    print(f"Saved {OUT_DOCX}")


if __name__ == "__main__":
    build()
