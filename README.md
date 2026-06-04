# world-cup-2026 Skill

> 🧮 2026 世界杯预测 Skill——Poisson/ELO 量化模型 + LLM 定性推演 × 交叉验证
>
> 方法论：**模型给概率基线，定性给战术解释，历史规则校准，交叉验证出结论**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## ⚡ 快速开始

加载 Skill 后，对任何 LLM 说：

```
分析 6 月 11 日的两场比赛
```

Skill 会自动执行五步：

```
① 爬取 Wikipedia 获取 48 队完整大名单
② 跑量化模型（Dixon-Coles 双变量 Poisson）→ 胜率 + 比分分布
③ 查天气 + 伤病 + 历史对阵
④ LLM 深度推演（阵容拆解 × 对位 × 进程模拟）
⑤ 交叉验证 → 输出最终预测
```

---

## 📊 模型回测（2014-2022, 144场）

| 版本 | 方法 | 方向准确率 |
|------|------|-----------|
| v1.0 | 纯 Poisson + ELO | 57.6% |
| v2.0 | + 东道主/UEFA/开幕战规则 | 58.3% |
| v3.0 | + Dixon-Coles 双变量 Poisson | 58.3% 🎯 当前 |

> ⚠️ 天花板 ~58-60%（FIFA 排名本身的信息上限）。加上 LLM 定性分析后预估 ~60-65%。

---

## 🛠️ 五大能力

| 工具 | 用途 | 命令 |
|------|------|------|
| 🧮 `model.py` | Dixon-Coles × ELO → 胜率 + 比分 | `python3 tools/model.py --match MEX-RSA` |
| 💰 `odds_tracker.py` | 赔率→概率→Kelly 仓位 | `python3 tools/odds_tracker.py kelly 0.69 1.55 1000` |
| 🚑 `news_monitor.py` | 天气 + 伤病追踪 | `python3 tools/news_monitor.py weather MEXICO_CITY 2026-06-11` |
| 📊 `historical_rules.py` | 7 条历史规则（336 场） | `python3 tools/historical_rules.py` |
| 📜 `backtest.py` | 三届世界杯回测 | `python3 tools/backtest.py` |

---

## 📁 结构

```
world-cup-2026/
├── SKILL.md                          # 主入口（路由 + 铁律 + 五工具索引）
├── README.md                         # 你在这里
│
├── tools/
│   ├── model.py                      # Dixon-Coles × ELO 核心模型
│   ├── odds_tracker.py               # 赔率分析 + Kelly 仓位
│   ├── news_monitor.py               # 天气 + 伤病监控
│   ├── historical_rules.py           # 336 场历史规则挖掘
│   └── backtest.py                   # 回测验证
│
├── workflows/
│   ├── 01-daily-analysis.md          # 「分析6月X日」→ 逐日完整拆解
│   ├── 02-single-match.md            # 「巴西 vs 摩洛哥」→ 单场深度预测
│   └── 03-tournament-sim.md          # 「模拟整个世界杯」→ bracket 推演
│
├── templates/
│   ├── daily-file.md                 # 逐日分析文件模板
│   └── predictions-table.md          # 预测追踪表模板
│
└── data/
    └── WC2026_teams.json             # 48 队完整数据（待补充）
```

---

## 📋 已产出内容

| 文件 | 内容 |
|------|------|
| `SKILL.md` | Skill 主入口 + 五大能力总览 |
| `tools/model.py` | Dixon-Coles v3.0，24 场小组赛全部可预测 |
| `tools/odds_tracker.py` | 赔率转换 + Kelly 计算 + 价值检测 |
| `tools/news_monitor.py` | 天气 API + 伤病追踪 |
| `tools/historical_rules.py` | 336 场 → 7 条量化规则 |
| `tools/backtest.py` | 144 场回测，准确率 58.3% |
| `workflows/` | 3 个标准预测工作流 |
| `templates/` | 分析文件 + 追踪表模板 |

---

## 🔬 方法论

### 量化模型

```
FIFA 排名 → ELO 评级（#1=2100，每降1名-6分）
    → 预期进球 xG（基准 1.265，ELO差+东道主+UEFA+开幕战）
    → Dixon-Coles 双变量 Poisson（ρ=-0.09，校正常见平局概率）
    → 0-0 到 8-8 完整比分分布
    → 主胜% / 平% / 客胜% + 最可能比分 + 置信度
```

### 7 条历史规则（1998-2022，336 场）

| 规则 | 数值 |
|------|------|
| 排名差 31-50 → 强队胜率 | 64% |
| 东道主小组不败率 | 78%（剔除卡塔尔） |
| 开幕战胜率（实力型东道主） | 67% |
| UEFA 对非 UEFA | +21% 胜率差 |
| 最常见比分 | 1-0/1-1/0-1 各 ~10% |
| 弱队拿分率（差 >30） | ~46% |
| 卫冕冠军魔咒 | 2010-2018 三连出局，2022 法国打破 |

### 交叉验证

```
模型输出: 主胜 69.2% / 平 20.3% / 客胜 10.5% · 2-0
定性判断: 高原碾压 + 开幕战压力 + 南非中卫太嫩 → 2-0
交叉结果: ✅ 一致
最终预测: 🇲🇽 墨西哥 2-0 🇿🇦 南非
```

---

## ⚠️ 局限性

- **准确率天花板 ~60%**：FIFA 排名只能解释约 60% 的比赛结果
- **赔率数据延迟**：竞彩通常赛前 3-7 天才开盘
- **伤病信息滞后**：依赖 Wikipedia，无实时推送
- **不构成投注建议**：仅供研究和娱乐

---

## 📄 License

MIT

---

## 🙏 致谢

- Wikipedia 编辑者——大名单和赛程的实时维护
- Dixon & Coles (1997)——"Modelling Association Football Scores"
- wttr.in——免费天气 API
- StatsBomb——开放足球数据（xG 参考）
