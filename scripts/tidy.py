#!/usr/bin/env python3
"""TalosBrain 收件箱自动落位（建库之后的日常维护）。

按笔记 frontmatter 里的 tags / status，把 `00-收件箱/` 里的笔记归档到对应业务目录，
避免「建完库很爽，三天后全堆在收件箱」的常见结局。

用法（在你的外脑库根目录运行）：

    python scripts/tidy.py                  # 演练：只打印计划
    python scripts/tidy.py --apply          # 真正移动文件
    python scripts/tidy.py --brain ~/MyBrain --apply

零外部依赖，Windows / macOS / Linux 通用。
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

INBOX = "00-收件箱"

# 命中优先级：从上到下，先命中先归档
RULES: list[tuple[str, set[str]]] = [
    ("03-复盘与洞察", {"复盘", "周复盘", "月复盘", "总结", "retro", "review", "洞察"}),
    ("01-项目", {"项目", "project", "进行中", "doing"}),
    ("02-领域与知识", {"知识", "规范", "索引", "手册", "知识卡", "方法论", "knowledge", "reference"}),
]

DONE_STATUS = {"done", "archived", "完成", "已归档"}


def parse_frontmatter(path: Path) -> dict | None:
    """读取最小 YAML frontmatter；没有 frontmatter 返回 None。"""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fm: dict = {"title": "", "created": "", "status": "", "tags": []}
    in_tags = False
    for line in lines[1:60]:
        s = line.strip()
        if s == "---":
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
                fm["tags"] = [t.strip().strip("\"'") for t in rest.split(",") if t.strip()]
                in_tags = False
            else:
                fm["tags"] = []
                in_tags = True
        elif in_tags and s.startswith("-"):
            fm["tags"].append(s[1:].strip().strip("\"'"))
    return fm


def decide(fm: dict) -> tuple[str | None, str]:
    tags = set(fm.get("tags") or [])
    for target, keys in RULES:
        hit = tags & keys
        if hit:
            return target, f"tags 命中 {sorted(hit)}"
    if fm.get("status") in DONE_STATUS:
        return None, f"status={fm['status']} 但 tags 无归属线索，先留在收件箱"
    return None, "status=inbox 且无归档线索 → 保留"


def main() -> int:
    ap = argparse.ArgumentParser(description="TalosBrain 收件箱自动落位")
    ap.add_argument("--brain", default=".", help="外脑库根目录（默认当前目录）")
    ap.add_argument("--apply", action="store_true", help="真正移动文件（默认只演练）")
    args = ap.parse_args()

    brain = Path(args.brain).expanduser().resolve()
    inbox = brain / INBOX
    if not inbox.is_dir():
        print(f"[FAIL] 收件箱不存在：{inbox}", file=sys.stderr)
        print("      请把 --brain 指向你的外脑库根目录（含 00-收件箱 的那一层）", file=sys.stderr)
        return 2

    notes = sorted(p for p in inbox.glob("*.md") if p.is_file())
    print(f"==== TalosBrain 收件箱自动落位（{'执行' if args.apply else '演练'}）====")
    print(f"库：{brain}")
    print(f"待处理：{len(notes)} 篇\n")

    moved = kept = skipped = 0
    for p in notes:
        fm = parse_frontmatter(p)
        if fm is None:
            skipped += 1
            print(f"[跳过] {p.name}（没有 frontmatter，无法判断归属）")
            continue

        target, why = decide(fm)
        if target is None:
            kept += 1
            print(f"[保留] {p.name} — {why}")
            continue

        dest_dir = brain / target
        dest = dest_dir / p.name
        if dest.exists():
            skipped += 1
            print(f"[冲突] {p.name} → {target}/ 已存在同名文件，跳过")
            continue

        if args.apply:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(dest))
            moved += 1
            print(f"[移动] {p.name} → {target}/（{why}）")
        else:
            moved += 1
            print(f"[计划] {p.name} → {target}/（{why}）")

    print(f"\n汇总：{'已移动' if args.apply else '将移动'} {moved} · 保留 {kept} · 跳过 {skipped}")
    if not args.apply and moved:
        print("确认无误后执行：python scripts/tidy.py --apply")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
