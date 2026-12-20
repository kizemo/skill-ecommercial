# LLM rubric 换裁判与多样本复跑 2026-12-20（P11 后续）

> 补上 [llm-rubric-variance-2026-12-20.md](llm-rubric-variance-2026-12-20.md) §六两条未验证项：只测了 MiniMax-M4 一个裁判、只测了当前入口一个候选样本。
> **不改 `SKILL.md`、不改 rubric 模板、不调阈值**；模板、通道、阈值（≥ 0.6）与 P11 相同。

## 一、目标与边界

- 新增第二个裁判模型 **MiniMax-M3**，并对第二组候选样本 **B（合并前旧 L0 入口）** 重复评分，观察「换裁判 / 换候选样本」时分数与过阈结论是否稳定。
- **裁判选择边界**：本机 MCode 运行期评测通道（`https://agent.minimaxi.com/mavis/api/v1/llm`）实测只接受 MiniMax 系与 DeepSeek-Flash：探测 `qwen4-max` / `qwen3.7-max` 均返回 HTTP 400 `unknown model`（2013）。本轮**未使用**其他 provider 的独立密钥；MiniMax-M3 与 M4 同属 MiniMax 厂商，不是完全独立的第三方裁判，只是不同型号；DeepSeek-Flash 与作者同源，未用于本轮主结论。
- **凭据安全**：与 P11 相同——运行前把本机运行期凭据复制到 gitignored 的 `.work/skill-forge-run/.auth-copy.json`，脚本读取后立即 `unlink`；结果 JSON 只记分数、耗时与文件摘要，不含令牌。运行后 `Test-Path` 回读为 `False`。

## 二、被测文件（盘上 SHA256 / 字节）

| 角色 | 路径 | 盘上字节 | SHA256 |
|---|---|---|---|
| 候选 A（当前正选入口） | `skills/skill-ecommercial/SKILL.md` | 17970 | `ce0974e6412daea48ca99bcb76d993002b7268b827d85229dd187667867baba1` |
| 基线 | `.work/skill-forge-run/baseline-ecommercial/SKILL.md`（gitignored） | 10960 | `7d199af092080f6cdf03f293185a78b13f03ad627fbc179335b3aea0e5d39373` |
| 候选样本 B（合并前旧 L0 入口） | `.work/_old_skills_snapshot/skills/skill-ecommercial/SKILL.md`（gitignored） | 15521 | `554261442046d6de662931b57350e68aedbbb4e71c191dc9523cc9f559b31b2a` |
| 坏夹具 C | `.work/skill-forge-run/broken-single-entry/SKILL.md`（gitignored） | 76089 | `d60fd2d165b7b5bae4234d782651142f8d809a36fe3e3bcc08c0122b0b757d1f` |

- prompt 字符数：`primary_A` **16950**（候选 A 9785 + 基线 5675 + 模板 1490，与 P11 相同）；`sample_B` **15015**；`reverse_control` **23309**（坏夹具 26485 字符被 `DEFAULT_BODY_LIMIT = 12_000` 截断后进入）。
- 样本 B 是 2026-12-18 单入口迁移前保留的旧 L0 入口快照（gitignored），正文仍指向旧 `skills/<模块>/` 布局；rubric 模板只看文本、不校验链接。

## 三、调用设计

- 脚本：`.work/skill-forge-run/p12_rubric_judge_multisample.py`；结果：`.work/skill-forge-run/p12-rubric-judge-multisample-result.json`（均 gitignored；每次调用后落盘）。
- 调用计划：MiniMax-M3 主评测 A **n=5**、样本 B **n=3**、反向对照 **n=1**；MiniMax-M4 样本 B **n=3**、反向对照 **n=1**；共 13 次。
- 候选 A 的 MiniMax-M4 主评测沿用 [llm-rubric-variance-2026-12-20.md](llm-rubric-variance-2026-12-20.md) 同文件同 prompt 的 n=5 结果（0.62–0.66）。

## 四、实测结果

### 4.1 逐次分数（盘上结果 JSON 回读）

| 模型 | 样本 | 第 1 次 | 第 2 次 | 第 3 次 | 第 4 次 | 第 5 次 |
|---|---|---|---|---|---|---|
| MiniMax-M3 | 候选 A | 0.42（1.5 s） | 0.48（2.2 s） | 0.42（1.0 s） | 0.46（1.3 s） | 0.34（1.0 s） |
| MiniMax-M3 | 样本 B | 0.82（1.2 s） | 0.68（1.1 s） | 0.48（1.2 s） | — | — |
| MiniMax-M3 | 反向对照 | 0.0（3.0 s） | — | — | — | — |
| MiniMax-M4 | 样本 B | 0.78（9.3 s） | 0.72（4.4 s） | 0.82（5.5 s） | — | — |
| MiniMax-M4 | 反向对照 | 0.0（2.0 s） | — | — | — | — |

### 4.2 汇总统计

| 模型 \| 样本 | n | mean | median | min | max | stdev | ≥0.6 次数 | 过阈率 |
|---|---|---|---|---|---|---|---|---|
| MiniMax-M3 \| 候选 A | 5 | **0.424** | 0.42 | 0.34 | 0.48 | 0.0537 | **0/5** | **0.0** |
| MiniMax-M3 \| 样本 B | 3 | 0.66 | 0.68 | 0.48 | 0.82 | **0.1709** | 2/3 | 0.6667 |
| MiniMax-M3 \| 反向对照 | 1 | 0.0 | 0.0 | 0.0 | 0.0 | —（n=1） | 0/1 | 0.0 |
| MiniMax-M4 \| 样本 B | 3 | 0.7733 | 0.78 | 0.72 | 0.82 | 0.0503 | 3/3 | 1.0 |
| MiniMax-M4 \| 反向对照 | 1 | 0.0 | 0.0 | 0.0 | 0.0 | —（n=1） | 0/1 | 0.0 |

### 4.3 与 P11 复跑对照（同候选 A、同基线、同 prompt）

| 裁判 | 候选 A（当前入口） | 样本 B（合并前旧入口） | 结论 |
|---|---|---|---|
| MiniMax-M4 | n=5：0.62–0.66，mean 0.64，stdev 0.02，**5/5 ≥ 0.6**（P11 复跑） | n=3：0.72–0.82，mean 0.7733，stdev 0.0503，**3/3 ≥ 0.6** | 两个样本都过阈，B 高于 A |
| MiniMax-M3 | n=5：0.34–0.48，mean 0.424，stdev 0.0537，**0/5 ≥ 0.6** | n=3：0.48–0.82，mean 0.66，stdev 0.1709，**2/3 ≥ 0.6** | A 全部低于 0.5（判为比基线差），B 均值过阈但有一次 0.48 |

- **换裁判直接翻转结论**：候选 A 在 MiniMax-M4 下 5/5 过阈（0.62–0.66），在 MiniMax-M3 下 0/5 过阈且 5 次全部低于 0.5（0.34–0.48，rubric 对 <0.5 的定义是「候选确实比基线差」）。
- **换候选样本也翻转相对排序**：两个裁判都认为样本 B（合并前旧 L0 入口）高于候选 A（M4 0.7733 > 0.64；M3 0.66 > 0.424）。M3 在样本 B 上方差明显更大（stdev 0.1709，一次 0.48 跌破阈值）。
- **样本 B 下两裁判都比较稳定**：M4 n=3 0.72–0.82（stdev 0.0503），M3 n=3 2/3 过阈但分布更宽。
- 反向对照（坏夹具）两裁判仍都是 **0.0**；M3 调用明显更快（1.0–3.0 s，M4 为 2.0–9.3 s）。

## 五、异常对照（与 P11 同款，证明不会静默给 0 分）

| 夹具 | 实测 |
|---|---|
| 裁判回答无数字：`no number here at all` | 抛 `RubricError: no score found in judge answer: 'no number here at all'` |
| 用无效 token 发真实请求（MiniMax-M3） | 抛 `RubricError: judge HTTP 401: {"code":401,"message":"auth failed"}` |

## 六、局限与未验证

- **裁判来源不独立**：MiniMax-M3 与 MiniMax-M4 同属 MiniMax 厂商，只算「换型号」，不是独立第三方裁判；运行期通道不支持 Qwen 等其他厂商型号（HTTP 400 unknown model 2013），其他 provider 密钥未使用。
- **换裁判结论与原结论冲突**：本轮把「候选 A 在 rubric 下稳定过阈」推翻为「只在 M4 下过阈、在 M3 下不过阈」；哪一裁判更符合预期、是否 rubric 对长文/长 description 的惩罚在 M3 上更重，均未查明（未做裁判理由追问、未做 order-swap）。
- **样本面仍窄**：只有一组候选 A + 一个旧快照样本 B + 一个坏夹具 C；B 是 gitignored 的历史快照（仍指向旧布局链接），不是新写文本。
- **小样本与单路径**：n=5 / n=3，无温度/随机参数记录；单 prompt 模板；未做温度扫描、未做多轮同 prompt 变体、未做候选/基线互换测试。
- **反向对照被截断**：坏夹具 26485 字符仍只入前 12000 字符。
- **只比较入口文本**：不验证宿主真实路由、不验证 19 个模块正文；路由评测另见 [hero-query-eval-2026-12-19.md](hero-query-eval-2026-12-19.md)。
- **可移植性未验证**：凭据仅在本机运行期使用，CI 或其他环境未验证。

## 七、复现

```powershell
# 1) 把本机已登录的 MCode 运行期凭据复制到 gitignored 副本（本文档不固定写入源路径）
# 2) 运行脚本：读取副本后立即删除，每次调用后落盘结果 JSON（不含令牌）
python .work\skill-forge-run\p12_rubric_judge_multisample.py
# 3) 查看结果
Get-Content .work\skill-forge-run\p12-rubric-judge-multisample-result.json
```

## 八、结论

换用 MiniMax-M3 后，同一候选 A 的 rubric 分数从 M4 的 0.62–0.66（5/5 过阈）变为 **0.34–0.48（mean 0.424、stdev 0.0537、0/5 过阈）**；新增样本 B（合并前旧 L0 入口）在两个裁判下都高于候选 A（M4 mean 0.7733、M3 mean 0.66）。因此：**P11 复跑得到的「小样本窄幅稳定通过」只在 MiniMax-M4 一个裁判下成立，不能外推到其他裁判；当前入口在 LLM rubric 这一项上不能算稳定通过**。原先「换裁判是否仍 ≥0.6」的未验证项现已实测，结论是**换裁判后不过阈**。

同日后续补测（更多候选文本 / 顺序互换 / 阈值敏感性 / 独立厂商裁判尝试）见 [llm-rubric-threshold-samples-2026-12-20.md](llm-rubric-threshold-samples-2026-12-20.md)：历史候选 `hist_931a737` 在两裁判下 3/3 过阈（阈值 0.70 仍全过），M3 顺序互换 0.4433 暴露位置敏感，独立厂商 qwen 通道因 Alibaba Token Plan 月度额度耗尽（HTTP 429）未跑成。目录索引见 [README.md](README.md)。
