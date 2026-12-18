#!/usr/bin/env python3
"""skill-ecommercial 质量门禁（单入口结构）。

布局约定：
    skills/skill-ecommercial/SKILL.md                唯一入口（宿主只注册它）
    skills/skill-ecommercial/chapters/ + 三件套
    skills/skill-ecommercial/references/<module>/GUIDE.md   19 个内部模块

检查项：
  1. 唯一入口：skills/ 下只能有 skill-ecommercial 一个目录；references/ 下不得再出现 SKILL.md
  2. 入口 SKILL.md：目录结构、frontmatter（仅 name+description、name=目录名）、description、
     正文 token 预算、chapters / cheatsheet / glossary / patterns、占位符
  3. 内部模块：references/<module>/ 必须有 GUIDE.md + chapters/ + 三件套，GUIDE 正文预算同入口，
     模块集合与 EXPECTED_MODULES 完全一致
  4. 链接：全 skills/ 不得残留 [[wikilink]]；相对链接必须可解析；每个模块 GUIDE.md 被入口链接可达

退出码：0 = 全部通过；1 = 有 ERROR；2 = 用法错误。
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ENTRY = "skill-ecommercial"
REQUIRED_FILES = ("glossary.md", "patterns.md", "cheatsheet.md")
REQUIRED_DIRS = ("chapters",)

EXPECTED_MODULES = (
    "campaign-playbook",
    "compliance-medical",
    "conversion-optimization",
    "customer-asset-ops",
    "daily-store-patrol",
    "data-metrics",
    "domain-growth-ops",
    "hit-product-lifecycle",
    "keyword-promo",
    "pricing-margin",
    "profit-model",
    "review-insight-mining",
    "sabc-product-tiering",
    "selection-testing",
    "store-diagnosis",
    "toolchain-ai",
    "trend-keyword-launch",
    "visual-material",
    "wanxiangtai-wujie",
)

# CJK 约 1.6 字/token，ASCII 约 4 字符/token —— 取较保守的一侧估算
CJK_CHARS_PER_TOKEN = 1.6
ASCII_CHARS_PER_TOKEN = 4.0

PLACEHOLDERS = (
    "TODO", "TBD", "FIXME", "XXX", "待补充", "待完善", "占位符",
    "lorem ipsum", "Lorem ipsum", "示例文本", "PLACEHOLDER",
)

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)
WIKI_RE = re.compile(r"\[\[[^\]]+\]\]")
LINK_RE = re.compile(r"\]\((?!https?://|mailto:|#|/)([^)\s]+)\)")
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
DECISION_MARKERS = (
    "何时", "当", "如果", "则", "决策", "阈值", "判据", "≥", "≤", ">",
    "<", "建议", "不要", "必须", "优先",
)


def estimate_tokens(text: str) -> int:
    """按 CJK / ASCII 分别估算 token 数。"""
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff" or "\u3000" <= ch <= "\u303f")
    other = len(text) - cjk
    return int(cjk / CJK_CHARS_PER_TOKEN + other / ASCII_CHARS_PER_TOKEN)


def parse_frontmatter(raw: str) -> tuple[dict, str]:
    m = FRONTMATTER_RE.match(raw)
    if not m:
        return {}, raw
    block, body = m.group(1), raw[m.end():]
    data: dict = {}
    key = None
    for line in block.splitlines():
        if re.match(r"^\s*-\s", line) or not line.strip():
            continue
        km = re.match(r"^([A-Za-z_][A-Za-z0-9_\-]*)\s*:\s*(.*)$", line)
        if km:
            key = km.group(1)
            val = km.group(2).strip()
            if val.startswith(("[", "{")):
                val = val.strip("[]{}").strip().strip("\"'")
            data[key] = val
        elif key and line.startswith((" ", "\t")):
            data[key] = (str(data.get(key, "")) + " " + line.strip()).strip()
    return data, body


def strip_code(text: str) -> str:
    """剥掉围栏代码与行内代码，只留正文用于链接/引用扫描。"""
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))


def check_assets(tag: str, base: Path, body_tokens: int, budget: int) -> tuple[list[str], list[str]]:
    """入口与模块共用的内容检查：预算 + chapters + 三件套。"""
    errors: list[str] = []
    warns: list[str] = []

    if body_tokens > budget:
        errors.append(f"[{tag}] 正文约 {body_tokens} tokens，超出预算 {budget}")
    elif body_tokens < 200:
        warns.append(f"[{tag}] 正文仅约 {body_tokens} tokens，可能是空壳")

    chapters_dir = base / "chapters"
    if chapters_dir.is_dir():
        chapters = sorted(chapters_dir.glob("*.md"))
        if not chapters:
            errors.append(f"[{tag}] chapters/ 为空")
        for ch in chapters:
            ctext = ch.read_text(encoding="utf-8")
            if len(ctext.strip()) < 300:
                errors.append(f"[{tag}] 章节 {ch.name} 内容过少（<300 字符）")
            if estimate_tokens(ctext) > 6000:
                warns.append(f"[{tag}] 章节 {ch.name} 约 {estimate_tokens(ctext)} tokens，偏大")

    cheat = base / "cheatsheet.md"
    if cheat.is_file():
        ctext = cheat.read_text(encoding="utf-8")
        if len(ctext.strip()) < 300:
            errors.append(f"[{tag}] cheatsheet.md 过短（<300 字符）")
        if not any(m in ctext for m in DECISION_MARKERS):
            warns.append(f"[{tag}] cheatsheet.md 未见决策性内容标记，可能只是术语罗列")
        if "|" not in ctext:
            warns.append(f"[{tag}] cheatsheet.md 无表格，建议用阈值表/决策树呈现")

    glossary = base / "glossary.md"
    if glossary.is_file():
        gtext = glossary.read_text(encoding="utf-8")
        if gtext.count("**") < 6:
            warns.append(f"[{tag}] glossary.md 条目偏少")
        if "来源" not in gtext:
            warns.append(f"[{tag}] glossary.md 条目未标注来源")

    patterns = base / "patterns.md"
    if patterns.is_file():
        ptext = patterns.read_text(encoding="utf-8")
        if ptext.count("**何时用**") < 3:
            warns.append(f"[{tag}] patterns.md 少于 3 条含「何时用」的方法")
        if "**代价" not in ptext and "**风险" not in ptext:
            warns.append(f"[{tag}] patterns.md 未标注代价/风险")

    for f in base.rglob("*.md"):
        ftext = f.read_text(encoding="utf-8")
        for ph in PLACEHOLDERS:
            if ph in ftext:
                warns.append(f"[{tag}] {f.relative_to(base)} 含占位符「{ph}」")
                break

    return errors, warns


def check_entry(entry_dir: Path, budget: int) -> tuple[list[str], list[str]]:
    tag = ENTRY
    errors: list[str] = []
    warns: list[str] = []

    for fname in REQUIRED_FILES:
        if not (entry_dir / fname).is_file():
            errors.append(f"[{tag}] 缺少必需文件 {fname}")
    for dname in REQUIRED_DIRS:
        if not (entry_dir / dname).is_dir():
            errors.append(f"[{tag}] 缺少必需目录 {dname}/")

    skill_md = entry_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"[{tag}] 缺少唯一入口 SKILL.md")
        return errors, warns

    raw = skill_md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(raw)

    if not fm:
        errors.append(f"[{tag}] SKILL.md 缺少 YAML frontmatter")
    else:
        if fm.get("name") != ENTRY:
            errors.append(f"[{tag}] frontmatter name='{fm.get('name')}' 与目录名不一致")
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"[{tag}] frontmatter 缺 description")
        elif len(desc) < 20:
            errors.append(f"[{tag}] description 过短（{len(desc)} 字符），不足以触发")
        elif "\n" in desc:
            warns.append(f"[{tag}] description 含换行，建议压成单行")

    tokens = estimate_tokens(body)
    e, w = check_assets(tag, entry_dir, tokens, budget)
    errors += e
    warns += w
    return errors, warns


def check_module(mod_dir: Path, budget: int) -> tuple[list[str], list[str]]:
    tag = f"{ENTRY}/references/{mod_dir.name}"
    errors: list[str] = []
    warns: list[str] = []

    if not (mod_dir / "GUIDE.md").is_file():
        errors.append(f"[{tag}] 缺少模块入口 GUIDE.md（模块不是独立技能，不得再放 SKILL.md）")
    for fname in REQUIRED_FILES:
        if not (mod_dir / fname).is_file():
            errors.append(f"[{tag}] 缺少必需文件 {fname}")
    for dname in REQUIRED_DIRS:
        if not (mod_dir / dname).is_dir():
            errors.append(f"[{tag}] 缺少必需目录 {dname}/")

    guide = mod_dir / "GUIDE.md"
    if guide.is_file():
        text = guide.read_text(encoding="utf-8")
        tokens = estimate_tokens(text)
        e, w = check_assets(tag, mod_dir, tokens, budget)
        errors += e
        warns += w
    return errors, warns


def main() -> int:
    ap = argparse.ArgumentParser(description="skill-ecommercial 质量门禁（单入口结构）")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent),
                    help="仓库根目录（默认取脚本上级目录）")
    ap.add_argument("--budget", type=int, default=4000,
                    help="SKILL.md / GUIDE.md 正文 token 预算（默认 4000）")
    ap.add_argument("--quiet", action="store_true", help="只输出问题，不输出通过信息")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        print(f"错误：找不到 {skills_dir}", file=sys.stderr)
        return 2

    all_errors: list[str] = []
    all_warns: list[str] = []

    top_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    extra_top = [p.name for p in top_dirs if p.name != ENTRY]
    if extra_top:
        all_errors.append(f"[structure] skills/ 下只能有唯一入口 {ENTRY}，发现多余目录：{extra_top}")

    entry_dir = skills_dir / ENTRY
    if not entry_dir.is_dir():
        all_errors.append(f"[structure] 缺少唯一入口目录 skills/{ENTRY}/")
        for w in all_warns:
            print(f"WARN  {w}")
        for e in all_errors:
            print(f"ERROR {e}")
        print(f"\n检查 0 个入口 skill + 0 个内部模块：{len(all_errors)} error / {len(all_warns)} warn")
        return 1

    for p in sorted(skills_dir.rglob("SKILL.md")):
        if p.resolve() != (entry_dir / "SKILL.md").resolve():
            all_errors.append(
                f"[structure] 只允许唯一入口 SKILL.md；发现嵌套技能文件：{p.relative_to(root).as_posix()}"
                "（内部模块入口应为 GUIDE.md）")

    e, w = check_entry(entry_dir, args.budget)
    all_errors += e
    all_warns += w

    refs_dir = entry_dir / "references"
    mods: list[Path] = []
    if not refs_dir.is_dir():
        all_errors.append(f"[{ENTRY}] 缺少内部模块目录 references/")
    else:
        mods = sorted(p for p in refs_dir.iterdir() if p.is_dir())
        actual = {p.name for p in mods}
        expected = set(EXPECTED_MODULES)
        for missing in sorted(expected - actual):
            all_errors.append(f"[{ENTRY}] 缺少内部模块 references/{missing}/")
        for extra in sorted(actual - expected):
            all_errors.append(f"[{ENTRY}] references/{extra}/ 不在模块清单 EXPECTED_MODULES 中")
        for mod in mods:
            e, w = check_module(mod, args.budget)
            all_errors += e
            all_warns += w

    skill_md = entry_dir / "SKILL.md"
    entry_text = skill_md.read_text(encoding="utf-8") if skill_md.is_file() else ""
    for mod in mods:
        if (mod / "GUIDE.md").is_file() and f"references/{mod.name}/GUIDE.md" not in entry_text:
            all_errors.append(f"[{ENTRY}] 内部模块 {mod.name} 的 GUIDE.md 未在 SKILL.md 中链接（路由不可达）")

    for f in sorted(skills_dir.rglob("*.md")):
        raw = f.read_text(encoding="utf-8")
        rel = f.relative_to(root).as_posix()
        wm = WIKI_RE.search(raw)
        if wm:
            all_errors.append(f"[links] {rel} 残留 wikilink {wm.group(0)}（应改为相对 markdown 链接）")
        body = strip_code(raw)
        for m in LINK_RE.finditer(body):
            target = m.group(1)
            head = target.split("#")[0]
            if not head:
                continue
            if not (f.parent / head).exists():
                all_errors.append(f"[links] {rel} 死链 -> {target}")

    for w in all_warns:
        print(f"WARN  {w}")
    for e in all_errors:
        print(f"ERROR {e}")

    if not args.quiet:
        print(f"\n检查 1 个入口 skill + {len(mods)} 个内部模块："
              f"{len(all_errors)} error / {len(all_warns)} warn")

    return 1 if all_errors else 0


if __name__ == "__main__":
    sys.exit(main())
