#!/usr/bin/env python3
"""docs/技能备份/ 与 skills/ 的同步校验（单入口结构）。

仓库里有一份「技能入口正文备份」，镜像单入口布局：
    docs/技能备份/skill-ecommercial/SKILL.md
    docs/技能备份/skill-ecommercial/references/<module>/GUIDE.md
共 1 + 19 = 20 份，分别是 skills/ 下同名文件的**同步副本**，唯一区别是相对链接被
改写成指向仓库里的 skills/ 权威副本（按备份文件实际所在深度用相对路径），
这样在 GitHub 上直接点开备份文件也能跳到对应章节。

为什么要两份：
- `skills/` 是**权威副本**，宿主装的是它，门禁扫的是它；
- `docs/技能备份/` 是**可读副本**，给不装技能、只想在网页上翻的人看。

因为是副本，就必须有防漂移的门禁，否则副本会悄悄过期。本脚本就是那道门：
重新从 `skills/` 生成期望内容，逐字节比对 `docs/技能备份/`，不一致就报错退出。

用法：
    python scripts/verify_docs_backup.py            # 校验（CI 用），漂移退出码 1
    python scripts/verify_docs_backup.py --write    # 重新生成备份（并清理过期副本）
"""
from __future__ import annotations

import argparse
import posixpath
import re
import sys
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
ENTRY = "skill-ecommercial"
BACKUP = REPO / "docs" / "技能备份"
README_NAME = "README.md"

# 只改写仓库内的相对链接（任意后缀，不只是 .md）；http(s)、锚点、绝对路径、mailto 一律不动
LINK_RE = re.compile(r"\]\((?!https?://|mailto:|#|/)([^)\s]+)\)")


def _rewrite_line(line: str, src_dir: PurePosixPath, dst_dir: PurePosixPath) -> str:
    def sub(m: re.Match[str]) -> str:
        target = m.group(1)
        head, sep, frag = target.partition("#")
        if not head:
            return m.group(0)
        repo_target = posixpath.normpath((src_dir / head).as_posix())
        rel = posixpath.relpath(repo_target, dst_dir.as_posix())
        return f"]({rel}{sep}{frag})"
    return LINK_RE.sub(sub, line)


def rewrite(text: str, src_rel: str, dst_rel: str) -> str:
    """把相对链接改写成从备份位置指向仓库 skills/ 权威副本的相对路径。

    围栏代码块里的内容不动（示例文本）。
    """
    src_dir = PurePosixPath(src_rel).parent
    dst_dir = PurePosixPath(dst_rel).parent
    out: list[str] = []
    in_fence = False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        out.append(line if in_fence else _rewrite_line(line, src_dir, dst_dir))
    return "".join(out)


def backup_items() -> list[tuple[Path, Path]]:
    """(源文件, 备份文件) 清单：入口 SKILL.md + 每个内部模块的 GUIDE.md。"""
    entry = SKILLS / ENTRY
    items: list[tuple[Path, Path]] = []
    skill_md = entry / "SKILL.md"
    if skill_md.is_file():
        items.append((skill_md, BACKUP / ENTRY / "SKILL.md"))
    refs = entry / "references"
    if refs.is_dir():
        for mod in sorted(p for p in refs.iterdir() if p.is_dir()):
            guide = mod / "GUIDE.md"
            if guide.is_file():
                items.append((guide, BACKUP / ENTRY / "references" / mod.name / "GUIDE.md"))
    return items


def expected(src: Path, dst: Path) -> str:
    src_rel = src.relative_to(REPO).as_posix()
    dst_rel = dst.relative_to(REPO).as_posix()
    return rewrite(src.read_text(encoding="utf-8"), src_rel, dst_rel)


def main() -> int:
    ap = argparse.ArgumentParser(description="校验 / 生成 docs/技能备份")
    ap.add_argument("--write", action="store_true", help="重新生成备份而不是校验")
    args = ap.parse_args()

    items = backup_items()
    if not items:
        print("错误：skills/skill-ecommercial 下没有可备份的入口正文", file=sys.stderr)
        return 2

    want = {dst.resolve(): expected(src, dst) for src, dst in items}
    n_entry = sum(1 for src, _ in items if src.name == "SKILL.md")
    n_mod = len(items) - n_entry

    if args.write:
        for src, dst in items:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(expected(src, dst), encoding="utf-8")

        removed = 0
        keep = set(want)
        for p in sorted(BACKUP.rglob("*")):
            if not p.is_file():
                continue
            if p.resolve() in keep or p.resolve() == (BACKUP / README_NAME).resolve():
                continue
            p.unlink()
            removed += 1
        # 清理空目录（保留备份根与 README 所在目录）
        for d in sorted((p for p in BACKUP.rglob("*") if p.is_dir()),
                        key=lambda x: len(x.parts), reverse=True):
            try:
                d.rmdir()
            except OSError:
                pass

        print(f"已生成 {len(items)} 份备份（入口 {n_entry} + 模块 {n_mod}，"
              f"清理 {removed} 个过期文件）→ {BACKUP.relative_to(REPO)}")
        return 0

    problems: list[str] = []
    if not BACKUP.is_dir():
        print(f"错误：找不到 {BACKUP}", file=sys.stderr)
        return 1

    for p in sorted(BACKUP.rglob("*")):
        if not p.is_file():
            continue
        if p.resolve() == (BACKUP / README_NAME).resolve():
            continue
        if p.resolve() not in want:
            problems.append(f"备份里有仓库中已不存在的文件：{p.relative_to(REPO).as_posix()}")

    for src, dst in items:
        if not dst.is_file():
            problems.append(f"缺少备份：{dst.relative_to(REPO).as_posix()}")
            continue
        w = want[dst.resolve()]
        got = dst.read_text(encoding="utf-8")
        if w != got:
            wl, gl = w.splitlines(), got.splitlines()
            diff_at = next((i for i, (a, b) in enumerate(zip(wl, gl)) if a != b),
                           min(len(wl), len(gl)))
            problems.append(
                f"备份与源不一致：{dst.relative_to(REPO).as_posix()}（第 {diff_at + 1} 行起；"
                f"源 {len(wl)} 行 / 备份 {len(gl)} 行）")

    if problems:
        for p in problems:
            print(f"ERROR {p}")
        print(f"\n备份校验失败：{len(problems)} 处问题。"
              f"修完跑 `python scripts/verify_docs_backup.py --write` 重新生成。")
        return 1

    print(f"备份校验通过：{n_entry} 份入口 SKILL.md + {n_mod} 份模块 GUIDE.md"
          f"（共 {len(items)} 份）与 skills/ 逐字节一致。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
