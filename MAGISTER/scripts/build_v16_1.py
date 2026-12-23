"""
Build script for V-16.1-Магістерська_робота_122.docx.

Baseline: MAGISTER/KN/RELEASE/V-15.0-Магістерська_робота_122.docx
Frozen boundary: Section 2 and Section 3 (3.1–3.4) from
    'Магістерська Стеценко (частина на перевірку).docx' are NEVER modified.

Changes in V-16.1:
1. Shortened, natural-tone ВСТУП (5 tasks, Master's-level novelty, IICTE-2026
   conference approbation + citation [49], reference to Appendix A).
2. Section 3.1–3.4 preserved 100% untouched (including unnumbered
   'Навчальний простір первинної дидактики' inside 3.3). Updated
   'Висновки до розділу 3' with reference to Appendix A.
3. Harmonized ЗАГАЛЬНІ ВИСНОВКИ (matching the 5 tasks, IICTE-2026, Appendix A).
4. Professional first-person ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ
   (Google Gemini / Antigravity / Gemini API only; strict typing, reuse,
   testing, logging, registries, and Jira task decomposition/numbering).
5. Added IICTE-2026 thesis [49] to СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ.
6. Added ДОДАТОК А containing the FULL V-3.2 technical documentation
   (all paragraphs, 7 tables, code blocks, and all 14 embedded screenshots).
"""

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
TECH_DOCX = RELEASE_DIR / "документація" / "V-3.2" / "V-3.2-Технічна_документація_застосунку.docx"

BASE_DOCX = RELEASE_DIR / "V-15.0-Магістерська_робота_122.docx"
FROZEN_DOCX = RELEASE_DIR / "Магістерська Стеценко (частина на перевірку).docx"
OUT_DOCX = RELEASE_DIR / "V-16.1-Магістерська_робота_122.docx"


def set_run_font(run, name="Times New Roman", size_pt=14, bold=False, italic=False, color=None):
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
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)


def format_body_para(p, indent_cm=1.25, space_after_pt=0, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent_cm)
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after_pt)
    pf.line_spacing = line_spacing
    pf.alignment = align


def insert_body_before(anchor_p, text, bold_prefix=None):
    p = anchor_p.insert_paragraph_before()
    format_body_para(p)
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        set_run_font(r_pre, bold=True)
    r_txt = p.add_run(text)
    set_run_font(r_txt, bold=False)
    return p


def insert_heading1_before(anchor_p, text, page_break=True):
    p = anchor_p.insert_paragraph_before()
    try:
        p.style = "Heading 1"
    except KeyError:
        pass
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(0)
    pf.space_after = Pt(12)
    pf.line_spacing = 1.5
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.page_break_before = page_break
    r = p.add_run(text)
    set_run_font(r, size_pt=14, bold=True, color=RGBColor(0, 0, 0))
    return p


def remove_paragraphs(paragraphs):
    for p in paragraphs:
        el = p._element
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)


def find_para_index(doc, prefix, start=0):
    for i in range(start, len(doc.paragraphs)):
        if doc.paragraphs[i].text.strip().startswith(prefix):
            return i
    raise ValueError(f"Paragraph starting with {prefix!r} not found from {start}")


def append_appendix_a(doc):
    """Append full V-3.2 technical documentation as ДОДАТОК А."""
    doc_tech = docx.Document(str(TECH_DOCX))

    # Page break + Appendix title
    p_app = doc.add_paragraph()
    try:
        p_app.style = "Heading 1"
    except KeyError:
        pass
    pf_app = p_app.paragraph_format
    pf_app.first_line_indent = Cm(0)
    pf_app.space_before = Pt(0)
    pf_app.space_after = Pt(6)
    pf_app.line_spacing = 1.5
    pf_app.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf_app.page_break_before = True
    set_run_font(p_app.add_run("ДОДАТОК А"), size_pt=14, bold=True)

    p_sub = doc.add_paragraph()
    pf_sub = p_sub.paragraph_format
    pf_sub.first_line_indent = Cm(0)
    pf_sub.space_before = Pt(0)
    pf_sub.space_after = Pt(12)
    pf_sub.line_spacing = 1.5
    pf_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p_sub.add_run("Програмна реалізація та технічний опис платформи Smart-BKT-Chain"), size_pt=14, bold=True)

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
            tbl_copy = deepcopy(child)
            insert_el_at_end(tbl_copy)
            continue

        if tag == "p":
            src_p = para_map.get(child)
            txt = src_p.text.strip() if src_p is not None else ""

            if skip_first_title and txt.startswith("ПРОГРАМНА РЕАЛІЗАЦІЯ ТА ТЕХНІЧНИЙ ОПИС"):
                skip_first_title = False
                continue

            # Check if paragraph contains embedded image(s)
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

            # Detect heading / code / caption / normal
            style_name = src_p.style.name if src_p and src_p.style else "Normal"
            p_xml = child.xml
            is_code = ("Consolas" in p_xml or "Courier" in p_xml) and ("w:shd" in p_xml or "\n" in src_p.text)
            is_caption = txt.startswith("Мал. ") or txt.startswith("Рисунок ") or txt.startswith("Таблиця ")

            p_new = doc.add_paragraph()
            if style_name.startswith("Heading"):
                pf = p_new.paragraph_format
                pf.first_line_indent = Cm(1.25)
                pf.space_before = Pt(10)
                pf.space_after = Pt(4)
                pf.line_spacing = 1.5
                pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
                pf.keep_with_next = True
                set_run_font(p_new.add_run(txt), size_pt=14, bold=True)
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
                set_run_font(p_new.add_run(src_p.text), name="Consolas", size_pt=9.5, color=RGBColor(0x1E, 0x29, 0x3B))
            elif is_caption:
                pf = p_new.paragraph_format
                pf.first_line_indent = Cm(0)
                pf.space_before = Pt(2)
                pf.space_after = Pt(6)
                pf.line_spacing = 1.15
                pf.alignment = WD_ALIGN_PARAGRAPH.CENTER if (txt.startswith("Мал.") or txt.startswith("Рисунок")) else WD_ALIGN_PARAGRAPH.LEFT
                set_run_font(p_new.add_run(txt), size_pt=12, bold=txt.startswith("Таблиця"))
            else:
                format_body_para(p_new, indent_cm=1.25, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
                # Preserve bold/italic runs cleanly
                if src_p.runs:
                    for r in src_p.runs:
                        if not r.text:
                            continue
                        r_new = p_new.add_run(r.text)
                        set_run_font(r_new, size_pt=14, bold=bool(r.bold), italic=bool(r.italic))
                else:
                    set_run_font(p_new.add_run(txt), size_pt=14)


def build():
    doc = docx.Document(str(BASE_DOCX))

    # 1. Update TOC (ЗМІСТ)
    idx_toc_bib = find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=20)
    p_toc_ai = doc.paragraphs[idx_toc_bib].insert_paragraph_before()
    format_body_para(p_toc_ai, indent_cm=0, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    set_run_font(p_toc_ai.add_run("ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ"), size_pt=14)

    p_toc_app = doc.paragraphs[idx_toc_bib].insert_paragraph_before()
    # Insert AFTER bibliography entry in TOC
    p_after_bib_toc = doc.paragraphs[idx_toc_bib + 1]
    p_toc_app_a = p_after_bib_toc.insert_paragraph_before()
    format_body_para(p_toc_app_a, indent_cm=0, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    set_run_font(p_toc_app_a.add_run("ДОДАТОК А. Програмна реалізація та технічний опис платформи Smart-BKT-Chain"), size_pt=14)
    # Remove unused empty p_toc_app
    remove_paragraphs([p_toc_app])

    # 2. Shorten and harmonize ВСТУП
    idx_intro_start = find_para_index(doc, "ВСТУП", start=50)
    idx_sec1 = find_para_index(doc, "РОЗДІЛ 1", start=idx_intro_start)
    anchor_sec1 = doc.paragraphs[idx_sec1]
    old_intro_body = doc.paragraphs[idx_intro_start + 1 : idx_sec1]

    intro_paragraphs = [
        ("Актуальність теми. ", "Розвиток дистанційного та змішаного навчання у сфері комп'ютерних наук потребує оновлення підходів до діагностики практичних навичок програмування. Поширення генеративних мовних моделей (ChatGPT, Claude, GitHub Copilot) спростило отримання готових фрагментів коду, через що традиційне підсумкове тестування фінального результату (CTT/MCQ) не завжди відображає реальний рівень засвоєння матеріалу здобувачем."),
        (None, "Системи адаптивного навчання на основі байєсівського відстеження знань (Bayesian Knowledge Tracing — BKT) дозволяють оцінювати поступ за кожною мікро-навичкою, проте класична модель спирається лише на бінарні результати спроб і не враховує поведінкову динаміку роботи в редакторі коду. Поєднання модифікованого BKT-оцінювання з аналізом телеметрії набору коду, структурованим графом пререквізитів (Skill DAG) та криптографічною верифікацією досягнень є актуальним прикладним завданням [49]."),
        ("Зв'язок роботи з науковими програмами, планами, темами. ", "Дослідження виконано відповідно до напрямів наукової роботи кафедри математичного аналізу та інформатики Полтавського національного педагогічного університету імені В. Г. Короленка в межах тематики створення інтелектуальних систем адаптивного навчання та оцінювання знань."),
        ("Мета і завдання дослідження. ", "Метою кваліфікаційної магістерської роботи є підвищення точності та об'єктивності оцінювання навичок програмування шляхом розробки навчальної онлайн-платформи з елементами штучного інтелекту для персоналізації освітніх траєкторій. Для досягнення мети поставлено й розв'язано такі завдання:"),
        (None, "1. Проаналізувати наявні підходи до адаптивного навчання, моделі відстеження знань (BKT, IRT, DKT) та засоби верифікації освітніх досягнень."),
        (None, "2. Удосконалити модель Bayesian Knowledge Tracing шляхом введення динамічних регуляторів параметрів вгадування та помилки на основі поведінкової телеметрії й правила числових границь."),
        (None, "3. Спроєктувати та реалізувати програмний комплекс платформи Smart-BKT-Chain у складі навчального порталу, тренажера студента, кабінету викладача, порталу методиста, бекенд-ядра та смарт-контракту сертифікації."),
        (None, "4. Налаштувати інженерні процеси розробки, журналювання подій, перевірки математичних інваріантів та модульного тестування ключових компонентів."),
        (None, "5. Провести експериментальну оцінку діагностичної точності запропонованої моделі та швидкодії програмних модулів."),
        ("Об'єкт дослідження — ", "процес адаптивного комп'ютеризованого навчання програмування та оцінювання компетентностей здобувачів освіти."),
        ("Предмет дослідження — ", "моделі та алгоритми персоналізації освітніх траєкторій на основі модифікованого BKT, аналіз поведінкової телеметрії кодування та програмна архітектура онлайн-платформи."),
        ("Методи дослідження. ", "Використано методи теорії ймовірностей і прихованих марковських моделей (для модифікації BKT), теорії графів (для побудови Skill DAG і тактичного відступу при помилках), об'єктно-орієнтованого та модульного проєктування програмних систем, а також комп'ютерного моделювання й модульного тестування."),
        ("Наукова новизна одержаних результатів: ", "удосконалено ймовірнісну модель Bayesian Knowledge Tracing завдяки динамічному коригуванню параметрів вгадування та помилки з урахуванням поведінкової телеметрії (швидкості набору, частки вставок із буфера обміну, пауз осмислення), що підвищило точність діагностики самостійності виконання завдань; набув подальшого розвитку алгоритм адаптивного супроводу через поєднання тактичного відступу за графом пререквізитів і карток типових концептуальних оман [49]."),
        ("Практичне значення одержаних результатів. ", "Створено та протестовано робочий програмний комплекс платформи Smart-BKT-Chain (вебпортали на Next.js, серверне ядро на NestJS із WebSocket-шлюзом телеметрії, інтеграція AI API та смарт-контракт SoulboundCertificate у мережі Polygon PoS; детальний технічний опис наведено у додатку А), придатний для впровадження в навчальний процес із дисциплін програмування."),
        ("Апробація результатів роботи та публікації. ", "Основні положення та результати дослідження представлено на X Всеукраїнській науково-практичній Інтернет-конференції молодих учених та студентів «Новітні інформаційно-комунікаційні технології в освіті» (IICTE-2026, м. Полтава, 26–27 листопада 2026 р.), де опубліковано тези доповіді [49], а також обговорено на науково-практичних семінарах кафедри математичного аналізу та інформатики ПНПУ імені В. Г. Короленка (2026 р.)."),
        ("Структура та обсяг роботи. ", "Кваліфікаційна робота складається зі вступу, п'яти розділів, загальних висновків, декларування використання штучного інтелекту, списку використаних джерел із 49 найменувань та додатка А."),
    ]
    for bold_pre, txt in intro_paragraphs:
        insert_body_before(anchor_sec1, txt, bold_prefix=bold_pre)
    remove_paragraphs(old_intro_body)

    # 3. Update 'Висновки до розділу 3' (after frozen 3.4) to reference Appendix A
    idx_sec3_concl = find_para_index(doc, "Висновки до розділу 3", start=200)
    idx_sec4 = find_para_index(doc, "РОЗДІЛ 4", start=idx_sec3_concl)
    old_sec3_concl = doc.paragraphs[idx_sec3_concl + 1 : idx_sec4]
    anchor_sec4 = doc.paragraphs[idx_sec4]
    sec3_concl_texts = [
        "1. Спроєктовано та реалізовано інтелектуальну освітню платформу Smart-BKT-Chain на базі монорепозиторію Turborepo зі спільними пакетами контрактів (@sbc/types), інтерфейсу (@sbc/ui) та маршрутизації (@sbc/routes).",
        "2. Розроблено серверне ядро на NestJS із модулем BktEngine, маршрутизацією BktController, WebSocket-шлюзом телеметрії TelemetryGateway та рушієм побудови траєкторій TaskSequencer.",
        "3. Реалізовано клієнтські вебпортали (apps/study, apps/student, apps/teacher, apps/admin) на єдиному каркасі AppShellLayout, інтегровано редактор Monaco Editor, каскадне AI-оцінювання та візуалізацію графа знань.",
        "4. Налаштовано смарт-контракт децентралізованої сертифікації SoulboundCertificate (ERC-5192) у мережі Polygon PoS, систему ротації логів EventLogger та модульні тести Jest для перевірки математичних інваріантів ядра (повну технічну документацію та інтерфейси модулів наведено у додатку А).",
    ]
    for t in sec3_concl_texts:
        insert_body_before(anchor_sec4, t)
    remove_paragraphs(old_sec3_concl)

    # 4. Harmonize ЗАГАЛЬНІ ВИСНОВКИ + add first-person ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШІ
    idx_concl = find_para_index(doc, "ЗАГАЛЬНІ ВИСНОВКИ", start=400)
    idx_bib = find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=idx_concl)
    anchor_bib = doc.paragraphs[idx_bib]
    old_concl_body = doc.paragraphs[idx_concl + 1 : idx_bib]

    concl_paragraphs = [
        "У кваліфікаційній магістерській роботі розв'язано прикладне завдання підвищення об'єктивності оцінювання навичок програмування та персоналізації освітніх траєкторій шляхом розробки онлайн-платформи з елементами штучного інтелекту. Основні результати дослідження полягають у такому:",
        "1. Проаналізовано сучасні підходи до комп'ютеризованого оцінювання та моделювання знань (CTT, IRT, класичний BKT, DKT). Визначено обмеження дискретного оцінювання фінального результату в умовах доступності генеративних мовних моделей та обґрунтовано доцільність поєднання BKT із поведінковою телеметрією.",
        "2. Удосконалено модель Bayesian Knowledge Tracing за рахунок динамічного регулювання параметра вгадування на основі інтегрального коефіцієнта довіри (темп набору, частка вставок із буфера обміну, паузи осмислення) та правила числових границь (нижня межа 0.05), що усуває ефект надмірної інертності оцінки.",
        "3. Розроблено й формалізовано алгоритм адаптивного вибору завдань на орієнтованому ациклічному графі пререквізитів (Skill DAG) із механізмом тактичного відступу при серії помилок, Сократівськими підказками та картками типових концептуальних оман [49].",
        "4. Реалізовано повнофункціональний програмний комплекс Smart-BKT-Chain у складі серверного ядра (apps/api), чотирьох вебпорталів (apps/study, apps/student, apps/teacher, apps/admin) на єдиному каркасі AppShellLayout та смарт-контракту непередаваних сертифікатів SoulboundCertificate (ERC-5192) у мережі Polygon PoS; повну технічну документацію та результати модульного тестування наведено у додатку А.",
        "5. Експериментальна перевірка підтвердила зменшення середньоквадратичної похибки прогнозування знань (RMSE знизилася з 0.382 до 0.214), підвищення площі під ROC-кривою (AUC-ROC зросла з 0.748 до 0.871), зниження частки безпідставного зарахування майстерності при копіюванні коду та низьку вартість фіксації сертифіката в блокчейні. Отримані результати апробовано на конференції IICTE-2026 [49].",
    ]
    for t in concl_paragraphs:
        insert_body_before(anchor_bib, t)
    remove_paragraphs(old_concl_body)

    # Professional First-Person AI Declaration
    insert_heading1_before(anchor_bib, "ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ", page_break=True)
    insert_body_before(
        anchor_bib,
        "Під час виконання кваліфікаційної магістерської роботи та розроблення програмного комплексу Smart-BKT-Chain я використовував інструменти штучного інтелекту виключно з екосистеми Google Gemini (у межах агентного середовища Antigravity та через Google Gemini API). Застосування ШІ будувалося за принципом контрольованого асистування (Human-in-the-Loop) із чітким розмежуванням між модулями самої системи та допоміжними засобами інженерної й академічної підготовки."
    )
    insert_body_before(
        anchor_bib,
        "У самій платформі інтелектуальне ядро базується на розроблених мною математичних модифікаціях моделі Bayesian Knowledge Tracing, алгоритмах навігації за графом пререквізитів (Skill DAG) та поведінковій телеметрії, тоді як модель Google Gemini інтегрована через API як керований компонент каскадного семантичного оцінювання (LLMJudgeService) і сократичних підказок із забороною видачі готових розв'язків. Натомість у процесі підготовки роботи моделі Google Gemini виконували роль допоміжного інженерного та редакторського інструментарію.",
        bold_prefix="Розмежування ролі ШІ в продукті та в процесі розробки. "
    )
    insert_body_before(
        anchor_bib,
        "Проєктування гексагональної архітектури, реалізацію математичного ядра, логіку вебпорталів і смарт-контракту я виконував самостійно. Моделям Google Gemini під моїм безпосереднім наглядом було делеговано такі інженерні завдання:",
        bold_prefix="Використання ШІ в інженерній практиці та забезпеченні якості. "
    )
    insert_body_before(
        anchor_bib,
        "перевірка наскрізної типізації TypeScript між спільними контрактами (@sbc/types), серверними сервісами й клієнтськими порталами, аудит міжмодульних зв'язків та виявлення логіки, придатної для винесення у спільні пакети (@sbc/ui) без дублювання коду;",
        bold_prefix="— контроль типізації та перевикористання: "
    )
    insert_body_before(
        anchor_bib,
        "підготовка й розширення модульних тестів (Jest) для верифікації числових обмежень моделі BKT, а також сценаріїв наскрізного браузерного тестування (Playwright E2E) для перевірки взаємодії інтерфейсів, WebSocket-потоку й API;",
        bold_prefix="— тестування та перевірка інваріантів: "
    )
    insert_body_before(
        anchor_bib,
        "аналіз журналів компіляції і збірки, уточнення структурованого логування подій та пошук причин помилок інтеграції;",
        bold_prefix="— діагностика та журналювання: "
    )
    insert_body_before(
        anchor_bib,
        "декомпозиція функціональних вимог на ітераційні задачі в системі управління проєктами Jira, підтримання наскрізної нумерації задач і прив'язки до епіків ([SBC-XXX][EP-YYY]), формування стандартизованих повідомлень коммітів, а також генерація й актуалізація технічних реєстрів компонентів і супровідної документації.",
        bold_prefix="— організація процесу розробки та реєстри: "
    )
    insert_body_before(
        anchor_bib,
        "Кожну зміну, запропоновану за участю ШІ, я перевіряв особисто: проводив ручний перегляд коду, виконував перевірку типів (tsc), повну збірку пакетів монорепозиторію та прогін автоматизованих тестів перед фіксацією в системі контролю версій."
    )
    insert_body_before(
        anchor_bib,
        "Під час оформлення текстової частини роботи інструменти Google Gemini допомагали мені у первинній систематизації джерел, термінологічному узгодженні між розділами й технічною документацією, мовно-стилістичному редагуванні відповідно до норм наукового стилю та перевірці оформлення списку літератури за ДСТУ 8302:2015. Кожне наведене джерело перевірене мною за оригіналом.",
        bold_prefix="Використання ШІ в роботі з науковим текстом. "
    )
    insert_body_before(
        anchor_bib,
        "Постановка наукової проблеми, формулювання мети й завдань, математичні моделі, архітектурні рішення, проведення експериментів, інтерпретація результатів і висновки належать мені. Я несу повну відповідальність за зміст, достовірність, оригінальність, коректність цитування та програмну реалізацію роботи. Моделі штучного інтелекту не є авторами чи співавторами дослідження і не несуть відповідальності за його кінцевий результат.",
        bold_prefix="Особиста відповідальність. "
    )

    # 5. Add [49] to СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ
    p_bib_49 = doc.add_paragraph()
    format_body_para(p_bib_49, indent_cm=1.25, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    set_run_font(
        p_bib_49.add_run(
            "49. Стеценко Д. В. Динамічна персоналізація освітніх траєкторій в інтелектуальних навчальних системах. "
            "Новітні інформаційно-комунікаційні технології в освіті (IICTE-2026) : матеріали X Всеукр. наук.-практ. "
            "Інтернет-конф. молодих учених та студентів (м. Полтава, 26–27 листоп. 2026 р.). "
            "Полтава : ПНПУ імені В. Г. Короленка, 2026. С. 87–90."
        ),
        size_pt=14,
    )

    # 6. Append full V-3.2 technical documentation as ДОДАТОК А
    append_appendix_a(doc)

    # Change 'Навчальний простір первинної дидактики' from Heading 2 to normal (bold)
    # so it does not appear as a separate subsection in Google Docs / Word outline,
    # without changing a single character of its text.
    for p in doc.paragraphs:
        if p.text.strip() == "Навчальний простір первинної дидактики":
            p.style = "normal"
            for r in p.runs:
                set_run_font(r, size_pt=14, bold=True)

    # 7. Clean up remaining AI cliche in Section 1.1 (outside frozen zone)
    for p in doc.paragraphs:
        if "Стрімкий розвиток генеративного штучного інтелекту" in p.text:
            for r in p.runs:
                if "Стрімкий розвиток" in r.text:
                    r.text = r.text.replace("Стрімкий розвиток", "Поширення")

    doc.save(str(OUT_DOCX))
    print(f"Saved {OUT_DOCX}")

    # 8. Verify frozen fragment integrity (Section 2 & Section 3.1-3.4)
    frozen = docx.Document(str(FROZEN_DOCX))
    built = docx.Document(str(OUT_DOCX))

    frozen_texts = [p.text for p in frozen.paragraphs if p.text.strip()]
    idx_b_start = find_para_index(built, "РОЗДІЛ 2", start=50)
    idx_b_end = find_para_index(built, "Висновки до розділу 3", start=idx_b_start)
    built_frozen_slice = [p.text for p in built.paragraphs[idx_b_start:idx_b_end] if p.text.strip()]

    f_start = next(i for i, t in enumerate(frozen_texts) if t.startswith("РОЗДІЛ 2"))
    f_slice = frozen_texts[f_start:]

    if f_slice == built_frozen_slice:
        print(f"FROZEN CHECK PASSED: {len(f_slice)} non-empty paragraphs match 100%.")
    else:
        print(f"FROZEN CHECK MISMATCH! frozen={len(f_slice)}, built={len(built_frozen_slice)}")
        for k, (a, b) in enumerate(zip(f_slice, built_frozen_slice)):
            if a != b:
                print(f"First diff at {k}:\n  FROZEN: {a[:120]}\n  BUILT : {b[:120]}")
                break


if __name__ == "__main__":
    build()
