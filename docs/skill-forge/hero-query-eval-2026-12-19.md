# 路由 hero-query 评测报告（2026-12-19 · P9）

> 评测对象：单入口 `skills/skill-ecommercial/SKILL.md` 的 19 模块路由
> 评测集：[`hero-queries.jsonl`](hero-queries.jsonl)（67 条）
> 评测方式：**确定性词面代理**（不调用任何 LLM）；统计口径全部来自本机运行输出。

## 一、目标与边界

单入口重构后，19 个专项不再单独注册，路由完全依赖入口 `description` 触发词 + `SKILL.md` §八索引 + `chapters/ch04-选路决策树.md`。
本轮建立一套可复现的公开评测集与评测器，回答两个问题：

1. **入口文本的可达性与一致性**：67 条问法下，词面代理是否能收敛到期望模块/边界拒答；
2. **回归拦截**：改动入口 `description`、§八索引或 ch04 表格时，是否有坏数据对照证明判据能失败。

**这不是宿主 LLM 路由实测**：没有调用任何模型，没有验证宿主是否真的加载 `skill-ecommercial` 或模型在语义层面的选路结果。

## 二、评测集构成

文件：[`hero-queries.jsonl`](hero-queries.jsonl)（LF，67 行，每行一条 JSON）。
字段：`id / query / expected / class / cue`。

| 类别 | 条数 | 编号范围 | 构造方式 |
|---|---:|---|---|
| `direct` | 19 | HQ-001～HQ-019 | 每个内部模块 1 条；问法包含该模块在入口 `description` 里的触发词（与 `spot_check.py` 的 `MODULE_TRIGGERS` 同表） |
| `colloquial` | 38 | HQ-020～HQ-057 | 每个内部模块 2 条口语/症状问法；`cue` 记录对应入口 §八索引行或 ch04 §二/§三 路由表原文 |
| `negative` | 10 | HQ-058～HQ-067 | 期望 `expected=none`；覆盖「何时不用」4 类：非淘系平台（京东 1 / 拼多多 1 / 抖音 2）、当日公告或规则原文 2、竞品实时数据 2、医疗器械资质与审批流程 2 |
| **合计** | **67** | | |

`cue` 只作人工可读的出处提示，不进入评测器语料。

## 三、评测器与确定性路由代理规则

评测器：`.work/skill-forge-run/route_eval.py`（gitignored，不随 public 仓库分发；可用本文第五节命令复现）。

### 3.1 语料抽取（全部来自入口公开文本）

1. **description 触发词**：19 个模块各取 `MODULE_TRIGGERS[mod]`（如 `每日巡店`、`推广红绿灯`、`千牛`）；只在该词确实存在于入口 frontmatter `description` 时计入，否则报 integrity 错误。
2. **`SKILL.md` §八 内部模块索引**：该节内所有含 `references/<mod>/GUIDE.md` 的表格行，去掉 markdown 链接目标只保留文字后计入该模块。
3. **`chapters/ch04-选路决策树.md` §二「按症状选 skill」与 §三「手上有什么」**：每个表格行只计入**从左到右第一个链接的模块**（模拟「先读哪个」），多模块行不重复计入后续模块。
4. **none 语料**：`SKILL.md`「何时用 / 何时不用」中含 `**不用**` 的行 + ch04 §五「什么时候不该用任何 skill」整节。

语料规模（实测）：19 个模块语料 13～119 种 token（domain-growth-ops 119、store-diagnosis 56、daily-store-patrol / profit-model 47、compliance-medical 13），none 类 88 种 token；20 类 df 只在 20 类之间计算。

### 3.2 打分与判定

- **分词**：转小写；中文连续段取 2-gram（单字段取单字）；ascii 段取 `[a-z0-9]{2,}`。
- **权重**：`idf = ln((N+1)/(df+1)) + 1`，`N=20`（19 模块 + none）。
- **打分**：对 query 去重 token 在各语料命中求和，取 argmax。
- **平局**：先比「主索引命中分」（该模块的 description 触发词 + §八索引行），再比命中 token 数，再按固定模块顺序（none 最后）。
- **越界否决**：命中以下领域词直接判 `none`——`京东 / 拼多多 / 抖音 / 公告 / 规则原文 / 实时 / 资质 / 许可证 / 办理流程 / 审批流程`（直接取自「何时不用」4 行与 ch04 §五的领域关键词）。

### 3.3 门禁

- **integrity**：必填 5 字段、id 唯一、class 合法、`negative` 必须 `expected=none`、正例 `expected` 必须属于 19 模块、每模块至少 1 条 direct + 1 条 colloquial、negative ≥5、direct 必须包含该模块触发词、19 模块 GUIDE 存在且被入口链接。
- **退出码**：integrity 无错 + 可达性通过 + **direct 100%** + **negative 100%** → `0`；否则 `1`。
- **colloquial 通过率只披露、不进阻断门禁**（词面代理弱于语义理解，避免把代理弱项当技能缺陷）。

## 四、实测结果

### 4.1 正常数据（2026-12-19 本机实测）

| 类别 | 条数 | 命中 | 通过率 | 进阻断门禁 |
|---|---:|---:|---:|---|
| direct | 19 | 19 | 100.0% | 是 |
| colloquial | 38 | 38 | 100.0% | 否 |
| negative | 10 | 10 | 100.0% | 是 |
| **合计** | **67** | **67** | **100.0%** | — |

- integrity：**PASS**（0 个问题）
- 判定：**GATE PASS**，退出码 `0`，失配 0 条
- 运行留痕：`.work/skill-forge-run/route_eval_result.txt`、`.work/skill-forge-run/route_eval_result.json`

### 4.2 坏夹具对照（证明评测器有牙）

夹具生成脚本：`.work/skill-forge-run/_mkbad_hero.py`（copytree 不删除旧物）。

| 夹具 | 注入缺陷 | 退出码 | 结果 |
|---|---|---:|---|
| A：`bad-hero-queries.jsonl`（68 行） | direct 期望改错（HQ-001）、非法模块名（HQ-003）、negative 期望写成模块（HQ-058）、direct 删触发词（HQ-009）、复制 HQ-002 造成 id 重复 | `1` | integrity **FAIL（7 个问题）**；direct 17/20 = 85.0%；colloquial 38/38；negative 9/10；overall 64/68 = 94.1%；GATE FAIL |
| B：`broken-route-entry/` | description 换成无触发词短串；§八索引行中文线索抹成「—」；ch04 §二/§三/§五内容清空（浅拷贝入口，不删原目录） | `1` | integrity **FAIL（22 个问题：19 个缺触发词 + ch04 §二/§三无模块行 + §五为空）**；模块语料塌缩（daily-store-patrol 47→3、domain-growth-ops 119→3、none 88→69）；direct **1/19 = 5.3%**、colloquial 1/38 = 2.6%、negative 10/10、overall 12/67 = 17.9%；GATE FAIL |

夹具 B 唯一命中的 direct 是 HQ-016（query 含 `AI`，命中 link 文字的 ascii token `ai`）；其余 18 条 direct 全塌到 `none` 或无信号。两份坏夹具运行留痕：`.work/skill-forge-run/route_eval_bad_queries.txt`、`.work/skill-forge-run/route_eval_broken_entry.txt`。

## 五、复现命令（仓库根下 PowerShell）

```powershell
$env:PYTHONIOENCODING='utf-8'
python .work\skill-forge-run\route_eval.py --json-out .work\skill-forge-run\route_eval_result.json --all
python .work\skill-forge-run\_mkbad_hero.py
python .work\skill-forge-run\route_eval.py --queries .work\skill-forge-run\bad-hero-queries.jsonl
python .work\skill-forge-run\route_eval.py --entry .work\skill-forge-run\broken-route-entry
```

预期退出码：第 1 条 `0`（GATE PASS），第 3、4 条 `1`（GATE FAIL）。

## 六、未验证声明（别当已验证引用）

- **真实 LLM 路由未测**：本报告只测确定性词面代理；宿主里模型是否按 description/路由表选中正确模块、是否误触发或漏触发，没有实测数据。
- **评测集为作者构造**：67 条问法按入口文档线索人工撰写，不是线上真实用户日志采样；`colloquial` 另两两对照入口原文，存在「知道答案再问」的循环论证风险，不能外推为语义路由准确率。
- **词面代理的固有盲区**：同义改写、无线索词的口语提问会失分；colloquial 100% 只说明本评测集与入口文本词面重合度高。
- **否决词表为手工 10 词**：只覆盖「何时不用」当前 4 类边界，不覆盖未来新增平台/资质/服务边界。
- **宿主加载与触发链路未测**：未验证 skill index 展示、description 是否被宿主完整读取、实际请求里 skill 是否被加载。
