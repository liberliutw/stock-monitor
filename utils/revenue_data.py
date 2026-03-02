"""
營收資料抓取模組 - 主要使用 FinMind API，MOPS/yfinance 作為備援
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import yfinance as yf
from utils.finmind_client import get_client


class RevenueDataFetcher:
    def __init__(self):
        self.mops_url = "https://mops.twse.com.tw"

    def get_monthly_revenue(self, stock_id, year=None, month=None):
        """
        獲取公司月營收資料

        Args:
            stock_id: 股票代號
            year: 年份 (民國年)
            month: 月份

        Returns:
            dict: 營收資訊
        """
        try:
            if year is None or month is None:
                now = datetime.now()
                year = now.year - 1911  # 轉換為民國年
                month = now.month - 1 if now.month > 1 else 12
                if month == 12:
                    year -= 1

            # 先嘗試 FinMind
            result = self._fetch_from_finmind(stock_id, year, month)
            if result:
                return result

            # 備援：MOPS 上市
            result = self._fetch_from_mops_sii(stock_id, year, month)
            if result:
                return result

            # 備援：MOPS 上櫃
            result = self._fetch_from_mops_otc(stock_id, year, month)
            if result:
                return result

            # 備援：yfinance
            result = self._fetch_from_yfinance(stock_id, year, month)
            if result:
                return result

            print(f"警告: 無法找到股票 {stock_id} 在 {year}/{month} 的營收資料")
            return None

        except Exception as e:
            print(f"獲取營收資料錯誤: {str(e)}")
            return None

    def _fetch_from_finmind(self, stock_id, year, month):
        """
        使用 FinMind API 獲取月營收資料

        Args:
            stock_id: 股票代號
            year: 年份 (民國年)
            month: 月份

        Returns:
            dict: 營收資訊，若找不到則回傳 None
        """
        try:
            api = get_client()

            # 民國年轉西元年
            western_year = year + 1911

            # 抓取較大範圍的資料以計算 YoY
            start_date = f"{western_year - 1}-{month:02d}-01"
            end_date = f"{western_year}-{month:02d}-28"

            df = api.taiwan_stock_month_revenue(
                stock_id=str(stock_id),
                start_date=start_date,
            )

            if df is None or df.empty:
                return None

            # 過濾到指定月份
            df['date'] = pd.to_datetime(df['date'])
            target_mask = (df['date'].dt.year == western_year) & (df['date'].dt.month == month)
            target_rows = df[target_mask]

            if target_rows.empty:
                return None

            current = target_rows.iloc[-1]
            current_revenue = float(current['revenue'])

            # 找上月營收
            prev_month = month - 1 if month > 1 else 12
            prev_year = western_year if month > 1 else western_year - 1
            prev_mask = (df['date'].dt.year == prev_year) & (df['date'].dt.month == prev_month)
            prev_rows = df[prev_mask]
            last_month_revenue = float(prev_rows.iloc[-1]['revenue']) if not prev_rows.empty else 0

            # 找去年同月營收
            ly_mask = (df['date'].dt.year == western_year - 1) & (df['date'].dt.month == month)
            ly_rows = df[ly_mask]
            last_year_revenue = float(ly_rows.iloc[-1]['revenue']) if not ly_rows.empty else 0

            # 計算增減率
            mom_change = ((current_revenue - last_month_revenue) / last_month_revenue * 100) if last_month_revenue else 0
            yoy_change = ((current_revenue - last_year_revenue) / last_year_revenue * 100) if last_year_revenue else 0

            return {
                'stock_id': str(stock_id),
                'year': year,
                'month': month,
                'revenue': current_revenue,
                'last_month_revenue': last_month_revenue,
                'last_year_revenue': last_year_revenue,
                'mom_change': round(mom_change, 2),
                'yoy_change': round(yoy_change, 2),
                'cumulative_revenue': current_revenue,
                'cumulative_yoy_change': round(yoy_change, 2),
                'data_source': 'FinMind'
            }

        except Exception as e:
            print(f"FinMind 獲取營收失敗: {str(e)}")
            return None

    def _fetch_from_mops_sii(self, stock_id, year, month):
        """
        從 MOPS 抓取上市公司月營收資料
        """
        try:
            url = f"{self.mops_url}/nas/t21/sii/t21sc03_{year}_{month}_0.html"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=15)
            response.encoding = 'big5'

            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, 'html.parser')
            tables = soup.find_all('table', {'class': 'hasBorder'})

            for table in tables:
                rows = table.find_all('tr')

                for row in rows:
                    cells = row.find_all('td')

                    if len(cells) < 7:
                        continue

                    company_code = cells[0].text.strip()

                    if company_code == stock_id:
                        try:
                            current_revenue = self._parse_number(cells[2].text.strip())
                            last_month_revenue = self._parse_number(cells[3].text.strip())
                            last_year_revenue = self._parse_number(cells[4].text.strip())
                            mom_change = self._parse_percentage(cells[5].text.strip())
                            yoy_change = self._parse_percentage(cells[6].text.strip())

                            cumulative_revenue = self._parse_number(cells[7].text.strip()) if len(cells) > 7 else current_revenue
                            cumulative_yoy_change = self._parse_percentage(cells[9].text.strip()) if len(cells) > 9 else yoy_change

                            return {
                                'stock_id': stock_id,
                                'year': year,
                                'month': month,
                                'revenue': current_revenue,
                                'last_month_revenue': last_month_revenue,
                                'last_year_revenue': last_year_revenue,
                                'mom_change': mom_change,
                                'yoy_change': yoy_change,
                                'cumulative_revenue': cumulative_revenue,
                                'cumulative_yoy_change': cumulative_yoy_change,
                                'data_source': 'MOPS上市'
                            }
                        except Exception as parse_error:
                            print(f"解析營收資料錯誤: {parse_error}")
                            continue

            return None

        except Exception as e:
            print(f"從 MOPS 上市公司抓取營收失敗: {str(e)}")
            return None

    def _fetch_from_mops_otc(self, stock_id, year, month):
        """
        從 MOPS 抓取上櫃公司月營收資料
        """
        try:
            url = f"{self.mops_url}/nas/t21/otc/t21sc03_{year}_{month}_0.html"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=15)
            response.encoding = 'big5'

            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, 'html.parser')
            tables = soup.find_all('table', {'class': 'hasBorder'})

            for table in tables:
                rows = table.find_all('tr')

                for row in rows:
                    cells = row.find_all('td')

                    if len(cells) < 7:
                        continue

                    company_code = cells[0].text.strip()

                    if company_code == stock_id:
                        try:
                            current_revenue = self._parse_number(cells[2].text.strip())
                            last_month_revenue = self._parse_number(cells[3].text.strip())
                            last_year_revenue = self._parse_number(cells[4].text.strip())
                            mom_change = self._parse_percentage(cells[5].text.strip())
                            yoy_change = self._parse_percentage(cells[6].text.strip())

                            cumulative_revenue = self._parse_number(cells[7].text.strip()) if len(cells) > 7 else current_revenue
                            cumulative_yoy_change = self._parse_percentage(cells[9].text.strip()) if len(cells) > 9 else yoy_change

                            return {
                                'stock_id': stock_id,
                                'year': year,
                                'month': month,
                                'revenue': current_revenue,
                                'last_month_revenue': last_month_revenue,
                                'last_year_revenue': last_year_revenue,
                                'mom_change': mom_change,
                                'yoy_change': yoy_change,
                                'cumulative_revenue': cumulative_revenue,
                                'cumulative_yoy_change': cumulative_yoy_change,
                                'data_source': 'MOPS上櫃'
                            }
                        except Exception as parse_error:
                            print(f"解析上櫃營收資料錯誤: {parse_error}")
                            continue

            return None

        except Exception as e:
            print(f"從 MOPS 上櫃公司抓取營收失敗: {str(e)}")
            return None

    def _fetch_from_yfinance(self, stock_id, year, month):
        """
        從 yfinance 抓取財務數據作為備用方案
        """
        try:
            ticker_symbol = f"{stock_id}.TW"
            ticker = yf.Ticker(ticker_symbol)

            financials = ticker.quarterly_financials

            if financials is None or financials.empty:
                ticker_symbol = f"{stock_id}.TWO"
                ticker = yf.Ticker(ticker_symbol)
                financials = ticker.quarterly_financials

            if financials is None or financials.empty:
                return None

            if 'Total Revenue' in financials.index:
                revenue_row = financials.loc['Total Revenue']

                latest_revenue = revenue_row.iloc[0] if len(revenue_row) > 0 else None
                prev_revenue = revenue_row.iloc[1] if len(revenue_row) > 1 else None
                last_year_revenue = revenue_row.iloc[4] if len(revenue_row) > 4 else None

                if latest_revenue is None or pd.isna(latest_revenue):
                    return None

                yoy_change = 0
                if last_year_revenue and not pd.isna(last_year_revenue) and last_year_revenue != 0:
                    yoy_change = ((latest_revenue - last_year_revenue) / last_year_revenue) * 100

                mom_change = 0
                if prev_revenue and not pd.isna(prev_revenue) and prev_revenue != 0:
                    mom_change = ((latest_revenue - prev_revenue) / prev_revenue) * 100

                estimated_monthly_revenue = latest_revenue / 3

                return {
                    'stock_id': stock_id,
                    'year': year,
                    'month': month,
                    'revenue': estimated_monthly_revenue,
                    'last_month_revenue': estimated_monthly_revenue * (1 - mom_change/100) if mom_change != 0 else estimated_monthly_revenue,
                    'last_year_revenue': estimated_monthly_revenue * (1 - yoy_change/100) if yoy_change != 0 else estimated_monthly_revenue,
                    'mom_change': round(mom_change, 2),
                    'yoy_change': round(yoy_change, 2),
                    'cumulative_revenue': estimated_monthly_revenue * month,
                    'cumulative_yoy_change': round(yoy_change, 2),
                    'data_source': 'yfinance (估算)'
                }

            return None

        except Exception as e:
            print(f"從 yfinance 抓取財務數據失敗: {str(e)}")
            return None

    def _parse_number(self, text):
        """解析數字 (處理千分位逗號)"""
        try:
            cleaned = text.replace(',', '').replace(' ', '').strip()
            if not cleaned or cleaned == '-' or cleaned == 'N/A':
                return 0
            return float(cleaned) * 1000  # MOPS 的營收單位是千元
        except:
            return 0

    def _parse_percentage(self, text):
        """解析百分比"""
        try:
            cleaned = text.replace('%', '').replace(',', '').replace(' ', '').strip()
            if not cleaned or cleaned == '-' or cleaned == 'N/A':
                return 0
            return float(cleaned)
        except:
            return 0

    def get_revenue_trend(self, stock_id, months=12):
        """
        獲取營收趨勢資料 - 優先使用 FinMind 批次查詢
        """
        # 先嘗試 FinMind 一次取得所有月份
        try:
            trend = self._get_revenue_trend_finmind(stock_id, months)
            if trend:
                return trend
        except Exception as e:
            print(f"FinMind 營收趨勢查詢失敗，改用逐月查詢: {str(e)}")

        # 備援：逐月查詢
        try:
            now = datetime.now()
            trends = []

            for i in range(months, 0, -1):
                target_date = datetime(now.year, now.month, 1) - pd.DateOffset(months=i)
                year = target_date.year - 1911
                month = target_date.month

                revenue_data = self.get_monthly_revenue(stock_id, year, month)
                if revenue_data:
                    trends.append({
                        'date': f"{target_date.year}-{target_date.month:02d}",
                        'revenue': revenue_data['revenue'],
                        'yoy_change': revenue_data['yoy_change']
                    })

            return trends

        except Exception as e:
            print(f"獲取營收趨勢錯誤: {str(e)}")
            return []

    def _get_revenue_trend_finmind(self, stock_id, months=12):
        """使用 FinMind 一次取得營收趨勢（節省 API 請求次數）"""
        api = get_client()
        now = datetime.now()
        start_date = (now - pd.DateOffset(months=months + 13)).strftime('%Y-%m-%d')

        df = api.taiwan_stock_month_revenue(
            stock_id=str(stock_id),
            start_date=start_date,
        )

        if df is None or df.empty:
            return None

        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')

        # 計算 YoY
        trends = []
        cutoff = now - pd.DateOffset(months=months)

        for _, row in df.iterrows():
            row_date = row['date']
            if row_date < cutoff:
                continue

            revenue = float(row['revenue'])

            # 找去年同月
            ly_mask = (df['date'].dt.year == row_date.year - 1) & (df['date'].dt.month == row_date.month)
            ly_rows = df[ly_mask]
            yoy_change = 0
            if not ly_rows.empty:
                ly_revenue = float(ly_rows.iloc[-1]['revenue'])
                if ly_revenue > 0:
                    yoy_change = ((revenue - ly_revenue) / ly_revenue) * 100

            trends.append({
                'date': row_date.strftime('%Y-%m'),
                'revenue': revenue,
                'yoy_change': round(yoy_change, 2)
            })

        return trends if trends else None

    def analyze_revenue_performance(self, stock_id):
        """
        分析營收表現
        """
        try:
            trends = self.get_revenue_trend(stock_id, months=6)

            if not trends:
                return None

            recent_revenues = [t['revenue'] for t in trends]
            recent_yoy = [t['yoy_change'] for t in trends]

            avg_yoy = sum(recent_yoy) / len(recent_yoy)

            if avg_yoy > 15:
                trend = "強勁成長"
                sentiment = "positive"
            elif avg_yoy > 5:
                trend = "穩定成長"
                sentiment = "positive"
            elif avg_yoy > -5:
                trend = "持平"
                sentiment = "neutral"
            else:
                trend = "衰退"
                sentiment = "negative"

            return {
                'average_yoy': round(avg_yoy, 2),
                'trend': trend,
                'sentiment': sentiment,
                'latest_revenue': recent_revenues[-1],
                'revenue_data': trends
            }

        except Exception as e:
            print(f"分析營收表現錯誤: {str(e)}")
            return None
