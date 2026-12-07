#!/usr/bin/env python3
"""[필기] 정리본을 '손필기 노트' 모양 PDF로 만든다 (모눈종이 · 강원교육모두체 · 형광펜 · 정사각형 그래프).

사용:
    pip install reportlab fonttools   # 없을 때만
    python3 note_pdf.py 카드.json 출력.pdf

카드 JSON 형식은 ../references/note-pdf-format.md 참고. 예시는 ../assets/note-example.json.
글자 꾸밈(본문 어디서나):
    {y:노랑 형광펜}  {b:파랑 형광펜}  {p:분홍 형광펜}
    X_{f}  아래첨자,  N^{S}  위첨자
"""
import io
import json
import os
import re
import sys
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "..", "assets", "fonts", "GangwonEduModu-Bold.ttf")
FONT = "Modu"
S = 1.0  # 한 쪽에 맞추려고 render()가 줄여 가며 다시 그린다

INK = HexColor("#2b2b2b")
NAVY = HexColor("#22356b")
GRAY = HexColor("#6b7280")
RED = HexColor("#d0342c")
GRID = HexColor("#e6e6e6")
PAPER = HexColor("#fdfdfb")
HL = {"y": "#fff3a0", "b": "#cfe0f7", "p": "#f9d2dc"}
CURVE = {"blue": "#3b6fc4", "red": "#c4473b", "green": "#2f8f5b", "black": "#2b2b2b", "gray": "#888888"}

PAGE_W, PAGE_H = A4
LEFT, RIGHT, TOP, BOTTOM = 15 * mm, 12 * mm, 12 * mm, 10 * mm
HEAD_COL = 34 * mm

# 폰트에 없는 글자 → 대체
REPLACE = {"·": "ㆍ", "−": "-", "′": "'", "″": "''", "↳": "└", "✎": "※", "✓": "○", "✔": "○", "✗": "×", "∙": "ㆍ", "⋅": "ㆍ"}
SUBS = dict(zip("₀₁₂₃₄₅₆₇₈₉ₑₙₜ", "0123456789ent"))
SUPS = {"ᴰ": "D", "ˢ": "S", "ᵉ": "e", "⁰": "0", "¹": "1", "²": "2", "³": "3", "ᴺ": "N", "ᵈ": "d", "ˣ": "x"}


def setup_font():
    if not os.path.exists(FONT_PATH):
        sys.exit(f"폰트 없음: {FONT_PATH}")
    pdfmetrics.registerFont(TTFont(FONT, FONT_PATH))
    face = pdfmetrics.getFont(FONT).face
    # 글리프가 있어도 폭이 0인(빈) 글자는 없는 것으로 본다
    return {u for u in face.charToGlyph if pdfmetrics.stringWidth(chr(u), FONT, 10) > 0}


CMAP = set()
MISSING = set()
FALLBACK = {"⇩": "↓", "⇧": "↑", "↳": "└", "✎": "※"}


def markup(text, color=None):
    """{y:..} 형광펜, _{..} 아래첨자, ^{..} 위첨자 → reportlab 문단 태그."""
    if text is None:
        return ""
    s = str(text)
    for a, b in REPLACE.items():
        s = s.replace(a, b)
    s = re.sub(r"(.)\u0304", r"\1^{¯}", s)  # 윗줄(W̄) → 위첨자 ¯
    s = "".join(f"_{{{SUBS[c]}}}" if c in SUBS else f"^{{{SUPS[c]}}}" if c in SUPS else c for c in s)
    s = escape(s)
    # 폰트에 없는 글자는 Helvetica로 (라틴 기호만), 그 밖은 그대로 둔다
    out = []
    for c in s:
        if ord(c) < 128 or ord(c) in CMAP:
            out.append(c)
        elif ord(c) < 256:
            out.append(f'<font name="Helvetica">{c}</font>')
        elif c in FALLBACK:
            out.append(FALLBACK[c])
        else:
            MISSING.add(c)
            out.append(c)
    s = "".join(out)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^\{([^{}]*)\}", r"<super>\1</super>", s)
    for _ in range(3):  # 중첩 허용
        s = re.sub(r"\{([ybp]):([^{}]*)\}", lambda m: f'<span backColor="{HL[m.group(1)]}">{m.group(2)}</span>', s)
    if color:
        s = f'<font color="{color}">{s}</font>'
    return s


def style(size=10.5, color=INK, leading=None):
    size *= S
    leading = leading * S if leading else size * 1.45
    return ParagraphStyle("s", fontName=FONT, fontSize=size, leading=leading, textColor=color)


class Note:
    def __init__(self, cv):
        self.c = cv
        self.page = 0
        self.new_page()

    # ---------- 페이지 ----------
    def new_page(self):
        if self.page:
            self.c.showPage()
        self.page += 1
        c = self.c
        c.setFillColor(PAPER)
        c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
        c.setStrokeColor(GRID)
        c.setLineWidth(0.5)
        step = 5 * mm
        x = 0
        while x <= PAGE_W:
            c.line(x, 0, x, PAGE_H)
            x += step
        y = 0
        while y <= PAGE_H:
            c.line(0, y, PAGE_W, y)
            y += step
        self.y = PAGE_H - TOP

    def need(self, h):
        if self.y - h < BOTTOM:
            self.new_page()

    def para(self, html, x, width, st):
        p = Paragraph(html, st)
        _, h = p.wrap(width, 10000)
        return p, h

    def draw_para(self, html, x, width, st, gap=1.2 * mm):
        p, h = self.para(html, x, width, st)
        self.need(h)
        p.drawOn(self.c, x, self.y - h)
        self.y -= h + gap
        return h

    # ---------- 머리 ----------
    def header(self, d):
        c = self.c
        legend = markup("검정 = 예인 필기 · ") + f'<font color="#6b7280">{markup("회색 = 코치 보충")}</font>' + \
            f'<font color="#d0342c">{markup(" · 빨간 박스 = 확인 필요")}</font>'
        p, h = self.para(legend, 0, PAGE_W - LEFT - RIGHT, ParagraphStyle("l", parent=style(7.5), alignment=2))
        p.drawOn(c, LEFT, self.y - h)
        self.y -= h + 2 * mm

        # 스탬프
        unit = markup(d.get("unit", ""))
        sp, sh = self.para(unit, 0, 30 * mm, style(11, NAVY))
        sw = min(30 * mm, pdfmetrics.stringWidth(re.sub("<[^>]+>", "", unit), FONT, 11) + 8 * mm)
        box_h = 8.5 * mm
        c.setFillColor(HexColor("#d5d7dd"))
        c.rect(LEFT + 0.8 * mm, self.y - box_h - 0.8 * mm, sw, box_h, stroke=0, fill=1)
        c.setFillColor(HexColor("#e9eaee"))
        c.setStrokeColor(HexColor("#c9ccd3"))
        c.rect(LEFT, self.y - box_h, sw, box_h, stroke=1, fill=1)
        sp.wrap(sw, box_h)
        sp.drawOn(c, LEFT + 4 * mm, self.y - box_h + (box_h - sh) / 2 + 0.6 * mm)
        title = markup(d.get("title", "")) + "  " + f'<font size="8.5" color="#777777">{markup(d.get("meta", ""))}</font>'
        tp, th = self.para(title, 0, PAGE_W - LEFT - RIGHT - sw - 6 * mm, style(14.5, INK, 18))
        tp.drawOn(c, LEFT + sw + 5 * mm, self.y - box_h + (box_h - th) / 2 + 0.8 * mm)
        self.y -= box_h + 3 * mm

        if d.get("question"):
            self.draw_para(f'<font color="#7d8fb8">{markup("⇩")}</font>  ' + markup(d["question"], "#3d4a6b"),
                           LEFT + 8 * mm, PAGE_W - LEFT - RIGHT - 8 * mm, style(11.5), gap=1 * mm)
        if d.get("key"):
            self.draw_para(markup(d["key"]), LEFT, PAGE_W - LEFT - RIGHT, style(11.5), gap=3 * mm)

    # ---------- 본문 섹션 ----------
    def section(self, i, s):
        c = self.c
        body_x = LEFT + HEAD_COL
        body_w = PAGE_W - RIGHT - body_x
        head = markup(f"{i}. {s.get('head', '')}", "#22356b")
        hp, hh = self.para(head, 0, HEAD_COL - 2 * mm, style(13, NAVY, 16))
        self.need(hh + 8 * mm)
        hp.drawOn(c, LEFT, self.y - hh)
        top = self.y
        st = style(10.5)
        for k, it in enumerate(s.get("items", [])):
            if isinstance(it, str):
                it = {"text": it}
            num = it.get("num", "①②③④⑤⑥⑦⑧⑨⑩"[k] if k < 10 else "-")
            col = "#6b7280" if it.get("coach") else None
            tag = f' <font size="7" color="#8a8f99">{markup("(보충)")}</font>' if it.get("coach") else ""
            html = f'<font color="#22356b">{markup(num)}</font> ' + markup(it.get("text", ""), col) + tag
            p, h = self.para(html, 0, body_w, ParagraphStyle("it", parent=st, leftIndent=5 * mm, firstLineIndent=-5 * mm))
            self.need(h)
            if self.y > top:  # 새 페이지로 넘어간 경우
                top = self.y
            p.drawOn(c, body_x, self.y - h)
            self.y -= h + 1.3 * mm
            for sub in it.get("sub", []):
                self.draw_para(markup("↳ " + sub, col), body_x + 6 * mm, body_w - 6 * mm, style(10, GRAY if col else INK))
        if s.get("compare"):
            self.compare(s["compare"], body_x, body_w)
        if s.get("graphs"):
            self.graphs(s["graphs"], body_x, body_w)
        self.y = min(self.y, top - hh) - 2.5 * mm

    def compare(self, cmp, x, w):
        c = self.c
        cols = cmp.get("cols", [])
        n = max(1, len(cols))
        cw = (w - (n - 1) * 4 * mm) / n
        color = "#6b7280" if cmp.get("coach") else None
        hs = [self.para(markup(t, "#22356b"), 0, cw, style(10.5, NAVY)) for t in cols]
        hh = max([h for _, h in hs] or [0])
        self.need(hh + 6 * mm)
        for j, (p, h) in enumerate(hs):
            p.drawOn(c, x + j * (cw + 4 * mm), self.y - h)
        self.y -= hh + 0.8 * mm
        c.setStrokeColor(HexColor("#9aa7c7"))
        c.setDash(2, 2)
        c.line(x, self.y, x + w, self.y)
        c.setDash()
        self.y -= 1.5 * mm
        for row in cmp.get("rows", []):
            ps = [self.para(markup(t, color), 0, cw, style(10.3)) for t in row]
            rh = max(h for _, h in ps)
            self.need(rh)
            for j, (p, h) in enumerate(ps):
                p.drawOn(c, x + j * (cw + 4 * mm), self.y - h)
            self.y -= rh + 1.2 * mm
        if cmp.get("coach"):
            self.draw_para(f'<font size="7" color="#8a8f99">{markup("(보충 — 손필기 전)")}</font>', x, w,
                           ParagraphStyle("r", parent=style(7), alignment=2))

    # ---------- 그래프 (정사각형, x·y 같은 눈금) ----------
    def graphs(self, gs, x, w):
        size = min(44 * mm * S, (w - (len(gs) - 1) * 12 * mm) / len(gs) - 10 * mm)
        need = size + 18 * mm
        self.need(need)
        self.y -= 4 * mm
        for j, g in enumerate(gs):
            ox = x + 10 * mm + j * (size + 22 * mm)
            oy = self.y - size - 4 * mm
            self.graph(g, ox, oy, size)
        self.y -= need - 4 * mm

    def graph(self, g, ox, oy, size):
        c = self.c
        lo, hi = g.get("range", [0, 10])
        u = size / (hi - lo)  # x와 y 같은 단위 → 정사각형

        def P(pt):
            return ox + (pt[0] - lo) * u, oy + (pt[1] - lo) * u

        def label(txt, px, py, sz=8.5, col="#2b2b2b", align="l"):
            p, h = self.para(markup(txt, col), 0, 40 * mm, style(sz))
            tw = min(40 * mm, p.minWidth() + 1)
            dx = {"l": 0, "c": -tw / 2, "r": -tw}[align]
            p.drawOn(c, px + dx, py - h / 2)

        # 축
        c.setStrokeColor(INK)
        c.setLineWidth(1.1)
        c.line(ox, oy, ox, oy + size + 2 * mm)
        c.line(ox, oy, ox + size + 2 * mm, oy)
        label(g.get("y", ""), ox - 2 * mm, oy + size + 5 * mm, 9.5, align="c")
        label(g.get("x", ""), ox + size + 3.5 * mm, oy, 9.5)
        # 점선 보조선 + 점
        for pt in g.get("points", []):
            px, py = P(pt["at"])
            if pt.get("guide", True):
                c.setStrokeColor(HexColor("#888888"))
                c.setLineWidth(0.6)
                c.setDash(1.5, 2)
                c.line(px, oy, px, py)
                c.line(ox, py, px, py)
                c.setDash()
        # 곡선
        for cv in g.get("curves", []):
            col = HexColor(CURVE.get(cv.get("color", "black"), cv.get("color", "#2b2b2b")))
            c.setStrokeColor(col)
            c.setLineWidth(1.3)
            if cv.get("dash"):
                c.setDash(3, 2.5)
            pts = [P(p) for p in cv["pts"]]
            path = c.beginPath()
            path.moveTo(*pts[0])
            if len(pts) == 2 or cv.get("straight"):
                for q in pts[1:]:
                    path.lineTo(*q)
            else:  # Catmull-Rom → 베지어 (부드러운 곡선)
                ext = [pts[0]] + pts + [pts[-1]]
                for i in range(1, len(ext) - 2):
                    p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
                    c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
                    c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
                    path.curveTo(*c1, *c2, *p2)
            c.drawPath(path, stroke=1, fill=0)
            c.setDash()
            if cv.get("label"):
                ex, ey = pts[-1]
                label(cv["label"], ex + 1 * mm, ey, 7.5, cv.get("color") and CURVE.get(cv["color"], "#2b2b2b"))
        for pt in g.get("points", []):
            px, py = P(pt["at"])
            c.setFillColor(INK)
            c.circle(px, py, 1.1 * mm * 0.8, stroke=0, fill=1)
            if pt.get("label"):
                label(pt["label"], px + 1.8 * mm, py + 2.4 * mm, 9.5)
        for v, t in g.get("xticks", []):
            px, _ = P([v, lo])
            label(t, px, oy - 3.5 * mm, 8, align="c")
        for v, t in g.get("yticks", []):
            _, py = P([lo, v])
            label(t, ox - 1.5 * mm, py, 8, align="r")
        if g.get("note"):
            label(g["note"], ox, oy - 8 * mm, 7.5, "#777777")

    # ---------- 확인 필요 · 마무리 ----------
    def check(self, items):
        if not items:
            return
        w = PAGE_W - LEFT - RIGHT
        html = markup("※ 확인 필요", "#d0342c") + "".join(
            "<br/>" + markup(f"{'①②③④⑤⑥⑦⑧⑨'[k]} {t}", "#d0342c") for k, t in enumerate(items))
        p, h = self.para(html, 0, w - 8 * mm, style(10, RED))
        self.need(h + 7 * mm)
        c = self.c
        c.setStrokeColor(HexColor("#e58a84"))
        c.setFillColor(HexColor("#ffffff"))
        c.setLineWidth(1)
        c.roundRect(LEFT, self.y - h - 5 * mm, w, h + 5 * mm, 3 * mm, stroke=1, fill=0)
        p.drawOn(c, LEFT + 4 * mm, self.y - h - 2.5 * mm)
        self.y -= h + 8 * mm

    def bottom(self, rows):
        if not rows:
            return
        c = self.c
        self.need(10 * mm)
        c.setStrokeColor(HexColor("#9aa0ad"))
        c.setLineWidth(0.8)
        c.line(LEFT, self.y, PAGE_W - RIGHT, self.y)
        self.y -= 3 * mm
        w = PAGE_W - LEFT - RIGHT
        for k, r in enumerate(rows):
            html = f'<font color="#22356b">{markup("①②③④⑤⑥"[k])}</font> ' + \
                f'<font color="#22356b">{markup(r.get("label", ""))}</font> — ' + markup(r.get("text", ""))
            self.draw_para(html, LEFT, w, ParagraphStyle("b", parent=style(10.5), leftIndent=6 * mm, firstLineIndent=-6 * mm))
            for dsh in r.get("dash", []):
                self.draw_para(markup("- " + dsh), LEFT + 10 * mm, w - 10 * mm, style(10.3), gap=0.6 * mm)
            self.y -= 1.5 * mm

def scale_for(card):
    """한 쪽에 들어가는 가장 큰 글자 배율. 줄여도(최대 14%) 안 되면 1.0으로 여러 쪽."""
    global S
    for S in (1.0, 0.96, 0.92, 0.89, 0.86):
        if _draw(card, canvas.Canvas(io.BytesIO(), pagesize=A4)) == 1:
            return S
    return 1.0


def _draw(card, cv):
    n = Note(cv)
    n.header(card)
    for i, s in enumerate(card.get("sections", []), 1):
        n.section(i, s)
    n.check(card.get("check", []))
    n.bottom(card.get("bottom", []))
    return n.page


def render(cards, out):
    """카드 여러 장 → PDF 한 파일(카드마다 새 쪽). 총 쪽수를 돌려준다."""
    global CMAP, S
    CMAP = setup_font()
    cv = canvas.Canvas(out, pagesize=A4)
    total = 0
    for k, card in enumerate(cards):
        S = scale_for(card)
        if k:
            cv.showPage()
        total += _draw(card, cv)
    cv.save()
    return total


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("사용: python3 note_pdf.py 카드.json 출력.pdf")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    cards = data if isinstance(data, list) else [data]
    print(f"만듦: {sys.argv[2]} (카드 {len(cards)}장, {render(cards, sys.argv[2])}쪽)")
    if MISSING:
        print("폰트에 없는 글자(빈칸으로 나옴):", " ".join(sorted(MISSING)), "→ 다른 글자로 바꿔 다시 만들 것")
