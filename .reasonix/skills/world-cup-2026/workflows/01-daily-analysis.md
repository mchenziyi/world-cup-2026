# Workflow 01：逐日分析

## 触发条件

用户说「分析6月X日」「今天有什么比赛」「明天谁踢谁」等。

## 执行步骤

### Step 1：确定日期 & 查赛程

读取 `analysis/full-schedule.md` 或调用 Wikipedia，找到该日所有比赛。

### Step 2：获取阵容数据 🚨 强制 web_fetch

**此步骤不可跳过。严禁凭训练数据记忆编造球员信息。**

对每场比赛的两队，执行 `web_fetch` 到 Wikipedia `2026 FIFA World Cup squads` 页面，锚点到对应小组：

```
web_fetch("https://en.wikipedia.org/wiki/2026_FIFA_World_Cup_squads#Mexico")
web_fetch("https://en.wikipedia.org/wiki/2026_FIFA_World_Cup_squads#South_Africa")
...
```

**获取后必须验证** — 以下 3 项 checklist 全部通过才能进入 Step 3：

- [ ] 每队至少列出了 3 个真实球员名字（而非泛泛的「核心球员」）
- [ ] 每个球员的俱乐部名与 Wikipedia 一致（如 Kovář → PSV，非曼联）
- [ ] 抽查关键球员是否在 Wikipedia 名单中（如 Lozano 不在墨西哥名单、Tau 不在南非名单 → 如果分析中出现了这些名字，立即删除并重新核查）

**如果 web_fetch 失败**：
- 不得降级为「凭记忆分析」
- 必须告知用户：「⚠️ 无法获取 [球队名] 最新大名单，该场分析将跳过阵容拆解，仅提供模型数值」
- 仅输出模型预测，**禁止**写「核心球员」「预计阵型」「关键对位」等未经 Wikipedia 验证的内容

### Step 3：跑模型

```bash
python3 tools/model.py  # 获取全部小组赛预测
# 或逐场：
python3 tools/model.py --match XXX-YYY
```

记录每场的模型输出：胜率%、平率%、最可能比分。

### Step 4：LLM 定性推演（每场）

对每场比赛，按以下结构分析：

```
结论先行 → 双方阵容拆解（三线评分） → 实力对比（哪方占优、为什么）
→ 关键对位（3-4个） → 胜负手路径 → 比赛进程推演 → 最终判断
```

**必须做的**：
- 列出双方预计首发 XI
- 标注核心球员（名字、年龄、俱乐部、国家队出场/进球）
- 找出 3-4 个关键对位并给出优劣判断
- 推演至少 3 个时间段的比赛进程

**不要做的**：
- 不要泛泛而谈「两队实力接近」
- 不要只列数据不给判断
- 不要跳过交叉验证

### Step 5：交叉验证 & 写入

将模型输出和定性判断对比，记录一致/不一致原因。

然后将结果写入：
1. `analysis/daily/dayN-date.md` — 完整分析
2. `tracking/predictions.md` — 更新预测行

### Step 6：输出摘要

向用户汇报：当天每场的关键结论（1-2 句话）+ 比分预测。

## 产出物模板

见 `templates/daily-file.md`
