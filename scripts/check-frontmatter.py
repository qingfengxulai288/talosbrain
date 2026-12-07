#!/usr/bin/env python3
"""TalosBrain 外脑库结构校验：frontmatter 四字段 + 命名规范。

对照 `DIRECTORY-SPEC.md`：
- 每篇正式笔记顶部有 YAML frontmatter，含 title / created / status / tags
- created 为 YYYY-MM-DD
- 文件名使用 `YYYY-MM-DD-主题名.md` 或 `主题名.md`，不含空格

用法（在你的外脑库根目录运行）：

    python scripts/check-frontmatter.py
    python scripts/check-frontmatter.py --brain ~/MyBrain

退出码：0 = 无 FAIL（可有 WARN）；1 = 存在 FAIL；2 = 库目录不存在。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REQUIRED = ("title", "created", "status", "tags")
KNOWN_STATUS = {"inbox", "active", "paused", "doing", "done", "archived", "evergreen"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SKIP_DIRS = {".obsidian", ".git"}
# 库根的系统/规范文件，不属于「正式笔记」
SYSTEM_FILES = {"README.md", "AGENTS.md", "DIRECTORY-SPEC.md", "START-HERE.md"}


def read_fm(path: Path) -> tuple[dict | None, str]:
    text = path.read_text(encoding="utf-8", errors="ignore").lstrip("\ufeff")
    lines = text.splitlines()
    if not lines:
        return None, "空文件"
    if lines[0].strip() != "---":
        return None, "首行不是 ---（缺 frontmatter）"
    fm: dict = {}
    closed = False
    in_tags = False
    for line in lines[1:80]:
        s = line.strip()
        if s == "---":
            closed = True
            break
        if s.startswith("title:"):
            fm["title"] = s.split(":", 1)[1].strip().strip("\"'")
            in_tags = False
        elif s.startswith("created:"):
            fm["created"] = s.split(":", 1)[1].strip().strip("\"'")
            in_tags = False
        elif s.startswith("status:"):
            fm["status"] = s.split(":", 1)[1].strip().strip("\"'")
            in_tags = False
        elif s.startswith("tags:"):
            rest = s.split(":", 1)[1].strip()
            if rest.startswith("["):
                fm["tags"] = [t.strip().strip("\"'") for t in rest.strip("[]").split(",") if t.strip()]
                in_tags = False
            elif rest:
                fm["tags"] = [t.strip().strip("\"'") for t in re.split(r"[,，]", rest) if t.strip()]
                in_tags = False
            else:
                fm["tags"] = []
                in_tags = True
        elif in_tags and s.startswith("-"):
            fm["tags"].append(s[1:].strip().strip("\"'"))
    if not closed:
        return None, "frontmatter 没有闭合的 ---"
    return fm, ""


def main() -> int:
    ap = argparse.ArgumentParser(description="TalosBrain 库结构校验")
    ap.add_argument("--brain", default=".", help="外脑库根目录（默认当前目录）")
    args = ap.parse_args()
    brain = Path(args.brain).expanduser().resolve()
    if not brain.is_dir():
        print(f"[FAIL] 库不存在：{brain}", file=sys.stderr)
        return 2

    files = [p for p in sorted(brain.rglob("*.md")) if not any(part in SKIP_DIRS for part in p.parts)]
    fails: list[str] = []
    warns: list[str] = []

    for p in files:
        rel = p.relative_to(brain)
        if p.name in SYSTEM_FILES:
            continue
        is_template = rel.parts and rel.parts[0] == "99-模板"
        fm, err = read_fm(p)
        if fm is None:
            fails.append(f"{rel}: {err}")
            continue

        if is_template:
            if "title" not in fm and "{{" not in p.read_text(encoding="utf-8", errors="ignore"):
                warns.append(f"{rel}: 模板缺少 title")
        else:
            for key in REQUIRED:
                val = fm.get(key)
                if key not in fm or val == "" or (isinstance(val, list) and not val):
                    fails.append(f"{rel}: 缺少字段 {key}")
            created = fm.get("created", "")
            if created and not DATE_RE.match(created):
                fails.append(f"{rel}: created 格式不是 YYYY-MM-DD（当前 {created!r}）")
            status = fm.get("status", "")
            if status and status not in KNOWN_STATUS:
                warns.append(f"{rel}: status={status!r} 不在建议集合 {sorted(KNOWN_STATUS)}")

        name = p.name
        if " " in name:
            fails.append(f"{rel}: 文件名含空格")
        if not re.match(r"^[\w\u4e00-\u9fa5\-（）().,·]+\.md$", name):
            warns.append(f"{rel}: 文件名含少见字符，建议只用中英文、数字、-")

    print("==== TalosBrain 库结构校验 ====")
    print(f"库：{brain}")
    print(f"扫描：{len(files)} 篇 md\n")
    for f in fails:
        print(f"[FAIL] {f}")
    for w in warns:
        print(f"[WARN] {w}")
    if not fails and not warns:
        print("全部通过，无 FAIL / WARN。")
    print(f"\n汇总：FAIL {len(fails)} · WARN {len(warns)} · 通过 {len(files) - len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
