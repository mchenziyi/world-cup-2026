#!/usr/bin/env python3
"""
🖐️ 小六壬预测引擎 v1.0
=====================================
六掌诀占卜 + 足球比赛胜负预测

掌诀：
  0: 大安 (吉)  1: 留连 (凶)  2: 速喜 (吉)
  3: 赤口 (凶)  4: 小吉 (吉)  5: 空亡 (大凶)

用法:
  python3 tools/xiaoliuren.py --match KOR-CZE --date 2026-06-11 --hour 17
  python3 tools/xiaoliuren.py --all --date 2026-06-11
"""

import sys
import argparse
from typing import Dict, Tuple, Optional, List

# ============================================================
# 1. 基础数据
# ============================================================

# 六掌诀（索引0-5）
ZHANG_JUE = ["大安", "留连", "速喜", "赤口", "小吉", "空亡"]
ZHANG_JUE_ZHAN = {
    "大安": "身不动时，五行属木，方位东方。主平安稳定，吉。",
    "留连": "卒未归时，五行属水，方位南方。主事难成，凶。",
    "速喜": "人即至时，五行属火，方位南方。主喜事来临，吉。",
    "赤口": "官事凶时，五行属金，方位西方。主口舌是非，凶。",
    "小吉": "人来喜时，五行属木，方位东方。主凡事可求，吉。",
    "空亡": "音信稀时，五行属土，方位中央。主事不长久，大凶。",
}

ZHANG_JUE_JI = {"大安": 1, "留连": -1, "速喜": 1, "赤口": -1, "小吉": 1, "空亡": -2}

# 天干地支（与qimen.py一致）
TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
DI_ZHI   = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# ============================================================
# 2. 农历推算
# ============================================================

# 各年正月初一的公历日期（2000-2030）
# 格式: {年份: (月, 日)}
CHUN_JIE = {
    2000: (2, 5), 2001: (1, 24), 2002: (2, 12), 2003: (2, 1),
    2004: (1, 22), 2005: (2, 9), 2006: (1, 29), 2007: (2, 18),
    2008: (2, 7), 2009: (1, 26), 2010: (2, 14), 2011: (2, 3),
    2012: (1, 23), 2013: (2, 10), 2014: (1, 31), 2015: (2, 19),
    2016: (2, 8), 2017: (1, 28), 2018: (2, 16), 2019: (2, 5),
    2020: (1, 25), 2021: (2, 12), 2022: (2, 1), 2023: (1, 22),
    2024: (2, 10), 2025: (1, 29), 2026: (2, 17), 2027: (2, 6),
    2028: (1, 26), 2029: (2, 13), 2030: (2, 3),
}

# 各农历月的天数（近似，用于粗略推算）
LUNAR_MONTH_DAYS = [29, 30, 29, 30, 29, 30, 29, 30, 29, 30, 29, 30]

# 各年每月大小月（1=30天, 0=29天）和闰月
# 简化：仅包含2014-2026年
LUNAR_YEARS = {
    # (30天月bitmask, 闰月号, 闰月30天?)
    2014: (0x0A59, 9, False),   # 2014年 九月闰
    2015: (0x0A5D, 0, False),
    2016: (0x0D5A, 0, False),
    2017: (0x0ADA, 6, True),    # 2017年 六月闰30天
    2018: (0x0A5D, 0, False),
    2019: (0x0D5A, 0, False),
    2020: (0x0ADA, 4, False),   # 2020年 四月闰
    2021: (0x0A5D, 0, False),
    2022: (0x0A5A, 0, False),
    2023: (0x0ADA, 2, False),   # 2023年 二月闰
    2024: (0x0D5A, 0, False),
    2025: (0x0ADA, 6, True),    # 2025年 六月闰
    2026: (0x0A5D, 0, False),
}


def days_in_month(month: int, leap: bool, year_data) -> int:
    """返回农历月天数"""
    mask, leap_month, leap_30 = year_data
    if leap and month == abs(leap_month):
        return 30 if leap_30 else 29
    # 从bitmask判断
    return 30 if (mask >> (month - 1)) & 1 else 29


def solar_to_lunar(year: int, month: int, day: int) -> Tuple[int, int, bool]:
    """公历→农历 (月, 日, 是否闰月)"""
    if year not in CHUN_JIE:
        # fallback：直接用公历月日作为农历
        return (month, day, False)
    
    cj_month, cj_day = CHUN_JIE[year]
    
    # 计算距离正月初一的天数
    from datetime import date as dt_date
    target = dt_date(year, month, day)
    new_year = dt_date(year, cj_month, cj_day)
    delta = (target - new_year).days
    
    if delta < 0:
        # 在春节前，属于上一年的农历十二月
        return (12, 31 + delta, False)  # delta可能是负数
    
    # 逐月减天数
    year_data = LUNAR_YEARS.get(year, (0x0A5A, 0, False))
    lunar_month = 1
    remaining = delta
    
    for m in range(1, 13):
        leap_m = abs(year_data[1])
        has_leap = year_data[1] != 0
        
        # 当前月天数
        md = days_in_month(m, False, year_data)
        if remaining < md:
            return (m, remaining + 1, False)
        remaining -= md
        
        # 如果有闰月且是闰月后
        if has_leap and m == leap_m and year_data[1] > 0:
            lmd = 30 if year_data[2] else 29
            if remaining < lmd:
                return (m, remaining + 1, True)
            remaining -= lmd
    
    # 超出范围，到下一年的正月
    return (1, remaining + 1, False)


def shichen(hour: int) -> int:
    """时支索引：时辰→地支(0-11)"""
    if 23 <= hour <= 24 or 0 <= hour <= 0:
        return 0  # 子
    elif 1 <= hour <= 2:
        return 1  # 丑
    elif 3 <= hour <= 4:
        return 2  # 寅
    elif 5 <= hour <= 6:
        return 3  # 卯
    elif 7 <= hour <= 8:
        return 4  # 辰
    elif 9 <= hour <= 10:
        return 5  # 巳
    elif 11 <= hour <= 12:
        return 6  # 午
    elif 13 <= hour <= 14:
        return 7  # 未
    elif 15 <= hour <= 16:
        return 8  # 申
    elif 17 <= hour <= 18:
        return 9  # 酉
    elif 19 <= hour <= 20:
        return 10  # 戌
    else:
        return 11  # 亥


# ============================================================
# 3. 掌诀推算
# ============================================================

def calculate_palm(lunar_month: int, lunar_day: int, shichen_zhi: int) -> Tuple[int, str]:
    """小六壬推算核心
    1. 寅位(大安)起正月，顺数到农历月
    2. 月上起初一，顺数到农历日
    3. 日上起子时，顺数到时辰
    """
    # Step 1: 从大安(0)起正月
    pos1 = (0 + (lunar_month - 1)) % 6  # 第1步
    
    # Step 2: 从pos1起初一
    pos2 = (pos1 + (lunar_day - 1)) % 6  # 第2步
    
    # Step 3: 从pos2起子时
    pos3 = (pos2 + shichen_zhi) % 6  # 第3步
    
    return (pos3, ZHANG_JUE[pos3])


# ============================================================
# 4. 预测映射
# ============================================================

def predict_match(home_team: str, away_team: str,
                  year: int, month: int, day: int, hour: int) -> Dict:
    """小六壬预测比赛胜负"""
    # 农历推算
    lunar_month, lunar_day, is_leap = solar_to_lunar(year, month, day)
    
    # 时辰
    sc_zhi = shichen(hour)
    sc_name = DI_ZHI[sc_zhi]
    
    # 掌诀推算
    palm_idx, palm_name = calculate_palm(lunar_month, lunar_day, sc_zhi)
    
    # 吉凶得分
    ji_score = ZHANG_JUE_JI.get(palm_name, 0)
    
    # 映射到胜平负
    # 大安(0): 吉→主胜
    # 留连(1): 凶→平局/胶着
    # 速喜(2): 吉→客胜/快节奏
    # 赤口(3): 凶→平局/客队
    # 小吉(4): 吉→主胜/强队有利
    # 空亡(5): 大凶→冷门/客胜
    palm_map = {
        "大安": "H",   # 主队有利
        "留连": "D",   # 胶着
        "速喜": "A",   # 客队有利
        "赤口": "D",   # 口舌之争→平或客
        "小吉": "H",   # 凡事可求→主胜
        "空亡": "A",   # 大凶→冷门/客胜
    }
    
    prediction = palm_map.get(palm_name, "D")
    
    # 置信度
    if abs(ji_score) >= 2:
        confidence = "high"
    elif abs(ji_score) >= 1:
        confidence = "medium"
    else:
        confidence = "low"
    
    label_map = {"H": "主胜", "D": "平局", "A": "客胜"}
    
    return {
        "home_team": home_team,
        "away_team": away_team,
        "datetime": f"{year}-{month:02d}-{day:02d} {hour:02d}:00",
        "lunar_month": lunar_month,
        "lunar_day": lunar_day,
        "is_leap": is_leap,
        "shichen": sc_name,
        "shichen_idx": sc_zhi,
        "palm_idx": palm_idx,
        "palm_name": palm_name,
        "palm_zhan": ZHANG_JUE_ZHAN[palm_name],
        "ji_score": ji_score,
        "prediction": prediction,
        "prediction_label": label_map[prediction],
        "confidence": confidence,
    }


def format_prediction(result: Dict) -> str:
    """格式化输出"""
    label_map = {"H": f"{result['home_team']}胜",
                 "D": "平局",
                 "A": f"{result['away_team']}胜"}
    
    lines = []
    lines.append("=" * 50)
    lines.append(f"  🖐️ 小六壬预测：{result['home_team']} vs {result['away_team']}")
    lines.append("=" * 50)
    lines.append(f"  比赛时间：{result['datetime']}")
    lines.append(f"  农历：{result['lunar_month']}月{result['lunar_day']}日{'（闰）' if result['is_leap'] else ''}")
    lines.append(f"  时辰：{result['shichen']}时")
    lines.append(f"")
    palm = result['palm_name']
    lines.append(f"  🔮 掌诀：{palm}{' ✅吉' if result['ji_score']>0 else ' ❌凶' if result['ji_score']<0 else ' ➖平'}  (得分{result['ji_score']:+d})")
    lines.append(f"  判词：{result['palm_zhan']}")
    lines.append(f"")
    lines.append(f"  🏆 预测：{label_map[result['prediction']]}")
    lines.append(f"     置信度：{result['confidence']}")
    lines.append("=" * 50)
    return "\n".join(lines)


# ============================================================
# 5. CLI 接口
# ============================================================

# 所有比赛代码列表
ALL_TEAMS = [
    ("MEX", "RSA"), ("KOR", "CZE"), ("CAN", "BIH"), ("USA", "PAR"),
    ("BRA", "MAR"), ("SCO", "HAI"), ("AUS", "TUR"), ("QAT", "SUI"),
    ("CIV", "ECU"), ("GER", "CUW"), ("NED", "JPN"), ("SWE", "TUN"),
    ("KSA", "URU"), ("ESP", "CPV"), ("IRN", "NZL"), ("BEL", "EGY"),
    ("FRA", "SEN"), ("IRQ", "NOR"), ("ARG", "ALG"), ("AUT", "JOR"),
    ("GHA", "PAN"), ("ENG", "CRO"), ("POR", "COD"), ("UZB", "COL"),
]


def format_compact(result: Dict) -> str:
    label_map = {"H": f"{result['home_team']}胜",
                 "D": "平局",
                 "A": f"{result['away_team']}胜"}
    return f"  {result['home_team']} vs {result['away_team']:>4} → {label_map[result['prediction']]:>8}  ({result['palm_name']}, {result['confidence']})"


def main():
    parser = argparse.ArgumentParser(description="🖐️ 小六壬世界杯预测")
    parser.add_argument("--match", type=str, help="比赛代码, e.g. KOR-CZE")
    parser.add_argument("--date", type=str, default="2026-06-11", help="日期 YYYY-MM-DD")
    parser.add_argument("--hour", type=int, default=17, help="小时 (0-23)")
    parser.add_argument("--all", action="store_true", help="预测当天所有比赛")
    
    args = parser.parse_args()
    year, month, day = map(int, args.date.split("-"))
    
    if args.match:
        teams = args.match.split("-")
        if len(teams) != 2:
            print("错误：比赛格式应为 XXX-YYY")
            sys.exit(1)
        home, away = teams
        result = predict_match(home, away, year, month, day, args.hour)
        print(format_prediction(result))
    
    elif args.all:
        print(f"\n  🖐️ 小六壬预测 - {args.date}")
        print(f"  {'='*50}")
        for h, a in ALL_TEAMS:
            r = predict_match(h, a, year, month, day, args.hour)
            print(format_compact(r))
    
    else:
        print("请指定 --match XXX-YYY 或 --all")
        parser.print_help()


if __name__ == "__main__":
    main()
