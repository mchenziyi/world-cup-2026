---
name: world-cup-2026
version: 1.3.0
description: 2026世界杯预测 Skill — 七工具量化引擎 + LLM定性推演 × 交叉验证。
---

# world-cup-2026

## 0. 七大能力总览

| # | 能力 | 工具 | 状态 |
|---|------|------|------|
| 1 | 🧮 **统计模型** | `tools/model.py` | ✅ Poisson×ELO → 胜率 + 最可能比分 |
| 2 | 💰 **赔率 & Kelly** | `tools/odds_tracker.py` | ✅ 赔率→概率→价值检测→仓位计算 |
| 3 | 🚑 **实时信息** | `tools/news_monitor.py` | ✅ 天气查询 + 伤病追踪 + 比赛日信息 |
| 4 | 📊 **回测验证** | `tools/backtest.py` | ✅ 2014/2018/2022 三届 144 场小组赛 |
| 5 | 🧠 **LLM 定性** | 本 SKILL + Claude | ✅ 阵容拆解 × 对位 × 进程推演 |
| 6 | 🔮 **奇门遁甲** | `tools/qimen.py` | ✅ 时家奇门排盘 + 胜负预测（回测 38.2%） |
| 7 | 🖐️ **小六壬** | `tools/xiaoliuren.py` | ✅ 六掌诀占卜 + 胜负预测（回测 32.2%） |

### 回测结论

| 模型 | 届 | 准确率 | Brier Score |
|------|------|--------|-------------|
| Poisson | 2014 | 64.6% | 0.55 |
| Poisson | 2018 | 54.2% | 0.58 |
| Poisson | 2022 | 54.2% | 0.61 |
| **Poisson 综合** | | **57.7%** | **0.58** |
| | | |
| 奇门遁甲 | 2014 | 31.2% | — |
| 奇门遁甲 | 2018 | 50.0% | — |
| 奇门遁甲 | 2022 | 33.3% | — |
| **奇门遁甲综合** | | **38.2%** | — |
| | | |
| 小六壬 | 2014 | 33.3% | — |
| 小六壬 | 2018 | 34.0% | — |
| 小六壬 | 2022 | 29.2% | — |
| **小六壬综合** | | **32.2%** | — |

> 纯模型准确率 57.7%（优于随机 33%，但不足以独立投注），**必须搭配 LLM 定性分析使用**。
> 奇门遁甲准确率 38.2%，特定年份(2018)可达 50%，可作为交叉验证辅助参考。
> 小六壬(32.2%)接近随机，但**速喜掌诀准确率52%**有信号价值。

## 1. 先分流，再执行

收到用户与世界杯预测相关的任务后，判断属于哪种场景：

1. **逐日分析** — 「分析6月X日的比赛」「今天有什么看点」
   → `workflows/01-daily-analysis.md`

2. **单场预测** — 「巴西vs摩洛哥谁会赢」「预测这场比分」
   → `workflows/02-single-match.md`

3. **赛事模拟** — 「模拟整个世界杯」「谁会是冠军」
   → `workflows/03-tournament-sim.md`

## 2. 全局铁律

- **🚨 禁止凭记忆编造球员信息**：对手 LLM 对照实验证实——不查 Wikipedia 会导致幻觉（把 2018/2022 的球员名字填进 2026 分析）。任何球员名字、俱乐部、年龄、出场数据**必须**来自 `web_fetch` 到 Wikipedia `2026 FIFA World Cup squads` 页面的实时抓取结果。**严禁使用训练数据中的球员知识。**
- **🚨 无 Wikipedia = 不出分析**：如果 `web_fetch` 失败或 Wikipedia 页面不可用，**必须中止分析**并告知用户「无法获取最新大名单」，不得降级为凭记忆分析。
- **七工具 + LLM 双引擎**：模型给概率基线，赔率给市场参照，回测给置信区间，奇门+小六壬给玄学参考，LLM 给战术解释。七缺一不可。
- **事实优先**：阵容数据以 Wikipedia `2026 FIFA World Cup squads` 页面为准，排名以抽签时（2025年11月）FIFA 排名为准。
- **可追溯**：每场预测记录模型输出 + 赔率对比 + 定性判断 + 最终结论，赛后回填。
- **不造数据**：如果某队大名单没有获取到，明确标注「待获取」，不要编造球员信息。
- **资金纪律**：任何投注建议必须经过 Kelly Criterion 计算，不允许仅凭直觉推荐仓位。
- **⏰ 时区约定**：所有赛程显示**北京时间（UTC+8）**。比赛信息标注「时间(当地)」和「时间(北京)」双时区。模型/奇门/小六壬的 `--hour` 参数接受北京时间，工具内部自动转为比赛当地时间进行排盘计算。

## 2.5. 🚨 已知幻觉陷阱（对照实验发现）

以下球员常被 LLM 凭记忆错误引用——2026 年他们**不在**大名单中。如分析中出现以下名字，即为幻觉：

| 幻觉球员 | 为什么容易出错 | 2026 实际情况 |
|----------|--------------|-------------|
| 🇲🇽 Hirving Lozano | 2018/2022 核心边锋 | ❌ 不在 2026 墨西哥大名单 |
| 🇿🇦 Percy Tau | 2018/2022 明星球员 | ❌ 不在 2026 南非大名单 |
| 🇰🇷 Son Heung-min → "热刺" | 2022 及之前效力热刺 | ✅ 在名单，但现效力 **LAFC**，非热刺 |
| 🇨🇿 Matěj Kovář → "曼联" | 训练数据中可能关联英超 | ❌ 现效力 **PSV Eindhoven**，从未加盟曼联 |
| 🇰🇷 韩国 "击败" 乌拉圭 (2022) | 2022 韩国晋级但未击败乌拉圭 | 实际是 **0-0 平局**，靠净胜球出线 |

> 对照实验验证报告：`docs/cross-validation-report.md`

## 3. 工具链详解

### 🧮 `tools/model.py` — 量化预测引擎

```bash
python3 tools/model.py                    # 默认：开幕日两场
python3 tools/model.py --match MEX-RSA   # 单场（详细输出含 TOP5 比分概率）
python3 tools/model.py --all              # 全部 24 场小组赛
```

原理：FIFA排名→ELO→xG→Poisson模拟→概率分布

### 💰 `tools/odds_tracker.py` — 赔率 & 资金管理

```bash
python3 tools/odds_tracker.py kelly 0.644 1.55 1000      # Kelly 仓位计算
python3 tools/odds_tracker.py value 0.55 2.10             # 价值检测
python3 tools/odds_tracker.py convert 1.80 3.50 4.50      # 赔率→隐含概率
python3 tools/odds_tracker.py add MEX-RSA 1.55 4.00 6.50  # 手动录入赔率
```

### 🚑 `tools/news_monitor.py` — 实时信息

```bash
python3 tools/news_monitor.py weather DALLAS 2026-06-14  # 比赛日天气
python3 tools/news_monitor.py injuries                    # 伤病汇总
python3 tools/news_monitor.py report KOR "Son" doubtful  # 记录伤病
```

### 📊 `tools/backtest.py` — 历史回测

```bash
python3 tools/backtest.py   # 完整回测报告（144场小组赛）
```

### 🔮 `tools/qimen.py` — 奇门遁甲预测

```bash
python3 tools/qimen.py --match KOR-CZE --date 2026-06-11 --hour 17           # 单场预测
python3 tools/qimen.py --match KOR-CZE --date 2026-06-11 --hour 17 --plate    # 含完整排盘
python3 tools/qimen.py --all --date 2026-06-11                                 # 当天全部比赛
```

原理：时家奇门排盘（干支计算→节气定局→地盘/天盘/八门/九星/八神）→ 球队天干落宫比较 → 吉凶得分+五行生克综合判断

回测准确率：38.2%（144场），2018年达50.0%。**仅作交叉验证辅助参考，不可独立投注。**

### 📊 `tools/backtest_qimen.py` — 奇门回测

```bash
python3 tools/backtest_qimen.py          # 完整回测（144场）
python3 tools/backtest_qimen.py -v       # 逐场详细输出
```

### 🖐️ `tools/xiaoliuren.py` — 小六壬占卜

```bash
python3 tools/xiaoliuren.py --match KOR-CZE --date 2026-06-11 --hour 17    # 单场
python3 tools/xiaoliuren.py --all --date 2026-06-11                         # 当天全部
```

原理：农历月/日/时 → 三次数数法 → 六掌诀（大安/留连/速喜/赤口/小吉/空亡）

回测准确率：32.2%（143场）。**速喜掌诀准确率达52%**，作为辅助信号有参考价值。仅作玄学参考，不可独立投注。

### 📊 `tools/backtest_xiaoliuren.py` — 小六壬回测

```bash
python3 tools/backtest_xiaoliuren.py          # 完整回测
python3 tools/backtest_xiaoliuren.py -v       # 逐场输出
```

## 4. 交叉验证规则

每场比赛必须输出：

```
模型输出:   主胜 64% / 平 20% / 客胜 15% · 最可能 2-0
赔率参照:   [如有赔率] 隐含 65%/22%/16% → 模型与市场基本一致
Kelly 建议: [如有赔率] NO BET / Small / Medium / Strong
奇门预测:   [如有] 主胜/平/客胜 + 用神宫分析
小六壬:     [如有] 掌诀名 + 判词
定性判断:   [LLM 推演核心逻辑，3-5 句]
交叉结果:   [一致/分歧] — [说明]
最终预测:   2-0 墨西哥胜
```

## 5. 项目文件约定

| 文件 | 位置 | 说明 |
|------|------|------|
| 逐日分析 | `analysis/daily/dayN-date.md` | 当天全部比赛深度拆解 |
| 预测追踪 | `tracking/predictions.md` | 所有预测总表，赛后回填 |

## 6. 数据更新节奏

- 赛前 7 天：基于已公布大名单做首轮预测
- 赛前 1 天：检查伤病、首发消息、天气，必要时调整
- 赛后 2h 内：回填实际结果，更新准确率统计
- 每组末轮前：重算出线形势
