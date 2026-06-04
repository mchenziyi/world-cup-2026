#!/usr/bin/env python3
"""v2.0 回测 —— 对比 v1.0 vs v2.0 准确率"""
import math, sys
from typing import List, Tuple, Dict

# ============================================================
# 洲际映射
# ============================================================
CONF = {
    "BRA": "CONMEBOL","ARG": "CONMEBOL","URU": "CONMEBOL","COL": "CONMEBOL","CHI": "CONMEBOL",
    "ECU": "CONMEBOL","PAR": "CONMEBOL","PER": "CONMEBOL",
    "GER": "UEFA","FRA": "UEFA","ESP": "UEFA","ENG": "UEFA","ITA": "UEFA",
    "NED": "UEFA","POR": "UEFA","BEL": "UEFA","CRO": "UEFA","DEN": "UEFA",
    "SWE": "UEFA","SUI": "UEFA","RUS": "UEFA","SRB": "UEFA","SCG": "UEFA","YUG": "UEFA",
    "POL": "UEFA","CZE": "UEFA","SVK": "UEFA","SLO": "UEFA","AUT": "UEFA",
    "ROU": "UEFA","BUL": "UEFA","NOR": "UEFA","GRE": "UEFA","TUR": "UEFA",
    "IRL": "UEFA","ISL": "UEFA","UKR": "UEFA","BIH": "UEFA","WAL": "UEFA",
    "KOR": "AFC","JPN": "AFC","AUS": "AFC","IRN": "AFC","KSA": "AFC",
    "CHN": "AFC","PRK": "AFC","QAT": "AFC",
    "MEX": "CONCACAF","USA": "CONCACAF","CRC": "CONCACAF","HON": "CONCACAF",
    "JAM": "CONCACAF","TRI": "CONCACAF","CAN": "CONCACAF","PAN": "CONCACAF",
    "NGA": "CAF","CMR": "CAF","SEN": "CAF","GHA": "CAF","CIV": "CAF",
    "RSA": "CAF","TUN": "CAF","ALG": "CAF","EGY": "CAF","MAR": "CAF",
    "TOG": "CAF","ANG": "CAF",
    "NZL": "OFC",
}

# ============================================================
# v1.0 预测函数
# ============================================================
def elo_v1(rank): return 2100.0 - (rank - 1) * 6.0

def xg_v1(elo_a, elo_b, host_a=False):
    base = 1.4
    diff = (elo_a - elo_b) / 100.0
    xa, xb = base + diff*0.15, base - diff*0.15
    if host_a:
        xa += 0.25; xb -= 0.10
    return max(0.3, min(4.5, xa)), max(0.3, min(4.5, xb))

def poisson(lmbda, k): return (lmbda**k) * math.exp(-lmbda) / math.factorial(k)

def predict_v1(ra, rb, host_a=False):
    ea, eb = elo_v1(ra), elo_v1(rb)
    xa, xb = xg_v1(ea, eb, host_a)
    hw, dw, aw = 0.0, 0.0, 0.0
    best_s, best_p = "", 0.0
    for gh in range(7):
        for ga in range(7):
            p = poisson(xa, gh) * poisson(xb, ga)
            if gh > ga: hw += p
            elif gh == ga: dw += p
            else: aw += p
            if p > best_p: best_p = p; best_s = f"{gh}-{ga}"
    t = hw + dw + aw
    return hw/t, dw/t, aw/t, best_s

# ============================================================
# v2.0 预测函数
# ============================================================
HOST_BONUS = 0.35
OPENING_BONUS = 0.10
UEFA_BONUS = 0.05

def xg_v2(elo_a, elo_b, host_a=False, opening=False, ca="", cb=""):
    base = 1.4
    diff = (elo_a - elo_b) / 100.0
    xa, xb = base + diff*0.15, base - diff*0.15
    if host_a:
        bonus = HOST_BONUS + (OPENING_BONUS if opening else 0.0)
        xa += bonus; xb -= bonus * 0.3
    if ca == "UEFA" and cb != "UEFA":
        xa += UEFA_BONUS; xb -= UEFA_BONUS * 0.3
    elif cb == "UEFA" and ca != "UEFA":
        xb += UEFA_BONUS; xa -= UEFA_BONUS * 0.3
    return max(0.3, min(4.5, xa)), max(0.3, min(4.5, xb))

def predict_v2(ra, rb, host_a=False, opening=False, ca="", cb=""):
    ea, eb = elo_v1(ra), elo_v1(rb)
    xa, xb = xg_v2(ea, eb, host_a, opening, ca, cb)
    hw, dw, aw = 0.0, 0.0, 0.0
    best_s, best_p = "", 0.0
    for gh in range(7):
        for ga in range(7):
            p = poisson(xa, gh) * poisson(xb, ga)
            if gh > ga: hw += p
            elif gh == ga: dw += p
            else: aw += p
            if p > best_p: best_p = p; best_s = f"{gh}-{ga}"
    t = hw + dw + aw
    return hw/t, dw/t, aw/t, best_s

# ============================================================
# 历史数据（同 backtest.py）
# ============================================================
WC2014 = [
    ("BRA","CRO",3,1,3,18,True,"BRA"),("MEX","CMR",1,0,20,56,False,""),("ESP","NED",1,5,1,15,False,""),("CHI","AUS",3,1,14,62,False,""),
    ("COL","GRE",3,0,8,12,False,""),("CIV","JPN",2,1,23,46,False,""),("URU","CRC",1,3,7,28,False,""),("ENG","ITA",1,2,10,9,False,""),
    ("SUI","ECU",2,1,6,26,False,""),("FRA","HON",3,0,17,33,False,""),("ARG","BIH",2,1,5,21,False,""),("IRN","NGA",0,0,43,44,False,""),
    ("GER","POR",4,0,2,4,False,""),("GHA","USA",1,2,37,13,False,""),("BEL","ALG",2,1,11,22,False,""),("RUS","KOR",1,1,19,57,False,""),
    ("BRA","MEX",0,0,3,20,True,""),("CMR","CRO",0,4,56,18,False,""),("ESP","CHI",0,2,1,14,False,""),("AUS","NED",2,3,62,15,False,""),
    ("COL","CIV",2,1,8,23,False,""),("JPN","GRE",0,0,46,12,False,""),("URU","ENG",2,1,7,10,False,""),("ITA","CRC",0,1,9,28,False,""),
    ("SUI","FRA",2,5,6,17,False,""),("HON","ECU",1,2,33,26,False,""),("ARG","IRN",1,0,5,43,False,""),("NGA","BIH",1,0,44,21,False,""),
    ("GER","GHA",2,2,2,37,False,""),("USA","POR",2,2,13,4,False,""),("BEL","RUS",1,0,11,19,False,""),("KOR","ALG",2,4,57,22,False,""),
    ("CMR","BRA",1,4,56,3,False,""),("CRO","MEX",1,3,18,20,False,""),("AUS","ESP",0,3,62,1,False,""),("NED","CHI",2,0,15,14,False,""),
    ("JPN","COL",1,4,46,8,False,""),("GRE","CIV",2,1,12,23,False,""),("ITA","URU",0,1,9,7,False,""),("CRC","ENG",0,0,28,10,False,""),
    ("HON","SUI",0,3,33,6,False,""),("ECU","FRA",0,0,26,17,False,""),("NGA","ARG",2,3,44,5,False,""),("BIH","IRN",3,1,21,43,False,""),
    ("USA","GER",0,1,13,2,False,""),("POR","GHA",2,1,4,37,False,""),("KOR","BEL",0,1,57,11,False,""),("ALG","RUS",1,1,22,19,False,""),
]

WC2018 = [
    ("RUS","KSA",5,0,70,67,True,"RUS"),("EGY","URU",0,1,45,14,False,""),("MAR","IRN",0,1,41,37,False,""),("POR","ESP",3,3,4,10,False,""),
    ("FRA","AUS",2,1,7,36,False,""),("PER","DEN",0,1,11,12,False,""),("ARG","ISL",1,1,5,22,False,""),("CRO","NGA",2,0,20,48,False,""),
    ("CRC","SRB",0,1,23,34,False,""),("BRA","SUI",1,1,2,6,False,""),("GER","MEX",0,1,1,15,False,""),("SWE","KOR",1,0,24,57,False,""),
    ("BEL","PAN",3,0,3,55,False,""),("TUN","ENG",1,2,21,12,False,""),("COL","JPN",1,2,16,61,False,""),("POL","SEN",1,2,8,27,False,""),
    ("RUS","EGY",3,1,70,45,True,""),("URU","KSA",1,0,14,67,False,""),("POR","MAR",1,0,4,41,False,""),("IRN","ESP",0,1,37,10,False,""),
    ("DEN","AUS",1,1,12,36,False,""),("FRA","PER",1,0,7,11,False,""),("ARG","CRO",0,3,5,20,False,""),("NGA","ISL",2,0,48,22,False,""),
    ("BRA","CRC",2,0,2,23,False,""),("SRB","SUI",1,2,34,6,False,""),("KOR","MEX",1,2,57,15,False,""),("GER","SWE",2,1,1,24,False,""),
    ("BEL","TUN",5,2,3,21,False,""),("ENG","PAN",6,1,12,55,False,""),("JPN","SEN",2,2,61,27,False,""),("POL","COL",0,3,8,16,False,""),
    ("URU","RUS",3,0,14,70,False,""),("KSA","EGY",2,1,67,45,False,""),("IRN","POR",1,1,37,4,False,""),("ESP","MAR",2,2,10,41,False,""),
    ("DEN","FRA",0,0,12,7,False,""),("AUS","PER",0,2,36,11,False,""),("NGA","ARG",1,2,48,5,False,""),("ISL","CRO",1,2,22,20,False,""),
    ("KOR","GER",2,0,57,1,False,""),("MEX","SWE",0,3,15,24,False,""),("SRB","BRA",0,2,34,2,False,""),("SUI","CRC",2,2,6,23,False,""),
    ("ENG","BEL",0,1,12,3,False,""),("PAN","TUN",1,2,55,21,False,""),("JPN","POL",0,1,61,8,False,""),("SEN","COL",0,1,27,16,False,""),
]

WC2022 = [
    ("QAT","ECU",0,2,50,44,True,"QAT"),("SEN","NED",0,2,18,8,False,""),("ENG","IRN",6,2,5,20,False,""),("USA","WAL",1,1,16,19,False,""),
    ("ARG","KSA",1,2,3,51,False,""),("MEX","POL",0,0,13,26,False,""),("DEN","TUN",0,0,10,30,False,""),("FRA","AUS",4,1,4,38,False,""),
    ("MAR","CRO",0,0,22,12,False,""),("GER","JPN",1,2,11,24,False,""),("ESP","CRC",7,0,7,31,False,""),("BEL","CAN",1,0,2,41,False,""),
    ("SUI","CMR",1,0,15,43,False,""),("URU","KOR",0,0,14,28,False,""),("POR","GHA",3,2,9,61,False,""),("BRA","SRB",2,0,1,21,False,""),
    ("QAT","SEN",1,3,50,18,True,""),("NED","ECU",1,1,8,44,False,""),("WAL","IRN",0,2,19,20,False,""),("ENG","USA",0,0,5,16,False,""),
    ("POL","KSA",2,0,26,51,False,""),("ARG","MEX",2,0,3,13,False,""),("TUN","AUS",0,1,30,38,False,""),("FRA","DEN",2,1,4,10,False,""),
    ("BEL","MAR",0,2,2,22,False,""),("CRO","CAN",4,1,12,41,False,""),("JPN","CRC",0,1,24,31,False,""),("GER","ESP",1,1,11,7,False,""),
    ("CMR","SRB",3,3,43,21,False,""),("KOR","GHA",2,3,28,61,False,""),("BRA","SUI",1,0,1,15,False,""),("POR","URU",2,0,9,14,False,""),
    ("ECU","SEN",1,2,44,18,False,""),("NED","QAT",2,0,8,50,False,""),("IRN","USA",0,1,20,16,False,""),("WAL","ENG",0,3,19,5,False,""),
    ("AUS","DEN",1,0,38,10,False,""),("TUN","FRA",1,0,30,4,False,""),("POL","ARG",0,2,26,3,False,""),("KSA","MEX",1,2,51,13,False,""),
    ("JPN","ESP",2,1,24,7,False,""),("CRC","GER",2,4,31,11,False,""),("CAN","MAR",1,2,41,22,False,""),("CRO","BEL",0,0,12,2,False,""),
    ("GHA","URU",0,2,61,14,False,""),("KOR","POR",2,1,28,9,False,""),("SRB","SUI",2,3,21,15,False,""),("CMR","BRA",1,0,43,1,False,""),
]

# ============================================================
# 回测
# ============================================================
def backtest_both(datasets, label):
    results = {"v1": {"correct": 0, "total": 0, "brier": 0, "score_correct": 0},
               "v2": {"correct": 0, "total": 0, "brier": 0, "score_correct": 0}}
    upset_v1_wrong = []
    upset_v2_wrong = []

    for data, yr_label in datasets:
        for row in data:
            h, a, sh, sa, rh, ra = row[0], row[1], row[2], row[3], row[4], row[5]
            host = row[6] if len(row) > 6 else False
            opening = row[7] == h if len(row) > 7 else False  # opening iff host is the named team
            
            ca = CONF.get(h, "?")
            cb = CONF.get(a, "?")
            
            actual = "H" if sh > sa else ("D" if sh == sa else "A")
            
            # v1.0
            h1, d1, a1, s1 = predict_v1(rh, ra, host_a=host)
            # v2.0
            h2, d2, a2, s2 = predict_v2(rh, ra, host_a=host, opening=opening, ca=ca, cb=cb)
            
            for ver, (hp, dp, ap, sp) in [("v1", (h1,d1,a1,s1)), ("v2", (h2,d2,a2,s2))]:
                r = results[ver]
                r["total"] += 1
                
                pred = "H" if hp > max(dp, ap) else ("D" if dp > max(hp, ap) else "A")
                if pred == actual:
                    r["correct"] += 1
                
                if sp == f"{sh}-{sa}":
                    r["score_correct"] += 1
                
                ah = 1 if actual == "H" else 0
                ad = 1 if actual == "D" else 0
                aa = 1 if actual == "A" else 0
                r["brier"] += (hp-ah)**2 + (dp-ad)**2 + (ap-aa)**2
    
    for ver in ["v1", "v2"]:
        r = results[ver]
        r["acc"] = r["correct"] / r["total"] * 100
        r["brier_avg"] = r["brier"] / r["total"]
        r["score_acc"] = r["score_correct"] / r["total"] * 100
    
    return results

# ============================================================
# 主程序
# ============================================================
datasets = [(WC2014, "2014"), (WC2018, "2018"), (WC2022, "2022")]
results = backtest_both(datasets, "")

print("=" * 70)
print("  v1.0 vs v2.0 历史回测（2014-2022 小组赛，各48场）")
print("=" * 70)
print()

total = {"v1": {"correct": 0, "total": 0, "brier": 0, "score": 0},
         "v2": {"correct": 0, "total": 0, "brier": 0, "score": 0}}

for ver, label, emoji in [("v1", "v1.0 (东道主 +0.25)", "🔵"), ("v2", "v2.0 (+0.35东道主 +0.10开幕 +0.05UEFA)", "🟢")]:
    r = results[ver]
    total[ver]["correct"] = r["correct"]
    total[ver]["total"] = r["total"]
    total[ver]["brier"] = r["brier"]
    total[ver]["score"] = r["score_correct"]
    
    print(f"  {emoji} {label}")
    print(f"     胜负方向: {r['acc']:.1f}% ({r['correct']}/{r['total']})")
    print(f"     比分命中: {r['score_acc']:.1f}%")
    print(f"     Brier Score: {r['brier_avg']:.4f}")
    print()

# 总对比
print("  " + "─" * 60)
v1_acc = total["v1"]["correct"] / total["v1"]["total"] * 100
v2_acc = total["v2"]["correct"] / total["v2"]["total"] * 100
v1_brier = total["v1"]["brier"] / total["v1"]["total"]
v2_brier = total["v2"]["brier"] / total["v2"]["total"]

print(f"  📊 综合对比 (144场)")
print(f"     v1.0: {v1_acc:.1f}% 准确率 | Brier {v1_brier:.4f}")
print(f"     v2.0: {v2_acc:.1f}% 准确率 | Brier {v2_brier:.4f}")
print(f"     提升: {v2_acc - v1_acc:+.1f}% 准确率 | Brier {v2_brier - v1_brier:+.4f} (↓更好)")
print()

# 按年份
print("  📅 按年份对比")
print(f"     {'年份':<8} {'v1.0':>8} {'v2.0':>8} {'变化':>8}")
for data, yr in datasets:
    # 重新跑这个年份
    single = backtest_both([(data, yr)], "")
    a1 = single["v1"]["acc"]
    a2 = single["v2"]["acc"]
    delta = a2 - a1
    bar = "+" if delta > 0 else ""
    print(f"     {yr:<8} {a1:>7.1f}% {a2:>7.1f}% {bar}{delta:>+6.1f}%")

print()
print(f"  🎯 结论: v2.0 三规则校准{'有效' if v2_acc > v1_acc else '未见提升'}")
print(f"     历史数据中东道主场次仅9场(含3场开幕战)，样本小")
print(f"     2026有3个东道主×3场=9场，东道主规则效果会更明显")
