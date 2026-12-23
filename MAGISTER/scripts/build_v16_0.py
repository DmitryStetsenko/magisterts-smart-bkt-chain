"""
Build script for V-16.0-Магістерська_робота_122.docx.

Baseline: MAGISTER/KN/RELEASE/V-15.0-Магістерська_робота_122.docx
Frozen boundary: Section 2 and Section 3 (3.1–3.4) from
    'Магістерська Стеценко (частина на перевірку).docx' are NEVER modified.

Changes in V-16.0:
1. Shortened, natural-tone ВСТУП (5 tasks, Master's-level novelty, IICTE-2026
   conference approbation + citation [49]).
2. Integrated V-3.2 technical documentation (modules, UI portals, 14 screenshots,
   EventLogger, invariants, unit testing) as subsections 3.5 and 3.6 before
   'Висновки до розділу 3', plus updated 'Висновки до розділу 3'.
3. Harmonized ЗАГАЛЬНІ ВИСНОВКИ (matching the 5 tasks and IICTE-2026).
4. Added ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ (text + programming).
5. Added IICTE-2026 thesis [49] to СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ and updated ЗМІСТ.
"""

from pathlib import Path
import docx
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
RELEASE_DIR = ROOT / "MAGISTER" / "KN" / "RELEASE"
SCREENSHOTS_DIR = RELEASE_DIR / "документація" / "V-3.2" / "screenshots"

BASE_DOCX = RELEASE_DIR / "V-15.0-Магістерська_робота_122.docx"
FROZEN_DOCX = RELEASE_DIR / "Магістерська Стеценко (частина на перевірку).docx"
OUT_DOCX = RELEASE_DIR / "V-16.0-Магістерська_робота_122.docx"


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
    set_run_font(r, size_pt=14, bold=True)
    return p


def insert_heading2_before(anchor_p, text):
    p = anchor_p.insert_paragraph_before()
    try:
        p.style = "Heading 2"
    except KeyError:
        pass
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25)
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size_pt=14, bold=True)
    return p


def insert_code_block_before(anchor_p, code_text):
    p = anchor_p.insert_paragraph_before()
    pf = p.paragraph_format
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
    p._element.get_or_add_pPr().append(shd)
    r = p.add_run(code_text)
    set_run_font(r, name="Consolas", size_pt=9.5, color=RGBColor(0x1E, 0x29, 0x3B))
    return p


def insert_figure_before(anchor_p, img_filename, caption_text, width_cm=15.5):
    img_path = SCREENSHOTS_DIR / img_filename
    if not img_path.exists():
        raise FileNotFoundError(f"Screenshot not found: {img_path}")
    p_img = anchor_p.insert_paragraph_before()
    pf_img = p_img.paragraph_format
    pf_img.first_line_indent = Cm(0)
    pf_img.space_before = Pt(6)
    pf_img.space_after = Pt(3)
    pf_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf_img.keep_with_next = True
    run_img = p_img.add_run()
    run_img.add_picture(str(img_path), width=Cm(width_cm))

    p_cap = anchor_p.insert_paragraph_before()
    pf_cap = p_cap.paragraph_format
    pf_cap.first_line_indent = Cm(0)
    pf_cap.space_before = Pt(0)
    pf_cap.space_after = Pt(8)
    pf_cap.line_spacing = 1.15
    pf_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_cap = p_cap.add_run(caption_text)
    set_run_font(r_cap, size_pt=12, italic=False)
    return p_img, p_cap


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


def build():
    doc = docx.Document(str(BASE_DOCX))

    # 1. Update TOC (ЗМІСТ)
    idx_toc_34 = find_para_index(doc, "3.4 Смарт-контракт")
    p_toc_34_next = doc.paragraphs[idx_toc_34 + 1]  # 'Висновки до розділу 3'
    p_toc_35 = p_toc_34_next.insert_paragraph_before()
    format_body_para(p_toc_35, indent_cm=0, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    set_run_font(p_toc_35.add_run("3.5 Програмна реалізація серверних модулів та клієнтських порталів платформи"), size_pt=14)

    p_toc_36 = p_toc_34_next.insert_paragraph_before()
    format_body_para(p_toc_36, indent_cm=0, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    set_run_font(p_toc_36.add_run("3.6 Журналювання подій, математичні інваріанти та модульне тестування"), size_pt=14)

    idx_toc_bib = find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=20)
    p_toc_ai = doc.paragraphs[idx_toc_bib].insert_paragraph_before()
    format_body_para(p_toc_ai, indent_cm=0, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.LEFT)
    set_run_font(p_toc_ai.add_run("ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ"), size_pt=14)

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
        ("Практичне значення одержаних результатів. ", "Створено та протестовано робочий програмний комплекс платформи Smart-BKT-Chain (вебпортали на Next.js, серверне ядро на NestJS із WebSocket-шлюзом телеметрії, інтеграція AI API та смарт-контракт SoulboundCertificate у мережі Polygon PoS), придатний для впровадження в навчальний процес із дисциплін програмування."),
        ("Апробація результатів роботи та публікації. ", "Основні положення та результати дослідження представлено на X Всеукраїнській науково-практичній Інтернет-конференції молодих учених та студентів «Новітні інформаційно-комунікаційні технології в освіті» (IICTE-2026, м. Полтава, 26–27 листопада 2026 р.), де опубліковано тези доповіді [49], а також обговорено на науково-практичних семінарах кафедри математичного аналізу та інформатики ПНПУ імені В. Г. Короленка (2026 р.)."),
        ("Структура та обсяг роботи. ", "Кваліфікаційна робота складається зі вступу, п'яти розділів, загальних висновків, декларування використання штучного інтелекту та списку використаних джерел із 49 найменувань."),
    ]
    for bold_pre, txt in intro_paragraphs:
        insert_body_before(anchor_sec1, txt, bold_prefix=bold_pre)
    remove_paragraphs(old_intro_body)

    # 3. Integrate V-3.2 technical documentation as 3.5 and 3.6 right before 'Висновки до розділу 3'
    idx_sec3_concl = find_para_index(doc, "Висновки до розділу 3", start=200)
    anchor_3_concl = doc.paragraphs[idx_sec3_concl]

    # 3.5
    insert_heading2_before(anchor_3_concl, "3.5. Програмна реалізація серверних модулів та клієнтських порталів платформи")
    insert_body_before(anchor_3_concl, "У межах практичної реалізації розроблено комплексну програмну екосистему Smart-BKT-Chain, організовану як монорепозиторій під керуванням Turborepo та npm workspaces. Усі застосунки взаємодіють через спільні пакети @sbc/types (типізовані контракти DTO), @sbc/ui (уніфікований каркас AppShellLayout) та @sbc/routes.")
    insert_body_before(anchor_3_concl, "Серверне ядро базується на фреймворку NestJS та модулі BktEngine, який реалізує обчислення за модифікованою моделлю BKT з правилом числових границь (Clamping Rule) та динамічним коригуванням ймовірності вгадування через інтегральний коефіцієнт довіри. Обробка запитів проходить через контролер BktController, а збір високочастотних подій редактора коду — через WebSocket-шлюз TelemetryGateway (простір імен /telemetry) із буферизацією в пам'яті та захистом від повторних надсилань.")
    insert_body_before(anchor_3_concl, "Для побудови індивідуальних освітніх траєкторій реалізовано сервіс TaskSequencer, який обходить орієнтований ациклічний граф навичок (Skill DAG), формує множину доступних компетентностей з опанованими пререквізитами та застосовує механізм тактичного відступу при серії помилок. Семантичну перевірку розв'язків та генерацію навчальних матеріалів забезпечує інтеграція з AI API (Google Gemini) через каскадний сервіс оцінювання.")
    insert_body_before(anchor_3_concl, "Клієнтська частина об'єднує чотири спеціалізовані вебпортали на базі Next.js (App Router) та Tailwind CSS. Усі портали використовують спільний компонент AppShellLayout із фіксованою навігаційною панеллю, ізольованим скролом та уніфікованим висувним меню профілю UserProfileDrawer.")
    insert_body_before(anchor_3_concl, "Навчальний портал первинної дидактики (apps/study) призначений для опанування теорії перед практикою. Він містить інтерактивну пісочницю CodePlayground, картки типових концептуальних оман та режим зосередженого читання Zen Focus Reading Engine (рис. 3.1, 3.2).")
    insert_figure_before(anchor_3_concl, "study_01_theory.png", "Рисунок 3.1 — Навчальний портал первинної дидактики та режим фокусування (apps/study)")
    insert_figure_before(anchor_3_concl, "study_03_playground.png", "Рисунок 3.2 — Консоль виконання CodePlayground та картка типової концептуальної омани")

    insert_body_before(anchor_3_concl, "Інтерактивний тренажер студента (apps/student) поєднує редактор коду Monaco Editor, сенсорний перехоплювач телеметрії, Сократівські підказки без розкриття готового розв'язку, панель експрес-теорії JustInTimeTheoryDrawer та інтерактивне Дерево Знань (рис. 3.3–3.6).")
    insert_figure_before(anchor_3_concl, "student_01_trainer.png", "Рисунок 3.3 — Робоча область тренажера студента та Сократівські підказки (apps/student)")
    insert_figure_before(anchor_3_concl, "student_02_bkt_progress.png", "Рисунок 3.4 — Панель експрес-теорії JustInTimeTheoryDrawer")
    insert_figure_before(anchor_3_concl, "trajectory_01_student_dag.png", "Рисунок 3.5 — Індивідуальна траєкторія студента на Дереві Знань (прогрес BKT)")
    insert_figure_before(anchor_3_concl, "student_03_profile_drawer.png", "Рисунок 3.6 — Панель профілю користувача та навігації UserProfileDrawer")

    insert_body_before(anchor_3_concl, "Кабінет викладача (apps/teacher) надає інструменти когортної аналітики, теплову карту засвоєння навичок, чергу ручної перевірки робіт ReviewQueueInspector для верифікації підозрілих сесій (Human-in-the-Loop) та керування навчальними групами (рис. 3.7–3.9).")
    insert_figure_before(anchor_3_concl, "teacher_01_analytics.png", "Рисунок 3.7 — Когортна аналітика та телеметрія кабінету викладача (apps/teacher)")
    insert_figure_before(anchor_3_concl, "teacher_02_reviews.png", "Рисунок 3.8 — Черга ручної перевірки та верифікації робіт ReviewQueueInspector")
    insert_figure_before(anchor_3_concl, "teacher_03_integrity.png", "Рисунок 3.9 — Керування навчальними групами та кодами запрошень ClassroomManager")

    insert_body_before(anchor_3_concl, "Портал методиста та адміністратора (apps/admin) забезпечує візуальне конструювання навчальних курсів (Dynamic Course CMS), налаштування параметрів BKT-матриці, керування ролями (RBAC), експорт знеособлених датасетів та перевірку незмінності журналу аудиту (рис. 3.10–3.12). Додатково реалізовано засоби діагностики ментальної моделі й хронології змін оцінки BKT на індивідуальній траєкторії студента (рис. 3.13, 3.14).")
    insert_figure_before(anchor_3_concl, "admin_03_courses.png", "Рисунок 3.10 — Керування навчальними курсами Dynamic Course CMS (apps/admin)")
    insert_figure_before(anchor_3_concl, "admin_04_datasets.png", "Рисунок 3.11 — Центр керування користувачами та ролями RBAC")
    insert_figure_before(anchor_3_concl, "admin_05_verifier.png", "Рисунок 3.12 — Центр експорту датасетів та верифікації журналу аудиту")
    insert_figure_before(anchor_3_concl, "trajectory_02_teacher_mental_model.png", "Рисунок 3.13 — Діагностика ментальної моделі індивідуальної траєкторії у кабінеті викладача")
    insert_figure_before(anchor_3_concl, "trajectory_03_teacher_timeline.png", "Рисунок 3.14 — Хроніка дій та еволюція оцінки BKT за індивідуальною траєкторією")

    # 3.6
    insert_heading2_before(anchor_3_concl, "3.6. Журналювання подій, математичні інваріанти та модульне тестування")
    insert_body_before(anchor_3_concl, "Для відстеження роботи серверних компонентів у виробничих умовах впроваджено сервіс журналювання EventLogger на базі потокового запису у форматі JSON Lines (NDJSON). Щоб уникнути переповнення дискового простору, застосовано щоденну ротацію лог-файлів з автоматичним архівуванням та обмеженням максимального розміру сегмента.")
    insert_body_before(anchor_3_concl, "Коректність функціонування математичного ядра перевіряється системою інваріантів: ймовірність володіння навичкою P(L_n) утримується в інтервалі [0.05; 0.999]; скоригований параметр вгадування P_adj(G) обмежений верхньою межею 0.90 для збереження ненульового градієнта оновлення; інтегральний коефіцієнт довіри C_trust нормований на відрізку [0; 1].")
    insert_body_before(anchor_3_concl, "Верифікацію програмної логіки реалізовано через набір автоматизованих модульних тестів на фреймворку Jest (лістинг 3.5). Тестове покриття охоплює граничні випадки оновлення BKT-оцінок, стабільність обчислень при низькому індексі довіри, коректність вибору наступного завдання у TaskSequencer та дедуплікацію подій у TelemetryGateway.")
    insert_code_block_before(
        anchor_3_concl,
        "// Лістинг 3.5 — Приклад модульного тесту математичних інваріантів BktEngine\n"
        "describe('BktEngine invariants', () => {\n"
        "  it('clamps mastery probability to [0.05, 0.999] after consecutive errors', () => {\n"
        "    let p = 0.25;\n"
        "    for (let i = 0; i < 15; i++) {\n"
        "      p = engine.update(p, { isCorrect: false, trustScore: 1.0 });\n"
        "    }\n"
        "    expect(p).toBeGreaterThanOrEqual(0.05);\n"
        "    expect(p).toBeLessThanOrEqual(0.999);\n"
        "  });\n"
        "});"
    )

    # Update 'Висновки до розділу 3' (paragraphs after anchor_3_concl up to РОЗДІЛ 4)
    idx_sec4 = find_para_index(doc, "РОЗДІЛ 4", start=idx_sec3_concl)
    old_sec3_concl = doc.paragraphs[idx_sec3_concl + 1 : idx_sec4]
    anchor_sec4 = doc.paragraphs[idx_sec4]
    sec3_concl_texts = [
        "1. Спроєктовано та реалізовано інтелектуальну освітню платформу Smart-BKT-Chain на базі монорепозиторію Turborepo зі спільними пакетами контрактів (@sbc/types), інтерфейсу (@sbc/ui) та маршрутизації (@sbc/routes).",
        "2. Розроблено серверне ядро на NestJS із модулем BktEngine, маршрутизацією BktController, WebSocket-шлюзом телеметрії TelemetryGateway та рушієм побудови траєкторій TaskSequencer.",
        "3. Реалізовано чотири взаємопов'язані клієнтські портали (apps/study, apps/student, apps/teacher, apps/admin) на єдиному каркасі AppShellLayout, інтегровано редактор Monaco Editor, каскадне AI-оцінювання та візуалізацію графа знань.",
        "4. Налаштовано смарт-контракт децентралізованої сертифікації SoulboundCertificate (ERC-5192) у мережі Polygon PoS, систему ротації логів EventLogger та модульні тести Jest для перевірки математичних інваріантів ядра.",
    ]
    for t in sec3_concl_texts:
        insert_body_before(anchor_sec4, t)
    remove_paragraphs(old_sec3_concl)

    # 4. Harmonize ЗАГАЛЬНІ ВИСНОВКИ + add ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШІ
    idx_concl = find_para_index(doc, "ЗАГАЛЬНІ ВИСНОВКИ", start=400)
    idx_bib = find_para_index(doc, "СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ", start=idx_concl)
    anchor_bib = doc.paragraphs[idx_bib]
    old_concl_body = doc.paragraphs[idx_concl + 1 : idx_bib]

    concl_paragraphs = [
        "У кваліфікаційній магістерській роботі розв'язано прикладне завдання підвищення об'єктивності оцінювання навичок програмування та персоналізації освітніх траєкторій шляхом розробки онлайн-платформи з елементами штучного інтелекту. Основні результати дослідження полягають у такому:",
        "1. Проаналізовано сучасні підходи до комп'ютеризованого оцінювання та моделювання знань (CTT, IRT, класичний BKT, DKT). Визначено обмеження дискретного оцінювання фінального результату в умовах доступності генеративних мовних моделей та обґрунтовано доцільність поєднання BKT із поведінковою телеметрією.",
        "2. Удосконалено модель Bayesian Knowledge Tracing за рахунок динамічного регулювання параметра вгадування на основі інтегрального коефіцієнта довіри (темп набору, частка вставок із буфера обміну, паузи осмислення) та правила числових границь (нижня межа 0.05), що усуває ефект надмірної інертності оцінки.",
        "3. Розроблено й формалізовано алгоритм адаптивного вибору завдань на орієнтованому ациклічному графі пререквізитів (Skill DAG) із механізмом тактичного відступу при серії помилок, Сократівськими підказками та картками типових концептуальних оман [49].",
        "4. Реалізовано повнофункціональний програмний комплекс Smart-BKT-Chain у складі серверного ядра (apps/api), чотирьох вебпорталів (apps/study, apps/student, apps/teacher, apps/admin) на єдиному каркасі AppShellLayout та смарт-контракту непередаваних сертифікатів SoulboundCertificate (ERC-5192) у мережі Polygon PoS. Налаштовано систему ротації логів EventLogger та модульне тестування інваріантів.",
        "5. Експериментальна перевірка підтвердила зменшення середньоквадратичної похибки прогнозування знань (RMSE знизилася з 0.382 до 0.214), підвищення площі під ROC-кривою (AUC-ROC зросла з 0.748 до 0.871), зниження частки безпідставного зарахування майстерності при копіюванні коду та низьку вартість фіксації сертифіката в блокчейні. Отримані результати апробовано на конференції IICTE-2026 [49].",
    ]
    for t in concl_paragraphs:
        insert_body_before(anchor_bib, t)
    remove_paragraphs(old_concl_body)

    # AI Declaration section before Bibliography
    insert_heading1_before(anchor_bib, "ДЕКЛАРУВАННЯ ВИКОРИСТАННЯ ШТУЧНОГО ІНТЕЛЕКТУ", page_break=True)
    insert_body_before(
        anchor_bib,
        "Під час виконання магістерської роботи інструменти генеративного штучного інтелекту (ChatGPT, Claude, Gemini) використовувалися автором як допоміжний засіб під повним людським наглядом."
    )
    insert_body_before(
        anchor_bib,
        "У межах підготовки текстової частини роботи цим інструментам делегувалися завдання пошуку й систематизації літератури, мовного та стилістичного редагування відповідно до норм наукового стилю, перевірки граматики й оформлення бібліографічних посилань. У процесі програмної реалізації платформи інструменти ШІ застосовувалися в програмуванні — для прискорення написання шаблонного коду, рефакторингу окремих модулів, підготовки модульних тестів та пошуку причин технічних помилок."
    )
    insert_body_before(
        anchor_bib,
        "Усі результати, отримані за допомогою зазначених інструментів, перевірені та відредаговані автором; кожне наведене джерело звірено за оригіналом, а весь програмний код протестовано. Остаточні архітектурні рішення, змістові положення, висновки та повну відповідальність за достовірність і оригінальність роботи несе автор. Інструменти штучного інтелекту не є співавторами роботи та не несуть відповідальності за її кінцевий результат."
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

    # Clean up remaining AI cliche in Section 1.1 (outside frozen zone)
    for p in doc.paragraphs:
        if "Стрімкий розвиток генеративного штучного інтелекту" in p.text:
            for r in p.runs:
                if "Стрімкий розвиток" in r.text:
                    r.text = r.text.replace("Стрімкий розвиток", "Поширення")

    doc.save(str(OUT_DOCX))
    print(f"Saved {OUT_DOCX}")

    # 6. Verify frozen fragment integrity (Section 2 & Section 3.1-3.4)
    frozen = docx.Document(str(FROZEN_DOCX))
    built = docx.Document(str(OUT_DOCX))

    frozen_texts = [p.text for p in frozen.paragraphs if p.text.strip()]
    idx_b_start = find_para_index(built, "РОЗДІЛ 2", start=60)
    idx_b_end = find_para_index(built, "3.5. Програмна реалізація", start=idx_b_start)
    built_frozen_slice = [p.text for p in built.paragraphs[idx_b_start:idx_b_end] if p.text.strip()]

    # Compare starting from 'РОЗДІЛ 2' in frozen doc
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
