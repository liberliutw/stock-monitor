"""
總體經濟指標分析模組
獲取並分析影響台股的總體經濟指標
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


class MacroEconomicsAnalyzer:
    """總體經濟分析器"""

    def __init__(self):
        # 主要指數代碼
        self.indices = {
            'TAIEX': '^TWII',           # 台灣加權指數
            'SP500': '^GSPC',           # 標普500
            'NASDAQ': '^IXIC',          # NASDAQ
            'SOX': '^SOX',              # 費城半導體指數
            'USD_TWD': 'TWD=X'          # 美元兌台幣
        }

    def get_index_trend(self, symbol, period='1mo'):
        """
        獲取指數趨勢

        Args:
            symbol: 指數代碼
            period: 時間週期

        Returns:
            dict: 趨勢分析結果
        """
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)

            if hist.empty:
                return None

            # 計算變化
            latest = hist['Close'].iloc[-1]
            previous = hist['Close'].iloc[0]
            change = latest - previous
            change_pct = (change / previous) * 100

            # 計算短期趨勢（5日）
            if len(hist) >= 5:
                ma5 = hist['Close'].tail(5).mean()
                trend_5d = 'up' if latest > ma5 else 'down'
            else:
                trend_5d = 'neutral'

            # 判斷整體趨勢
            if change_pct > 2:
                trend = '強勢上漲'
                sentiment = 1
            elif change_pct > 0:
                trend = '溫和上漲'
                sentiment = 0.5
            elif change_pct > -2:
                trend = '溫和下跌'
                sentiment = -0.5
            else:
                trend = '明顯下跌'
                sentiment = -1

            return {
                'latest': round(latest, 2),
                'change': round(change, 2),
                'change_pct': round(change_pct, 2),
                'trend': trend,
                'trend_5d': trend_5d,
                'sentiment': sentiment
            }
        except Exception as e:
            print(f"獲取指數 {symbol} 失敗: {e}")
            return None

    def analyze_macro_environment(self, stock_id):
        """
        分析總體經濟環境

        Args:
            stock_id: 股票代碼（用於判斷產業）

        Returns:
            dict: 總體經濟分析結果
        """
        results = {}

        # 1. 台灣大盤
        taiex = self.get_index_trend(self.indices['TAIEX'])
        if taiex:
            results['taiex'] = taiex

        # 2. 美股市場
        sp500 = self.get_index_trend(self.indices['SP500'])
        if sp500:
            results['sp500'] = sp500

        nasdaq = self.get_index_trend(self.indices['NASDAQ'])
        if nasdaq:
            results['nasdaq'] = nasdaq

        # 3. 半導體指數（對科技股特別重要）
        sox = self.get_index_trend(self.indices['SOX'])
        if sox:
            results['sox'] = sox

        # 4. 匯率
        usd_twd = self.get_index_trend(self.indices['USD_TWD'])
        if usd_twd:
            results['usd_twd'] = usd_twd

        # 計算綜合評分
        sentiment_score = self._calculate_macro_score(results, stock_id)

        return {
            'indices': results,
            'overall_score': sentiment_score,
            'description': self._get_macro_description(sentiment_score)
        }

    def _calculate_macro_score(self, results, stock_id):
        """
        計算總體經濟綜合評分

        Args:
            results: 各指數結果
            stock_id: 股票代碼

        Returns:
            float: 評分 (-1 到 1)
        """
        scores = []
        weights = []

        # 台灣大盤 (權重 40%)
        if 'taiex' in results:
            scores.append(results['taiex']['sentiment'])
            weights.append(0.4)

        # 美股影響 (權重 30%)
        us_sentiment = 0
        us_count = 0
        if 'sp500' in results:
            us_sentiment += results['sp500']['sentiment']
            us_count += 1
        if 'nasdaq' in results:
            us_sentiment += results['nasdaq']['sentiment']
            us_count += 1

        if us_count > 0:
            scores.append(us_sentiment / us_count)
            weights.append(0.3)

        # 半導體指數 (對科技股權重 20%，其他 10%)
        if 'sox' in results:
            # 判斷是否為科技相關股票（簡化判斷）
            is_tech = stock_id in ['2330', '2454', '2379', '3034', '2303', '3008',
                                   '2317', '2382', '2395', '3711', '6505']
            weight = 0.2 if is_tech else 0.1
            scores.append(results['sox']['sentiment'])
            weights.append(weight)

        # 匯率 (權重 10%，台幣升值對出口股不利)
        if 'usd_twd' in results:
            # 匯率上升(台幣貶值)對出口股有利
            scores.append(results['usd_twd']['sentiment'])
            weights.append(0.1)

        # 計算加權平均
        if not scores:
            return 0

        total_weight = sum(weights)
        if total_weight == 0:
            return 0

        normalized_weights = [w / total_weight for w in weights]
        final_score = sum(s * w for s, w in zip(scores, normalized_weights))

        return round(final_score, 3)

    def _get_macro_description(self, score):
        """
        根據評分獲取描述

        Args:
            score: 評分

        Returns:
            str: 描述
        """
        if score > 0.5:
            return '總體經濟環境良好，市場氣氛樂觀'
        elif score > 0:
            return '總體經濟環境偏正面'
        elif score > -0.5:
            return '總體經濟環境偏負面'
        else:
            return '總體經濟環境不佳，市場氣氛悲觀'

    def get_detailed_factors(self, results):
        """
        獲取詳細影響因素

        Args:
            results: 分析結果

        Returns:
            list: 影響因素列表
        """
        factors = []
        indices = results.get('indices', {})

        # 台灣大盤
        if 'taiex' in indices:
            taiex = indices['taiex']
            factor_text = f"台股大盤{taiex['trend']} ({taiex['change_pct']:+.2f}%)"
            factors.append({
                'text': factor_text,
                'source': '台灣證券交易所',
                'type': 'macro',
                'url': 'https://www.twse.com.tw/',
                'sentiment': taiex['sentiment']
            })

        # 美股
        if 'sp500' in indices:
            sp500 = indices['sp500']
            factor_text = f"美股S&P 500 {sp500['trend']} ({sp500['change_pct']:+.2f}%)"
            factors.append({
                'text': factor_text,
                'source': 'S&P 500 Index',
                'type': 'macro',
                'url': 'https://www.spglobal.com/',
                'sentiment': sp500['sentiment']
            })

        # 半導體指數
        if 'sox' in indices:
            sox = indices['sox']
            factor_text = f"費城半導體指數{sox['trend']} ({sox['change_pct']:+.2f}%)"
            factors.append({
                'text': factor_text,
                'source': 'Philadelphia Semiconductor Index',
                'type': 'macro',
                'url': 'https://www.marketwatch.com/',
                'sentiment': sox['sentiment']
            })

        # 匯率
        if 'usd_twd' in indices:
            usd_twd = indices['usd_twd']
            factor_text = f"美元兌台幣{usd_twd['trend']} ({usd_twd['change_pct']:+.2f}%)"
            factors.append({
                'text': factor_text,
                'source': '外匯市場',
                'type': 'macro',
                'url': 'https://rate.bot.com.tw/',
                'sentiment': usd_twd['sentiment']
            })

        return factors
