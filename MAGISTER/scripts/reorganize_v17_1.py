"""
Reorganize V-17.1-Магістерська_робота_122.docx per new structure:
1. Current РОЗДІЛ 5 -> Subsection 3.5 inside РОЗДІЛ 3 (before Висновки до розділу 3),
   with 5.1..5.4 as 3.5.1..3.5.4 (Heading 3, black) and tables 3.2..3.6.
2. Add explicit mention of Додаток А at the end of РОЗДІЛ 3 (after 3.5) and
   rewrite Висновки до розділу 3 as connected prose paragraphs (matching Section 2).
3. Current ДОДАТОК А (V-3.2 technical docs) -> РОЗДІЛ 4 (4.1..4.4 + Висновки до
   розділу 4 in connected prose, matching Section 2).
4. Current РОЗДІЛ 4 (Jira/Git/DoD process) -> ДОДАТОК А (no Heading subheadings
   inside, acting as a reference footnote).
5. Current ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ -> ДОДАТОК Б (no Heading
   subheadings inside) + mention in ВСТУП.
6. Update ЗМІСТ (TOC) to match the 4-chapter + 2-appendix structure on 1 page.
"""

from pathlib import Path
import re
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
DOCX_PATH = RELEASE_DIR / "V-17.1-Магістерська_робота_122.docx"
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


def make_para_el(text, style_id=None, indent_cm=1.25, space_before=0, space_after=0,
                 line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False,
                 size_pt=14, page_break=False, keep_with_next=False, bold_prefix=None):
    doc_tmp = make_para_el._doc
    p = doc_tmp.add_paragraph()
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
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        set_run_font(r0, size_pt=size_pt, bold=True)
    if text:
        r1 = p.add_run(text)
        set_run_font(r1, size_pt=size_pt, bold=bold)
    el = p._element
    el.getparent().remove(el)
    return el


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


def set_xml_runs_black(p_el):
    for r_el in p_el.findall(qn("w:r")):
        rPr = r_el.find(qn("w:rPr"))
        if rPr is None:
            rPr = OxmlElement("w:rPr")
            r_el.insert(0, rPr)
        col = rPr.find(qn("w:color"))
        if col is None:
            col = OxmlElement("w:color")
            rPr.append(col)
        col.set(qn("w:val"), "000000")


def replace_text_in_el(el, replacements):
    for t_el in el.findall(".//" + qn("w:t")):
        if t_el.text:
            for old, new in replacements:
                if old in t_el.text:
                    t_el.text = t_el.text.replace(old, new)


def get_el_text(el):
    return "".join(t.text or "" for t in el.findall(".//" + qn("w:t"))).strip()


def find_body_child_idx(body_children, prefix, start=0):
    for i in range(start, len(body_children)):
        if get_el_text(body_children[i]).startswith(prefix):
            return i
    raise ValueError(f"Element starting with {prefix!r} not found from {start}")


def main():
    doc = docx.Document(str(DOCX_PATH))
    make_para_el._doc = doc
    body = doc.element.body
    children = list(body)

    # Locate top-level blocks in body
    idx_toc = find_body_child_idx(children, "ЗМІСТ", start=0)
    idx_intro = find_body_child_idx(children, "ВСТУП", start=idx_toc + 5)
    idx_sec1 = find_body_child_idx(children, "РОЗДІЛ 1", start=idx_intro)
    idx_sec3_concl = find_body_child_idx(children, "Висновки до розділу 3", start=idx_sec1)
    idx_sec4 = find_body_child_idx(children, "РОЗДІЛ 4", start=idx_sec3_concl)
    idx_sec5 = find_body_child_idx(children, "РОЗДІЛ 5", start=idx_sec4)
    idx_concl = find_body_child_idx(children, "ЗАГАЛЬНІ ВИСНОВКИ", start=idx_sec5)
    idx_ai = find_body_child_idx(children, "ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ", start=idx_concl)
    idx_bib = find_body_child_idx(children, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=idx_ai)
    idx_app_a = find_body_child_idx(children, "ДОДАТОК А", start=idx_bib)
    idx_sect_pr = len(children) - 1  # w:sectPr

    # Slice movable blocks and detach them from body
    sec3_concl_old = children[idx_sec3_concl:idx_sec4]
    sec4_block = children[idx_sec4:idx_sec5]       # Old Section 4 -> Appendix A
    sec5_block = children[idx_sec5:idx_concl]      # Old Section 5 -> 3.5
    ai_block = children[idx_ai:idx_bib]            # AI Decl -> Appendix B
    app_a_block = children[idx_app_a:idx_sect_pr]  # Old Appendix A (V-3.2) -> Section 4

    for el in sec3_concl_old + sec4_block + sec5_block + ai_block + app_a_block:
        body.remove(el)

    # --- A. Prepare 3.5 (from old Section 5) ---
    sec5_new = []
    for k, el in enumerate(sec5_block):
        t = get_el_text(el)
        if k == 0 and t.startswith("РОЗДІЛ 5"):
            sec5_new.append(make_para_el(
                "3.5. Експериментальні дослідження та оцінка ефективності розробленої системи",
                style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
                align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True
            ))
            continue
        if re.match(r"^5\.[1-4]\.", t):
            set_xml_pstyle(el, "Heading3")
            set_xml_runs_black(el)
            replace_text_in_el(el, [("5.1.", "3.5.1."), ("5.2.", "3.5.2."), ("5.3.", "3.5.3."), ("5.4.", "3.5.4.")])
        else:
            replace_text_in_el(el, [
                ("Таблиця 5.1", "Таблиця 3.2"), ("табл. 5.1", "табл. 3.2"),
                ("Таблиця 5.2", "Таблиця 3.3"), ("табл. 5.2", "табл. 3.3"),
                ("Таблиця 5.3", "Таблиця 3.4"), ("табл. 5.3", "табл. 3.4"),
                ("Таблиця 5.4", "Таблиця 3.5"), ("табл. 5.4", "табл. 3.5"),
                ("Таблиця 5.5", "Таблиця 3.6"), ("табл. 5.5", "табл. 3.6"),
                ("(5.1)", "(3.1)"), ("(5.2)", "(3.2)"), ("(5.3)", "(3.3)"), ("(5.4)", "(3.4)"),
            ])
        sec5_new.append(el)

    # Add explicit reference to Appendix A at the end of 3.5 (Section 3 extension)
    sec5_new.append(make_para_el(
        "Організацію інженерного процесу розроблення платформи, декомпозицію вимог у системі Jira, регламент контролю версій (Git Hooks) та критерії готовності функціоналу (Definition of Done) винесено до додатка А."
    ))

    # --- B. Prepare connected-prose Висновки до розділу 3 ---
    sec3_concl_new = [
        make_para_el("Висновки до розділу 3", style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
                     align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True),
        make_para_el(
            "У розділі 3 спроєктовано та реалізовано інтелектуальну освітню платформу Smart-BKT-Chain на базі монорепозиторію Turborepo зі спільними пакетами контрактів типізації (@sbc/types), інтерфейсного каркаса (@sbc/ui) та маршрутизації (@sbc/routes). Архітектурне розділення серверного ядра на NestJS (apps/api) та чотирьох клієнтських вебпорталів (apps/study, apps/student, apps/teacher, apps/admin) забезпечило модульність і незалежне масштабування підсистем."
        ),
        make_para_el(
            "Реалізовано двосторонній WebSocket-шлюз поведінкової телеметрії та інтегровано редактор коду Monaco Editor для фіксації динаміки виконання завдань у реальному часі. Для децентралізованої верифікації компетентностей розроблено та розгорнуто смарт-контракт SoulboundCertificate стандарту EIP-5192 у мережі Polygon PoS, що гарантує незмінність та непередаваність виданих сертифікатів."
        ),
        make_para_el(
            "Проведені експериментальні дослідження на вибірці з 1200 навчальних сесій підтвердили ефективність запропонованого підходу: середньоквадратична похибка прогнозування знань (RMSE) знизилася з 0.382 до 0.214, площа під ROC-кривою (AUC-ROC) зросла з 0.748 до 0.871, а частка безпідставного зарахування навичок при копіюванні коду суттєво зменшилася. Виміряна вартість емісії сертифіката в блокчейні (84 210 одиниць газу) підтвердила економічну доцільність рішення."
        ),
        make_para_el(
            "Супровідні регламенти організації процесу розробки, включно з декомпозицією епіків у системі Jira, семантичним маркуванням коммітів через Git Hooks та критеріями готовності коду (Definition of Done), деталізовано у додатку А."
        ),
    ]

    # --- C. Prepare РОЗДІЛ 4 (from old Appendix A / V-3.2) + Висновки до розділу 4 ---
    sec4_new = []
    for k, el in enumerate(app_a_block):
        t = get_el_text(el)
        if k == 0 and t.startswith("ДОДАТОК А"):
            sec4_new.append(make_para_el(
                "РОЗДІЛ 4\nПРОГРАМНА РЕАЛІЗАЦІЯ ТА ТЕХНІЧНИЙ ОПИС",
                style_id="Heading 1", indent_cm=0, space_before=0, space_after=12,
                align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, page_break=True
            ))
            continue
        if k == 1 and t.startswith("Програмна реалізація та технічний опис"):
            continue

        # Renumber headings 1..4 -> 4.1..4.4 and X.Y -> 4.X.Y
        m_h2 = re.match(r"^([1-4])\.\s+(.+)$", t)
        m_h3 = re.match(r"^([2-4])\.(\d+)\.\s+(.+)$", t)
        if m_h2:
            sec_num, title = m_h2.group(1), m_h2.group(2)
            replace_text_in_el(el, [(f"{sec_num}. {title}", f"4.{sec_num}. {title}")])
            set_xml_pstyle(el, "Heading2")
            set_xml_runs_black(el)
        elif m_h3:
            s_num, sub_num, title = m_h3.group(1), m_h3.group(2), m_h3.group(3)
            replace_text_in_el(el, [(f"{s_num}.{sub_num}. {title}", f"4.{s_num}.{sub_num}. {title}")])
            set_xml_pstyle(el, "Heading3")
            set_xml_runs_black(el)
        else:
            # Update figure/listing/table numbering to Section 4
            replace_text_in_el(el, [
                ("Мал. 3.", "Рисунок 4."), ("(мал. 3.", "(рис. 4."),
                ("Таблиця 1.1", "Таблиця 4.1"), ("Таблиця 2.1", "Таблиця 4.2"),
                ("Таблиця 3.1", "Таблиця 4.3"), ("Таблиця 3.2", "Таблиця 4.4"),
                ("Таблиця 4.1", "Таблиця 4.5"), ("Таблиця 4.2", "Таблиця 4.6"),
                ("Таблиця 4.3", "Таблиця 4.7"),
                ("табл. 1.1", "табл. 4.1"), ("табл. 2.1", "табл. 4.2"),
                ("табл. 3.1", "табл. 4.3"), ("табл. 3.2", "табл. 4.4"),
                ("табл. 4.1", "табл. 4.5"), ("табл. 4.2", "табл. 4.6"),
                ("табл. 4.3", "табл. 4.7"),
                ("Лістинг 2.", "Лістинг 4.2."), ("Лістинг 4.", "Лістинг 4.4."),
            ])
        sec4_new.append(el)

    # Add connected-prose Висновки до розділу 4
    sec4_new.extend([
        make_para_el("Висновки до розділу 4", style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
                     align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True),
        make_para_el(
            "У розділі 4 наведено повний технічний опис програмної реалізації платформи Smart-BKT-Chain, що охоплює структуру монорепозиторію, взаємодію серверних модулів та інтерфейси чотирьох вебпорталів. Уніфікований каркас AppShellLayout та спільна бібліотека компонентів забезпечили однорідність користувацького досвіду для учнів, викладачів і методистів."
        ),
        make_para_el(
            "Деталізовано роботу ключових серверних компонентів: обчислювального рушія BktEngine, контролера BktController, WebSocket-шлюзу TelemetryGateway, планувальника освітніх траєкторій TaskSequencer та сервісу каскадного семантичного оцінювання з інтеграцією Google Gemini API. Описана сукупність REST API ендпоінтів і подій реального часу забезпечує узгоджений обмін даними між клієнтськими та серверними модулями."
        ),
        make_para_el(
            "Продемонстровано практичну реалізацію інтерфейсів навчального порталу первинної дидактики, тренажера студента з Сократівськими підказками, аналітичного кабінету викладача з чергою верифікації ReviewQueueInspector та адміністративного центру керування курсами. Застосовані засоби візуалізації графа знань дають змогу прозоро відстежувати динаміку опанування кожної компетентності."
        ),
        make_para_el(
            "Для надійності експлуатації впроваджено систему структурованого журналювання EventLogger із щоденною ротацією файлів у форматі NDJSON та формалізовано систему математичних інваріантів ядра BKT. Автоматизоване модульне тестування підтвердило стабільність обчислень і коректність роботи алгоритмів адаптивного оцінювання на граничних режимах."
        ),
    ])

    # --- D. Prepare ДОДАТОК А (from old Section 4, NO Heading subheadings inside!) ---
    app_a_new = [
        make_para_el("ДОДАТОК А", style_id="Heading 1", indent_cm=0, space_before=0, space_after=6,
                     align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, page_break=True),
        make_para_el("Організація процесу розробки та управління вимогами",
                     indent_cm=0, space_before=0, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True),
    ]
    for k, el in enumerate(sec4_block):
        t = get_el_text(el)
        if k == 0 and t.startswith("РОЗДІЛ 4"):
            continue
        # Demote any Heading 2/3 inside Appendix A to normal bold text (rule: appendices have no Heading subheadings)
        pPr = el.find(qn("w:pPr"))
        pStyle = pPr.find(qn("w:pStyle")) if pPr is not None else None
        if pStyle is not None and pStyle.get(qn("w:val"), "").startswith("Heading"):
            pStyle.set(qn("w:val"), "normal")
            set_xml_runs_black(el)
        replace_text_in_el(el, [
            ("4.1.", "А.1."), ("4.2.", "А.2."), ("4.3.", "А.3."), ("4.4.", "А.4."),
            ("Таблиця 4.1", "Таблиця А.1"), ("табл. 4.1", "табл. А.1"),
            ("Таблиця 4.2", "Таблиця А.2"), ("табл. 4.2", "табл. А.2"),
            ("Таблиця 4.3", "Таблиця А.3"), ("табл. 4.3", "табл. А.3"),
            ("Лістинг 4.1", "Лістинг А.1"),
            ("(4.1)", "(А.1)"), ("(4.2)", "(А.2)"),
        ])
        app_a_new.append(el)

    # --- E. Prepare ДОДАТОК Б (from AI Declaration, NO Heading subheadings inside!) ---
    app_b_new = [
        make_para_el("ДОДАТОК Б", style_id="Heading 1", indent_cm=0, space_before=0, space_after=6,
                     align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, page_break=True),
        make_para_el("Декларування використання штучного інтелекту",
                     indent_cm=0, space_before=0, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True),
    ]
    for k, el in enumerate(ai_block):
        t = get_el_text(el)
        if k == 0 and t.startswith("ДЕКЛАРУВАННЯ"):
            continue
        app_b_new.append(el)

    # --- F. Re-insert blocks into body in the new order ---
    # 1. Insert sec5_new + sec3_concl_new + sec4_new right BEFORE ЗАГАЛЬНІ ВИСНОВКИ
    # Refresh children list to locate ЗАГАЛЬНІ ВИСНОВКИ and w:sectPr
    cur_children = list(body)
    idx_concl_cur = find_body_child_idx(cur_children, "ЗАГАЛЬНІ ВИСНОВКИ", start=idx_sec1)
    concl_el = cur_children[idx_concl_cur]
    for el in sec5_new + sec3_concl_new + sec4_new:
        concl_el.addprevious(el)

    # 2. Append app_a_new + app_b_new right BEFORE w:sectPr
    sect_pr_el = body.find(qn("w:sectPr"))
    for el in app_a_new + app_b_new:
        sect_pr_el.addprevious(el)

    # --- G. Update ВСТУП (4 chapters, 2 appendices A & B, mention Appendix B) ---
    for p in doc.paragraphs:
        t = p.text
        if "Створено та протестовано робочий програмний комплекс" in t:
            for r in p.runs:
                r.text = r.text.replace("детальний технічний опис наведено у додатку А", "детальний технічний опис наведено у розділі 4, а організацію процесу розробки – у додатку А")
        elif "Кваліфікаційна робота складається зі вступу" in t:
            for r in p.runs:
                if not r.bold:
                    r.text = (
                        "Кваліфікаційна робота складається зі вступу, чотирьох розділів, загальних висновків, "
                        "списку використаних джерел із 50 найменувань та двох додатків (додаток А – організація "
                        "процесу розробки, додаток Б – декларування використання штучного інтелекту)."
                    )

    # --- H. Update ЗАГАЛЬНІ ВИСНОВКИ point 4 ---
    for p in doc.paragraphs:
        if p.text.strip().startswith("4. Реалізовано програмний комплекс Smart-BKT-Chain"):
            for r in p.runs:
                r.text = r.text.replace(
                    "див. додаток А).",
                    "див. розділ 4; регламент організації процесу розробки наведено у додатку А)."
                )

    # --- I. Rebuild ЗМІСТ (TOC) cleanly on 1 page ---
    cur_children = list(body)
    idx_toc_start = find_body_child_idx(cur_children, "ЗМІСТ", start=0)
    idx_intro_cur = find_body_child_idx(cur_children, "ВСТУП", start=idx_toc_start + 5)
    old_toc_items = cur_children[idx_toc_start + 1 : idx_intro_cur]
    intro_el = cur_children[idx_intro_cur]

    toc_lines = [
        "ВСТУП",
        "РОЗДІЛ 1. АНАЛІЗ ПРЕДМЕТНОЇ ОБЛАСТІ ТА НАУКОВО-МЕТОДИЧНИХ ПІДХОДІВ ДО ОЦІНЮВАННЯ ЗНАНЬ",
        "1.1 Персоналізація навчання: концепції, принципи та підходи до формування індивідуальних освітніх траєкторій",
        "1.2 Еволюція та архітектурні обмеження систем електронного навчання",
        "1.3 Моделі відстеження знань (CTT, IRT, класичний BKT, DKT)",
        "1.4 Децентралізовані стандарти непередаваних цифрових активів (Soulbound Tokens) та постановка завдань розробки",
        "РОЗДІЛ 2. МАТЕМАТИЧНЕ МОДЕЛЮВАННЯ ТА ПРОЄКТУВАННЯ АЛГОРИТМІВ ПЕРСОНАЛІЗОВАНОГО НАВЧАННЯ",
        "2.1 Обмеження класичної моделі BKT",
        "2.2 Модифікована модель BKT із динамічними регуляторами ймовірностей P(G_t) та P(S_t)",
        "2.3 Правило затискання",
        "2.4 Алгоритми багатовимірної сенсорної телеметрії написання коду та інтегральний коефіцієнт довіри",
        "2.5 Запобігання циклічності однотипних помилок та забезпечення підтримки (DAG Backtracking)",
        "2.6 Математична та криптографічна модель аудиту навчальних сесій і верифікації сертифікатів",
        "Висновки до розділу 2",
        "РОЗДІЛ 3. АРХІТЕКТУРА ТА ПРОГРАМНА РЕАЛІЗАЦІЯ ІНТЕЛЕКТУАЛЬНОЇ EDTECH-СИСТЕМИ",
        "3.1 Загальна мікросервісна та мікрофронтендна архітектура монорепозиторію",
        "3.2 Гексагональне аналітичне ядро бекенду (apps/api), WebSocket-шлюзи та схема бази даних",
        "3.3 Клієнтські підсистеми платформи",
        "3.4 Смарт-контракт децентралізованої сертифікації SoulboundCertificate у мережі Polygon",
        "3.5 Експериментальні дослідження та оцінка ефективності розробленої системи",
        "Висновки до розділу 3",
        "РОЗДІЛ 4. ПРОГРАМНА РЕАЛІЗАЦІЯ ТА ТЕХНІЧНИЙ ОПИС",
        "4.1 Загальна архітектура монорепозиторію та технологічний стек",
        "4.2 Серверне ядро та ключові програмні модулі",
        "4.3 Клієнтські застосунки платформи та функціональні інтерфейси",
        "4.4 Математичний аудит, журналювання та верифікація цілісності",
        "Висновки до розділу 4",
        "ЗАГАЛЬНІ ВИСНОВКИ",
        "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ",
        "ДОДАТОК А. Організація процесу розробки та управління вимогами",
        "ДОДАТОК Б. Декларування використання штучного інтелекту",
    ]
    for line in toc_lines:
        intro_el.addprevious(make_para_el(
            line, indent_cm=0, space_before=0, space_after=0, line_spacing=1.25,
            align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=13
        ))
    for el in old_toc_items:
        body.remove(el)

    doc.save(str(DOCX_PATH))

    # --- J. Verify frozen fragment (Section 2 & 3.1-3.4) + new structure ---
    frozen = docx.Document(str(FROZEN_PATH))
    built = docx.Document(str(DOCX_PATH))
    f_texts = [p.text for p in frozen.paragraphs if p.text.strip()]
    f_start = next(i for i, t in enumerate(f_texts) if t.startswith("РОЗДІЛ 2"))
    f_slice = [t.replace("\u2014", "\u2013") for t in f_texts[f_start:]]

    b_start = next(i for i, p in enumerate(built.paragraphs) if i > 45 and p.text.strip().startswith("РОЗДІЛ 2"))
    b_end = next(i for i, p in enumerate(built.paragraphs) if i > b_start and p.text.strip().startswith("3.5."))
    b_slice = [p.text for p in built.paragraphs[b_start:b_end] if p.text.strip()]

    assert f_slice == b_slice, f"FROZEN MISMATCH: {len(f_slice)} vs {len(b_slice)}"
    print(f"FROZEN CHECK PASSED: {len(f_slice)}/{len(b_slice)}")
    print("Document outline (Heading paragraphs):")
    for p in built.paragraphs:
        if p.style and p.style.name.startswith("Heading"):
            print(f"  [{p.style.name}] {p.text.strip().splitlines()[0][:80]}")


if __name__ == "__main__":
    main()
