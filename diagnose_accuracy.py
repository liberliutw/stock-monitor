#!/usr/bin/env python3
"""
診斷預測準確度統計與歷史記錄的差異
"""
import sqlite3
from utils.prediction_tracker import PredictionTracker

def diagnose_accuracy_difference():
    """診斷準確度統計差異"""

    tracker = PredictionTracker()
    conn = sqlite3.connect(tracker.db_path)
    cursor = conn.cursor()

    print("=" * 60)
    print("預測準確度統計診斷")
    print("=" * 60)

    # 1. 檢查 get_overall_accuracy() 的結果
    print("\n【方法一】get_overall_accuracy() - 從 predictions 表直接計算")
    print("-" * 60)

    cursor.execute('''
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct,
            AVG(confidence) as avg_conf
        FROM predictions
        WHERE is_correct IS NOT NULL
    ''')
    row = cursor.fetchone()
    if row and row[0] > 0:
        total, correct, avg_conf = row
        accuracy = (correct / total) * 100 if total > 0 else 0
        print(f"總預測數（已驗證）: {total}")
        print(f"正確預測數: {correct}")
        print(f"準確率: {accuracy:.2f}%")
        print(f"平均信心度: {avg_conf:.2f}")

    # 2. 檢查 accuracy_stats 表的數據
    print("\n【方法二】accuracy_stats 表 - 統計表數據")
    print("-" * 60)

    cursor.execute('''
        SELECT
            SUM(total_predictions) as total,
            SUM(correct_predictions) as correct,
            AVG(accuracy_rate) as avg_accuracy,
            AVG(avg_confidence) as avg_conf
        FROM accuracy_stats
    ''')
    row = cursor.fetchone()
    if row:
        print(f"總預測數（統計表）: {row[0]}")
        print(f"正確預測數（統計表）: {row[1]}")
        print(f"平均準確率: {row[2]:.2f}%")
        print(f"平均信心度: {row[3]:.2f}")

    # 3. 檢查未驗證的預測
    print("\n【未驗證預測】is_correct IS NULL")
    print("-" * 60)

    cursor.execute('''
        SELECT COUNT(*) as unverified
        FROM predictions
        WHERE is_correct IS NULL
    ''')
    unverified = cursor.fetchone()[0]
    print(f"未驗證預測數: {unverified}")

    if unverified > 0:
        cursor.execute('''
            SELECT stock_id, prediction_date, target_date, prediction
            FROM predictions
            WHERE is_correct IS NULL
            ORDER BY prediction_date DESC
        ''')
        print("\n未驗證的預測記錄:")
        for r in cursor.fetchall():
            print(f"  - {r[0]} | {r[1]} | 目標日期: {r[2]} | 預測: {r[3]}")

    # 4. 檢查個別股票的統計差異
    print("\n【個別股票統計對比】")
    print("-" * 60)

    cursor.execute('SELECT DISTINCT stock_id FROM predictions')
    stock_ids = [r[0] for r in cursor.fetchall()]

    for stock_id in stock_ids[:5]:  # 只顯示前5個
        print(f"\n股票代號: {stock_id}")

        # 從 predictions 表直接計算
        cursor.execute('''
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct
            FROM predictions
            WHERE stock_id = ? AND is_correct IS NOT NULL
        ''', (stock_id,))

        direct = cursor.fetchone()
        direct_total = direct[0] if direct else 0
        direct_correct = direct[1] if direct else 0
        direct_accuracy = (direct_correct / direct_total * 100) if direct_total > 0 else 0

        # 從 accuracy_stats 表讀取
        cursor.execute('''
            SELECT total_predictions, correct_predictions, accuracy_rate
            FROM accuracy_stats
            WHERE stock_id = ?
        ''', (stock_id,))

        stats = cursor.fetchone()

        print(f"  predictions 表: {direct_total} 筆, {direct_correct} 正確, {direct_accuracy:.2f}%")

        if stats:
            print(f"  accuracy_stats表: {stats[0]} 筆, {stats[1]} 正確, {stats[2]:.2f}%")

            if direct_total != stats[0] or direct_correct != stats[1]:
                print(f"  ⚠️ 發現差異!")
        else:
            print(f"  accuracy_stats表: 無記錄")
            if direct_total > 0:
                print(f"  ⚠️ predictions 有資料但 accuracy_stats 沒有!")

    # 5. 檢查歷史記錄的計數
    print("\n【歷史記錄統計】get_prediction_history()")
    print("-" * 60)

    cursor.execute('''
        SELECT stock_id, COUNT(*) as total_history
        FROM predictions
        GROUP BY stock_id
        ORDER BY total_history DESC
        LIMIT 5
    ''')

    print("各股票的歷史記錄總數（包含未驗證）:")
    for r in cursor.fetchall():
        print(f"  {r[0]}: {r[1]} 筆")

    conn.close()

    print("\n" + "=" * 60)
    print("診斷結論")
    print("=" * 60)
    print("""
可能的差異原因:
1. ❌ 準確度統計只計算「已驗證」的預測 (is_correct IS NOT NULL)
2. ❌ 歷史記錄顯示「所有」預測（包含未驗證的）
3. ❌ accuracy_stats 表可能沒有即時更新
4. ❌ 某些股票有預測記錄但沒有統計資料

建議修正方向:
1. ✅ 確保 _update_accuracy_stats() 在每次更新後正確執行
2. ✅ 在顯示時明確標示「已驗證」vs「全部」預測
3. ✅ 檢查 accuracy_stats 表是否有遺漏的股票
    """)

if __name__ == '__main__':
    diagnose_accuracy_difference()
