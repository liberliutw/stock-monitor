"""
預測模型檢討與更新機制
分析預測錯誤的原因並提供模型改進建議
"""

import sqlite3
import json
from datetime import datetime, timedelta


class ModelReviewer:
    """模型檢討分析器"""

    def __init__(self, db_path='predictions.db'):
        self.db_path = db_path

    def analyze_prediction_errors(self, stock_id, days=30):
        """
        分析預測錯誤

        Args:
            stock_id: 股票代碼
            days: 分析天數

        Returns:
            dict: 錯誤分析結果
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # 獲取最近的預測記錄
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        cursor.execute('''
            SELECT * FROM predictions
            WHERE stock_id = ?
            AND prediction_date >= ?
            AND is_correct IS NOT NULL
            ORDER BY prediction_date DESC
        ''', (stock_id, cutoff_date))

        records = cursor.fetchall()
        conn.close()

        if not records:
            return {
                'total': 0,
                'errors': [],
                'insights': []
            }

        # 分析錯誤
        errors = []
        correct_count = 0
        total = len(records)

        for record in records:
            if not record['is_correct']:
                # 解析預測詳情
                details = json.loads(record['prediction_details']) if record['prediction_details'] else {}

                error_analysis = {
                    'date': record['prediction_date'],
                    'predicted': record['prediction'],
                    'expected_change': record['expected_change'],
                    'actual_change': record['actual_change'],
                    'confidence': record['confidence'],
                    'factors_analysis': self._analyze_factor_contribution(details)
                }
                errors.append(error_analysis)
            else:
                correct_count += 1

        # 生成見解
        insights = self._generate_insights(errors, correct_count, total)

        return {
            'total': total,
            'correct': correct_count,
            'wrong': len(errors),
            'accuracy_rate': (correct_count / total * 100) if total > 0 else 0,
            'errors': errors,
            'insights': insights,
            'weight_suggestions': self._suggest_weight_adjustments(errors)
        }

    def _analyze_factor_contribution(self, details):
        """
        分析各因素的貢獻度

        Args:
            details: 預測詳情

        Returns:
            dict: 因素貢獻分析
        """
        reasons = details.get('reasons', [])
        factors = {
            'technical': None,
            'revenue': None,
            'news': None,
            'macro': None,
            'valuation': None
        }

        for reason in reasons:
            if '技術面' in reason:
                factors['technical'] = reason
            elif '營收' in reason:
                factors['revenue'] = reason
            elif '新聞' in reason:
                factors['news'] = reason
            elif '總體經濟' in reason:
                factors['macro'] = reason
            elif '估值' in reason:
                factors['valuation'] = reason

        return factors

    def _generate_insights(self, errors, correct, total):
        """
        生成分析見解

        Args:
            errors: 錯誤列表
            correct: 正確數量
            total: 總數

        Returns:
            list: 見解列表
        """
        insights = []

        if total == 0:
            return insights

        accuracy = (correct / total) * 100

        # 準確率見解
        if accuracy < 40:
            insights.append({
                'type': 'critical',
                'message': f'預測準確率僅 {accuracy:.1f}%，模型需要大幅調整'
            })
        elif accuracy < 55:
            insights.append({
                'type': 'warning',
                'message': f'預測準確率 {accuracy:.1f}%，略低於隨機猜測，建議檢討模型'
            })
        elif accuracy < 70:
            insights.append({
                'type': 'info',
                'message': f'預測準確率 {accuracy:.1f}%，有改進空間'
            })
        else:
            insights.append({
                'type': 'success',
                'message': f'預測準確率 {accuracy:.1f}%，表現良好'
            })

        # 錯誤模式分析
        if errors:
            # 分析過度樂觀或悲觀
            over_optimistic = sum(1 for e in errors if e['predicted'] == 'up' and e['actual_change'] < 0)
            over_pessimistic = sum(1 for e in errors if e['predicted'] == 'down' and e['actual_change'] > 0)

            if over_optimistic > len(errors) * 0.6:
                insights.append({
                    'type': 'warning',
                    'message': f'模型傾向過度樂觀，{over_optimistic}次預測上漲但實際下跌'
                })

            if over_pessimistic > len(errors) * 0.6:
                insights.append({
                    'type': 'warning',
                    'message': f'模型傾向過度悲觀，{over_pessimistic}次預測下跌但實際上漲'
                })

            # 分析信心指數與準確性的關係
            high_confidence_errors = [e for e in errors if e['confidence'] > 70]
            if high_confidence_errors:
                insights.append({
                    'type': 'warning',
                    'message': f'{len(high_confidence_errors)}次高信心預測錯誤，可能權重設定需調整'
                })

        return insights

    def _suggest_weight_adjustments(self, errors):
        """
        根據錯誤建議權重調整

        Args:
            errors: 錯誤列表

        Returns:
            dict: 權重調整建議
        """
        if not errors or len(errors) < 5:
            return {
                'status': 'insufficient_data',
                'message': '樣本數不足，無法提供權重調整建議'
            }

        # 分析各因素在錯誤預測中的表現
        # 這是簡化版本，實際可以更複雜
        suggestions = {
            'status': 'suggestions_available',
            'current_weights': {
                'technical': 25,
                'revenue': 20,
                'news': 20,
                'macro': 20,
                'valuation': 15
            },
            'adjustments': []
        }

        # 如果錯誤率高，建議增加更穩定的因素權重
        error_rate = len(errors) / (len(errors) + 1)  # 簡化計算

        if error_rate > 0.5:
            suggestions['adjustments'].append({
                'factor': 'technical',
                'action': 'decrease',
                'reason': '技術指標在短期波動中可能不夠穩定',
                'suggested_change': -5
            })

            suggestions['adjustments'].append({
                'factor': 'macro',
                'action': 'increase',
                'reason': '總體經濟因素較為穩定，建議提高權重',
                'suggested_change': +3
            })

            suggestions['adjustments'].append({
                'factor': 'valuation',
                'action': 'increase',
                'reason': '估值指標提供長期價值參考',
                'suggested_change': +2
            })

        return suggestions

    def get_factor_performance(self, stock_id, days=30):
        """
        獲取各因素的表現統計

        Args:
            stock_id: 股票代碼
            days: 統計天數

        Returns:
            dict: 因素表現統計
        """
        analysis = self.analyze_prediction_errors(stock_id, days)

        if analysis['total'] == 0:
            return {
                'message': '暫無足夠資料進行因素表現分析'
            }

        return {
            'period': f'最近{days}天',
            'total_predictions': analysis['total'],
            'accuracy_rate': analysis['accuracy_rate'],
            'insights': analysis['insights'],
            'weight_suggestions': analysis['weight_suggestions']
        }
