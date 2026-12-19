#!/usr/bin/env python3
"""安装验收：检查宿主技能目录里的本仓技能是否与仓库逐文件一致（单入口结构）。

与 `install_skills.py` 共用同一套宿主目录探测逻辑 —— 每个探测到的候选根都查一遍，
不会因为"机器上有两个配置根"而漏查装错的那一份。

用法：
  python scripts/verify_install.py             # 查所有探测到的宿主
  python scripts/verify_install.py claude      # 只查 Claude Code
  python scripts/verify_install.py minimax     # 只查 MiniMax Code

判定项：
  1. 唯一入口 skill-ecommercial 已安装且含 SKILL.md
  2. 文件集合与仓库完全一致（多一个或少一个都算不一致）
  3. 每个文件的内容与仓库一致（SHA256）—— 挡住"文件同名但内容是旧版"
  4. SKILL.md 的 frontmatter 只有 name + description，且 name 与目录名一致
  5. 宿主里不再残留旧的 19 个独立模块技能（目录含 SKILL.md 且 name==目录名）

退出码：0 = 全部通过，1 = 有不一致，2 = 用法错误。
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from install_skills import (  # noqa: E402
    ENTRY_NAME, HOSTS, candidate_dirs, frontmatter_name, legacy_module_names,
    pick_dir, source_skills,
)

REPO = Path(__file__).resolve().parent.parent
SKILLS_SRC = REPO / "skills"

FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
KEY_RE = re.compile(r"^([A-Za-z_-]+):", re.M)
NAME_RE = re.compile(r"^name:\s*(.+)$", re.M)


def skill_files(root: Path) -> list[Path]:
    """技能目录下的全部文件（排除 __pycache__ 与字节码）。"""
    return sorted(
        p.relative_to(root)
        for p in root.rglob("*")
        if p.is_file()
        and "__pycache__" not in p.parts
        and p.suffix not in (".pyc", ".pyo")
    )


def file_manifest(root: Path) -> dict[str, str]:
    """相对路径 → SHA256。用来同时判"文件在不在"和"内容对不对"。"""
    out: dict[str, str] = {}
    for rel in skill_files(root):
        try:
            out[rel.as_posix()] = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        except OSError:
            out[rel.as_posix()] = "__unreadable__"
    return out


def manifest_diff(src: Path, dst: Path) -> tuple[list[str], list[str]]:
    """返回 (仅在一边存在的文件, 内容不同的文件)。"""
    a, b = file_manifest(src), file_manifest(dst)
    only_a = sorted(set(a) - set(b))
    only_b = sorted(set(b) - set(a))
    changed = sorted(k for k in (set(a) & set(b)) if a[k] != b[k])
    return only_a + only_b, changed


def frontmatter_ok(skill_md: Path, expected_name: str) -> bool:
    if not skill_md.is_file():
        return False
    m = FM_RE.match(skill_md.read_text(encoding="utf-8"))
    if not m:
        return False
    keys = KEY_RE.findall(m.group(1))
    if sorted(keys) != ["description", "name"]:
        return False
    nm = NAME_RE.search(m.group(1))
    return bool(nm) and nm.group(1).strip() == expected_name


def legacy_residue(dest: Path, legacy_modules: list[str]) -> list[str]:
    out = []
    for mod in legacy_modules:
        p = dest / mod
        if p.is_dir() and (p / "SKILL.md").is_file() and frontmatter_name(p / "SKILL.md") == mod:
            out.append(mod)
    return out


def check_host(host: str, dest: Path, mod_names: list[str]) -> list[str]:
    fails: list[str] = []
    print("=" * 78)
    print(f"宿主    : {host}  →  {dest}")
    print("=" * 78)

    if not dest.is_dir():
        print(f"  [跳过] 目录不存在：{dest}")
        return fails

    src = SKILLS_SRC / ENTRY_NAME
    dst = dest / ENTRY_NAME
    if not dst.is_dir():
        fails.append(f"{host}: 缺少唯一入口技能 {ENTRY_NAME}")
        print(f"  !!  {ENTRY_NAME:<24s} 未安装")
    else:
        only, changed = manifest_diff(src, dst)
        fm_ok = frontmatter_ok(dst / "SKILL.md", ENTRY_NAME)
        files = skill_files(dst)
        n_ch = len([f for f in files if f.parts and f.parts[0] == "chapters"])
        n_mod = len([f for f in files if len(f.parts) >= 3 and f.parts[0] == "references"
                     and f.parts[-1] == "GUIDE.md"])
        status = "OK " if (not only and not changed and fm_ok) else "!! "
        print(f"  {status} {ENTRY_NAME:<24s} 文件 {len(files):3d}  模块 {n_mod}  章 {n_ch}"
              + ("" if fm_ok else "  frontmatter异常")
              + ("" if not changed else f"  内容不同 {len(changed)} 个"))
        if only:
            fails.append(f"{host}: {ENTRY_NAME} 文件集合不一致（多/少：{[str(x) for x in only][:5]}）")
        if changed:
            fails.append(f"{host}: {ENTRY_NAME} 内容与仓库不一致（{[str(x) for x in changed][:5]}）")
        if not fm_ok:
            fails.append(f"{host}: {ENTRY_NAME} frontmatter 不是 name+description 或 name 与目录名不符")

    residue = legacy_residue(dest, mod_names)
    print(f"  旧独立技能残留: {len(residue)}" + (f"  {residue[:5]}" if residue else ""))
    if residue:
        fails.append(f"{host}: 宿主仍残留旧独立技能 {residue[:5]}（共 {len(residue)} 个），"
                     f"重跑 install_skills.py --host {host} --force 清理")
    return fails


def main() -> int:
    ap = argparse.ArgumentParser(description="校验宿主里的 skill-ecommercial 是否与仓库一致")
    ap.add_argument("host", nargs="?", choices=sorted(HOSTS) + ["all"], default="all",
                    help="只校验指定宿主（默认全部）")
    args = ap.parse_args()

    if not SKILLS_SRC.is_dir():
        print(f"[错误] 找不到 {SKILLS_SRC}", file=sys.stderr)
        return 2

    src_names = source_skills()
    if src_names != [ENTRY_NAME]:
        print(f"[错误] 单入口约定要求 skills/ 下只有唯一的 {ENTRY_NAME}（含 SKILL.md），"
              f"实际为：{src_names}", file=sys.stderr)
        return 2
    mod_names = legacy_module_names()

    targets = sorted(HOSTS) if args.host == "all" else [args.host]
    all_fails: list[str] = []
    checked = 0

    for host in targets:
        dests = [p for p in candidate_dirs(host) if p.is_dir()]
        for dest in dests:
            has_ours = (dest / ENTRY_NAME / "SKILL.md").is_file() or bool(legacy_residue(dest, mod_names))
            if not has_ours:
                print("=" * 78)
                print(f"宿主    : {host}  →  {dest}")
                print("=" * 78)
                print("  [跳过] 该目录下没有本仓技能（可能是空壳目录）")
                print()
                continue
            checked += 1
            all_fails += check_host(host, dest, mod_names)
            print()

    if checked == 0:
        print("没有找到装过本仓技能的宿主目录 —— 先跑 install_skills.py 装一次。")
        return 1

    print("=" * 78)
    if all_fails:
        print("❌ 验收未通过：")
        for f in all_fails:
            print("   -", f)
        print()
        print("修复：重跑安装脚本并加 --force，装过的每个宿主都要跑一遍。")
        return 1
    print(f"✅ 验收通过：{checked} 个宿主、唯一入口 {ENTRY_NAME}"
          f"（内部模块 {len(mod_names)} 个），文件与仓库一致、frontmatter 均为 name+description、无旧独立技能残留")
    return 0


if __name__ == "__main__":
    sys.exit(main())
