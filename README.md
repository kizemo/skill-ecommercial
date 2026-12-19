# skill-ecommercial

> 淘宝 / 天猫电商运营 Agent Skills —— 把一套 2013 页的运营知识库，编译成 agent 能直接执行的唯一技能入口 `skill-ecommercial`（内部 19 个按需路由的模块）。

[![skills](https://img.shields.io/badge/skills-1-blue)](skills/)
[![layer](https://img.shields.io/badge/layer-L0%E2%86%92L3-green)](docs/ROADMAP.md)
[![chapters](https://img.shields.io/badge/chapters-97-lightgrey)](skills/)
[![source](https://img.shields.io/badge/source-taobao--operation-orange)](docs/SOURCE-NOTES.md)
[![ci](https://github.com/kizemo/skill-ecommercial/actions/workflows/validate-skills.yml/badge.svg)](https://github.com/kizemo/skill-ecommercial/actions/workflows/validate-skills.yml)
[![audit](https://img.shields.io/badge/skill--forge%20audit-passed-brightgreen)](docs/skill-forge/audit-report-2026-12-18-entry-merge.md)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**[快速开始](#快速开始)** · **[安装](#安装)** · **[怎么用](#怎么用)** · **[技能清单](#技能清单)** · **[安装指南](docs/安装指南.md)** · **[使用说明书](docs/使用说明书.md)**

> ⭐ **如果这套技能帮你省过一次翻半小时笔记的功夫，给个 Star。** 这是最有效的推广。
> 🐛 遇到口径对不上、阈值过时、某个链接死了 —— 直接提 [Issue](https://github.com/kizemo/skill-ecommercial/issues)，别自己改完就装。
> 💬 想讨论方法论、加一本新技能、开源扩展 → [Discussions](https://github.com/kizemo/skill-ecommercial/discussions)。

---

## 目录

- [这是什么](#这是什么)
- [为什么值得用](#为什么值得用)
- [核心特性](#核心特性)
- [最近更新](#最近更新)
- [快速开始](#快速开始)
- [安装](#安装)
- [怎么用](#怎么用)
- [技能清单](#技能清单)
- [一本技能长什么样](#一本技能长什么样)
- [数据来源与可信度](#数据来源与可信度)
- [项目结构](#项目结构)
- [质量保障](#质量保障)
- [文档索引](#文档索引)
- [路线图与边界](#路线图与边界)
- [常见问题](#常见问题)
- [参与贡献](#参与贡献)
- [License](#license)

---

## 这是什么

一套**能照着做**的电商运营方法论技能库，覆盖从选品、测款、推广、转化、客户资产，到数据诊断、大促作战、合规红线的完整链路。

来源是 `taobao-operation` Obsidian 知识库（2112 篇笔记 / 49MB / 10 大业务模块），经 GBRain 导入（2013 页 / 24077 个可检索片段）后逐条编译。

**它不是文档摘要。** 每一本技能交付的是：

| 交付什么 | 具体形态 |
|---|---|
| **框架名** | 用行业自己的语言（`汉堡包计划`、`尖刀连`、`3384 利润公式`、`领先率`、`多品多域`），不另造词 |
| **步骤** | 能落到"今天打开哪个后台、改哪个参数" |
| **判断标准** | 具体阈值，不写"要精细化运营"这种废话 |
| **停止条件** | 什么时候该停、什么时候该降级 |
| **误区与红线** | 知识库里那些真实踩过的坑 |

一句话区别：

> 资料告诉你「爆款有四个阶段」；这本技能告诉你**这个链接现在处在哪个阶段（LQ 公式怎么算）**、**该不该继续投**、**标签怎么叠**、**什么信号出现就切阶段**。

---

## 为什么值得用

### 对运营者：把「搜得到」变成「用得上」

知识库的问题从来不是缺内容，是**内容散在 2112 篇笔记里**——真到要判断"投产这么高为什么不赚钱"，翻半小时也找不到"真实投产去伪"这条公式在本场景的算法。

装上之后，每个高频问题都有固定入口和明确答案：

```
「这个链接投产很高但不赚钱，是真的吗？」
  → profit-model
  → 真实投产 = 投产 × (1−退款率) × (1−间接成交占比) × 拉新成交
  → 附带 3384 利润公式、盈亏平衡 ROI、斩杀线
```

### 对 agent 开发者：给模型「可判断的输入」

大模型最怕的是模糊指令。这套技能的结构就是为模型设计的：

- **`description` 就是索引** —— 唯一入口带齐 19 个模块的触发关键词（"费比异常""投产去伪""禁用词"），宿主只需匹配一次即可进入路由
- **入口 `SKILL.md` 控制在 4000 tokens 以内** —— 正文 3729 tokens（仓库口径），只放路由表与核心公式；模块细节进 `references/<模块>/GUIDE.md` 与 `chapters/` 按需加载，不占常驻预算
- **`cheatsheet.md` 是决策辅助不是术语表** —— 给阈值表、决策树、判据、陷阱；查名词去 `glossary.md` 就行
- **每本都有 `patterns.md`** —— 写明「何时用 / 怎么做 / 代价与风险」，让 agent 知道边界在哪

### 对团队与管理者：统一口径

同一个指标在不同人嘴里有不同算法，是运营团队最贵的内耗。这套技能把口径写死并交叉对账：

- 领先率四档（≥80% / 70-80% / 50-70% / <50% / <30%）
- 退款率按**订单日期**口径，不按当日退款发生额
- 红绿灯用**相对自身 7 日均值**判定，绝对红线单列（体验分 4.6、PXI 70/60、大促退款率 5%、放量 ≤50%）
- 素材冲突时显式标注「口径冲突，需复核」，不私自选一个

### 对数据侧：有两本是真能跑的

19 个内部模块里有两个不一样 —— [`daily-store-patrol`](skills/skill-ecommercial/references/daily-store-patrol/GUIDE.md) **直连 PostgreSQL**，把 ERP 每日订单/成本/推广费用 与 店铺侧流量/客户资产/万相台推广 接成一条每日巡店流水线，附可运行脚本；[`domain-growth-ops`](skills/skill-ecommercial/references/domain-growth-ops/GUIDE.md) 把智篆商业·老草老师的全域增长方法论（含**推广红绿灯**）编译成决策层手册，并附**推广红绿灯报表生成脚本**（商品/系列级走 Excel 通道、店铺/计划级走 PG 通道，输出 Markdown + CSV + Excel 活公式）。

`domain-growth-ops` 的报表脚本已用真实模板（智篆老草《推广红绿灯》V3）与本机 PG 实测跑通，11 项指标口径逐格反推吻合、大盘与明细合计差额逐列对得上：

```
$ python skills/skill-ecommercial/references/domain-growth-ops/scripts/red_green_report.py --self-test
✅ 自检通过：口径、红绿灯边界、双轨取严、大盘识别、坏数据鲁棒性共 45 项断言全部成立
```

对 7 家淘宝店实测跑通，输出红绿灯表、问题清单、机会清单、今日行动项：

```
### 机会项提示（由数据实算，非固定清单）

- 💰 **费比 21.84% 低于 7 日均值 34.89%** → 有预算回收空间，可加投赢家（`wanxiangtai-wujie`）
- 📈 **「手淘搜索」转化率 7.23%**（店铺均值 1.89%，访客 1,742）→ 被低估的来源，可加预算（`keyword-promo`）
- ✅ 大盘新客占比 86.12%（人数口径）达合格线 —— 但该口径在 7 店实测普遍 ≥86%，**判别力低**，拉新/收割以金额口径为准（见下）
- 🟡 **新客成交金额占比 67.35%**（50-70%）→ 资源浪费在收割，查定向与出价（`store-diagnosis`）
- 💤 **沉睡粉丝 9,049 ≥ 活跃粉丝 8,991** → 私域未激活，今日排召回（`customer-asset-ops`）
- 🚀 **加投候选 · 关键词 · 关键词计划_210200防褥疮坐垫A1拉新**（投产 3.86、新客 70、花费 4,123.63）→ 加预算，增幅 ≤50%（`wanxiangtai-wujie`）
```

> 以上为**真实运行输出**（好雅乐店 2026-10-22，7 店同日跑批中的一条），逐字摘录自 `scripts/daily_patrol.py` 的报告，非演示数据。

---

## 核心特性

- ✅ **唯一入口，内部 19 个模块四层分工** —— 对外只注册 1 个技能 `skill-ecommercial`；入口路由到 L1 体系层（8）/ L2 域层（9）/ L3 工具层（2），依赖方向单向，不循环
- ✅ **统一目录结构** —— 入口 `SKILL.md` + 19 个 `references/<模块>/GUIDE.md`（模块内仍是 `chapters/` + `glossary.md` + `patterns.md` + `cheatsheet.md`），机器可校验，禁止嵌套 `SKILL.md`
- ✅ **可运行脚本** —— 巡店脚本对 7 店实测跑通，口令走环境变量，不入库
- ✅ **自动质量门禁** —— 结构 / frontmatter / token 预算 / 占位符 / 交叉引用 / 决策性内容，10 项检查，CI 每次提交跑
- ✅ **入口技能接受过 skill-forge 审计** —— 三裁判结论、两套 token 口径、完整 diff、**逐条归因**（工具建议 × 仓库规范各取哪一条）、**坏数据对照**，全部公开可复核
- ✅ **跨宿主通用** —— Anthropic Agent Skills 开放格式，Claude Code / cc-haha / MiniMax Code / Cursor / Codex 都能装
- ✅ **4 种安装方式** —— 官方 skills CLI、仓库脚本、Claude Code 插件市场、手动拷贝
- ✅ **数字纪律** —— 阈值必须来自知识库原文或数据库实测，缺失标注「未验证」，冲突标注「口径冲突，需复核」

---

## 最近更新

### 2026-12-18 · 单一入口重构：20 个独立技能收成 1 个入口 + 19 个内部模块

对外只暴露一个技能 **`skill-ecommercial`**。原 19 个独立技能全部降为内部模块，搬到 `skills/skill-ecommercial/references/<模块名>/GUIDE.md`，由入口 SKILL.md 的路由表按需分发；模块目录内仍保留 `chapters/`、三件套与脚本。

| 指标 | 重构前（20 个独立技能） | 重构后（1 个入口） |
|---|---|---|
| 宿主技能槽位 | 20 个 | **1 个**（`skill-ecommercial`） |
| 会话级 index 成本 | 4723 tok | **221 tok**（−95.3%） |
| 入口正文体量 | —（20 本各自为政） | **3729 tok**（仓库口径 ≤4000） |
| 模块入口在磁盘的位置 | `skills/<模块>/SKILL.md` | `skills/skill-ecommercial/references/<模块>/GUIDE.md` |
| 门禁 | 20 个 skill / 0 error / 0 warn | **1 个入口 + 19 个内部模块 / 0 error / 0 warn** |

- 入口 `description` 用 `Use when` 起头、228 字符覆盖 19 个模块的触发词，路由表逐条指向 `references/<模块>/GUIDE.md`。
- **没有增删任何阈值数字**；19 个模块的正文、章节、三件套仅做两件事：`SKILL.md` → `GUIDE.md` 改名、头部压缩为一行指回入口。
- 宿主重装：`python scripts/install_skills.py --host claude --force`（MiniMax 把 `claude` 换成 `minimax`）会自动把旧的 19 个独立技能目录与旧入口**移到备份目录** `skills-legacy-backup-<时间戳>`（可恢复），不会直接删除。
- 审计留痕（三裁判、两套 token 口径、坏数据对照 2/15 实测）见 [`docs/skill-forge/audit-report-2026-12-18-entry-merge.md`](docs/skill-forge/audit-report-2026-12-18-entry-merge.md)。

### 2026-10-26 · L0 入口按 skill-forge 审计重写 + 文档备份上线

`skill-ecommercial`（L0 总纲）跑了一遍 [skill-forge](docs/skill-forge/audit-report.md) 六阶段审计，按审计结论重写了入口正文。

| 改动 | 前 | 后 |
|---|---|---|
| **`description`** | 「自我介绍式」+ 19 个关键词（230 字符） | **路由触发器**（`Use when …` + 6 个关键词，102 字符） |
| **index 档成本** | 214 tok（**2.1× 预算**） | **100 tok**（预算内）—— 这一档**每个会话都在付**，20 本一起装就是白拿 2280 tok/会话 |
| **铁律** | 无 | 一行覆盖式铁律：先定位环节 → 再取公式阈值 → 最后才谈动作 |
| **何时用 / 何时不用** | 散在结尾 | 独立小节，5 条「不用」各自给了去处 |
| **路由流程** | 无 | 五步（定位 / 取数 / 取阈 / 选路 / 执行），每步带落点 |
| **误区与红线** | 无 | 4 条常见推托 + 5 条「发现即停」 |
| **输出格式** | 无 | 四行固定交付格式 |
| **验收清单** | 无 | 6 条自查项，与仓库门禁同口径 |
| **读文件条件** | 平铺的文件清单 | 「文件 / 什么时候读 / 不读会怎样」表（渐进式披露） |

**本轮没有增删任何一个阈值数字**，`chapters/`、三件套与另外 19 本技能逐字节未动。

审计留痕全部公开可复核：[`docs/skill-forge/`](docs/skill-forge/)（三裁判结论含**未跑成的那一格**、两套 token 口径、完整 diff、逐条归因、规则化 spot check 的**坏数据对照**）。

> ⚠️ 诚实标注：skill-forge 的 **LLM rubric 裁判在本机没有可用通道，跳过了**（按 RULING-1 记 skipped ≠ 失败）。
> 第三格 spot check 是本轮自写的规则化检查器，已用**故意做坏的副本**验过它逐条报得出（6/15）。
> **「意图是否真的更好」目前没有独立模型背书** —— 详见 [audit-report.md](docs/skill-forge/audit-report.md) 第一节。

同时上线两处新文档：

- **[`docs/技能备份/`](docs/技能备份/)** —— 20 本技能**入口正文的可读副本**，不装技能也能在网页上直接翻；由 `scripts/verify_docs_backup.py` 逐字节校验，漂移即 CI 失败。
- **[`docs/skill-forge/`](docs/skill-forge/)** —— 本次审计的完整留痕。

### 2026-10-25 · 入口统一为 `skill-ecommercial`

**仓库名、插件名、L0 入口技能名，现在三者同名。**

| | 之前 | 现在 |
|---|---|---|
| L0 入口技能 | `taobao-ops-playbook` | **`skill-ecommercial`** |
| GitHub 仓库 | `kizemo/skill-ecommercial` | 不变（核查后已合规，无需改名） |
| Claude 插件 | `skill-ecommercial` | 不变 |

同时做了两处路由消歧：

- 入口技能的 `description` 补上 `skill-ecommercial`、`运营手册总入口` 等触发词，让宿主认得出这是总入口
- `toolchain-ai` 的 `description` 把「AI 巡店」「潜力品筛选」限定为**生意管家自家功能**，不再抢 `daily-store-patrol` / `selection-testing` 的路由

> ⚠️ **改名要重启宿主才生效**。旧目录不会被覆盖安装清掉，自己装的话重装后请手动删掉宿主里的旧入口目录（`taobao-ops-playbook`），否则新旧两个入口会并存。

### 2026-10-25 · 补齐两个真实缺口（双11 拆成两章）

| 新增 | 位置 | 讲什么 |
|---|---|---|
| **老草测款方法** | `selection-testing` ch04 | 相同流量环境、半个月看转化、500 块两条退路、共鸣词包、点击单价进攻 |
| **双11 备战 2026** | `campaign-playbook` ch06 | 资产召回三类、10/15-11/14 节奏窗口、一品多链、SKU 级独立展示、规避系统比价、AI 视觉升级 |
| **双11 官方落地** | `campaign-playbook` ch07 | 活动准备四步曲、先涨后降价格管控、红线价、达摩盘双11 活动（**2024/2025 口径**） |
| **双11 招商规则 2026** | `campaign-playbook` ch08 | **当年官方口径**：报名与节奏时间表（含延长报名、第二波预售）、官方立减与多件优惠限制、三类价格管控、准入/服务/会场（**平台官方规则页原文**；2026-12-19 P5 已按原文重读） |
| **618 执行与复盘闭环** | `campaign-playbook` ch09 | 2026 执行三清单（开门红前/中/收尾）· 2025 官方第二波价盘校验 · 复盘四套指标与整合五步 · 新店启动素材评估（`冷启动.md` 为 stub，不得当原文） |

同时：`domain-growth-ops` 的 ch08 速查表补齐了预算配比与边际拐点阈值；仓库门禁维持 **20 skill / 0 error / 0 warn**，CI 每次 push 自动跑。

> 这几个章节的原始素材**本来就在** `taobao-operation` 知识库里，此前未被使用 —— 所以本库是持续从源库编译的，不是一次性快照。
>
> ⚠️ **唯一例外是 `campaign-playbook` ch08**：2026 官方招商规则**不在知识库里**（库内只有「2024 年双11 活动专区」与「2025 双11 大促专题」两个官方专区），这一章取自**平台官方规则页原文**（2026-12-19 P5 已重读并替换早期媒体转述稿），是本库唯一新增的来源层；官方外链的类目让利档位表已取到并收进 ch08 附录（228 个类目，2026-12-19 Edge 渲染核验），其余外链（叠加规则、最低预售价、除外类目等）仍未取到，未验证项已在章内逐条标注。

---

## 快速开始

三步，大约两分钟。

**第 1 步 · 装**

```bash
npx skills add https://github.com/kizemo/skill-ecommercial -g -a '*' -s '*' -y --copy
```

> Windows 普通权限请保留 `--copy`（默认建符号链接需要管理员）。
> 只想先看看有哪些：`npx skills add https://github.com/kizemo/skill-ecommercial --list`

**第 2 步 · 重启宿主**

技能目录是在会话启动时扫描的，不重启不会生效。

**第 3 步 · 开口**

```
帮我巡一下店，看看费比和投产有没有问题
```

宿主会自动匹配到唯一入口 `skill-ecommercial`，再由入口路由到内部模块 `daily-store-patrol`。

> 不想用 npx？见 [安装](#安装) 里的其它三种方式。

---

## 安装

### 方式 A · 官方 skills CLI（推荐，已实测）

```bash
npx skills add https://github.com/kizemo/skill-ecommercial --list    # 只列不装
npx skills add https://github.com/kizemo/skill-ecommercial -g -a '*' -s '*' -y --copy
```

| 参数 | 含义 |
|---|---|
| `-g` | 装到全局（个人级），不加则装到当前项目 |
| `-a '*'` | 装给所有已支持的 agent |
| `-s '*'` | 装唯一入口 `skill-ecommercial`（19 个内部模块随入口目录一并复制） |
| `--copy` | 复制而非符号链接（Windows 非管理员必加） |
| `-y` | 跳过交互确认 |

### 方式 B · 仓库自带安装脚本

```bash
git clone https://github.com/kizemo/skill-ecommercial.git
cd skill-ecommercial

python scripts/install_skills.py --list-hosts   # 先看本机会装到哪里
python scripts/install_skills.py --host claude  # Claude Code / cc-haha
python scripts/install_skills.py --host minimax # MiniMax Code
```

常用参数：`--only skill-ecommercial`（只接受唯一入口名）、`--dry-run`（只看不装）、`--force`（仓库更新后覆盖，并把宿主旧 19 个独立技能移到备份目录）、`--mode symlink`（省磁盘，Windows 需管理员）。

脚本会自动识别本机多个配置根里**哪个才是真身**（符号链接 / 空壳目录都会被排除），只复制目录，不改宿主配置、不写任何口令。

### 方式 C · Claude Code 插件市场

```
/plugin marketplace add kizemo/skill-ecommercial
/plugin install skill-ecommercial@skill-ecommercial
```

> ⚠️ **必须用 Git 方式 add**。用 `marketplace.json` 的直链 URL 时，相对路径不解析，会装空。

装完唯一入口带命名空间显示为 `skill-ecommercial:skill-ecommercial`；内部模块由入口路由，不再逐本占槽位。

### 方式 D · 手动拷贝

```bash
git clone --depth 1 https://github.com/kizemo/skill-ecommercial.git
cp -r skill-ecommercial/skills/* ~/.claude/skills/
```

### 各宿主的技能目录

| 宿主 | 个人级目录 | 项目级目录 |
|---|---|---|
| Claude Code / cc-haha | `~/.claude/skills/` | `.claude/skills/` |
| MiniMax Code | `~/.minimax/skills/`（活跃数据目录；旧版 `~/.minimax/.minimax/skills/` 也兼容） | — |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| OpenCode | `~/.agents/skills/` | `.agents/skills/` |
| Copilot CLI | `~/.agents/skills/` | `.github/skills/` |
| OpenClaw | `${OPENCLAW_STATE_DIR:-~/.openclaw}/skills/` | `skills/` |

> 完整说明（含常见问题）见 **[docs/安装指南.md](docs/安装指南.md)**。

---

## 怎么用

### 1 · 自然语言，宿主自动选（最省事）

唯一入口的 `description` 已覆盖 19 个模块的触发关键词，直接说人话即可：

```
帮我巡一下店，看看费比和投产有没有问题
这个链接投产很高但不赚钱，是真的吗
大促前 30 天该做什么准备
主图点击率太低了怎么改
详情页里"最有效"这种词能用吗
```

### 2 · 斜杠命令，精确指定

```
/skill-ecommercial        # 唯一入口：总纲 / 路由，内部模块由入口按需分发
```

插件方式安装时命名空间为 `/skill-ecommercial:skill-ecommercial`。想精确到某个模块，在消息里点名模块名即可（如「用 store-diagnosis 做店铺诊断」），入口会路由过去。

### 3 · 不知道用哪本？先走 L0 路由

`skill-ecommercial` 是整套技能库的唯一入口，它自己不执行动作，只回答三件事：**我现在在哪一环？这一环该用哪个内部模块？关键公式和阈值是多少？** 下面的模块名都是入口的 `references/<模块名>/GUIDE.md` 路由目标。

或者直接查这张症状速查表：

| 你遇到的情况 | 路由到哪个模块 |
|---|---|---|
| 不知道该用哪个模块、现在在哪一环 | `skill-ecommercial` |
| 每天开店要做一次全店体检 | `daily-store-patrol` |
| 费比突然变高，投产好看却不赚钱 | `store-diagnosis` → `profit-model` |
| 不知道哪个链接该加钱、该停 | `sabc-product-tiering` |
| 钱花在哪没生效 | `store-diagnosis` |
| 计划怎么搭、预算怎么加减 | `wanxiangtai-wujie` |
| 费比红线、推广红绿灯、该给谁加钱该停谁 | `domain-growth-ops` |
| **要一份推广红绿灯报表 / 目标该定多少** | `domain-growth-ops` ch09 + 报表脚本 |
| 搜索没点击、排名被抢 | `keyword-promo` |
| 有流量没成交、主图/详情页要改、客单价上不去或要搭多链接矩阵 | `conversion-optimization` |
| 定价、活动空间、最低价 | `pricing-margin` |
| 大促节奏、蓄水、价盘 | `campaign-playbook` |
| 双11 备盘、链接矩阵、资产召回 | `campaign-playbook` |
| 双11 报名什么时候截止、官方立减怎么设 | `campaign-playbook`（ch08，2026 当年官方口径） |
| 新品测不出结果、测款没转化、要不要放弃 | `selection-testing` |
| 指标口径、老板要什么数 | `data-metrics` |
| 人群分层、召回、复购 | `customer-asset-ops` |
| 算账、盈亏平衡、投产去伪 | `profit-model` |
| 链接处在爆款哪个阶段、标签怎么叠 | `hit-product-lifecycle` |
| 主图素材、视觉升级 | `visual-material` |
| 千牛 AI、生意管家、智能体怎么配 | `toolchain-ai` |
| 禁用词、资质、处罚风险、四品类打法（家用 / 中医 / 敷料） | `compliance-medical` |
| 要开一款新品、趋势词怎么找 | `trend-keyword-launch` |
| 差评里藏着什么需求 | `review-insight-mining` |

完整版见 [`docs/使用说明书.md`](docs/使用说明书.md)。

### 4 · 只想当资料查

每本都有 `cheatsheet.md`（一页决策速查）和 `glossary.md`（术语表，标注来源笔记），让 agent 直接读这两个文件就能拿到最密的信息。

---

## 技能清单

对外只注册 **1 个入口技能** `skill-ecommercial`；内部按四层组织 **19 个模块**（每个模块的入口正文在 `skills/skill-ecommercial/references/<模块名>/GUIDE.md`），全部已制作并通过质量门禁。

### 入口 · 总纲与路由（1 个技能槽位）

| 名称 | 用途 |
|---|---|
| [`skill-ecommercial`](skills/skill-ecommercial/SKILL.md) | **唯一入口（总纲 + 路由）**：环境变化、四大金刚、15 条核心公式、爆款四阶段、选路决策树 + 19 个模块路由表 —— **不知道用哪个模块时先走入口** |

### L1 · 体系层（8 个内部模块 · 跨模块核心方法论）

| 名称 | 用途 |
|---|---|
| [`store-diagnosis`](skills/skill-ecommercial/references/store-diagnosis/GUIDE.md) | 店铺经营诊断：领先率四档阈值、四层分析法、归因切换法 |
| [`sabc-product-tiering`](skills/skill-ecommercial/references/sabc-product-tiering/GUIDE.md) | 货盘分级与资源分配：S/A/B/C 判定、预算比例、动态调级 |
| [`wanxiangtai-wujie`](skills/skill-ecommercial/references/wanxiangtai-wujie/GUIDE.md) | 万相台无界投放：成交机会公式、多品多域、P1-P4 方法论 |
| [`hit-product-lifecycle`](skills/skill-ecommercial/references/hit-product-lifecycle/GUIDE.md) | 爆款全生命周期：四阶段、LQ/BQ/CQ、叠标体系 |
| [`customer-asset-ops`](skills/skill-ecommercial/references/customer-asset-ops/GUIDE.md) | 人群资产运营：AIPL/O-AIPL/RFM、召回与复购 |
| [`profit-model`](skills/skill-ecommercial/references/profit-model/GUIDE.md) | 盈利体系与算账：盈亏平衡 ROI、斩杀线、顺逆差、投产去伪 |
| [`daily-store-patrol`](skills/skill-ecommercial/references/daily-store-patrol/GUIDE.md) | **每日巡店（数据驱动）**：连 PG 库逐日体检全店 —— 红绿灯表、异动规则库 28 条、重点商品/计划名单、**可直接跑的巡店脚本** |
| [`domain-growth-ops`](skills/skill-ecommercial/references/domain-growth-ops/GUIDE.md) | **全域增长操盘（决策层）**：智篆商业·老草方法论 —— 推广红绿灯两轴三色与四场景、**推广目标双轨取严与红绿灯报表生成（附可运行脚本）**、费比三口径与系列化核算、人群资产分层、系列看板赛马、Gap 公式、左侧拉新两步验证 |

### L2 · 域层（9 个内部模块 · 单业务域专项）

| 名称 | 用途 |
|---|---|
| [`selection-testing`](skills/skill-ecommercial/references/selection-testing/GUIDE.md) | 选品与测款：七维选品、五大选款法、虚假爆款识别、测图判据、老草测款方法（共鸣词包 / 点击单价进攻 / 相同流量环境） |
| [`keyword-promo`](skills/skill-ecommercial/references/keyword-promo/GUIDE.md) | 关键词与搜索推广：十三式战法、大词/精准词/长尾词分层、竞品截流 |
| [`conversion-optimization`](skills/skill-ecommercial/references/conversion-optimization/GUIDE.md) | 转化与客单：决策链路优先级、SKU 五要素与策划、FABE 主图、买家秀五法、客单价分层与多链接矩阵、爆款三要素、竞品防守三不原则、展现价值与转化漏斗诊断 |
| [`pricing-margin`](skills/skill-ecommercial/references/pricing-margin/GUIDE.md) | 定价与费比：科学定价、预留空间公式、最低价管控、费比核算 |
| [`campaign-playbook`](skills/skill-ecommercial/references/campaign-playbook/GUIDE.md) | 大促作战：六大 S 级大促节奏、报名四要点、蓄水与付费节奏、价盘管控、**双11 三层口径**（2026 备战方法论 / 2024-2025 官方走查 / **2026 官方规则与时间表**）、**618 执行清单与复盘闭环**（2026 执行 / 2025 官方价盘 / 复盘整合） |
| [`data-metrics`](skills/skill-ecommercial/references/data-metrics/GUIDE.md) | 指标口径与考核维度：四大金刚、8 维度考核、建模路线 |
| [`visual-material`](skills/skill-ecommercial/references/visual-material/GUIDE.md) | 视觉与素材：素材革命八大入口、每周素材 SOP、主图裂变、AI 主图四法 |
| [`toolchain-ai`](skills/skill-ecommercial/references/toolchain-ai/GUIDE.md) | 工具链与 AI 提效：千牛 AI/生意管家三层架构、1 店长+6 数字员工、智能体与多 Agent 配置 |
| [`compliance-medical`](skills/skill-ecommercial/references/compliance-medical/GUIDE.md) | 医疗器械合规红线：禁用词全表、处罚分级、巡检 SOP；四品类打法（家用 / 中医器械 / 医用敷料 / 器械电商）与好雅乐四高人群专项 |

### L3 · 工具层（2 个内部模块 · 可直接跑的作业包）

| 名称 | 用途 |
|---|---|
| [`trend-keyword-launch`](skills/skill-ecommercial/references/trend-keyword-launch/GUIDE.md) | 趋势词开款引擎：10 步开款流程、词语 7 分类、词包分层、SAB 分级、表格化输出 |
| [`review-insight-mining`](skills/skill-ecommercial/references/review-insight-mining/GUIDE.md) | 评价挖掘与需求洞察：12 Prompt 链、评价 5 分级、需求地图、冲突点挖掘 |

---

## 一本技能长什么样

```
skills/
└── skill-ecommercial/              唯一入口（全库只此一个 SKILL.md）
    ├── SKILL.md                    入口：frontmatter + 总纲 + 19 模块路由表
    ├── chapters/                   入口自己的分主题深读文档
    ├── glossary.md / patterns.md / cheatsheet.md
    └── references/
        ├── <模块名>/GUIDE.md       内部模块入口正文（无 frontmatter）
        ├── <模块名>/chapters/      模块分主题深读文档，按需加载
        ├── <模块名>/glossary.md / patterns.md / cheatsheet.md
        └── <模块名>/scripts/       可执行脚本（可选，2 个模块带）
```

**为什么这样分**

- 唯一 `SKILL.md` 永远是入口 —— 上下文压缩从尾部截断，最重要的路由与公式放最前；模块一律 `GUIDE.md`，禁止嵌套 `SKILL.md`
- 细节进模块 `GUIDE.md` 与 `chapters/` 按需加载，不占常驻预算（按哪一份由入口路由表决定）
- `cheatsheet.md` 是决策辅助而不是术语表 —— 术语查 `glossary.md` 就行
- `patterns.md` 强制写明代价，让 agent 知道什么时候**不该**用这个方法

`SKILL.md` 的 frontmatter 只有两个字段，遵循 Anthropic Agent Skills 开放格式：

```yaml
---
name: skill-ecommercial
description: "Use when 淘系（淘宝/天猫）运营遇到任何问题：不知该用哪个模块、问题出在哪一环、公式阈值怎么取；要定推广目标、出推广红绿灯报表、每日巡店、店铺诊断；或涉及选品测款、货盘分级、万相台无界投放、新品打爆、人群资产、利润算账、关键词推广、转化优化、定价费比、大促报名、数据指标、素材视觉、千牛与 AI 工具链、医疗器械合规、趋势词开款、评价挖掘。唯一入口，按路由表分发到 19 个内部模块。关键词：电商运营、运营总纲、运营手册、GSV、领先率、SABC。"
---
```

全库只有入口 `skill-ecommercial` 带 frontmatter（只有 `name` + `description` 两个键）；`description` 写**单行**、`Use when` 起头，覆盖 19 个模块的触发关键词——它就是宿主匹配技能的索引。内部模块的 `GUIDE.md` 不带 frontmatter，靠入口路由表与相对链接被调用。审计过程见 [`docs/skill-forge/`](docs/skill-forge/)。

---

## 数据来源与可信度

所有内容来自 `taobao-operation` Obsidian 知识库（2112 篇 / 49MB），经 GBRain 导入（2013 页 / 24077 片段）后逐条编译；数据侧结论来自本机 PostgreSQL 实测（`taobao` 库店铺侧 + `erp` 库交易成本侧，7 个淘宝店铺）。

**编写纪律**

- 数字必须来自知识库原文或数据库实测，**不凭空补全**
- 保留原始专名（`汉堡包计划`、`尖刀连`、`3384 利润公式`、`领先率`、`多品多域`…），不意译
- 素材互相矛盾时**显式标注「口径冲突，需复核」**，不私自选一个
- 无法验证的内容标注「未验证」
- 数据库查询的字段名先对 `information_schema` 核过，查询失败必须可区分于"无数据"

**时效性**：阈值是 2026 上半年口径快照。平台规则会变 —— **落地前核对当期平台公告**。

详见 [`docs/SOURCE-NOTES.md`](docs/SOURCE-NOTES.md)。

---

## 项目结构

```
skill-ecommercial/
├── skills/skill-ecommercial/  # 唯一入口 + references/ 下 19 个内部模块
├── scripts/
│   ├── validate_skills.py     # 质量门禁：10 项检查
│   ├── install_skills.py      # 安装脚本：自动识别宿主目录
│   ├── verify_install.py      # 安装验收：逐文件 SHA256 比对仓库与宿主
│   └── verify_docs_backup.py  # 文档备份校验：docs/技能备份/ 与 skills/ 逐字节一致
├── docs/
│   ├── 安装指南.md            # 装到哪、怎么装、怎么调、常见问题
│   ├── 使用说明书.md          # 面向使用者的非技术说明
│   ├── 技能地图.html          # 可视化技能地图
│   ├── 技能备份/              # 20 份可读副本：入口 SKILL.md + 19 份模块 GUIDE.md
│   ├── skill-forge/           # skill-forge 审计留痕（判据 / diff / 逐条归因）
│   ├── ROADMAP.md             # 四层架构与制作批次
│   └── SOURCE-NOTES.md        # 来源与可信度
├── .claude-plugin/            # Claude Code 插件市场清单
├── .github/workflows/         # CI：每次提交跑质量门禁 + 备份漂移校验
└── LICENSE                    # MIT
```

---

## 质量保障

`scripts/validate_skills.py` 校验唯一入口 + 19 个内部模块，CI 每次提交自动执行：

1. 目录结构完整性（单入口 + 19 模块白名单 + 禁止嵌套 `SKILL.md`）
2. 入口 frontmatter 合法（仅 `name` + `description`），`name` 与目录名一致；模块 `GUIDE.md` 不带 frontmatter
3. `description` 单行、`Use when` 起头且覆盖 19 模块触发词
4. 入口 `SKILL.md` 与模块 `GUIDE.md` 正文 token 预算（4000）
5. 无占位符残留（TODO / TBD / 待补充 / FIXME / lorem）
6. 章节非空且不过大
7. `cheatsheet.md` 具决策性（决策标记 + 表格），不是术语罗列
8. `glossary.md` 条目数与来源标注
9. `patterns.md` 的「何时用 / 代价」格式
10. 交叉引用指向真实存在的模块（相对 markdown 链接，禁止残留 wikilink）

```bash
python scripts/validate_skills.py --root .
# 检查 1 个入口 skill + 19 个内部模块：0 error / 0 warn
```

**装完还能再验一次** —— `scripts/verify_install.py` 逐文件比 SHA256，确认宿主里的内容与仓库完全一致（挡住"文件在但内容是旧版"）：

```bash
python scripts/verify_install.py
# ✅ 验收通过：2 个宿主、唯一入口 skill-ecommercial（内部模块 19 个），文件与仓库一致、frontmatter 均为 name+description、无旧独立技能残留
```

**文档备份也要验** —— `docs/技能备份/` 是入口 `SKILL.md` + 19 份模块 `GUIDE.md` 的可读副本，副本会过期，所以同样有门禁：

```bash
python scripts/verify_docs_backup.py
# 备份校验通过：1 份入口 SKILL.md + 19 份模块 GUIDE.md（共 20 份）与 skills/ 逐字节一致。
```

改了 `skills/` 之后重新生成：

```bash
python scripts/verify_docs_backup.py --write
```

**这套技能自己也接受审计** —— 单入口 `skill-ecommercial` 跑过两轮 [skill-forge](docs/skill-forge/audit-report-2026-12-18-entry-merge.md) 审计（2026-10-26 入口重写 + 2026-12-18 单入口重构），判据、完整 diff、逐条归因、以及**坏数据对照**全部公开在 [`docs/skill-forge/`](docs/skill-forge/)，包括**没跑成的裁判**。

---

## 文档索引

| 文档 | 适合谁读 |
|---|---|
| [`docs/安装指南.md`](docs/安装指南.md) | 要装的人 —— 各宿主目录、4 种安装方式、5 种调用方式、常见问题 |
| [`docs/使用说明书.md`](docs/使用说明书.md) | 要用的人 —— 非技术语言的分工说明、症状速查表、一分钟速查 |
| [`docs/技能地图.html`](docs/技能地图.html) | 想知道全貌的人 —— 可视化四层架构（浏览器直接打开） |
| [`docs/技能备份/`](docs/技能备份/) | 只想看不想装的人 —— 入口 SKILL.md + 19 份模块 GUIDE.md 的网页可读副本 |
| [`docs/skill-forge/`](docs/skill-forge/) | 关心质量的人 —— 单入口两轮审计报告、判据、完整 diff、逐条归因 |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | 关心设计的人 —— 四层架构、入口 + 19 模块规划、制作批次、已知缺口 |
| [`docs/SOURCE-NOTES.md`](docs/SOURCE-NOTES.md) | 关心可信度的人 —— 来源、纪律、验证记录 |

---

## 路线图与边界

**已覆盖**（知识库 10 大业务模块的笔记数，实测）：

| 模块 | 笔记数 | 落到哪本 |
|---|---|---|
| 95-团队与方法论 | 233 | `skill-ecommercial`、`domain-growth-ops`、`store-diagnosis`、`toolchain-ai` |
| 30-流量与推广 | 139 | `wanxiangtai-wujie`、`keyword-promo`、`domain-growth-ops` |
| 20-选品与商品 | 32 | `selection-testing`、`sabc-product-tiering`、`hit-product-lifecycle` |
| 10-战略与商业模式 | 27 | `skill-ecommercial`、`profit-model` |
| 70-数据与诊断 | 19 | `data-metrics`、`store-diagnosis`、`daily-store-patrol` |
| 50-客户与私域 | 13 | `customer-asset-ops` |
| 80-店铺后台与工具 | 12 | `toolchain-ai` |
| 60-活动与大促 | 11 | `campaign-playbook` |
| 90-平台规则与合规 | 10 | `compliance-medical`（2026-12-19 P6 另从 10-战略与商业模式 4 篇概念笔记 + 95 运营笔记 2 篇 + 01-Projects 好雅乐坐诊提炼 2 篇补入 ch06 四品类打法） |
| **40-转化与客单** | **4** | `conversion-optimization` —— 模块目录 4 篇（最稀疏），但转化/客单主题已于 2026-12-19 P4 从 20/30/95 模块补入 6 篇素材（ch06–ch08），不再单薄 |

**边界**

- **只覆盖淘系**（淘宝 / 天猫）。京东、拼多多、抖音的对应方法论在知识库中另有笔记，尚未 skill 化
- **医疗器械相关内容仅适用于医疗器械类目**（`compliance-medical`）；四品类经营数字来自概念笔记与坐诊提炼，冲突见 `compliance-medical` ch06 §六
- **ERP 商品编码 ↔ 万相台宝贝ID 两套编码尚未对齐**，潜力品识别只能人工映射，已在技能中标注「未验证」
- 阈值是 2026 上半年快照，**落地前核对当期平台公告**
- **大促规则按年份标注，分三层**：`campaign-playbook` ch06 = 2026 备战方法论（少壮讲义）｜ch07 = **2024/2025 官方走查**（动作骨架，日期全部失效）｜ch08 = **2026 当年官方规则**（报名与节奏时间表可直接用）；**618 同理**：ch09 §一～§二 = 2026 执行清单｜§三 = **2025 官方第二波价盘校验**（日期与玩法失效）｜§四 = **按原文落点整合的复盘五步**（非原文 SOP，复盘完整 SOP 素材未覆盖）
- ⚠️ **ch08 是本库唯一的新来源层**：内容取自**平台官方规则页原文**（2026-12-19 重读），不是知识库原文。时间表、官方立减、价格管控（校验期 2026-09-06 – 11-13、预热涨幅 ≤20% 含、三类管控）已按原文核实；**类目让利档位表已取到**（228 个类目，收进 ch08 附录，2026-12-19 Edge 渲染核验）；**叠加规则、类目最低预售价、除外类目等外链仍未取到**，落地前回官方页面核对

**后续可补**（按优先级）

1. ~~**40-转化与客单模块补强**~~ —— **2026-12-19 P4 已完成**：从 20/30/95 模块补 6 篇素材，`conversion-optimization` 新增 ch06 客单价分层与多链接矩阵 / ch07 SKU 策划与竞品防守 / ch08 展现价值与转化漏斗诊断（余下未验证项见 `docs/SOURCE-NOTES.md`）
2. ~~**2026 官方规则的类目档位与校验期阈值**~~ —— **2026-12-19 P5 已完成主体**：ch08 已按平台官方规则页原文重写，补齐时间表（含延长报名、第二波预售）、官方立减、多件优惠限制、三类价格管控（校验期 2026-09-06 – 11-13、预热涨幅 ≤20% 含）、准入与服务；**类目让利档位表已于 2026-12-19 补抓入 ch08 附录**（228 个类目，15% 档 204 / 5% 档 8 / 1% 档 16）；**叠加规则、类目最低预售价、除外类目等外链仍未取到**
3. ~~**医疗器械四品类打法**~~ —— **2026-12-19 P6 已完成**：`compliance-medical` 新增 ch06（家用 / 中医器械 / 医用敷料 / 器械电商四品类 + 好雅乐四高人群专项）；四品类经营数字为概念笔记口径、未核对当期平台公告，6 项资质/口径冲突已并列登记（余下未验证项见 `docs/SOURCE-NOTES.md`）
4. ~~**关键词十三式后 8 式**~~ —— **2026-12-19 P7 已完成**：`keyword-promo` 新增 ch06，补齐第六式品牌词计划 + 总纲2 七篇（创意互补 / 精准词扩词 / 省油宝 / 流量智选词包 / 卖点词包 / 趋势明星 / 智能选品），共 13 个计划模板（编号顺排口径冲突见 `docs/SOURCE-NOTES.md`）
5. ~~**618 项目级复盘闭环**~~ —— **2026-12-19 P8 已完成**：`campaign-playbook` 新增 ch09（2026 执行三清单 + 2025 官方第二波价盘校验 + 复盘整合五步）；**新店启动项目仍缺**（目录 placeholder，`冷启动.md` 为 Phase 4 stub 二次加工，不得当原文引用）
6. 京东 / 拼多多 / 抖音对应技能、更多行业类目合规包、趋势词开款与评价挖掘的自动化脚本

---

## 常见问题

**Q：装完 `/skill-name` 说找不到？**
A：没重启宿主。技能目录在会话启动时扫描。

**Q：宿主里还留着旧的 19 个独立技能（或旧的 `taobao-ops-playbook`）怎么办？**
A：重装时加 `--force`，脚本会把不属于新布局的旧独立技能目录与旧入口**移到备份目录** `skills-legacy-backup-<时间戳>/`（可恢复，不直接删除）：

```bash
python scripts/install_skills.py --host claude  --force
python scripts/install_skills.py --host minimax --force
```

确认新入口工作正常后，再自行清理那个备份目录。先用 `python scripts/install_skills.py --list-hosts` 看 ★ 标记确认宿主路径。

**Q：Claude Code 装插件后说找不到技能？**
A：多半是用 URL 直链加的市场。要用 Git 方式：`/plugin marketplace add kizemo/skill-ecommercial`。

**Q：Windows 提示权限不足？**
A：符号链接需要管理员权限。加 `--copy`（skills CLI）或用默认的复制模式（仓库脚本）。

**Q：我没有 PostgreSQL，能用吗？**
A：能。入口与 19 个内部模块里只有 `daily-store-patrol` 需要数据库（`domain-growth-ops` 的报表脚本**可选**连库，不给库参数就走 Excel 通道），其余都是纯方法论。

**Q：能只装其中几个模块吗？**
A：不能拆开装 —— 对外只注册一个入口技能 `skill-ecommercial`，19 个模块随入口目录一并复制（入口的 `references/` 是它的一部分）。安装后用「点名模块名」让入口路由即可；`--only` 也只接受 `skill-ecommercial`。

**Q：装在哪？C 盘还是 E 盘？**
A：跑 `python scripts/install_skills.py --list-hosts`，看 ★ 标记 —— 那是脚本实际会写的位置。同一台机器上可能同时存在多个配置根，其中一个是符号链接或空壳。

**Q：仓库更新了，已装的宿主怎么同步？**
A：重跑安装脚本并加 `--force`，**装过的每个宿主都要跑一遍**：

```bash
python scripts/install_skills.py --host claude  --force
python scripts/install_skills.py --host minimax --force
```

然后**重启宿主**。校验两侧是否与仓库一致：

```bash
python scripts/verify_install.py          # 全部宿主
python scripts/verify_install.py minimax # 只查 MiniMax Code
```

它会逐文件比对 **SHA256**（不只是文件名），所以"仓库更新了但没重装"这种**旧版内容残留**也能被抓出来。

**Q：`docs/技能备份/` 是什么？我能直接改里面的文件吗？**

A：那是入口 `SKILL.md` 与 19 份模块 `GUIDE.md`（共 20 份）的**网页可读副本**，给不想 clone、不想装宿主、只想在网页上翻的人看。
**改它没用** —— 下次同步会被覆盖。**权威版在 [`skills/`](skills/)**，要改就改那边，改完跑：

```bash
python scripts/verify_docs_backup.py --write   # 重新生成
python scripts/verify_docs_backup.py           # 只校验（CI 跑这个）
```

**Q：这套技能自己被审计过吗？**

A：跑过两轮 [skill-forge](docs/skill-forge/audit-report-2026-12-18-entry-merge.md) 审计：2026-10-26 入口重写，2026-12-18 单入口重构。
审计留痕全公开，包括**坏数据对照**（单入口 spot check 器在故意做坏的副本上只过 2/15，逐条报得出；旧多技能版为 6/15）和**异常对照**。
2026-10-26 因无裁判通道而 skipped 的 LLM rubric 已于 **2026-12-19 P11 打通并补跑**（MiniMax-M4 异构裁判 0.63，反向对照 0.0，见 [LLM rubric 报告](docs/skill-forge/llm-rubric-2026-12-19.md)）。详见 [`docs/skill-forge/`](docs/skill-forge/)。

**Q：双11 那本里的报名截止时间是 2026 的吗？**
A：分三层看 —— **ch06 是 2026 方法论**（资产召回、一品多链、10/15-11/14 窗口）；**ch07 是 2024/2025 官方走查**（报名四步曲、先涨后降阈值、达摩盘活动 —— **动作骨架，日期全部失效**）；**ch08 是 2026 当年官方规则原文**（预售报名 **10/15 19:59** 截止、现货报名 **10/19 23:59** 截止（延长至 **10/29 23:59**）、第二波预售报名 **10/29 12:00 – 11/06 09:59**、现货售卖 **10/20 20:00 – 11/13 23:59**；价格校验期 **2026-09-06 – 11-13**、预热先涨后降 **≤20%（含）**、三类价格管控）。✅ 官方外链的**类目让利档位表**已于 2026-12-19 取到（228 个类目，15% 档 204 / 5% 档 8 / 1% 档 16，见 ch08 附录）；⚠️ 叠加规则、类目最低预售价、除外类目等外链仍未取到，落地前回官方页面核对。

**Q：双11 的「报名」到底按哪个时间？**
A：最容易错的一格 —— 2025 是「**店铺报名**」（天猫 10/20 0 时、淘宝 11/1 0 时），2026 改成「**商品报名**」分**预售/现货两段**，且天猫还有**延长报名（10/21 15:00 – 10/29 23:59）**与**第二波预售报名（10/29 12:00 – 11/06 09:59）**。拿 2025 的 10/20 去卡 2026 的商品报名会**晚 5 天**。另外**天猫是预售+现货双线，淘宝只有现货一条线**。

---

## 参与贡献

**加一个内部模块**

1. 在 `skills/skill-ecommercial/references/<模块名>/` 下放 `GUIDE.md` + `chapters/` + `glossary.md` + `patterns.md` + `cheatsheet.md`
2. 不加 frontmatter，`GUIDE.md` 首行写 `> 内部模块｜入口：[SKILL.md](../../SKILL.md)`；禁止嵌套 `SKILL.md`
3. 在入口 `SKILL.md` 的路由表与 `description` 触发词里挂上这个模块（`references/<模块名>/GUIDE.md` 相对链接）
4. 入口正文与模块 GUIDE 都控制在 4000 tokens 内
5. 跑 `python scripts/validate_skills.py --root .` 直到 0 error / 0 warn
6. 跑 `python scripts/verify_docs_backup.py --write` 同步 `docs/技能备份/`
7. 提 PR

**改内容**

- 数字必须能追到来源（知识库原文或数据库实测）
- 素材冲突标「口径冲突，需复核」，缺失标「未验证」
- 交叉引用用相对 markdown 链接（如 `[store-diagnosis](references/store-diagnosis/GUIDE.md)`），禁止 wikilink
- 改完 `skills/` 记得跑 `python scripts/verify_docs_backup.py --write`，否则 CI 的备份漂移校验会红

**想让入口技能更准**

`skill-forge` 的审计留痕就是范例：[`docs/skill-forge/`](docs/skill-forge/) 里放了三裁判结论（含没跑成的那一格）、
两套 token 口径、完整 diff、**逐条归因**（工具建议 × 仓库规范各取哪一条）和**坏数据对照**。
「自己写的检查器必须造一份坏数据验它有牙」——本库对门禁脚本也是这么要求的。

CI 会在每次 push 时跑门禁，不过门禁不会合。

---

## License

MIT —— 见 [LICENSE](LICENSE)。

> ⚠️ 内容为知识库内容的**结构化编译与再表达**，非原文复制。原始知识库含第三方培训内容（如智篆商业系列课程），使用者需自行确认相应内容的再分发授权。
