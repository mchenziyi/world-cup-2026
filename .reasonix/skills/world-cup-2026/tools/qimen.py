#!/usr/bin/env python3
"""
🔮 奇门遁甲预测引擎 v1.0
=====================================
时家奇门排盘 + 足球比赛胜负预测

核心模块：
  1. 天干地支计算（干支纪年/月/日/时）
  2. 24节气判定 & 三元定局
  3. 排盘（地盘 → 天盘 → 八门 → 九星 → 八神）
  4. 胜负预测（宫位吉凶得分比较）

用法:
  python3 tools/qimen.py --match KOR-CZE --date 2026-06-11 --hour 17
  python3 tools/qimen.py --all --date 2026-06-11  # 全部当天比赛
"""

import math
import sys
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional

# ============================================================
# 1. 天干地支 基础数据
# ============================================================

TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
DI_ZHI   = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

SHENG_XIAO = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]

# 24节气名称（立春为第0个，与太阳黄经 315° 对应）
JIE_QI_NAMES = [
    "立春", "雨水", "惊蛰", "春分", "清明", "谷雨",
    "立夏", "小满", "芒种", "夏至", "小暑", "大暑",
    "立秋", "处暑", "白露", "秋分", "寒露", "霜降",
    "立冬", "小雪", "大雪", "冬至", "小寒", "大寒"
]

# 节气对应太阳黄经（每15°一个）
JIE_QI_LONGITUDE = [315, 330, 345, 0, 15, 30, 45, 60, 75, 90, 105, 120,
                    135, 150, 165, 180, 195, 210, 225, 240, 255, 270, 285, 300]

# -----------------------------------------------------------
# 奇门用局表
# 每个节气3个数字：上元局数、中元局数、下元局数
# 阳遁（冬至→芒种）: + 号
# 阴遁（夏至→大雪）: - 号
# -----------------------------------------------------------
# 格式: (节气索引, 上/中/下三元局数, 阳遁=True/阴遁=False)
# 节气索引: 0=立春, 1=雨水, ..., 23=大寒

# 冬至到芒种为阳遁，夏至到大雪为阴遁
# 奇门用局表（经典）
# 阳遁:
#   冬至 174, 小寒 285, 大寒 396
#   立春 852, 雨水 963, 惊蛰 174
#   春分 396, 清明 417, 谷雨 528
#   立夏 639, 小满 528, 芒种 639
# 阴遁:
#   夏至 936, 小暑 825, 大暑 714
#   立秋 258, 处暑 147, 白露 936
#   秋分 714, 寒露 693, 霜降 582
#   立冬 471, 小雪 582, 大雪 471

# 节气 → (阳遁/阴遁, [上元局, 中元局, 下元局])
# 从冬至(索引21)开始排比较自然，但我们用standard名称索引
JIE_QI_JU = {
    # 索引从冬至开始（太阳黄经270°）
    21: (True,  [1, 7, 4]),    # 冬至 阳遁 174
    22: (True,  [2, 8, 5]),    # 小寒 阳遁 285
    23: (True,  [3, 9, 6]),    # 大寒 阳遁 396
    0:  (True,  [8, 5, 2]),    # 立春 阳遁 852
    1:  (True,  [9, 6, 3]),    # 雨水 阳遁 963
    2:  (True,  [1, 7, 4]),    # 惊蛰 阳遁 174
    3:  (True,  [3, 9, 6]),    # 春分 阳遁 396
    4:  (True,  [4, 1, 7]),    # 清明 阳遁 417
    5:  (True,  [5, 2, 8]),    # 谷雨 阳遁 528
    6:  (True,  [6, 3, 9]),    # 立夏 阳遁 639
    7:  (True,  [5, 2, 8]),    # 小满 阳遁 528
    8:  (True,  [6, 3, 9]),    # 芒种 阳遁 639
    9:  (False, [9, 3, 6]),    # 夏至 阴遁 936
    10: (False, [8, 2, 5]),    # 小暑 阴遁 825
    11: (False, [7, 1, 4]),    # 大暑 阴遁 714
    12: (False, [2, 5, 8]),    # 立秋 阴遁 258
    13: (False, [1, 4, 7]),    # 处暑 阴遁 147
    14: (False, [9, 3, 6]),    # 白露 阴遁 936
    15: (False, [7, 1, 4]),    # 秋分 阴遁 714
    16: (False, [6, 9, 3]),    # 寒露 阴遁 693
    17: (False, [5, 8, 2]),    # 霜降 阴遁 582
    18: (False, [4, 7, 1]),    # 立冬 阴遁 471
    19: (False, [5, 8, 2]),    # 小雪 阴遁 582
    20: (False, [4, 7, 1]),    # 大雪 阴遁 471
}

# 八门：休死伤杜开惊生景 (对应后天八卦)
# 坎1休, 坤2死, 震3伤, 巽4杜, 中5-, 乾6开, 兑7惊, 艮8生, 离9景
BA_MEN = ["休", "死", "伤", "杜", "", "开", "惊", "生", "景"]
BA_MEN_JI = {"开": 1, "休": 1, "生": 1, "死": -1, "惊": -1, "伤": -1, "杜": 0, "景": 0}

# 九星：天蓬1 天芮2 天冲3 天辅4 天禽5 天心6 天柱7 天任8 天英9
JIU_XING = ["天蓬", "天芮", "天冲", "天辅", "天禽", "天心", "天柱", "天任", "天英"]
JIU_XING_JI = {"天辅": 1, "天心": 1, "天禽": 1, "天任": 0, "天冲": 0,
               "天蓬": -1, "天芮": -1, "天柱": -1, "天英": -1}

# 八神：值符 腾蛇 太阴 六合 白虎 玄武 九地 九天
BA_SHEN = ["值符", "腾蛇", "太阴", "六合", "白虎", "玄武", "九地", "九天"]
BA_SHEN_JI = {"值符": 1, "太阴": 1, "六合": 1, "九天": 1,
              "腾蛇": -1, "白虎": -1, "玄武": -1, "九地": 0}

# 后天八卦九宫数
HOU_TIAN = [1, 2, 3, 4, 5, 6, 7, 8, 9]
# 洛书九宫：戴九履一，左三右七，二四为肩，六八为足
# 4 9 2
# 3 5 7
# 8 1 6
LUO_SHU = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]

# 后天八卦方位（宫号→方位）
GONG_WEI = {1: "北", 2: "西南", 3: "东", 4: "东南", 5: "中",
            6: "西北", 7: "西", 8: "东北", 9: "南"}

# 五行：宫号→五行
GONG_WU_XING = {1: "水", 2: "土", 3: "木", 4: "木", 5: "土",
                6: "金", 7: "金", 8: "土", 9: "火"}

WU_XING_SHENG = {"金": ["土"], "木": ["水"], "水": ["金"],
                 "火": ["木"], "土": ["火"]}
WU_XING_KE = {"金": ["火"], "木": ["金"], "水": ["土"],
              "火": ["水"], "土": ["木"]}

TEAM_TEAM_GAN = {
    "KOR": "壬", "CZE": "丙", "MEX": "戊", "RSA": "癸",
    "CAN": "甲", "BIH": "庚", "USA": "丁", "PAR": "己",
    "BRA": "丙", "MAR": "壬", "HAI": "癸", "SCO": "戊",
    "AUS": "辛", "TUR": "乙", "QAT": "己", "SUI": "丁",
    "CIV": "庚", "ECU": "壬", "GER": "甲", "CUW": "丙",
    "NED": "丁", "JPN": "辛", "SWE": "乙", "TUN": "己",
    "KSA": "戊", "URU": "癸", "ESP": "庚", "CPV": "壬",
    "IRN": "辛", "NZL": "乙", "BEL": "甲", "EGY": "丙",
    "FRA": "己", "SEN": "丁", "IRQ": "甲", "NOR": "癸",
    "ARG": "戊", "ALG": "辛", "AUT": "乙", "JOR": "壬",
    "GHA": "丙", "PAN": "庚", "ENG": "丁", "CRO": "癸",
    "POR": "庚", "COD": "甲", "UZB": "壬", "COL": "丙",
}


# ============================================================
# 2. 天文计算
# ============================================================

def jd_from_ymd(year: int, month: int, day: int) -> float:
    """公历→儒略日"""
    if month <= 2:
        year -= 1
        month += 12
    A = int(year / 100)
    B = 2 - A + int(A / 4)
    jd = int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + B - 1524.5
    return jd


def calc_solar_longitude(jd: float) -> float:
    """计算太阳黄经 (简化VSOP87)"""
    T = (jd - 2451545.0) / 36525.0
    # 太阳平黄经
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    # 太阳中心
    M = 357.52911 + 35999.05029 * T - 0.0001537 * T * T
    # 地心
    C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(math.radians(M))
    C += (0.019993 - 0.000101 * T) * math.sin(math.radians(2 * M))
    C += 0.000289 * math.sin(math.radians(3 * M))
    # 真黄经
    sun_lon = L0 + C
    return sun_lon % 360


def get_solar_term_idx(year: int, month: int, day: int) -> int:
    """返回当天对应的节气索引 (0-23)
    判断规则：找到当天之前最近的节气
    简化方法：计算太阳黄经，看落在哪个15°区间
    """
    jd = jd_from_ymd(year, month, day)
    lon = calc_solar_longitude(jd)
    # 黄经 315°=立春, 每15°一个节气
    # 把lon映射到以立春(315)为起点的24节气
    # 节气索引 = floor((lon - 315 + 360) % 360 / 15)
    idx = int(((lon - 315 + 360) % 360) / 15) % 24
    return idx


def year_ganzhi(year: int) -> Tuple[int, int]:
    """年干支：返回(天干索引, 地支索引)"""
    gan = (year - 4) % 10
    zhi = (year - 4) % 12
    return (gan, zhi)


def month_ganzhi(year: int, solar_term_idx: int) -> Tuple[int, int]:
    """月干支：以节气划分月界
    正月立春=寅, 二月惊蛰=卯, ...
    年干→月干:
    甲己→丙寅, 乙庚→戊寅, 丙辛→庚寅,
    丁壬→壬寅, 戊癸→甲寅
    """
    # 节气索引 0=立春→正月=寅(2), 2=惊蛰→二月=卯(3), ...
    month_zhi = (solar_term_idx // 2 + 2) % 12  # 立春→寅=2, 惊蛰→卯=3, ...
    
    year_gan = year_ganzhi(year)[0]
    # 年干→月干起算
    month_gan_start = {0: 2, 1: 4, 2: 6, 3: 8, 4: 0, 5: 2, 6: 4, 7: 6, 8: 8, 9: 0}
    month_gan = (month_gan_start[year_gan] + solar_term_idx // 2) % 10
    
    return (month_gan, month_zhi)


def day_ganzhi(year: int, month: int, day: int) -> Tuple[int, int]:
    """日干支：使用儒略日推算
    基准点：2000-01-01 = 甲子日(0,0)
    2000-01-01的儒略日 = 2451545.0
    """
    jd = jd_from_ymd(year, month, day)
    # 2000-01-01 是甲子日
    base_jd = jd_from_ymd(2000, 1, 1)
    offset = int(jd - base_jd)
    gan = (offset + 0) % 10  # 2000-01-01 = 甲(0)
    zhi = (offset + 0) % 12  # 2000-01-01 = 子(0)
    return (gan, zhi)


def shichen_ganzhi(day_gan: int, hour: int) -> Tuple[int, int]:
    """时干支：日干起时
    时支：23-1=子, 1-3=丑, 3-5=寅, ..., 21-23=亥
    时干：甲己→甲子, 乙庚→丙子, 丙辛→戊子, 丁壬→庚子, 戊癸→壬子
    """
    # 时支
    shichen_zhi = ((hour + 1) // 2) % 12
    
    # 日干→时干起算
    # 甲己日→甲子时(0), 乙庚日→丙子时(2),
    # 丙辛日→戊子时(4), 丁壬日→庚子时(6), 戊癸日→壬子时(8)
    start_gan = {0: 0, 1: 2, 2: 4, 3: 6, 4: 8, 5: 0, 6: 2, 7: 4, 8: 6, 9: 8}
    shichen_gan = (start_gan[day_gan] + shichen_zhi) % 10
    
    return (shichen_gan, shichen_zhi)


def yuan_type_from_day(day_zhi: int) -> int:
    """三元：上/中/下
    子午卯酉(0,6,3,9) → 上元(0)
    寅申巳亥(2,8,5,11) → 中元(1)
    辰戌丑未(4,10,1,7) → 下元(2)
    """
    map_ = {0: 0, 6: 0, 3: 0, 9: 0,
            2: 1, 8: 1, 5: 1, 11: 1,
            4: 2, 10: 2, 1: 2, 7: 2}
    return map_[day_zhi]


# ============================================================
# 3. 排盘核心
# ============================================================

def get_ju_number(year: int, month: int, day: int) -> Tuple[int, bool]:
    """获取局数：(局数, 是阳遁=True/阴遁=False)"""
    st_idx = get_solar_term_idx(year, month, day)
    if st_idx not in JIE_QI_JU:
        # 容错
        return (1, True)
    
    is_yang, ju_list = JIE_QI_JU[st_idx]
    _, day_zhi = day_ganzhi(year, month, day)
    yuan = yuan_type_from_day(day_zhi)
    ju = ju_list[yuan]
    return (ju, is_yang)


def liu_yi_san_qi() -> List[str]:
    """六仪三奇顺序：戊己庚辛壬癸丁丙乙"""
    return ["戊", "己", "庚", "辛", "壬", "癸", "丁", "丙", "乙"]


def arrange_earth_plate(ju: int, is_yang: bool) -> Dict[int, str]:
    """排地盘
    阳遁：戊起局数宫，顺排六仪三奇（数字递增）
    阴遁：戊起局数宫，逆排六仪三奇（数字递减）
    """
    items = liu_yi_san_qi()
    plate = {}
    if is_yang:
        for i, item in enumerate(items):
            gong = (ju - 1 + i) % 9 + 1
            plate[gong] = item
    else:
        for i, item in enumerate(items):
            gong = (ju - 1 - i) % 9 + 1
            plate[gong] = item
    return plate


def tiangan_to_gong(gan: str, earth_plate: Dict[int, str]) -> Optional[int]:
    """天干在地盘中的宫位"""
    for g, g_val in earth_plate.items():
        if g_val == gan:
            return g
    return None


def arrange_heaven_plate(earth_plate: Dict[int, str],
                        hour_gan: int) -> Dict[int, str]:
    """排天盘
    时干在地盘的落宫对应值符星
    天盘六仪三奇随值符转
    """
    hour_gan_str = TIAN_GAN[hour_gan]
    # 时干在地盘的落宫
    hour_gan_gong = tiangan_to_gong(hour_gan_str, earth_plate)
    if hour_gan_gong is None:
        return earth_plate  # fallback
    
    # 值符所在宫的地盘天干
    zhi_fu_gan = earth_plate[hour_gan_gong]
    # 天盘：地盘以值符宫起始，顺排
    items = liu_yi_san_qi()
    # 找到zhi_fu_gan在items中的位置
    start_idx = items.index(zhi_fu_gan) if zhi_fu_gan in items else 0
    
    heaven_plate = {}
    if True:  # 天盘顺排
        for shift in range(9):
            gong = (hour_gan_gong - 1 + shift) % 9 + 1
            item_idx = (start_idx + shift) % len(items)
            heaven_plate[gong] = items[item_idx]
    
    return heaven_plate


def arrange_doors(ju: int, is_yang: bool, hour_zhi: int) -> Dict[int, str]:
    """排八门
    阳遁：休(坎1)→生(艮8)→伤(震3)→杜(巽4)→景(离9)→死(坤2)→惊(兑7)→开(乾6)
    阴遁：休(坎1)→开(乾6)→惊(兑7)→死(坤2)→景(离9)→杜(巽4)→伤(震3)→生(艮8)
    值使门随时间的时支运转
    """
    # 八门原始宫位（后天八卦）
    # 休(1) 死(2) 伤(3) 杜(4) 开(6) 惊(7) 生(8) 景(9)
    men_gong = {"休": 1, "死": 2, "伤": 3, "杜": 4,
                "开": 6, "惊": 7, "生": 8, "景": 9}
    
    # 八门顺序（阳遁顺行）
    men_order_yang = ["休", "生", "伤", "杜", "景", "死", "惊", "开"]
    # 阴遁逆行
    men_order_yin = ["休", "开", "惊", "死", "景", "杜", "伤", "生"]
    
    # 阳遁时：从休门所在的坎宫(1)起
    # 值使门（休门）在冬至/夏至局数宫起，随时候转
    # 简化：用局数来计算值使起始宫
    if is_yang:
        # 阳遁：值使从局数宫起，顺行
        start_gong = ju
        order = men_order_yang
        start_idx = 0
        # 休门在坎1宫，局数宫 = 休门起始位置
        shift = (start_gong - 1) % 8
    else:
        # 阴遁：值使从局数宫起，逆行
        start_gong = ju
        order = men_order_yin
        shift = (start_gong - 1) % 8
    
    # 时支决定值使门的落宫
    if is_yang:
        # 阳遁：值使随顺转
        valet_gong = (start_gong - 1 + hour_zhi) % 9 + 1
    else:
        # 阴遁：值使逆转
        valet_gong = (start_gong - 1 - hour_zhi) % 9 + 1
    if valet_gong == 0:
        valet_gong = 9
    
    # 排八门（以值使所在宫为起点）
    result = {}
    valet_idx = 0  # 休门在order中索引0
    for i in range(8):
        if is_yang:
            gong = (valet_gong - 1 + i) % 9 + 1
        else:
            gong = (valet_gong - 1 - i) % 9 + 1
        if gong == 0:
            gong = 9
        men_idx = (valet_idx + i) % 8
        result[gong] = order[men_idx]
    
    result[5] = ""  # 中宫无门
    return result


def arrange_stars(ju: int, is_yang: bool, hour_gan: int,
                  earth_plate: Dict[int, str]) -> Dict[int, str]:
    """排九星
    天蓬值符(坎1)随天盘时干转
    阳顺阴逆
    """
    hour_gan_str = TIAN_GAN[hour_gan]
    valet_gong = tiangan_to_gong(hour_gan_str, earth_plate)
    if valet_gong is None:
        valet_gong = ju
    
    # 九星顺序（天蓬起坎1开始，阳顺阴逆）
    star_order = ["天蓬", "天芮", "天冲", "天辅", "天禽", "天心", "天柱", "天任", "天英"]
    # 值符星=天蓬
    result = {}
    if is_yang:
        for i in range(9):
            gong = (valet_gong - 1 + i) % 9 + 1
            result[gong] = star_order[i]
    else:
        for i in range(9):
            gong = (valet_gong - 1 - i) % 9 + 1
            if gong == 0:
                gong = 9
            result[gong] = star_order[i]
    return result


def arrange_deities(valet_gong: int, is_yang: bool) -> Dict[int, str]:
    """排八神
    值符起值符宫，阳顺阴逆
    """
    result = {}
    if is_yang:
        for i in range(8):
            gong = (valet_gong - 1 + i) % 9 + 1
            if gong == 0:
                gong = 9
            if gong == 5:
                continue  # 中宫无神
            result[gong] = BA_SHEN[i]
    else:
        for i in range(8):
            gong = (valet_gong - 1 - i) % 9 + 1
            if gong == 0:
                gong = 9
            if gong == 5:
                continue
            result[gong] = BA_SHEN[i]
    return result


def full_plate(year: int, month: int, day: int, hour: int) -> Dict:
    """完整排盘"""
    # 1. 年干支
    y_gan, y_zhi = year_ganzhi(year)
    
    # 2. 节气索引 & 月干支
    st_idx = get_solar_term_idx(year, month, day)
    m_gan, m_zhi = month_ganzhi(year, st_idx)
    jieqi_name = JIE_QI_NAMES[st_idx]
    
    # 3. 日干支
    d_gan, d_zhi = day_ganzhi(year, month, day)
    
    # 4. 时干支
    s_gan, s_zhi = shichen_ganzhi(d_gan, hour)
    
    # 5. 局数
    ju, is_yang = get_ju_number(year, month, day)
    dun_type = "阳遁" if is_yang else "阴遁"
    
    # 6. 排盘
    earth = arrange_earth_plate(ju, is_yang)
    heaven = arrange_heaven_plate(earth, s_gan)
    doors = arrange_doors(ju, is_yang, s_zhi)
    stars = arrange_stars(ju, is_yang, s_gan, earth)
    
    # 值符宫（时干在地盘中的宫）
    valet_gong = tiangan_to_gong(TIAN_GAN[s_gan], earth)
    if valet_gong is None:
        valet_gong = ju
    deities = arrange_deities(valet_gong, is_yang)
    
    return {
        "year_ganzhi": (y_gan, y_zhi),
        "month_ganzhi": (m_gan, m_zhi),
        "day_ganzhi": (d_gan, d_zhi),
        "hour_ganzhi": (s_gan, s_zhi),
        "jieqi": jieqi_name,
        "st_idx": st_idx,
        "ju_num": ju,
        "dun_type": dun_type,
        "is_yang": is_yang,
        "earth": earth,
        "heaven": heaven,
        "doors": doors,
        "stars": stars,
        "deities": deities,
        "valet_gong": valet_gong,
    }


# ============================================================
# 4. 排名 → 天干映射
# ============================================================

def team_to_gan(team_code: str) -> str:
    """球队代码→天干（根据球队特征）"""
    if team_code in TEAM_TEAM_GAN:
        return TEAM_TEAM_GAN[team_code]
    # fallback：用球队代码的哈希
    idx = sum(ord(c) for c in team_code) % 10
    return TIAN_GAN[idx]


# ============================================================
# 5. 预测逻辑
# ============================================================

def gong_score(gong: int, plate: Dict) -> int:
    """计算一宫的吉凶得分"""
    score = 0
    
    # 八门
    if gong in plate["doors"]:
        men = plate["doors"][gong]
        if men in BA_MEN_JI:
            score += BA_MEN_JI[men]
    
    # 九星
    if gong in plate["stars"]:
        star = plate["stars"][gong]
        if star in JIU_XING_JI:
            score += JIU_XING_JI[star]
    
    # 八神
    if gong in plate["deities"]:
        deity = plate["deities"][gong]
        if deity in BA_SHEN_JI:
            score += BA_SHEN_JI[deity]
    
    return score


def predict_match(home_team: str, away_team: str,
                  year: int, month: int, day: int, hour: int) -> Dict:
    """预测比赛胜负
    奇门用神选取（改进版 v2）：
    1. 主队→球队专属天干在地盘的落宫
    2. 客队→球队专属天干在地盘的落宫
    3. 比较两宫的吉凶得分 + 五行生克
    4. 生克加权 + 宫位旺衰综合判断
    
    同时参考值符宫(最强方)与值使宫(动向)做辅助验证
    """
    plate = full_plate(year, month, day, hour)
    
    # 使用球队专属天干映射（每队有唯一的五行特征）
    home_gan_str = team_to_gan(home_team)
    away_gan_str = team_to_gan(away_team)
    
    # 球队天干在地盘中的落宫
    home_gong = tiangan_to_gong(home_gan_str, plate["earth"])
    away_gong = tiangan_to_gong(away_gan_str, plate["earth"])
    
    # 如果在盘外，用地盘其他信息推断
    if home_gong is None:
        # 用日干落宫作为主队参考
        d_gan = plate["day_ganzhi"][0]
        home_gong = tiangan_to_gong(TIAN_GAN[d_gan], plate["earth"])
    if away_gong is None:
        # 用时干落宫作为客队参考
        s_gan = plate["hour_ganzhi"][0]
        away_gong = tiangan_to_gong(TIAN_GAN[s_gan], plate["earth"])
    
    if home_gong is None:
        home_gong = 1
    if away_gong is None:
        away_gong = 9
    
    # 两宫得分
    home_score = gong_score(home_gong, plate)
    away_score = gong_score(away_gong, plate)
    
    home_wuxing = GONG_WU_XING.get(home_gong, "土")
    away_wuxing = GONG_WU_XING.get(away_gong, "土")
    
    # 五行生克（更精细的加权）
    sheng_ke = 0
    # 相生：生的一方愿意付出，有利于被生方
    if away_wuxing in WU_XING_SHENG and home_wuxing in WU_XING_SHENG[away_wuxing]:
        sheng_ke = 2  # 客生主 → 主有利
    elif home_wuxing in WU_XING_SHENG and away_wuxing in WU_XING_SHENG[home_wuxing]:
        sheng_ke = -1  # 主生客 → 客有利（主消耗）
    # 相克：克的一方有压制力
    if away_wuxing in WU_XING_KE and home_wuxing in WU_XING_KE[away_wuxing]:
        sheng_ke = -2  # 客克主 → 客有利
    elif home_wuxing in WU_XING_KE and away_wuxing in WU_XING_KE[home_wuxing]:
        sheng_ke = 2  # 主克客 → 主有利
    
    # 综合得分（吉凶分 + 生克加权 + 宫位基础分）
    # 宫位基础分：1/8宫为土(旺), 3/4为木(旺), 9为火(旺)
    gong_base = {1: 0, 2: 1, 3: 1, 4: 0, 5: 0, 6: 1, 7: 0, 8: 1, 9: 1}
    home_total = home_score + sheng_ke + gong_base.get(home_gong, 0)
    away_total = away_score - sheng_ke + gong_base.get(away_gong, 0)
    
    score_diff = home_total - away_total
    
    # 判定（调整阈值，减少平局输出）
    if abs(score_diff) <= 1:
        result = "D"
        confidence = "low"
    elif score_diff > 0:
        result = "H"
        confidence = "medium"
    else:
        result = "A"
        confidence = "medium"
    
    return {
        "home_team": home_team,
        "away_team": away_team,
        "datetime": f"{year}-{month:02d}-{day:02d} {hour:02d}:00",
        "plate": plate,
        "home_gan_str": home_gan_str,
        "away_gan_str": away_gan_str,
        "home_gong": home_gong,
        "away_gong": away_gong,
        "home_score": home_score,
        "away_score": away_score,
        "home_wuxing": home_wuxing,
        "away_wuxing": away_wuxing,
        "sheng_ke": sheng_ke,
        "home_total": home_total,
        "away_total": away_total,
        "score_diff": score_diff,
        "prediction": result,
        "confidence": confidence,
    }


def format_plate(plate: Dict) -> str:
    """格式化排盘"""
    lines = []
    lines.append(f"┌─────────────────────────────────┐")
    lines.append(f"│  奇门遁甲排盘                    │")
    lines.append(f"│  局：{plate['dun_type']}{plate['ju_num']}局                  │")
    lines.append(f"│  时：{TIAN_GAN[plate['hour_ganzhi'][0]]}{DI_ZHI[plate['hour_ganzhi'][1]]}时           │")
    lines.append(f"│  日：{TIAN_GAN[plate['day_ganzhi'][0]]}{DI_ZHI[plate['day_ganzhi'][1]]}日           │")
    lines.append(f"│  节气：{plate['jieqi']}                    │")
    lines.append(f"└─────────────────────────────────┘")
    
    lines.append(f"\n  九宫盘（天盘/地盘/八门/九星/八神）：")
    
    # 洛书形式输出（9宫格）
    for row in range(3):
        gong_row = LUO_SHU[row]
        # 天盘+地盘
        tian_line = "  "
        di_line = "  "
        men_line = "  "
        star_line = "  "
        deity_line = "  "
        for gong in gong_row:
            t = plate["heaven"].get(gong, "　")
            d = plate["earth"].get(gong, "　")
            m = plate["doors"].get(gong, "　")
            s = plate["stars"].get(gong, "　")
            dy = plate["deities"].get(gong, "　")
            tian_line += f"天{t} "
            di_line += f"地{d} "
            men_line += f"{m}　" if len(m) == 1 else f"{m}"
            star_line += f"{s}　" if len(s) == 1 else f"{s}"
            deity_line += f"{dy}　" if len(dy) == 1 else f"{dy}"
            if gong != gong_row[-1]:
                tian_line += "│"
                di_line += "│"
                men_line += "│"
                star_line += "│"
                deity_line += "│"
        lines.append(tian_line)
        lines.append(di_line)
        lines.append(men_line)
        lines.append(star_line)
        lines.append(deity_line)
        if row < 2:
            lines.append("  " + "─" * 35)
    
    return "\n".join(lines)


def format_prediction(result: Dict) -> str:
    """格式化预测结果"""
    p = result["plate"]
    home_g = p.get("doors", {}).get(result["home_gong"], "无")
    away_g = p.get("doors", {}).get(result["away_gong"], "无")
    home_star = p.get("stars", {}).get(result["home_gong"], "无")
    away_star = p.get("stars", {}).get(result["away_gong"], "无")
    
    label = {"H": f"{result['home_team']}胜",
             "D": "平局",
             "A": f"{result['away_team']}胜"}
    
    hg = result.get("home_gan_str", "日")
    ag = result.get("away_gan_str", "时")
    
    lines = []
    lines.append("=" * 50)
    lines.append(f"  🔮 奇门遁甲预测：{result['home_team']} vs {result['away_team']}")
    lines.append("=" * 50)
    lines.append(f"  比赛时间：{result['datetime']}")
    lines.append(f"  排盘：{p['dun_type']}{p['ju_num']}局")
    lines.append(f"  时干：{TIAN_GAN[p['hour_ganzhi'][0]]}{DI_ZHI[p['hour_ganzhi'][1]]}")
    lines.append(f"")
    lines.append(f"  📍 主队({result['home_team']}) → 天干{hg}：{GONG_WEI.get(result['home_gong'],'?')}宫({result['home_gong']})")
    lines.append(f"     八门：{home_g}　九星：{home_star}")
    lines.append(f"     五行：{result['home_wuxing']}　吉凶分：{result['home_score']:+d}")
    lines.append(f"")
    lines.append(f"  📍 客队({result['away_team']}) → 天干{ag}：{GONG_WEI.get(result['away_gong'],'?')}宫({result['away_gong']})")
    lines.append(f"     八门：{away_g}　九星：{away_star}")
    lines.append(f"     五行：{result['away_wuxing']}　吉凶分：{result['away_score']:+d}")
    lines.append(f"")
    
    sk = "生" if result['sheng_ke'] > 0 else ("克" if result['sheng_ke'] < 0 else "无生克")
    lines.append(f"  ⚖️ 生克关系：{result['home_wuxing']}{sk}{result['away_wuxing']}")
    lines.append(f"     综合分：主{result.get('home_total',0):+d} / 客{result.get('away_total',0):+d}  差{result['score_diff']:+d}")
    lines.append(f"")
    lines.append(f"  🏆 预测：{label[result['prediction']]}")
    lines.append(f"     置信度：{result['confidence']}")
    lines.append("=" * 50)
    return "\n".join(lines)


# ============================================================
# 6. CLI 接口
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="🔮 奇门遁甲世界杯预测")
    parser.add_argument("--match", type=str, help="比赛代码, e.g. KOR-CZE")
    parser.add_argument("--date", type=str, default="2026-06-11", help="日期 YYYY-MM-DD")
    parser.add_argument("--hour", type=int, default=17, help="小时 (0-23)")
    parser.add_argument("--all", action="store_true", help="预测当天所有比赛")
    parser.add_argument("--plate", action="store_true", help="显示完整排盘")
    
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
        if args.plate:
            print(format_plate(result["plate"]))
    
    elif args.all:
        # 当天所有比赛的简化预测
        from datetime import date as dt_date
        day_of_year = dt_date(year, month, day).timetuple().tm_yday
        
        matches = [
            ("MEX", "RSA"), ("KOR", "CZE"), ("CAN", "BIH"), ("USA", "PAR"),
            ("BRA", "MAR"), ("SCO", "HAI"), ("AUS", "TUR"), ("QAT", "SUI"),
            ("CIV", "ECU"), ("GER", "CUW"), ("NED", "JPN"), ("SWE", "TUN"),
            ("KSA", "URU"), ("ESP", "CPV"), ("IRN", "NZL"), ("BEL", "EGY"),
            ("FRA", "SEN"), ("IRQ", "NOR"), ("ARG", "ALG"), ("AUT", "JOR"),
            ("GHA", "PAN"), ("ENG", "CRO"), ("POR", "COD"), ("UZB", "COL"),
        ]
        
        print(f"\n  🔮 奇门遁甲预测 - {args.date}")
        print(f"  {'='*50}")
        
        for h, a in matches:
            r = predict_match(h, a, year, month, day, args.hour)
            label = {"H": f"{h}胜", "D": "平局", "A": f"{a}胜"}
            print(f"  {h} vs {a:>4} → {label[r['prediction']]:>8}  ({r['confidence']})")
    
    else:
        print("请指定 --match XXX-YYY 或 --all")
        parser.print_help()


if __name__ == "__main__":
    main()
