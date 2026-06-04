# Cross-Validation Report: Claude vs Other LLM

> Date: 2026-06-04 | Target: 6/11 opening day (MEX-RSA, KOR-CZE)

---

## 1. Model Consistency ✅ PASS

| Metric | Claude | Other LLM | Match? |
|--------|--------|-----------|--------|
| MEX xG | 2.13 | 2.13 | ✅ |
| RSA xG | 0.72 | 0.72 | ✅ |
| MEX Win% | 69.2% | 69.2% | ✅ |
| Draw% | 20.3% | 20.3% | ✅ |
| Best Score | 2-0 | 2-0 | ✅ |
| KOR Win% | 43.6% | 43.6% | ✅ |
| CZE Win% | 28.0% | 28.0% | ✅ |
| Draw% | 28.4% | 28.4% | ✅ |
| Best Score | 1-1 | 1-1 | ✅ |
| Bonuses | 东道主 +0.45, UEFA +0.05 | 东道主 +0.45, UEFA +0.05 | ✅ |

**Verdict**: `model.py` is deterministic — both LLMs executed it correctly and got identical numeric output.

---

## 2. Squad Data Accuracy ❌ FAIL

| Claim by Other LLM | Reality (Wikipedia 2026 squads) | Error Type |
|---------------------|--------------------------------|------------|
| 🇲🇽 "洛萨诺（边路爆点）" | **Hirving Lozano NOT in 2026 squad.** Actual wingers: Alexis Vega, Roberto Alvarado | 🔴 **Hallucination** (Lozano was in 2018/2022 squads, LLM used old training data) |
| 🇲🇽 "阿尔瓦雷斯（中场指挥官）" | Edson Álvarez listed as **2DF** (defender), though he plays DM at club level | 🟡 Minor — role description is reasonable |
| 🇿🇦 "塔乌（边锋，欧洲联赛效力）" | **Percy Tau NOT in 2026 squad.** Actual wingers: Oswin Appollis, Thapelo Maseko | 🔴 **Hallucination** (Tau was in 2018/2022 squads) |
| 🇨🇿 "科瓦尔（**曼联**门将）" | Matěj Kovář plays for **PSV Eindhoven**, NOT Man Utd | 🔴 **Hallucination** (LLM invented a club transfer) |
| 🇰🇷 "孙兴慜（**热刺**传奇）" | Son plays for **Los Angeles FC**, left Tottenham | 🟡 Minor — "传奇" reflects past, not current |
| 🇰🇷 "2022年击败葡萄牙、**乌拉圭**" | Korea **drew** Uruguay 0-0 in 2022, did not beat them | 🔴 **Factual error** (advanced on goal difference, not win) |

**Error rate**: 6 factual errors across 4 team descriptions. 4 of 6 are **hallucinations** — plausible-sounding claims with no basis in the 2026 Wikipedia data.

**Root cause**: The other LLM did **NOT** execute `web_fetch` to Wikipedia `2026 FIFA World Cup squads`. It relied entirely on its training data, which contains information about previous World Cups (2018, 2022) but not the 2026 squad lists (which were published May-June 2026 and may not be in the training cutoff).

---

## 3. Qualitative Depth ❌ FAIL

| Dimension | Claude | Other LLM |
|-----------|--------|-----------|
| **Weather** | ✅ 20°C overcast, 56% humidity, 6km/h wind | ❌ Missing |
| **Altitude** | ✅ 2,200m (Azteca), 1,560m (Akron) | ❌ Missing |
| **Injury report** | ✅ Cho Yu-min out (KOR) | ❌ Missing |
| **Historical matchups** | ✅ 2010 opener MEX 1-1 RSA, 16-year rematch | ❌ Missing |
| **Match time/venue** | ✅ 13:00 CT, Azteca 83,000 | ❌ Missing |
| **Specific player names** | ✅ Ndamane (22, 5 caps), Mbokazi (20, 10 caps), Montes (1.91m), Chávez, Jiménez (123 caps, 44 goals) | ❌ Generic: "洛萨诺（边路爆点）", "塔乌（边锋）" |
| **Coach info** | ✅ Javier Aguirre (66), Hugo Broos (74, Cameroon 2017 AFCON), Hong Myung-bo (57), Miroslav Koubek (74) | ❌ Missing |
| **Tactical specifics** | ✅ "Souček 1.92m header threat vs Lee Han-beom (23, 8 caps)", "Álvarez CB conversion", "Hugo Broos park-the-bus specialist" | ❌ Generic: "绍切克的B2B跑动", "韩国跑动能力出色" |
| **Squad numbers** | ✅ Ages, caps, goals listed for key players | ❌ Missing |
| **Odds/Kelly** | ✅ Checked — unavailable (logged) | ❌ Missing |
| **Backtest calibration** | ✅ 57.7% baseline cited | ❌ Missing |

**Verdict**: The other LLM produced a **superficially correct but factually hollow** analysis. It used the right model numbers and reached the right conclusion (2-0, 1-1), but the qualitative reasoning was filled with generic observations and hallucinated player names. None of the match-specific details (altitude, weather, injuries, coaching styles, specific center-back ages) were present.

---

## 4. Cross-Validation Quality ⚠️ MARGINAL

Both LLMs performed the cross-validation step (model output vs qualitative reasoning). Key difference:

| | Claude | Other LLM |
|------|--------|-----------|
| Identified model-QA divergence? | ✅ Yes — model gave Korea 46.5% win, QA adjusted to ~35% due to Souček header threat | ❌ No — claimed "模型和定性分析基本一致" without noting the 28.4% draw vs ~45% QA estimate discrepancy |
| Explicit probability calibration? | ✅ Yes: "上调平局概率至45%，下调韩国胜率至35%" | ❌ No quantitative adjustment |
| Listed confidence factors? | ✅ High for MEX, medium for KOR-CZE | ✅ Same confidence labels |

---

## 5. Format Completeness ⚠️ MARGINAL

| Section | Claude | Other LLM |
|---------|--------|-----------|
| Prediction summary table | ✅ | ✅ |
| Per-match headers | ✅ | ✅ |
| Model output section | ✅ (formatted code block) | ✅ (ASCII table) |
| Cross-validation section | ✅ (table format) | ✅ (text) |
| Weather report | ✅ | ❌ |
| Injury report | ✅ | ❌ |
| Post-match outlook | ✅ (Group A standings) | ❌ |
| Pre-match checklist | ✅ (24h confirmables) | ❌ |

---

## 6. Root Cause Diagnosis

The other LLM's failures trace to a single decision:

> **It skipped Step 2 of the workflow — it never called `web_fetch` to get the actual 2026 squad lists from Wikipedia.**

Instead, it relied on training-data knowledge about these teams — which is accurate for 2018/2022 era squads but obsolete for 2026. The symptoms are classic:

- "Lozano" (Mexico's star winger in 2018/2022 — retired from or not selected for 2026)
- "Tau" (South Africa's star in 2018/2022 — not in 2026 squad)
- "Kovář → Man Utd" (plausible-sounding club transfer that never happened)
- "Son → Tottenham legend" (correct historically, inaccurate for current club)

The Skill's workflow **correctly specifies** `web_fetch → Wikipedia` in Step 2, but the instruction may not be **forceful enough** to override an LLM's natural tendency to answer from training data.

---

## 7. Fixes Applied

Based on this diagnosis, the following Skill improvements were made (see `SKILL.md` and `workflows/01-daily-analysis.md`):

1. **Anti-hallucination iron law** added to SKILL.md: squad data MUST come from web_fetch, not memory
2. **Verification checklist** added to workflow Step 2: cross-check 3 specific player names against Wikipedia
3. **Known hallucination traps** section: lists players who appeared in 2018/2022 but NOT in 2026
4. **"No Wikipedia = no analysis" rule**: if web_fetch fails, abort and request manual data

---

*Analysis date: 2026-06-04*
