"""
Build script for V-17.4-Магістерська_робота_122.docx.

Based on V-17.3-Магістерська_робота_122.docx:
1. Removes all 19 two-level subsections (Heading 3: 4.2.1–4.4.3) from РОЗДІЛ 4,
   restructuring РОЗДІЛ 4 into 3 clean 1st-level subsections:
   - 4.1. Архітектура монорепозиторію та взаємодія ключових серверних модулів
     (keeps Таблиця 4.1 + concise prose overview, referencing додаток Г)
   - 4.2. Огляд клієнтських вебзастосунків та функціональних інтерфейсів платформи
     (keeps all 4 portals + trajectory visualization, Таблиця 4.2–4.3, and
      all 14 screenshots Рисунок 4.1–4.14, with bold normal accents instead of Heading 3)
   - 4.3. Надійність, журналювання подій та верифікація програмного комплексу
     (concise summary of EventLogger, invariants, and Jest testing, referencing додаток Г)
   - Висновки до розділу 4 (connected prose matching Section 2, referencing додаток Г)
2. Moves all 16 code listings, REST API table (Таблиця Г.1), mathematical
   invariants table (Таблиця Г.2), behavioral config table (Таблиця Г.3),
   and Jest test suites table (Таблиця Г.4) into ДОДАТОК Г (without Heading
   subheadings inside).
3. Updates ВСТУП (4 appendices: А, Б, В, Г), ЗАГАЛЬНІ ВИСНОВКИ, and ЗМІСТ.
"""

from copy import deepcopy
from pathlib import Path
import re
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
IN_DOCX = RELEASE_DIR / "V-17.3-Магістерська_робота_122.docx"
OUT_DOCX = RELEASE_DIR / "V-17.4-Магістерська_робота_122.docx"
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


def replace_text_in_el(el, replacements):
    for t_el in el.findall(".//" + qn("w:t")):
        if t_el.text:
            for old, new in replacements:
                if old in t_el.text:
                    t_el.text = t_el.text.replace(old, new)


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


def is_code_el(el):
    if el.tag.endswith("}tbl"):
        return False
    xml = el.xml
    txt = get_el_text(el)
    return bool(txt) and (("Consolas" in xml) or ("Courier" in xml) or ("0284C7" in xml) or ("F8FAFC" in xml))


def main():
    doc = docx.Document(str(IN_DOCX))
    body = doc.element.body
    children = list(body)

    idx_4 = find_body_idx(children, "РОЗДІЛ 4", start=200)
    idx_4c = find_body_idx(children, "Висновки до розділу 4", start=idx_4)
    idx_concl = find_body_idx(children, "ЗАГАЛЬНІ ВИСНОВКИ", start=idx_4c)

    sec4_els = children[idx_4 + 1 : idx_4c]
    sec4c_els = children[idx_4c:idx_concl]

    # Collect tables in Section 4:
    # #0: Monorepo table (stay in 4.1 as Таблиця 4.1)
    # #1: REST API table (move to Appendix G as Таблиця Г.1)
    # #2: apps/study curriculum table (stay in 4.2 as Таблиця 4.2)
    # #3: 4 client subsystems summary table (stay in 4.2 as Таблиця 4.3)
    # #4: Math invariants table (move to Appendix G as Таблиця Г.2)
    # #5: Behavioral config table (move to Appendix G as Таблиця Г.3)
    # #6: Unit test suites table (move to Appendix G as Таблиця Г.4)
    sec4_tables = [el for el in sec4_els if el.tag.endswith("}tbl")]
    assert len(sec4_tables) == 7, f"Expected 7 tables in Section 4, got {len(sec4_tables)}"
    tbl_mono, tbl_api, tbl_study, tbl_clients, tbl_inv, tbl_cfg, tbl_tests = [deepcopy(t) for t in sec4_tables]

    # Extract all code blocks (+ their preceding Лістинг caption if any) for Appendix G
    code_pairs = []  # list of (caption_text, code_el)
    for k, el in enumerate(sec4_els):
        if is_code_el(el):
            cap = ""
            # Look back up to 2 elements for a Лістинг caption
            for back in (1, 2):
                if k - back >= 0:
                    bt = get_el_text(sec4_els[k - back])
                    if bt.startswith("Лістинг") or (len(bt) < 120 and back == 1 and not bt.startswith("4.")):
                        if bt.startswith("Лістинг"):
                            cap = bt
                            break
            code_pairs.append((cap, deepcopy(el)))

    # Extract the client portals block (from 4.3.1 Навчальний портал ... up to before 4.4)
    idx_431 = next(i for i, el in enumerate(sec4_els) if get_el_text(el).startswith("4.3.1."))
    idx_44 = next(i for i, el in enumerate(sec4_els) if get_el_text(el).startswith("4.4."))
    client_els = []
    for el in sec4_els[idx_431:idx_44]:
        t = get_el_text(el)
        if el.tag.endswith("}tbl"):
            client_els.append(deepcopy(el))
            continue
        p_copy = deepcopy(el)
        # Demote Heading 3 (4.3.1–4.3.5) to bold normal accent (no 2nd-level headings!)
        m_h3 = re.match(r"^4\.3\.(\d+)\.\s+(.+)$", t)
        if m_h3:
            set_xml_pstyle(p_copy, "normal")
            replace_text_in_el(p_copy, [(f"4.3.{m_h3.group(1)}. ", "")])
        # Renumber Таблиця 4.7 (study) -> Таблиця 4.2, Таблиця 4.4 (clients) -> Таблиця 4.3
        replace_text_in_el(p_copy, [
            ("Таблиця 4.7", "Таблиця 4.2"), ("табл. 4.7", "табл. 4.2"),
            ("Таблиця 4.4", "Таблиця 4.3"), ("табл. 4.4", "табл. 4.3"),
        ])
        client_els.append(p_copy)

    # Detach old Section 4 body & old Section 4 conclusions
    anchor_concl = children[idx_concl]
    for el in sec4_els + sec4c_els:
        body.remove(el)

    # --- Build streamlined Section 4 (ONLY Heading 2: 4.1, 4.2, 4.3 + Висновки до розділу 4) ---
    new_sec4 = [
        # 4.1
        make_para_el(
            doc, "4.1. Архітектура монорепозиторію та взаємодія ключових серверних модулів",
            style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True
        ),
        make_para_el(
            doc,
            "Програмний комплекс Smart-BKT-Chain побудовано як єдиний монорепозиторій під керуванням Turborepo та npm workspaces. Така організація забезпечує спільну типізацію даних між серверним ядром і клієнтськими вебзастосунками через пакет @sbc/types, перевикористання компонентів інтерфейсу через @sbc/ui та централізовану міжпортальну маршрутизацію через @sbc/routes (табл. 4.1)."
        ),
        make_para_el(
            doc,
            "Таблиця 4.1 – Структура компонентів монорепозиторію платформи",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_mono,
        make_para_el(
            doc,
            "Серверне ядро реалізовано на базі NestJS за принципами гексагональної архітектури. Обчислювальний модуль BktEngine виконує байєсівське оновлення оцінки знань із застосуванням правила числових границь та динамічного регулятора вгадування, тоді як BktController координує маршрутизацію запитів і дедуплікацію повторних надсилань."
        ),
        make_para_el(
            doc,
            "Потоковий збір телеметрії кодування (швидкість набору, паузи осмислення, операції вставки та втрата фокусу вікна) забезпечує WebSocket-шлюз TelemetryGateway у просторі імен /telemetry. Індивідуальну послідовність завдань формує рушій TaskSequencer шляхом обходу орієнтованого ациклічного графа навичок (Skill DAG) із механізмом тактичного відступу при серії помилок."
        ),
        make_para_el(
            doc,
            "Для семантичного оцінювання відкритих відповідей та генерації структурованих навчальних матеріалів інтегровано каскадний сервіс на базі Google Gemini API з жорсткими системними обмеженнями, що унеможливлюють видачу готового коду розв'язку. Криптографічний аудит завершених сесій і карбування непередаваних сертифікатів виконує смарт-контракт SoulboundCertificate (ERC-5192). Повні програмні лістинги зазначених модулів та специфікацію маршрутів REST API наведено у додатку Г."
        ),

        # 4.2
        make_para_el(
            doc, "4.2. Огляд клієнтських вебзастосунків та функціональних інтерфейсів платформи",
            style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True
        ),
        make_para_el(
            doc,
            "Клієнтська підсистема платформи об'єднує чотири спеціалізовані вебпортали на базі Next.js (App Router) та Tailwind CSS. Усі застосунки побудовані на уніфікованому каркасі AppShellLayout із фіксованою навігаційною панеллю, ізольованим прокручуванням робочої області та спільним меню профілю UserProfileDrawer."
        ),
    ]
    new_sec4.extend(client_els)

    # 4.3
    new_sec4.extend([
        make_para_el(
            doc, "4.3. Надійність, журналювання подій та верифікація програмного комплексу",
            style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True
        ),
        make_para_el(
            doc,
            "Для забезпечення діагностичності серверних процесів у виробничих умовах впроваджено сервіс структурованого журналювання EventLogger, який записує події у форматі NDJSON із щоденною ротацією файлів, архівуванням та обмеженням дискового простору."
        ),
        make_para_el(
            doc,
            "Стабільність обчислень адаптивного ядра контролюється системою з восьми математичних інваріантів: утриманням ймовірності володіння навичкою P(L_n) у межах [0.05; 0.999], обмеженням скоригованого параметра вгадування P_adj(G) <= 0.90 та нормуванням інтегрального індексу довіри C_trust на відрізку [0; 1]."
        ),
        make_para_el(
            doc,
            "Коректність реалізації ключових модулів підтверджено набором автоматизованих модульних тестів на фреймворку Jest, що охоплюють граничні режими BktEngine, логіку обходу графа у TaskSequencer, дедуплікацію подій у TelemetryGateway та роботу криптографічного аудиту. Детальну таблицю інваріантів, параметри поведінкової корекції, лістинг EventLogger та фрагменти модульних тестів наведено у додатку Г."
        ),

        # Висновки до розділу 4 (connected prose)
        make_para_el(
            doc, "Висновки до розділу 4",
            style_id="Heading 2", indent_cm=1.25, space_before=12, space_after=6,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, keep_with_next=True
        ),
        make_para_el(
            doc,
            "У розділі 4 представлено програмну реалізацію платформи Smart-BKT-Chain, організовану у вигляді модульного монорепозиторію зі спільними пакетами контрактів типізації та інтерфейсних компонентів. Розмежування серверного ядра на NestJS та спеціалізованих вебзастосунків на Next.js забезпечило чіткий розподіл відповідальності між підсистемами."
        ),
        make_para_el(
            doc,
            "Показано практичну взаємодію основних клієнтських порталів: навчального простору первинної дидактики (apps/study) із пісочницею CodePlayground, тренажера студента (apps/student) із Сократівськими підказками, кабінету викладача (apps/teacher) із чергою верифікації ReviewQueueInspector та адміністративного центру керування курсами (apps/admin). Використання єдиного каркаса AppShellLayout гарантує узгоджену навігацію та візуальну цілісність інтерфейсів."
        ),
        make_para_el(
            doc,
            "Реалізовано механізми експлуатаційної надійності та верифікації, включаючи ротацію журналів подій EventLogger, контроль математичних інваріантів ядра BKT та автоматизоване модульне тестування. Повні лістинги програмного коду, специфікацію REST API та результати тестових прогонів винесено до додатка Г."
        ),
    ])

    for el in new_sec4:
        anchor_concl.addprevious(el)

    # --- Build ДОДАТОК Г right before w:sectPr (NO Heading subheadings inside) ---
    sect_pr = body.find(qn("w:sectPr"))
    app_g_els = [
        make_para_el(
            doc, "ДОДАТОК Г", style_id="Heading 1", indent_cm=0, space_before=0, space_after=6,
            align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, page_break=True
        ),
        make_para_el(
            doc, "Програмні лістинги модулів, специфікація API та матеріали тестування",
            indent_cm=0, space_before=0, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True
        ),
        make_para_el(
            doc, "Г.1. Специфікація маршрутів REST API платформи",
            bold=True, space_before=6, space_after=4, keep_with_next=True
        ),
        make_para_el(
            doc, "У табл. Г.1 наведено основні групи маршрутів серверного ядра apps/api, що забезпечують оцінювання знань, керування курсами, аудит сесій та інтеграцію з AI API."
        ),
        make_para_el(
            doc, "Таблиця Г.1 – Основні групи маршрутів REST API платформи",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_api,
        make_para_el(
            doc, "Г.2. Математичні інваріанти ядра BKT та параметри поведінкової корекції",
            bold=True, space_before=10, space_after=4, keep_with_next=True
        ),
        make_para_el(
            doc, "У табл. Г.2 та Г.3 зведено контрольовані математичні інваріанти ядра BktEngine і калібровані параметри регулятора поведінкової телеметрії."
        ),
        make_para_el(
            doc, "Таблиця Г.2 – Перелік математичних інваріантів моделі BKT",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_inv,
        make_para_el(
            doc, "Таблиця Г.3 – Параметри конфігурації поведінкового регулятора",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_cfg,
        make_para_el(
            doc, "Г.3. Специфікація модульних тестів платформи",
            bold=True, space_before=10, space_after=4, keep_with_next=True
        ),
        make_para_el(
            doc, "Зведений перелік автоматизованих тестових наборів Jest для перевірки ядра BKT, планувальника траєкторій, телеметрії та криптографічного аудиту наведено в табл. Г.4."
        ),
        make_para_el(
            doc, "Таблиця Г.4 – Перелік тестових наборів модульного тестування",
            indent_cm=0, space_before=6, space_after=3, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ),
        tbl_tests,
        make_para_el(
            doc, "Г.4. Програмні лістинги серверних модулів, журналювання та модульних тестів",
            bold=True, space_before=10, space_after=6, keep_with_next=True
        ),
    ]

    for idx_l, (old_cap, code_el) in enumerate(code_pairs, 1):
        clean_cap = re.sub(r"^Лістинг\s+[\d.]+\s*[–-]?\s*", "", old_cap).strip()
        cap_txt = f"Лістинг Г.{idx_l}" + (f" – {clean_cap}" if clean_cap else "")
        app_g_els.append(make_para_el(
            doc, cap_txt, indent_cm=0, space_before=6, space_after=2, line_spacing=1.15,
            align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size_pt=12, keep_with_next=True
        ))
        app_g_els.append(code_el)

    for el in app_g_els:
        sect_pr.addprevious(el)

    # --- Update ВСТУП (4 appendices: А, Б, В, Г) & ЗАГАЛЬНІ ВИСНОВКИ ---
    for p in doc.paragraphs:
        if "та трьох додатків" in p.text:
            for r in p.runs:
                if "та трьох додатків" in r.text:
                    r.text = (
                        "Кваліфікаційна робота складається зі вступу, чотирьох розділів, загальних висновків, "
                        "списку використаних джерел із 50 найменувань та чотирьох додатків (додаток А – організація "
                        "процесу розробки, додаток Б – декларування використання штучного інтелекту, додаток В – "
                        "первинні дані та деталізовані результати експериментального дослідження, додаток Г – "
                        "програмні лістинги модулів, специфікація API та матеріали тестування)."
                    )
        elif p.text.strip().startswith("4. Реалізовано програмний комплекс Smart-BKT-Chain"):
            for r in p.runs:
                if "у додатку А)." in r.text:
                    r.text = r.text.replace(
                        "у додатку А).",
                        "у додатку А, а програмні лістинги модулів та матеріали тестування – у додатку Г)."
                    )

    # --- Rebuild ЗМІСТ (TOC) cleanly on 1 page ---
    cur_children = list(body)
    idx_toc = find_body_idx(cur_children, "ЗМІСТ", start=0)
    idx_intro = find_body_idx(cur_children, "ВСТУП", start=idx_toc + 5)
    old_toc = cur_children[idx_toc + 1 : idx_intro]
    intro_el = cur_children[idx_intro]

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
        "4.1 Архітектура монорепозиторію та взаємодія ключових серверних модулів",
        "4.2 Огляд клієнтських вебзастосунків та функціональних інтерфейсів платформи",
        "4.3 Надійність, журналювання подій та верифікація програмного комплексу",
        "Висновки до розділу 4",
        "ЗАГАЛЬНІ ВИСНОВКИ",
        "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ",
        "ДОДАТОК А. Організація процесу розробки та управління вимогами",
        "ДОДАТОК Б. Декларування використання штучного інтелекту",
        "ДОДАТОК В. Первинні дані та деталізовані результати експерименту",
        "ДОДАТОК Г. Програмні лістинги модулів, специфікація API та тестування",
    ]
    for line in toc_lines:
        intro_el.addprevious(make_para_el(
            doc, line, indent_cm=0, space_before=0, space_after=0, line_spacing=1.25,
            align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=13
        ))
    for el in old_toc:
        body.remove(el)

    doc.save(str(OUT_DOCX))

    # --- Verify frozen fragment & clean outline ---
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
    print(f"Tables: {len(built.tables)}, Code listings moved to Appendix G: {len(code_pairs)}")
    print("--- Headings from Section 4 onward ---")
    in_s4 = False
    for p in built.paragraphs:
        if p.text.strip().startswith("РОЗДІЛ 4") and p.style.name == "Heading 1":
            in_s4 = True
        if in_s4 and p.style and p.style.name.startswith("Heading") and p.text.strip():
            print(f"  [{p.style.name}] {p.text.strip().splitlines()[0][:78]}")


if __name__ == "__main__":
    main()
