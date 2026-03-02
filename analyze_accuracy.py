#!/usr/bin/env python3
"""
分析歷史預測準確率，計算各指標的最佳權重
"""
import sqlite3
import numpy as np
from datetime import datetime

def analyze_historical_accuracy():
    """分析歷史預測數據"""
    db_path = '/home/liber/Desktop/stock-monitor/predictions.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 獲取所有已驗證的預測
    cursor.execute('''
        SELECT
            prediction,
            is_correct,
            technical_score,
            revenue_score,
            news_score,
            final_score,
            confidence
        FROM predictions
        WHERE is_correct IS NOT NULL
    ''')

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("⚠️ 沒有歷史預測數據，使用預設權重")
        return None

    print(f"\n📊 分析 {len(rows)} 筆歷史預測記錄\n")

    # 統計準確率
    total = len(rows)
    correct = sum(1 for row in rows if row[1] == 1)
    accuracy = (correct / total) * 100

    print(f"總預測次數: {total}")
    print(f"正確次數: {correct}")
    print(f"準確率: {accuracy:.2f}%\n")

    # 分析各評分與準確性的相關性
    correct_predictions = [row for row in rows if row[1] == 1]
    wrong_predictions = [row for row in rows if row[1] == 0]

    if correct_predictions and wrong_predictions:
        # 計算正確預測時的平均分數
        avg_tech_correct = np.mean([abs(r[2]) for r in correct_predictions if r[2] is not None])
        avg_news_correct = np.mean([abs(r[4]) for r in correct_predictions if r[4] is not None])

        # 計算錯誤預測時的平均分數
        avg_tech_wrong = np.mean([abs(r[2]) for r in wrong_predictions if r[2] is not None])
        avg_news_wrong = np.mean([abs(r[4]) for r in wrong_predictions if r[4] is not None])

        print("正確預測時的平均評分:")
        print(f"  技術面: {avg_tech_correct:.3f}")
        print(f"  新聞面: {avg_news_correct:.3f}\n")

        print("錯誤預測時的平均評分:")
        print(f"  技術面: {avg_tech_wrong:.3f}")
        print(f"  新聞面: {avg_news_wrong:.3f}\n")

        # 計算相對重要性（差異越大，該指標越重要）
        tech_importance = avg_tech_correct - avg_tech_wrong
        news_importance = avg_news_correct - avg_news_wrong

        print("指標重要性分析:")
        print(f"  技術面重要性: {tech_importance:.3f}")
        print(f"  新聞面重要性: {news_importance:.3f}\n")

    # 分析信心度與準確性的關係
    high_confidence = [row for row in rows if row[6] > 70]
    medium_confidence = [row for row in rows if 50 <= row[6] <= 70]
    low_confidence = [row for row in rows if row[6] < 50]

    print("不同信心度的準確率:")
    if high_confidence:
        high_acc = sum(1 for r in high_confidence if r[1] == 1) / len(high_confidence) * 100
        print(f"  高信心度 (>70%): {high_acc:.2f}% ({len(high_confidence)} 筆)")
    if medium_confidence:
        med_acc = sum(1 for r in medium_confidence if r[1] == 1) / len(medium_confidence) * 100
        print(f"  中信心度 (50-70%): {med_acc:.2f}% ({len(medium_confidence)} 筆)")
    if low_confidence:
        low_acc = sum(1 for r in low_confidence if r[1] == 1) / len(low_confidence) * 100
        print(f"  低信心度 (<50%): {low_acc:.2f}% ({len(low_confidence)} 筆)")

    return {
        'total': total,
        'correct': correct,
        'accuracy': accuracy,
        'has_data': True
    }

if __name__ == '__main__':
    result = analyze_historical_accuracy()

    if result and result['has_data']:
        print("\n✅ 歷史數據分析完成")
        print(f"將根據準確率 {result['accuracy']:.2f}% 來優化預測邏輯")
    else:
        print("\n⚠️ 歷史數據不足，將使用優化的預設配置")
