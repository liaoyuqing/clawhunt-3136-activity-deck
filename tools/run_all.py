"""一键重建与校验：线框示意图、PPTX、PDF、讲师备注、校验日志。

用法：python tools/run_all.py
依赖：python-pptx、matplotlib；导出 PDF 优先调用本机 PowerPoint，失败时改用 reportlab 备用渲染。
日志会去掉本机路径，只保留仓库内相对路径。
"""
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
CHECKS = BASE / "docs" / "checks"
LOG = CHECKS / "pipeline.log"
SEP = chr(92)


def scrub(text):
    text = text.replace(str(BASE), ".")
    text = text.replace(sys.executable, "python")
    text = re.sub(r"[A-Za-z]:" + re.escape(SEP) + r"[^\s\"\']*", "<path>", text)
    text = re.sub(r"[A-Za-z]:/[^\s\"\']*", "<path>", text)
    return text


def run(cmd, log):
    log.append("$ " + " ".join(scrub(part) for part in cmd))
    proc = subprocess.run(cmd, cwd=str(BASE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    log.append(scrub(((proc.stdout or "") + (proc.stderr or "")).strip()))
    log.append("exit=%d" % proc.returncode)
    log.append("")
    return proc.returncode


def main():
    CHECKS.mkdir(parents=True, exist_ok=True)
    log = ["课件重建日志（由 tools/run_all.py 生成，路径已替换为相对路径）", ""]
    steps = [
        [sys.executable, "tools/make_wireframes.py"],
        [sys.executable, "tools/build_deck.py"],
    ]
    for step in steps:
        if run(step, log) != 0:
            LOG.write_text("\n".join(log), encoding="utf-8")
            print("step failed:", step)
            return 1
    pdf_ok = run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                  "-File", "tools/export_pdf.ps1"], log) == 0
    if not pdf_ok:
        log.append("PowerPoint 导出失败，改用 reportlab 备用渲染")
        run([sys.executable, "tools/render_pdf_fallback.py"], log)
    for step in ([sys.executable, "tools/export_notes.py"],
                 [sys.executable, "tools/verify_pptx.py"],
                 [sys.executable, "tools/security_scan.py"]):
        if run(step, log) != 0:
            LOG.write_text("\n".join(log), encoding="utf-8")
            print("step failed:", step)
            return 1
    LOG.write_text("\n".join(log), encoding="utf-8")
    print("全部步骤完成，日志见 docs/checks/pipeline.log")
    return 0


if __name__ == "__main__":
    sys.exit(main())
