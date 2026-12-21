# LLM rubric 更多候选文本 / 顺序互换 / 阈值敏感性 2026-12-20（P11 后续）

> 延续 [llm-rubric-multisample-2026-12-20.md](llm-rubric-multisample-2026-12-20.md)：本轮补「更多候选文本」「顺序互换」「阈值敏感性」三项，并尝试接入独立厂商裁判（被额度闸门挡住，已如实记录）。
> **不改 `SKILL.md`、不改 rubric 模板、不调阈值（≥ 0.6）**；模板、运行期评测通道、被测文件与 P11 / P11-variance / P12 完全一致。
> **后续更新（2026-12-21）**：已补 MiniMax-M4 顺序互换与 M4 / M3 温度扫描，见 [llm-rubric-swap-temperature-2026-12-21.md](llm-rubric-swap-temperature-2026-12-21.md)（M4 互换 default mean 0.266、T=0.0 mean 0.28，与正向 0.6233 方向一致；`temperature` 字段被接受但 T=0.0 输出仍离散；12-21 MiniMax-M3 default 对同一 `primary_A` 得 mean 0.6333、3/3 ≥0.6，与本文 12-20 的 0.424、0/5 相反，跨日漂移原因未查明）。

## 一、目标与边界

- **更多候选文本**：从 git 历史提取两份真实历史入口正文（不人工合成），在 MiniMax-M3 / MiniMax-M4 下各评 n=3。
- **顺序互换对照**：用 MiniMax-M3 对 `rubric_prompt(BASELINE, CANDIDATE_A)`（把基线与当前入口角色互换）评 n=3，检查低分是否来自内容判断还是位置/标签效应。
- **第三可用型号**：用 MiniMax-M3.1-Flash 对候选 A 评 n=3、反向对照 n=1，观察是否可用。
- **独立厂商裁判尝试**：本机 MCode 配置里有 Alibaba Token Plan（自定义 provider，OpenAI 兼容端点）的 `qwen4-max` / `qwen3.7-max`；用 `.work/skill-forge-run/p13_rubric_independent_judge.py` 探测，两个模型均返回 **HTTP 429 `insufficient_quota`**：「Your token-plan 1-month quota has been exhausted. The quota will reset at 12-26 16:00:00 UTC.」（耗时 0.4 s / 0.2 s）。**未拿到任何独立厂商分数**；脚本只在内存读取凭据，未打印、未落盘令牌。
- **凭据安全**：运行前用单条 `Copy-Item` 把本机运行期凭据复制到 gitignored 的 `.work/skill-forge-run/.auth-copy.json`，脚本读取后立即 `unlink`；结果 JSON 与文档均不含令牌。

## 二、被测文件（盘上 SHA256 / 字节）

| 角色 | 路径 | 盘上字节 | SHA256 |
|---|---|---|---|
| 候选 A（当前正选入口） | `skills/skill-ecommercial/SKILL.md` | 17970 | `ce0974e6412daea48ca99bcb76d993002b7268b827d85229dd187667867baba1` |
| 基线 | `.work/skill-forge-run/baseline-ecommercial/SKILL.md`（gitignored） | 10960 | `7d199af092080f6cdf03f293185a78b13f03ad627fbc179335b3aea0e5d39373` |
| 样本 B（合并前旧 L0 入口） | `.work/_old_skills_snapshot/skills/skill-ecommercial/SKILL.md`（gitignored） | 15521 | `554261442046d6de662931b57350e68aedbbb4e71c191dc9523cc9f559b31b2a` |
| 坏夹具 C | `.work/skill-forge-run/broken-single-entry/SKILL.md`（gitignored） | 76089 | `d60fd2d165b7b5bae4234d782651142f8d809a36fe3e3bcc08c0122b0b757d1f` |
| 历史候选 1（`hist_931a737`） | git 提交 `931a737` 的 `skills/skill-ecommercial/SKILL.md`（落盘 `.work/skill-forge-run/candidates-p14/hist_931a737.md`） | 15260 | `b923314e00412274c7dd04f376c115903963d2f04ce975bb9c1197227b81e895` |
| 历史候选 2（`hist_4e56bbb`） | git 提交 `4e56bbb` 的 `skills/skill-ecommercial/SKILL.md`（落盘 `.work/skill-forge-run/candidates-p14/hist_4e56bbb.md`） | 10380 | `0bfff4935fd0410dfdb411341c817e3e3cca7ef20a90bf72b9a4348a146bbebd` |

- prompt 字符数：`primary_A` 16950、`sample_B` 15015、`reverse_control` 23309、`swap_baseline_as_candidate` 16950、`hist_931a737` 15007、`hist_4e56bbb` 12674。
- 两份历史候选均为真实 git 历史文件，与 A / B / 基线 / 坏夹具的 SHA256 去重后选出；`hist_4e56bbb` 比基线还短（10380 < 10960）。

## 三、调用设计

- 脚本：`.work/skill-forge-run/p14_rubric_threshold_samples.py`；结果：`.work/skill-forge-run/p14-rubric-threshold-samples-result.json`（均 gitignored；每次调用后落盘）。
- 调用计划：MiniMax-M3 对两份历史候选各 n=3、顺序互换 n=3；MiniMax-M4 对两份历史候选各 n=3；MiniMax-M3.1-Flash 对候选 A n=3、反向对照 n=1；共 19 次（M3.1-Flash 有 2 次抛 `RubricError: judge returned no text block`）。
- 候选 A / 样本 B 的 MiniMax-M3、MiniMax-M4 主评测沿用 [llm-rubric-multisample-2026-12-20.md](llm-rubric-multisample-2026-12-20.md) 与 [llm-rubric-variance-2026-12-20.md](llm-rubric-variance-2026-12-20.md) 同文件同 prompt 的结果。

## 四、实测结果

### 4.1 逐次分数（盘上结果 JSON 回读）

| 模型 | 对象 | 第 1 次 | 第 2 次 | 第 3 次 |
|---|---|---|---|---|
| MiniMax-M3 | `hist_931a737` | 0.72（1.6 s） | 0.74（0.9 s） | 0.92（1.2 s） |
| MiniMax-M3 | `hist_4e56bbb` | 0.46（1.4 s） | 0.97（1.4 s） | 0.42（1.2 s） |
| MiniMax-M4 | `hist_931a737` | 0.82（19.2 s） | 0.84（14.6 s） | 0.79（7.7 s） |
| MiniMax-M4 | `hist_4e56bbb` | 0.42（2.4 s） | 0.47（3.1 s） | 0.46（3.8 s） |
| MiniMax-M3 | 顺序互换（基线与 A 角色互换） | 0.42（1.3 s） | 0.48（1.1 s） | 0.43（1.5 s） |
| MiniMax-M3.1-Flash | 候选 A | `RubricError: judge returned no text block`（13.0 s） | 0.86（10.7 s） | `RubricError: judge returned no text block`（14.3 s） |
| MiniMax-M3.1-Flash | 反向对照 | 0.0（1.9 s） | — | — |

### 4.2 汇总统计

| 模型 \| 对象 | n | mean | median | min | max | stdev | ≥0.6 次数 | 过阈率 |
|---|---|---|---|---|---|---|---|---|
| MiniMax-M3 \| `hist_931a737` | 3 | **0.7933** | 0.74 | 0.72 | 0.92 | 0.1102 | 3/3 | 1.0 |
| MiniMax-M4 \| `hist_931a737` | 3 | **0.8167** | 0.82 | 0.79 | 0.84 | 0.0252 | 3/3 | 1.0 |
| MiniMax-M3 \| `hist_4e56bbb` | 3 | 0.6167 | 0.46 | 0.42 | 0.97 | **0.3066** | 1/3 | 0.3333 |
| MiniMax-M4 \| `hist_4e56bbb` | 3 | 0.45 | 0.46 | 0.42 | 0.47 | 0.0265 | 0/3 | 0.0 |
| MiniMax-M3 \| 顺序互换 | 3 | 0.4433 | 0.43 | 0.42 | 0.48 | 0.0321 | 0/3 | 0.0 |
| MiniMax-M3.1-Flash \| 候选 A | 1（另 2 次报错） | 0.86 | 0.86 | 0.86 | 0.86 | — | 1/1 | 1.0 |
| MiniMax-M3.1-Flash \| 反向对照 | 1 | 0.0 | 0.0 | 0.0 | 0.0 | — | 0/1 | 0.0 |

### 4.3 阈值敏感性（同一批分数在阈值 0.40–0.70 下的过阈次数）

| 模型 \| 对象 | ≥0.40 | ≥0.45 | ≥0.50 | ≥0.55 | ≥0.60 | ≥0.65 | ≥0.70 |
|---|---|---|---|---|---|---|---|
| MiniMax-M4 \| 候选 A（n=5） | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 2/5 | 0/5 |
| MiniMax-M3 \| 候选 A（n=5） | 4/5 | 2/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| MiniMax-M3 \| 样本 B（n=3） | 3/3 | 3/3 | 2/3 | 2/3 | 2/3 | 2/3 | 1/3 |
| MiniMax-M4 \| 样本 B（n=3） | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| MiniMax-M3 \| `hist_931a737`（n=3） | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| MiniMax-M4 \| `hist_931a737`（n=3） | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| MiniMax-M3 \| `hist_4e56bbb`（n=3） | 3/3 | 2/3 | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 |
| MiniMax-M4 \| `hist_4e56bbb`（n=3） | 3/3 | 2/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| MiniMax-M3 \| 顺序互换（n=3） | 3/3 | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| MiniMax-M3.1-Flash \| 候选 A（n=1） | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 |
| MiniMax-M3.1-Flash \| 反向对照（n=1） | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 |

- **两个裁判的反对不是挑阈值挑出来的**：阈值降到 0.50，M4 对候选 A 仍 5/5 过阈、M3 仍 0/5；升到 0.65 时 M4 降到 2/5。
- **`hist_931a737` 在所有阈值到 0.70 都 3/3 过阈**（两裁判，最低分 0.72 / 0.79），是四份候选文本里唯一在两个裁判下都稳高于 0.6 的。

### 4.4 顺序互换与第三方型号（本轮关键新发现）

- **顺序互换**：正向 M3 对候选 A 得 0.424（mean，n=5）；把基线与候选 A 角色对调后得 **0.4433（n=3）**——两个方向都低于 0.5，即 M3 无论谁在 CANDIDATE 位都判「CANDIDATE 比 BASELINE 差」。说明 M3 对当前入口的低分**不能当作稳定的内容排序**，存在明显的位置/标签敏感（或对第二个文本块的系统性偏低）；M4 未做互换对照。
- **`hist_931a737` 分数最高**：M3 0.7933、M4 0.8167，均 3/3 过阈且跨阈值到 0.70 稳定——同一裁判、同一基线、同一模板下，2026-10-26 L0 重写版入口在两裁判下都高于当前单入口 A。
- **`hist_4e56bbb` 不可靠**：M3 出现 0.46 / 0.97 / 0.42 的极端离散（stdev 0.3066），M4 则三次都 < 0.5；该历史版本既短于基线又没有稳定高分，不能作为「越短越好」的证据。
- **MiniMax-M3.1-Flash 不平顺**：3 次主评测里 2 次抛 `RubricError: judge returned no text block`（不是静默 0 分），仅 1 次得 0.86，样本量 1 不足以比较；反向对照正常得 0.0。

## 五、异常对照（证明不会静默给 0 分）

| 夹具 | 实测 |
|---|---|
| 裁判回答无数字：`no number here at all` | 抛 `RubricError: no score found in judge answer: 'no number here at all'` |
| 用无效 token 发真实请求（MiniMax-M3） | 抛 `RubricError: judge HTTP 401: {"code":401,"message":"auth failed"}` |
| MiniMax-M3.1-Flash 无文本块 | 抛 `RubricError: judge returned no text block`（记入 calls 的 `error`，未当 0 分） |

## 六、局限与未验证

- **独立厂商裁判仍未测**：Alibaba Token Plan 的 `qwen4-max` / `qwen3.7-max` 月度额度耗尽（HTTP 429，2026-12-26 16:00 UTC 重置）；未使用其他 provider 的独立密钥。脚本 `p13_rubric_independent_judge.py` 已备好，额度恢复后可原样重跑。
- **样本仍小**：新候选每个模型 n=3，M3.1-Flash 有效 n=1；无温度 / 随机参数记录。
- **顺序互换只测了 M3（2026-12-20 时点）**：未对 M4 做互换对照；互换后低分的具体成因（位置、标签、长度）未分离。**2026-12-21 已补 M4 互换**（default n=5 mean 0.266、T=0.0 n=3 mean 0.28，与正向 mean 0.6233 方向一致）与 M4 / M3 温度扫描，见 [llm-rubric-swap-temperature-2026-12-21.md](llm-rubric-swap-temperature-2026-12-21.md)；同日 MiniMax-M3 对同一 `primary_A` default n=3 得 0.6333（3/3 ≥0.6），与本文 12-20 的 0.424（0/5）相反，跨日漂移原因未查明（该文 §4.5）。
- **`hist_931a737` 是 20 技能布局时代的 L0 入口**：其正文里的链接指向旧 `skills/<模块>/` 布局（历史版本，不代表当前仓库可用）；rubric 只看文本、不校验链接。本结果只说明该文本在该 rubric 下得分更高，**不构成回退或改写 `SKILL.md` 的建议**。
- **M3.1-Flash 失败原因未查**：`judge returned no text block` 推测与思考型回复只在 reasoning 块或截断有关，未验证。
- **只比较入口文本**：不验证宿主真实路由、不验证 19 个模块正文；路由评测另见 [hero-query-eval-2026-12-19.md](hero-query-eval-2026-12-19.md)。

## 七、复现

```powershell
# 1) 把本机已登录的 MCode 运行期凭据复制到 gitignored 副本（本文档不固定写入源路径）
# 2) 运行脚本：读取副本后立即删除，每次调用后落盘结果 JSON（不含令牌）
python .work\skill-forge-run\p14_rubric_threshold_samples.py
# 3) 查看结果
Get-Content .work\skill-forge-run\p14-rubric-threshold-samples-result.json
# 4) 独立厂商裁判（需 Alibaba Token Plan 月度额度恢复；当前探测 HTTP 429）
python .work\skill-forge-run\p13_rubric_independent_judge.py probe
```

## 八、结论

1. **阈值敏感性**：M4 与 M3 对当前入口的分歧在阈值 0.50–0.60 区间持续存在（0.50 时 M4 5/5、M3 0/5），不是调阈值能消除的；M4 自身在 0.65 降到 2/5、0.70 降到 0/5，余量很窄。
2. **更多候选文本**：`hist_931a737`（15260 B，2026-10-26 L0 重写版）在 M3 / M4 下均 3/3 过阈（mean 0.7933 / 0.8167，阈值 0.70 仍全过）；`hist_4e56bbb` 不稳定（M3 0.42–0.97 离散）。当前入口 A 不是四份文本里的最优，且只在 M4 下过阈。
3. **顺序互换**：M3 正向 0.424 与互换 0.4433 都低于 0.5，暴露位置/标签敏感，不能把 M3 的低分直接解读成「A 正文确实更差」；但同样不能把 M4 的 0.62–0.66 当作稳定通过依据。
4. **独立厂商裁判**：本轮因 Alibaba Token Plan 月度额度耗尽（HTTP 429）未跑成；这是外部额度闸门，不是通道不存在，2026-12-26 16:00 UTC 后可重试。
5. 综合：**当前入口在 LLM rubric 一项上仍不能算稳定通过**，且 rubric 结果对裁判型号、候选文本与顺序都高度敏感；任何单次或单模型分数都不应作为发布背书。目录索引见 [README.md](README.md)。2026-12-21 已补 M4 顺序互换与温度扫描，见 [llm-rubric-swap-temperature-2026-12-21.md](llm-rubric-swap-temperature-2026-12-21.md)：该综合口径不变，并新增「同日 MiniMax-M3 默认配置 3/3 过阈，与本文 12-20 相反，原因未查明」的记录。
