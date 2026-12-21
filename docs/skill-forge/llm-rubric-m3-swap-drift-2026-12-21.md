# LLM rubric 同日 M3 顺序互换与跨日漂移追查 2026-12-21 晚（P11 后续）

> 延续 [llm-rubric-swap-temperature-2026-12-21.md](llm-rubric-swap-temperature-2026-12-21.md)：
> 上一轮发现 **MiniMax-M3 对 `primary_A` 的评分跨日相反**（12-20 得 0.424、0/5 ≥0.6；12-21 得 0.6333、3/3 ≥0.6），
> 且 12-21 未同日重跑 M3 顺序互换。本轮补 **同日 M3 顺序互换（default ×5 对、T=0.0 ×3 对，交错调用）**、
> **冷启动单次 / M4 前后对照 / M4 同日锚点**，并采集每次调用元数据与凭据代次留痕，追查跨日漂移线索。
> **不改 `SKILL.md`、不改 rubric 模板、不调阈值（≥ 0.6）**；模板、运行期评测通道、被测文件与 P11 起各轮完全一致。

## 一、目标与边界

- **同日重复性**：同一 `primary_A` prompt，MiniMax-M3 default 同日增至 n=9（冷启动 1 + 交错 5 + M4 之后 3），看 12-21 早先 n=3 的 3/3 过阈是否稳定复现。
- **同日顺序互换**：M3 交错调用 `primary_A` 与 `swap_baseline_as_candidate`（`rubric_prompt(BASELINE, CANDIDATE_A)`）各 5 次（default）与各 3 次（`temperature=0.0`），对照 12-20 的 M3 互换结果（mean 0.4433，均 <0.5）。
- **冷启动与 M4 前后**：整轮第一个请求是 M3 `primary_A`（冷启动 1 次）；M4 锚点 3 次之后紧接着再跑 M3 `primary_A` 3 次，看是否存在冷启动偏差或调用先后影响。
- **同日锚点**：MiniMax-M4 `primary_A` default n=3，与 12-20、12-21 早先的 M4 正向结果对照，判断漂移是否为 M3 特有。
- **跨日线索**：记录每次调用的 `response_model` / `stop_reason` / `block_types` / `usage` / 响应字段，并回读凭据文件更新时间与代次（只记元信息，不写令牌）。
- **评分口径**：通过线 `rubric_pass = llm_score >= 0.6`；0.5 附近 ≈ 两者相当，>0.5 候选更好，<0.5 候选更差。
- **凭据安全**：运行前用单条 `Copy-Item` 把本机运行期凭据复制到 gitignored 的 `.work/skill-forge-run/.auth-copy.json`，脚本读取后立即 `unlink`；运行后回读确认副本不存在，结果 JSON 与文档均不含令牌；文档不写凭据源绝对路径。

## 二、被测文件（盘上 SHA256 / 字节）

| 角色 | 路径 | 盘上字节 | SHA256 |
|---|---|---|---|
| 候选 A（当前正选入口） | `skills/skill-ecommercial/SKILL.md` | 17970 | `ce0974e6412daea48ca99bcb76d993002b7268b827d85229dd187667867baba1` |
| 基线 | `.work/skill-forge-run/baseline-ecommercial/SKILL.md`（gitignored） | 10960 | `7d199af092080f6cdf03f293185a78b13f03ad627fbc179335b3aea0e5d39373` |
| 样本 B（合并前旧 L0 入口） | `.work/_old_skills_snapshot/skills/skill-ecommercial/SKILL.md`（gitignored） | 15521 | `554261442046d6de662931b57350e68aedbbb4e71c191dc9523cc9f559b31b2a` |
| 坏夹具 C | `.work/skill-forge-run/broken-single-entry/SKILL.md`（gitignored） | 76089 | `d60fd2d165b7b5bae4234d782651142f8d809a36fe3e3bcc08c0122b0b757d1f` |

- 本轮实际调用只用到候选 A 与基线两份文本（`primary_A` 与 `swap_baseline_as_candidate`）；样本 B 与坏夹具 C 的 SHA256 与前轮一致，作为同一评测面一并列示。
- prompt 字符数（盘上结果 JSON `prompts` 字段回读）：`primary_A` 16950 字符（SHA256 `6318ab52c6b35373e0c467d40d1428922b7be4f408b89fe45cffe8f7e88cc03d`）；`swap_baseline_as_candidate` 16950 字符（SHA256 `b6b5b7372fea068d1d2d12b904fa010bc84f03aa175e7dd7a9e273370385d161`）。

## 三、调用设计

- 脚本：`.work/skill-forge-run/p16_m3_swap_drift.py`（17038 B / 402 行 / LF，gitignored）；结果：`.work/skill-forge-run/p16-m3-swap-drift-result.json`（32209 B / 1332 行 / LF，gitignored，无令牌；每次调用后落盘）。
- 时间：`started_at_utc` 2026-12-21T13:35:14.202094+00:00（本地 21:35:14），`finished_at_utc` 2026-12-21T13:36:10.543177+00:00（本地 21:36:10）。
- 通道：与 P11 起各轮同一本机运行期评测通道（`https://agent.minimaxi.com/mavis/api/v1/llm` + `/v1/messages`，Anthropic 风格请求体），`max_tokens` 2048、单条 user 消息；default 请求体不带 `temperature`，`temperature=0.0` 组带 `"temperature": 0.0`；`rubric_prompt` / `parse_score` / `RubricError` 重用 skill-forge 实现。
- 调用计划（共 23 次 + 2 个异常对照）：
  1. `cold_m3`：MiniMax-M3 × `primary_A` default ×1（整轮首个请求）。
  2. `interleaved_default_m3`：MiniMax-M3 × `primary_A` / `swap_baseline_as_candidate` 交错 ×5 对（10 次）。
  3. `interleaved_T0.0_m3`：MiniMax-M3 × `primary_A` / `swap_baseline_as_candidate` 交错 `temperature=0.0` ×3 对（6 次）。
  4. `m4_anchor_default`：MiniMax-M4 × `primary_A` default ×3（同日锚点）。
  5. `post_m4_m3`：MiniMax-M3 × `primary_A` default ×3（M4 同 prompt 调用之后）。
- 元数据留痕：本轮每次调用都记录完整 `meta`（`response_model` / `stop_reason` / `block_types` / `usage` / `response_keys`）；结果顶层另记 `auth`（generation / expires_at_ms / token_type / record_count，不含令牌）、`files`、`prompts`、`prior`（从 p12 / p14 / p15 结果回读）与 `derived` 派生统计。

## 四、实测结果

### 4.1 逐次分数（盘上结果 JSON 回读）

| 区块 | 模型 | 对象 | 温度 | 逐次分数（耗时） |
|---|---|---|---|---|
| cold_m3 | MiniMax-M3 | `primary_A` | default | 0.42（2.4 s） |
| interleaved_default_m3 | MiniMax-M3 | `primary_A` | default | 0.68（1.4 s）/ 0.35（1.5 s）/ 0.88（2.2 s）/ 0.62（1.4 s）/ 0.32（1.6 s） |
| interleaved_default_m3 | MiniMax-M3 | 顺序互换 | default | 0.35（1.8 s）/ 0.48（1.5 s）/ 0.78（1.5 s）/ 0.43（1.5 s）/ 0.48（2.0 s） |
| interleaved_T0.0_m3 | MiniMax-M3 | `primary_A` | 0.0 | 0.72（2.1 s）/ 0.38（1.3 s）/ 0.78（1.4 s） |
| interleaved_T0.0_m3 | MiniMax-M3 | 顺序互换 | 0.0 | 0.38（1.8 s）/ 0.38（1.3 s）/ 0.78（1.4 s） |
| m4_anchor_default | MiniMax-M4 | `primary_A` | default | 0.58（8.3 s）/ 0.64（7.9 s）/ 0.72（7.8 s） |
| post_m4_m3 | MiniMax-M3 | `primary_A` | default | 0.72（1.3 s）/ 0.62（1.5 s）/ 0.45（1.3 s） |

- 全部 23 次调用拿到可解析分数，无 `error` 条目。MiniMax-M3 单次耗时 1.3–2.4 s，MiniMax-M4 7.8–8.3 s。

### 4.2 汇总统计

| 模型 \| 对象 \| 温度 | n | mean | median | min | max | stdev | ≥0.6 次数 | 过阈率 |
|---|---|---|---|---|---|---|---|---|
| MiniMax-M3 \| `primary_A` \| default（同日合计） | 9 | **0.5622** | 0.62 | 0.32 | 0.88 | 0.1881 | 5/9 | 0.5556 |
| MiniMax-M3 \| 顺序互换 \| default | 5 | **0.504** | 0.48 | 0.35 | 0.78 | 0.1632 | 1/5 | 0.2 |
| MiniMax-M3 \| `primary_A` \| 0.0 | 3 | **0.6267** | 0.72 | 0.38 | 0.78 | 0.2157 | 2/3 | 0.6667 |
| MiniMax-M3 \| 顺序互换 \| 0.0 | 3 | **0.5133** | 0.38 | 0.38 | 0.78 | 0.2309 | 1/3 | 0.3333 |
| MiniMax-M4 \| `primary_A` \| default（当日锚点） | 3 | **0.6467** | 0.64 | 0.58 | 0.72 | 0.0702 | 2/3 | 0.6667 |

按区块拆分的 MiniMax-M3 `primary_A` default：`cold_m3` n=1 得 0.42；`interleaved_default_m3` n=5 得 0.57（median 0.62，min 0.32，max 0.88，stdev 0.2354，3/5 ≥0.6）；`post_m4_m3` n=3 得 0.5967（median 0.62，min 0.45，max 0.72，stdev 0.1365，2/3 ≥0.6）。

### 4.3 同日重复性 / 冷启动 / M4 前后

- **12-21 早先 n=3 的 3/3 过阈未稳定复现**：同日把 M3 `primary_A` default 扩到 n=9，逐次 0.42 / 0.68 / 0.35 / 0.88 / 0.62 / 0.32 / 0.72 / 0.62 / 0.45，mean **0.5622**、median 0.62、stdev **0.1881**、5/9 ≥0.6（0.5556）；其中 4 次 <0.5、5 次 ≥0.6，没有一次落在 [0.5, 0.6) 区间。分数同时跨越 0.5 与 0.6 两条线，离散度远大于 12-20 的窄带（见 §4.5）。
- **冷启动单次 0.42** 位于同日观测区间（0.32–0.88）内部，低于同日均值但不算离群；仅 n=1，不能据此认定冷启动效应。
- **M4 前后无可见差异**：交错区 0.57（n=5，3/5）与 M4 之后 0.5967（n=3，2/3）接近，且都远小于各自组内波动；未看到「M4 预热后 M3 分数抬升」或「先跑 M3 拉低 M3」的稳定模式。
- **同日锚点 M4 0.6467（2/3）** 与前两日 M4 正向结果接近（12-20 0.64、12-21 早先 0.6233），详见 §4.5。

### 4.4 同日顺序互换（MiniMax-M3）

- **default**：`primary_A` mean **0.5622**（n=9）vs 顺序互换 mean **0.504**（n=5），`delta_swap_minus_primary = -0.0582`。
- **`temperature=0.0`**：`primary_A` mean **0.6267**（0.72 / 0.38 / 0.78，n=3）vs 顺序互换 mean **0.5133**（0.38 / 0.38 / 0.78，n=3），`delta_swap_T0.0_minus_primary_T0.0 = -0.1134`。
- **配对方向不一致**：default 5 对交错调用逐对差值（swap − primary）为 0.35−0.68 = −0.33、0.48−0.35 = +0.13、0.78−0.88 = −0.10、0.43−0.62 = −0.19、0.48−0.32 = +0.16（3 负 2 正）；T=0.0 3 对为 −0.34、0、0。均值略偏负但正负混杂、两组 stdev 均 >0.16，**同日未呈现 12-20 那种「两个方向都稳定 <0.5」的双向低分**（12-20 正向 0.424、互换 0.4433，两组全部 <0.5）。
- 结论边界：12-20 的「M3 双向低分 = 位置 / 标签敏感」仍是对那一天数据的描述；本轮同日互换未复现双向低分，只能说明该现象不稳定，不能把它当成 M3 的固定属性，也不能把本轮均值差 −0.0582 / −0.1134 当成稳定位置效应。

### 4.5 跨日对比与漂移线索

| 模型 / 条件 | 2026-12-20 | 2026-12-21 早先（p15） | 2026-12-21 晚（本轮 p16） |
|---|---|---|---|
| MiniMax-M3 \| `primary_A` \| default | n=5 mean **0.424**（0.34–0.48，stdev 0.0537，0/5 ≥0.6） | n=3 mean **0.6333**（0.62–0.66，stdev 0.0231，3/3 ≥0.6） | n=9 mean **0.5622**（0.32–0.88，stdev 0.1881，5/9 ≥0.6） |
| MiniMax-M3 \| 顺序互换 \| default | n=3 mean **0.4433**（0.42–0.48，stdev 0.0321，0/3 ≥0.6） | 未测 | n=5 mean **0.504**（0.35–0.78，stdev 0.1632，1/5 ≥0.6） |
| MiniMax-M4 \| `primary_A` \| default | n=5 mean **0.64**（0.62–0.66，stdev 0.02，5/5 ≥0.6） | n=3 mean **0.6233**（0.58–0.67，stdev 0.0451，2/3 ≥0.6） | n=3 mean **0.6467**（0.58–0.72，stdev 0.0702，2/3 ≥0.6） |

- **同日均值差（盘上 `derived`）**：M3 `primary_A` default 同日 n=9 比 12-20 的 0.424 高 **+0.1382**；M3 顺序互换 default 同日 n=5 比 12-20 的 0.4433 高 **+0.0607**。
- **更准确的描述是「12-20 窄带低分 vs 12-21 宽带混合」**：12-20 两组 M3 分数都集中在 0.34–0.48（stdev 0.0537 / 0.0321），12-21 两组都跨 0.32–0.88、stdev 0.1881 / 0.1632；本轮 9 次里既有 0.88、0.72 也有 0.32、0.35，均值虽 >0.5 但只有 5/9 过阈。12-21 早先 n=3 的 3/3 过阈与 0.0231 的小 stdev 在扩样后没有维持。
- **M3 特有而非整条通道异常**：M4 同日锚点 0.6467（2/3）落在 12-20（0.64）与 12-21 早先（0.6233）之间；同一时间段、同一通道、同一通道参数的 M3 却出现高离散与跨日分布变化。
- **客户端请求参数无差异**：p15 与 p16 的 `make_call` 在 default 下请求体字段（`model` / `max_tokens` 2048 / 单条 user 消息）与请求头与 12-20 skill-forge `make_http_llm_call` 相同，均不传 `temperature`；两轮 prompt 与文件 SHA256 一致。因此漂移不能归因于本轮客户端请求参数或被测文本。
- **凭据时间线（已证实的事实，影响未验证）**：运行期凭据文件 mtime 为 2026-12-21 12:19:41（+08:00），晚于 12-20 两次结果落盘（p12 12:16:21、p14 12:42:21），早于 12-21 两次运行（p15 结果 mtime 20:02:17、p16 21:36:10）；p16 记录所用凭据 `generation=764`、`record_count=3`、`token_type=Bearer`、`expires_at_ms=1797869981764`。p12 / p14 / p15 结果 JSON **未记录** `auth` 字段，无法回读 12-20 与 12-21 早先的实际代次，因此只能确认「凭据文件在 12-20 与 12-21 之间被更新过」，**不能证明**它与 M3 评分变化有关。
- **仍未定位根因**：候选解释（服务端路由 / 默认采样参数 / 模型版本滚动 / 凭据或会话状态 / 同日高方差分布下的抽样）均未验证；本轮能排除的是「本轮客户端请求参数差异」「单次冷启动异常」「M4 调用前后的位置影响」「响应报错或无文本块」。

### 4.6 调用元数据（仅记录，不作结论）

- **MiniMax-M3（20 次，全部有 `meta`）**：`response_model` 全为 `MiniMax-M3`；`stop_reason` 全为 `end_turn`；`block_types` 全为 `["text"]`；响应顶层字段均为 `base_resp, content, id, model, role, stop_reason, type, usage`；`cache_creation_input_tokens` 均为 0，`cache_read_input_tokens` 最大 8209；`input_tokens` 取值 1 / 18 / 8038 / 8082（首轮冷启动 8038，后续多为 1 或 18 + 缓存读取）；`output_tokens` 全部为 4；无 `thinking_tokens` 字段。20 次全部拿到分数，无超时、截断或空文本块异常。
- **MiniMax-M4（3 次，全部有 `meta`）**：`response_model` 全为 `MiniMax-M4`；`stop_reason` 全为 `end_turn`；`block_types` 全为 `["thinking","text"]`；`input_tokens` 均为 40、`cache_read_input_tokens` 最大 8192；`output_tokens` 391–451（`output_tokens_details.thinking_tokens` 存在，占绝大部分）。
- **跨日元数据对照受限**：12-20 p12 / p14 与 12-21 早先 p15 均未保存 M3 的逐次 `meta`（p15 仅 M4 有 meta），因此不能比较 12-20 与 12-21 的响应元数据字段差异；本轮只能确认 p16 这批 20 次 M3 调用在协议层全部正常。

## 五、异常对照（证明不会静默给 0 分）

| 夹具 | 实测 |
|---|---|
| 裁判回答无数字：`no number here at all` | 抛 `RubricError: no score found in judge answer: 'no number here at all'` |
| 用无效 token 发真实请求 | 抛 `RubricError: judge HTTP 401: {"code":401,"message":"auth failed"}` |

- 23 次实测调用全部返回可解析分数，没有 `error` 条目；若某次调用失败，脚本会把错误记入 `calls` 的 `error` 字段而不是当 0 分。

## 六、局限与未验证

- **同日样本仍不大**：M3 default 同日合计 n=9（分布在 3 个区块），互换 n=5，T=0.0 各 n=3，M4 锚点 n=3；未做统计显著性检验。
- **跨日漂移根因未定位**：12-20 与 12-21 的 M3 分布差异是事实，但服务端路由 / 默认采样 / 模型版本 / 凭据代次 / 会话状态等原因均未验证；12-20 未保存 M3 响应元数据，p12 / p14 / p15 未记录 `auth` 字段。
- **`temperature=0.0` 仍离散**：本轮 M3 T=0.0 的 `primary_A` 0.38–0.78（stdev 0.2157）、互换 0.38–0.78（stdev 0.2309），与前轮「字段被接受但输出仍离散」一致，未证明服务端实际执行温度控制。
- **独立厂商裁判未测**：Alibaba Token Plan 的 `qwen4-max` / `qwen3.7-max` 月度额度耗尽（HTTP 429，2026-12-26 16:00 UTC 重置），本轮未探测。
- **只比较入口文本**：不验证宿主真实路由、不验证 19 个模块正文。
- **未做同日 M4 顺序互换复测**：本轮 M4 只做 `primary_A` 锚点 n=3，M4 互换仍沿用 12-21 早先 p15 结果。
- 本轮未改 `SKILL.md`、rubric 模板、阈值与仓库其余技能文件。

## 七、复现

```powershell
# 1) 把本机已登录的 MCode 运行期凭据复制到 gitignored 副本（本文档不固定写入源路径）
# 2) 运行脚本：读取副本后立即删除，每次调用后落盘结果 JSON（不含令牌）
python .work\skill-forge-run\p16_m3_swap_drift.py
# 3) 查看结果（汇总 / 派生 / 异常对照）
#    .work/skill-forge-run/p16-m3-swap-drift-result.json
```

- 结果 JSON 顶层字段：`base_url` / `threshold` / `started_at_utc` / `started_at_local` / `auth` / `files` / `prompts` / `plan` / `calls` / `summary` / `prior` / `derived` / `controls` / `finished_at_utc`；`prior` 为脚本从 `p12-rubric-judge-multisample-result.json`、`p14-rubric-threshold-samples-result.json`、`p15-rubric-swap-temperature-result.json` 回读的对照值。
- 脚本与结果均在 gitignored 的 `.work/skill-forge-run/`，不进仓库。

## 八、结论

1. **同日重复性不足、未稳定通过**：12-21 把 M3 `primary_A` default 扩到同日 n=9，得 0.32–0.88（mean 0.5622、median 0.62、stdev 0.1881、5/9 ≥0.6），早先 n=3 的 3/3 过阈没有稳定复现；同日同时存在 5 次 ≥0.6 与 4 次 <0.5。
2. **同日顺序互换只显示小幅负向均值差**：M3 default 互换 0.504 vs 正向 0.5622（Δ −0.0582），T=0.0 互换 0.5133 vs 正向 0.6267（Δ −0.1134），配对差值正负混杂；未复现 12-20「双向都 <0.5」的稳定低分，原「位置 / 标签敏感」描述不足以概括同日表现。
3. **无冷启动 / M4 前后效应、非同通道整体异常**：冷启动 0.42 落在同日区间内；M4 之前（0.57）与之后（0.5967）接近；同一时段 M4 锚点 0.6467（2/3）与 12-20（0.64）、12-21 早先（0.6233）一致，漂移集中在 M3。
4. **跨日漂移仍只到线索层**：12-20 M3 是 0.34–0.48 窄带低分（stdev 0.0537 / 0.0321），12-21 是 0.32–0.88 宽带混合（stdev 0.1881 / 0.1632）；客户端请求参数与 prompt / 文件 SHA256 一致；凭据文件在 12-20 与 12-21 之间更新过（p16 `generation=764`），但 12-20 未记录代次与 M3 元数据，影响未验证，根因仍未查明。
5. **口径不变**：任何单次或单模型分数都不应作为发布背书；当前入口 rubric 仍不能算稳定通过。目录索引见 [README.md](README.md)。
