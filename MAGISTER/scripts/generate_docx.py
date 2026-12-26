"""
Генератор магістерської кваліфікаційної роботи у форматі DOCX
за суворими вимогами Полтавського національного педагогічного університету імені В. Г. Короленка (ПНПУ):
- Додаток А (с. 62 методички): титульна сторінка ПНПУ
- Додаток Б (с. 63 методички): ЗМІСТ
- Вимоги с. 17-18 методички до ТАБЛИЦЬ:
  - Справжні Word-таблиці з рамками;
  - Назва над таблицею з абзацного відступу: «Таблиця X.Y — Назва таблиці»;
  - Шрифт тексту в таблиці: Times New Roman, 10-10.5 pt;
  - Міжрядковий інтервал у таблиці: 1.0 - 1.15;
  - Вирівнювання шапки по центру, жирний шрифт;
  - cantSplit для рядків та tblHeader для шапки.
- Вимоги до лістингів програмного коду:
  - Consolas 9.0 pt, однаковий одинарний інтервал, світло-сіре тло #F8FAFC, тонка рамка #CBD5E1.
- Повний інлайновий та блочний парсинг математичних формул і символів.
"""

import os
import json
import re
import docx
from docx import Document
from docx.shared import Inches, Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from omml_utils import latex_to_omml, add_formatted_runs

def clean_inline_math(text: str) -> str:
    """Очищує будь-який параграф від сирого LaTeX та замінює на чисті типографічні математичні символи"""
    t = text
    # Дроби в тексті \frac{A}{B} -> A/B
    t = re.sub(r'\\frac\{((?:[^{}]|\{[^{}]*\})*)\}\{((?:[^{}]|\{[^{}]*\})*)\}', r'(\1 / \2)', t)
    # Корінь \sqrt{A} -> √(A)
    t = re.sub(r'\\sqrt\{((?:[^{}]|\{[^{}]*\})*)\}', r'√(\1)', t)
    
    # Спецсимволи та грецькі літери
    replacements = [
        (r'\rightarrow', '→'),
        (r'\leftarrow', '←'),
        (r'\leftrightarrow', '↔'),
        (r'\Rightarrow', '⇒'),
        (r'\Leftarrow', '⇐'),
        (r'\approx', '≈'),
        (r'\neq', '≠'),
        (r'\ge', '≥'),
        (r'\le', '≤'),
        (r'\gg', '≫'),
        (r'\ll', '≪'),
        (r'\in', '∈'),
        (r'\notin', '∉'),
        (r'\cdot', '·'),
        (r'\times', '×'),
        (r'\sum', '∑'),
        (r'\forall', '∀'),
        (r'\exists', '∃'),
        (r'\Delta', 'Δ'),
        (r'\theta', 'θ'),
        (r'\tau', 'τ'),
        (r'\alpha', 'α'),
        (r'\beta', 'β'),
        (r'\psi', 'ψ'),
        (r'\phi', 'φ'),
        (r'\sigma', 'σ'),
        (r'\mu', 'μ'),
        (r'\lambda', 'λ'),
        (r'\mathcal{G}', 'G'),
        (r'\mathcal{V}', 'V'),
        (r'\mathcal{E}', 'E'),
        (r'\langle', '⟨'),
        (r'\rangle', '⟩'),
        (r'\{', '{'),
        (r'\}', '}'),
        (r'\left(', '('),
        (r'\right)', ')'),
        (r'\left[', '['),
        (r'\right]', ']'),
        (r'\partial', '∂'),
        (r'\exp', 'exp'),
        (r'\text', ''),
        (r'\\_', '_'),
    ]
    for r_from, r_to in replacements:
        t = t.replace(r_from, r_to)
        
    # Очищуємо зайві фігурні дужки, окрім підрядкових індексів _{...}
    t = re.sub(r'(?<!_)\{([^{}]+)\}', r'\1', t)
    # Очищення від подвійних зворотних слешів
    t = t.replace('\\', '')
    return t

def add_page_number_to_header(section):
    """Нумерація сторінок у правому верхньому куті (ДСТУ/ПНПУ)"""
    header = section.header
    section.different_first_page_header_footer = True
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Mm(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'PAGE')
    run = p.add_run()
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run._r.append(fldSimple)

def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    """Встановлює внутрішні відступи в комірці таблиці (dxa)"""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table):
    """Встановлює стандартну сітку для таблиці ДСТУ"""
    tblPr = table._tbl.tblPr
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders_xml)

def render_formula(doc, raw_formula_text):
    """
    Рендерить математичну формулу згідно з академічним стандартом ДСТУ у нативному форматі Word OMML (<m:oMath>):
    - Формула по центру сторінки (85 мм)
    - Номер формули (наприклад, (1.1)) праворуч (170 мм)
    """
    clean = re.sub(r'^\[Формула:\s*', '', raw_formula_text.strip()).rstrip(']')

    # Витягуємо номер формули з кінця рядка (наприклад, | (1.1))
    m = re.search(r'\|\s*(\(\d+\.\d+\))\s*$', clean)
    if m:
        num_str = m.group(1).strip()
        formula_body = clean[:m.start()].strip()
    else:
        num_str = ""
        formula_body = clean.strip()

    # Очищення від випадкових керівних символів
    formula_body = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', formula_body)
    num_str = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', num_str)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Mm(0)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.5

    # Додаємо табуляції: центр (85 мм) і правий край (170 мм)
    tab_stops = p.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Mm(85), WD_TAB_ALIGNMENT.CENTER)
    tab_stops.add_tab_stop(Mm(170), WD_TAB_ALIGNMENT.RIGHT)

    # Табуляція до центру та вставка нативного <m:oMath>
    p.add_run('\t')
    omath = latex_to_omml(formula_body, size_pt=14)
    p._p.append(omath)

    # Табуляція до правого краю та номер формули
    if num_str:
        p.add_run('\t')
        run_n = p.add_run(num_str)
        run_n.font.name = 'Times New Roman'
        run_n.font.size = Pt(14)
        run_n.bold = False

def render_real_table(doc, raw_table_text):
    """
    Парсить розмітку таблиці та вставляє реальну Word-таблицю
    [Таблиця: Заголовок 1 | Заголовок 2 ...]
    - Рядок 1: Комірка 1 | Комірка 2
    """
    lines = raw_table_text.strip().split('\n')
    header_line = lines[0].strip()
    
    # Витягуємо шапку: [Таблиця: A | B | C]
    clean_hdr = re.sub(r'^\[Таблиця:\s*', '', header_line).rstrip(']')
    headers = [h.strip() for h in clean_hdr.split('|') if h.strip()]
    
    # Витягуємо рядки
    data_rows = []
    for line in lines[1:]:
        l = line.strip()
        if not l:
            continue
        l = re.sub(r'^[•\-\*]\s*', '', l).rstrip(';')
        parts = [p.strip() for p in l.split('|')]
        # Якщо перший стовпчик містив двокрапку замість пайпа
        if len(parts) == len(headers) - 1 and ':' in parts[0]:
            col0, col1 = parts[0].split(':', 1)
            parts = [col0.strip(), col1.strip()] + parts[1:]
        # Вирівнюємо довжину рядка під шапку
        while len(parts) < len(headers):
            parts.append('')
        if len(parts) > len(headers):
            parts = parts[:len(headers)]
        # Очищуємо вміст комірок від нерозпарсеного LaTeX
        parts = [clean_inline_math(p) for p in parts]
        data_rows.append(parts)

    table = doc.add_table(rows=len(data_rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    # Пропорційні ширини стовпчиків (загальна робоча ширина аркуша 170 мм)
    # Розрахунок пропорційно до обсягу тексту з мінімумом під найдовше слово в стовпці
    n_cols = len(headers)
    total_mm = 170.0
    col_avg_len = []
    col_min_mm = []
    for c_idx in range(n_cols):
        col_texts = [headers[c_idx]] + [r[c_idx] for r in data_rows if c_idx < len(r)]
        clean_texts = [re.sub(r'`', '', t) for t in col_texts]
        avg_l = sum(len(t) for t in clean_texts) / max(1, len(clean_texts))
        max_word = max((len(w) for t in clean_texts for w in t.split()), default=4)
        # ~2.0 мм на символ для 10pt шрифту + 5 мм на внутрішні поля комірки
        min_w = max(18.0, min(58.0, max_word * 2.0 + 5.0))
        col_avg_len.append(max(4.0, avg_l))
        col_min_mm.append(min_w)

    if sum(col_min_mm) >= total_mm:
        scale = total_mm / sum(col_min_mm)
        raw_widths = [w * scale for w in col_min_mm]
    else:
        rem_mm = total_mm - sum(col_min_mm)
        sum_avg = sum(col_avg_len)
        raw_widths = [col_min_mm[i] + rem_mm * (col_avg_len[i] / sum_avg) for i in range(n_cols)]

    col_widths = [Mm(round(w, 1)) for w in raw_widths]

    # Визначаємо короткі числові/індикаторні колонки для центрування
    is_short_col = [col_avg_len[i] <= 14.0 for i in range(n_cols)]

    # Заповнюємо шапку (Header row)
    hdr_cells = table.rows[0].cells
    hdr_tr = table.rows[0]._tr.get_or_add_trPr()
    hdr_tr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_tr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for i, title in enumerate(headers):
        cell = hdr_cells[i]
        if col_widths and i < len(col_widths):
            cell.width = col_widths[i]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Mm(0)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        add_formatted_runs(p, clean_inline_math(title), font_name='Times New Roman', size_pt=10.5, bold=True)

    # Заповнюємо дані (Data rows)
    for r_idx, row_data in enumerate(data_rows):
        row = table.rows[r_idx + 1]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        row_cells = row.cells
        for c_idx, val in enumerate(row_data):
            cell = row_cells[c_idx]
            if col_widths and c_idx < len(col_widths):
                cell.width = col_widths[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Mm(0)
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if c_idx > 0 and is_short_col[c_idx]:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_formatted_runs(p, val, font_name='Times New Roman', size_pt=10.0)

    # Відступ після таблиці
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(6)
    p_after.paragraph_format.space_after = Pt(0)
    p_after.paragraph_format.line_spacing = 1.5

def render_figure(doc, raw_fig_text: str, base_dir: str):
    """Вставляє зображення по центру та підпис 'Рисунок X.Y - Назва' під ним за ДСТУ."""
    clean = re.sub(r'^\[Рисунок:\s*', '', raw_fig_text.strip()).rstrip(']')
    if '|' in clean:
        img_rel, caption = [x.strip() for x in clean.split('|', 1)]
    else:
        img_rel, caption = clean.strip(), ''

    img_path = img_rel if os.path.isabs(img_rel) else os.path.join(base_dir, img_rel)
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.first_line_indent = Mm(0)
        p_img.paragraph_format.space_before = Pt(12)
        p_img.paragraph_format.space_after = Pt(6)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(img_path, width=Mm(160))

    if caption:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.first_line_indent = Mm(0)
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(12)
        p_cap.paragraph_format.line_spacing = 1.5
        r_cap = p_cap.add_run(caption)
        r_cap.font.name = 'Times New Roman'
        r_cap.font.size = Pt(14)


def render_code_block(doc, code_text):
    """
    Форматує лістинг вихідного коду за вимогами ДСТУ:
    Consolas 9.0 pt, однаковий одинарний інтервал, світло-сіре тло #F8FAFC, тонка рамка #CBD5E1.
    """
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Mm(0)
    p.paragraph_format.left_indent = Mm(0)
    p.paragraph_format.right_indent = Mm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.1

    # Очищуємо теги [Код: ...]
    clean_code = re.sub(r'^\[Код:\s*', '', code_text.strip())
    clean_code = re.sub(r'\]$', '', clean_code).strip()

    run = p.add_run(clean_code)
    run.font.name = 'Consolas'
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0, 0, 0)

    # Додаємо світло-сіре тло та тонку рамку
    pPr = p._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>')
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/>'
        f'<w:left w:val="single" w:sz="12" w:space="6" w:color="0284C7"/>' # синій лівий акцент 1.5pt
        f'<w:bottom w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/>'
        f'<w:right w:val="single" w:sz="4" w:space="4" w:color="CBD5E1"/>'
        f'</w:pBdr>'
    )
    pPr.append(shd)
    pPr.append(pBdr)

def create_master_thesis_doc(spec_path: str, output_path: str):
    with open(spec_path, 'r', encoding='utf-8') as f:
        spec = json.load(f)

    doc = Document()

    # 1. Параметри сторінки А4
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.left_margin = Mm(30)
    section.right_margin = Mm(10)

    add_page_number_to_header(section)

    # 2. Базовий стиль Normal
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Times New Roman'
    font.size = Pt(14)
    font.color.rgb = RGBColor(0, 0, 0)
    style_normal.paragraph_format.line_spacing = 1.5
    style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_normal.paragraph_format.first_line_indent = Mm(12.5) # 1.25 см
    style_normal.paragraph_format.space_after = Pt(0)
    style_normal.paragraph_format.space_before = Pt(0)

    # 3. Налаштування стилів заголовків для повноцінної навігації (Outline Navigation)
    style_h1 = doc.styles['Heading 1']
    font_h1 = style_h1.font
    font_h1.name = 'Times New Roman'
    font_h1.size = Pt(14)
    font_h1.bold = True
    font_h1.color.rgb = RGBColor(0, 0, 0)
    style_h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    style_h1.paragraph_format.first_line_indent = Mm(0)
    style_h1.paragraph_format.line_spacing = 1.5
    style_h1.paragraph_format.space_before = Pt(18)
    style_h1.paragraph_format.space_after = Pt(18)

    style_h2 = doc.styles['Heading 2']
    font_h2 = style_h2.font
    font_h2.name = 'Times New Roman'
    font_h2.size = Pt(14)
    font_h2.bold = True
    font_h2.color.rgb = RGBColor(0, 0, 0)
    style_h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_h2.paragraph_format.first_line_indent = Mm(12.5)
    style_h2.paragraph_format.line_spacing = 1.5
    style_h2.paragraph_format.space_before = Pt(24)
    style_h2.paragraph_format.space_after = Pt(12)

    meta = spec.get('meta', {})
    sections = spec.get('sections', [])

    def add_major_heading(text: str):
        """Заголовок структурної частини: стиль Heading 1, великими літерами, по центру, жирний 14pt, без крапки"""
        p = doc.add_paragraph(style='Heading 1')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Mm(0)
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(18)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(text.upper())
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)

    def add_chapter_heading(number: int, text: str):
        """Заголовок розділу: стиль Heading 1, РОЗДІЛ X: НАЗВА (по центру, жирний 14pt)"""
        p = doc.add_paragraph(style='Heading 1')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Mm(0)
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(24)
        p.paragraph_format.line_spacing = 1.5
        
        r1 = p.add_run(f"РОЗДІЛ {number}\n")
        r1.bold = True
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(14)

        r2 = p.add_run(clean_inline_math(text.upper()))
        r2.bold = True
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(14)

    def add_subchapter_heading(number: str, text: str):
        """Заголовок підрозділу: стиль Heading 2, з абзацу 1.25 см, жирний 14pt, без крапки"""
        p = doc.add_paragraph(style='Heading 2')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Mm(12.5)
        p.paragraph_format.space_before = Pt(24)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.line_spacing = 1.5
        heading_str = f"{number}. {clean_inline_math(text)}" if number else clean_inline_math(text)
        run = p.add_run(heading_str)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)

    def add_table_title(table_title_text: str):
        """Назва таблиці за ДСТУ: з абзацного відступу 1.25 см, без крапки в кінці"""
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Mm(12.5)
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(clean_inline_math(table_title_text))
        run.bold = False
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)

    def add_body_paragraph(text: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Mm(12.5)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        add_formatted_runs(p, clean_inline_math(text), font_name='Times New Roman', size_pt=14)

    # ==================== 1. ТИТУЛЬНА СТОРІНКА ПНПУ (ДОДАТОК А) ====================
    p_hdr = doc.add_paragraph()
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hdr.paragraph_format.first_line_indent = Mm(0)
    p_hdr.paragraph_format.line_spacing = 1.15
    r_hdr = p_hdr.add_run(
        "Міністерство освіти і науки України\n"
        "Полтавський національний педагогічний університет\n"
        "імені В. Г. Короленка\n"
        "Факультет комп'ютерних наук, математики, фізики та економіки\n"
        "Кафедра математичного аналізу та інформатики\n\n"
    )
    r_hdr.font.name = 'Times New Roman'
    r_hdr.font.size = Pt(12)

    p_rec = doc.add_paragraph()
    p_rec.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_rec.paragraph_format.first_line_indent = Mm(0)
    p_rec.paragraph_format.line_spacing = 1.15
    r_rec = p_rec.add_run(
        "Рекомендовано до захисту\n"
        "«____» ____________ 2026 р.,\n"
        "протокол № _________\n"
        "Завкафедри ____________________\n"
        "                               (підпис)\n\n"
    )
    r_rec.font.name = 'Times New Roman'
    r_rec.font.size = Pt(11)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.first_line_indent = Mm(0)
    p_title.paragraph_format.line_spacing = 1.3
    r_t1 = p_title.add_run("Кваліфікаційна робота\n")
    r_t1.bold = True
    r_t1.font.size = Pt(14)
    r_t2 = p_title.add_run("на здобуття другого (магістерського)\nрівня вищої освіти\n\n")
    r_t2.font.size = Pt(13)

    r_top = p_title.add_run(f"«{meta.get('topic', '')}»\n\n")
    r_top.bold = True
    r_top.font.size = Pt(14)

    p_stu = doc.add_paragraph()
    p_stu.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_stu.paragraph_format.first_line_indent = Mm(85)
    p_stu.paragraph_format.line_spacing = 1.15
    r_stu = p_stu.add_run(
        "Виконав: студент VI курсу\n"
        "денної форми навчання\n"
        "спеціальності 122 Комп'ютерні науки\n"
        "освітньої програми Комп'ютерні науки\n"
        "Стеценко Дмитро\n\n"
        "Науковий керівник:\n"
        "_____________________________________\n"
        "(науковий ступінь, вчене звання, ПІБ)\n\n"
        "Рецензент:\n"
        "_____________________________________\n"
        "(науковий ступінь, вчене звання, ПІБ)\n\n"
    )
    r_stu.font.name = 'Times New Roman'
    r_stu.font.size = Pt(11)

    p_def = doc.add_paragraph()
    p_def.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_def.paragraph_format.first_line_indent = Mm(0)
    p_def.paragraph_format.line_spacing = 1.1
    r_def = p_def.add_run(
        "Захищено «____» ________________ 2026 р.\n"
        "кількість балів: ____________\n"
        "значення оцінки: ___________\n"
        "Голова Екзаменаційної комісії _____________________\n"
        "                                                               (підпис)\n"
    )
    r_def.font.name = 'Times New Roman'
    r_def.font.size = Pt(10)

    p_city = doc.add_paragraph()
    p_city.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_city.paragraph_format.first_line_indent = Mm(0)
    r_c = p_city.add_run("\nПолтава – 2026")
    r_c.font.size = Pt(12)

    doc.add_page_break()

    # ==================== 2. ЗМІСТ (ДОДАТОК Б, СТОРІНКА 2) ====================
    add_major_heading("ЗМІСТ")
    
    p_t_int = doc.add_paragraph()
    p_t_int.paragraph_format.first_line_indent = Mm(0)
    p_t_int.paragraph_format.space_before = Pt(4)
    p_t_int.paragraph_format.space_after = Pt(4)
    p_t_int.add_run("ВСТУП").bold = True

    for sec in sections:
        sec_type = sec.get('type')
        title = sec.get('title')
        if sec_type in ['introductory']:
            continue
        elif sec_type in ['concluding', 'bibliography', 'appendix']:
            p_t = doc.add_paragraph()
            p_t.paragraph_format.first_line_indent = Mm(0)
            p_t.paragraph_format.space_before = Pt(6)
            p_t.paragraph_format.space_after = Pt(4)
            subtitle = sec.get('subtitle', '')
            toc_label = f"{title}. {subtitle}" if subtitle else title
            p_t.add_run(toc_label).bold = True
        else:
            num = sec.get('number', '')
            p_t = doc.add_paragraph()
            p_t.paragraph_format.first_line_indent = Mm(0)
            p_t.paragraph_format.space_before = Pt(6)
            p_t.paragraph_format.space_after = Pt(2)
            p_t.add_run(f"РОЗДІЛ {num}. {title}").bold = True
            for sub in sec.get('subsections', []):
                p_sub = doc.add_paragraph()
                p_sub.paragraph_format.first_line_indent = Mm(6.25)
                p_sub.paragraph_format.space_before = Pt(0)
                p_sub.paragraph_format.space_after = Pt(0)
                s_num = sub.get('number', '')
                s_title = sub.get('title', '')
                p_sub.add_run(f"{s_num} {s_title}" if s_num else s_title)

    # ==================== 3. ОСНОВНА ЧАСТИНА ====================
    def process_content_blocks(content_str):
        """Розбиває текст на параграфи, табличні блоки та лістинги коду з повним захистом цілісності"""
        paragraphs = content_str.split('\n\n')
        i = 0
        while i < len(paragraphs):
            p_text = paragraphs[i].strip()
            if not p_text:
                i += 1
                continue
            
            # Якщо параграф містить таблицю (починається з "Таблиця " або містить "[Таблиця:")
            if 'Таблиця ' in p_text and '[Таблиця:' in p_text:
                lines = p_text.split('\n')
                title_line = lines[0].strip()
                add_table_title(title_line)
                table_body = '\n'.join(lines[1:]).strip()
                render_real_table(doc, table_body)
                i += 1
                continue

            # Якщо назва таблиці і розмітка йдуть двома різними параграфами
            if p_text.startswith('Таблиця ') and ('—' in p_text or '-' in p_text) and i + 1 < len(paragraphs) and '[Таблиця:' in paragraphs[i+1]:
                add_table_title(p_text)
                render_real_table(doc, paragraphs[i+1].strip())
                i += 2
                continue
            
            # Якщо розмітка йде без назви
            if p_text.startswith('[Таблиця:'):
                render_real_table(doc, p_text)
                i += 1
                continue

            # Якщо блок є формулою або містить кілька формул підряд
            if '[Формула:' in p_text:
                lines = p_text.split('\n')
                for line in lines:
                    line_s = line.strip()
                    if not line_s:
                        continue
                    if line_s.startswith('[Формула:'):
                        render_formula(doc, line_s)
                    else:
                        add_body_paragraph(line_s)
                i += 1
                continue
            
            # Якщо блок є лістингом програмного коду або містить підводку до коду
            if '[Код:' in p_text or '```' in p_text:
                # Збираємо повне тіло коду, якщо воно було розірване через \n\n
                full_code_text = p_text
                while not (full_code_text.rstrip().endswith(']') or full_code_text.rstrip().endswith('```')) and i + 1 < len(paragraphs):
                    i += 1
                    full_code_text += '\n\n' + paragraphs[i].strip()

                if '\n[Код:' in full_code_text:
                    pre_text, code_part = full_code_text.split('\n[Код:', 1)
                    if pre_text.strip():
                        add_body_paragraph(pre_text.strip())
                    render_code_block(doc, '[Код:' + code_part)
                elif full_code_text.startswith('[Код:'):
                    render_code_block(doc, full_code_text)
                else:
                    render_code_block(doc, full_code_text)
                i += 1
                continue

            # Якщо блок є рисунком [Рисунок: path | caption]
            if p_text.startswith('[Рисунок:'):
                render_figure(doc, p_text, os.path.dirname(os.path.abspath(spec_path)))
                i += 1
                continue

            add_body_paragraph(p_text)
            i += 1

    for sec in sections:
        doc.add_page_break()
        sec_type = sec.get('type')
        title = sec.get('title')
        content = sec.get('content', '')

        if sec_type in ['introductory', 'concluding', 'bibliography', 'appendix']:
            add_major_heading(title)
            subtitle = sec.get('subtitle', '')
            if subtitle:
                p_sub_h = doc.add_paragraph()
                p_sub_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_sub_h.paragraph_format.first_line_indent = Mm(0)
                p_sub_h.paragraph_format.space_before = Pt(0)
                p_sub_h.paragraph_format.space_after = Pt(12)
                r_sub_h = p_sub_h.add_run(subtitle)
                r_sub_h.bold = True
                r_sub_h.font.name = 'Times New Roman'
                r_sub_h.font.size = Pt(14)
            if content:
                process_content_blocks(content)
        else:
            num = sec.get('number', '')
            add_chapter_heading(num, title)
            for sub in sec.get('subsections', []):
                sub_num = sub.get('number', '')
                sub_title = sub.get('title', '')
                add_subchapter_heading(sub_num, sub_title)
                sub_content = sub.get('content', '')
                if sub_content:
                    if sub_num:
                        lines = sub_content.lstrip().splitlines()
                        if lines and (lines[0].strip().startswith(f"{sub_num}.") or lines[0].strip().startswith(f"{sub_num} ")):
                            sub_content = "\n".join(lines[1:]).lstrip()
                    process_content_blocks(sub_content)

    doc.save(output_path)
    print(f"Документ з повноцінними Word-таблицями успішно створено: {output_path}")

if __name__ == '__main__':
    import argparse
    from thesis_profile import get_profile

    parser = argparse.ArgumentParser(description="Word Thesis Generator (DSTU 3008:2015)")
    parser.add_argument('--profile', type=str, default='kn', choices=['kn', '122', 'info', '014'],
                        help="Профіль дисертації: 'kn' (122 Комп'ютерні науки) або 'info' (014 Середня освіта)")
    parser.add_argument('--spec', type=str, default=None, help="Прямий шлях до thesis_spec.json (необов'язково)")
    parser.add_argument('--out', type=str, default=None, help="Прямий шлях до вихідного .docx (необов'язково)")

    args = parser.parse_args()
    prof = get_profile(args.profile)

    spec = args.spec or prof['spec_path']
    out = args.out or prof['docx_path']

    print(f"Генерація дисертації для профілю: [{prof['specialty']}]")
    print(f"Специфікація: {spec}")
    print(f"Вихідний DOCX: {out}")
    create_master_thesis_doc(spec, out)
