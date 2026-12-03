"""用 python-pptx 生成课件：16:9，29 页，每页写讲师备注，插入线框示意图。

运行：python tools/build_deck.py
输出：deck/clawhunt-3136-activity-ops-training.pptx
"""
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from deck_content import (CHAPTERS, COURSE, SLIDES, SUBTITLE, VERSION,
                          chapter_pages)

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "deck" / "clawhunt-3136-activity-ops-training.pptx"
FONT = "Microsoft YaHei"

INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x5B, 0x67, 0x77)
PRIMARY = RGBColor(0x1F, 0x3A, 0x5F)
ACCENT = RGBColor(0x2E, 0x9E, 0x8F)
LINE = RGBColor(0xD8, 0xDE, 0xE6)
SOFT = RGBColor(0xF3, 0xF6, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xB9, 0xCB, 0xDA)

W = Inches(13.333)
H = Inches(7.5)
TOTAL = len(SLIDES)


def _ea(run, name=FONT):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        for old in rPr.findall(qn(tag)):
            rPr.remove(old)
    ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", name)
    cs = etree.SubElement(rPr, qn("a:cs"))
    cs.set("typeface", name)


def _bullet(paragraph, char="▪", color="2E9E8F", marl=0.28, indent=-0.28):
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("marL", str(Emu(int(marl * 914400))))
    pPr.set("indent", str(Emu(int(indent * 914400))))
    for tag in ("a:buClr", "a:buSzPct", "a:buFont", "a:buChar", "a:buNone"):
        for old in pPr.findall(qn(tag)):
            pPr.remove(old)
    buClr = etree.SubElement(pPr, qn("a:buClr"))
    srgb = etree.SubElement(buClr, qn("a:srgbClr"))
    srgb.set("val", color)
    sz = etree.SubElement(pPr, qn("a:buSzPct"))
    sz.set("val", "85000")
    buFont = etree.SubElement(pPr, qn("a:buFont"))
    buFont.set("typeface", "Arial")
    buChar = etree.SubElement(pPr, qn("a:buChar"))
    buChar.set("char", char)


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tf


def para(tf, txt, size=16, bold=False, color=INK, space_after=8, space_before=0,
         bullet=None, level=0, align=PP_ALIGN.LEFT, line=1.25, first=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    p.line_spacing = line
    run = p.add_run()
    run.text = txt
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    _ea(run)
    if bullet:
        _bullet(p, char=bullet, marl=0.30 if level == 0 else 0.62,
                indent=-0.26 if level == 0 else -0.24)
    elif level:
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Emu(int(0.62 * 914400))))
        pPr.set("indent", "0")
    return p


def rect(slide, x, y, w, h, color, line=None, shape=MSO_SHAPE.RECTANGLE):
    shp = slide.shapes.add_shape(shape, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.75)
    shp.shadow.inherit = False
    return shp


def footer(slide, page):
    rect(slide, Inches(0.62), Inches(6.94), Inches(12.1), Pt(0.75), LINE)
    tf = textbox(slide, Inches(0.62), Inches(7.02), Inches(8.0), Inches(0.3))
    para(tf, "活动全流程与会后商机抽取  ·  运营专员入职培训  ·  " + VERSION,
         size=9, color=MUTED, first=True, space_after=0)
    tf2 = textbox(slide, Inches(10.9), Inches(7.02), Inches(1.8), Inches(0.3))
    para(tf2, "%02d / %d" % (page, TOTAL), size=9, color=MUTED,
         align=PP_ALIGN.RIGHT, first=True, space_after=0)


def page_header(slide, item, page, kicker=None):
    if kicker is not None:
        tf = textbox(slide, Inches(0.62), Inches(0.42), Inches(12.1), Inches(0.3))
        para(tf, kicker, size=11, bold=True, color=ACCENT, first=True, space_after=0)
    tf = textbox(slide, Inches(0.62), Inches(0.72), Inches(12.1), Inches(0.7))
    para(tf, item["title"], size=26, bold=True, color=PRIMARY, first=True, space_after=0, line=1.1)
    rect(slide, Inches(0.62), Inches(1.44), Inches(0.9), Pt(3), ACCENT)
    if item.get("lead"):
        tf = textbox(slide, Inches(0.62), Inches(1.56), Inches(12.1), Inches(0.4))
        para(tf, item["lead"], size=12.5, color=MUTED, first=True, space_after=0)
    footer(slide, page)


def style_table(table, cols_count, font_size=11.5, header=True):
    table.first_row = header
    table.horz_banding = False
    for i in range(cols_count):
        cell = table.cell(0, i)
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        for p in tf.paragraphs:
            for r in p.runs:
                r.font.size = Pt(font_size)
                r.font.bold = True
                r.font.color.rgb = WHITE
                r.font.name = FONT
                _ea(r)


def fill_table(slide, spec, x, y, w, h, font_size=11.5):
    rows = len(spec["rows"]) + 1
    cols = len(spec["cols"])
    shape = slide.shapes.add_table(rows, cols, x, y, w, h)
    table = shape.table
    total = sum(spec["widths"])
    for i, cw in enumerate(spec["widths"]):
        table.columns[i].width = Emu(int(w * cw / total))
    body_h = {2: 1.06, 3: 0.96, 4: 0.86}.get(rows - 1, 0.8)
    for i in range(rows):
        table.rows[i].height = Inches(0.4 if i == 0 else body_h)
    for i, name in enumerate(spec["cols"]):
        cell = table.cell(0, i)
        cell.text = name
    for r, row in enumerate(spec["rows"], start=1):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = value
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r % 2 == 1 else SOFT
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.06)
            cell.margin_bottom = Inches(0.06)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            for p in cell.text_frame.paragraphs:
                p.line_spacing = 1.15
                for run in p.runs:
                    run.font.size = Pt(font_size)
                    run.font.color.rgb = INK
                    run.font.name = FONT
                    run.font.bold = (c == 0)
                    if c == 0:
                        run.font.color.rgb = PRIMARY
                    _ea(run)
    style_table(table, cols, font_size)
    return table


def add_notes(slide, notes):
    frame = slide.notes_slide.notes_text_frame
    frame.text = notes


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    cp = prs.core_properties
    cp.title = "活动全流程与会后商机抽取"
    cp.subject = "运营专员入职培训课件（虚构样例）"
    cp.author = "培训课件项目组"
    cp.last_modified_by = "培训课件项目组"
    cp.comments = "全部界面与数据均为虚构样例，不含真实企业或个人信息"
    blank = prs.slide_layouts[6]
    pages = chapter_pages()
    for page, item in enumerate(SLIDES, start=1):
        slide = prs.slides.add_slide(blank)
        kind = item["kind"]
        if kind == "cover":
            rect(slide, 0, 0, W, H, PRIMARY)
            rect(slide, Inches(0.9), Inches(1.55), Pt(4), Inches(2.4), ACCENT)
            tf = textbox(slide, Inches(1.3), Inches(1.5), Inches(10.6), Inches(0.4))
            para(tf, "会员空间平台  ·  分岗培训材料  ·  " + VERSION, size=12,
                 color=PALE, first=True, space_after=0)
            tf = textbox(slide, Inches(1.3), Inches(2.0), Inches(10.8), Inches(1.6))
            para(tf, item["title"], size=42, bold=True, color=WHITE, first=True,
                 space_after=0, line=1.15)
            tf = textbox(slide, Inches(1.3), Inches(3.55), Inches(10.8), Inches(0.6))
            para(tf, item["subtitle"], size=19, color=RGBColor(0x9F, 0xD8, 0xCE),
                 first=True, space_after=0)
            tf = textbox(slide, Inches(1.3), Inches(4.55), Inches(10.6), Inches(1.3))
            for i, line_txt in enumerate(item["meta"]):
                para(tf, line_txt, size=12, color=PALE, first=(i == 0), space_after=5)
            tf = textbox(slide, Inches(1.3), Inches(6.55), Inches(10.6), Inches(0.4))
            para(tf, "全篇界面与数据均为虚构样例，不含真实企业或个人信息",
                 size=10, color=RGBColor(0x8A, 0xA3, 0xB8), first=True, space_after=0)
        elif kind == "toc":
            page_header(slide, item, page, kicker="课程导航")
            half = 4
            for i, ch in enumerate(CHAPTERS):
                col = i // half
                row = i % half
                x = Inches(0.72 + col * 6.1)
                y = Inches(2.18 + row * 1.02)
                tf = textbox(slide, x, y, Inches(0.7), Inches(0.5))
                para(tf, "%02d" % ch["no"], size=20, bold=True, color=ACCENT,
                     first=True, space_after=0)
                tf = textbox(slide, x + Inches(0.62), y + Inches(0.02), Inches(4.3), Inches(0.36))
                para(tf, ch["title"], size=15, bold=True, color=INK, first=True, space_after=0)
                tf = textbox(slide, x + Inches(0.62), y + Inches(0.38), Inches(4.3), Inches(0.3))
                para(tf, "第 %d 页  ·  %s" % (pages[ch["no"]], ch["minutes"]),
                     size=10.5, color=MUTED, first=True, space_after=0)
            rect(slide, Inches(0.72), Inches(6.28), Inches(11.9), Pt(0.75), LINE)
            tf = textbox(slide, Inches(0.72), Inches(6.42), Inches(11.9), Inches(0.4))
            para(tf, "贯穿案例：春季供应链对接会（第 27 至 28 页）   |   结课与考核（第 29 页）",
                 size=11, color=PRIMARY, first=True, space_after=0)
        elif kind == "divider":
            rect(slide, 0, 0, W, H, PRIMARY)
            tf = textbox(slide, Inches(11.25), Inches(0.42), Inches(1.3), Inches(1.0))
            para(tf, "%02d" % item["chapter"], size=44, bold=True,
                 color=RGBColor(0x2C, 0x4C, 0x6E), align=PP_ALIGN.LEFT,
                 first=True, space_after=0)
            tf = textbox(slide, Inches(0.9), Inches(1.5), Inches(9.0), Inches(0.4))
            para(tf, "第 %d 章  ·  %s" % (item["chapter"],
                                          [c for c in CHAPTERS if c["no"] == item["chapter"]][0]["minutes"]),
                 size=13, bold=True, color=RGBColor(0x9F, 0xD8, 0xCE), first=True, space_after=0)
            tf = textbox(slide, Inches(0.9), Inches(1.95), Inches(10.8), Inches(1.2))
            para(tf, item["title"], size=34, bold=True, color=WHITE, first=True,
                 space_after=0, line=1.15)
            rect(slide, Inches(0.9), Inches(3.35), Inches(1.1), Pt(3), ACCENT)
            tf = textbox(slide, Inches(0.9), Inches(3.62), Inches(10.6), Inches(2.2))
            for i, point in enumerate(item["points"]):
                para(tf, point, size=15, color=RGBColor(0xD6, 0xE2, 0xEC),
                     first=(i == 0), space_after=12, bullet="\u25aa")
            tf = textbox(slide, Inches(0.9), Inches(6.55), Inches(8.0), Inches(0.35))
            para(tf, "活动全流程与会后商机抽取  ·  第 %d 章" % item["chapter"],
                 size=9, color=RGBColor(0x8A, 0xA3, 0xB8), first=True, space_after=0)
            tf = textbox(slide, Inches(10.9), Inches(6.55), Inches(1.6), Inches(0.35))
            para(tf, "%02d / %d" % (page, TOTAL), size=9,
                 color=RGBColor(0x8A, 0xA3, 0xB8), align=PP_ALIGN.RIGHT,
                 first=True, space_after=0)
        elif kind == "bullets":
            page_header(slide, item, page, kicker=None)
            tf = textbox(slide, Inches(0.62), Inches(2.02), Inches(11.95), Inches(4.7))
            for i, (level, txt) in enumerate(item["bullets"]):
                para(tf, txt, size=16.5 if level == 0 else 13.5,
                     color=INK if level == 0 else MUTED,
                     first=(i == 0), space_after=21 if level == 0 else 10,
                     bullet="\u25aa" if level == 0 else "\u2013", level=level, line=1.34)
        elif kind == "image":
            page_header(slide, item, page, kicker=None)
            bullets = item.get("bullets") or []
            img_path = BASE / item["image"]
            if bullets:
                tf = textbox(slide, Inches(0.62), Inches(2.02), Inches(5.05), Inches(4.5))
                for i, (level, txt) in enumerate(bullets):
                    para(tf, txt, size=12.5, color=INK, first=(i == 0),
                         space_after=10, bullet="\u25aa", level=level, line=1.3)
                img_w = Inches(6.55)
                pic = slide.shapes.add_picture(str(img_path), Inches(6.02), Inches(1.95), width=img_w)
            else:
                img_w = Inches(10.2)
                pic = slide.shapes.add_picture(str(img_path), Inches(1.57), Inches(2.02), width=img_w)
            cap = textbox(slide, Inches(6.02) if bullets else Inches(1.36),
                          pic.top + pic.height + Inches(0.06),
                          Inches(6.55) if bullets else Inches(10.6), Inches(0.3))
            para(cap, item.get("image_caption", ""), size=9, color=MUTED,
                 first=True, space_after=0, align=PP_ALIGN.CENTER)
        elif kind == "table":
            page_header(slide, item, page, kicker="贯穿案例")
            fill_table(slide, item["table"], Inches(0.62), Inches(2.02),
                       Inches(12.1), Inches(3.9), font_size=11.5)
            if item.get("takeaway"):
                rect(slide, Inches(0.62), Inches(6.18), Inches(12.1), Inches(0.56), SOFT,
                     line=LINE)
                tf = textbox(slide, Inches(0.82), Inches(6.24), Inches(11.7), Inches(0.44),
                             anchor=MSO_ANCHOR.MIDDLE)
                para(tf, "要点：" + item["takeaway"], size=11, color=PRIMARY,
                     first=True, space_after=0)
        add_notes(slide, item["notes"])
    prs.save(str(OUT))
    print("saved:", OUT.relative_to(BASE).as_posix())
    print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))


if __name__ == "__main__":
    build()