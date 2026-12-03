"""备用 PDF 渲染：本机没有 PowerPoint 或 LibreOffice 时，用 reportlab 从同一内容模型生成 PDF。

说明：版式为简化版，文字与 PPTX 一致，图片按可用宽度缩放；正式交付的 PDF 由
tools/export_pdf.ps1 调用 PowerPoint 导出，本脚本只作为离线环境的兜底。

运行：python tools/render_pdf_fallback.py
输出：deck/clawhunt-3136-activity-ops-training.pdf
"""
from pathlib import Path

from reportlab.lib.pagesizes import landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

from deck_content import CHAPTERS, SLIDES, VERSION, chapter_pages

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "deck" / "clawhunt-3136-activity-ops-training.pdf"

pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
FONT = "STSong-Light"
PW, PH = landscape((960, 540))

INK = (0.12, 0.16, 0.22)
MUTED = (0.36, 0.40, 0.47)
PRIMARY = (0.12, 0.23, 0.37)
ACCENT = (0.18, 0.62, 0.56)
PALE = (0.74, 0.80, 0.86)


def wrap(text, size, width):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if pdfmetrics.stringWidth(cur + ch, FONT, size) > width and cur:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def draw_text(c, text, x, y, size=11, color=INK, width=None, leading=None):
    c.setFont(FONT, size)
    c.setFillColorRGB(*color)
    leading = leading or size * 1.5
    lines = wrap(text, size, width) if width else [text]
    for i, line in enumerate(lines):
        c.drawString(x, y - i * leading, line)
    return y - len(lines) * leading


def page_footer(c, page, dark=False):
    c.setStrokeColorRGB(0.85, 0.88, 0.91)
    c.line(42, 34, PW - 42, 34)
    c.setFont(FONT, 7.5)
    c.setFillColorRGB(*(PALE if dark else MUTED))
    c.drawString(42, 22, "活动全流程与会后商机抽取 · 运营专员入职培训 · " + VERSION)
    c.drawRightString(PW - 42, 22, "%02d / %d" % (page, len(SLIDES)))


def draw_cover(c, item, page):
    c.setFillColorRGB(*PRIMARY)
    c.rect(0, 0, PW, PH, stroke=0, fill=1)
    c.setFillColorRGB(*ACCENT)
    c.rect(58, 210, 4, 170, stroke=0, fill=1)
    c.setFont(FONT, 10)
    c.setFillColorRGB(*PALE)
    c.drawString(80, 380, "会员空间平台 · 分岗培训材料 · " + VERSION)
    c.setFont(FONT, 30)
    c.setFillColorRGB(1, 1, 1)
    c.drawString(80, 320, item["title"])
    c.setFont(FONT, 15)
    c.setFillColorRGB(0.62, 0.85, 0.81)
    c.drawString(80, 280, item["subtitle"])
    y = 210
    for line in item["meta"]:
        y = draw_text(c, line, 80, y, size=10, color=PALE) - 4
    draw_text(c, "全篇界面与数据均为虚构样例，不含真实企业或个人信息", 80, 70, size=8.5, color=PALE)
    page_footer(c, page, dark=True)


def draw_divider(c, item, page):
    c.setFillColorRGB(*PRIMARY)
    c.rect(0, 0, PW, PH, stroke=0, fill=1)
    c.setFont(FONT, 34)
    c.setFillColorRGB(0.17, 0.30, 0.43)
    c.drawRightString(PW - 50, 430, "%02d" % item["chapter"])
    minutes = [ch for ch in CHAPTERS if ch["no"] == item["chapter"]][0]["minutes"]
    c.setFont(FONT, 11)
    c.setFillColorRGB(0.62, 0.85, 0.81)
    c.drawString(64, 400, "第 %d 章 · %s" % (item["chapter"], minutes))
    c.setFont(FONT, 26)
    c.setFillColorRGB(1, 1, 1)
    c.drawString(64, 350, item["title"])
    c.setFillColorRGB(*ACCENT)
    c.rect(64, 330, 64, 3, stroke=0, fill=1)
    y = 300
    for point in item["points"]:
        y = draw_text(c, "· " + point, 64, y, size=11.5, color=(0.84, 0.89, 0.93), width=760) - 6
    page_footer(c, page, dark=True)


def draw_toc(c, item, page):
    pages = chapter_pages()
    y = draw_text(c, item["title"], 52, 480, size=22, color=PRIMARY)
    draw_text(c, item["lead"], 52, y - 2, size=9.5, color=MUTED, width=850)
    for i, ch in enumerate(CHAPTERS):
        col, row = i // 4, i % 4
        x = 56 + col * 452
        yy = 430 - row * 74
        c.setFont(FONT, 15)
        c.setFillColorRGB(*ACCENT)
        c.drawString(x, yy, "%02d" % ch["no"])
        c.setFont(FONT, 12.5)
        c.setFillColorRGB(*INK)
        c.drawString(x + 42, yy, ch["title"])
        c.setFont(FONT, 9)
        c.setFillColorRGB(*MUTED)
        c.drawString(x + 42, yy - 17, "第 %d 页 · %s" % (pages[ch["no"]], ch["minutes"]))
    draw_text(c, "贯穿案例：春季供应链对接会（第 27 至 28 页） | 结课与考核（第 29 页）",
              56, 78, size=9, color=PRIMARY)
    page_footer(c, page)


def draw_bullets(c, item, page):
    y = draw_text(c, item["title"], 52, 482, size=21, color=PRIMARY, width=850)
    c.setFillColorRGB(*ACCENT)
    c.rect(52, y - 6, 52, 3, stroke=0, fill=1)
    y -= 24
    if item.get("lead"):
        y = draw_text(c, item["lead"], 52, y, size=9.5, color=MUTED, width=860) - 8
    for level, txt in item.get("bullets", []):
        size = 11.5 if level == 0 else 10
        prefix = "· " if level == 0 else "  - "
        y = draw_text(c, prefix + txt, 58 + level * 18, y - 8, size=size,
                      color=INK if level == 0 else MUTED, width=840 - level * 18) - 8
        if y < 70:
            break
    page_footer(c, page)


def draw_image(c, item, page):
    y = draw_text(c, item["title"], 52, 482, size=21, color=PRIMARY, width=850)
    c.setFillColorRGB(*ACCENT)
    c.rect(52, y - 6, 52, 3, stroke=0, fill=1)
    y -= 24
    if item.get("lead"):
        y = draw_text(c, item["lead"], 52, y, size=9.5, color=MUTED, width=860) - 6
    bullets = item.get("bullets") or []
    img_path = BASE / item["image"]
    top = y - 4
    if bullets:
        yy = top - 6
        for level, txt in bullets:
            yy = draw_text(c, "· " + txt, 52, yy, size=9.5, color=INK, width=300) - 6
        img = ImageReader(str(img_path))
        iw, ih = img.getSize()
        box_w, box_h = 400, 250
        scale = min(box_w / iw, box_h / ih)
        w, h = iw * scale, ih * scale
        c.drawImage(img, PW - 56 - w, top - h, width=w, height=h)
        draw_text(c, item.get("image_caption", ""), PW - 56 - w, top - h - 12, size=7.5, color=MUTED)
    else:
        img = ImageReader(str(img_path))
        iw, ih = img.getSize()
        box_w, box_h = 820, 300
        scale = min(box_w / iw, box_h / ih)
        w, h = iw * scale, ih * scale
        c.drawImage(img, (PW - w) / 2, top - h - 4, width=w, height=h)
        draw_text(c, item.get("image_caption", ""), (PW - w) / 2, top - h - 16, size=7.5, color=MUTED)
    page_footer(c, page)


def draw_table(c, item, page):
    y = draw_text(c, item["title"], 52, 482, size=20, color=PRIMARY, width=850)
    c.setFillColorRGB(*ACCENT)
    c.rect(52, y - 6, 52, 3, stroke=0, fill=1)
    y -= 20
    if item.get("lead"):
        y = draw_text(c, item["lead"], 52, y, size=9.5, color=MUTED, width=860) - 8
    spec = item["table"]
    total_w = 856
    widths = [total_w * w / sum(spec["widths"]) for w in spec["widths"]]
    rows = [spec["cols"]] + spec["rows"]
    font_size = 8.2
    top = y - 4
    yy = top
    for r, row in enumerate(rows):
        cell_lines = [wrap(str(cell), font_size, widths[i] - 10) for i, cell in enumerate(row)]
        row_h = max(len(l) for l in cell_lines) * font_size * 1.45 + 8
        c.setFillColorRGB(*(PRIMARY if r == 0 else ((0.97, 0.98, 0.99) if r % 2 == 0 else (1, 1, 1))))
        c.rect(52, yy - row_h, total_w, row_h, stroke=0, fill=1)
        c.setStrokeColorRGB(0.86, 0.89, 0.92)
        c.rect(52, yy - row_h, total_w, row_h, stroke=1, fill=0)
        x = 52
        for i, lines in enumerate(cell_lines):
            c.setFont(FONT, font_size)
            c.setFillColorRGB(*(1, 1, 1) if r == 0 else INK)
            ty = yy - 6 - font_size
            for line in lines:
                c.drawString(x + 5, ty, line)
                ty -= font_size * 1.45
            x += widths[i]
        yy -= row_h
    if item.get("takeaway"):
        draw_text(c, "要点：" + item["takeaway"], 54, yy - 26, size=9.5, color=PRIMARY, width=840)
    page_footer(c, page)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=(PW, PH))
    c.setTitle("活动全流程与会后商机抽取 · 运营专员入职培训")
    for page, item in enumerate(SLIDES, start=1):
        kind = item["kind"]
        if kind == "cover":
            draw_cover(c, item, page)
        elif kind == "divider":
            draw_divider(c, item, page)
        elif kind == "toc":
            draw_toc(c, item, page)
        elif kind == "table":
            draw_table(c, item, page)
        elif kind == "image":
            draw_image(c, item, page)
        else:
            draw_bullets(c, item, page)
        c.showPage()
    c.save()
    print("PDF fallback written:", OUT.name, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
