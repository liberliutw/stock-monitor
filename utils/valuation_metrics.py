"""
估值指標分析模組
分析股票的估值水準，包括 P/E、P/B、殖利率等
主要使用 FinMind API，yfinance 作為備援
"""

import yfinance as yf
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from utils.finmind_client import get_client


class ValuationAnalyzer:
    """估值分析器"""

    def __init__(self):
        pass

    def get_valuation_metrics(self, stock_id):
        """
        獲取估值指標

        Args:
            stock_id: 股票代碼

        Returns:
            dict: 估值指標
        """
        # 先嘗試 FinMind
        try:
            metrics = self._get_metrics_finmind(stock_id)
            if metrics:
                return metrics
        except Exception as e:
            print(f"FinMind 獲取估值失敗，切換至 yfinance: {str(e)}")

        # 備援：yfinance
        return self._get_metrics_yfinance(stock_id)

    def _get_metrics_finmind(self, stock_id):
        """使用 FinMind API 獲取估值指標"""
        api = get_client()
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date_recent = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        start_date_year = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

        # 取得 PER/PBR/殖利率
        df = api.taiwan_stock_per_pbr(
            stock_id=str(stock_id),
            start_date=start_date_recent,
            end_date=end_date
        )

        if df is None or df.empty:
            return None

        latest = df.iloc[-1]
        metrics = {}

        # 1. 本益比
        pe_ratio = latest.get('PER')
        if pd.notna(pe_ratio) and float(pe_ratio) != 0:
            metrics['pe_ratio'] = round(float(pe_ratio), 2)
            metrics['pe_analysis'] = self._analyze_pe(float(pe_ratio))

        # 2. 股價淨值比
        pb_ratio = latest.get('PBR')
        if pd.notna(pb_ratio) and float(pb_ratio) != 0:
            metrics['pb_ratio'] = round(float(pb_ratio), 2)
            metrics['pb_analysis'] = self._analyze_pb(float(pb_ratio))

        # 3. 殖利率
        dividend_yield = latest.get('dividend_yield')
        if pd.notna(dividend_yield) and float(dividend_yield) != 0:
            metrics['dividend_yield'] = round(float(dividend_yield), 2)
            metrics['dividend_analysis'] = self._analyze_dividend(float(dividend_yield))

        # 4. 價格位置 — 用 FinMind 日K線算年度高低點
        try:
            price_df = api.taiwan_stock_daily(
                stock_id=str(stock_id),
                start_date=start_date_year,
                end_date=end_date
            )
            if price_df is not None and not price_df.empty:
                current_price = float(price_df.iloc[-1]['close'])
                year_high = float(price_df['max'].max())
                year_low = float(price_df['min'].min())

                if year_high > year_low:
                    position = ((current_price - year_low) / (year_high - year_low)) * 100
                    metrics['price_position'] = round(position, 1)
                    metrics['year_high'] = round(year_high, 2)
                    metrics['year_low'] = round(year_low, 2)
        except Exception:
            pass

        return metrics if metrics else None

    def _get_metrics_yfinance(self, stock_id):
        """使用 yfinance 獲取估值指標（備援）"""
        try:
            ticker_symbol = f"{stock_id}.TW"
            ticker = yf.Ticker(ticker_symbol)
            info = ticker.info

            hist = ticker.history(period='1y')

            metrics = {}

            pe_ratio = info.get('trailingPE') or info.get('forwardPE')
            if pe_ratio:
                metrics['pe_ratio'] = round(pe_ratio, 2)
                metrics['pe_analysis'] = self._analyze_pe(pe_ratio)

            pb_ratio = info.get('priceToBook')
            if pb_ratio:
                metrics['pb_ratio'] = round(pb_ratio, 2)
                metrics['pb_analysis'] = self._analyze_pb(pb_ratio)

            dividend_yield = info.get('dividendYield')
            if dividend_yield:
                metrics['dividend_yield'] = round(dividend_yield * 100, 2)
                metrics['dividend_analysis'] = self._analyze_dividend(dividend_yield * 100)

            eps = info.get('trailingEps')
            if eps:
                metrics['eps'] = round(eps, 2)

            market_cap = info.get('marketCap')
            if market_cap:
                metrics['market_cap'] = market_cap

            if not hist.empty:
                current_price = hist['Close'].iloc[-1]
                year_high = hist['High'].max()
                year_low = hist['Low'].min()

                if year_high > year_low:
                    position = ((current_price - year_low) / (year_high - year_low)) * 100
                    metrics['price_position'] = round(position, 1)
                    metrics['year_high'] = round(year_high, 2)
                    metrics['year_low'] = round(year_low, 2)

            return metrics

        except Exception as e:
            print(f"yfinance 獲取估值指標失敗: {e}")
            return {}

    def _analyze_pe(self, pe_ratio):
        """
        分析本益比水準

        Args:
            pe_ratio: 本益比

        Returns:
            dict: 分析結果
        """
        if pe_ratio < 0:
            return {
                'level': '負值',
                'description': '公司虧損，本益比為負',
                'sentiment': -1
            }
        elif pe_ratio < 10:
            return {
                'level': '低估',
                'description': '本益比偏低，可能被低估或產業前景不佳',
                'sentiment': 0.5
            }
        elif pe_ratio < 15:
            return {
                'level': '合理偏低',
                'description': '本益比合理偏低，估值具吸引力',
                'sentiment': 0.7
            }
        elif pe_ratio < 25:
            return {
                'level': '合理',
                'description': '本益比在合理範圍',
                'sentiment': 0
            }
        elif pe_ratio < 40:
            return {
                'level': '偏高',
                'description': '本益比偏高，市場預期成長或有泡沫疑慮',
                'sentiment': -0.3
            }
        else:
            return {
                'level': '高估',
                'description': '本益比過高，估值偏貴',
                'sentiment': -0.7
            }

    def _analyze_pb(self, pb_ratio):
        """
        分析股價淨值比

        Args:
            pb_ratio: 股價淨值比

        Returns:
            dict: 分析結果
        """
        if pb_ratio < 0.8:
            return {
                'level': '低估',
                'description': '股價低於淨值，可能被低估',
                'sentiment': 0.7
            }
        elif pb_ratio < 1.5:
            return {
                'level': '合理',
                'description': '股價淨值比合理',
                'sentiment': 0
            }
        elif pb_ratio < 3:
            return {
                'level': '偏高',
                'description': '股價淨值比偏高',
                'sentiment': -0.3
            }
        else:
            return {
                'level': '高估',
                'description': '股價遠高於淨值，估值偏貴',
                'sentiment': -0.7
            }

    def _analyze_dividend(self, dividend_yield):
        """
        分析殖利率

        Args:
            dividend_yield: 殖利率 (%)

        Returns:
            dict: 分析結果
        """
        if dividend_yield < 1:
            return {
                'level': '低',
                'description': '殖利率偏低',
                'sentiment': -0.2
            }
        elif dividend_yield < 3:
            return {
                'level': '一般',
                'description': '殖利率一般',
                'sentiment': 0
            }
        elif dividend_yield < 5:
            return {
                'level': '不錯',
                'description': '殖利率不錯，具配息吸引力',
                'sentiment': 0.5
            }
        else:
            return {
                'level': '高',
                'description': '殖利率高，配息吸引力強',
                'sentiment': 0.7
            }

    def analyze_valuation(self, stock_id):
        """
        綜合分析估值

        Args:
            stock_id: 股票代碼

        Returns:
            dict: 綜合估值分析
        """
        metrics = self.get_valuation_metrics(stock_id)

        if not metrics:
            return {
                'score': 0,
                'description': '無法獲取估值資料',
                'metrics': {}
            }

        # 計算綜合評分
        scores = []
        weights = []

        # P/E 評分 (權重 40%)
        if 'pe_analysis' in metrics:
            scores.append(metrics['pe_analysis']['sentiment'])
            weights.append(0.4)

        # P/B 評分 (權重 30%)
        if 'pb_analysis' in metrics:
            scores.append(metrics['pb_analysis']['sentiment'])
            weights.append(0.3)

        # 殖利率評分 (權重 30%)
        if 'dividend_analysis' in metrics:
            scores.append(metrics['dividend_analysis']['sentiment'])
            weights.append(0.3)

        # 計算加權平均
        if scores:
            total_weight = sum(weights)
            normalized_weights = [w / total_weight for w in weights]
            final_score = sum(s * w for s, w in zip(scores, normalized_weights))
        else:
            final_score = 0

        # 生成描述
        if final_score > 0.5:
            description = '估值偏低，具投資價值'
        elif final_score > 0:
            description = '估值合理偏低'
        elif final_score > -0.5:
            description = '估值合理偏高'
        else:
            description = '估值偏高，股價偏貴'

        return {
            'score': round(final_score, 3),
            'description': description,
            'metrics': metrics
        }

    def get_detailed_factors(self, analysis):
        """
        獲取詳細估值因素

        Args:
            analysis: 估值分析結果

        Returns:
            list: 因素列表
        """
        factors = []
        metrics = analysis.get('metrics', {})

        # P/E 因素
        if 'pe_ratio' in metrics and 'pe_analysis' in metrics:
            pe = metrics['pe_ratio']
            pe_ana = metrics['pe_analysis']
            factor_text = f"本益比 {pe:.2f} ({pe_ana['level']})"
            factors.append({
                'text': factor_text,
                'source': '估值分析',
                'type': 'valuation',
                'url': 'https://www.twse.com.tw/',
                'sentiment': pe_ana['sentiment'],
                'description': pe_ana['description']
            })

        # P/B 因素
        if 'pb_ratio' in metrics and 'pb_analysis' in metrics:
            pb = metrics['pb_ratio']
            pb_ana = metrics['pb_analysis']
            factor_text = f"股價淨值比 {pb:.2f} ({pb_ana['level']})"
            factors.append({
                'text': factor_text,
                'source': '估值分析',
                'type': 'valuation',
                'url': 'https://www.twse.com.tw/',
                'sentiment': pb_ana['sentiment'],
                'description': pb_ana['description']
            })

        # 殖利率因素
        if 'dividend_yield' in metrics and 'dividend_analysis' in metrics:
            dy = metrics['dividend_yield']
            dy_ana = metrics['dividend_analysis']
            factor_text = f"殖利率 {dy:.2f}% ({dy_ana['level']})"
            factors.append({
                'text': factor_text,
                'source': '估值分析',
                'type': 'valuation',
                'url': 'https://www.twse.com.tw/',
                'sentiment': dy_ana['sentiment'],
                'description': dy_ana['description']
            })

        # 價格位置
        if 'price_position' in metrics:
            pos = metrics['price_position']
            if pos > 80:
                sentiment = -0.5
                desc = '股價接近年度高點'
            elif pos > 60:
                sentiment = -0.2
                desc = '股價偏高'
            elif pos > 40:
                sentiment = 0
                desc = '股價居中'
            elif pos > 20:
                sentiment = 0.2
                desc = '股價偏低'
            else:
                sentiment = 0.5
                desc = '股價接近年度低點'

            factor_text = f"年度價格區間位置 {pos:.1f}%"
            factors.append({
                'text': factor_text,
                'source': '價格分析',
                'type': 'valuation',
                'url': None,
                'sentiment': sentiment,
                'description': desc
            })

        return factors
