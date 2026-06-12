#!/usr/bin/env python3
"""
📊 奇门遁甲回测验证 v1.0
对 2014/2018/2022 三届世界杯 144 场小组赛跑奇门遁甲预测，
与实际结果对比并输出统计报告。

用法：
  python3 tools/backtest_qimen.py
  python3 tools/backtest_qimen.py --verbose  # 逐场输出
"""

import sys
import os
import json
from datetime import datetime

# 导入奇门引擎
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qimen import predict_match

# ============================================================
# 历史数据（同 backtest.py）
# ============================================================

WC2014_GROUP = [
    # A 组
    ("2014-06-12", "BRA", "CRO", 3, 1, 3, 18),
    ("2014-06-13", "MEX", "CMR", 1, 0, 20, 56),
    ("2014-06-17", "BRA", "MEX", 0, 0, 3, 20),
    ("2014-06-18", "CMR", "CRO", 0, 4, 56, 18),
    ("2014-06-23", "CMR", "BRA", 1, 4, 56, 3),
    ("2014-06-23", "CRO", "MEX", 1, 3, 18, 20),
    # B 组
    ("2014-06-13", "ESP", "NED", 1, 5, 1, 15),
    ("2014-06-13", "CHI", "AUS", 3, 1, 14, 62),
    ("2014-06-18", "AUS", "NED", 2, 3, 62, 15),
    ("2014-06-18", "ESP", "CHI", 0, 2, 1, 14),
    ("2014-06-23", "AUS", "ESP", 0, 3, 62, 1),
    ("2014-06-23", "NED", "CHI", 2, 0, 15, 14),
    # C 组
    ("2014-06-14", "COL", "GRE", 3, 0, 8, 12),
    ("2014-06-14", "CIV", "JPN", 2, 1, 23, 46),
    ("2014-06-19", "COL", "CIV", 2, 1, 8, 23),
    ("2014-06-19", "JPN", "GRE", 0, 0, 46, 12),
    ("2014-06-24", "JPN", "COL", 1, 4, 46, 8),
    ("2014-06-24", "GRE", "CIV", 2, 1, 12, 23),
    # D 组
    ("2014-06-14", "URU", "CRC", 1, 3, 7, 28),
    ("2014-06-14", "ENG", "ITA", 1, 2, 10, 9),
    ("2014-06-19", "URU", "ENG", 2, 1, 7, 10),
    ("2014-06-20", "ITA", "CRC", 0, 1, 9, 28),
    ("2014-06-24", "ITA", "URU", 0, 1, 9, 7),
    ("2014-06-24", "CRC", "ENG", 0, 0, 28, 10),
    # E 组
    ("2014-06-15", "SUI", "ECU", 2, 1, 6, 26),
    ("2014-06-15", "FRA", "HON", 3, 0, 17, 33),
    ("2014-06-20", "SUI", "FRA", 2, 5, 6, 17),
    ("2014-06-20", "HON", "ECU", 1, 2, 33, 26),
    ("2014-06-25", "HON", "SUI", 0, 3, 33, 6),
    ("2014-06-25", "ECU", "FRA", 0, 0, 26, 17),
    # F 组
    ("2014-06-15", "ARG", "BIH", 2, 1, 5, 21),
    ("2014-06-16", "IRN", "NGA", 0, 0, 43, 44),
    ("2014-06-21", "ARG", "IRN", 1, 0, 5, 43),
    ("2014-06-21", "NGA", "BIH", 1, 0, 44, 21),
    ("2014-06-25", "NGA", "ARG", 2, 3, 44, 5),
    ("2014-06-25", "BIH", "IRN", 3, 1, 21, 43),
    # G 组
    ("2014-06-16", "GER", "POR", 4, 0, 2, 4),
    ("2014-06-16", "GHA", "USA", 1, 2, 37, 13),
    ("2014-06-21", "GER", "GHA", 2, 2, 2, 37),
    ("2014-06-22", "USA", "POR", 2, 2, 13, 4),
    ("2014-06-26", "USA", "GER", 0, 1, 13, 2),
    ("2014-06-26", "POR", "GHA", 2, 1, 4, 37),
    # H 组
    ("2014-06-17", "BEL", "ALG", 2, 1, 11, 22),
    ("2014-06-17", "RUS", "KOR", 1, 1, 19, 57),
    ("2014-06-22", "BEL", "RUS", 1, 0, 11, 19),
    ("2014-06-22", "KOR", "ALG", 2, 4, 57, 22),
    ("2014-06-26", "KOR", "BEL", 0, 1, 57, 11),
    ("2014-06-26", "ALG", "RUS", 1, 1, 22, 19),
]

WC2018_GROUP = [
    # A 组
    ("2018-06-14", "RUS", "KSA", 5, 0, 70, 63),
    ("2018-06-15", "EGY", "URU", 0, 1, 45, 21),
    ("2018-06-19", "RUS", "EGY", 3, 1, 70, 45),
    ("2018-06-20", "URU", "KSA", 1, 0, 21, 63),
    ("2018-06-25", "URU", "RUS", 3, 0, 21, 70),
    ("2018-06-25", "KSA", "EGY", 2, 1, 63, 45),
    # B 组
    ("2018-06-15", "MAR", "IRN", 0, 1, 41, 37),
    ("2018-06-15", "POR", "ESP", 3, 3, 4, 10),
    ("2018-06-19", "RUS", "MAR", 1, 0, 70, 41),  # off
    ("2018-06-20", "IRN", "ESP", 0, 1, 37, 10),
    ("2018-06-25", "IRN", "POR", 1, 1, 37, 4),
    ("2018-06-25", "ESP", "MAR", 2, 2, 10, 41),
    # C 组
    ("2018-06-16", "FRA", "AUS", 2, 1, 7, 40),
    ("2018-06-16", "PER", "DEN", 0, 1, 11, 12),
    ("2018-06-21", "FRA", "PER", 1, 0, 7, 11),
    ("2018-06-21", "DEN", "AUS", 1, 1, 12, 40),
    ("2018-06-26", "DEN", "FRA", 0, 0, 12, 7),
    ("2018-06-26", "AUS", "PER", 0, 2, 40, 11),
    # D 组
    ("2018-06-16", "ARG", "ISL", 1, 1, 5, 22),
    ("2018-06-16", "CRO", "NGA", 2, 0, 20, 48),
    ("2018-06-21", "ARG", "CRO", 0, 3, 5, 20),
    ("2018-06-22", "NGA", "ISL", 2, 0, 48, 22),
    ("2018-06-26", "NGA", "ARG", 1, 2, 48, 5),
    ("2018-06-26", "ISL", "CRO", 1, 2, 22, 20),
    # E 组
    ("2018-06-17", "CRC", "SRB", 0, 1, 25, 34),
    ("2018-06-17", "BRA", "SUI", 1, 1, 2, 6),
    ("2018-06-22", "BRA", "CRC", 2, 0, 2, 25),
    ("2018-06-22", "SRB", "SUI", 1, 2, 34, 6),
    ("2018-06-27", "SRB", "BRA", 0, 2, 34, 2),
    ("2018-06-27", "SUI", "CRC", 2, 2, 6, 25),
    # F 组
    ("2018-06-17", "GER", "MEX", 0, 1, 1, 15),
    ("2018-06-18", "SWE", "KOR", 1, 0, 24, 57),
    ("2018-06-23", "GER", "SWE", 2, 1, 1, 24),
    ("2018-06-23", "KOR", "MEX", 1, 2, 57, 15),
    ("2018-06-27", "KOR", "GER", 2, 0, 57, 1),
    ("2018-06-27", "MEX", "SWE", 0, 3, 15, 24),
    # G 组
    ("2018-06-18", "BEL", "PAN", 3, 0, 3, 55),
    ("2018-06-18", "TUN", "ENG", 1, 2, 21, 12),
    ("2018-06-23", "BEL", "TUN", 5, 2, 3, 21),
    ("2018-06-24", "ENG", "PAN", 6, 1, 12, 55),
    ("2018-06-28", "BEL", "ENG", 1, 0, 3, 12),
    ("2018-06-28", "PAN", "TUN", 1, 2, 55, 21),
    # H 组
    ("2018-06-19", "COL", "JPN", 1, 2, 16, 61),
    ("2018-06-19", "POL", "SEN", 1, 2, 8, 28),
    ("2018-06-24", "JPN", "SEN", 2, 2, 61, 28),
    ("2018-06-24", "POL", "COL", 0, 3, 8, 16),
    ("2018-06-28", "JPN", "POL", 0, 1, 61, 8),
    ("2018-06-28", "SEN", "COL", 0, 1, 28, 16),
]

WC2022_GROUP = [
    # A 组
    ("2022-11-20", "QAT", "ECU", 0, 2, 50, 44),
    ("2022-11-21", "SEN", "NED", 0, 2, 18, 8),
    ("2022-11-25", "QAT", "SEN", 1, 3, 50, 18),
    ("2022-11-25", "NED", "ECU", 1, 1, 8, 44),
    ("2022-11-29", "ECU", "SEN", 1, 2, 44, 18),
    ("2022-11-29", "NED", "QAT", 2, 0, 8, 50),
    # B 组
    ("2022-11-21", "ENG", "IRN", 6, 2, 5, 20),
    ("2022-11-21", "USA", "WAL", 1, 1, 16, 19),
    ("2022-11-25", "WAL", "IRN", 0, 2, 19, 20),
    ("2022-11-25", "ENG", "USA", 0, 0, 5, 16),
    ("2022-11-29", "WAL", "ENG", 0, 3, 19, 5),
    ("2022-11-29", "IRN", "USA", 0, 1, 20, 16),
    # C 组
    ("2022-11-22", "ARG", "KSA", 1, 2, 3, 51),
    ("2022-11-22", "MEX", "POL", 0, 0, 13, 26),
    ("2022-11-26", "ARG", "MEX", 2, 0, 3, 13),
    ("2022-11-26", "POL", "KSA", 2, 0, 26, 51),
    ("2022-11-30", "POL", "ARG", 0, 2, 26, 3),
    ("2022-11-30", "KSA", "MEX", 1, 2, 51, 13),
    # D 组
    ("2022-11-22", "DEN", "TUN", 0, 0, 10, 30),
    ("2022-11-22", "FRA", "AUS", 4, 1, 4, 38),
    ("2022-11-26", "TUN", "AUS", 0, 1, 30, 38),
    ("2022-11-26", "FRA", "DEN", 2, 1, 4, 10),
    ("2022-11-30", "AUS", "DEN", 1, 0, 38, 10),
    ("2022-11-30", "TUN", "FRA", 1, 0, 30, 4),
    # E 组
    ("2022-11-23", "GER", "JPN", 1, 2, 11, 24),
    ("2022-11-23", "ESP", "CRC", 7, 0, 7, 31),
    ("2022-11-27", "JPN", "CRC", 0, 1, 24, 31),
    ("2022-11-27", "ESP", "GER", 1, 1, 7, 11),
    ("2022-12-01", "JPN", "ESP", 2, 1, 24, 7),
    ("2022-12-01", "CRC", "GER", 2, 4, 31, 11),
    # F 组
    ("2022-11-23", "MAR", "CRO", 0, 0, 22, 12),
    ("2022-11-23", "BEL", "CAN", 1, 0, 2, 41),
    ("2022-11-27", "BEL", "MAR", 0, 2, 2, 22),
    ("2022-11-27", "CRO", "CAN", 4, 1, 12, 41),
    ("2022-12-01", "CRO", "BEL", 0, 0, 12, 2),
    ("2022-12-01", "CAN", "MAR", 1, 2, 41, 22),
    # G 组
    ("2022-11-24", "BRA", "SRB", 2, 0, 1, 21),
    ("2022-11-24", "SUI", "CMR", 1, 0, 15, 43),
    ("2022-11-28", "CMR", "SRB", 3, 3, 43, 21),
    ("2022-11-28", "BRA", "SUI", 1, 0, 1, 15),
    ("2022-12-02", "CMR", "BRA", 1, 0, 43, 1),
    ("2022-12-02", "SRB", "SUI", 2, 3, 21, 15),
    # H 组
    ("2022-11-24", "URU", "KOR", 0, 0, 14, 28),
    ("2022-11-24", "POR", "GHA", 3, 2, 9, 61),
    ("2022-11-28", "KOR", "GHA", 2, 3, 28, 61),
    ("2022-11-28", "POR", "URU", 2, 0, 9, 14),
    ("2022-12-02", "KOR", "POR", 2, 1, 28, 9),
    ("2022-12-02", "GHA", "URU", 0, 2, 61, 14),
]

ALL_MATCHES = [
    ("2014", WC2014_GROUP),
    ("2018", WC2018_GROUP),
    ("2022", WC2022_GROUP),
]


# ============================================================
# 比赛时间映射（简化：用比赛当地时间决定时辰）
# ============================================================

MATCH_HOURS_2014 = [
    17, 13, 16, 19, 17, 17,  # A组
    13, 16, 13, 16, 13, 13,  # B组
    13, 16, 13, 16, 17, 17,  # C组
    13, 16, 13, 16, 13, 13,  # D组
    13, 16, 13, 16, 17, 17,  # E组
    13, 16, 13, 16, 17, 17,  # F组
    13, 16, 16, 13, 13, 17,  # G组
    13, 16, 13, 16, 17, 17,  # H组
]

MATCH_HOURS_2018 = [
    18, 17, 20, 17, 17, 17,  # A组
    18, 18, 20, 20, 17, 17,  # B组
    18, 18, 20, 20, 17, 17,  # C组
    16, 16, 20, 20, 17, 17,  # D组
    17, 20, 17, 17, 17, 17,  # E组
    17, 17, 20, 20, 17, 17,  # F组
    17, 19, 17, 19, 16, 16,  # G组
    16, 17, 20, 20, 17, 17,  # H组
]

MATCH_HOURS_2022 = [
    19, 19, 16, 19, 18, 18,  # A组
    16, 16, 16, 16, 18, 18,  # B组
    19, 19, 16, 16, 18, 18,  # C组
    19, 19, 16, 16, 18, 18,  # D组
    18, 18, 18, 16, 18, 18,  # E组
    19, 19, 19, 19, 18, 18,  # F组
    19, 19, 18, 16, 18, 18,  # G组
    19, 19, 16, 16, 18, 18,  # H组
]


def get_match_hour(year: str, match_index: int) -> int:
    """获取比赛小时数"""
    if year == "2014":
        return MATCH_HOURS_2014[match_index] if match_index < len(MATCH_HOURS_2014) else 17
    elif year == "2018":
        return MATCH_HOURS_2018[match_index] if match_index < len(MATCH_HOURS_2018) else 17
    else:
        return MATCH_HOURS_2022[match_index] if match_index < len(MATCH_HOURS_2022) else 17


def actual_result(score_a: int, score_b: int) -> str:
    """实际结果：H/D/A"""
    if score_a > score_b:
        return "H"
    elif score_a < score_b:
        return "A"
    else:
        return "D"


# ============================================================
# 回测主逻辑
# ============================================================

def run_backtest(verbose: bool = False):
    total = 0
    correct = 0
    correct_2026 = 0
    total_2026 = 0
    
    results_by_year = {"2014": {"total": 0, "correct": 0},
                       "2018": {"total": 0, "correct": 0},
                       "2022": {"total": 0, "correct": 0},
                       "2026": {"total": 0, "correct": 0}}
    
    # 2026 比赛（用于跟model.py对比）
    matches_2026 = [
        ("2026-06-11", "MEX", "RSA", 2, 0, 15, 61),
        ("2026-06-11", "KOR", "CZE", 2, 1, 22, 44),
        ("2026-06-12", "CAN", "BIH", None, None, 27, 71),
        ("2026-06-12", "USA", "PAR", None, None, 14, 39),
    ]
    hours_2026 = [17, 10, 15, 18]
    
    if verbose:
        print(f"\n{'='*60}")
        print(f"  📊 奇门遁甲回测报告")
        print(f"  {'='*60}")
    
    # 回测历史
    for year, matches in ALL_MATCHES:
        for i, match in enumerate(matches):
            date_str, home, away, g_h, g_a, rank_h, rank_a = match
            
            year_num, month, day = map(int, date_str.split("-"))
            hour = get_match_hour(year, i)
            
            result = predict_match(home, away, year_num, month, day, hour)
            pred = result["prediction"]
            actual = actual_result(g_h, g_a)
            
            correct_bool = (pred == actual)
            if correct_bool:
                correct += 1
            total += 1
            
            results_by_year[year]["total"] += 1
            if correct_bool:
                results_by_year[year]["correct"] += 1
            
            if verbose:
                label = {"H": f"{home}胜", "D": "平局", "A": f"{away}胜"}
                icon = "✅" if correct_bool else "❌"
                print(f"  {icon} {date_str} {home} {g_h}-{g_a} {away:>4}  "
                      f"| 奇门:{label[pred]:>6} 实际:{label[actual]:>6}")
    
    # 2026 比赛（赛前预测，不含最终比分）
    for i, match in enumerate(matches_2026):
        date_str, home, away, g_h, g_a, _, _ = match
        year_num, month, day = map(int, date_str.split("-"))
        hour = hours_2026[i]
        
        result = predict_match(home, away, year_num, month, day, hour)
        pred = result["prediction"]
        
        total_2026 += 1
        results_by_year["2026"]["total"] += 1
        
        if g_h is not None:
            actual = actual_result(g_h, g_a)
            correct_bool = (pred == actual)
            if correct_bool:
                correct_2026 += 1
                results_by_year["2026"]["correct"] += 1
            icon = "✅" if correct_bool else "❌"
        else:
            icon = "🔮"
        
        if verbose:
            label = {"H": f"{home}胜", "D": "平局", "A": f"{away}胜"}
            print(f"  {icon} {date_str} {home} vs {away:>4}  | 奇门预测:{label[pred]:>6}")
    
    # 输出报告
    print(f"\n  {'='*60}")
    print(f"  📈 回测统计")
    print(f"  {'='*60}")
    print(f"")
    
    for year in ["2014", "2018", "2022"]:
        r = results_by_year[year]
        acc = r["correct"] / r["total"] * 100 if r["total"] > 0 else 0
        print(f"  {year}世界杯:  {r['correct']:>3}/{r['total']:>3}  {acc:>5.1f}%")
    
    all_total = sum(r["total"] for y, r in results_by_year.items() if y != "2026")
    all_correct = sum(r["correct"] for y, r in results_by_year.items() if y != "2026")
    all_acc = all_correct / all_total * 100 if all_total > 0 else 0
    print(f"  {'─'*30}")
    print(f"  三届合计:  {all_correct:>3}/{all_total:>3}  {all_acc:>5.1f}%")
    print(f"")
    
    # 2026 已完赛
    if total_2026 > 0:
        r26 = results_by_year["2026"]
        acc26 = r26["correct"] / r26["total"] * 100 if r26["total"] > 0 else 0
        print(f"  2026(进行中): {r26['correct']}/{r26['total']} {acc26:.0f}%")
    
    print(f"")
    print(f"  📊 与 Poisson 模型对比:")
    print(f"  Poisson 模型: 57.7% (144场)")
    print(f"  奇门遁甲:     {all_acc:.1f}% ({all_total}场)")
    diff = all_acc - 57.7
    print(f"  差异:         {diff:+.1f}%")
    if all_acc > 57.7:
        print(f"  🎯 奇门遁甲在此回测中优于 Poisson 模型!")
    elif all_acc < 57.7:
        print(f"  ⚠️  奇门遁甲在此回测中不如 Poisson 模型")
    else:
        print(f"  两者持平")
    
    return all_acc


if __name__ == "__main__":
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    run_backtest(verbose)
