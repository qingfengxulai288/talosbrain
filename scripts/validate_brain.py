#!/usr/bin/env python3
"""TalosBrain v1 仓库完整性与脱敏安全校验脚本（零外部依赖）。

两种模式：
  python scripts/validate_brain.py                   # 校验本仓库（文件齐全 + 模板结构 + 脱敏）
  python scripts/validate_brain.py --vault ~/MyBrain # 校验你自己的外脑库结构 + 脱敏
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REQUIRED_ROOT_FILES = [
    "README.md",
    "START-HERE.md",
    "LICENSE",
    ".gitignore",
    "workflows/AGENTS.md",
    "workflows/PROMPTS.md",
    "scripts/init_brain.py",
    "scripts/validate_brain.py",
    ".github/ISSUE_TEMPLATE/unlock-checkin.yml",
    ".github/ISSUE_TEMPLATE/contribution.yml",
]

REQUIRED_VAULT_PATHS = [
    "DIRECTORY-SPEC.md",
    # 00-收件箱/欢迎来到你的第二外脑.md 是示例笔记（文案里写了「你随时可以删除」），
    # 因此不列入必需文件，否则用户按提示删掉它之后校验会一直失败。
    "01-项目/示例-我的第一个星链项目.md",
    "02-领域与知识/README.md",
    "03-复盘与洞察/README.md",
    "99-模板/笔记模板.md",
    "99-模板/项目卡模板.md",
    "99-模板/复盘模板.md",
]

LEAK_PATTERNS = [
    re.compile(r"/Users/[A-Za-z0-9._-]+/"),
    re.compile(r"C:\\\\Users\\\\[A-Za-z0-9._-]+\\\\"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"sanctum\.ontos"),
]


def main() -> int:
    ap = argparse.ArgumentParser(description="TalosBrain 完整性与脱敏校验")
    ap.add_argument(
        "--vault",
        metavar="路径",
        help="校验指定的个人外脑库目录（默认校验本仓库及其 vault-template）",
    )
    args = ap.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    errors: list[str] = []

    if args.vault:
        vault_dir = Path(args.vault).expanduser().resolve()
        if not vault_dir.is_dir():
            print(f"[FAIL] 库目录不存在：{vault_dir}", file=sys.stderr)
            return 2
        scan_root = vault_dir
        mode = f"个人外脑库 {vault_dir}"
    else:
        vault_dir = repo_root / "vault-template"
        scan_root = repo_root
        mode = "仓库模板"
        for rel in REQUIRED_ROOT_FILES:
            if not (repo_root / rel).is_file():
                errors.append(f"缺少必需文件：{rel}")

    for rel in REQUIRED_VAULT_PATHS:
        if not (vault_dir / rel).is_file():
            errors.append(f"缺少模板文件：{rel}")

    checked_files = 0
    for path in scan_root.rglob("*"):
        if not path.is_file() or ".git" in path.parts or ".obsidian" in path.parts:
            continue
        if path.name == "validate_brain.py":
            continue
        if path.suffix.lower() not in {".md", ".py", ".yml", ".yaml", ".json", ".txt", ""}:
            continue
        checked_files += 1
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pat in LEAK_PATTERNS:
            if pat.search(text):
                errors.append(f"检测到敏感模式 {pat.pattern}：{path.relative_to(scan_root)}")

    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    core = 0 if args.vault else len(REQUIRED_ROOT_FILES)
    print(
        f"[OK] TalosBrain v1 校验通过（{mode}）：核心文件={core} · "
        f"模板文件={len(REQUIRED_VAULT_PATHS)} · 脱敏扫描={checked_files} 文件（0 泄露）。"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
