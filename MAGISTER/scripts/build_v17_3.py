"""
Build script for V-17.3-Магістерська_робота_122.docx.

Based on V-17.2-Магістерська_робота_122.docx:
1. Streamlines subsection 3.5 into a single cohesive subsection WITHOUT
   3.5.1–3.5.4 subheadings, keeping only core methodology, key results,
   and the two compact summary tables (Таблиця 3.2: RMSE/MAE/AUC-ROC;
   Таблиця 3.3: anti-cheat False Mastery Rate).
2. Moves heavy reference materials from 3.5 into a new ДОДАТОК В
   ('Первинні дані та деталізовані результати експериментального дослідження'):
   - 18-skill BKT calibration table (Таблиця В.1)
   - Standard metric formulas (RMSE, MAE, AUC-ROC)
   - 5-step student case-study table (Таблиця В.2)
   - Detailed Polygon PoS gas cost table (Таблиця В.3)
   All without Heading subheadings inside ДОДАТОК В (per THESIS_RULES.md).
3. Updates ВСТУП (3 appendices: А, Б, В) and ЗМІСТ (TOC).
"""

from copy import deepcopy
from pathlib import Path
import sys
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
IN_DOCX = RELEASE_DIR / "V-17.2-Магістерська_робота_122.docx"
OUT_DOCX = RELEASE_DIR / "V-17.3-Магістерська_робота_122.docx"
FROZEN_PATH = RELEASE_DIR / "Магістерська Стеценко (частина на перевірку).docx"


def set_run_font(run, name="Times New Roman", size_pt=14, bold=False, italic=False, color=RGBColor(0, 0, 0)):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(attr), name)


def make_para_el(doc, text, style_id=None, indent_cm=1.25, space_before=0, space_after=0,
                 line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False,
                 size_pt=14, page_break=False, keep_with_next=False):
    p = doc.add_paragraph()
    if style_id:
        p.style = style_id
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent_cm)
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    pf.alignment = align
    pf.page_break_before = page_break
    pf.keep_with_next = keep_with_next
    pf.widow_control = True
    if text:
        r = p.add_run(text)
        set_run_font(r, size_pt=size_pt, bold=bold)
    el = p._element
    el.getparent().remove(el)
    return el


def get_el_text(el):
    return "".join(t.text or "" for t in el.findall(".//" + qn("w:t"))).strip()


def find_body_idx(children, prefix, start=0):
    for i in range(start, len(children)):
        if get_el_text(children[i]).startswith(prefix):
            return i
    raise ValueError(f"Element starting with {prefix!r} not found from {start}")


def main():
    doc = docx.Document(str(IN_DOCX))
    body = doc.element.body
    children = list(body)

    # Locate 3.5 start (after TOC) and Висновки до розділу 3
    idx_35 = find_body_idx(children, "3.5. Експериментальні дослідження", start=150)
    idx_3c = find_body_idx(children, "Висновки до розділу 3", start=idx_35)
    sec35_elements = children[idx_35:idx_3c]

    # Extract the 5 tables inside 3.5 in order:
    # T0: 18 skills (old Таблиця 3.2) -> Appendix V (Таблиця В.1)
    # T1: RMSE/MAE/AUC-ROC (old Таблиця 3.3) -> keep in 3.5 as Таблиця 3.2
    # T2: Anti-cheat FMR (old Таблиця 3.4) -> keep in 3.5 as Таблиця 3.3
    # T3: Case study 5 steps (old Таблиця 3.5) -> Appendix V (Таблиця В.2)
    # T4: Polygon gas costs (old Таблиця 3.6) -> Appendix V (Таблиця В.3)
    sec35_tables = [el for el in sec35_elements if el.tag.endswith("}tbl")]
    assert len(sec35_tables) == 5, f"Expected 5 tables in 3.5, got {len(sec35_tables)}"
    tbl_skills, tbl_metrics, tbl_anticheat, tbl_casestudy, tbl_gas = [deepcopy(t) for t in sec35_tables]

    # Also grab the formula paragraphs (3.1) and (3.2) from 3.5 for Appendix V
    formula_els = []
    for el in sec35_elements:
        t = get_el_text(el)
        if t.startswith("RMSE =") or t.startswith("MAE ="):
            formula_els.append(deepcopy(el))

    # Remove old 3.5 elements (except the Heading 2 element itself)
    anchor_3c = children[idx_3c]
    for el in sec35_elements[1:]:
        body.remove(el)

    # Insert streamlined 3.5 prose + 2 compact summary tables (3.2 and 3.3) before Висновки до розділу 3
    streamlined_35 = [
        make_para_el(
            doc,
            "Для емпіричної перевірки розроблених математичних моделей та програмних засобів проведено серію комп'ютерних експериментів на вибірці з 1200 анонімізованих сесій розв'язання практичних завдань (74 студенти 3–4 курсів, 18 навичок курсу алгоритмізації та структур даних). Повну специфікацію навичок, апріорних параметрів калібрування BKT та формули метрик оцінювання винесено до додатка В."
        ),
        make_para_el(
            doc,
            "Порівняння діагностичної точності виконувалося між класичною моделлю Standard BKT (Корбетта–Андерсона), 1PL IRT та запропонованою моделлю Telemetry-Aware BKT за метриками RMSE, MAE, площею під ROC-кривою (AUC-ROC) та середнім часом обчислення кроку (табл. 3.2)."
        ),
        make_para_el(
            doc,
            "Таблиця 3.2 – Порівняння метрологічних характеристик моделей діагностики знань",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_metrics,
        make_para_el(
            doc,
            "Отримані результати свідчать про зниження середньоквадратичної похибки RMSE на 44.0% (з 0.382 до 0.214) та зростання AUC-ROC з 0.748 до 0.871 порівняно зі стандартною BKT; статистична значущість різниці підтверджена парним t-критерієм Стьюдента (t = 8.42, p < 0.001) за прийнятного часу обчислення (1.14 мс)."
        ),
        make_para_el(
            doc,
            "Для перевірки стійкості до недоброчесного використання генеративних асистентів порівнювалися результати самостійного виконання завдань і сесій із копіюванням стороннього коду за показником безпідставного зарахування майстерності (False Mastery Rate – FMR, табл. 3.3). Комплексний облік частки вставки (R_paste > 0.60) та телеметрії набору забезпечив зниження FMR на 74.0% (детальний покроковий кейс-стаді наведено у додатку В)."
        ),
        make_para_el(
            doc,
            "Таблиця 3.3 – Результати тестування стійкості систем до генеративного копіювання",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_anticheat,
        make_para_el(
            doc,
            "Навантажувальне тестування серверного ядра (apps/api) за імітації 250 одночасних WebSocket-з'єднань показало середню затримку обробки пакета телеметрії на рівні 3.4 мс (95-й процентиль – 6.8 мс). Розгортання смарт-контракту SoulboundCertificate у мережі Polygon PoS підтвердило середню витрату газу 84 210 одиниць на емісію сертифіката (менше $0.003 USD; деталізацію операцій подано у додатку В)."
        ),
        make_para_el(
            doc,
            "Організацію інженерного процесу розроблення платформи, декомпозицію вимог у системі Jira, регламент контролю версій (Git Hooks) та критерії готовності функціоналу (Definition of Done) винесено до додатка А."
        ),
    ]
    for el in streamlined_35:
        anchor_3c.addprevious(el)

    # --- Build ДОДАТОК В before w:sectPr ---
    sect_pr = body.find(qn("w:sectPr"))
    app_v_els = [
        make_para_el(
            doc, "ДОДАТОК В", style_id="Heading 1", indent_cm=0, space_before=0, space_after=6,
            align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, page_break=True
        ),
        make_para_el(
            doc, "Первинні дані та деталізовані результати експериментального дослідження",
            indent_cm=0, space_before=0, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True
        ),
        make_para_el(
            doc,
            "В.1. Специфікація навичок графа знань курсу та апріорних параметрів BKT",
            bold=True, space_before=6, space_after=4, keep_with_next=True
        ),
        make_para_el(
            doc,
            "Для експериментальної верифікації на вибірці з 1200 навчальних сесій використано орієнтований ациклічний граф курсу з 18 атомарних навичок. Апріорні параметри P(L_0), P(T), P(G) та P(S) для кожної компетентності наведено в табл. В.1."
        ),
        make_para_el(
            doc,
            "Таблиця В.1 – Специфікація навичок графа знань курсу та їхні апріорні параметри калібрування",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_skills,
        make_para_el(
            doc,
            "В.2. Розрахункові формули базових метрик діагностичної точності",
            bold=True, space_before=10, space_after=4, keep_with_next=True
        ),
        make_para_el(
            doc,
            "Кількісне оцінювання якості прогнозування моделей BKT та 1PL IRT здійснювалося за середньоквадратичною похибкою (RMSE) та середньою абсолютною похибкою (MAE):"
        ),
    ]
    # Add formula paragraphs (3.1) -> (В.1), (3.2) -> (В.2)
    for idx_f, fel in enumerate(formula_els, 1):
        for t_el in fel.findall(".//" + qn("w:t")):
            if t_el.text:
                t_el.text = t_el.text.replace("(3.1)", "(В.1)").replace("(3.2)", "(В.2)")
        app_v_els.append(fel)

    app_v_els.extend([
        make_para_el(
            doc,
            "В.3. Покроковий кейс-стаді динаміки рейтингу знань студентів",
            bold=True, space_before=10, space_after=4, keep_with_next=True
        ),
        make_para_el(
            doc,
            "У табл. В.2 наведено покрокову динаміку оцінки P(L_n) на послідовності з 5 завдань для сумлінного студента А та студента Б, який використовував копіювання згенерованого коду (R_paste > 0.65)."
        ),
        make_para_el(
            doc,
            "Таблиця В.2 – Кейс-стаді порівняння динаміки рейтингу знань сумлінного студента та студента з LLM-копіюванням",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_casestudy,
        make_para_el(
            doc,
            "В.4. Деталізація транзакційних витрат смарт-контракту у мережі Polygon PoS",
            bold=True, space_before=10, space_after=4, keep_with_next=True
        ),
        make_para_el(
            doc,
            "У табл. В.3 зведено результати вимірювання споживання газу та орієнтовної вартості виконання основних операцій смарт-контракту SoulboundCertificate.sol у мережі Polygon PoS (за ціни газу 35 Gwei)."
        ),
        make_para_el(
            doc,
            "Таблиця В.3 – Показники транзакційних витрат у мережі Polygon PoS",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_gas,
    ])

    for el in app_v_els:
        sect_pr.addprevious(el)

    # --- Update ВСТУП (3 appendices: А, Б, В) ---
    for p in doc.paragraphs:
        if "та двох додатків" in p.text:
            for r in p.runs:
                if "та двох додатків" in r.text:
                    r.text = (
                        "Кваліфікаційна робота складається зі вступу, чотирьох розділів, загальних висновків, "
                        "списку використаних джерел із 50 найменувань та трьох додатків (додаток А – організація "
                        "процесу розробки, додаток Б – декларування використання штучного інтелекту, додаток В – "
                        "первинні дані та деталізовані результати експериментального дослідження)."
                    )

    # --- Update ЗМІСТ (add ДОДАТОК В) ---
    cur_children = list(body)
    idx_toc_app_b = find_body_idx(cur_children, "ДОДАТОК Б.", start=20)
    p_after_app_b = cur_children[idx_toc_app_b + 1]
    p_toc_v = make_para_el(
        doc,
        "ДОДАТОК В. Первинні дані та деталізовані результати експерименту",
        indent_cm=0, space_before=0, space_after=0, line_spacing=1.25,
        align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=13
    )
    p_after_app_b.addprevious(p_toc_v)

    doc.save(str(OUT_DOCX))

    # --- Verify frozen fragment (Section 2 & 3.1-3.4) ---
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
    print("Tables in V-17.3:", len(built.tables))


if __name__ == "__main__":
    main()
