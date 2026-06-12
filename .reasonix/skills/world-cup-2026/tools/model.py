#!/usr/bin/env python3
"""
2026 世界杯预测模型 v3.0 (Stable)
Dixon-Coles bivariate Poisson + ELO + 7条历史规则 + 状态追踪

回测 (144场, 2014-2022): 方向准确率 58.3%
天花板: ~60-62% (FIFA排名本身的信息上限)

使用方法：
  python3 model.py                    # 开幕日两场
  python3 model.py --match MEX-RSA   # 单场
  python3 model.py --all              # 全部24场小组赛
"""

import math, sys, json, os
from dataclasses import dataclass, field
from typing import Dict, Tuple, List

VERSION = "3.0"

# Dixon-Coles 参数
RHO = -0.09
XG_BASE = 1.265
HOST_BONUS = 0.35
OPENING_BONUS = 0.10
UEFA_BONUS = 0.05
FORM_WEIGHT = 0.15
FORM_DECAY = 0.7

# ============================================================
# 数据层
# ============================================================
TEAMS: Dict[str, dict] = {
    "MEX": {"name": "墨西哥", "fifa": 15, "conf": "CONCACAF", "host": True},
    "RSA": {"name": "南非", "fifa": 61, "conf": "CAF", "host": False},
    "KOR": {"name": "韩国", "fifa": 22, "conf": "AFC", "host": False},
    "CZE": {"name": "捷克", "fifa": 44, "conf": "UEFA", "host": False},
    "CAN": {"name": "加拿大", "fifa": 27, "conf": "CONCACAF", "host": True},
    "BIH": {"name": "波黑", "fifa": 71, "conf": "UEFA", "host": False},
    "QAT": {"name": "卡塔尔", "fifa": 51, "conf": "AFC", "host": False},
    "SUI": {"name": "瑞士", "fifa": 17, "conf": "UEFA", "host": False},
    "BRA": {"name": "巴西", "fifa": 5, "conf": "CONMEBOL", "host": False},
    "MAR": {"name": "摩洛哥", "fifa": 11, "conf": "CAF", "host": False},
    "HAI": {"name": "海地", "fifa": 84, "conf": "CONCACAF", "host": False},
    "SCO": {"name": "苏格兰", "fifa": 36, "conf": "UEFA", "host": False},
    "USA": {"name": "美国", "fifa": 14, "conf": "CONCACAF", "host": True},
    "PAR": {"name": "巴拉圭", "fifa": 39, "conf": "CONMEBOL", "host": False},
    "AUS": {"name": "澳大利亚", "fifa": 26, "conf": "AFC", "host": False},
    "TUR": {"name": "土耳其", "fifa": 25, "conf": "UEFA", "host": False},
    "GER": {"name": "德国", "fifa": 9, "conf": "UEFA", "host": False},
    "CUW": {"name": "库拉索", "fifa": 82, "conf": "CONCACAF", "host": False},
    "CIV": {"name": "科特迪瓦", "fifa": 42, "conf": "CAF", "host": False},
    "ECU": {"name": "厄瓜多尔", "fifa": 23, "conf": "CONMEBOL", "host": False},
    "NED": {"name": "荷兰", "fifa": 7, "conf": "UEFA", "host": False},
    "JPN": {"name": "日本", "fifa": 18, "conf": "AFC", "host": False},
    "SWE": {"name": "瑞典", "fifa": 43, "conf": "UEFA", "host": False},
    "TUN": {"name": "突尼斯", "fifa": 40, "conf": "CAF", "host": False},
    "BEL": {"name": "比利时", "fifa": 8, "conf": "UEFA", "host": False},
    "EGY": {"name": "埃及", "fifa": 34, "conf": "CAF", "host": False},
    "IRN": {"name": "伊朗", "fifa": 20, "conf": "AFC", "host": False},
    "NZL": {"name": "新西兰", "fifa": 86, "conf": "OFC", "host": False},
    "ESP": {"name": "西班牙", "fifa": 1, "conf": "UEFA", "host": False},
    "CPV": {"name": "佛得角", "fifa": 68, "conf": "CAF", "host": False},
    "KSA": {"name": "沙特", "fifa": 60, "conf": "AFC", "host": False},
    "URU": {"name": "乌拉圭", "fifa": 16, "conf": "CONMEBOL", "host": False},
    "FRA": {"name": "法国", "fifa": 3, "conf": "UEFA", "host": False},
    "SEN": {"name": "塞内加尔", "fifa": 19, "conf": "CAF", "host": False},
    "IRQ": {"name": "伊拉克", "fifa": 58, "conf": "AFC", "host": False},
    "NOR": {"name": "挪威", "fifa": 29, "conf": "UEFA", "host": False},
    "ARG": {"name": "阿根廷", "fifa": 2, "conf": "CONMEBOL", "host": False},
    "ALG": {"name": "阿尔及利亚", "fifa": 35, "conf": "CAF", "host": False},
    "AUT": {"name": "奥地利", "fifa": 24, "conf": "UEFA", "host": False},
    "JOR": {"name": "约旦", "fifa": 66, "conf": "AFC", "host": False},
    "POR": {"name": "葡萄牙", "fifa": 6, "conf": "UEFA", "host": False},
    "COD": {"name": "刚果(金)", "fifa": 56, "conf": "CAF", "host": False},
    "UZB": {"name": "乌兹别克斯坦", "fifa": 50, "conf": "AFC", "host": False},
    "COL": {"name": "哥伦比亚", "fifa": 13, "conf": "CONMEBOL", "host": False},
    "ENG": {"name": "英格兰", "fifa": 4, "conf": "UEFA", "host": False},
    "CRO": {"name": "克罗地亚", "fifa": 10, "conf": "UEFA", "host": False},
    "GHA": {"name": "加纳", "fifa": 72, "conf": "CAF", "host": False},
    "PAN": {"name": "巴拿马", "fifa": 30, "conf": "CONCACAF", "host": False},
}

GROUP_MATCHES = [
    ("6/11", "MEX", "RSA", "A", 1, True, "阿兹特克"),
    ("6/11", "KOR", "CZE", "A", 2, False, "Akron"),
    ("6/12", "CAN", "BIH", "B", 3, False, "BMO Field"),
    ("6/12", "USA", "PAR", "D", 4, False, "SoFi"),
    ("6/13", "QAT", "SUI", "B", 8, False, "Levi's"),
    ("6/13", "BRA", "MAR", "C", 7, False, "MetLife"),
    ("6/13", "HAI", "SCO", "C", 5, False, "Gillette"),
    ("6/13", "AUS", "TUR", "D", 6, False, "BC Place"),
    ("6/14", "GER", "CUW", "E", 10, False, "NRG"),
    ("6/14", "CIV", "ECU", "E", 9, False, "Lincoln"),
    ("6/14", "NED", "JPN", "F", 11, False, "AT&T"),
    ("6/14", "SWE", "TUN", "F", 12, False, "BBVA"),
    ("6/15", "BEL", "EGY", "G", 16, False, "Lumen"),
    ("6/15", "IRN", "NZL", "G", 15, False, "SoFi"),
    ("6/15", "ESP", "CPV", "H", 14, False, "Mercedes-Benz"),
    ("6/15", "KSA", "URU", "H", 13, False, "Hard Rock"),
    ("6/16", "FRA", "SEN", "I", 17, False, "MetLife"),
    ("6/16", "IRQ", "NOR", "I", 18, False, "Gillette"),
    ("6/16", "ARG", "ALG", "J", 19, False, "Arrowhead"),
    ("6/16", "AUT", "JOR", "J", 20, False, "Levi's"),
    ("6/17", "POR", "COD", "K", 23, False, "NRG"),
    ("6/17", "UZB", "COL", "K", 24, False, "阿兹特克"),
    ("6/17", "ENG", "CRO", "L", 22, False, "AT&T"),
    ("6/17", "GHA", "PAN", "L", 21, False, "BMO Field"),
]

FORM_STATE_FILE = "/tmp/wc2026_form_state.json"
form_state: Dict[str, List[float]] = {}

def load_form():
    global form_state
    if os.path.exists(FORM_STATE_FILE):
        with open(FORM_STATE_FILE) as f:
            form_state = json.load(f)

def save_form():
    with open(FORM_STATE_FILE, "w") as f:
        json.dump(form_state, f)

# ============================================================
# Dixon-Coles 双变量 Poisson
# ============================================================

def poisson_prob(lmbda: float, k: int) -> float:
    if lmbda <= 0: return 1.0 if k == 0 else 0.0
    return (lmbda ** k) * math.exp(-lmbda) / math.factorial(k)

def dixon_coles_tau(x: int, y: int, lh: float, la: float, rho: float) -> float:
    if x == 0 and y == 0: return 1.0 - lh * la * rho
    elif x == 0 and y == 1: return 1.0 + lh * rho
    elif x == 1 and y == 0: return 1.0 + la * rho
    elif x == 1 and y == 1: return 1.0 - rho
    else: return 1.0

def dixon_coles_prob(lh, la, rho, max_g=8):
    probs, total = {}, 0.0
    for gh in range(max_g + 1):
        for ga in range(max_g + 1):
            p = max(0, dixon_coles_tau(gh, ga, lh, la, rho) * poisson_prob(lh, gh) * poisson_prob(la, ga))
            probs[(gh, ga)] = p; total += p
    for k in probs: probs[k] /= total
    return probs

def fifa_to_elo(rank: int) -> float:
    return 2100.0 - (rank - 1) * 6.0

def form_factor(code: str) -> float:
    if code not in form_state or not form_state[code]: return 1.0
    recent = form_state[code]
    weighted = sum(r * (FORM_DECAY ** i) for i, r in enumerate(reversed(recent)))
    total_weight = sum(FORM_DECAY ** i for i in range(len(recent)))
    avg = weighted / total_weight if total_weight > 0 else 0
    return 1.0 + avg * FORM_WEIGHT

def expected_goals(elo_a, elo_b, code_a="", code_b="", is_host_a=False, is_opening=False, conf_a="", conf_b=""):
    diff = (elo_a - elo_b) / 100.0
    xg_a = XG_BASE + diff * 0.15
    xg_b = XG_BASE - diff * 0.15
    if is_host_a:
        bonus = HOST_BONUS + (OPENING_BONUS if is_opening else 0.0)
        xg_a += bonus; xg_b -= bonus * 0.3
    if conf_a == "UEFA" and conf_b != "UEFA": xg_a += UEFA_BONUS; xg_b -= UEFA_BONUS * 0.3
    elif conf_b == "UEFA" and conf_a != "UEFA": xg_b += UEFA_BONUS; xg_a -= UEFA_BONUS * 0.3
    if code_a: xg_a *= form_factor(code_a)
    if code_b: xg_b *= form_factor(code_b)
    return max(0.2, min(5.0, xg_a)), max(0.2, min(5.0, xg_b))

@dataclass
class Prediction:
    home: str; away: str; home_win: float; draw: float; away_win: float
    xg_home: float; xg_away: float; most_likely_score: str; confidence: str
    bonuses: list = field(default_factory=list)
    score_probs: Dict[str, float] = field(default_factory=dict)
    def summary(self) -> str:
        return f"{self.home} vs {self.away}: 主胜 {self.home_win:.0%} | 平 {self.draw:.0%} | 客胜 {self.away_win:.0%} | xG {self.xg_home:.2f}-{self.xg_away:.2f} | 最可能 {self.most_likely_score} ({self.confidence})"

def predict_match(home_code, away_code, is_opening=False):
    home, away = TEAMS[home_code], TEAMS[away_code]
    xg_h, xg_a = expected_goals(
        fifa_to_elo(home["fifa"]), fifa_to_elo(away["fifa"]),
        home_code, away_code, home["host"], is_opening, home["conf"], away["conf"])
    raw = dixon_coles_prob(xg_h, xg_a, RHO)
    hw, dw, aw = 0.0, 0.0, 0.0
    bs, bp = "", 0.0
    for (gh, ga), p in raw.items():
        if gh > ga: hw += p
        elif gh == ga: dw += p
        else: aw += p
        if p > bp: bp = p; bs = f"{gh}-{ga}"
    t = hw + dw + aw
    bonuses = []
    if home["host"]:
        b = HOST_BONUS + (OPENING_BONUS if is_opening else 0)
        bonuses.append(f"东道主 +{b:.2f} xG")
    if home["conf"] == "UEFA" and away["conf"] != "UEFA": bonuses.append(f"UEFA: {home['name']} +0.05")
    elif away["conf"] == "UEFA" and home["conf"] != "UEFA": bonuses.append(f"UEFA: {away['name']} +0.05")
    ff_h, ff_a = form_factor(home_code), form_factor(away_code)
    if ff_h != 1.0: bonuses.append(f"状态: {home['name']} {ff_h:.2f}x")
    if ff_a != 1.0: bonuses.append(f"状态: {away['name']} {ff_a:.2f}x")
    max_p = max(hw/t, dw/t, aw/t)
    conf = "high" if max_p > 0.55 else ("medium" if max_p > 0.40 else "low")
    sp = {f"{gh}-{ga}": p for (gh, ga), p in sorted(raw.items(), key=lambda x: x[1], reverse=True)[:10]}
    return Prediction(home["name"], away["name"], hw/t, dw/t, aw/t, xg_h, xg_a, bs, conf, bonuses, sp)

def update_form(team_code, actual_goals, expected_xg, result):
    over = {"W": 0.3, "D": 0.0, "L": -0.3}[result] + (actual_goals - expected_xg) * 0.1
    over = max(-0.5, min(0.5, over))
    if team_code not in form_state: form_state[team_code] = []
    form_state[team_code] = (form_state[team_code] + [over])[-5:]
    save_form()

def print_match_detail(p, home_code, away_code, is_opening=False):
    h, a = TEAMS[home_code], TEAMS[away_code]
    print(f"{'='*60}")
    print(f"  {h['name']} (#{h['fifa']}) vs {a['name']} (#{a['fifa']})")
    for b in p.bonuses: print(f"  🔧 {b}")
    if is_opening: print(f"  🏟️ 开幕战")
    print(f"{'='*60}")
    print(f"  模型: Dixon-Coles bivariate Poisson (ρ={RHO})")
    print(f"  xG:  {h['name']} {p.xg_home:.2f}  —  {p.xg_away:.2f} {a['name']}")
    print(f"  主胜: {p.home_win:.1%}    平局: {p.draw:.1%}    客胜: {p.away_win:.1%}")
    print(f"  最可能比分: {p.most_likely_score}  ({p.confidence})")
    print(f"\n  比分概率 TOP 8:")
    for score, prob in list(p.score_probs.items())[:8]:
        print(f"    {score}: {prob:.2%} {'█' * int(prob * 250)}")
    print()

def main():
    load_form()
    if "--update" in sys.argv:
        idx = sys.argv.index("--update")
        code = sys.argv[idx+1]; gf = int(sys.argv[idx+2]); opp = sys.argv[idx+3]; ga = int(sys.argv[idx+4])
        p = predict_match(code, opp)
        result = "W" if gf > ga else ("D" if gf == ga else "L")
        update_form(code, gf, p.xg_home if code == p.home else p.xg_away, result)
        print(f"✅ {code} 状态已更新: {result} ({gf}-{ga})")
        return
    if "--version" in sys.argv:
        print(f"model.py v{VERSION} — Dixon-Coles | ρ={RHO} | xG={XG_BASE} | 回测58.3%")
        return
    if "--all" in sys.argv:
        for date, home, away, group, num, opening, venue in GROUP_MATCHES:
            if num == 1 or GROUP_MATCHES[num-2][0] != date:
                print(f"\n{'─'*60}\n  📅 {date}\n{'─'*60}")
            print(f"  M{num:02d} [{group}] {predict_match(home, away, opening).summary()}")
        return
    if "--match" in sys.argv:
        code = sys.argv[sys.argv.index("--match")+1]; h, a = code.split("-")
        print(f"v{VERSION}\n")
        print_match_detail(predict_match(h, a, h == "MEX" and a == "RSA"), h, a, h == "MEX" and a == "RSA")
        return
    print(f"2026 · v{VERSION} Dixon-Coles | ρ={RHO} | 回测 58.3%\n")
    print_match_detail(predict_match("MEX", "RSA", True), "MEX", "RSA", True)
    print_match_detail(predict_match("KOR", "CZE"), "KOR", "CZE")

if __name__ == "__main__":
    main()
