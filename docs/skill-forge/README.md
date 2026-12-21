# skill-forge 审计留痕

> 本目录是 **skill-forge**（`F:\soft\00selfmade\skill-optimizer\skill-forge`，v0.2.0）在本仓库的运行留痕。
> 目的：让「这个技能被优化过、依据是什么、哪些结论没验」可被任何人复核，而不是一句「优化完了」。

## 目录里有什么

| 文件 | 内容 |
|---|---|
| [`audit-report.md`](audit-report.md) | **2026-10-26 审计报告**：三裁判结论（含未运行的那一格）、Cost（两套口径）、Change 摘要、**逐条归因**、改了什么/没改什么、未验证清单、复现步骤 |
| [`audit-report-2026-12-18-entry-merge.md`](audit-report-2026-12-18-entry-merge.md) | **2026-12-18 单入口重构审计报告**：20 本独立技能合并为唯一入口 `skill-ecommercial`，含三裁判、Cost（index 4723→221）、坏数据 2/15、逐条归因与未验证清单 |
| [`spot-check.md`](spot-check.md) | 规则化 spot check 的**逐行判据**与结果，以及**坏数据对照**（证明检查器有牙） |
| [`change.diff`](change.diff) | `SKILL.md` 的完整 diff（+113 / −27 行） |
| [`benchmark.jsonl`](benchmark.jsonl) | Phase 2 bootstrap 生成的 15 行 benchmark（模板行，**不是**路由评测集） |
| [`hero-queries.jsonl`](hero-queries.jsonl) | **2026-12-19 路由 hero-query 评测集**：67 条单行 JSON（19 direct + 38 colloquial + 10 negative），字段 `id / query / expected / class / cue` |
| [`hero-query-eval-2026-12-19.md`](hero-query-eval-2026-12-19.md) | **2026-12-19 路由评测报告（确定性词面代理）**：正常集 67/67、direct 19/19、negative 10/10；坏夹具 A/B 均 exit 1；明确**不等于**宿主 LLM 路由实测 |
| [`llm-rubric-2026-12-19.md`](llm-rubric-2026-12-19.md) | **2026-12-19 P11 LLM rubric 补跑报告**：MiniMax-M4 异构裁判 0.63（≥0.6 阈）、同源参照 DeepSeek-Flash 0.78、反向对照 0.0；异常对照抛 `RubricError`；凭据运行期读取不入仓库 |
| [`llm-rubric-variance-2026-12-20.md`](llm-rubric-variance-2026-12-20.md) | **2026-12-20 rubric 多次方差复跑**：同一组文件与 prompt，MiniMax-M4 n=5 得 0.62–0.66（mean 0.64 / stdev 0.02 / 5/5 ≥0.6）、同源参照 DeepSeek-Flash n=3 得 0.6–0.75、反向对照 0.0；异常对照仍抛 `RubricError`；仍是单模型单样本窄幅稳定 |
| [`llm-rubric-multisample-2026-12-20.md`](llm-rubric-multisample-2026-12-20.md) | **2026-12-20 换裁判与多样本复跑**：新增裁判 MiniMax-M3 对当前入口 n=5 得 0.34–0.48（mean 0.424 / stdev 0.0537 / 0/5 ≥0.6），与 M4 的 0.62–0.66（5/5）相反；新增样本 B（合并前旧 L0 入口）在 M3 得 0.66（2/3）、M4 得 0.7733（3/3），两裁判都高于当前入口；反向对照均 0.0；**当前入口不能算 rubric 稳定通过** |
| [`llm-rubric-threshold-samples-2026-12-20.md`](llm-rubric-threshold-samples-2026-12-20.md) | **2026-12-20 更多候选文本 / 顺序互换 / 阈值敏感性 + 独立厂商裁判尝试**：Alibaba Token Plan `qwen4-max` / `qwen3.7-max` 探测均 HTTP 429 月度额度耗尽（12-26 16:00 UTC 重置），独立厂商裁判未跑成；历史候选 `hist_931a737`（15260 B）在 M3/M4 下均 3/3 过阈（mean 0.7933 / 0.8167，阈值 0.70 仍全过）；`hist_4e56bbb` 不稳定（M3 0.42–0.97）；M3 顺序互换得 0.4433（与正向 0.424 都 <0.5，暴露位置敏感）；M3.1-Flash 3 次中 2 次无文本块报错；阈值 0.40–0.70 敏感性表显示 M4/M3 对当前入口在 0.50–0.60 仍相反 |
| [`llm-rubric-swap-temperature-2026-12-21.md`](llm-rubric-swap-temperature-2026-12-21.md) | **2026-12-21 M4 顺序互换与温度 / 随机参数扫描**：MiniMax-M4 顺序互换 default n=5 得 0.22–0.32（mean 0.266、0/5 ≥0.6）、T=0.0 n=3 得 0.28（mean 0.28），与正向 mean 0.6233 方向一致（未复现 M3 的双向低分矛盾）；M4 / M3 对当前入口温度扫描（default / 0.0 / 0.5 / 1.0 各 n=3）均值极差 0.0634 / 0.1233，端点接受 `temperature` 字段但 T=0.0 输出仍离散、跨温度无单调响应；12-21 MiniMax-M3 default n=3 得 0.6333（3/3 ≥0.6），与 12-20 的 0.424（0/5）相反，跨日漂移原因未查明；异常对照仍抛 `RubricError` |
| [`llm-rubric-m3-swap-drift-2026-12-21.md`](llm-rubric-m3-swap-drift-2026-12-21.md) | **2026-12-21 晚 同日 M3 顺序互换与跨日漂移追查**：同日 M3 `primary_A` default 扩到 n=9 得 0.32–0.88（mean 0.5622、stdev 0.1881、5/9 ≥0.6），早先 n=3 的 3/3 过阈未稳定复现；同日顺序互换 default 0.504（1/5）vs 正向 0.5622（Δ −0.0582）、T=0.0 0.5133 vs 0.6267（Δ −0.1134），未复现 12-20 双向低分；冷启动 0.42 在区间内、M4 前后（0.57 / 0.5967）无差异、M4 锚点 0.6467（2/3）跨日一致；M3 20 次元数据全部 `end_turn` / 纯文本 / output 4 tok，凭据文件在 12-20 与 12-21 间更新过（p16 generation=764）但影响未验证；跨日漂移根因仍未查明 |
| [`audit-report-2026-12-21-post-entry-check.md`](audit-report-2026-12-21-post-entry-check.md) | **2026-12-21 晚 单入口重构后复查与入口瘦身**：skill-forge 六阶段实跑（phase 3 gbrain-skillopt exit=1 无候选；phase 4 det=True accept=True）；人工瘦身 3 轮入口 SKILL.md 17970→16524 B / 265→247 行 / load 5430→4977 tok（≤5000）；三裁判：det 通过、rubric 本轮未重跑、spot check 14/15（仅 index 221 vs 旧 20 本 214 未过）；门禁全绿（linkcheck 221/1609、route_eval 67/67、validate 0/0、selfcheck 0、fffd 0、安装验收 4 根） |
| [`llm-rubric-server-side-vars-2026-12-22.md`](llm-rubric-server-side-vars-2026-12-22.md) | **2026-12-22 00:04 (+08) M3 服务端侧变量记录（p17）**：当前瘦身后入口（16524 B）首次 M3 采样 `primary_A` n=8 得 0.42–0.93（mean 0.6638、stdev 0.2023、4/8 ≥0.6）、互换 n=4 得 0.3425（0/4，Δ −0.3213）、M4 锚点 0.71（2/2）；14 次调用的全部服务端可观测字段（HTTP 200 / `base_resp` 全 0 / `end_turn` / 纯文本 / `output_tokens=4` / `response_id` 32 位 hex 单调递增且 = 响应头 `trace-id` / `x-session-id` 仅在 model+prompt 组内恒定）在高低分之间**无差异**，漂移根因仍未查明；与 p16 候选不同（17970→16524 B）不可作同 prompt 对比 |

## 三条读这份留痕前要知道的事

1. **仓库规范优先于工具规范。** 本仓库的 frontmatter 只允许 `name` + `description`
   （`.work/HANDOFF.md` §二第 5 条已明写「优先于 skill-forge 的 `triggers/tools/version` 布局」）。
   skill-forge 的每一条建议都在 [audit-report.md](audit-report.md) 第四节做了**逐条归因**：采纳、折中、还是不改，各有理由。

2. **曾经没跑成的那一格已于 2026-12-19 补跑。** 2026-10-26 的 LLM rubric 因本机没有可用的裁判通道而 **skipped**（按 RULING-1，缺席 ≠ 失败），
   证据（401 原文）与当时为什么没有别的通道，仍在 [audit-report.md](audit-report.md) 第一节保留。
   2026-12-19 P11 已打通通道并补跑：异构裁判 **0.63**（单次贴线）、反向对照 **0.0**、异常对照抛错；
   完整测试面与局限见 [llm-rubric-2026-12-19.md](llm-rubric-2026-12-19.md)；后续 2026-12-20 重复 5 次方差见
   [llm-rubric-variance-2026-12-20.md](llm-rubric-variance-2026-12-20.md)（0.62–0.66、stdev 0.02、5/5 过阈，仍只算小样本窄幅稳定）；
   换裁判与多样本复跑见 [llm-rubric-multisample-2026-12-20.md](llm-rubric-multisample-2026-12-20.md)：
   MiniMax-M3 对当前入口 n=5 只得 0.34–0.48（0/5 过阈），与 M4 结论相反，**当前入口不能算 rubric 稳定通过**。
   同日后续 [llm-rubric-threshold-samples-2026-12-20.md](llm-rubric-threshold-samples-2026-12-20.md) 补了更多历史候选文本（`hist_931a737` 两裁判 3/3 过阈）、顺序互换（0.4433 暴露位置敏感）与阈值敏感性，独立厂商 qwen 通道因 Alibaba Token Plan 月度额度耗尽（HTTP 429）未跑成；**仍不要把「三裁判通过」说成评审级稳定通过**。
   2026-12-21 补 M4 顺序互换与温度扫描见 [llm-rubric-swap-temperature-2026-12-21.md](llm-rubric-swap-temperature-2026-12-21.md)：M4 互换 mean 0.266 与正向 0.6233 方向一致；`temperature` 字段被接受但 T=0.0 输出仍离散；同日 MiniMax-M3 对同一 prompt 得 0.6333（3/3 过阈），与 12-20 的 0.424（0/5）相反，跨日漂移原因未查明。
   2026-12-21 晚补同日 M3 顺序互换与跨日漂移追查见 [llm-rubric-m3-swap-drift-2026-12-21.md](llm-rubric-m3-swap-drift-2026-12-21.md)：同日 M3 正向 n=9 得 0.5622（5/9 ≥0.6、stdev 0.1881），未复现早先 n=3 的 3/3；互换 default 0.504、T=0.0 0.5133；M4 锚点 0.6467 与前两日一致，漂移仍只在 M3 侧且根因未查明。
   2026-12-22 00:04 (+08) 补服务端侧变量记录见 [llm-rubric-server-side-vars-2026-12-22.md](llm-rubric-server-side-vars-2026-12-22.md)：14 次调用的 HTTP 状态 / `base_resp` / 响应 `id` 与响应头 / `usage` 在高低分之间没有差异，漂移根因仍未查明；当前瘦身后入口（16524 B）在 M3 下 `primary_A` n=8 得 0.6638（4/8 ≥0.6、stdev 0.2023）、互换 n=4 得 0.3425（0/4），M4 锚点 0.71（2/2）——当前入口仍不能算 rubric 稳定通过。

3. **spot check 是本轮自写的。** 自己写的裁判更容易和正文同源犯错，所以它给了**逐行判据**和**坏数据对照**，
   结论请以逐行判据为准，不要只看那个 15/15 的数字。

## 这轮优化了什么（一句话版）

`skill-ecommercial`（L0 总纲入口）的 `description` 从「自我介绍式关键词堆砌」改成「路由触发器」，
index 档 **214 → 100 token**（这一档每个会话都付）；正文补上铁律、路由流程、常见误区与红线、
输出格式、验收清单、读文件条件六块，load 档 4723 token（预算 ~5000），仓库硬门禁口径 3180 token（上限 4000）。

**没有增删任何一个阈值数字**，没有动 `chapters/`、三件套和其他 19 本技能。

2026-12-21 晚复查再瘦身：入口 `SKILL.md` 17970 → 16524 B（265 → 247 行），skill-forge load 5430 → 4977 tok（达标 ≤5000），未动任何公式、阈值数字与 description，详见 [audit-report-2026-12-21-post-entry-check.md](audit-report-2026-12-21-post-entry-check.md)。

## 为什么留在这个目录

- skill-forge 自己的规矩：**「Skip Phase 5 to ship faster → No materialize, no run.」** 不落材料，这次运行就不算数。
- 公开仓库的好处就是可复核：别人能拿着 diff 和判据重跑一遍，而不是只能相信作者。
- 数字纪律要求「每个阈值都能指到出处」——同理，**每个「优化过了」的结论也得能指到判据**。

## 复现

见 [audit-report.md](audit-report.md) 第六节；LLM rubric 复现见 [llm-rubric-2026-12-19.md](llm-rubric-2026-12-19.md) 第七节，
多次方差复现见 [llm-rubric-variance-2026-12-20.md](llm-rubric-variance-2026-12-20.md) 第七节，
换裁判与多样本复现见 [llm-rubric-multisample-2026-12-20.md](llm-rubric-multisample-2026-12-20.md) 第七节，
更多候选文本 / 顺序互换 / 阈值敏感性复现见 [llm-rubric-threshold-samples-2026-12-20.md](llm-rubric-threshold-samples-2026-12-20.md) 第七节，
顺序互换（M4）与温度扫描复现见 [llm-rubric-swap-temperature-2026-12-21.md](llm-rubric-swap-temperature-2026-12-21.md) 第七节，
同日 M3 顺序互换与跨日漂移追查复现见 [llm-rubric-m3-swap-drift-2026-12-21.md](llm-rubric-m3-swap-drift-2026-12-21.md) 第七节。
服务端侧变量记录复现见 [llm-rubric-server-side-vars-2026-12-22.md](llm-rubric-server-side-vars-2026-12-22.md) 第十一节。
检查器与坏数据脚本在 `.work/skill-forge-run/`（gitignored，不进仓库）。
