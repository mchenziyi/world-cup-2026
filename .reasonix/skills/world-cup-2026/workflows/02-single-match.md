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

### Step 2.5：奇门遁甲分析（辅助参考）

```bash
python3 tools/qimen.py --match XXX-YYY --date YYYY-MM-DD --hour HH
```

> **回测准确率 38.2%**，低于 Poisson 模型（57.7%），仅作为交叉验证的辅助参考。
> 当奇门预测与模型方向一致时，可提升置信度；出现分歧时以模型为准。

### Step 2.6：小六壬占卜（玄学参考）

```bash
python3 tools/xiaoliuren.py --match XXX-YYY --date YYYY-MM-DD --hour HH
```

> **回测准确率 32.2%**（接近随机），但速喜掌诀准确率 52%。仅供趣味参考，不用于实际决策。

### Step 3：获取阵容 🚨 强制 web_fetch

**此步骤不可跳过。**

对两队执行 `web_fetch` 到 Wikipedia `2026 FIFA World Cup squads` 页面（`#Team_Name` 锚点）。

**必须验证**：
- [ ] 每个提到的球员名在 Wikipedia 页面上存在
- [ ] 每个球员的俱乐部与 Wikipedia 一致
- [ ] 不出现已知幻觉球员（Lozano, Tau 等——详见 SKILL.md §2.5）

**如果 web_fetch 失败** → 仅输出模型数值，不写阵容分析。禁止凭记忆编造。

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

对比模型输出、奇门预测、小六壬和定性判断，记录到 `tracking/predictions.md`。

```
模型:    主胜 XX% / 平 XX% / 客胜 XX% · 最可能 X-X
奇门:    主胜/平/客胜（用神宫 + 吉凶得分）
小六壬:  掌诀名 → 主胜/平/客胜
赔率:    [如有] 主 X.XX / 平 X.XX / 客 X.XX
定性:    [LLM 核心判断]
交叉:    [一致/分歧] — [说明]
预测:    X-X [胜方]
```
