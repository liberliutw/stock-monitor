"""
每日預測驗證器
自動檢查昨日預測並更新結果
"""

import sqlite3
from datetime import datetime, timedelta
from utils.stock_data import StockDataFetcher


class DailyVerifier:
    """每日預測驗證器"""

    def __init__(self, db_path='predictions.db'):
        self.db_path = db_path
        self.stock_fetcher = StockDataFetcher()

    def verify_yesterday_predictions(self):
        """
        驗證昨日的所有預測

        Returns:
            dict: 驗證結果統計
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 獲取昨日的目標日期（今天就是驗證日）
        today = datetime.now().date()
        yesterday = today - timedelta(days=1)

        # 查找目標日期為今天且尚未驗證的預測
        cursor.execute('''
            SELECT id, stock_id, prediction, expected_change, prediction_date
            FROM predictions
            WHERE target_date = ?
            AND actual_price IS NULL
            ORDER BY stock_id
        ''', (today.strftime('%Y-%m-%d'),))

        pending_predictions = cursor.fetchall()

        results = {
            'total': len(pending_predictions),
            'verified': 0,
            'failed': 0,
            'details': []
        }

        for pred in pending_predictions:
            try:
                # 獲取股票當日和前一日價格
                result = self._verify_single_prediction(
                    pred['id'],
                    pred['stock_id'],
                    pred['prediction'],
                    today,
                    yesterday
                )

                if result['success']:
                    results['verified'] += 1
                    results['details'].append({
                        'stock_id': pred['stock_id'],
                        'prediction': pred['prediction'],
                        'is_correct': result['is_correct'],
                        'actual_change': result['actual_change']
                    })
                else:
                    results['failed'] += 1

            except Exception as e:
                print(f"驗證預測失敗 {pred['stock_id']}: {e}")
                results['failed'] += 1

        conn.close()

        return results

    def _verify_single_prediction(self, prediction_id, stock_id, prediction, target_date, previous_date):
        """
        驗證單一預測

        Args:
            prediction_id: 預測記錄 ID
            stock_id: 股票代號
            prediction: 預測結果 (up/down/neutral)
            target_date: 目標日期
            previous_date: 前一日日期

        Returns:
            dict: 驗證結果
        """
        # 獲取目標日期的股價
        stock_data = self.stock_fetcher.get_stock_data(stock_id, period='5d')

        if stock_data is None or stock_data.empty:
            return {'success': False, 'error': '無法獲取股價資料'}

        # 尋找目標日期和前一日的價格
        stock_data.index = stock_data.index.date

        if target_date not in stock_data.index:
            return {'success': False, 'error': f'找不到 {target_date} 的股價資料'}

        # 獲取最近兩個交易日
        available_dates = sorted([d for d in stock_data.index if d <= target_date])

        if len(available_dates) < 2:
            return {'success': False, 'error': '歷史資料不足'}

        current_date = available_dates[-1]
        prev_date = available_dates[-2]

        current_price = stock_data.loc[current_date, 'Close']
        previous_price = stock_data.loc[prev_date, 'Close']

        # 計算實際變動
        actual_change = ((current_price - previous_price) / previous_price) * 100

        # 判斷預測是否正確
        is_correct = self._check_prediction_accuracy(prediction, actual_change)

        # 更新資料庫
        self._update_prediction_result(
            prediction_id,
            current_price,
            actual_change,
            is_correct
        )

        return {
            'success': True,
            'is_correct': is_correct,
            'actual_change': round(actual_change, 2),
            'current_price': current_price,
            'previous_price': previous_price
        }

    def _check_prediction_accuracy(self, prediction, actual_change):
        """
        檢查預測準確性

        Args:
            prediction: 預測結果 (up/down/neutral)
            actual_change: 實際變動百分比

        Returns:
            bool: 是否正確
        """
        if prediction == 'up' and actual_change > 0:
            return True
        elif prediction == 'down' and actual_change < 0:
            return True
        elif prediction == 'neutral' and abs(actual_change) < 0.5:
            return True
        return False

    def _update_prediction_result(self, prediction_id, actual_price, actual_change, is_correct):
        """
        更新預測結果到資料庫

        Args:
            prediction_id: 預測 ID
            actual_price: 實際價格
            actual_change: 實際變動
            is_correct: 是否正確
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE predictions
            SET actual_price = ?,
                actual_change = ?,
                is_correct = ?,
                verified_at = ?
            WHERE id = ?
        ''', (
            actual_price,
            actual_change,
            1 if is_correct else 0,
            datetime.now().isoformat(),
            prediction_id
        ))

        # 更新股票的準確率統計
        cursor.execute('SELECT stock_id FROM predictions WHERE id = ?', (prediction_id,))
        row = cursor.fetchone()
        if row:
            self._update_accuracy_stats(cursor, row[0])

        conn.commit()
        conn.close()

    def _update_accuracy_stats(self, cursor, stock_id):
        """
        更新準確率統計

        Args:
            cursor: 資料庫游標
            stock_id: 股票代號
        """
        # 計算最近30天的準確率
        thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

        cursor.execute('''
            SELECT
                COUNT(*) as total,
                SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct
            FROM predictions
            WHERE stock_id = ?
            AND prediction_date >= ?
            AND is_correct IS NOT NULL
        ''', (stock_id, thirty_days_ago))

        row = cursor.fetchone()
        if row and row[0] > 0:
            total, correct = row
            accuracy = (correct / total) * 100

            print(f"股票 {stock_id} 準確率: {accuracy:.1f}% ({correct}/{total})")

    def get_verification_summary(self, days=7):
        """
        獲取最近幾天的驗證摘要

        Args:
            days: 查詢天數

        Returns:
            dict: 驗證摘要
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        cursor.execute('''
            SELECT
                target_date,
                COUNT(*) as total,
                SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct,
                SUM(CASE WHEN is_correct = 0 THEN 1 ELSE 0 END) as wrong,
                SUM(CASE WHEN is_correct IS NULL THEN 1 ELSE 0 END) as pending
            FROM predictions
            WHERE target_date >= ?
            GROUP BY target_date
            ORDER BY target_date DESC
        ''', (cutoff_date,))

        daily_stats = []
        for row in cursor.fetchall():
            total = row['total']
            correct = row['correct'] or 0
            accuracy = (correct / total * 100) if total > 0 else 0

            daily_stats.append({
                'date': row['target_date'],
                'total': total,
                'correct': correct,
                'wrong': row['wrong'] or 0,
                'pending': row['pending'] or 0,
                'accuracy': round(accuracy, 2)
            })

        conn.close()

        return {
            'period': f'最近{days}天',
            'daily_stats': daily_stats
        }
