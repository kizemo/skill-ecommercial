# skill-forge 审计报告 · 单入口重构（2026-12-18）

> **运行日期**：2026-12-18 ｜ **工具**：`skill-forge` v0.2.0（`F:\soft\00selfmade\skill-optimizer\skill-forge`）
> **目标**：[`skills/skill-ecommercial/`](../../skills/skill-ecommercial/)（唯一入口 + `references/` 下 19 个内部模块）
> **范围**：交付形态重构 —— 把仓库原有 20 个顶层技能合并为**单个入口技能** `skill-ecommercial`，原 19 个独立技能降为内部模块 `references/<模块名>/GUIDE.md`，由入口路由表分发。
> **本轮性质**：**无新素材、无新增/删除任何阈值数字**。改的是技能的组织方式、路由、脚本与文档同步。
> **上游报告**：[`audit-report.md`](audit-report.md)（2026-10-26 入口正文优化轮，含三裁判、Cost、Change 与逐条归因的完整先例）。

---

## 一、三裁判结论

| 裁判 | 问的问题 | 本次结果 | 依据 |
|---|---|---|---|
| **① 确定性 trace** | 结构对不对（frontmatter 合法、`name` 合规、正文无占位符） | **pass（仓库确定性门禁覆盖）** | `scripts/validate_skills.py`：`0 error / 0 warn`；`.work/selfcheck.py`：`0 问题`；`_fffd_scan.py`：`0 命中`。本题未直接调用 skill-forge 的 `_deterministic_trace()`，而是由仓库同口径门禁与 spot check 第 8/9/10 行覆盖 |
| **② LLM rubric** | 意图对不对（frontmatter 与正文语义是否匹配） | **skipped（本机无裁判通道）** | 沿用 2026-10-26 轮的结论：本机 `llm-call` 的静态 `apiKey` 是占位符，环境无可用裁判通道；按 RULING-1，缺席 ≠ 失败。本轮**没有**新增独立模型背书 |
| **③ spot check** | 行为对不对（规则化的可复现验收） | **pass：15/15** | `.work/skill-forge-run/spot_check.py` 新判据（单入口版），逐行结果见下；**坏数据对照 2/15**（13 项有牙） |

> ⚠️ **别把「两裁判通过 + 一裁判缺席」说成「三裁判全过」。** 裁判②从未运行过，本轮也没有运行。
> 裁判③是仓库自写的规则检查器；它与正文同源，所以同时给出逐行判据与坏数据对照，结论以判据为准。

### 本轮 spot check 逐行（candidate = `skills/skill-ecommercial`，baseline = 旧 20 本快照）

| # | 检查项 | 结果 | 说明 |
|---|---|---|---|
| 1 | 会话级 index 成本 ≤ 旧 20 本合计 50% | ✅ | 221 tok（旧 20 本合计 4723 tok，占 4.7%） |
| 2 | desc 路由前缀 / ≤1024 字符 / 19 模块触发词全覆盖 | ✅ | 228 字符，`Use when` 前缀=True，覆盖 19/19 |
| 3 | 触发语无重复 | ✅ | 重复 0 处 |
| 4 | body ≤4000 tok（仓库硬门禁；sf 口径仅披露） | ✅ | 仓库口径 3729 tok / skill-forge 口径 5430 tok |
| 5 | 有读文件条件 | ✅ | 找到读取条件表 |
| 6 | 有误区 / 红线段 | ✅ | 有 |
| 7 | 条件内容外置 | ✅ | `chapters/` + `references/` |
| 8 | frontmatter 仅 `name`+`description` | ✅ | 多余键：无 |
| 9 | `name` == 目录名 | ✅ | `skill-ecommercial` |
| 10 | 入口正文无占位符 | ✅ | 命中：无 |
| 11 | 相对链接无死链 | ✅ | 0 条死链 |
| 12 | 无残留 wikilink | ✅ | 0 处 |
| 13 | 19 个模块 GUIDE 存在且入口可达 | ✅ | 模块 19/19，缺 GUIDE：无，未链接：无，多余：无 |
| 14 | 有输出格式段 | ✅ | 有 |
| 15 | 有验收清单段 | ✅ | 有 |

### 坏数据对照（证明检查器有牙）

夹具由 `.work/skill-forge-run/_mkbroken_single.py` 生成，位于 `.work/skill-forge-run/broken-single-entry`（刻意破坏：多余 frontmatter 键、超长正文、缺条件内容外置、缺 19 模块、死链、残留 wikilink、占位符、name 不匹配等）。

| 项 | 结果 |
|---|---|
| 坏夹具 spot check | **2/15 通过**（仅第 1、3 行通过，第 2、4–15 行共 **13 项逐条报错**） |
| 第 1、3 行为何通过 | 坏夹具正文短 ⇒ index 成本天然低；触发词少 ⇒ 本来就无重复。**这两行对本次坏数据不具判别力**，真正拦住坏技能的是其余 13 行 |
| 对比 | 旧多技能版坏数据为 6/15；单入口新判据对「缺模块 / 多余键 / 不可达 GUIDE / 死链」的覆盖更严 |
| 红绿脚本顺手自测 | `references/domain-growth-ops/scripts/red_green_report.py --self-test`：45 项断言全部成立 |

---

## 二、Cost（两套口径，别混用）

skill-forge 的 `measure_skill()` 按 **CJK 1 字 ≈ 1 token** 估；本仓库门禁按 **CJK 1.6 字 ≈ 1 token** 估。两个都报，因为两个都是真实的约束。

| 档 | 旧（20 本独立技能合计） | 新（单入口 `skill-ecommercial`） | skill-forge 预算 | 仓库预算 | 结论 |
|---|---|---|---|---|---|
| **index**（每会话都付） | 4723 tok | **221 tok** | ~100 / 技能 | 无硬上限 | ⚠️ 相对旧 20 本合计 **−95.3%**（221/4723=4.7%）；但绝对值 **221 > skill-forge 的 ~100 预算**，见下方说明 |
| **load**（每次触发付，skill-forge 口径） | 82356 tok（20 本合计） | **5430 tok** | ~5000 | 无硬上限 | ⚠️ **超 skill-forge ~5000 预算 430 tok**；触发时只载入入口，不再载入 19 个独立技能 |
| **load**（仓库口径，硬门禁） | — | **3729 tok** | — | ≤ 4000 | ✅ 通过，余量 271 tok（`selfcheck` 显示 3728 为舍入差） |
| description 长度 | 20 条合计 | **228 字符 / 19 模块触发词全覆盖** | ≤1024 字符 / ≤50 词 | 单行、`Use when` 起头 | ✅ 19/19 模块关键词覆盖 |
| 正文行数 | — | 265 行 / 17970 B | — | — | — |
| files 档（references / assets / scripts） | 39718 tok（旧仅计 2 个脚本） | 527817 tok | 无上限 | — | ⚠️ **口径膨胀、不可比**：旧时模块在顶层 `skills/<模块>/`，其 `chapters/` 不计入入口 files 档；合并后全部落在 `references/` 下，被 `measure_skill()` 的目录名启发式全额计入。新增绝不是 488K token 的正文，是计量口径变了 |
| 入口目录文件数 | 旧 20 本各有目录 | 179 个文件（177 md + 2 py） | — | — | 19 GUIDE + 19×章节/三件套 + 2 脚本 |

> **关于两处超 skill-forge 预算的说明**：skill-forge 的 ~100 / ~5000 预算是针对**单个叶技能**写的。
> 单入口要承载 19 个模块的触发词（description 228 字符 ⇒ index 221 tok）和完整路由表（load 5430 sf tok），
> 在这两个口径下必然超过叶技能预算；换来的是宿主**只识别 1 个技能槽位**、会话级 index 从 4723 降到 221（−95.3%）。
> 仓库侧没有 index 硬上限；load 档以仓库口径 3729 ≤ 4000 为阻断门禁，已通过。

---

## 三、Change（单入口重构）

### 布局变化

```text
旧：skills/<20 个独立技能>/SKILL.md + chapters/ + glossary.md + patterns.md + cheatsheet.md
新：skills/skill-ecommercial/SKILL.md                    # 唯一入口（frontmatter 仅 name+description）
    skills/skill-ecommercial/chapters/ + 三件套
    skills/skill-ecommercial/references/<模块名>/GUIDE.md # 19 个内部模块（无 frontmatter）
    skills/skill-ecommercial/references/<模块名>/chapters/ + 三件套 + scripts/
```

| 改动 | 说明 |
|---|---|
| 19 个独立 `SKILL.md` → `references/<模块>/GUIDE.md` | 原入口正文原样迁移；**去掉 frontmatter**（宿主不再把它们当独立技能发现，避免额外技能槽位与 index 开销） |
| 唯一入口 `SKILL.md` 重写 | 路由表覆盖 19 模块 + 核心公式 + 铁律 + 何时用/不用 + 常见误区与红线 + 输出格式 + 验收 + 读文件条件；第八节为 19 个 GUIDE 的可达索引；头部压成单行 `> 内部模块｜入口：[SKILL.md](../../SKILL.md)`（各 GUIDE 相对深度正确） |
| 模块 GUIDE 正文预算 | `campaign-playbook/GUIDE.md` 精简至 4000 tok 边界内（19067 B）；`domain-growth-ops/GUIDE.md` 3802 tok（18293 B）；未增删阈值数字 |
| 链接体系 | 全库 177 个 md 的 wikilink 消解为相对链接；`keyword-promo/ch01` 指向旧父目录的死链 `../../../GUIDE.md` 改为 `../../../SKILL.md`；`_linkcheck_all.py` 复核 0 残留 wikilink、0 死链 |
| 脚本重写（7 个） | `validate_skills.py` / `verify_docs_backup.py` / `install_skills.py` / `verify_install.py` / `selfcheck.py` / `_linkcheck_all.py` / `spot_check.py` 全部改为单入口 + 19 模块口径；坏数据夹具 `_mkbroken_single.py` 验证 spot_check 有牙 |
| 文档备份 | `docs/技能备份/` 由 20 本独立技能目录改为 20 份可读副本（1 入口 + 19 GUIDE，另 1 份 README）；按新深度重写链接前缀（入口 `../../../skills/skill-ecommercial/`，模块 `../../../../../skills/skill-ecommercial/`）；`verify_docs_backup.py --write` 后校验逐字节一致 |
| 文档与元数据同步 | `README.md`、`docs/使用说明书.md`、`docs/安装指南.md`、`docs/ROADMAP.md`、`docs/SOURCE-NOTES.md`、`docs/技能备份/README.md`、`docs/技能地图.html`、`.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` 全部改为单入口口径 |
| 宿主安装 | `install_skills.py` 只装入口；旧 19 独立技能 + 旧入口移入 `skills-legacy-backup-<时间戳>/`，仅 `--force` 覆盖清理；`verify_install.py` 验收 |

### 没改（有意不动）

- **阈值与口径数字**：没有引入新素材，没有新增/修改任何阈值（GSV、领先率分档、SABC 预算占比、四阶段天数等原样保留）。
- **原始知识库**：`E:\obsidian\taobao-operation` 未触碰。
- **旧审计留痕**：`audit-report.md`、`spot-check.md`、`change.diff`、`benchmark.jsonl` 原样保留，作为 2026-10-26 轮的历史记录；本文件是新轮次报告，不覆盖旧记录。
- **9 月之前的章节正文**：除 `campaign-playbook`、`domain-growth-ops` 两个 GUIDE 超预算做了压缩、以及 wikilink/死链修复外，其余模块正文未改。
- **`.work` 目录**：gitignored，包含旧技能快照 `_old_skills_snapshot/skills` 与本轮脚本/坏夹具，不进仓库。

---

## 四、逐条归因：skill-forge 的发现 vs 本仓库规范

| skill-forge 的要求 / 缺口 | 本仓库规范 | 本轮处置 | 理由 |
|---|---|---|---|
| frontmatter 加 `triggers`/`version`/`tools` 等 | 只允许 `name` + `description` | **不加** | 仓库规范优先；宿主只认这两个键；`selfcheck.py` 会判多余键为问题 |
| `description` 以 `Use when` 开头 | 关键词可被宿主匹配 | **采纳**：`Use when` 起头 + 中文关键词；覆盖 19 模块 228 字符 | 保留机器可读信号与中文触发词 |
| `description` ≤ 50 词、不要关键词堆砌 | 关键词是触发器 | **覆盖 19 模块触发词**，按模块去重（重复 0 处） | 单入口必须靠 description 一次匹配，再把 19 模块路由出去；这是单入口的代价，见 Cost 表 |
| index ~100 tok 预算 | 无硬上限 | **偏差披露**：221 tok，高于 skill-forge 单技能预算；相比旧 20 本合计 −95.3% | 单入口要载 19 个模块触发短语；空间换来的是只占 1 个技能槽位 |
| body ≤ ~5000 token | 仓库口径 ≤ 4000 硬门禁 | **仓库口径通过**（3729 ≤ 4000）；**sf 口径 5430 超 ~5000 已披露** | 两口径并列；阻断门禁以仓库口径为准 |
| 条件性内容放 `references/` | 原来用 `chapters/` + 三件套 | **本轮自然满足**：19 模块全部在 `references/<模块>/` 下；入口自身 `chapters/` 保留 | 单入口布局与 skill-forge 的渐进式披露目录约定对齐 |
| 缺 `Common Rationalizations` / `Red Flags` 段 | 无强制 | **已保留** 入口「常见误区与红线」段 | 上一轮采纳，本轮未丢 |
| 声明附件读取条件 / 输出格式 / 验收 | 无强制 | **已保留** | 上一轮采纳，本轮未丢 |
| files 档 = references/assets/scripts 启发式 | 目录名假设 | **按实披露，不优化数字** | 合并后 527817 是口径膨胀（原模块章节全被算入 references），不是正文膨胀 |
| Phase 3 gbrain 前向 | — | **未运行**（同 2026-10-26 轮：dry-run 报价、无 Anthropic 凭据） | 无变化 |

---

## 五、未验证 / 已知边界

- **LLM rubric 未运行**：本轮没有独立模型裁判背书；上表中「意图是否更合理」只有规则化 spot check + 作者自评。
- **无真实路由回归测试**：没有构造「用户问 X 应收敛到模块 Y」的 hero-query 集；19 个模块触发词是否在真实提问上召回准确**未实测**。坏数据夹具只验证检查器有牙，不证明真实路由准确率。
- **宿主侧安装验收**：仓库脚本层面的安装与校验记录见交付汇报；宿主客户端实际加载后是否只显示 1 个技能，取决于宿主刷新技能列表（本轮在脚本层验证，未在 GUI 里逐项点验）。
- **skill-forge index / load 预算超限已如实披露**（221 vs ~100、5430 vs ~5000），未通过改口径掩盖。
- **files 档 527817 与原 39718 不可比**：仅作口径说明，不应当作「内容膨胀」指标。
- **gbrain 前向未跑**：无真实优化轨迹可比。

---

## 六、复现

```powershell
$repo = 'F:\soft\00selfmade\skill-ecommercial'
$env:PYTHONIOENCODING = 'utf-8'

# 1) 链接与 wikilink 全量扫描（0 残留 wikilink / 0 死链）
python "$repo\.work\_linkcheck_all.py"

# 2) 备份同步 + 校验（20 份：入口 1 + 模块 19）
python "$repo\scripts\verify_docs_backup.py" --write
python "$repo\scripts\verify_docs_backup.py"

# 3) 仓库硬门禁
python "$repo\scripts\validate_skills.py" --root "$repo"
python "$repo\.work\selfcheck.py"
python "$repo\.work\skill-forge-run\_fffd_scan.py"

# 4) spot check（候选 15/15；坏夹具 2/15）
python "$repo\.work\skill-forge-run\spot_check.py" "$repo\skills\skill-ecommercial" "$repo\.work\_old_skills_snapshot\skills"
python "$repo\.work\skill-forge-run\_mkbroken_single.py"
python "$repo\.work\skill-forge-run\spot_check.py" "$repo\.work\skill-forge-run\broken-single-entry" "$repo\.work\_old_skills_snapshot\skills"

# 5) 脚本自测
python "$repo\skills\skill-ecommercial\references\domain-growth-ops\scripts\red_green_report.py" --self-test

# 6) 宿主安装与验收
python "$repo\scripts\install_skills.py" --host claude  --force
python "$repo\scripts\install_skills.py" --host minimax --force
python "$repo\scripts\verify_install.py"
```

---

## 相关

- 本目录说明：[README.md](README.md)
- 上一轮审计报告（2026-10-26 入口正文优化）：[audit-report.md](audit-report.md)
- 规则化 spot check 逐行判据（上一轮版本）：[spot-check.md](spot-check.md)
- Phase 2 bootstrap 的 15 行 benchmark（模板行）：[benchmark.jsonl](benchmark.jsonl)
- 上一轮完整 diff：[change.diff](change.diff)
