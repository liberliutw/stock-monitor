"""
預測記錄與追蹤模組
用於記錄每次預測並追蹤準確性
"""
import sqlite3
import json
from datetime import datetime, timedelta
import os


class PredictionTracker:
    def __init__(self, db_path='predictions.db'):
        """
        初始化預測追蹤器

        Args:
            db_path: 資料庫檔案路徑
        """
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), db_path)
        self._init_database()

    def _init_database(self):
        """建立資料庫表格"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 建立預測記錄表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_id TEXT NOT NULL,
                stock_name TEXT,
                prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                target_date DATE,
                prediction TEXT NOT NULL,
                expected_change REAL,
                confidence REAL,
                actual_price REAL,
                actual_change REAL,
                is_correct INTEGER,
                final_score REAL,
                technical_score REAL,
                revenue_score REAL,
                news_score REAL,
                details TEXT
            )
        ''')

        # 建立準確度統計表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accuracy_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_id TEXT UNIQUE NOT NULL,
                total_predictions INTEGER DEFAULT 0,
                correct_predictions INTEGER DEFAULT 0,
                accuracy_rate REAL DEFAULT 0.0,
                avg_confidence REAL DEFAULT 0.0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 建立索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_stock_id
            ON predictions(stock_id)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_prediction_date
            ON predictions(prediction_date)
        ''')

        conn.commit()
        conn.close()

    def save_prediction(self, stock_id, stock_name, prediction_result):
        """
        儲存預測記錄

        Args:
            stock_id: 股票代號
            stock_name: 股票名稱
            prediction_result: 預測結果字典
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 計算目標日期（下一個交易日，簡化為明天）
        target_date = (datetime.now() + timedelta(days=1)).date()

        cursor.execute('''
            INSERT INTO predictions (
                stock_id, stock_name, target_date, prediction,
                expected_change, confidence, final_score,
                technical_score, revenue_score, news_score, details
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            stock_id,
            stock_name,
            target_date,
            prediction_result.get('prediction', 'unknown'),
            prediction_result.get('expected_change', 0),
            prediction_result.get('confidence', 0),
            prediction_result.get('final_score', 0),
            prediction_result.get('details', {}).get('technical', {}).get('score', 0),
            0,  # revenue_score - 可從 details 中提取
            prediction_result.get('details', {}).get('news', {}).get('avg_sentiment_score', 0),
            json.dumps(prediction_result, ensure_ascii=False)
        ))

        conn.commit()
        prediction_id = cursor.lastrowid
        conn.close()

        return prediction_id

    def update_actual_result(self, prediction_id, actual_price, previous_price):
        """
        更新實際結果並計算準確性

        Args:
            prediction_id: 預測記錄 ID
            actual_price: 實際價格
            previous_price: 前一日價格
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 計算實際變動
        actual_change = ((actual_price - previous_price) / previous_price) * 100

        # 取得預測結果
        cursor.execute('SELECT prediction, stock_id FROM predictions WHERE id = ?', (prediction_id,))
        row = cursor.fetchone()

        if row:
            predicted, stock_id = row

            # 判斷是否正確
            is_correct = 0
            if predicted == 'up' and actual_change > 0:
                is_correct = 1
            elif predicted == 'down' and actual_change < 0:
                is_correct = 1
            elif predicted == 'neutral' and abs(actual_change) < 0.5:
                is_correct = 1

            # 更新預測記錄
            cursor.execute('''
                UPDATE predictions
                SET actual_price = ?, actual_change = ?, is_correct = ?
                WHERE id = ?
            ''', (actual_price, actual_change, is_correct, prediction_id))

            # 更新準確度統計
            self._update_accuracy_stats(cursor, stock_id)

            conn.commit()

        conn.close()

    def _update_accuracy_stats(self, cursor, stock_id):
        """更新準確度統計"""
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
            accuracy_rate = (correct / total) * 100 if total > 0 else 0

            # 更新或插入統計
            cursor.execute('''
                INSERT OR REPLACE INTO accuracy_stats
                (stock_id, total_predictions, correct_predictions, accuracy_rate, avg_confidence, last_updated)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ''', (stock_id, total, correct, accuracy_rate, avg_conf))

    def get_prediction_history(self, stock_id, limit=10):
        """
        獲取預測歷史

        Args:
            stock_id: 股票代號
            limit: 記錄數量限制

        Returns:
            list: 預測歷史記錄
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT
                id, prediction_date, target_date, prediction,
                expected_change, confidence, actual_change, is_correct
            FROM predictions
            WHERE stock_id = ?
            ORDER BY prediction_date DESC
            LIMIT ?
        ''', (stock_id, limit))

        rows = cursor.fetchall()
        conn.close()

        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'prediction_date': row[1],
                'target_date': row[2],
                'prediction': row[3],
                'expected_change': row[4],
                'confidence': row[5],
                'actual_change': row[6],
                'is_correct': row[7]
            })

        return history

    def get_accuracy_stats(self, stock_id):
        """
        獲取準確度統計

        Args:
            stock_id: 股票代號

        Returns:
            dict: 準確度統計資料
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT
                total_predictions, correct_predictions,
                accuracy_rate, avg_confidence, last_updated
            FROM accuracy_stats
            WHERE stock_id = ?
        ''', (stock_id,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                'total_predictions': row[0],
                'correct_predictions': row[1],
                'accuracy_rate': round(row[2], 2),
                'avg_confidence': round(row[3], 2),
                'last_updated': row[4]
            }

        return None

    def get_overall_accuracy(self):
        """
        獲取整體準確度

        Returns:
            dict: 整體統計資料
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct,
                AVG(confidence) as avg_conf
            FROM predictions
            WHERE is_correct IS NOT NULL
        ''')

        row = cursor.fetchone()
        conn.close()

        if row and row[0] > 0:
            total, correct, avg_conf = row
            return {
                'total_predictions': total,
                'correct_predictions': correct or 0,
                'accuracy_rate': round((correct / total) * 100 if total > 0 else 0, 2),
                'avg_confidence': round(avg_conf or 0, 2)
            }

        return {
            'total_predictions': 0,
            'correct_predictions': 0,
            'accuracy_rate': 0,
            'avg_confidence': 0
        }

    def check_and_update_predictions(self, stock_fetcher):
        """
        檢查並更新待驗證的預測結果

        Args:
            stock_fetcher: StockDataFetcher 實例
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 找出需要更新的預測（目標日期已過但尚未更新結果）
        cursor.execute('''
            SELECT id, stock_id, target_date
            FROM predictions
            WHERE target_date <= DATE('now') AND is_correct IS NULL
        ''')

        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            pred_id, stock_id, target_date = row

            try:
                # 獲取實際股價
                latest_price = stock_fetcher.get_latest_price(stock_id)

                if latest_price:
                    # 獲取前一日股價
                    history = stock_fetcher.get_stock_data(stock_id, period='5d')

                    if history is not None and len(history) >= 2:
                        latest = history.iloc[-1]['Close']
                        previous = history.iloc[-2]['Close']

                        # 更新實際結果
                        self.update_actual_result(pred_id, latest, previous)

            except Exception as e:
                print(f"更新預測 {pred_id} 時發生錯誤: {str(e)}")
                continue
