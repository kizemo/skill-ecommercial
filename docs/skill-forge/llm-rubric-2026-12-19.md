# LLM rubric 复跑 2026-12-19（P11 · 异构裁判通道打通）

> 补上 2026-10-26 审计里标为 `skipped` 的那一格 **LLM rubric**。
> 只跑 rubric 这一格：**不改 `SKILL.md`、不重跑 spot check / benchmark / 路由评测**。

## 一、目标与边界

- 用当前 MiniMax Code 配置使用的本机 API 凭据，跑通 skill-forge 的 LLM rubric 裁判通道。
- **凭据安全**：凭据不进仓库、不进安装产物、不打印。运行前把本机运行期凭据复制到 gitignored 的 `.work/skill-forge-run/.auth-copy.json`，脚本读取后立即 `unlink`；结果 JSON 只记录该副本的路径字符串、不含令牌。运行后已核实该副本不存在。
- 被测对象仍是单入口重构后的 `skill-ecommercial/SKILL.md`；基线是重构前副本 `.work/skill-forge-run/baseline-ecommercial/SKILL.md`；坏夹具是 `.work/skill-forge-run/broken-single-entry/SKILL.md`。

## 二、被测文件

| 角色 | 路径 | 盘上字节 | 字符数 | SHA256 |
|---|---|---|---|---|
| 候选（当前正选） | `skills/skill-ecommercial/SKILL.md` | 17970 | 9785 | `ce0974e6412daea48ca99bcb76d993002b7268b827d85229dd187667867baba1` |
| 基线（重构前） | `.work/skill-forge-run/baseline-ecommercial/SKILL.md`（gitignored） | 10960 | 5675 | `7d199af092080f6cdf03f293185a78b13f03ad627fbc179335b3aea0e5d39373` |
| 坏夹具 | `.work/skill-forge-run/broken-single-entry/SKILL.md`（gitignored） | 76089 | 26485 | `d60fd2d165b7b5bae4234d782651142f8d809a36fe3e3bcc08c0122b0b757d1f` |

> 字符数按 UTF-8 解码后的 `len(text)` 计；`rubric_prompt` 的截断按字符数判断，不是按字节数。

## 三、通道与调用方式

- 复用 skill-forge：`scripts.judge_triple.rubric_prompt` 生成 prompt；`scripts._lib.llm_channel.make_http_llm_call` 发请求；`parse_score` 解析分数，失败抛 `RubricError`。
- 端点：`https://agent.minimaxi.com/mavis/api/v1/llm/v1/messages`（`make_http_llm_call` 在 `base_url` 后拼接 `/v1/messages`）。
- 脚本：`.work/skill-forge-run/p11_rubric_judge.py`；结果：`.work/skill-forge-run/p11-rubric-result.json`（两者均 gitignored）。
- 主裁判选与作者不同源的 **MiniMax-M4**；**DeepSeek-Flash** 与作者同源，只作参照、不作独立证据。
- 通过阈值沿用 skill-forge rubric：**≥ 0.6**。

## 四、实测结果

| 用途 | 模型 | 候选 / 基线 | prompt 字符数 | 分数 | 耗时 |
|---|---|---|---|---|---|
| 主评测（异构裁判） | MiniMax-M4 | 当前正选 / 重构前基线 | 16950 | **0.63** | 7.8 s |
| 同源参照 | DeepSeek-Flash | 当前正选 / 重构前基线 | 16950 | 0.78 | 3.8 s |
| 反向对照 | MiniMax-M4 | 坏夹具 / 当前正选 | 23309 | **0.0** | 2.6 s |

- 主评测 **0.63 ≥ 0.6**：通过，但只高出阈值 0.03，属于贴线通过。
- 反向对照 **0.0**：把故意做坏的 `broken-single-entry` 当候选、把当前正选当基线，裁判给 0 分，说明该裁判对这组样本**有区分力**，不是「给什么都高分」。
- **截断事实（已从 `judge_triple.py` 源码核实）**：`DEFAULT_BODY_LIMIT = 12_000`，`_read_for_rubric` 在 `len(text) > limit` 时截断并附 `... [truncated; N chars total]`。
  - 主评测：当前正选 9785 字符、基线 5675 字符，**两份都完整进入 prompt**（9785 + 5675 + 模板 1490 = 16950 字符）。
  - 反向对照：坏夹具 26485 字符被截到 12000 字符，所以 **0.0 是只看到坏夹具前 12000 字符时的得分**（前段已足以被判低分）。

## 五、异常对照（证明不会静默给 0 分）

| 夹具 | 实测 |
|---|---|
| 裁判回答无数字：`no number here at all` | 抛 `RubricError: no score found in judge answer: 'no number here at all'` |
| 用无效 token 发真实请求 | 抛 `RubricError: judge HTTP 401: {"code":401,"message":"auth failed"}` |

两种情况都抛错中止，不会把解析失败或鉴权失败静默当成 0 分。

## 六、局限与未验证

- **单次调用**：每个评测点只跑 1 次，没有多次方差 / 置信区间；0.63 贴线（阈值 0.6），不能当「稳定通过概率」，也不能宣称长期可复现同一分数。→ 2026-12-20 已补跑多次方差（MiniMax-M4 n=5 得 0.62–0.66、mean 0.64、stdev 0.02、5/5 ≥0.6），见 [llm-rubric-variance-2026-12-20.md](llm-rubric-variance-2026-12-20.md)；仍只算小样本窄幅稳定。
- **同源参照不算独立**：DeepSeek-Flash 与作者同源，0.78 只用于参照，不构成独立第二裁判。
- **只比较入口文本**：rubric 看的是 `SKILL.md` 文本，不验证宿主真实路由、也不验证 19 个模块正文；路由评测另见 [hero-query-eval-2026-12-19.md](hero-query-eval-2026-12-19.md)。
- **反向对照被截断**：坏夹具 26485 字符只入了前 12000 字符（见 §四），完整坏夹具的分数未验证。
- **可移植性未验证**：凭据仅在本机运行期使用；CI 或其他环境能否调用同一通道未验证（也不应把凭据写进 CI）。
- **模板与尺度未改动**：沿用 skill-forge rubric 模板与 0.6 阈值，本轮未调参。

## 七、复现

```powershell
# 1) 把本机已登录的 MCode 运行期凭据复制到 gitignored 副本（本仓库文档不固定写入源路径）
# 2) 运行脚本：读取副本后立即删除，结果 JSON 不含令牌
python .work\skill-forge-run\p11_rubric_judge.py
# 3) 查看结果
Get-Content .work\skill-forge-run\p11-rubric-result.json
```

结果 JSON 的 `auth_source` 只记录副本路径字符串；运行后该副本已不存在。

## 八、结论

P11 达成：**LLM rubric 通道已打通**，2026-10-26 审计里「没跑成的那一格」已补上。结论限定为「通道可用、对坏夹具与异常响应有区分力」；分数 0.63 为单次贴线、参照裁判同源，不能升级为「评审级稳定通过」。本轮没有改动 `SKILL.md`。
