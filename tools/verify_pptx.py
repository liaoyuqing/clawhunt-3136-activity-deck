"""校验课件是否满足四条验收标准，并写出机器可读证据日志。

检查项：
  AC1 页数 25-30、每页均有讲师备注；
  AC2 六种活动状态各有一段不少于 80 字的说明；
  AC3 虚构案例覆盖立项、发布、签到、复盘、商机抽取五个环节且顺序正确；
  AC4 八个章节均有章节页，目录所列页码与章节页实际页码一致。

输出：docs/checks/verify.log（逐项明细）与 docs/checks/ac-evidence.log（五列对照）。
退出码：0 全部通过，1 有失败项。
"""
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

BASE = Path(__file__).resolve().parents[1]
PPTX = BASE / "deck" / "clawhunt-3136-activity-ops-training.pptx"
PDF = BASE / "deck" / "clawhunt-3136-activity-ops-training.pdf"
CHECKS = BASE / "docs" / "checks"

STATUSES = ["草稿", "已发布", "报名截止", "进行中", "已结束", "已复盘"]
CHAPTER_TITLES = [
    "三类活动的适用场景与审批",
    "品牌口径与宣传物料",
    "选题与方案",
    "发布与邀约",
    "现场执行与签到",
    "复盘指标",
    "会后商机抽取",
    "两个 Agent 的用法",
]
STAGES = ["立项", "发布", "签到", "复盘", "商机抽取"]
MIN_NOTES = 80
MIN_STATUS_PARA = 80
MIN_STAGE_CHARS = 40


def load_slides():
    prs = Presentation(str(PPTX))
    slides = []
    for page, slide in enumerate(prs.slides, start=1):
        paragraphs = []
        sizes = []
        tables = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    txt = "".join(r.text for r in p.runs).strip()
                    if not txt:
                        continue
                    paragraphs.append(txt)
                    size = max([(r.font.size.pt if r.font.size else 0) for r in p.runs] or [0])
                    sizes.append((size, txt))
            if getattr(shape, "has_table", False) and shape.has_table:
                rows = []
                for row in shape.table.rows:
                    rows.append([cell.text.strip() for cell in row.cells])
                tables.append(rows)
        title = ""
        best = -1
        for size, txt in sizes:
            if re.fullmatch(r"\d{2}", txt):
                continue
            if size > best:
                best = size
                title = txt
        notes = ""
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text.strip()
        slides.append({
            "page": page,
            "title": title,
            "paragraphs": paragraphs,
            "tables": tables,
            "notes": notes,
            "text": "\n".join(paragraphs + [c for t in tables for r in t for c in r]),
        })
    return prs, slides


def check_ac1(slides, results):
    total = len(slides)
    ok_pages = 25 <= total <= 30
    results.append(("AC1", "课件总页数", "读取 PPTX 幻灯片数量", "25 至 30 页",
                    "%d 页" % total, "docs/checks/verify.log", ok_pages))
    no_notes = [s["page"] for s in slides if len(s["notes"]) < MIN_NOTES]
    shortest = min(slides, key=lambda s: len(s["notes"]))
    ok_notes = not no_notes
    results.append(("AC1", "每页讲师备注", "逐页读取备注文本并按字数校验（阈值 %d 字）" % MIN_NOTES,
                    "%d 页全部有备注" % total,
                    "%d/%d 页有备注；最短 %d 字（第 %d 页）" % (total - len(no_notes), total,
                                                              len(shortest["notes"]), shortest["page"]),
                    "docs/checks/verify.log", ok_notes))
    return ok_pages and ok_notes


def check_ac2(slides, results):
    found = {}
    for status in STATUSES:
        hit = None
        for s in slides:
            for p in s["paragraphs"]:
                if p.startswith(status + "：") and len(p) >= MIN_STATUS_PARA:
                    hit = (s["page"], len(p))
                    break
            if hit:
                break
        found[status] = hit
    detail = "；".join("%s(P%s,%d字)" % (k, v[0], v[1]) if v else "%s(未命中)" % k
                       for k, v in found.items())
    ok = all(found.values())
    results.append(("AC2", "六种状态说明",
                    "逐状态查找以状态名开头且不少于 %d 字的正文段落" % MIN_STATUS_PARA,
                    "六种状态各有一段说明",
                    "%d/6 命中：%s" % (sum(1 for v in found.values() if v), detail),
                    "docs/checks/verify.log", ok))
    return ok


def check_ac3(slides, results):
    case_pages = [s for s in slides if "案例" in s["title"]]
    stage_info = {}
    for stage in STAGES:
        for s in case_pages:
            for rows in s["tables"]:
                for row in rows:
                    if row and row[0].strip() == stage:
                        action = row[2] if len(row) > 2 else ""
                        stage_info[stage] = (s["page"], len(action), action)
    order_ok = True
    pages = [stage_info[s][0] for s in STAGES if s in stage_info]
    if len(pages) == len(STAGES) and pages != sorted(pages):
        order_ok = False
    chars_ok = all(v[1] >= MIN_STAGE_CHARS for v in stage_info.values())
    ok = len(stage_info) == len(STAGES) and order_ok and chars_ok and bool(case_pages)
    detail = "；".join("%s(P%d,%d字)" % (s, stage_info[s][0], stage_info[s][1])
                       if s in stage_info else "%s(缺)" % s for s in STAGES)
    results.append(("AC3", "案例五环节",
                    "读取案例页表格，按行首环节列校验顺序与关键动作字数",
                    "立项、发布、签到、复盘、商机抽取齐全且顺序正确",
                    "%d/5 命中：%s；顺序%s" % (len(stage_info), detail, "正确" if order_ok else "错误"),
                    "docs/checks/verify.log", ok))
    return ok


def parse_toc(slides):
    toc = next((s for s in slides if s["title"] == "目录"), None)
    if toc is None:
        return None, {}
    mapping = {}
    current = None
    for p in toc["paragraphs"]:
        m = re.fullmatch(r"(\d{2})", p)
        if m:
            current = int(m.group(1))
            continue
        m = re.search(r"第\s*(\d+)\s*页", p)
        if m and current is not None and current not in mapping:
            mapping[current] = int(m.group(1))
    return toc, mapping


def chapter_pages(slides):
    pages = {}
    for s in slides:
        for p in s["paragraphs"]:
            m = re.fullmatch(r"第\s*(\d+)\s*章\s*.*", p)
            if m:
                pages[int(m.group(1))] = s["page"]
    return pages


def check_ac4(slides, results):
    toc, mapping = parse_toc(slides)
    actual = chapter_pages(slides)
    mismatches = []
    for no in range(1, 9):
        if mapping.get(no) != actual.get(no):
            mismatches.append("第%d章 目录%s/实际%s" % (no, mapping.get(no), actual.get(no)))
    title_ok = True
    for no, page in actual.items():
        slide = next(s for s in slides if s["page"] == page)
        expected = CHAPTER_TITLES[no - 1]
        if expected not in slide["title"] and expected not in slide["text"]:
            title_ok = False
    ok = len(actual) == 8 and len(mapping) == 8 and not mismatches and title_ok and toc is not None
    results.append(("AC4", "八章节页与标题",
                    "扫描章节页的章节标记，并与章节标题清单比对",
                    "八章各有章节页，标题与目录一致",
                    "%d/8 章节页；标题%s" % (len(actual), "一致" if title_ok else "不一致"),
                    "docs/checks/verify.log", ok))
    results.append(("AC4", "目录页码",
                    "解析目录页的八条页码，与章节页实际页码逐一比对",
                    "目录所列页码与章节页一致",
                    "%d/8 条页码；%s" % (len(mapping), "全部一致" if not mismatches else "；".join(mismatches)),
                    "docs/checks/verify.log", ok))
    return ok


def pdf_page_count():
    try:
        from pypdf import PdfReader
    except Exception:
        return None
    if not PDF.exists():
        return None
    try:
        return len(PdfReader(str(PDF)).pages)
    except Exception:
        return None


def main():
    if not PPTX.exists():
        print("PPTX not found:", PPTX)
        return 1
    prs, slides = load_slides()
    results = []
    ok1 = check_ac1(slides, results)
    ok2 = check_ac2(slides, results)
    ok3 = check_ac3(slides, results)
    ok4 = check_ac4(slides, results)
    all_ok = ok1 and ok2 and ok3 and ok4

    CHECKS.mkdir(parents=True, exist_ok=True)
    lines = []
    lines.append("课件校验明细 log")
    lines.append("文件：%s" % PPTX.name)
    lines.append("幻灯片总数：%d" % len(slides))
    pdf_pages = pdf_page_count()
    lines.append("PDF 页数：%s" % (pdf_pages if pdf_pages is not None else "未读取（缺少 pypdf 或 PDF）"))
    lines.append("")
    for ac, item, method, expect, actual, evidence, ok in results:
        lines.append("[%s] %s" % (ac, item))
        lines.append("  方法：%s" % method)
        lines.append("  预期：%s" % expect)
        lines.append("  实测：%s" % actual)
        lines.append("  结论：%s" % ("PASS" if ok else "FAIL"))
        lines.append("")
    passed = sum(1 for r in results if r[6])
    lines.append("汇总：%d/%d 项通过，总体 %s" % (passed, len(results), "PASS" if all_ok else "FAIL"))
    if pdf_pages is not None:
        lines.append("PDF 页数与幻灯片页数%s" % ("一致" if pdf_pages == len(slides) else "不一致"))
    (CHECKS / "verify.log").write_text("\n".join(lines), encoding="utf-8")

    ac_lines = ["检查项 | 方法 | 预期 | 实测 | 证据文件"]
    for ac, item, method, expect, actual, evidence, ok in results:
        ac_lines.append("%s %s | %s | %s | %s | %s" % (ac, item, method, expect, actual, evidence))
    ac_lines.append("总体结论 | 四项验收标准逐条校验 | 全部通过 | %s | docs/checks/verify.log"
                    % ("PASS" if all_ok else "FAIL"))
    (CHECKS / "ac-evidence.log").write_text("\n".join(ac_lines), encoding="utf-8")

    print("\n".join(lines))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
