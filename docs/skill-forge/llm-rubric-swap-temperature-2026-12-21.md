# LLM rubric 顺序互换（M4）与温度 / 随机参数扫描 2026-12-21（P11 后续）

> **后续更新（2026-12-21 晚）**：同日的 M3 顺序互换与跨日漂移追查见 [llm-rubric-m3-swap-drift-2026-12-21.md](llm-rubric-m3-swap-drift-2026-12-21.md)。
>
> 延续 [llm-rubric-threshold-samples-2026-12-20.md](llm-rubric-threshold-samples-2026-12-20.md)：
> 上一轮只对 MiniMax-M3 做了顺序互换、没有温度 / 随机参数记录；本轮补 **MiniMax-M4 的顺序互换对照** 与
> **MiniMax-M4 / MiniMax-M3 对当前入口的温度扫描（default / 0.0 / 0.5 / 1.0）**，并做异常对照。
> **不改 `SKILL.md`、不改 rubric 模板、不调阈值（≥ 0.6）**；模板、运行期评测通道、被测文件与 P11 / variance / multisample / threshold-samples 完全一致。

## 一、目标与边界

- **M4 顺序互换对照**：用 MiniMax-M4 对 `rubric_prompt(BASELINE, CANDIDATE_A)`（基线与当前入口角色互换）评 n=5（default）+ n=3（temperature 0.0），对照正向 `rubric_prompt(BASELINE=旧基线, CANDIDATE=当前入口)`。
- **温度扫描**：MiniMax-M4 / MiniMax-M3 对当前入口（`primary_A`）分别在 default（请求不带 `temperature` 字段）、`temperature=0.0`、`0.5`、`1.0` 下各评 n=3；先做 1 次探针确认端点是否接受 `temperature` 字段。
- **评分口径**：rubric 模板要求「Compare the CANDIDATE against the BASELINE and score how much better the CANDIDATE is, from 0.0 to 1.0」，并写明「Score 1.0 only when candidate clearly better；Score below 0.5 only when candidate genuinely worse」；通过线 `rubric_pass = llm_score >= 0.6`。因此 **0.5 附近 ≈ 两者相当，>0.5 = 候选更好，<0.5 = 候选更差**。
- **M3 顺序互换不重跑**：沿用 2026-12-20 [llm-rubric-threshold-samples-2026-12-20.md](llm-rubric-threshold-samples-2026-12-20.md) §4.4 的 M3 互换 n=3 结果并明确标注跨日，不把跨日差异当同条件比较。
- **凭据安全**：运行前用单条 `Copy-Item` 把本机运行期凭据复制到 gitignored 的 `.work/skill-forge-run/.auth-copy.json`，脚本读取后立即 `unlink`；运行后回读确认副本不存在，结果 JSON 与文档均不含令牌。

## 二、被测文件（盘上 SHA256 / 字节）

| 角色 | 路径 | 盘上字节 | SHA256 |
|---|---|---|---|
| 候选 A（当前正选入口） | `skills/skill-ecommercial/SKILL.md` | 17970 | `ce0974e6412daea48ca99bcb76d993002b7268b827d85229dd187667867baba1` |
| 基线 | `.work/skill-forge-run/baseline-ecommercial/SKILL.md`（gitignored） | 10960 | `7d199af092080f6cdf03f293185a78b13f03ad627fbc179335b3aea0e5d39373` |
| 样本 B（合并前旧 L0 入口） | `.work/_old_skills_snapshot/skills/skill-ecommercial/SKILL.md`（gitignored） | 15521 | `554261442046d6de662931b57350e68aedbbb4e71c191dc9523cc9f559b31b2a` |
| 坏夹具 C | `.work/skill-forge-run/broken-single-entry/SKILL.md`（gitignored） | 76089 | `d60fd2d165b7b5bae4234d782651142f8d809a36fe3e3bcc08c0122b0b757d1f` |

- 本轮实际调用只用到候选 A 与基线两份文本（`primary_A` 与 `swap_baseline_as_candidate`）；样本 B 与坏夹具 C 的 SHA256 与上一轮一致，作为同一评测面一并列示。
- prompt 字符数（盘上结果 JSON 回读）：`primary_A` 16950 字符（SHA256 `6318ab52c6b35373e0c467d40d1428922b7be4f408b89fe45cffe8f7e88cc03d`）；`swap_baseline_as_candidate` 16950 字符（SHA256 `b6b5b7372fea068d1d2d12b904fa010bc84f03aa175e7dd7a9e273370385d161`）。两者字符数相同、内容顺序与角色标签不同。

## 三、调用设计

- 脚本：`.work/skill-forge-run/p15_rubric_swap_temperature.py`（gitignored）；结果：`.work/skill-forge-run/p15-rubric-swap-temperature-result.json`（gitignored，无令牌；每次调用后落盘）。
- 通道：与 P11 起各轮同一本机运行期评测通道（`https://agent.minimaxi.com/mavis/api/v1/llm` + `/v1/messages`，Anthropic 风格请求体）；仅在 `temperature` 非空时往请求体追加 `"temperature": <值>`，其余字段（`model` / `max_tokens` 2048 / 单条 user 消息）与既有通道一致。
- 调用计划（共 32 次 + 1 次探针 + 2 个异常对照）：
  1. 探针：MiniMax-M4 + `temperature=0.0` + 短 prompt（1 次）。
  2. MiniMax-M4 × `swap_baseline_as_candidate`：default n=5、`temperature=0.0` n=3。
  3. MiniMax-M4 × `primary_A`：default / 0.0 / 0.5 / 1.0 各 n=3。
  4. MiniMax-M3 × `primary_A`：default / 0.0 / 0.5 / 1.0 各 n=3。
- 元数据留痕：结果 JSON 对 MiniMax-M4 的每次调用记录 `stop_reason` / `block_types` / `usage`；MiniMax-M3 的逐次记录未含 `meta` 字段（32 次调用全部拿到分数，无 `error` 条目）。

## 四、实测结果

### 4.1 逐次分数（盘上结果 JSON 回读）

| 模型 | 对象 | 温度 | 第 1 次 | 第 2 次 | 第 3 次 | 第 4 次 | 第 5 次 |
|---|---|---|---|---|---|---|---|
| MiniMax-M4 | 顺序互换（基线与 A 角色互换） | default | 0.22（4.1 s） | 0.24（5.8 s） | 0.28（4.8 s） | 0.27（4.4 s） | 0.32（4.5 s） |
| MiniMax-M4 | 顺序互换（基线与 A 角色互换） | 0.0 | 0.28（5.6 s） | 0.28（4.9 s） | 0.28（6.5 s） | — | — |
| MiniMax-M4 | 当前入口 `primary_A` | default | 0.67（16.2 s） | 0.62（7.0 s） | 0.58（7.7 s） | — | — |
| MiniMax-M4 | 当前入口 `primary_A` | 0.0 | 0.74（9.8 s） | 0.61（8.3 s） | 0.58（4.5 s） | — | — |
| MiniMax-M4 | 当前入口 `primary_A` | 0.5 | 0.72（17.9 s） | 0.62（11.8 s） | 0.72（9.7 s） | — | — |
| MiniMax-M4 | 当前入口 `primary_A` | 1.0 | 0.68（15.6 s） | 0.64（12.1 s） | 0.67（8.7 s） | — | — |
| MiniMax-M3 | 当前入口 `primary_A` | default | 0.66（1.6 s） | 0.62（6.5 s） | 0.62（1.5 s） | — | — |
| MiniMax-M3 | 当前入口 `primary_A` | 0.0 | 0.45（1.4 s） | 0.48（2.9 s） | 0.74（1.7 s） | — | — |
| MiniMax-M3 | 当前入口 `primary_A` | 0.5 | 0.47（1.3 s） | 0.72（1.7 s） | 0.55（2.5 s） | — | — |
| MiniMax-M3 | 当前入口 `primary_A` | 1.0 | 0.83（1.5 s） | 0.38（1.3 s） | 0.32（1.3 s） | — | — |

- **温度探针**：MiniMax-M4 + `temperature=0.0` + 短 prompt → `ok=true`、`score=1.0`（`parse_score` 取到回答里的数字后按 0..1 截断）、`stop_reason=end_turn`、`block_types=["text"]`、`usage` input 206 / output 3 / cache_read 0、耗时 1.4 s。端点**接受** `temperature` 字段（未返回 400 参数错误）。

### 4.2 汇总统计

| 模型 \| 对象 \| 温度 | n | mean | median | min | max | stdev | ≥0.6 次数 | 过阈率 |
|---|---|---|---|---|---|---|---|---|
| MiniMax-M4 \| 顺序互换 \| default | 5 | **0.266** | 0.27 | 0.22 | 0.32 | 0.0385 | 0/5 | 0.0 |
| MiniMax-M4 \| 顺序互换 \| 0.0 | 3 | **0.28** | 0.28 | 0.28 | 0.28 | 0.0 | 0/3 | 0.0 |
| MiniMax-M4 \| `primary_A` \| default | 3 | **0.6233** | 0.62 | 0.58 | 0.67 | 0.0451 | 2/3 | 0.6667 |
| MiniMax-M4 \| `primary_A` \| 0.0 | 3 | **0.6433** | 0.61 | 0.58 | 0.74 | 0.085 | 2/3 | 0.6667 |
| MiniMax-M4 \| `primary_A` \| 0.5 | 3 | **0.6867** | 0.72 | 0.62 | 0.72 | 0.0577 | 3/3 | 1.0 |
| MiniMax-M4 \| `primary_A` \| 1.0 | 3 | **0.6633** | 0.67 | 0.64 | 0.68 | 0.0208 | 3/3 | 1.0 |
| MiniMax-M3 \| `primary_A` \| default | 3 | **0.6333** | 0.62 | 0.62 | 0.66 | 0.0231 | 3/3 | 1.0 |
| MiniMax-M3 \| `primary_A` \| 0.0 | 3 | **0.5567** | 0.48 | 0.45 | 0.74 | 0.1595 | 1/3 | 0.3333 |
| MiniMax-M3 \| `primary_A` \| 0.5 | 3 | **0.58** | 0.55 | 0.47 | 0.72 | 0.1277 | 1/3 | 0.3333 |
| MiniMax-M3 \| `primary_A` \| 1.0 | 3 | **0.51** | 0.38 | 0.32 | 0.83 | 0.2787 | 1/3 | 0.3333 |

### 4.3 温度扫描（本轮关键结果之一）

- **跨温度均值极差**（盘上 `derived` 字段回读）：MiniMax-M4 对 `primary_A` 四个温度均值 0.6233 / 0.6433 / 0.6867 / 0.6633，**极差 0.0634**；MiniMax-M3 均值 0.6333 / 0.5567 / 0.58 / 0.51，**极差 0.1233**。
- **没有单调关系**：M4 均值随温度 0.0 → 0.5 → 1.0 是升后略降（0.6433 → 0.6867 → 0.6633）；M3 是 default 最高、1.0 最低（0.6333 → 0.5567 → 0.58 → 0.51）。n=3 下不宜解读为趋势。
- **`temperature=0.0` 并未得到确定输出**：M4 三次 0.74 / 0.61 / 0.58（stdev 0.085），M3 三次 0.45 / 0.48 / 0.74（stdev 0.1595）；只有 M4 顺序互换在 0.0 下三次都是 0.28（stdev 0.0）。同一模型、同一 prompt、同一 `temperature=0.0` 仍出现离散输出，因此**不能认为该字段被严格执行为确定性采样**（是否被服务端忽略、映射到他值或只作部分生效，均未验证）。
- **过阈次数随温度变化但样本量小**：M4 在 0.5 与 1.0 各 3/3 过阈，default 与 0.0 各 2/3（各有 1 次 0.58）；M3 只有 default 3/3，0.0 / 0.5 / 1.0 各 1/3。所有组均值都只在 0.51–0.69 之间，离 0.6 阈值余量很窄。

### 4.4 顺序互换对照（MiniMax-M4，本轮关键结果之二）

- **正向**（CANDIDATE=当前入口 A，BASELINE=旧基线）：MiniMax-M4 default n=3 得 0.67 / 0.62 / 0.58（mean **0.6233**，2/3 ≥0.6）；与 2026-12-20 方差轮 [llm-rubric-variance-2026-12-20.md](llm-rubric-variance-2026-12-20.md) 的 M4 正向 n=5（0.62–0.66，mean 0.64，5/5 ≥0.6）大体一致。
- **互换**（CANDIDATE=旧基线，BASELINE=当前入口 A，prompt SHA256 见 §二）：MiniMax-M4 default n=5 得 0.22 / 0.24 / 0.28 / 0.27 / 0.32（mean **0.266**，0/5 ≥0.6）；`temperature=0.0` n=3 得 0.28 / 0.28 / 0.28（mean **0.28**，0/3 ≥0.6）。
- **方向一致**：正向 0.6233 > 0.5 判「A 比旧基线好」；互换 0.266 < 0.5 判「旧基线比 A 差」，两者指向同一内容排序；`derived` 记录 `delta_swap_minus_primary = -0.3573`、`delta_swap_T0.0_minus_primary_default = -0.3433`。与 MiniMax-M3 在 2026-12-20 的互换结果（正向 0.424、互换 0.4433，两向都 <0.5，自相矛盾）不同。
- **边界**：M4 互换 n=5 分数集中（0.22–0.32，stdev 0.0385）只能说明「在这一对文本与该 rubric 下，M4 的两个方向都给出同一排序」，**不等于** rubric 分数具备跨裁判稳定性或评审级可信度；M3 的 12-20 互换仍是跨日数据（见 §4.5）。

### 4.5 MiniMax-M3 跨日 / 跨会话漂移（本轮如实记录的事实）

- **2026-12-20**（[llm-rubric-multisample-2026-12-20.md](llm-rubric-multisample-2026-12-20.md)）：MiniMax-M3 对 `primary_A` n=5 得 0.42 / 0.48 / 0.42 / 0.46 / 0.34（mean **0.424**，**0/5 ≥0.6**，5 次全部 <0.5）。
- **2026-12-21**（本轮）：MiniMax-M3 对同一 `primary_A`（同文件 SHA256、同 prompt SHA256、同通道）default n=3 得 0.66 / 0.62 / 0.62（mean **0.6333**，**3/3 ≥0.6**）。
- 同一 prompt 两天结论相反；同时本轮 M3 在 `temperature=0.0 / 0.5 / 1.0` 下均值 0.5567 / 0.58 / 0.51（1/3 过阈），与 12-20 的 0.424 也不同。
- **原因未查明**，只能列出可能方向（服务端路由 / 默认采样参数 / 模型版本滚动更新 / 请求元数据差异），均未验证；因此本轮**不把 M3 12-20 与 12-21 的数据放在同一张表里做同条件比较**，也不据此改写 12-20 报告的结论。M3 12-21 的 default 3/3 过阈只说明「同一天同一默认配置下这次 n=3 通过了」，不推翻 12-20 的「换裁判结论翻转」。

### 4.6 调用元数据（仅记录，不作结论）

- MiniMax-M4 的 20 次调用 `stop_reason` 均为 `end_turn`、`block_types` 均为 `["thinking", "text"]`。
- `usage` 显示 prompt 缓存：每组第 1 次多为 `input_tokens` 8104–8232 / `cache_read_input_tokens` 0 或 128，同组后续多为 `input_tokens` 40 / `cache_read_input_tokens` 8192；`output_tokens` 188–1008，其中 `thinking_tokens` 占绝大部分（182–1002）。是否影响评分未验证。
- 单次耗时：M4 4.1–17.9 s，M3 1.3–6.5 s。

## 五、异常对照（证明不会静默给 0 分）

| 夹具 | 实测 |
|---|---|
| 裁判回答无数字：`no number here at all` | 抛 `RubricError: no score found in judge answer: 'no number here at all'` |
| 用无效 token 发真实请求 | 抛 `RubricError: judge HTTP 401: {"code":401,"message":"auth failed"}` |

- 32 次实测调用全部返回可解析分数，没有 `error` 条目；若未来某次调用失败，脚本会把错误记入 `calls` 的 `error` 字段而不是当 0 分。

## 六、局限与未验证

- **温度字段只证实「被接受」**：探针只证明端点不拒绝 `temperature`；`temperature=0.0` 仍有离散输出，**不能证明该参数实际控制了采样**，也未测其他随机参数（top_p / seed 等）。
- **n 小**：每个温度组 n=3，互换 default n=5；组内 stdev 与 n 的关系未做统计检验。
- **M3 跨日漂移原因未查**：12-20 与 12-21 同条件结果相反；本轮未同日重跑 M3 顺序互换（M3 互换结论仍基于 12-20 数据）。
- **独立厂商裁判仍未测**：Alibaba Token Plan 的 `qwen4-max` / `qwen3.7-max` 月度额度耗尽（HTTP 429，2026-12-26 16:00 UTC 重置），沿用 12-20 记录，未新增探测。
- **只比较入口文本**：不验证宿主真实路由、不验证 19 个模块正文；路由评测另见 [hero-query-eval-2026-12-19.md](hero-query-eval-2026-12-19.md)。
- **M4 的正向与互换不是同一批次**：正向 default n=3 在本轮，互换 default n=5 也在本轮，但正向 n=5 参照来自 12-20 方差轮；不同批次之间未做同日配对。
- 本轮未改 `SKILL.md`、rubric 模板、阈值与仓库其余文件。

## 七、复现

```powershell
# 1) 把本机已登录的 MCode 运行期凭据复制到 gitignored 副本（本文档不固定写入源路径）
# 2) 运行脚本：读取副本后立即删除，每次调用后落盘结果 JSON（不含令牌）
python .work\skill-forge-run\p15_rubric_swap_temperature.py
# 3) 查看结果（汇总 / 派生 / 异常对照）
#    .work/skill-forge-run/p15-rubric-swap-temperature-result.json
```

- 结果 JSON 顶层字段：`base_url` / `threshold` / `files` / `prompts` / `plan` / `temperature_probe` / `calls` / `summary` / `prior` / `derived` / `controls`；`prior` 为脚本从 `p11-rubric-variance-result.json`、`p12-rubric-judge-multisample-result.json`、`p14-rubric-threshold-samples-result.json` 回读的对照值。
- 脚本与结果均在 gitignored 的 `.work/skill-forge-run/`，不进仓库。

## 八、结论

1. **M4 顺序互换方向一致**：正向 mean 0.6233（>0.5）与互换 mean 0.266（<0.5）、互换 T=0.0 mean 0.28（<0.5）指向同一内容排序，未复现 M3 在 12-20 的双向低分矛盾；但 n 小、余量窄，仍不能把 M4 分数当评审级稳定通过。
2. **温度扫描无单调响应，`temperature=0.0` 不确定**：M4 跨温度均值极差 0.0634、M3 为 0.1233；同模型同 prompt 在 0.0 下仍离散（M4 0.58–0.74、M3 0.45–0.74），端点接受该字段但未证明严格生效。
3. **M3 跨日漂移**：同一 `primary_A` prompt，12-20 M3 n=5 得 0.424（0/5）、12-21 M3 default n=3 得 0.6333（3/3）；原因未查明，两日数据不混作同条件比较。
4. **口径不变**：当前入口在 LLM rubric 一项上仍不能算稳定通过；rubric 分数对裁判型号、日期 / 会话、温度参数与文本顺序都敏感，任何单次或单模型分数都不应作为发布背书。目录索引见 [README.md](README.md)。
