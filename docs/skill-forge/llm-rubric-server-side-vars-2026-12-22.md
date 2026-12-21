# MiniMax-M3 rubric 跨日漂移：服务端侧变量记录（2026-12-22 00:04 +08）

> 本轮响应的是 HANDOFF §三十「剩余可选方向 ⑥」：为 MiniMax-M3 rubric 跨日漂移建立**服务端侧变量记录**。
> 结论先行：**14 次调用里所有可记录的服务端侧字段在高低分之间没有差异，漂移根因仍未查明**；
> 当前瘦身后入口（16524 B）在 MiniMax-M3 的首次采样仍不稳定（8 次 `primary_A` 得 0.42–0.93、4/8 ≥0.6）。

## 一、背景与目标

- 此前多轮（[multisample](llm-rubric-multisample-2026-12-20.md)、[threshold-samples](llm-rubric-threshold-samples-2026-12-20.md)、
  [swap-temperature](llm-rubric-swap-temperature-2026-12-21.md)、[m3-swap-drift](llm-rubric-m3-swap-drift-2026-12-21.md)）记录到
  MiniMax-M3 作为 rubric 裁判时分数跨日漂移、同 prompt 多次离散，但此前只记录了少量响应元数据
  （`response_model` / `stop_reason` / `block_types` / `usage` / `response_keys`），**没有**记录响应 `id`、`base_resp` 与 HTTP 响应头。
- 本轮目标：在同一条已知可用通道上，把**服务端侧可观测变量**（HTTP 状态、响应 `id` 形态与单调性、`base_resp`、`type` / `role` /
  `model` / `stop_reason`、`usage`、响应头 allow-list、`response_keys` 全集）逐次落盘，检验它们能否区分高分与低分调用，
  同时为**入口瘦身后的当前 `SKILL.md`（16524 B）**补一次 M3 / M4 rubric 采样。
- 不改 `skills/skill-ecommercial/SKILL.md`、不改 rubric 模板、不改 0.6 阈值、不改 `rubric_prompt` / `parse_score`。

## 二、通道、凭据与安全

- 通道：`https://agent.minimaxi.com/mavis/api/v1/llm` + `/v1/messages`（POST，Python 标准库 `urllib`）；请求头
  `content-type: application/json`、`x-api-key` 与 `authorization: Bearer`、`anthropic-version: 2023-06-01`；
  请求体 `{"model": ..., "max_tokens": 2048, "messages": [{"role":"user","content": prompt}]}`（**未带 `temperature` 字段**，即 default）。
- 凭据：运行期把本机 MiniMax 授权文件复制到 gitignored 的 `.work/skill-forge-run/.auth-copy.json`，
  脚本读取 `records` 中 `generation` 最大的记录的 `accessToken`，读完立即 `unlink` 临时副本；
  结果 JSON 与本文档不写令牌值，也不写 auth 源目录的绝对路径。
  本次实际取到的凭据元数据（仅元数据，非凭据值）：`generation=764`、`token_type=Bearer`、`record_count=3`。
- 运行后复核：`.auth-copy.json` 不存在（`AUTH_COPY_EXISTS=False`）。
- 打分逻辑复用 skill-forge 的 `rubric_prompt` / `parse_score` 与 `RubricError`（脚本用 `sys.path.insert` 找到本机 skill-forge 的 `scripts` 包）。

## 三、被测文件与 prompt 指纹（盘上回读结果 JSON 的 `files` 字段）

| 角色 | 路径 | 字节 | SHA256 |
|---|---|---|---|
| candidate_A（当前入口，§三十 瘦身后） | `skills/skill-ecommercial/SKILL.md` | 16524 | `c976a6f2d15c5248e8b7e565ad528ebc790e9321301d965db10b87bcdbf003ed` |
| baseline | `.work/skill-forge-run/baseline-ecommercial/SKILL.md` | 10960 | `7d199af092080f6cdf03f293185a78b13f03ad627fbc179335b3aea0e5d39373` |
| sample_B | `.work/_old_skills_snapshot/skills/skill-ecommercial/SKILL.md` | 15521 | `554261442046d6de662931b57350e68aedbbb4e71c191dc9523cc9f559b31b2a` |
| broken（本轮未调用，仅记录） | `.work/skill-forge-run/broken-single-entry/SKILL.md` | 76089 | `d60fd2d165b7b5bae4234d782651142f8d809a36fe3e3bcc08c0122b0b757d1f` |

prompt 指纹：

| prompt key | 字符数 | SHA256 |
|---|---|---|
| `primary_A`（candidate 在前、baseline 在后） | 16238 | `ab8f6b33f6390724006590d831cb14ebd0760d1c422fb98817c0e9fbcc1202cc` |
| `swap_baseline_as_candidate`（baseline 在前、candidate 在后） | 16238 | `bdc281403e902e59b5a68863876cb0953026c0815a3cbcb30a1789356c988b5a` |

**可比性提醒（重要）**：p12–p16 的 candidate 是瘦身前的 17970 B 入口（`ce0974e6…baba1`，prompt 16950 字符），
本轮 p17 是**瘦身后当前入口 16524 B**（prompt 16238 字符）。因此 **p17 与 p16 的分数不能当同候选、同 prompt 的漂移证据**；
p17 提供的是「当前入口在 M3 下的新样本」与「服务端字段全表」。脚本 docstring 里写的「与 P11–P16 同组文件」并不准确，以本节为准。

## 四、实验设计

- 时间：`started_at_utc = 2026-12-21T16:04:14.960674+00:00`（本机 `2026-12-22T00:04:14.960692+08:00`），
  `finished_at_utc = 2026-12-21T16:04:45.859506+00:00`，全程约 31 秒。
- 块 `m3_default_mixed`：MiniMax-M3 `T=default`，12 步按 `[primary_A, primary_A, swap, primary_A] × 3`
  交错排布（`primary_A` n=8、`swap` n=4），同一会话窗口内混跑两种顺序。
- 块 `m4_anchor_default`：MiniMax-M4 `T=default`，`primary_A` n=2，作为锚点。
- 共 12 + 2 = 14 次打分调用 + 2 个异常对照（`parse_garbage`、`bad_token`）。
- 判定阈值沿用 `0.6`。
- 每次调用记录：`http_status`、`response_id`、`base_resp`、`response_type`、`response_role`、`response_model`、`stop_reason`、
  `block_types`、`usage`、`response_keys`、响应头 allow-list（`connection` / `content-length` / `content-type` / `date` /
  `trace-id` / `vary` / `x-request-id` / `x-session-id` / `x-trace-id`）、以及全部响应头键名 `header_keys_all`（`set-cookie` 值有意不记）。

## 五、逐次结果

| # | block | model | kind | score | 耗时 s | http | response_id | x-session-id（前 8） | content-length | usage(in/out/cache_read) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | m3_default_mixed | MiniMax-M3 | primary | 0.46 | 1.5 | 200 | `077880fafce451f3f38b7c209bf61e01` | `16a6cb59` | 315 | 7720/4/128 |
| 2 | m3_default_mixed | MiniMax-M3 | primary | 0.93 | 1.5 | 200 | `077880fb9e3939bafc10ac8a3fcccc29` | `16a6cb59` | 313 | 1/4/7847 |
| 3 | m3_default_mixed | MiniMax-M3 | swap | 0.32 | 1.4 | 200 | `077880fdd3c829873c057f091e60156f` | `b0052f31` | 315 | 7734/4/128 |
| 4 | m3_default_mixed | MiniMax-M3 | primary | 0.48 | 1.1 | 200 | `077880fed314aed334eac582ade53b9d` | `16a6cb59` | 313 | 1/4/7847 |
| 5 | m3_default_mixed | MiniMax-M3 | primary | 0.58 | 1.0 | 200 | `077880ff76ac118e7731ef81c0927a0d` | `16a6cb59` | 313 | 1/4/7847 |
| 6 | m3_default_mixed | MiniMax-M3 | swap | 0.28 | 1.4 | 200 | `0778810072c107e61d3b1ecf65f25cb1` | `b0052f31` | 314 | 54/4/7808 |
| 7 | m3_default_mixed | MiniMax-M3 | primary | 0.88 | 1.2 | 200 | `07788102f0da11eac426ad358af0b447` | `16a6cb59` | 313 | 1/4/7847 |
| 8 | m3_default_mixed | MiniMax-M3 | primary | 0.42 | 1.1 | 200 | `07788103cc1d3664901f851a5c939fe6` | `16a6cb59` | 313 | 1/4/7847 |
| 9 | m3_default_mixed | MiniMax-M3 | swap | 0.35 | 1.1 | 200 | `07788104a3f4e850f87cdb18c814ac2b` | `b0052f31` | 314 | 54/4/7808 |
| 10 | m3_default_mixed | MiniMax-M3 | primary | 0.78 | 0.9 | 200 | `077881053509c7b10dc0bc64da2b7429` | `16a6cb59` | 313 | 1/4/7847 |
| 11 | m3_default_mixed | MiniMax-M3 | primary | 0.78 | 1.2 | 200 | `077881068fa241e140cafc3bfd536ee0` | `16a6cb59` | 313 | 1/4/7847 |
| 12 | m3_default_mixed | MiniMax-M3 | swap | 0.42 | 1.7 | 200 | `07788107d4730010fc4c02fcabda5740` | `b0052f31` | 314 | 54/4/7808 |
| 13 | m4_anchor_default | MiniMax-M4 | primary | 0.68 | 6.1 | 200 | `077881098b1741af5b2f65ed159b9c67` | `ec2e7fdf` | 2520 | 7870/409/0 |
| 14 | m4_anchor_default | MiniMax-M4 | primary | 0.74 | 9.3 | 200 | `0778810f315b697710cbc659e82bd874` | `ec2e7fdf` | 3671 | 190/650/7680 |

两组 M3 prompt 的逐次分数（按调用顺序）：

- `primary_A`（n=8，按调用顺序）：`0.46, 0.93, 0.48, 0.58, 0.88, 0.42, 0.78, 0.78`
- `swap_baseline_as_candidate`（n=4，按调用顺序）：`0.32, 0.28, 0.35, 0.42`
- `MiniMax-M4` `primary_A`（n=2，按调用顺序）：`0.68, 0.74`

（以结果 JSON `calls` 序列为准；上表由脚本从结果 JSON 直接生成。）

## 六、汇总与对照

| 块 \| 模型 \| kind \| T | n | mean | median | min | max | stdev | ≥0.6 | pass_rate |
|---|---|---|---|---|---|---|---|---|---|---|
| m3_default_mixed | MiniMax-M3 | primary_A | T=default | 8 | 0.6638 | 0.68 | 0.42 | 0.93 | 0.2023 | 4/8 | 0.5 |
| m3_default_mixed | MiniMax-M3 | swap_baseline_as_candidate | T=default | 4 | 0.3425 | 0.335 | 0.28 | 0.42 | 0.0591 | 0/4 | 0.0 |
| m4_anchor_default | MiniMax-M4 | primary_A | T=default | 2 | 0.71 | 0.71 | 0.68 | 0.74 | 0.0424 | 2/2 | 1.0 |

- M3 `primary_A`：mean **0.6638**、median **0.68**、min 0.42、max 0.93、stdev **0.2023**、**4/8 ≥0.6**（pass_rate 0.5）。
- M3 `swap_baseline_as_candidate`：mean **0.3425**、median 0.335、min 0.28、max 0.42、stdev 0.0591、**0/4 ≥0.6**。
- Δ（swap − primary）= **−0.3213**（同一块内交错调用的互逆顺序对照，全程约 15 秒）。
- M4 锚点 `primary_A`：mean **0.71**（0.68 / 0.74）、2/2 ≥0.6。
- 耗时：M3 每次 0.9–1.7 s；M4 6.1 s / 9.3 s。
- 与前序对照（仅作背景，**不同候选文本**，不可作同 prompt 漂移证据）：
  p16 同日（2026-12-21 13:35 UTC）瘦身前入口 M3 `primary_A` 同日合并 n=9 mean 0.5622（5/9）、`swap` n=5 mean 0.504（1/5），Δ −0.0582；
  M4 锚点 n=3 mean 0.6467（2/3）。p17 的 M4 锚点 0.71（2/2）仍落在前序 M4 区间（0.62–0.66 / 0.6467）一侧，与「漂移只在 M3」一致。

## 七、服务端可观测字段全表

以下全部来自结果 JSON `calls[*].meta`，14/14 次调用都有值：

| 字段 | MiniMax-M3（12 次） | MiniMax-M4（2 次） |
|---|---|---|
| `http_status` | 全 **200** | 全 **200** |
| `base_resp` | 全 `{"status_code": 0, "status_msg": ""}`（distinct 1 种） | 全 `{"status_code": 0, "status_msg": ""}` |
| `type` / `role` | 全 `message` / `assistant` | 全 `message` / `assistant` |
| `model`（响应回显） | 全 `MiniMax-M3` | 全 `MiniMax-M4` |
| `stop_reason` | 全 `end_turn` | 全 `end_turn` |
| `content[*].type` | 全 `["text"]` | 全 `["thinking", "text"]` |
| `response_keys` | `base_resp, content, id, model, role, stop_reason, type, usage` | 同左 |
| `usage` 键集 | `input_tokens, output_tokens, cache_read_input_tokens, service_tier`（`service_tier=standard`） | `input_tokens, output_tokens, cache_read_input_tokens, output_tokens_details`（无 `service_tier`） |
| `usage` 数值 | primary 首调 `in=7720, cr=128`、其后 `in=1, cr=7847`；swap 首调 `in=7734, cr=128`、其后 `in=54, cr=7808`；`output=4` 恒定 | 第 1 次 `in=7870, cr=0, output=409`（thinking 403）；第 2 次 `in=190, cr=7680, output=650`（thinking 644） |
| `response_id` | 12 个互不相同；**32 位小写十六进制字符、无连字符**；随墙钟单调递增（`077880fa…` → `07788107…`） | 2 个互不相同，`07788109…` / `0778810f…`，延续同一递增序列 |
| 响应头 `trace-id` | **等于** `response_id`（12/12） | 等于 `response_id`（2/2） |
| 响应头 `x-trace-id` | 32 位 hex 形，前缀单调递增（`6b294dfa…` → `6b294e07…`） | `6b294e09…` / `6b294e0f…` |
| 响应头 `x-request-id` | 每次不同，随机 32 位 hex（与 `response_id` 无关） | 每次不同 |
| 响应头 `x-session-id` | **同一 model+prompt 组内恒定**：`primary_A` 全 `16a6cb59b4fc05aa98b5f1c92bb8318c`、`swap` 全 `b0052f3152e379a4a25ade48ee53d195`；跨组不同 | 两次相同 `ec2e7fdf8d723dfb94edef669569cea1`，跨组不同 |
| 响应头 `content-length` | 各栏首调 315，其后 primary 全 313、swap 全 314 | 2520 / 3671 |
| 响应头 `date` | 秒级递增（`Mon, 21 Dec 2026 16:04:11 GMT` …） | 同左 |
| 响应头 `connection` / `vary` | 全 `close` / 全 `Origin` | 同左 |
| `header_keys_all` | 15 个键名：allow-list 9 个 + `alb_receive_time`、`alb_request_id`、`server-timing`、`x-mavis-accept-request-encoding`、`x-mm-request-id`、`set-cookie` | 同左 |

逐项检验结论（能区分高分与低分调用吗？）：

1. **`http_status` / `base_resp` / `stop_reason` / `type` / `role` / `model`**：14/14 完全一致，无区分力。
2. **`block_types` 与 `usage`**：只随模型与组（主/互换）变化，不随单次分数变化；M3 全部 12 次 `output_tokens=4`、纯文本块，
   高低分（0.93 与 0.28）在 `usage` 上是同型的；M3 primary 首调之后 7 次同为 `in=1, cr=7847` 仍得 0.93/0.48/0.58/0.88/0.42/0.78/0.78。
3. **`response_id` / `trace-id` / `x-trace-id`**：单调只是调用顺序，分数高低交替出现（0.46 / 0.78 / 0.88 / 0.42 / …），
   与 id 无可见关联。`x-trace-id` 前缀按十六进制换算约为 2026-12-21T16:04:10 UTC，与响应头 `date` 的秒一致（格式来源未验证）。
4. **`x-session-id`**：只在「同 model + 同 prompt」组内恒定，组间不同；但组内分数仍大幅离散 ⇒ 它的分组粒度与分数无关，
   也未验证它由客户端、网关还是上游生成。
5. **`x-request-id`**：每次不同，分布无异常模式。
6. 附带观察：本机 `started_at_utc` 与响应头 `date` / `x-trace-id` 前缀之间存在**约 3–4 秒差**（机器时间偏快，例：调用开始 `16:04:14.968Z` ↔ 响应头 `16:04:11 GMT`），
   未校准；两者仍同属 2026-12-21 UTC，不影响 UTC 日归属。

## 八、结论

1. **服务端侧可观测字段无法解释漂移**：本轮 14 次调用里，所有记录到的状态码、`base_resp`、响应结构键集、`model`、`stop_reason`、
   `block_types`、`usage`、`response_id` 形态与单调性、响应头（`trace-id` / `x-trace-id` / `x-request-id` / `x-session-id` / `date` /
   `content-length` 等）在高低分调用之间**没有可检出差异**；唯一组间恒定的 `x-session-id` 也不与分数相关。
   ⇒ 若根因在服务端（路由、快照、采样器等），它没有暴露在这些字段里；**根因仍未查明**。
2. **离散不是跨日历日才出现**：同一 31 秒窗口内，同一模型同一对文本的互逆顺序得 0.6638（4/8 ≥0.6）与 0.3425（0/4），
   Δ = −0.3213；且 `primary_A` 组内 8 次就覆盖 0.42–0.93（stdev 0.2023）⇒ 同窗口方差/顺序效应本身就很大。
3. **当前入口（瘦身后 16524 B）在 M3 下仍不稳定**：8 次 `primary_A` 中 4 次低于 0.6（mean 0.6638 仅因做了 8 次才 ≥0.6）。
   不改变既有裁决：**当前入口不能算 rubric 稳定通过**。
4. M4 锚点 0.71（2/2）与此前几轮 M4 一致，本轮仍未看到 M4 侧漂移。

## 九、局限

- 样本小：M3 12 次、M4 2 次，单个 31 秒窗口、单个 UTC 日；未跨日重复本轮设计。
- 与 p12–p16 **不可作同候选比较**：候选文本已从 17970 B 变为 16524 B（prompt 16238 vs 16950 字符）。
- 响应头 allow-list 外的 5 个键（`alb_receive_time`、`alb_request_id`、`server-timing`、`x-mavis-accept-request-encoding`、`x-mm-request-id`）
  **只记了键名没记值**（`set-cookie` 有意不记值）；若后续要追「网关侧路由」，这几个值值得补记（尤其是 `x-mm-request-id`、`alb_request_id`、`server-timing`）。
- 请求未带 `temperature`（用 default）；未做 `T=0.0` 复跑；响应里只有别名 `model`，没有上游快照/版本号字段。
- 脚本的 `id_shape.hexish` 用正则 `^[0-9a-f]{8,}-[0-9a-f-]{8,}$` 要求连字符，而本次 `response_id` 无连字符（32 位 hex），
  所以该布尔值恒为 `false`；这是**判定口径局限**，不代表 id 不是十六进制字符。
- `x-session-id` 的生成方（客户端 / 网关 / 上游）未验证；本机时钟与服务端 `date` 头的约 4 秒差未校准。
- 独立厂商裁判（Alibaba qwen4-max / qwen3.7-max）仍因 HTTP 429 月度额度耗尽不可用（12-26 16:00 UTC 重置）。

## 十、异常对照

- `parse_garbage`（无数字文本）→ `RubricError: no score found in judge answer: 'no number here at all'`
- `bad_token`（错误令牌）→ `RubricError: judge HTTP 401: {"code":401,"message":"auth failed"}`

两个异常对照仍抛 `RubricError`，说明打分解析与通道校验有牙。

## 十一、复现

1. 脚本：`.work/skill-forge-run/p17_server_side_vars.py`（gitignored，16886 B，LF）；结果：`.work/skill-forge-run/p17-server-side-vars-result.json`（gitignored，无凭据）。
2. 运行（PowerShell，全绝对路径）：

   ```powershell
   $env:PYTHONIOENCODING='utf-8'
   Copy-Item -LiteralPath '<本机 MiniMax auth.json>' -Destination 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\.auth-copy.json' -Force
   & python 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\p17_server_side_vars.py'
   "EXIT=$LASTEXITCODE"
   "AUTH_COPY_EXISTS=" + (Test-Path 'F:\soft\00selfmade\skill-ecommercial\.work\skill-forge-run\.auth-copy.json')
   ```

3. 依赖：本机 skill-forge 的 `scripts.judge_triple.rubric_prompt` 与 `scripts._lib.llm_channel`（`parse_score` / `RubricError`）；
   被测文件须与第三节 SHA256 一致，否则结果不可比。
4. 运行后确认 `.auth-copy.json` 不存在（脚本内 `unlink`），且结果 JSON 中不含令牌字符串。
