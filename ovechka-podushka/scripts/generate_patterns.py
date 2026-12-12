#!/usr/bin/env python3
"""
Генератор точных векторных PDF-выкроек A4 (масштаб 1:1) для овечки из букле и фетра.
Создаёт 4 размера:
  - XS (8 см):  игольница / ёлочная игрушка / брелок (1 лист A4)
  - S  (18 см): мини-игрушка / обнимашка (2 листа A4, туловище целиком без склейки)
  - M  (34 см): классическая детская подушка (6 листов A4: 2×2 туловище + 2 листа деталей)
  - L  (46 см): большая интерьерная подушка (9 листов A4: 3×2 туловище + 3 листа деталей)

Запуск: /usr/bin/python3 scripts/generate_patterns.py
"""

import json
import math
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "assets", "patterns")
os.makedirs(OUT_DIR, exist_ok=True)

FONT_REGULAR_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
pdfmetrics.registerFont(TTFont("DejaVu", FONT_REGULAR_PATH))
pdfmetrics.registerFont(TTFont("DejaVuBold", FONT_BOLD_PATH))

PAGE_W, PAGE_H = A4  # 210 × 297 мм
MARGIN = 12 * mm
TILE_W = PAGE_W - 2 * MARGIN  # 186 мм
TILE_H = PAGE_H - 2 * MARGIN  # 273 мм

COL_INK = colors.HexColor("#2B2623")
COL_MUTED = colors.HexColor("#6E655F")
COL_GRID = colors.HexColor("#E8E1D9")
COL_SEAM = colors.HexColor("#4B4540")
COL_FELT_FILL = colors.HexColor("#F1EFEA")
COL_PINK_FILL = colors.HexColor("#FBEBED")
COL_ACCENT = colors.HexColor("#C76D82")
COL_TILE_FRAME = colors.HexColor("#B5AAA0")


# ============================================================================
# Каноническая геометрия овечки (высота туловища = 100 ед.)
# ============================================================================

BODY_LOBES = [
    (0.0, 17.5, 17.5),     # 0: верхняя макушка (y_min = 0)
    (21.5, 24.5, 15.8),    # 1: правый верхний
    (31.8, 44.5, 16.0),    # 2: правый боковой (x_max = 47.8)
    (26.5, 65.5, 15.5),    # 3: правый нижний
    (14.8, 84.8, 15.2),    # 4: правая ножка (y_max = 100)
    (-14.8, 84.8, 15.2),   # 5: левая ножка (y_max = 100)
    (-26.5, 65.5, 15.5),   # 6: левый нижний
    (-31.8, 44.5, 16.0),   # 7: левый боковой (x_min = -47.8)
    (-21.5, 24.5, 15.8),   # 8: левый верхний
]


def circle_intersections(c1, c2):
    x1, y1, r1 = c1
    x2, y2, r2 = c2
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    if d < 1e-9 or d > r1 + r2:
        raise ValueError(f"Окружности не пересекаются: {c1}, {c2}, d={d}")
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    xm = x1 + a * dx / d
    ym = y1 + a * dy / d
    rx = -dy * (h / d)
    ry = dx * (h / d)
    return (xm + rx, ym + ry), (xm - rx, ym - ry)


def build_cloud_polygon(scale_mm, extra_radius_mm=0.0, arc_steps=26):
    """Гладкий 9-лепестковый контур туловища с точными стыками дуг."""
    circles = [
        (cx * scale_mm, cy * scale_mm, r * scale_mm + extra_radius_mm)
        for (cx, cy, r) in BODY_LOBES
    ]
    n = len(circles)
    center_x, center_y = 0.0, 50.0 * scale_mm
    valleys = []
    for i in range(n):
        p1, p2 = circle_intersections(circles[i], circles[(i + 1) % n])
        d1 = math.hypot(p1[0] - center_x, p1[1] - center_y)
        d2 = math.hypot(p2[0] - center_x, p2[1] - center_y)
        valleys.append(p1 if d1 >= d2 else p2)

    pts = []
    for i in range(n):
        cx, cy, r = circles[i]
        p_start = valleys[(i - 1) % n]
        p_end = valleys[i]
        a1 = math.atan2(p_start[1] - cy, p_start[0] - cx)
        a2 = math.atan2(p_end[1] - cy, p_end[0] - cx)
        while a2 <= a1:
            a2 += 2 * math.pi
        for k in range(arc_steps):
            t = k / arc_steps
            ang = a1 + (a2 - a1) * t
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def build_muzzle_polygon(scale_mm, steps=64):
    """Мордочка (1 дет., серый фетр). Ширина 34.5 ед., высота 40 ед."""
    w = 34.5 * scale_mm
    h = 40.0 * scale_mm
    pts = []
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        ca = math.cos(ang)
        sa = math.sin(ang)
        if sa < 0:
            sx = math.copysign(abs(ca) ** 0.78, ca) * (w * 0.50)
            sy = math.copysign(abs(sa) ** 0.80, sa) * (h * 0.44)
        else:
            taper = 1.0 - 0.14 * (sa ** 1.4)
            sx = math.copysign(abs(ca) ** 0.90, ca) * (w * 0.50) * taper
            sy = math.copysign(abs(sa) ** 0.92, sa) * (h * 0.56)
        pts.append((sx, sy + h * 0.44))
    return pts, w, h


def build_ear_polygon(scale_mm, steps=60):
    """Ушко (4 дет. — 2 пары, серый фетр). Длина 28 ед., высота 15.2 ед."""
    length = 28.0 * scale_mm
    half_h = 7.6 * scale_mm
    pts = []
    for i in range(steps):
        ang = 2 * math.pi * i / steps
        u = 0.5 * (1.0 - math.cos(ang))
        x = u * length
        profile = math.sin(ang) * (0.42 + 0.72 * (u ** 0.65))
        y = profile * half_h * 0.96
        pts.append((x, y))
    return pts, length, half_h * 2


def chaikin_smooth(pts, iterations=2):
    """Сглаживание углов полигона методом Чайкина для мягкого контура крыльев бантика."""
    cur = list(pts)
    for _ in range(iterations):
        nxt = []
        n = len(cur)
        for i in range(n):
            p0 = cur[i]
            p1 = cur[(i + 1) % n]
            nxt.append((0.75 * p0[0] + 0.25 * p1[0], 0.75 * p0[1] + 0.25 * p1[1]))
            nxt.append((0.25 * p0[0] + 0.75 * p1[0], 0.25 * p0[1] + 0.75 * p1[1]))
        cur = nxt
    return cur


def build_bow_felt_polygon(scale_mm):
    """Плавный фигурный бантик (для фетра) + размеры прямоугольников (для ткани)."""
    w = 27.0 * scale_mm
    h = 13.5 * scale_mm
    hw, hh = w / 2, h / 2
    neck_x = w * 0.09
    neck_y = h * 0.22
    raw_wings = [
        (0, -neck_y),
        (neck_x, -neck_y),
        (hw * 0.60, -hh * 0.98),
        (hw * 0.96, -hh * 0.94),
        (hw * 1.00, 0),
        (hw * 0.96, hh * 0.94),
        (hw * 0.60, hh * 0.98),
        (neck_x, neck_y),
        (0, neck_y),
        (-neck_x, neck_y),
        (-hw * 0.60, hh * 0.98),
        (-hw * 0.96, hh * 0.94),
        (-hw * 1.00, 0),
        (-hw * 0.96, -hh * 0.94),
        (-hw * 0.60, -hh * 0.98),
        (-neck_x, -neck_y),
    ]
    wings = chaikin_smooth(raw_wings, iterations=2)

    tw = 22.5 * scale_mm
    th = 11.2 * scale_mm
    tails = [
        (0, -th * 0.22),
        (tw * 0.14, -th * 0.16),
        (tw * 0.50, th * 0.62),
        (tw * 0.35, th * 0.54),
        (tw * 0.27, th * 0.95),
        (0, th * 0.22),
        (-tw * 0.27, th * 0.95),
        (-tw * 0.35, th * 0.54),
        (-tw * 0.50, th * 0.62),
        (-tw * 0.14, -th * 0.16),
    ]
    knot_w = 4.0 * scale_mm
    knot_h = 8.6 * scale_mm
    return wings, tails, (w, h), (knot_w, knot_h)


# ============================================================================
# Конфигурация 4 размеров
# ============================================================================

SIZES = [
    {
        "id": "XS",
        "filename": "ovechka-XS-8cm-A4.pdf",
        "title": "XS · 8 см (игольница / ёлочная игрушка)",
        "height_cm": 8.0,
        "width_cm": 7.6,
        "seam_mm": 5.0,
        "footer_seam": "Фетр: по пунктиру (0 мм) · Ткань: по сплошной (+5 мм)",
        "body_tiles": (1, 1),
    },
    {
        "id": "S",
        "filename": "ovechka-S-18cm-A4.pdf",
        "title": "S · 18 см (мини-игрушка / обнимашка)",
        "height_cm": 18.0,
        "width_cm": 17.2,
        "seam_mm": 7.0,
        "footer_seam": "Припуски туловища: 7 мм (включены в сплошную линию)",
        "body_tiles": (1, 1),
    },
    {
        "id": "M",
        "filename": "ovechka-M-34cm-A4.pdf",
        "title": "M · 34 см (классическая детская подушка)",
        "height_cm": 34.0,
        "width_cm": 32.5,
        "seam_mm": 10.0,
        "footer_seam": "Припуски туловища: 10 мм (включены в сплошную линию)",
        "body_tiles": (2, 2),
    },
    {
        "id": "L",
        "filename": "ovechka-L-46cm-A4.pdf",
        "title": "L · 46 см (большая интерьерная подушка)",
        "height_cm": 46.0,
        "width_cm": 44.0,
        "seam_mm": 10.0,
        "footer_seam": "Припуски туловища: 10 мм (включены в сплошную линию)",
        "body_tiles": (3, 2),
    },
]


# ============================================================================
# Функции отрисовки
# ============================================================================

def draw_polygon_pt(c, pts_mm, origin_x_pt, origin_y_pt, fill=0, stroke=1):
    p = c.beginPath()
    for idx, (x_m, y_m) in enumerate(pts_mm):
        x_pt = origin_x_pt + x_m * mm
        y_pt = origin_y_pt - y_m * mm
        if idx == 0:
            p.moveTo(x_pt, y_pt)
        else:
            p.lineTo(x_pt, y_pt)
    p.close()
    c.drawPath(p, stroke=stroke, fill=fill)


def draw_page_header(c, cfg, page_num, total_pages, sheet_label):
    c.saveState()
    c.setFont("DejaVuBold", 9.0)
    c.setFillColor(COL_INK)
    c.drawString(MARGIN, PAGE_H - 8.5 * mm, f"Овечка · {cfg['title']}")
    c.setFont("DejaVu", 8.0)
    c.setFillColor(COL_MUTED)
    c.drawRightString(PAGE_W - MARGIN, PAGE_H - 8.5 * mm, f"{sheet_label} · Стр. {page_num}/{total_pages}")

    c.setFont("DejaVu", 7.4)
    c.drawString(MARGIN, 6.2 * mm, f"{cfg['footer_seam']}  |  Печать 100% (A4, без масштабирования)")
    c.drawRightString(PAGE_W - MARGIN, 6.2 * mm, "v1.1.0 · Уютная мастерская")
    c.restoreState()


def draw_grid_bg(c):
    c.saveState()
    c.setStrokeColor(COL_GRID)
    c.setLineWidth(0.28)
    x = MARGIN
    while x <= MARGIN + TILE_W + 0.1:
        c.line(x, MARGIN, x, MARGIN + TILE_H)
        x += 10 * mm
    y = MARGIN
    while y <= MARGIN + TILE_H + 0.1:
        c.line(MARGIN, y, MARGIN + TILE_W, y)
        y += 10 * mm
    c.setStrokeColor(COL_TILE_FRAME)
    c.setLineWidth(0.5)
    c.rect(MARGIN, MARGIN, TILE_W, TILE_H, stroke=1, fill=0)
    c.restoreState()


def draw_calibration_square(c, x_pt, y_pt):
    sq = 50 * mm
    c.saveState()
    c.setStrokeColor(COL_ACCENT)
    c.setFillColor(COL_PINK_FILL)
    c.setLineWidth(1.0)
    c.rect(x_pt, y_pt, sq, sq, stroke=1, fill=1)
    c.setStrokeColor(colors.HexColor("#E8C8D0"))
    c.setLineWidth(0.4)
    for k in range(1, 5):
        c.line(x_pt + k * 10 * mm, y_pt, x_pt + k * 10 * mm, y_pt + sq)
        c.line(x_pt, y_pt + k * 10 * mm, x_pt + sq, y_pt + k * 10 * mm)
    c.setFillColor(COL_INK)
    c.setFont("DejaVuBold", 8.2)
    c.drawCentredString(x_pt + sq / 2, y_pt + sq / 2 + 4 * mm, "КОНТРОЛЬНЫЙ")
    c.drawCentredString(x_pt + sq / 2, y_pt + sq / 2 - 1 * mm, "КВАДРАТ")
    c.setFont("DejaVuBold", 10)
    c.setFillColor(COL_ACCENT)
    c.drawCentredString(x_pt + sq / 2, y_pt + sq / 2 - 8.5 * mm, "5 × 5 см")
    c.setFont("DejaVu", 6.8)
    c.setFillColor(COL_MUTED)
    c.drawCentredString(x_pt + sq / 2, y_pt + 4 * mm, "Проверьте линейкой!")
    c.restoreState()


def draw_tile_frame(c, col, row, cols, rows):
    c.saveState()
    c.setStrokeColor(COL_TILE_FRAME)
    c.setLineWidth(0.6)
    c.setDash(4, 3)
    c.rect(MARGIN, MARGIN, TILE_W, TILE_H, stroke=1, fill=0)
    c.setDash()

    mark = 4 * mm
    c.setStrokeColor(COL_INK)
    c.setLineWidth(0.8)
    for cx in (MARGIN, MARGIN + TILE_W):
        for cy in (MARGIN, MARGIN + TILE_H):
            c.line(cx - mark, cy, cx + mark, cy)
            c.line(cx, cy - mark, cx, cy + mark)

    row_letter = chr(ord("A") + row)
    code = f"{row_letter}{col + 1}"
    c.setFont("DejaVuBold", 13)
    c.setFillColor(COL_ACCENT)
    c.drawString(MARGIN + 4 * mm, MARGIN + TILE_H - 9 * mm, f"Лист {code}")

    c.setFont("DejaVu", 7.4)
    c.setFillColor(COL_MUTED)
    if col < cols - 1:
        next_code = f"{row_letter}{col + 2}"
        c.saveState()
        c.translate(MARGIN + TILE_W - 2.5 * mm, MARGIN + TILE_H / 2)
        c.rotate(90)
        c.drawCentredString(0, 0, f"▲ Склеить с листом {next_code} ▲")
        c.restoreState()
    if col > 0:
        prev_code = f"{row_letter}{col}"
        c.saveState()
        c.translate(MARGIN + 4.5 * mm, MARGIN + TILE_H / 2)
        c.rotate(90)
        c.drawCentredString(0, 0, f"▼ Стык с листом {prev_code} ▼")
        c.restoreState()
    if row < rows - 1:
        below_code = f"{chr(ord('A') + row + 1)}{col + 1}"
        c.drawCentredString(MARGIN + TILE_W / 2, MARGIN + 2.5 * mm, f"▼ Склеить с листом {below_code} ▼")
    if row > 0:
        above_code = f"{chr(ord('A') + row - 1)}{col + 1}"
        c.drawCentredString(MARGIN + TILE_W / 2, MARGIN + TILE_H - 4.5 * mm, f"▲ Стык с листом {above_code} ▲")

    c.restoreState()


def draw_eyes_group(c, scale_mm, cx_pt, cy_pt, rotated=False):
    r_outer = 10.6 * scale_mm * mm
    r_white = 8.6 * scale_mm * mm
    r_pupil = 4.5 * scale_mm * mm
    r_glint = max(0.85 * mm, 0.90 * scale_mm * mm)
    offset = 9.8 * scale_mm * mm

    c.saveState()
    c.translate(cx_pt, cy_pt)
    if rotated:
        c.rotate(90)

    c.setFillColor(COL_FELT_FILL)
    c.setStrokeColor(COL_INK)
    c.setLineWidth(1.1)
    c.circle(-offset, 0, r_outer, stroke=1, fill=1)
    c.circle(offset, 0, r_outer, stroke=1, fill=1)
    c.setStrokeColor(COL_FELT_FILL)
    c.circle(-offset, 0, r_outer - 0.6, stroke=0, fill=1)
    c.circle(offset, 0, r_outer - 0.6, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.setStrokeColor(COL_INK)
    c.setLineWidth(0.9)
    c.circle(-offset, 0, r_white, stroke=1, fill=1)
    c.circle(offset, 0, r_white, stroke=1, fill=1)

    px_shift = 1.6 * scale_mm * mm
    py_shift = -0.7 * scale_mm * mm
    c.setFillColor(COL_INK)
    c.circle(-offset + px_shift, py_shift, r_pupil, stroke=0, fill=1)
    c.circle(offset - px_shift, py_shift, r_pupil, stroke=0, fill=1)

    c.setFillColor(colors.white)
    c.circle(-offset + px_shift - r_pupil * 0.30, py_shift + r_pupil * 0.30, r_glint, stroke=0, fill=1)
    c.circle(offset - px_shift - r_pupil * 0.30, py_shift + r_pupil * 0.30, r_glint, stroke=0, fill=1)

    c.setFillColor(COL_INK)
    label_y = -r_outer - 5.5 * mm
    c.setFont("DejaVuBold", 8.2)
    c.drawCentredString(0, label_y, "ГЛАЗА (фетр, без припусков)")
    c.setFont("DejaVu", 7.2)
    c.setFillColor(COL_MUTED)
    d_out_cm = (2 * 10.6 * scale_mm) / 10.0
    d_w_cm = (2 * 8.6 * scale_mm) / 10.0
    d_p_cm = (2 * 4.5 * scale_mm) / 10.0
    c.drawCentredString(
        0,
        label_y - 3.8 * mm,
        f"Подложка серая 1 дет. (Ø {d_out_cm:.1f} см) · Белок 2 дет. (Ø {d_w_cm:.1f} см) · Зрачок 2 дет. (Ø {d_p_cm:.1f} см)",
    )
    c.restoreState()


def draw_muzzle_piece(c, scale_mm, cx_pt, top_y_pt):
    pts, w_mm, h_mm = build_muzzle_polygon(scale_mm)
    c.saveState()
    c.setFillColor(COL_FELT_FILL)
    c.setStrokeColor(COL_INK)
    c.setLineWidth(1.1)
    draw_polygon_pt(c, pts, cx_pt, top_y_pt, fill=1, stroke=1)

    c.setStrokeColor(COL_INK)
    c.setLineWidth(max(0.9, 0.35 * scale_mm))
    stem_x = cx_pt
    stem_bot_y = top_y_pt - (h_mm - 0.5) * mm
    fork_y = top_y_pt - (h_mm * 0.72) * mm
    branch_dx = (w_mm * 0.16) * mm
    branch_dy = (h_mm * 0.10) * mm
    c.line(stem_x, stem_bot_y, stem_x, fork_y)
    c.line(stem_x, fork_y, stem_x - branch_dx, fork_y + branch_dy)
    c.line(stem_x, fork_y, stem_x + branch_dx, fork_y + branch_dy)

    if h_mm >= 55:
        c.setFillColor(COL_INK)
        c.setFont("DejaVuBold", 9.5)
        c.drawCentredString(cx_pt, top_y_pt - h_mm * 0.34 * mm, "МОРДОЧКА")
        c.setFont("DejaVu", 8.0)
        c.setFillColor(COL_MUTED)
        c.drawCentredString(cx_pt, top_y_pt - h_mm * 0.43 * mm, "1 дет. · серый фетр")
        c.drawCentredString(cx_pt, top_y_pt - h_mm * 0.51 * mm, f"{w_mm/10:.1f} × {h_mm/10:.1f} см (без припусков)")
    else:
        c.setFillColor(COL_INK)
        c.setFont("DejaVuBold", 8.0)
        c.drawCentredString(cx_pt, top_y_pt - h_mm * mm - 4.8 * mm, "МОРДОЧКА (1 дет., серый фетр)")
        c.setFont("DejaVu", 7.2)
        c.setFillColor(COL_MUTED)
        c.drawCentredString(cx_pt, top_y_pt - h_mm * mm - 8.4 * mm, f"{w_mm/10:.1f} × {h_mm/10:.1f} см (без припусков)")
    c.restoreState()


def draw_ear_piece(c, scale_mm, left_x_pt, cy_pt):
    pts, length_mm, height_mm = build_ear_polygon(scale_mm)
    inner_pts = [(x * 0.84 + length_mm * 0.08, y * 0.78) for (x, y) in pts]
    c.saveState()
    c.setFillColor(COL_FELT_FILL)
    c.setStrokeColor(COL_INK)
    c.setLineWidth(1.1)
    draw_polygon_pt(c, pts, left_x_pt, cy_pt, fill=1, stroke=1)

    c.setStrokeColor(colors.white)
    c.setLineWidth(1.15)
    c.setDash(3.2, 2.5)
    draw_polygon_pt(c, inner_pts, left_x_pt, cy_pt, fill=0, stroke=1)
    c.setDash()

    c.setStrokeColor(COL_ACCENT)
    c.setLineWidth(1.1)
    c.line(left_x_pt, cy_pt - 2.8 * mm, left_x_pt, cy_pt + 2.8 * mm)

    c.setFillColor(COL_INK)
    c.setFont("DejaVuBold", 8.2)
    cx = left_x_pt + (length_mm * mm) / 2
    by = cy_pt - (height_mm * mm) / 2 - 5.2 * mm
    c.drawCentredString(cx, by, "УШКО (4 дет. — 2 пары, серый фетр)")
    c.setFont("DejaVu", 7.2)
    c.setFillColor(COL_MUTED)
    c.drawCentredString(cx, by - 3.8 * mm, f"{length_mm/10:.1f} × {height_mm/10:.1f} см · белая строчка по пунктиру")
    c.restoreState()


def draw_bow_piece(c, scale_mm, cx_pt, cy_pt):
    wings, tails, (bw, bh), (kw, kh) = build_bow_felt_polygon(scale_mm)
    c.saveState()
    c.setFillColor(COL_PINK_FILL)
    c.setStrokeColor(COL_INK)
    c.setLineWidth(1.0)
    draw_polygon_pt(c, tails, cx_pt, cy_pt - bh * 0.24 * mm, fill=1, stroke=1)
    draw_polygon_pt(c, wings, cx_pt, cy_pt, fill=1, stroke=1)
    c.rect(cx_pt - (kw * mm) / 2, cy_pt - (kh * mm) / 2, kw * mm, kh * mm, stroke=1, fill=1)

    c.setFillColor(COL_INK)
    c.setFont("DejaVuBold", 8.2)
    by = cy_pt - (bh * 0.96) * mm - 6.0 * mm
    c.drawCentredString(cx_pt, by, "БАНТИК (розовый фетр или ткань)")
    c.setFont("DejaVu", 7.2)
    c.setFillColor(COL_MUTED)
    rect_w = (bw * 2.1 + 14) / 10.0
    rect_h = (bh * 1.15 + 14) / 10.0
    c.drawCentredString(
        cx_pt,
        by - 3.8 * mm,
        f"Готовый: {bw/10:.1f} × {bh/10:.1f} см · Из ткани: прямоуг. {rect_w:.1f} × {rect_h:.1f} см + перемычка",
    )
    c.restoreState()


def draw_body_centered_in_tile(c, cfg, scale_mm, col, row, cols, rows):
    seam_mm = cfg["seam_mm"]
    stitch_pts = build_cloud_polygon(scale_mm, extra_radius_mm=0.0)
    cut_pts = build_cloud_polygon(scale_mm, extra_radius_mm=seam_mm)

    canvas_w = cols * TILE_W
    canvas_h = rows * TILE_H
    body_h_pt = 100.0 * scale_mm * mm
    origin_x_global = canvas_w / 2.0
    origin_y_global_from_top = (canvas_h - body_h_pt) / 2.0

    tile_left_global = col * TILE_W
    tile_top_global = row * TILE_H
    origin_x_pt = MARGIN + (origin_x_global - tile_left_global)
    origin_y_pt = (MARGIN + TILE_H) - (origin_y_global_from_top - tile_top_global)

    c.saveState()
    clip = c.beginPath()
    clip.rect(MARGIN, MARGIN, TILE_W, TILE_H)
    c.clipPath(clip, stroke=0, fill=0)

    # Сетка 1 см
    c.setStrokeColor(COL_GRID)
    c.setLineWidth(0.3)
    x = MARGIN
    while x <= MARGIN + TILE_W + 0.1:
        c.line(x, MARGIN, x, MARGIN + TILE_H)
        x += 10 * mm
    y = MARGIN
    while y <= MARGIN + TILE_H + 0.1:
        c.line(MARGIN, y, MARGIN + TILE_W, y)
        y += 10 * mm

    c.setFillColor(colors.white)
    c.setStrokeColor(COL_INK)
    c.setLineWidth(1.4)
    draw_polygon_pt(c, cut_pts, origin_x_pt, origin_y_pt, fill=1, stroke=1)

    c.setStrokeColor(COL_SEAM)
    c.setLineWidth(0.95)
    c.setDash(5, 3.5)
    draw_polygon_pt(c, stitch_pts, origin_x_pt, origin_y_pt, fill=0, stroke=1)
    c.setDash()

    c.setStrokeColor(colors.HexColor("#CBBFB6"))
    c.setLineWidth(0.55)
    c.setDash(2, 3)
    c.line(origin_x_pt, origin_y_pt - 8 * scale_mm * mm, origin_x_pt, origin_y_pt - 84 * scale_mm * mm)
    c.setDash()

    center_y_pt = origin_y_pt - 47 * scale_mm * mm
    c.setFillColor(COL_INK)
    c.setFont("DejaVuBold", 14 if cfg["height_cm"] >= 30 else 11)
    c.drawCentredString(origin_x_pt, center_y_pt + 7 * mm, "ТУЛОВИЩЕ")
    c.setFont("DejaVu", 9.5 if cfg["height_cm"] >= 30 else 8.2)
    c.setFillColor(COL_MUTED)
    c.drawCentredString(origin_x_pt, center_y_pt + 1 * mm, "2 детали · молочное букле (или фетр)")
    c.drawCentredString(
        origin_x_pt,
        center_y_pt - 4.5 * mm,
        f"Готовый размер: {cfg['height_cm']:.0f} × {cfg['width_cm']:.1f} см · Припуск: {seam_mm:.0f} мм",
    )
    c.setFont("DejaVu", 7.8)
    c.setFillColor(COL_ACCENT)
    c.drawCentredString(origin_x_pt, center_y_pt - 10.5 * mm, "Сплошная — линия кроя  |  Пунктир — линия шва")
    c.setFont("DejaVu", 7.2)
    c.drawCentredString(origin_x_pt, origin_y_pt - 81 * scale_mm * mm, "↕ Оставить отверстие 4–7 см внизу сбоку для выворачивания")
    c.restoreState()

    if cols * rows > 1:
        draw_tile_frame(c, col, row, cols, rows)
    else:
        c.saveState()
        c.setStrokeColor(COL_TILE_FRAME)
        c.setLineWidth(0.5)
        c.rect(MARGIN, MARGIN, TILE_W, TILE_H, stroke=1, fill=0)
        c.restoreState()


def generate_pdf(cfg):
    scale_mm = (cfg["height_cm"] * 10.0) / 100.0
    out_path = os.path.join(OUT_DIR, cfg["filename"])
    c = canvas.Canvas(out_path, pagesize=A4)
    c.setTitle(f"Выкройка: Овечка из букле и фетра — {cfg['title']}")
    c.setAuthor("Уютная мастерская")

    cols, rows = cfg["body_tiles"]

    if cfg["id"] == "XS":
        total_pages = 1
        draw_page_header(c, cfg, 1, total_pages, "Полный комплект (без склейки)")
        draw_grid_bg(c)

        stitch_pts = build_cloud_polygon(scale_mm, 0.0)
        cut_pts = build_cloud_polygon(scale_mm, cfg["seam_mm"])
        bx = MARGIN + 55 * mm
        by = PAGE_H - MARGIN - 16 * mm

        c.setFillColor(colors.white)
        c.setStrokeColor(COL_INK)
        c.setLineWidth(1.3)
        draw_polygon_pt(c, cut_pts, bx, by, fill=1, stroke=1)
        c.setStrokeColor(COL_SEAM)
        c.setLineWidth(0.9)
        c.setDash(4, 2.5)
        draw_polygon_pt(c, stitch_pts, bx, by, fill=0, stroke=1)
        c.setDash()

        c.setFillColor(COL_INK)
        c.setFont("DejaVuBold", 8.5)
        c.drawCentredString(bx, by - 36 * mm, "ТУЛОВИЩЕ")
        c.setFont("DejaVu", 7.2)
        c.setFillColor(COL_MUTED)
        c.drawCentredString(bx, by - 41 * mm, "2 дет. · 8 × 7,6 см")
        c.drawCentredString(bx, by - 45.5 * mm, "Пунктир: фетр (0 мм)")
        c.drawCentredString(bx, by - 49.5 * mm, "Сплошная: ткань (+5 мм)")

        c.setStrokeColor(COL_ACCENT)
        c.setLineWidth(1.0)
        c.setDash(2, 2)
        c.ellipse(bx - 3 * mm, by + 3 * mm, bx + 3 * mm, by + 13 * mm, stroke=1, fill=0)
        c.setDash()
        c.setFont("DejaVu", 7.0)
        c.setFillColor(COL_ACCENT)
        c.drawString(bx + 5 * mm, by + 7 * mm, "← петелька 12 см (если на ёлку)")

        draw_calibration_square(c, PAGE_W - MARGIN - 58 * mm, PAGE_H - MARGIN - 62 * mm)

        ix = PAGE_W - MARGIN - 66 * mm
        iy = PAGE_H - MARGIN - 75 * mm
        c.setFillColor(COL_INK)
        c.setFont("DejaVuBold", 8.5)
        c.drawString(ix, iy, "2 варианта использования XS:")
        c.setFont("DejaVu", 7.5)
        c.setFillColor(COL_MUTED)
        c.drawString(ix, iy - 5 * mm, "• Игольница: плотная набивка +")
        c.drawString(ix, iy - 9 * mm, "  1 ч. л. риса/гранулята в ножки.")
        c.drawString(ix, iy - 14 * mm, "• На ёлку / брелок: вшейте в")
        c.drawString(ix, iy - 18 * mm, "  макушку петельку 12 см.")

        draw_eyes_group(c, scale_mm, MARGIN + 55 * mm, PAGE_H - MARGIN - 136 * mm)
        draw_muzzle_piece(c, scale_mm, PAGE_W - MARGIN - 55 * mm, PAGE_H - MARGIN - 120 * mm)
        draw_ear_piece(c, scale_mm, MARGIN + 43 * mm, PAGE_H - MARGIN - 198 * mm)
        draw_bow_piece(c, scale_mm, PAGE_W - MARGIN - 55 * mm, PAGE_H - MARGIN - 198 * mm)

        c.setFont("DejaVu", 7.5)
        c.setFillColor(COL_MUTED)
        c.drawCentredString(
            PAGE_W / 2,
            MARGIN + 18 * mm,
            "Совет для размера 8 см: сшивайте мягкий фетр 1–1,2 мм вручную петельным швом или швом «назад иголку».",
        )
        c.drawCentredString(
            PAGE_W / 2,
            MARGIN + 12 * mm,
            "Глаза и мордочку пришейте мелкими стежками мулине в 1 сложение или закрепите текстильным клеем.",
        )
        c.showPage()
        c.save()
        return total_pages

    # Размеры S, M, L
    detail_pages = {"S": 1, "M": 2, "L": 3}[cfg["id"]]
    total_pages = cols * rows + detail_pages
    page_num = 1

    for r in range(rows):
        for col in range(cols):
            row_letter = chr(ord("A") + r)
            sheet_label = (
                "Туловище (без склейки)"
                if cols * rows == 1
                else f"Туловище · лист {row_letter}{col + 1} ({cols}×{rows})"
            )
            draw_page_header(c, cfg, page_num, total_pages, sheet_label)
            draw_body_centered_in_tile(c, cfg, scale_mm, col, r, cols, rows)
            if r == 0 and col == 0 and cols * rows > 1:
                draw_calibration_square(c, MARGIN + 6 * mm, PAGE_H - MARGIN - 64 * mm)
            c.showPage()
            page_num += 1

    if cfg["id"] == "S":
        draw_page_header(c, cfg, page_num, total_pages, "Детали: мордочка, глаза, ушки, бантик")
        draw_grid_bg(c)
        draw_muzzle_piece(c, scale_mm, MARGIN + 54 * mm, PAGE_H - MARGIN - 22 * mm)
        draw_eyes_group(c, scale_mm, PAGE_W - MARGIN - 54 * mm, PAGE_H - MARGIN - 58 * mm)
        draw_ear_piece(c, scale_mm, MARGIN + 26 * mm, PAGE_H - MARGIN - 152 * mm)
        draw_bow_piece(c, scale_mm, PAGE_W - MARGIN - 54 * mm, PAGE_H - MARGIN - 152 * mm)
        draw_calibration_square(c, PAGE_W - MARGIN - 58 * mm, MARGIN + 14 * mm)
        c.setFont("DejaVu", 7.6)
        c.setFillColor(COL_MUTED)
        c.drawString(MARGIN + 10 * mm, MARGIN + 34 * mm, "Размер S (18 см) не требует склейки листов!")
        c.drawString(MARGIN + 10 * mm, MARGIN + 28 * mm, "Туловище целиком умещается на Листе 1.")
        c.showPage()

    elif cfg["id"] == "M":
        # Лист 5: Глаза + Мордочка (огромный запас вокруг каждой детали!)
        draw_page_header(c, cfg, page_num, total_pages, "Детали (1/2): глаза и мордочка")
        draw_grid_bg(c)
        draw_eyes_group(c, scale_mm, PAGE_W / 2, PAGE_H - MARGIN - 50 * mm)
        draw_muzzle_piece(c, scale_mm, PAGE_W / 2, PAGE_H - MARGIN - 115 * mm)
        c.showPage()
        page_num += 1

        # Лист 6: Ушко + Бантик + Контрольный квадрат
        draw_page_header(c, cfg, page_num, total_pages, "Детали (2/2): ушко и бантик")
        draw_grid_bg(c)
        draw_ear_piece(c, scale_mm, PAGE_W / 2 - (28.0 * scale_mm * mm) / 2, PAGE_H - MARGIN - 55 * mm)
        draw_bow_piece(c, scale_mm, PAGE_W / 2, PAGE_H - MARGIN - 135 * mm)
        draw_calibration_square(c, PAGE_W - MARGIN - 58 * mm, MARGIN + 14 * mm)
        c.setFont("DejaVuBold", 8.5)
        c.setFillColor(COL_INK)
        c.drawString(MARGIN + 10 * mm, MARGIN + 48 * mm, "Схема склейки туловища (M · 34 см):")
        c.setFont("DejaVu", 8.0)
        c.setFillColor(COL_MUTED)
        c.drawString(MARGIN + 10 * mm, MARGIN + 41 * mm, "Верхний ряд: [ A1 ] + [ A2 ]")
        c.drawString(MARGIN + 10 * mm, MARGIN + 35 * mm, "Нижний ряд:  [ B1 ] + [ B2 ]")
        c.drawString(MARGIN + 10 * mm, MARGIN + 27 * mm, "Совместите угловые крестики и рамки встык.")
        c.showPage()

    else:  # L = 46 см
        # Лист 7: Мордочка + Ушко
        draw_page_header(c, cfg, page_num, total_pages, "Детали (1/3): мордочка и ушко")
        draw_grid_bg(c)
        draw_muzzle_piece(c, scale_mm, PAGE_W / 2, PAGE_H - MARGIN - 14 * mm)
        draw_ear_piece(c, scale_mm, PAGE_W / 2 - (28.0 * scale_mm * mm) / 2, MARGIN + 45 * mm)
        c.showPage()
        page_num += 1

        # Лист 8: Глаза (вертикально по центру, ничему не мешают!)
        draw_page_header(c, cfg, page_num, total_pages, "Детали (2/3): глаза")
        draw_grid_bg(c)
        draw_eyes_group(c, scale_mm, PAGE_W / 2, PAGE_H / 2 + 4 * mm, rotated=True)
        c.showPage()
        page_num += 1

        # Лист 9: Бантик + Контрольный квадрат + схема склейки 3×2
        draw_page_header(c, cfg, page_num, total_pages, "Детали (3/3): бантик и схема склейки")
        draw_grid_bg(c)
        draw_bow_piece(c, scale_mm, PAGE_W / 2, PAGE_H - MARGIN - 75 * mm)
        draw_calibration_square(c, PAGE_W - MARGIN - 58 * mm, MARGIN + 16 * mm)

        c.setFont("DejaVuBold", 9.0)
        c.setFillColor(COL_INK)
        c.drawString(MARGIN + 12 * mm, MARGIN + 60 * mm, "Схема склейки туловища (L · 46 см):")
        c.setFont("DejaVu", 8.2)
        c.setFillColor(COL_MUTED)
        c.drawString(MARGIN + 12 * mm, MARGIN + 52 * mm, "Верхний ряд: [ A1 ] + [ A2 ] + [ A3 ]")
        c.drawString(MARGIN + 12 * mm, MARGIN + 45 * mm, "Нижний ряд:  [ B1 ] + [ B2 ] + [ B3 ]")
        c.drawString(MARGIN + 12 * mm, MARGIN + 36 * mm, "Обрежьте поля по пунктирной рамке и склейте")
        c.drawString(MARGIN + 12 * mm, MARGIN + 30 * mm, "листы скотчем, совместив угловые крестики.")
        c.showPage()

    c.save()
    return total_pages


def export_svg_paths_json():
    stitch_pts = build_cloud_polygon(1.0, extra_radius_mm=0.0, arc_steps=16)
    cut_pts = build_cloud_polygon(1.0, extra_radius_mm=3.2, arc_steps=16)
    muzzle_pts, mw, mh = build_muzzle_polygon(1.0, steps=48)
    ear_pts, ew, eh = build_ear_polygon(1.0, steps=44)
    bow_wings, bow_tails, (bw, bh), (kw, kh) = build_bow_felt_polygon(1.0)

    def to_path(pts, ox=0.0, oy=0.0):
        parts = [f"M {pts[0][0]+ox:.2f} {pts[0][1]+oy:.2f}"]
        for x, y in pts[1:]:
            parts.append(f"L {x+ox:.2f} {y+oy:.2f}")
        parts.append("Z")
        return " ".join(parts)

    data = {
        "bodyStitch": to_path(stitch_pts, 54.0, 6.0),
        "bodyCut": to_path(cut_pts, 54.0, 6.0),
        "muzzle": to_path(muzzle_pts, 20.0, 4.0),
        "ear": to_path(ear_pts, 2.0, 10.0),
        "bowWings": to_path(bow_wings, 16.0, 10.0),
        "bowTails": to_path(bow_tails, 16.0, 13.0),
    }
    json_path = os.path.join(OUT_DIR, "pattern-paths.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return json_path


if __name__ == "__main__":
    print("Генерация PDF-выкроек A4 (1:1)...")
    for cfg in SIZES:
        pages = generate_pdf(cfg)
        size_kb = os.path.getsize(os.path.join(OUT_DIR, cfg["filename"])) / 1024
        print(f"  OK: {cfg['filename']} — {pages} стр. A4 ({size_kb:.1f} КБ)")
    jp = export_svg_paths_json()
    print(f"  OK: {jp}")
