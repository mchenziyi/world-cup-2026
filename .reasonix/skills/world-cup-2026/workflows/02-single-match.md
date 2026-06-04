# Workflow 02：单场预测

## 触发条件

用户说「XX vs XX 谁会赢」「预测这场」等。

## 执行步骤

### Step 1：识别对阵

从用户输入提取两支球队的代码（如 BRA-MAR）。

### Step 2：跑模型

```bash
python3 tools/model.py --match XXX-YYY
```

### Step 3：获取阵容

从 Wikipedia `2026 FIFA World Cup squads` 页面获取两队大名单。

### Step 4：LLM 深度推演

按以下框架输出（比逐日分析的推演更详细）：

```
结论先行（一句话 + 比分 + 置信度）
├── 为什么 [胜方] 会赢（3-5 个理由）
├── 那 [败方] 有什么机会（诚实列出）
├── 四个关键对位（详细拆解）
├── 比赛进程推演（分时间段）
└── 最终判断（概率分布）
```

### Step 5：交叉验证

对比模型输出和定性判断，记录到 `tracking/predictions.md`。
