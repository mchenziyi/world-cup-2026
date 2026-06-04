#!/usr/bin/env python3
"""
赔率抓取工具 v1.0
从免费可访问的数据源获取 2026 世界杯赔率。

数据源优先级：
1. OddsPortal（JS渲染，需备用方案）
2. Wikipedia 2026 FIFA World Cup 页面（可能含赔率摘要）
3. 各菠菜公司公开 API
4. 手动输入模式

当前状态：OddsPortal 有反爬，BetExplorer 暂无 WC26 数据。
本工具提供赔率手动录入接口 + 隐含概率计算 + 价值检测。
"""

import math
import json
import sys
from typing import Dict, Optional, Tuple

# ============================================================
# 1. 赔率 → 隐含概率
# ============================================================

def odds_to_prob(home_odds: float, draw_odds: float, away_odds: float) -> Tuple[float, float, float]:
    """
    赔率 → 隐含概率（扣除 margin）
    
    例：主胜 1.80, 平 3.50, 客胜 4.50
    → 隐含概率: 52.5% / 27.0% / 20.5%（含 margin）
    → 去 margin 后: 49.2% / 25.3% / 19.2%
    """
    home_imp = 1.0 / home_odds
    draw_imp = 1.0 / draw_odds
    away_imp = 1.0 / away_odds
    
    total = home_imp + draw_imp + away_imp
    margin = total - 1.0  # bookmaker margin
    
    home_p = home_imp / total
    draw_p = draw_imp / total
    away_p = away_imp / total
    
    return home_p, draw_p, away_p, margin


def prob_to_odds(prob: float) -> float:
    """概率 → 公平赔率"""
    return round(1.0 / prob, 2)


def find_value(model_prob: float, bookmaker_odds: float) -> Tuple[bool, float]:
    """
    价值检测：比较模型概率和博彩公司赔率隐含概率
    
    如果 model_prob > 隐含概率 → +EV（正期望值）
    """
    implied_prob = 1.0 / bookmaker_odds
    edge = model_prob - implied_prob
    
    if edge > 0.03:
        return True, edge  # 强价值
    elif edge > 0.01:
        return True, edge  # 弱价值
    else:
        return False, edge  # 无价值或负价值


# ============================================================
# 2. 手动赔率录入（当自动抓取不可用时）
# ============================================================

class OddsTracker:
    """赔率追踪器"""
    
    def __init__(self):
        self.records: Dict[str, dict] = {}
    
    def add_odds(self, match_code: str, source: str,
                 home: float, draw: float, away: float):
        """录入一组赔率"""
        h_p, d_p, a_p, margin = odds_to_prob(home, draw, away)
        
        self.records[match_code] = {
            "source": source,
            "home_odds": home,
            "draw_odds": draw,
            "away_odds": away,
            "home_prob": round(h_p * 100, 1),
            "draw_prob": round(d_p * 100, 1),
            "away_prob": round(a_p * 100, 1),
            "margin": round(margin * 100, 1),
        }
        return self.records[match_code]
    
    def compare_with_model(self, match_code: str,
                           model_home: float, model_draw: float, model_away: float):
        """对比模型概率和博彩公司概率"""
        if match_code not in self.records:
            return None
        
        r = self.records[match_code]
        model_h_pct = model_home * 100
        model_d_pct = model_draw * 100
        model_a_pct = model_away * 100
        
        home_edge = model_home - (r["home_prob"] / 100)
        draw_edge = model_draw - (r["draw_prob"] / 100)
        away_edge = model_away - (r["away_prob"] / 100)
        
        return {
            "match": match_code,
            "source": r["source"],
            "model": f"{model_h_pct:.1f}% / {model_d_pct:.1f}% / {model_a_pct:.1f}%",
            "bookmaker": f"{r['home_prob']}% / {r['draw_prob']}% / {r['away_prob']}%",
            "edge": {
                "home": round(home_edge * 100, 1),
                "draw": round(draw_edge * 100, 1),
                "away": round(away_edge * 100, 1),
            },
            "verdict": "Trust model" if abs(home_edge) > 0.03 else "In line with market",
            "best_bet": None
        }


# ============================================================
# 3. Kelly Criterion 仓位计算
# ============================================================

def kelly_criterion(bankroll: float, model_prob: float, odds: float,
                   fraction: float = 0.25) -> dict:
    """
    Kelly Criterion 仓位计算
    
    公式: f* = (p*b - q) / b
    其中 p=胜率, b=净赔率(odds-1), q=1-p
    
    fraction: Kelly 分数（0.25 = quarter-Kelly，更保守）
    """
    b = odds - 1.0  # 净赔率
    q = 1.0 - model_prob
    
    # 完全 Kelly
    full_kelly = (model_prob * b - q) / b if b > 0 else 0
    
    # 分数 Kelly（推荐：quarter-Kelly = 0.25）
    fractional_kelly = full_kelly * fraction
    
    # 建议投注金额
    bet_amount = bankroll * max(0, fractional_kelly)
    
    # 如果 Kelly 为负 → 不下注
    if full_kelly <= 0:
        recommendation = "NO BET — negative expected value"
        bet_amount = 0
    elif full_kelly < 0.05:
        recommendation = f"Small bet — {fraction*100:.0f}% Kelly: {bet_amount:.2f}"
    elif full_kelly < 0.10:
        recommendation = f"Medium bet — {fraction*100:.0f}% Kelly: {bet_amount:.2f}"
    else:
        recommendation = f"Strong bet — {fraction*100:.0f}% Kelly: {bet_amount:.2f}"
    
    return {
        "bankroll": bankroll,
        "model_prob": round(model_prob * 100, 1),
        "odds": odds,
        "implied_prob": round((1.0/odds) * 100, 1),
        "full_kelly_pct": round(full_kelly * 100, 1),
        f"kelly_{fraction*100:.0f}_pct": round(fractional_kelly * 100, 1),
        f"bet_amount_{fraction*100:.0f}": round(bet_amount, 2),
        "recommendation": recommendation,
    }


# ============================================================
# 4. CLI
# ============================================================

def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  python3 odds_tracker.py kelly <概率> <赔率> [资金]         # Kelly 计算")
        print("  python3 odds_tracker.py value <模型概率> <博彩赔率>        # 价值检测")
        print("  python3 odds_tracker.py convert <主胜赔> <平赔> <客胜赔>   # 赔率→概率")
        print("  python3 odds_tracker.py add <比赛> <主> <平> <客> [来源]   # 录入赔率")
        return
    
    cmd = sys.argv[1]
    
    if cmd == "kelly":
        prob = float(sys.argv[2])
        odds = float(sys.argv[3])
        bankroll = float(sys.argv[4]) if len(sys.argv) > 4 else 1000.0
        
        result = kelly_criterion(bankroll, prob, odds)
        print(f"\n💰 Kelly Criterion 仓位分析")
        print(f"{'─'*50}")
        print(f"  模型胜率: {result['model_prob']}%")
        print(f"  博彩赔率: {result['odds']} (隐含 {result['implied_prob']}%)")
        print(f"  资金池:   ¥{bankroll:,.0f}")
        print(f"{'─'*50}")
        
        for frac in [0.25, 0.50, 1.0]:
            r = kelly_criterion(bankroll, prob, odds, fraction=frac)
            print(f"  Kelly {frac*100:.0f}%:  投 {r[f'bet_amount_{frac*100:.0f}']:.0f}  ({r[f'kelly_{frac*100:.0f}_pct']:.1f}% of bankroll)")
        
        print(f"  → {result['recommendation']}")
    
    elif cmd == "value":
        model_p = float(sys.argv[2])
        odds = float(sys.argv[3])
        is_value, edge = find_value(model_p, odds)
        
        implied = (1.0 / odds) * 100
        print(f"\n🔍 价值检测")
        print(f"  模型概率: {model_p*100:.1f}%")
        print(f"  赔率隐含: {implied:.1f}%")
        print(f"  差异:     {edge*100:+.1f}%")
        print(f"  结论:     {'✅ +EV 有投注价值' if is_value else '❌ 无投注价值'}")
    
    elif cmd == "convert":
        h, d, a = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
        hp, dp, ap, margin = odds_to_prob(h, d, a)
        print(f"\n💰 赔率 → 概率")
        print(f"  主胜: {hp*100:.1f}% (赔率 {h})")
        print(f"  平局: {dp*100:.1f}% (赔率 {d})")
        print(f"  客胜: {ap*100:.1f}% (赔率 {a})")
        print(f"  庄家 margin: {margin*100:.1f}%")


if __name__ == "__main__":
    main()
