"""
股價資料抓取模組 - 主要使用 FinMind API，yfinance 作為備援
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from utils.finmind_client import get_client


# period 字串對應天數
PERIOD_DAYS = {
    '1mo': 30,
    '3mo': 90,
    '6mo': 180,
    '1y': 365,
    '2y': 730,
    '5y': 1825,
}


class StockDataFetcher:
    def __init__(self):
        self.tw_suffix = '.TW'  # 台灣上市
        self.two_suffix = '.TWO'  # 台灣上櫃

    def get_stock_data(self, stock_id, period='3mo'):
        """
        獲取股票歷史資料

        Args:
            stock_id: 股票代號 (例如: 2330)
            period: 時間範圍 ('1mo', '3mo', '6mo', '1y', '2y', '5y')

        Returns:
            DataFrame: 包含 Date, Open, High, Low, Close, Volume
        """
        # 先嘗試 FinMind
        try:
            df = self._get_stock_data_finmind(stock_id, period)
            if df is not None and not df.empty:
                return df
        except Exception as e:
            print(f"FinMind 獲取股價失敗，切換至 yfinance: {str(e)}")

        # 備援：yfinance
        return self._get_stock_data_yfinance(stock_id, period)

    def _get_stock_data_finmind(self, stock_id, period='3mo'):
        """使用 FinMind API 獲取股價資料"""
        api = get_client()
        days = PERIOD_DAYS.get(period, 90)
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        end_date = datetime.now().strftime('%Y-%m-%d')

        df = api.taiwan_stock_daily(
            stock_id=str(stock_id),
            start_date=start_date,
            end_date=end_date
        )

        if df is None or df.empty:
            return None

        # 欄位對應：FinMind → 系統標準格式
        df = df.rename(columns={
            'date': 'Date',
            'open': 'Open',
            'max': 'High',
            'min': 'Low',
            'close': 'Close',
            'Trading_Volume': 'Volume',
        })
        df['Date'] = pd.to_datetime(df['Date'])
        df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
        return df

    def _get_stock_data_yfinance(self, stock_id, period='3mo'):
        """使用 yfinance 獲取股價資料（備援）"""
        try:
            ticker = f"{stock_id}{self.tw_suffix}"
            stock = yf.Ticker(ticker)
            df = stock.history(period=period)

            if df.empty:
                ticker = f"{stock_id}{self.two_suffix}"
                stock = yf.Ticker(ticker)
                df = stock.history(period=period)

            if df.empty:
                return None

            df = df.reset_index()
            df.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'Stock Splits']
            df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
            return df

        except Exception as e:
            print(f"yfinance 獲取股價資料錯誤: {str(e)}")
            return None

    def get_stock_info(self, stock_id):
        """
        獲取股票基本資訊

        Args:
            stock_id: 股票代號

        Returns:
            dict: 股票資訊
        """
        # 先嘗試 FinMind 取得 PER/PBR/殖利率
        try:
            info = self._get_stock_info_finmind(stock_id)
            if info:
                return info
        except Exception as e:
            print(f"FinMind 獲取股票資訊失敗，切換至 yfinance: {str(e)}")

        # 備援：yfinance
        return self._get_stock_info_yfinance(stock_id)

    def _get_stock_info_finmind(self, stock_id):
        """使用 FinMind API 獲取股票資訊"""
        api = get_client()

        # 取得最近的 PER/PBR 資料
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

        df = api.taiwan_stock_per_pbr(
            stock_id=str(stock_id),
            start_date=start_date,
            end_date=end_date
        )

        if df is None or df.empty:
            return None

        latest = df.iloc[-1]

        # 嘗試取得股票名稱
        name = str(stock_id)
        try:
            info_df = api.taiwan_stock_info()
            if info_df is not None and not info_df.empty:
                match = info_df[info_df['stock_id'] == str(stock_id)]
                if not match.empty:
                    name = match.iloc[0].get('stock_name', str(stock_id))
        except Exception:
            pass

        return {
            'name': name,
            'sector': 'N/A',
            'industry': 'N/A',
            'market_cap': 'N/A',
            'pe_ratio': float(latest.get('PER', 0)) if pd.notna(latest.get('PER')) else 'N/A',
            'dividend_yield': float(latest.get('dividend_yield', 0)) / 100 if pd.notna(latest.get('dividend_yield')) else 'N/A',
        }

    def _get_stock_info_yfinance(self, stock_id):
        """使用 yfinance 獲取股票資訊（備援）"""
        try:
            ticker = f"{stock_id}{self.tw_suffix}"
            stock = yf.Ticker(ticker)
            info = stock.info

            if not info:
                ticker = f"{stock_id}{self.two_suffix}"
                stock = yf.Ticker(ticker)
                info = stock.info

            return {
                'name': info.get('longName', info.get('shortName', 'N/A')),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'dividend_yield': info.get('dividendYield', 'N/A')
            }

        except Exception as e:
            print(f"yfinance 獲取股票資訊錯誤: {str(e)}")
            return None

    def get_latest_price(self, stock_id):
        """
        獲取最新股價

        Args:
            stock_id: 股票代號

        Returns:
            dict: 包含最新價格和變動資訊
        """
        try:
            df = self.get_stock_data(stock_id, period='1mo')
            if df is None or df.empty:
                return None

            latest = df.iloc[-1]
            previous = df.iloc[-2] if len(df) > 1 else latest

            change = latest['Close'] - previous['Close']
            change_percent = (change / previous['Close']) * 100

            date_val = latest['Date']
            if isinstance(date_val, str):
                date_str = date_val
            else:
                date_str = date_val.strftime('%Y-%m-%d')

            return {
                'price': round(float(latest['Close']), 2),
                'change': round(float(change), 2),
                'change_percent': round(float(change_percent), 2),
                'volume': int(latest['Volume']),
                'date': date_str
            }

        except Exception as e:
            print(f"獲取最新股價錯誤: {str(e)}")
            return None
