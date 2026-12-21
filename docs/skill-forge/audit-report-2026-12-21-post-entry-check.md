# skill-forge 审计报告 · 2026-12-21 单入口重构后复查与入口瘦身

> 被测技能：`skills/skill-ecommercial`（单入口，19 个内部模块）
> 工具：`F:\soft\00selfmade\skill-optimizer\skill-forge`（v0.2.0）
> 触发：用户指令「请调用 /skill-forge 对 单入口重构后的技能 skill-ecommercial 进行检查、优化」
> 本轮产物：入口 `SKILL.md` 17970 B → **16524 B**（265 → 247 行），skill-forge load 5430 → **4977 tok**（≤5000 预算）

## 一、三裁判结论

| 裁判 | 结果 | 说明 |
|---|---|---|
| 确定性 trace / det | ✅ | skill-forge phase 4 `det=True`；自写结构审计脚本 0 结构错误 |
| LLM rubric | ⏸ 本轮未重跑（rubric-skipped） | 一如此前多轮记录：同一入口在 MiniMax-M4 / MiniMax-M3 两裁判下结论相反、跨日漂移根因未明，**当前入口不能算 rubric 稳定通过**；详见 `docs/skill-forge/llm-rubric-*.md` |
| spot check（规则化 15 行） | ⚠️ 14/15 | 仅第 1 行「会话级 index 成本 ≤ 旧 20 本合计 50%」未过：221 tok vs 旧 20 本合计 214 tok（103.3%）；与 12-18 单入口报告同一项，已披露口径，本轮不变 |

## 二、skill-forge 六阶段实跑

在 `.work/skill-forge-run/skill-ecommercial-audit-r3`（暂存副本，187 文件，入口 17970 B，benchmark 复制为 `skillopt-benchmark.jsonl`）上运行：

```
python -m scripts.run --skill <scratch> --scope improve --benchmark <scratch>\skillopt-benchmark.jsonl --max-usd off
[phase 0] audit: root_cause=other scope=audit-only index=221tok load=5430tok
[phase 1] scope: user chose improve
[phase 2] bootstrap: benchmark=...\skillopt-benchmark.jsonl
[phase 3] forward: target=gbrain-skillopt degraded=False exit=1 reason=—
[phase 4] verify: det=True rubric-skipped spot=None accept=True
[phase 5] materialize: wrote best.md
EXIT=0
```

- phase 3 `exit=1` 原因：`gbrain` 模块缺失 —— `gbrain skillopt --help` 报 `error: Module not found "E:\Users\Duanyi\.claude\Cache\.bun\install\global\node_modules\gbrain\src\cli.ts"`（rc=1）。forward 阶段**没有产出候选**；`best.md`（18235 B）即候选原文。
- 暂存副本产出 `audit-report.md`（1618 B）：verdict **accept**；Cost 表：index 221 / ~100 **OVER**、load 5430 / ~5000 **OVER**（超 430）、files 575530 / unlimited ok；files 最大项 `references/domain-growth-ops/scripts/red_green_report.py` 27399 tok、`references/daily-store-patrol/scripts/daily_patrol.py` 12319 tok。
- 因 phase 3 无候选，本轮优化由人工按审计结论执行，随后用全部确定性门禁复验。

## 三、结构审计（自写脚本 `_audit_r3_checks.py`，非权威）

- 入口 17970 B / 265 行；frontmatter 仅 `name` + `description`（228 字符，`Use when` 开头）；19/19 模块 GUIDE 齐全（`chapters/` + `glossary.md` + `patterns.md` + `cheatsheet.md`）；入口引用 19/19 模块 GUIDE。
- `old_skill_path=0`、`nested_refs_module_skill=0`、`parent_escape_link=0`、`broken_local_links=0`、`bad_json=[]`、`fffd_files=[]`、`crlf_files=[]`（skills 内 LF）；`standalone_skill_word=3` 为入口「不是独立技能」等有意措辞。
- 占位符 11 处均为「待补（素材未覆盖）」诚实缺口：campaign-playbook ch02 1 处、data-metrics 10 处（本轮未补素材、未改）。
- 工作树另有 2 个历史脚本 `daily_patrol.py` / `red_green_report.py` 检出为 CRLF，但 `git ls-files --eol` 显示索引已是 `i/lf`，无需改。

## 四、入口瘦身（3 轮，exact-once 替换脚本，全部执行后复测）

| 轮 | 文件 | 字节 | 行 | sf load | 压缩内容 |
|---|---|---|---|---|---|
| 基线 | SKILL.md | 17970 | 265 | 5430 | — |
| 第 1 轮 | SKILL.md | 17155 | 258 | 5176 | 「何时用」两行压缩；§一 表格改 4 条紧凑 bullet（保留 85%+ / <5% / GSV / 82%+ 与 ch01 链接）；§二 表格改指针行（保留新增高权重维度：退款率 2 倍等）；§十三 表格去掉「不读会怎样」列；边界第 2 条微调 |
| 第 2 轮 | SKILL.md | 16643 | 249 | 5016 | 开头两段并一段；§六 blockquote 去掉 3 个模块长链接（保留模块名与 ch05 链接）；§十三 2 列表格改 3 行 bullet（章节 / 模块 / 三件套） |
| 第 3 轮 | SKILL.md | 16524 | 247 | 4977 | 删 §七 末尾与 §十一、§十二 重复的 blockquote（"第 3 步最容易偷懒…"） |

- 合计：**−1446 B / −18 行 / skill-forge load −453 tok（5430 → 4977，≤5000 余 23）**；仓库口径 load 由 3728 → **3412 tok**（selfcheck；spot_check 3413，≤4000 硬门禁）。
- 15 个 `## ` 标题全部保留；description 未改；公式块（10 条）、领先率档位表、SABC 表、生命周期四阶段表全部保留；**未删除任何阈值数字**，被删的是与 ch01 / ch05 重复的解释性文字与长链接；未改 `chapters/` 与 19 模块内容；未改 rubric 模板与 0.6 阈值。
- 新入口 SHA256（LF）：`c976a6f2d15c5248e8b7e565ad528ebc790e9321301d965db10b87bcdbf003ed`。

## 五、Cost 两套口径（复测后实测值）

| 口径 | 值 | 预算 | 结论 |
|---|---|---|---|
| index（skill-forge） | 221 tok | ~100 | 超；沿用 12-18 已披露口径（单入口需承载 19 触发词与完整路由表，route_eval 硬性要求） |
| load（skill-forge） | **4977 tok** | ~5000 | ✅ 达标（余 23） |
| load（仓库口径） | **3412 tok**（selfcheck）/ 3413（spot_check） | ≤4000 | ✅ |
| files（skill-forge） | 575530 tok | unlimited | ok（口径膨胀，已披露） |
| description | 228 字符，`Use when` 开头，19/19 触发词 | ≤1024 字符 | ✅ |

## 六、改了什么 / 没改什么（归因）

- 采纳：load 超预算（5430 > ~5000）⇒ 删除入口中与 ch01 / ch05 重复的 dead weight，降至 4977。
- 不改：index 221 > ~100（description 不动）；files 575530（无预算约束）；11 处「待补（素材未覆盖）」诚实缺口；工作树 2 个脚本 CRLF 检出差异（索引已 LF）。
- 没动：`chapters/`、19 个模块的 `GUIDE.md` / 三件套、rubric 模板、0.6 阈值、任何公式与阈值数字。
- 同步：`docs/技能备份/skill-ecommercial/SKILL.md` 由 `verify_docs_backup.py --write` 重生成（备份以 CRLF 落工作树，与仓库索引约定一致，校验逐字节通过）。

## 七、门禁复测（本机盘上回读）

```
python .work\_linkcheck_all.py                                   → 221 文档 / 1609 相对链接 / 0 残留 wikilink / 0 死链
python scripts\verify_docs_backup.py --write 后校验               → 1 入口 + 19 GUIDE（共 20 份）逐字节一致
python scripts\validate_skills.py --root F:\soft\00selfmade\skill-ecommercial → 1 入口 + 19 模块 / 0 error / 0 warn
python .work\selfcheck.py                                        → 总计问题 0（4 条不阻断叠词提示；入口 SKILL.md 3412 tok；扫描 184 md）
python .work\skill-forge-run\_fffd_scan.py                       → U+FFFD 命中文件数 0
python .work\skill-forge-run\spot_check.py <entry> .work\skill-forge-run\baseline → candidate 14/15（仅 index 行未过）
python .work\skill-forge-run\route_eval.py --all                 → integrity PASS / direct 19/19 / colloquial 38/38 / negative 10/10 / overall 67/67 / GATE PASS
python scripts\install_skills.py --host claude --force           → exit 0，备份 D:\Users\Duanyi\.claude\skills-legacy-backup-20261221-230236
python scripts\install_skills.py --host claude --dest 'E:\Users\Duanyi\.claude\skills' --force → exit 0，备份 E:\Users\Duanyi\.claude\skills-legacy-backup-20261221-230236
python scripts\install_skills.py --host minimax --force          → exit 0，备份 D:\Users\Duanyi\.minimax\skills-legacy-backup-20261221-230237
python scripts\install_skills.py --host minimax --dest 'E:\Users\Duanyi\.minimax\.minimax\skills' --force → exit 0，备份 E:\Users\Duanyi\.minimax\.minimax\skills-legacy-backup-20261221-230244
python scripts\verify_install.py                                 → exit 0：4 个宿主（claude C→E: / D:、minimax D: / E:）各 186 文件 / 19 模块 / 5 章 / 0 残留 / 与仓库一致
```

未重跑（沿用旧值，非本轮改动的范围）：`red_green_report.py --self-test`（45 项断言，§二十三 值）、route_eval 坏夹具 A/B（P9 值）、LLM rubric（未重跑）。

## 八、未验证 / 局限

- LLM rubric 本轮未重跑；历史记录显示同一入口在 MiniMax-M4 与 MiniMax-M3 下结论相反、M3 跨日漂移根因未查明 ⇒ 仍不能把「三裁判通过」当评审级结论；独立厂商（Alibaba qwen4-max / qwen3.7-max）裁判因 429 月度额度（12-26 16:00 UTC 重置）未测。
- 真实 LLM 路由与宿主触发实测未做；宿主 GUI 是否只显示唯一入口未截图 / 点验（安装目录已刷新，需重启宿主生效）。
- skill-forge forward 阶段因 gbrain 缺失未产出候选（exit=1）；本轮改动为人工按审计结论执行。
- spot_check 第 1 行（index 成本）仍失败（221 vs 214，103.3%），非本轮引入。
- 宿主装的是新版入口（4 根验收通过），但 C: 两个 minimax 空壳根被跳过（无本仓技能）。

## 九、复现

```powershell
$env:PYTHONIOENCODING='utf-8'
Set-Location 'F:\soft\00selfmade\skill-ecommercial'
# skill-forge 六阶段（暂存副本）
python 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\_stage_r3.py'
Set-Location 'F:\soft\00selfmade\skill-optimizer\skill-forge'
python -m scripts.run --skill 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\skill-ecommercial-audit-r3' --scope improve --benchmark 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\skill-ecommercial-audit-r3\skillopt-benchmark.jsonl' --max-usd off
# 瘦身脚本（exact-once；已应用后重跑会报 count=0）
# .work/skill-forge-run/_s30_entry_trim.py / _s30_entry_trim2.py / _s30_entry_trim3.py
# 成本
python 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\_measure_after_trim.py'
# 门禁
python 'F:\soft\00selfmade\skill-ecommercial\.work\_linkcheck_all.py'
python 'F:\soft\00selfmade\skill-ecommercial\scripts\verify_docs_backup.py'
python 'F:\soft\00selfmade\skill-ecommercial\scripts\validate_skills.py' --root 'F:\soft\00selfmade\skill-ecommercial'
python 'F:\soft\00selfmade\skill-ecommercial\.work\selfcheck.py'
python 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\_fffd_scan.py'
python 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\route_eval.py' --all
python 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\spot_check.py' 'F:\soft\00selfmade\skill-ecommercial\skills\skill-ecommercial' 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\baseline'
```
