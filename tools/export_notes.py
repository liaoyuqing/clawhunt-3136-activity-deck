"""从 PPTX 导出讲师备注为 Markdown，便于打印与审阅。

运行：python tools/export_notes.py
输出：docs/INSTRUCTOR-NOTES.md
"""
from pathlib import Path

from pptx import Presentation

BASE = Path(__file__).resolve().parents[1]
PPTX = BASE / "deck" / "clawhunt-3136-activity-ops-training.pptx"
OUT = BASE / "docs" / "INSTRUCTOR-NOTES.md"


def slide_title(slide):
    best = (-1, "")
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for p in shape.text_frame.paragraphs:
            txt = "".join(r.text for r in p.runs).strip()
            if not txt or txt.isdigit():
                continue
            size = max([(r.font.size.pt if r.font.size else 0) for r in p.runs] or [0])
            if size > best[0]:
                best = (size, txt)
    return best[1]


def main():
    prs = Presentation(str(PPTX))
    lines = ["# 讲师备注（逐页）",
             "",
             "本文件由 tools/export_notes.py 从 PPTX 的备注页导出，与课件逐页对应。",
             "每页备注包含讲授时长、讲解要点与互动提示，可直接打印作为讲稿。",
             ""]
    total_chars = 0
    for i, slide in enumerate(prs.slides, start=1):
        title = slide_title(slide)
        note = ""
        if slide.has_notes_slide:
            note = slide.notes_slide.notes_text_frame.text.strip()
        total_chars += len(note)
        lines.append("## 第 %d 页  %s" % (i, title))
        lines.append("")
        lines.append(note if note else "（本页无备注）")
        lines.append("")
    lines.insert(4, "共 %d 页，备注合计 %d 字。" % (len(prs.slides._sldIdLst), total_chars))
    lines.insert(5, "")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote %s (%d slides, %d note chars)" % (OUT.name, len(prs.slides._sldIdLst), total_chars))


if __name__ == "__main__":
    main()
