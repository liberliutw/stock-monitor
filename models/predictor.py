"""
混合預測模型 - 結合技術指標、營收表現和新聞情緒
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.stock_data import StockDataFetcher
from utils.revenue_data import RevenueDataFetcher
from utils.news_sentiment import NewsSentimentAnalyzer
from utils.technical_indicators import TechnicalIndicators
from utils.macro_economics import MacroEconomicsAnalyzer
from utils.valuation_metrics import ValuationAnalyzer
import numpy as np


class StockPredictor:
    def __init__(self):
        self.stock_fetcher = StockDataFetcher()
        self.revenue_fetcher = RevenueDataFetcher()
        self.news_analyzer = NewsSentimentAnalyzer()
        self.tech_indicators = TechnicalIndicators()
        self.macro_analyzer = MacroEconomicsAnalyzer()
        self.valuation_analyzer = ValuationAnalyzer()

    def predict(self, stock_id, stock_name=None):
        """
        預測股票明日漲跌

        Args:
            stock_id: 股票代號
            stock_name: 股票名稱

        Returns:
            dict: 預測結果
        """
        try:
            # 1. 獲取股價資料並計算技術指標
            stock_data = self.stock_fetcher.get_stock_data(stock_id, period='6mo')
            if stock_data is None or stock_data.empty:
                return {
                    'error': '無法獲取股價資料',
                    'prediction': 'unknown',
                    'confidence': 0
                }

            technical_analysis = self.tech_indicators.analyze_technical_signals(stock_data)

            # 2. 分析營收表現
            revenue_analysis = self.revenue_fetcher.analyze_revenue_performance(stock_id)

            # 3. 分析新聞情緒
            news_sentiment = self.news_analyzer.analyze_news_sentiment(stock_id, stock_name)

            # 4. 分析總體經濟
            macro_analysis = self.macro_analyzer.analyze_macro_environment(stock_id)

            # 5. 分析估值指標
            valuation_analysis = self.valuation_analyzer.analyze_valuation(stock_id)

            # 6. 綜合評分
            prediction_result = self._calculate_prediction(
                stock_id,
                technical_analysis,
                revenue_analysis,
                news_sentiment,
                macro_analysis,
                valuation_analysis
            )

            # 5. 添加詳細資訊
            prediction_result['details'] = {
                'technical': technical_analysis,
                'revenue': revenue_analysis,
                'news': news_sentiment
            }

            return prediction_result

        except Exception as e:
            print(f"預測錯誤: {str(e)}")
            return {
                'error': str(e),
                'prediction': 'unknown',
                'confidence': 0
            }

    def _calculate_prediction(self, stock_id, technical_analysis, revenue_analysis, news_sentiment, macro_analysis, valuation_analysis):
        """
        計算綜合預測結果

        Args:
            stock_id: 股票代號
            technical_analysis: 技術分析結果
            revenue_analysis: 營收分析結果
            news_sentiment: 新聞情緒分析結果
            macro_analysis: 總體經濟分析結果
            valuation_analysis: 估值分析結果

        Returns:
            dict: 預測結果
        """
        scores = []
        weights = []
        reasons = []
        detailed_reasons = []
        bullish_factors = []  # 利多因素
        bearish_factors = []  # 利空因素

        # 1. 技術面評分 (權重: 35% - 提高短期預測重要性)
        if technical_analysis:
            tech_score = technical_analysis.get('score', 0)
            scores.append(tech_score)
            weights.append(0.35)

            trend = technical_analysis.get('trend', '中性')
            reasons.append(f"技術面{trend} (評分: {tech_score:.2f})")

            # 詳細技術分析原因
            signals = technical_analysis.get('signals', [])
            # 技術分析參考連結
            technical_url = f"https://tw.stock.yahoo.com/quote/{stock_id}.TW/technical-analysis"

            for signal in signals:
                detailed_reasons.append(f"📊 技術面: {signal}")
                if any(keyword in signal for keyword in ['黃金交叉', '多頭', '超賣', '突破']):
                    bullish_factors.append({
                        'text': f"技術面利多: {signal}",
                        'source': 'Yahoo奇摩股市-技術分析',
                        'type': 'technical',
                        'url': technical_url
                    })
                elif any(keyword in signal for keyword in ['死亡交叉', '空頭', '超買', '跌破']):
                    bearish_factors.append({
                        'text': f"技術面利空: {signal}",
                        'source': 'Yahoo奇摩股市-技術分析',
                        'type': 'technical',
                        'url': technical_url
                    })

        # 2. 營收面評分 (權重: 20% - 中長期基本面指標)
        if revenue_analysis:
            revenue_sentiment = revenue_analysis.get('sentiment', 'neutral')
            avg_yoy = revenue_analysis.get('average_yoy', 0)

            # 將營收年增率轉換為評分 (-1 到 1)，使用更保守的轉換
            revenue_score = np.clip(avg_yoy / 50, -1, 1)  # 調整為 ±50% 為極值，更合理

            scores.append(revenue_score)
            weights.append(0.20)

            trend = revenue_analysis.get('trend', '持平')
            reasons.append(f"營收{trend} (年增率: {avg_yoy:.2f}%)")

            # 詳細營收分析原因
            detailed_reasons.append(f"💰 營收表現: {trend}，平均年增率 {avg_yoy:.2f}%")

            if avg_yoy > 10:
                bullish_factors.append({
                    'text': f"營收利多: 年增率達 {avg_yoy:.2f}%，成長強勁",
                    'source': '月營收資料',
                    'type': 'revenue',
                    'url': 'https://mops.twse.com.tw/mops/web/t05st10_ifrs'  # 公開資訊觀測站
                })
            elif avg_yoy < -5:
                bearish_factors.append({
                    'text': f"營收利空: 年增率 {avg_yoy:.2f}%，呈現衰退",
                    'source': '月營收資料',
                    'type': 'revenue',
                    'url': 'https://mops.twse.com.tw/mops/web/t05st10_ifrs'
                })

        # 3. 新聞面評分 (權重: 15% - 降低新聞雜訊影響)
        if news_sentiment:
            news_score = news_sentiment.get('avg_sentiment_score', 0)
            scores.append(news_score)
            weights.append(0.15)

            description = news_sentiment.get('description', '消息面中性')
            reasons.append(f"新聞情緒: {description} (評分: {news_score:.2f})")

            # 詳細新聞分析原因
            positive_count = news_sentiment.get('positive_count', 0)
            negative_count = news_sentiment.get('negative_count', 0)
            news_list = news_sentiment.get('news_list', [])

            detailed_reasons.append(f"📰 新聞情緒: {description}")

            # 收集正面和負面新聞
            if positive_count > negative_count and news_list:
                # 找出正面新聞
                positive_news = [n for n in news_list if n.get('sentiment') == 'positive']
                for news in positive_news[:3]:  # 最多3則
                    bullish_factors.append({
                        'text': f"新聞利多: {news.get('title', '未知新聞')}",
                        'source': news.get('source', '新聞來源'),
                        'type': 'news',
                        'url': news.get('url', '#'),
                        'date': news.get('date', '')
                    })

            elif negative_count > positive_count and news_list:
                # 找出負面新聞
                negative_news = [n for n in news_list if n.get('sentiment') == 'negative']
                for news in negative_news[:3]:  # 最多3則
                    bearish_factors.append({
                        'text': f"新聞利空: {news.get('title', '未知新聞')}",
                        'source': news.get('source', '新聞來源'),
                        'type': 'news',
                        'url': news.get('url', '#'),
                        'date': news.get('date', '')
                    })

        # 4. 總體經濟評分 (權重: 15% - 總經影響較間接)
        if macro_analysis:
            macro_score = macro_analysis.get('overall_score', 0)
            scores.append(macro_score)
            weights.append(0.15)

            description = macro_analysis.get('description', '總體環境中性')
            reasons.append(f"總體經濟: {description} (評分: {macro_score:.2f})")
            detailed_reasons.append(f"🌐 總體經濟: {description}")

            # 獲取詳細因素
            macro_factors = self.macro_analyzer.get_detailed_factors(macro_analysis)
            for factor in macro_factors:
                if factor['sentiment'] > 0.3:
                    bullish_factors.append({
                        'text': f"總經利多: {factor['text']}",
                        'source': factor['source'],
                        'type': factor['type'],
                        'url': factor['url']
                    })
                elif factor['sentiment'] < -0.3:
                    bearish_factors.append({
                        'text': f"總經利空: {factor['text']}",
                        'source': factor['source'],
                        'type': factor['type'],
                        'url': factor['url']
                    })

        # 5. 估值指標評分 (權重: 15%)
        if valuation_analysis:
            valuation_score = valuation_analysis.get('score', 0)
            scores.append(valuation_score)
            weights.append(0.15)

            description = valuation_analysis.get('description', '估值合理')
            reasons.append(f"估值分析: {description} (評分: {valuation_score:.2f})")
            detailed_reasons.append(f"💰 估值分析: {description}")

            # 獲取詳細估值因素
            valuation_factors = self.valuation_analyzer.get_detailed_factors(valuation_analysis)
            for factor in valuation_factors:
                if factor['sentiment'] > 0.3:
                    bullish_factors.append({
                        'text': f"估值利多: {factor['text']}",
                        'source': factor['source'],
                        'type': factor['type'],
                        'url': factor.get('url'),
                        'description': factor.get('description', '')
                    })
                elif factor['sentiment'] < -0.3:
                    bearish_factors.append({
                        'text': f"估值利空: {factor['text']}",
                        'source': factor['source'],
                        'type': factor['type'],
                        'url': factor.get('url'),
                        'description': factor.get('description', '')
                    })

        # 計算加權平均分數
        if not scores:
            return {
                'prediction': 'unknown',
                'confidence': 0,
                'expected_change': 0,
                'reasons': ['資料不足，無法預測']
            }

        # 正規化權重
        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]

        # 計算最終分數
        final_score = sum(s * w for s, w in zip(scores, normalized_weights))

        # 計算市場波動度（從技術分析中獲取）
        volatility = technical_analysis.get('volatility', 0.02) if technical_analysis else 0.02

        # 動態閾值調整：波動度越高，閾值越高（需要更強的訊號）
        base_threshold = 0.15  # 基礎閾值從 0.2 降到 0.15，更敏感
        dynamic_threshold = base_threshold + (volatility * 2)  # 根據波動度調整
        dynamic_threshold = min(dynamic_threshold, 0.35)  # 最高不超過 0.35

        # 計算指標一致性（多少指標指向同一方向）
        positive_scores = sum(1 for s in scores if s > 0.1)
        negative_scores = sum(1 for s in scores if s < -0.1)
        total_indicators = len(scores)
        consistency = max(positive_scores, negative_scores) / total_indicators if total_indicators > 0 else 0

        # 根據分數判斷預測結果（使用動態閾值）
        if final_score > dynamic_threshold:
            prediction = 'up'
            prediction_text = '上漲'
            # 改進的信心度計算：結合分數強度和指標一致性
            score_confidence = min(abs(final_score) * 80, 80)  # 降低分數的直接影響
            consistency_bonus = consistency * 20  # 一致性可加 0-20 分
            confidence = min(score_confidence + consistency_bonus, 95)  # 最高 95%
        elif final_score < -dynamic_threshold:
            prediction = 'down'
            prediction_text = '下跌'
            score_confidence = min(abs(final_score) * 80, 80)
            consistency_bonus = consistency * 20
            confidence = min(score_confidence + consistency_bonus, 95)
        else:
            prediction = 'neutral'
            prediction_text = '持平'
            # 中性時信心度基於接近中間值的程度
            confidence = max(50 - abs(final_score) * 30, 30)

        # 更保守的預期漲跌幅計算
        expected_change_short = final_score * 2.5  # 明日預期變動 ±2.5%（降低）
        expected_change_long = final_score * 8  # 長期(一週)預期變動 ±8%（降低）

        # 計算止損/止盈建議（基於預期變動和波動度）
        risk_multiplier = 1.5  # 風險倍數
        reward_multiplier = 2.0  # 獲利倍數

        if prediction == 'up':
            # 買進建議：設定止損和止盈
            stop_loss_pct = -abs(expected_change_short * risk_multiplier)  # 止損比預期變動大 1.5 倍
            take_profit_pct = abs(expected_change_short * reward_multiplier)  # 止盈比預期變動大 2 倍
            risk_reward_ratio = abs(take_profit_pct / stop_loss_pct) if stop_loss_pct != 0 else 0
        elif prediction == 'down':
            # 賣出建議：設定止損和止盈（反向）
            stop_loss_pct = abs(expected_change_short * risk_multiplier)  # 止損（價格上漲）
            take_profit_pct = -abs(expected_change_short * reward_multiplier)  # 止盈（價格下跌）
            risk_reward_ratio = abs(take_profit_pct / stop_loss_pct) if stop_loss_pct != 0 else 0
        else:
            # 中性：不建議交易
            stop_loss_pct = 0
            take_profit_pct = 0
            risk_reward_ratio = 0

        return {
            'prediction': prediction,
            'prediction_text': prediction_text,
            'confidence': round(confidence, 2),
            'expected_change': round(expected_change_short, 2),  # 預設為明日預測
            'expected_change_next_day': round(expected_change_short, 2),  # 明確標示：明日
            'expected_change_week': round(expected_change_long, 2),  # 明確標示：一週
            'time_horizon': 'next_day',  # 預測時間範圍
            'time_horizon_text': '明日預估',
            'final_score': round(final_score, 2),
            'dynamic_threshold': round(dynamic_threshold, 3),  # 使用的動態閾值
            'volatility': round(volatility, 4),  # 市場波動度
            'consistency': round(consistency, 2),  # 指標一致性
            'reasons': reasons,
            'detailed_reasons': detailed_reasons,
            'bullish_factors': bullish_factors,
            'bearish_factors': bearish_factors,
            'risk_management': {
                'stop_loss_pct': round(stop_loss_pct, 2),  # 止損百分比
                'take_profit_pct': round(take_profit_pct, 2),  # 止盈百分比
                'risk_reward_ratio': round(risk_reward_ratio, 2),  # 風險報酬比
                'position_size_suggestion': '保守' if confidence < 60 else ('中等' if confidence < 75 else '積極')
            },
            'recommendation': self._get_recommendation(prediction, confidence, bullish_factors, bearish_factors)
        }

    def _get_recommendation(self, prediction, confidence, bullish_factors=None, bearish_factors=None):
        """
        根據預測結果給出投資建議

        Args:
            prediction: 預測結果 ('up', 'down', 'neutral')
            confidence: 信心程度
            bullish_factors: 利多因素列表
            bearish_factors: 利空因素列表

        Returns:
            str: 投資建議
        """
        bullish_count = len(bullish_factors) if bullish_factors else 0
        bearish_count = len(bearish_factors) if bearish_factors else 0

        if prediction == 'up':
            if confidence > 70:
                return f"強烈建議買進。發現 {bullish_count} 項利多因素，多項指標顯示上漲趨勢明確，建議積極布局。"
            elif confidence > 50:
                return f"建議買進。技術面偏多，發現 {bullish_count} 項利多支撐，可分批進場。"
            else:
                return f"可考慮小量買進。雖有 {bullish_count} 項利多，但仍需注意 {bearish_count} 項風險因素。"

        elif prediction == 'down':
            if confidence > 70:
                return f"建議賣出或觀望。發現 {bearish_count} 項利空因素，多項指標顯示下跌風險，建議減碼避險。"
            elif confidence > 50:
                return f"建議減碼或觀望。技術面偏空，有 {bearish_count} 項利空壓力，不宜追高。"
            else:
                return f"建議觀望。雖有 {bearish_count} 項利空，但下跌趨勢尚不明確，靜待時機。"

        else:
            factors_desc = f"目前利多 {bullish_count} 項、利空 {bearish_count} 項，" if bullish_count + bearish_count > 0 else ""
            return f"建議觀望。{factors_desc}多空力量均衡，等待更明確的方向訊號。"

    def get_comprehensive_analysis(self, stock_id, stock_name=None):
        """
        獲取完整的股票分析報告

        Args:
            stock_id: 股票代號
            stock_name: 股票名稱

        Returns:
            dict: 完整分析報告
        """
        try:
            # 獲取基本資訊
            stock_info = self.stock_fetcher.get_stock_info(stock_id)
            latest_price = self.stock_fetcher.get_latest_price(stock_id)

            # 獲取預測結果
            prediction = self.predict(stock_id, stock_name)

            return {
                'stock_id': stock_id,
                'stock_name': stock_name or stock_info.get('name', stock_id) if stock_info else stock_id,
                'stock_info': stock_info,
                'latest_price': latest_price,
                'prediction': prediction
            }

        except Exception as e:
            print(f"獲取完整分析錯誤: {str(e)}")
            return {
                'error': str(e)
            }
