#!/usr/bin/env python3
"""
实时信息监控工具 v1.0
追踪伤病、首发消息、天气等赛前关键变量。

数据来源：
- Wikipedia 国家队页面（伤病更新）
- FIFA 官网（大名单变更）
- 天气 API（比赛日预报）

当前状态：Wikipedia 数据有滞后，天气可获取。
"""

import json
import subprocess
import sys
from typing import Dict, List, Optional
from datetime import datetime


# ============================================================
# 1. 伤病追踪
# ============================================================

KNOWN_INJURIES = {
    # 格式: "球队": [{"player": "名字", "status": "状态", "detail": "细节"}]
    # status: out | doubtful | recovered
    # 数据需要手动维护或从 Wikipedia 抓取
}

def check_injuries(team_code: str) -> List[dict]:
    """查询某队已知伤病"""
    team_name = team_code
    # 反向查找
    for code, injuries in KNOWN_INJURIES.items():
        if code == team_code or code.startswith(team_code):
            return injuries
    return []


def report_injury(team_code: str, player: str, status: str, detail: str = ""):
    """记录新伤病"""
    if team_code not in KNOWN_INJURIES:
        KNOWN_INJURIES[team_code] = []
    KNOWN_INJURIES[team_code].append({
        "player": player,
        "status": status,
        "detail": detail,
        "reported_at": datetime.now().isoformat()
    })


def injury_summary() -> str:
    """全部伤病汇总"""
    if not KNOWN_INJURIES:
        return "暂无已知伤病信息。请运行 web_fetch 获取 Wikipedia 最新数据后手动更新。"
    
    lines = []
    for team, injuries in KNOWN_INJURIES.items():
        active = [i for i in injuries if i["status"] in ("out", "doubtful")]
        if active:
            for i in active:
                lines.append(f"  {team}: {i['player']} — {i['status'].upper()} ({i.get('detail','')})")
    return "\n".join(lines) if lines else "无活跃伤病"


# ============================================================
# 2. 比赛日关键信息
# ============================================================

MATCHDAY_INFO = {}

def add_matchday_info(match_code: str, **kwargs):
    """添加比赛日信息（首发、天气、裁判等）"""
    if match_code not in MATCHDAY_INFO:
        MATCHDAY_INFO[match_code] = {}
    MATCHDAY_INFO[match_code].update(kwargs)
    MATCHDAY_INFO[match_code]["updated_at"] = datetime.now().isoformat()


def get_matchday_info(match_code: str) -> dict:
    return MATCHDAY_INFO.get(match_code, {})


# ============================================================
# 3. 天气查询（使用 curl + wttr.in 免费 API）
# ============================================================

VENUE_CITIES = {
    "MEXICO_CITY": "Mexico+City",
    "GUADALAJARA": "Guadalajara",
    "MONTERREY": "Monterrey",
    "TORONTO": "Toronto",
    "VANCOUVER": "Vancouver",
    "LOS_ANGELES": "Los+Angeles",
    "SAN_FRANCISCO": "Santa+Clara",
    "SEATTLE": "Seattle",
    "DALLAS": "Arlington",
    "HOUSTON": "Houston",
    "KANSAS_CITY": "Kansas+City",
    "ATLANTA": "Atlanta",
    "MIAMI": "Miami+Gardens",
    "NEW_YORK": "East+Rutherford",
    "BOSTON": "Foxborough",
    "PHILADELPHIA": "Philadelphia",
}

def fetch_weather(city: str, date: str = "") -> dict:
    """
    获取城市天气（wttr.in 免费 API，不需要 key）
    
    参数:
        city: VENUE_CITIES 中的 key 或城市名
        date: 日期 YYYY-MM-DD（可选）
    """
    if city in VENUE_CITIES:
        query = VENUE_CITIES[city]
    else:
        query = city.replace(" ", "+")
    
    url = f"https://wttr.in/{query}?format=j1"
    
    try:
        result = subprocess.run(
            ["curl", "-s", url],
            capture_output=True, text=True, timeout=10
        )
        data = json.loads(result.stdout)
        
        current = data.get("current_condition", [{}])[0]
        forecast = data.get("weather", [])
        
        # 找目标日期的预报
        target_day = None
        if date and forecast:
            for day in forecast:
                if day.get("date") == date:
                    target_day = day
                    break
        
        return {
            "city": query.replace("+", " "),
            "current": {
                "temp_c": current.get("temp_C"),
                "feels_like_c": current.get("FeelsLikeC"),
                "humidity": current.get("humidity"),
                "wind_speed_kmh": current.get("windspeedKmph"),
                "weather_desc": current.get("weatherDesc", [{}])[0].get("value"),
            },
            "forecast": {
                "max_temp_c": target_day.get("maxtempC") if target_day else None,
                "min_temp_c": target_day.get("mintempC") if target_day else None,
                "rain_chance": target_day.get("hourly", [{}])[0].get("chanceofrain") if target_day else None,
            } if target_day else None
        }
    except Exception as e:
        return {"error": str(e), "city": query.replace("+", " ")}


# ============================================================
# 4. CLI
# ============================================================

def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python3 news_monitor.py weather <城市> [日期]     # 查天气")
        print("  python3 news_monitor.py injuries                 # 伤病汇总")
        print("  python3 news_monitor.py report <队> <球员> <状态> # 记录伤病")
        print("  python3 news_monitor.py match <比赛代码>         # 比赛日信息")
        return
    
    cmd = sys.argv[1]
    
    if cmd == "weather":
        city = sys.argv[2] if len(sys.argv) > 2 else "DALLAS"
        date = sys.argv[3] if len(sys.argv) > 3 else ""
        
        result = fetch_weather(city, date)
        
        if "error" in result:
            print(f"\n⚠️ 天气查询失败: {result['error']}")
            print(f"   请手动查询: https://wttr.in/{VENUE_CITIES.get(city, city)}")
            return
        
        print(f"\n🌤️ {result['city']}")
        if result.get("current"):
            c = result["current"]
            print(f"   当前: {c['temp_c']}°C (体感 {c['feels_like_c']}°C)")
            print(f"   湿度: {c['humidity']}%  风速: {c['wind_speed_kmh']}km/h")
            print(f"   天气: {c['weather_desc']}")
        if result.get("forecast"):
            f = result["forecast"]
            print(f"   预报: {f['min_temp_c']}°C ~ {f['max_temp_c']}°C")
            if f.get("rain_chance"):
                print(f"   降雨概率: {f['rain_chance']}%")
    
    elif cmd == "injuries":
        print("\n🚑 伤病汇总")
        print("─" * 50)
        print(injury_summary())
        print("\n⚠️ 数据来源: 手动维护。请运行 web_fetch 获取 Wikipedia 最新数据。")
    
    elif cmd == "report":
        team = sys.argv[2]
        player = sys.argv[3]
        status = sys.argv[4]
        detail = sys.argv[5] if len(sys.argv) > 5 else ""
        report_injury(team, player, status, detail)
        print(f"✅ 已记录: {team} - {player} ({status})")
    
    elif cmd == "match":
        code = sys.argv[2]
        info = get_matchday_info(code)
        if info:
            print(f"\n📋 {code} 比赛日信息:")
            for k, v in info.items():
                print(f"   {k}: {v}")
        else:
            print(f"暂无 {code} 的比赛日信息。使用 add_matchday_info() 添加。")


if __name__ == "__main__":
    main()
