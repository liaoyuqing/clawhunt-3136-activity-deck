"""仓库自检：扫描本机绝对路径、密钥前缀、占位词与敏感串。

用法：python tools/security_scan.py
输出：docs/checks/security-scan.log；有命中时退出码 1。
本脚本自身与扫描结果文件不参与扫描，避免规则字符串自命中。
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
LOG = BASE / "docs" / "checks" / "security-scan.log"
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache"}
SKIP_SUFFIX = {".pptx", ".pdf", ".png", ".jpg", ".webp", ".pyc"}
SKIP_FILES = {"tools/security_scan.py", "docs/checks/security-scan.log"}

PATTERNS = [
    ("平台密钥前缀", re.compile(r"cph_[0-9a-f]{8,}")),
    ("GitHub 令牌前缀", re.compile(r"gh[pou]_[A-Za-z0-9]{8,}")),
    ("授权头", re.compile(r"authorization\s*:\s*bearer", re.I)),
    ("40 位提交哈希", re.compile(r"\b[0-9a-f]{40}\b")),
    ("本机绝对路径", re.compile(r"[A-Za-z]:" + re.escape(chr(92)))),
    ("本地回环地址", re.compile(r"localhost|127\.0\.0\.1|0\.0\.0\.0")),
    ("裸 IPv4 地址", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("占位词", re.compile(r"\bTODO\b|\bFIXME\b|placeholder|lorem ipsum", re.I)),
    ("历史工作目录", re.compile(r"AI接单|Clawhunt[\\/]delivery")),
]


def iter_files():
    for path in BASE.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIX:
            continue
        if path.relative_to(BASE).as_posix() in SKIP_FILES:
            continue
        yield path


def main():
    hits = []
    scanned = 0
    for path in iter_files():
        rel = path.relative_to(BASE).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        for lineno, line in enumerate(text.splitlines(), start=1):
            for name, pattern in PATTERNS:
                if pattern.search(line):
                    hits.append("%s:%d  %s  %s" % (rel, lineno, name, line.strip()[:120]))
    lines = ["仓库安全检查（由 tools/security_scan.py 生成）",
             "扫描文件数：%d，跳过二进制与扫描自身" % scanned,
             "规则：%s" % "、".join(p[0] for p in PATTERNS),
             ""]
    if hits:
        lines.append("命中 %d 处：" % len(hits))
        lines.extend(hits)
    else:
        lines.append("命中 0 处，检查通过。")
    LOG.parent.mkdir(parents=True, exist_ok=True)
    LOG.write_text("\n".join(lines), encoding="utf-8")
    print("扫描文件 %d 个，命中 %d 处" % (scanned, len(hits)))
    return 0 if not hits else 1


if __name__ == "__main__":
    sys.exit(main())
