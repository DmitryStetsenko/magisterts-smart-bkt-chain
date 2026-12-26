"""
Генератор наукових ілюстрацій (300 DPI PNG) для ДОДАТКУ Б
магістерської роботи 014 «Середня освіта (Інформатика)».
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(OUT_DIR, exist_ok=True)


def _load_font(size: int, bold: bool = False):
    candidates = (
        [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\timesbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\times.ttf"]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _draw_arrow(draw, p1, p2, color, width=3, dashed=False, head_len=14):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 1:
        return
    ux, uy = dx / dist, dy / dist

    if dashed:
        dash_len, gap_len = 14, 10
        cur = 0.0
        while cur < dist - head_len:
            nxt = min(cur + dash_len, dist - head_len)
            draw.line(
                [(x1 + ux * cur, y1 + uy * cur), (x1 + ux * nxt, y1 + uy * nxt)],
                fill=color,
                width=width,
            )
            cur += dash_len + gap_len
    else:
        draw.line([(x1, y1), (x2 - ux * (head_len - 2), y2 - uy * (head_len - 2))], fill=color, width=width)

    # Arrowhead
    px, py = -uy, ux
    tip = (x2, y2)
    left = (x2 - ux * head_len + px * (head_len * 0.45), y2 - uy * head_len + py * (head_len * 0.45))
    right = (x2 - ux * head_len - px * (head_len * 0.45), y2 - uy * head_len - py * (head_len * 0.45))
    draw.polygon([tip, left, right], fill=color)


def generate_skill_dag():
    W, H = 1800, 1020
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    f_title = _load_font(30, bold=True)
    f_mod = _load_font(22, bold=True)
    f_node = _load_font(20, bold=True)
    f_sub = _load_font(18, bold=False)
    f_leg = _load_font(20, bold=False)

    # Header
    draw.text((W // 2, 36), 'Онтологічний граф пререквізитів курсу "Веб-алгоритми" (Skill DAG)', fill="#0F172A", font=f_title, anchor="mm")
    draw.line([(80, 70), (W - 80, 70)], fill="#CBD5E1", width=2)

    # Nodes: (id, x, y, w, h, code, label, fill, border)
    nodes = {
        "DOM_SEL": (180, 220, 240, 82, "KC_DOM_SELECT", "Вибірка DOM", "#EFF6FF", "#2563EB"),
        "DOM_STY": (180, 410, 240, 82, "KC_DOM_STYLE", "Стилі та класи", "#EFF6FF", "#2563EB"),
        "ARR_BAS": (180, 620, 240, 82, "KC_ARRAY_BASIC", "Масиви об'єктів", "#F0FDF4", "#16A34A"),

        "EVT_CLK": (540, 220, 240, 82, "KC_EVENT_CLICK", "Події кліку", "#EFF6FF", "#2563EB"),
        "EVT_INP": (540, 410, 240, 82, "KC_EVENT_INPUT", "Введення форм", "#EFF6FF", "#2563EB"),
        "ARR_RND": (540, 620, 240, 82, "KC_ARRAY_RENDER", "Рендеринг DOM", "#F0FDF4", "#16A34A"),

        "LOG_IF": (900, 220, 240, 82, "KC_LOGIC_IF", "Умови if...else", "#FEFCE8", "#CA8A04"),
        "LOG_SW": (900, 410, 240, 82, "KC_LOGIC_SWITCH", "Множинний вибір", "#FEFCE8", "#CA8A04"),
        "SRC_FLT": (900, 620, 240, 82, "KC_SEARCH_FILTER", "Пошук і фільтр", "#F0FDF4", "#16A34A"),

        "TMR_INT": (1260, 220, 240, 82, "KC_TIMER_INTERVAL", "Таймери (async)", "#FAF5FF", "#9333EA"),
        "ARR_SRT": (1260, 620, 240, 82, "KC_ARRAY_SORT", "Сортування", "#F0FDF4", "#16A34A"),

        "APP_TODO": (1580, 410, 260, 96, "KC_APP_TODO", "Менеджер завдань", "#FFF1F2", "#E11D48"),
    }

    # Prerequisite edges
    edges = [
        ("DOM_SEL", "DOM_STY"),
        ("DOM_SEL", "ARR_BAS"),
        ("DOM_SEL", "EVT_CLK"),
        ("EVT_CLK", "EVT_INP"),
        ("EVT_INP", "LOG_IF"),
        ("LOG_IF", "LOG_SW"),
        ("ARR_BAS", "ARR_RND"),
        ("ARR_RND", "SRC_FLT"),
        ("SRC_FLT", "ARR_SRT"),
        ("EVT_CLK", "TMR_INT"),
        ("SRC_FLT", "APP_TODO"),
        ("TMR_INT", "APP_TODO"),
    ]

    for a, b in edges:
        ax, ay, aw, ah, *_ = nodes[a]
        bx, by, bw, bh, *_ = nodes[b]
        if abs(ay - by) < 20:
            p1 = (ax + aw // 2, ay)
            p2 = (bx - bw // 2, by)
        elif abs(ax - bx) < 20:
            p1 = (ax, ay + ah // 2)
            p2 = (bx, by - bh // 2)
        elif ax < bx:
            p1 = (ax + aw // 2, ay + (ah // 4 if by > ay else -ah // 4))
            p2 = (bx - bw // 2, by + (-bh // 4 if by > ay else bh // 4))
        else:
            p1 = (ax, ay)
            p2 = (bx, by)
        _draw_arrow(draw, p1, p2, "#475569", width=3, dashed=False)

    # DAG Backtracking dashed arrow (from KC_SEARCH_FILTER back to KC_ARRAY_RENDER)
    sx, sy, sw, sh, *_ = nodes["SRC_FLT"]
    rx, ry, rw, rh, *_ = nodes["ARR_RND"]
    draw.line([(sx, sy + sh // 2), (sx, sy + sh // 2 + 65)], fill="#DC2626", width=3)
    draw.line([(sx, sy + sh // 2 + 65), (rx, ry + rh // 2 + 65)], fill="#DC2626", width=3)
    _draw_arrow(draw, (rx, ry + rh // 2 + 65), (rx, ry + rh // 2), "#DC2626", width=3, dashed=True)
    draw.text(((sx + rx) // 2, sy + sh // 2 + 92), "DAG Backtracking (повернення до пререквізиту при P(L) < 0.85)", fill="#DC2626", font=f_mod, anchor="mm")

    # Draw nodes on top
    for _, (x, y, w, h, code, label, fill, border) in nodes.items():
        x0, y0, x1, y1 = x - w // 2, y - h // 2, x + w // 2, y + h // 2
        draw.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=fill, outline=border, width=3)
        draw.text((x, y - 14), code, fill="#0F172A", font=f_node, anchor="mm")
        draw.text((x, y + 18), label, fill="#334155", font=f_sub, anchor="mm")

    # Legend at bottom
    ly = H - 85
    draw.line([(80, ly - 35), (W - 80, ly - 35)], fill="#E2E8F0", width=2)
    _draw_arrow(draw, (120, ly), (200, ly), "#475569", width=3, dashed=False)
    draw.text((220, ly), "Прямий перехід за пререквізитом (P(L) >= 0.85)", fill="#1E293B", font=f_leg, anchor="lm")
    _draw_arrow(draw, (780, ly), (860, ly), "#DC2626", width=3, dashed=True)
    draw.text((880, ly), "Тактичний ремедіаційний відступ (DAG Backtracking)", fill="#DC2626", font=f_leg, anchor="lm")

    out_path = os.path.join(OUT_DIR, "fig_b1_skill_dag.png")
    img.save(out_path, dpi=(300, 300))
    print("Saved:", out_path)


def generate_experiment_chart():
    W, H = 1800, 1020
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    f_title = _load_font(28, bold=True)
    f_panel = _load_font(24, bold=True)
    f_axis = _load_font(20, bold=False)
    f_val = _load_font(20, bold=True)
    f_leg = _load_font(21, bold=False)
    f_note = _load_font(21, bold=True)

    draw.text(
        (W // 2, 38),
        "Розподіл учнів за рівнями алгоритмічної компетентності (КГ n=56, ЕГ n=56)",
        fill="#0F172A",
        font=f_title,
        anchor="mm",
    )
    draw.line([(70, 72), (W - 70, 72)], fill="#CBD5E1", width=2)

    levels = ["Початковий", "Середній", "Достатній", "Високий"]
    panels = [
        ("Констатувальний етап (вихідний зріз, χ² = 0.18)", 110, [25.0, 42.9, 23.2, 8.9], [26.8, 41.1, 25.0, 7.1]),
        ("Контрольний етап (підсумковий зріз, χ² = 11.42)", 960, [16.1, 41.1, 28.6, 14.2], [3.6, 26.8, 42.8, 26.8]),
    ]

    pw, ph = 730, 560
    y_base = 730
    y_top = y_base - ph
    max_pct = 50.0

    for title, x_left, kg_vals, eg_vals in panels:
        draw.text((x_left + pw // 2, 120), title, fill="#1E293B", font=f_panel, anchor="mm")

        # Grid lines
        for pct in range(0, 51, 10):
            y = y_base - int((pct / max_pct) * ph)
            draw.line([(x_left + 50, y), (x_left + pw, y)], fill="#E2E8F0" if pct > 0 else "#475569", width=1 if pct > 0 else 2)
            draw.text((x_left + 38, y), f"{pct}%", fill="#475569", font=f_axis, anchor="rm")

        draw.line([(x_left + 50, y_top), (x_left + 50, y_base)], fill="#475569", width=2)

        group_w = (pw - 70) / 4.0
        bar_w = 54
        for idx, lvl in enumerate(levels):
            cx = x_left + 65 + group_w * (idx + 0.5)
            # KG bar
            h_kg = int((kg_vals[idx] / max_pct) * ph)
            draw.rectangle([cx - bar_w - 6, y_base - h_kg, cx - 6, y_base], fill="#94A3B8", outline="#475569", width=2)
            draw.text((cx - bar_w // 2 - 6, y_base - h_kg - 16), f"{kg_vals[idx]:.1f}%", fill="#334155", font=f_val, anchor="mm")

            # EG bar
            h_eg = int((eg_vals[idx] / max_pct) * ph)
            draw.rectangle([cx + 6, y_base - h_eg, cx + bar_w + 6, y_base], fill="#2563EB", outline="#1D4ED8", width=2)
            draw.text((cx + bar_w // 2 + 6, y_base - h_eg - 16), f"{eg_vals[idx]:.1f}%", fill="#1E3A8A", font=f_val, anchor="mm")

            draw.text((cx, y_base + 28), lvl, fill="#0F172A", font=f_axis, anchor="mm")

    # Legend + Summary Box
    ly = 830
    draw.rectangle([160, ly - 16, 200, ly + 16], fill="#94A3B8", outline="#475569", width=2)
    draw.text((216, ly), "Контрольна група (КГ, традиційне навчання)", fill="#1E293B", font=f_leg, anchor="lm")

    draw.rectangle([960, ly - 16, 1000, ly + 16], fill="#2563EB", outline="#1D4ED8", width=2)
    draw.text((1016, ly), "Експериментальна група (ЕГ, Smart-BKT-Chain)", fill="#1E293B", font=f_leg, anchor="lm")

    draw.rounded_rectangle([160, 890, W - 160, 965], radius=10, fill="#EFF6FF", outline="#93C5FD", width=2)
    draw.text(
        (W // 2, 927),
        "Достатній + Високий рівні на контрольному етапі: 69.6% (ЕГ) проти 42.8% (КГ) | t = 5.84 > 1.98, d = 1.10",
        fill="#1E3A8A",
        font=f_note,
        anchor="mm",
    )

    out_path = os.path.join(OUT_DIR, "fig_b2_experiment_chart.png")
    img.save(out_path, dpi=(300, 300))
    print("Saved:", out_path)


if __name__ == "__main__":
    generate_skill_dag()
    generate_experiment_chart()
