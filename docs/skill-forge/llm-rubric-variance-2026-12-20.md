# LLM rubric 多次方差复跑 2026-12-20（P11 后续）

> 补上 [llm-rubric-2026-12-19.md](llm-rubric-2026-12-19.md) §六「单次调用、没有多次方差」这一未验证项。
> **不改 `SKILL.md`、不改 rubric 模板、不调阈值**；被测文件与 2026-12-19 那轮完全相同。

## 一、目标与边界

- 用同一通道、同一 prompt、同一组被测文件，重复调用裁判模型，量化分数方差与过阈稳定性（阈值沿用 skill-forge rubric：**≥ 0.6**）。
- **凭据安全**：与 P11 相同——运行前把本机运行期凭据复制到 gitignored 的 `.work/skill-forge-run/.auth-copy.json`，脚本读取后立即 `unlink`；结果 JSON 只记分数、耗时与文件摘要，不含令牌。运行后已核实该副本不存在。
- 主裁判仍是与作者不同源的 **MiniMax-M4**；**DeepSeek-Flash** 与作者同源，只作参照、不作独立证据。

## 二、被测文件（盘上 SHA256 / 字节，与 P11 相同）

| 角色 | 路径 | 盘上字节 | SHA256 |
|---|---|---|---|
| 候选（当前正选） | `skills/skill-ecommercial/SKILL.md` | 17970 | `ce0974e6412daea48ca99bcb76d993002b7268b827d85229dd187667867baba1` |
| 基线（重构前） | `.work/skill-forge-run/baseline-ecommercial/SKILL.md`（gitignored） | 10960 | `7d199af092080f6cdf03f293185a78b13f03ad627fbc179335b3aea0e5d39373` |
| 坏夹具 | `.work/skill-forge-run/broken-single-entry/SKILL.md`（gitignored） | 76089 | `d60fd2d165b7b5bae4234d782651142f8d809a36fe3e3bcc08c0122b0b757d1f` |

- 主评测 prompt 字符数 **16950**（候选 9785 + 基线 5675 + 模板 1490，均未被截断）；反向对照 prompt 字符数 **23309**（坏夹具 26485 字符被 `DEFAULT_BODY_LIMIT = 12_000` 截断后进入）。

## 三、通道与调用设计

- 复用 skill-forge：`scripts.judge_triple.rubric_prompt` 生成 prompt；`scripts._lib.llm_channel.make_http_llm_call` 发请求；`parse_score` 解析分数，失败抛 `RubricError`。
- 端点与 P11 相同：`https://agent.minimaxi.com/mavis/api/v1/llm`（`make_http_llm_call` 拼接 `/v1/messages`）。
- 脚本：`.work/skill-forge-run/p11_rubric_variance.py`；结果：`.work/skill-forge-run/p11-rubric-variance-result.json`（两者均 gitignored，脚本在每次调用后落盘结果）。
- 调用计划：MiniMax-M4 主评测 **n=5**、DeepSeek-Flash 同源参照 **n=3**、MiniMax-M4 反向对照 **n=1**；另跑两个异常对照。

## 四、实测结果

### 4.1 逐次分数（盘上结果 JSON 回读）

| 模型 | 用途 | 第 1 次 | 第 2 次 | 第 3 次 | 第 4 次 | 第 5 次 |
|---|---|---|---|---|---|---|
| MiniMax-M4 | 主评测 | 0.66（8.9 s） | 0.62（8.0 s） | 0.64（6.1 s） | 0.66（9.3 s） | 0.62（20.2 s） |
| DeepSeek-Flash | 同源参照 | 0.75（14.4 s） | 0.6（5.3 s） | 0.65（3.8 s） | — | — |
| MiniMax-M4 | 反向对照 | 0.0（2.1 s） | — | — | — | — |

### 4.2 汇总统计

| 模型 \| 用途 | n | mean | median | min | max | stdev | ≥0.6 次数 | 过阈率 |
|---|---|---|---|---|---|---|---|---|
| MiniMax-M4 \| primary | 5 | **0.64** | 0.64 | 0.62 | 0.66 | **0.02** | 5/5 | 1.0 |
| DeepSeek-Flash \| primary | 3 | 0.6667 | 0.65 | 0.6 | 0.75 | 0.0764 | 3/3 | 1.0 |
| MiniMax-M4 \| reverse_control | 1 | 0.0 | 0.0 | 0.0 | 0.0 | —（n=1） | 0/1 | 0.0 |

- 异构主裁判 MiniMax-M4 重复 5 次落在 **0.62–0.66**（极差 0.04、样本标准差 0.02），均值 0.64 与 P11 单次 0.63 一致；5/5 次不低于 0.6 阈值。
- 同源参照 DeepSeek-Flash 3 次落在 0.6–0.75，最低一次恰好压线 0.6；仍只作参照，不构成独立第二裁判。
- 反向对照仍为 **0.0**（坏夹具前 12000 字符已足以被判低分）。
- 仍有 1 次耗时 20.2 s 的长尾（其余 6.1–9.3 s），调用耗时不稳定。

## 五、异常对照（与 P11 同款，证明不会静默给 0 分）

| 夹具 | 实测 |
|---|---|
| 裁判回答无数字：`no number here at all` | 抛 `RubricError: no score found in judge answer: 'no number here at all'` |
| 用无效 token 发真实请求 | 抛 `RubricError: judge HTTP 401: {"code":401,"message":"auth failed"}` |

## 六、局限与未验证

- **样本面窄**：只测一组候选/基线（入口 `SKILL.md`），n=5 / n=3 是小样本；方差 0.02 只说明这组文本在这段时间内对该裁判稳定，不能外推到其他文本或其他模型。（2026-12-20 换裁判与第二候选样本复跑见 [llm-rubric-multisample-2026-12-20.md](llm-rubric-multisample-2026-12-20.md)：MiniMax-M3 对同一候选 A 得 0.34–0.48、0/5 过阈，结论翻转。）
- **贴线余量仍窄**：M4 最低 0.62 只比阈值高 0.02，同源参照最低 0.6 压线；阈值本身未做敏感性分析。
- **同源参照不算独立**：DeepSeek-Flash 与作者同源，只用于参照。
- **方向单一**：方差来自无温度/随机参数记录的单一路径；未做温度扫描、未记录服务端随机状态。
- **反向对照被截断**：坏夹具 26485 字符仍只入前 12000 字符，完整坏夹具分数未验证。
- **只比较入口文本**：不验证宿主真实路由、不验证 19 个模块正文；路由评测另见 [hero-query-eval-2026-12-19.md](hero-query-eval-2026-12-19.md)。
- **可移植性未验证**：凭据仅在本机运行期使用，CI 或其他环境未验证。

## 七、复现

```powershell
# 1) 把本机已登录的 MCode 运行期凭据复制到 gitignored 副本（本文档不固定写入源路径）
# 2) 运行脚本：读取副本后立即删除，每次调用后落盘结果 JSON（不含令牌）
python .work\skill-forge-run\p11_rubric_variance.py
# 3) 查看结果
Get-Content .work\skill-forge-run\p11-rubric-variance-result.json
```

## 八、结论

在 P11 同一组文件、同一 prompt、同一阈值下，MiniMax-M4 重复 5 次 **0.62–0.66（均值 0.64、stdev 0.02、5/5 ≥ 0.6）**，反向对照 0.0，异常对照仍抛 `RubricError`。这把 2026-12-19 的「单次贴线」补成「小样本窄幅稳定」，但仍是**单模型、单候选样本、窄余量**，不能升级为「评审级稳定通过」，也未替代真实路由/模块正文评测。

> **2026-12-20 后续**：换裁判（MiniMax-M3）与第二候选样本复跑见 [llm-rubric-multisample-2026-12-20.md](llm-rubric-multisample-2026-12-20.md)——M3 对同一候选 A n=5 只得 0.34–0.48（0/5 过阈），结论翻转；M4 的窄幅稳定不能外推为 rubric 稳定通过。目录索引见 [README.md](README.md)。
