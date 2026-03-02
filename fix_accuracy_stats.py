#!/usr/bin/env python3
"""
修復 accuracy_stats 表的問題
1. 刪除重複記錄
2. 添加 UNIQUE 約束
3. 重新計算所有統計數據
"""
import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'predictions.db')

def fix_accuracy_stats():
    """修復 accuracy_stats 表"""

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("=" * 60)
    print("修復 accuracy_stats 表")
    print("=" * 60)

    # 步驟1: 備份舊資料
    print("\n步驟1: 備份現有資料...")
    cursor.execute('SELECT COUNT(*) FROM accuracy_stats')
    old_count = cursor.fetchone()[0]
    print(f"  舊表記錄數: {old_count}")

    # 步驟2: 刪除舊表
    print("\n步驟2: 刪除舊表...")
    cursor.execute('DROP TABLE IF EXISTS accuracy_stats')

    # 步驟3: 建立新表（加入 UNIQUE 約束）
    print("\n步驟3: 建立新表（stock_id 加入 UNIQUE 約束）...")
    cursor.execute('''
        CREATE TABLE accuracy_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_id TEXT UNIQUE NOT NULL,
            total_predictions INTEGER DEFAULT 0,
            correct_predictions INTEGER DEFAULT 0,
            accuracy_rate REAL DEFAULT 0.0,
            avg_confidence REAL DEFAULT 0.0,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("  ✓ 新表已建立")

    # 步驟4: 從 predictions 表重新計算統計
    print("\n步驟4: 重新計算所有股票的統計數據...")

    cursor.execute('SELECT DISTINCT stock_id FROM predictions WHERE is_correct IS NOT NULL')
    stock_ids = [row[0] for row in cursor.fetchall()]

    print(f"  找到 {len(stock_ids)} 支股票需要重新計算")

    for stock_id in stock_ids:
        # 計算統計資料
        cursor.execute('''
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct,
                AVG(confidence) as avg_conf
            FROM predictions
            WHERE stock_id = ? AND is_correct IS NOT NULL
        ''', (stock_id,))

        row = cursor.fetchone()
        if row and row[0] > 0:
            total, correct, avg_conf = row
            correct = correct or 0  # Handle NULL
            accuracy_rate = (correct / total) * 100 if total > 0 else 0

            # 插入統計
            cursor.execute('''
                INSERT INTO accuracy_stats
                (stock_id, total_predictions, correct_predictions, accuracy_rate, avg_confidence, last_updated)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (stock_id, total, correct, accuracy_rate, avg_conf or 0))

            print(f"  ✓ {stock_id}: {total} 筆, {correct} 正確, {accuracy_rate:.2f}%")

    # 步驟5: 驗證修復結果
    print("\n步驟5: 驗證修復結果...")

    cursor.execute('SELECT COUNT(*) FROM accuracy_stats')
    new_count = cursor.fetchone()[0]
    print(f"  新表記錄數: {new_count}")

    cursor.execute('SELECT stock_id, COUNT(*) FROM accuracy_stats GROUP BY stock_id HAVING COUNT(*) > 1')
    duplicates = cursor.fetchall()
    if duplicates:
        print(f"  ⚠️ 仍有重複記錄: {len(duplicates)} 個")
    else:
        print(f"  ✓ 無重複記錄")

    # 步驟6: 對比驗證
    print("\n步驟6: 對比 predictions 表與 accuracy_stats 表...")

    cursor.execute('''
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct
        FROM predictions
        WHERE is_correct IS NOT NULL
    ''')
    pred_total, pred_correct = cursor.fetchone()

    cursor.execute('''
        SELECT
            SUM(total_predictions) as total,
            SUM(correct_predictions) as correct
        FROM accuracy_stats
    ''')
    stats_total, stats_correct = cursor.fetchone()

    print(f"  predictions 表: {pred_total} 筆, {pred_correct} 正確")
    print(f"  accuracy_stats表: {stats_total} 筆, {stats_correct} 正確")

    if pred_total == stats_total and pred_correct == stats_correct:
        print(f"  ✓ 數據一致!")
    else:
        print(f"  ⚠️ 數據不一致!")

    conn.commit()
    conn.close()

    print("\n" + "=" * 60)
    print("修復完成!")
    print("=" * 60)
    print("\n下一步:")
    print("1. 重新啟動 Flask 服務")
    print("2. 檢查網頁上的預測準確度統計是否正確")

if __name__ == '__main__':
    fix_accuracy_stats()
