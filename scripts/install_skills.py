#!/usr/bin/env python3
"""把本仓库的 skills/ 安装到某个 AI 宿主的技能目录。

本仓库是**单入口**结构：宿主里只注册唯一的 `skill-ecommercial` 技能，
19 个专项模块是它内部的 `references/<模块名>/GUIDE.md`，不再单独注册。
安装时会顺带把宿主里旧的 19 个独立技能目录移走（可恢复：移动到宿主 skills
同级的 `skills-legacy-backup-<时间戳>/`，不删除）。

支持两类宿主（两者都读 Anthropic Agent Skills 开放格式：`<name>/SKILL.md` + frontmatter）：

  claude   Claude Code / Claude Code 桌面版（cc-haha 等自建 harness 也走这一套）
           Windows : %USERPROFILE%\\.claude\\skills
           macOS   : ~/.claude/skills
           Linux   : ~/.claude/skills

  minimax  MiniMax Code
           活跃数据目录下的 %MINIMAX_HOME%\\skills（默认 %USERPROFILE%\\.minimax\\skills），
           同时兼容旧的双层路径 <user>\\.minimax\\.minimax\\skills；按数据根最近修改时间取活跃根
           也可用环境变量 MINIMAX_HOME 指向数据目录，或 MINIMAX_SKILLS_DIR 直接指定技能目录

用法：
  python scripts/install_skills.py --host claude --dry-run
  python scripts/install_skills.py --host claude
  python scripts/install_skills.py --host claude --force
  python scripts/install_skills.py --host minimax --mode symlink
  python scripts/install_skills.py --list-hosts

不写任何口令、不改宿主配置，只复制（或建符号链接）技能目录。
"""

import argparse
import datetime
import os
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS_SRC = REPO / "skills"
ENTRY_NAME = "skill-ecommercial"

# Claude Code 配置根的判据：含 sessions/ 或 projects/ 或 .claude.json 的那个才算"配置根"。
# 本机实测 C:\Users\Duanyi\.claude 与 E:\Users\Duanyi\.claude 并存且都命中判据，
# 只能靠**最近修改时间**区分谁在活跃（桌面版每天都在写的那份）。
_ACTIVE_MARKERS = ("sessions", "projects", ".claude.json", "shell-snapshots")


def _is_active_claude_root(p: Path) -> bool:
    if not p.is_dir():
        return False
    return any((p / m).exists() for m in _ACTIVE_MARKERS)


def _mtime(p: Path) -> float:
    try:
        return p.stat().st_mtime
    except OSError:
        return 0.0


def _dedupe_by_realpath(paths: list[Path]) -> list[Path]:
    """按 realpath 去重。

    本机实测 C:\\Users\\Duanyi\\.claude 是指向 E:\\Users\\Duanyi\\.claude 的符号链接，
    两个路径其实是同一处；不 dedupe 会让用户以为要装两份。
    """
    out, seen = [], set()
    for p in paths:
        try:
            key = str(Path(os.path.realpath(p))).lower()
        except OSError:
            key = str(p).lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def _claude_roots() -> list[Path]:
    """探测本机所有 Claude Code 配置根，最近被写过的排最前。"""
    found: list[Path] = []
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    if env:
        found.append(Path(env).expanduser())
    for drive in "CDEFG":
        base = Path(f"{drive}:/Users")
        if not base.is_dir():
            continue
        for user_dir in base.iterdir():
            if not user_dir.is_dir():
                continue
            c = user_dir / ".claude"
            if _is_active_claude_root(c):
                found.append(c)
    home_claude = Path.home() / ".claude"
    if _is_active_claude_root(home_claude):
        found.append(home_claude)
    found = _dedupe_by_realpath(found)
    found.sort(key=lambda p: -_mtime(p))
    return found


def _minimax_roots() -> list[Path]:
    """探测本机 MiniMax Code 的技能目录候选，活跃数据根排最前。

    本机实测存在两种布局：
      · 单层（activeDataDir 布局）：D:\\Users\\Duanyi\\.minimax\\skills   ← 运行中的宿主读这里
      · 双层（旧布局/兼容）：      E:\\Users\\Duanyi\\.minimax\\.minimax\\skills
    只认双层会把新版装到宿主根本不读的目录，所以两种都探测，按数据根最近修改时间排序。
    """
    explicit: list[Path] = []
    env = os.environ.get("MINIMAX_SKILLS_DIR")
    if env:
        explicit.append(Path(env).expanduser())
    home_env = os.environ.get("MINIMAX_HOME")
    if home_env:
        explicit.append(Path(home_env).expanduser() / "skills")
    found: list[Path] = []
    for drive in "CDEFG":
        base = Path(f"{drive}:/Users")
        if not base.is_dir():
            continue
        for user_dir in base.iterdir():
            if not user_dir.is_dir():
                continue
            for c in (user_dir / ".minimax" / "skills",
                      user_dir / ".minimax" / ".minimax" / "skills"):
                if c.is_dir():
                    found.append(c)
    for c in (Path.home() / ".minimax" / "skills",
              Path.home() / ".minimax" / ".minimax" / "skills"):
        if c.is_dir():
            found.append(c)
    uniq, seen = [], set()
    for p in explicit + found:
        key = str(p).lower()
        if key not in seen:
            seen.add(key)
            uniq.append(p)
    uniq = _dedupe_by_realpath(uniq)
    uniq.sort(key=lambda p: (0 if p in explicit else 1, -_mtime(p.parent)))
    return uniq


# 宿主标识 -> (显示名, 候选目录列表)
HOSTS = {
    "claude": ("Claude Code / cc-haha", None),
    "minimax": ("MiniMax Code", None),
}


def candidate_dirs(host: str) -> list[Path]:
    if host == "claude":
        return [p / "skills" for p in _claude_roots()]
    return _minimax_roots()


def _looks_populated(p: Path) -> bool:
    """目录下已经有像样的技能（至少一个含 SKILL.md 的子目录）。"""
    try:
        for child in p.iterdir():
            if child.is_dir() and (child / "SKILL.md").is_file():
                return True
    except OSError:
        pass
    return False


def pick_dir(host: str, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    cands = candidate_dirs(host)
    # 先要"有货"的目录，再要最近被写过的
    for p in cands:
        if p.exists() and _looks_populated(p):
            return p
    for p in cands:
        if p.exists():
            return p
    return cands[0] if cands else Path(host) / "skills"


def frontmatter_name(skill_md: Path) -> str | None:
    try:
        txt = skill_md.read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", txt, re.S)
    if not m:
        return None
    nm = re.search(r"^name:\s*(.+?)\s*$", m.group(1), re.M)
    return nm.group(1).strip().strip("\"'") if nm else None


def source_skills() -> list[str]:
    """skills/ 下含 SKILL.md 的技能目录名。"""
    return sorted(p.name for p in SKILLS_SRC.iterdir()
                  if p.is_dir() and (p / "SKILL.md").is_file())


def legacy_module_names() -> list[str]:
    refs = SKILLS_SRC / ENTRY_NAME / "references"
    if not refs.is_dir():
        return []
    return sorted(p.name for p in refs.iterdir() if p.is_dir())


def is_legacy_module_dir(path: Path, module: str) -> bool:
    """宿主的同名目录确实是本仓库旧的独立模块技能（有 SKILL.md 且 name==目录名）。"""
    return (path.is_dir() and (path / "SKILL.md").is_file()
            and frontmatter_name(path / "SKILL.md") == module)


def list_hosts():
    print("可用宿主与本机候选目录（★ = 推荐装这里）：\n")
    for host, (label, _) in HOSTS.items():
        print(f"[{host}] {label}")
        cands = candidate_dirs(host)
        if not cands:
            print("    （没探测到候选目录，可用 --dest 显式指定）")
        best = pick_dir(host, None)
        for p in cands:
            mark = "存在" if p.exists() else "不存在（会被创建）"
            n = len([c for c in p.iterdir()
                     if c.is_dir() and (c / "SKILL.md").is_file()]) if p.is_dir() else 0
            star = "★ " if str(p) == str(best) else "   "
            print(f"  {star}{p}   [{mark}]  已装 {n} 本")
        print()
    print("提示：★ 是脚本实际会写的位置。C 盘与 E 盘同时存在配置根时，")
    print("     以「已经装了技能的那个」为准 —— 有时其中一个是空壳或符号链接。")
    print("提示：本仓库只安装唯一入口 skill-ecommercial（19 个内部模块在 references/ 内，不单独注册）。")
    print()


def copy_tree(src: Path, dst: Path) -> None:
    """复制技能目录，跳过 __pycache__ / *.pyc。"""
    shutil.copytree(
        src, dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store"),
        dirs_exist_ok=True,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="安装 skill-ecommercial 到 AI 宿主")
    ap.add_argument("--host", choices=sorted(HOSTS) + ["auto"], default="auto",
                    help="目标宿主：claude / minimax / auto（默认 auto，按存在性挑）")
    ap.add_argument("--dest", help="显式指定目标目录，覆盖宿主默认路径")
    ap.add_argument("--only", help="只装指定技能；单入口结构下只接受 skill-ecommercial")
    ap.add_argument("--mode", choices=["copy", "symlink"], default="copy",
                    help="copy=复制（默认，任何平台都行）；symlink=建符号链接（省磁盘，Windows 需管理员）")
    ap.add_argument("--dry-run", action="store_true", help="只打印将要做什么")
    ap.add_argument("--list-hosts", action="store_true", help="列出本机可用的宿主目录")
    ap.add_argument("--force", action="store_true", help="目标已存在时覆盖（旧版本先移到备份目录）")
    args = ap.parse_args()

    if args.list_hosts:
        list_hosts()
        return 0

    if not SKILLS_SRC.is_dir():
        print(f"[错误] 找不到 {SKILLS_SRC}", file=sys.stderr)
        return 2

    names = source_skills()
    if names != [ENTRY_NAME]:
        print(f"[错误] 单入口约定要求 skills/ 下只有唯一的 {ENTRY_NAME}（含 SKILL.md），"
              f"实际为：{names}", file=sys.stderr)
        return 2

    if args.only:
        want = {x.strip() for x in args.only.split(",") if x.strip()}
        unknown = want - set(names)
        if unknown:
            print(f"[错误] 本仓库只有唯一入口技能 {ENTRY_NAME}；"
                  f"--only 不接受：{', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        names = [n for n in names if n in want]
    if not names:
        print("[错误] 没有可安装的技能", file=sys.stderr)
        return 2

    legacy_modules = legacy_module_names()

    # auto：优先 claude，其次 minimax
    host = args.host
    if host == "auto":
        host = next((h for h in ("claude", "minimax")
                     if any(p.exists() for p in candidate_dirs(h))), "claude")

    dest = pick_dir(host, args.dest)
    label = HOSTS[host][0]
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_root = dest.parent / f"skills-legacy-backup-{stamp}"
    backed_up: list[str] = []

    print(f"宿主    : {host}（{label}）")
    print(f"目标目录: {dest}")
    print(f"技能数量: 1（唯一入口 {ENTRY_NAME}；内部模块 {len(legacy_modules)} 个）")
    print(f"安装方式: {args.mode}")
    print()

    if not args.dry_run:
        dest.mkdir(parents=True, exist_ok=True)

    def move_to_backup(path: Path, label_text: str) -> None:
        backup_root.mkdir(parents=True, exist_ok=True)
        target = backup_root / path.name
        shutil.move(str(path), str(target))
        backed_up.append(label_text)
        print(f"  [备份] {label_text} → {target}")

    installed, skipped = [], []
    for n in names:
        src = SKILLS_SRC / n
        target = dest / n
        target_exists = target.exists() or target.is_symlink()

        if target_exists and not args.force:
            skipped.append(n)
            print(f"  [跳过] {n}（已存在，加 --force 覆盖并清理旧独立模块）")
            continue

        legacy_hits = [m for m in legacy_modules if is_legacy_module_dir(dest / m, m)]
        if args.dry_run:
            for m in legacy_hits:
                print(f"  [计划清理] 旧独立技能 {m} → 备份 {backup_root / m}")
            if target_exists:
                print(f"  [计划备份] 旧的 {n} → {backup_root / n}")
            installed.append(n)
            print(f"  [计划] {n}" + ("（symlink）" if args.mode == "symlink" else ""))
            continue

        try:
            for m in legacy_hits:
                move_to_backup(dest / m, f"旧独立技能 {m}")
            if target_exists:
                if target.is_symlink() or (hasattr(target, "is_junction") and target.is_junction()):
                    target.unlink()
                    print(f"  [移除] 旧链接 {n}")
                else:
                    move_to_backup(target, f"旧版本 {n}")
            if args.mode == "symlink":
                os.symlink(src, target, target_is_directory=True)
            else:
                copy_tree(src, target)
            installed.append(n)
            print(f"  [完成] {n}")
        except OSError as e:
            print(f"  [失败] {n}：{e}", file=sys.stderr)

    print()
    print(f"新装 {len(installed)} 本，跳过 {len(skipped)} 本；"
          f"备份到同级目录的旧技能 {len(backed_up)} 个。")
    if backed_up:
        print(f"备份目录：{backup_root}")
    if installed:
        print()
        print("下一步：")
        if host == "claude":
            print("  · 重启 Claude Code / cc-haha，新技能才会被索引")
            print("  · 手动调用：/skill-ecommercial（唯一入口；专项模块由入口按路由表分发）")
        else:
            print("  · 重启 MiniMax Code，新技能才会被索引")
            print("  · 手动调用：/skill-ecommercial（唯一入口；专项模块由入口按路由表分发）")
        if args.mode == "copy":
            print("  · 以后更新仓库后，重跑本命令即可（加 --force 覆盖旧版本）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
