"""
新聞抓取和情緒分析模組
"""
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import re


class NewsSentimentAnalyzer:
    def __init__(self):
        # 定義正面和負面關鍵字
        self.positive_keywords = [
            '上漲', '成長', '獲利', '營收', '突破', '創新高', '買進',
            '看好', '利多', '增加', '提升', '強勁', '擴大', '投資',
            '併購', '合作', '訂單', '展望', '樂觀', '領先'
        ]

        self.negative_keywords = [
            '下跌', '衰退', '虧損', '減少', '下滑', '創新低', '賣出',
            '看壞', '利空', '降低', '疲弱', '縮減', '虧損', '風險',
            '裁員', '罰款', '訴訟', '違規', '悲觀', '落後'
        ]

    def fetch_stock_news(self, stock_id, stock_name=None, limit=10):
        """
        抓取股票相關新聞

        Args:
            stock_id: 股票代號
            stock_name: 股票名稱
            limit: 新聞數量限制

        Returns:
            list: 新聞列表
        """
        try:
            news_list = []

            # 1. 從 Yahoo 股市抓取新聞
            yahoo_news = self._fetch_from_yahoo_tw(stock_id, limit=5)
            news_list.extend(yahoo_news)

            # 2. 從鉅亨網抓取新聞
            cnyes_news = self._fetch_from_cnyes(stock_id, stock_name, limit=5)
            news_list.extend(cnyes_news)

            # 3. 如果新聞數量不足，嘗試用股票名稱搜尋
            if len(news_list) < 3 and stock_name:
                # 嘗試更多來源
                pass

            # 去重複（根據標題）
            seen_titles = set()
            unique_news = []
            for news in news_list:
                if news['title'] not in seen_titles:
                    seen_titles.add(news['title'])
                    unique_news.append(news)

            return unique_news[:limit]

        except Exception as e:
            print(f"抓取新聞錯誤: {str(e)}")
            return []

    def _fetch_from_yahoo_tw(self, stock_id, limit=5):
        """
        從 Yahoo 奇摩股市抓取新聞

        Args:
            stock_id: 股票代號
            limit: 新聞數量限制

        Returns:
            list: 新聞列表
        """
        news_list = []
        try:
            url = f"https://tw.stock.yahoo.com/quote/{stock_id}.TW/news"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code != 200:
                return news_list

            soup = BeautifulSoup(response.text, 'html.parser')

            # Yahoo 股市新聞結構（可能需要根據實際網頁結構調整）
            news_items = soup.find_all('li', class_='js-stream-content')

            if not news_items:
                # 嘗試其他選擇器
                news_items = soup.find_all('div', class_='Ov(h)')[:limit]

            for item in news_items[:limit]:
                try:
                    # 嘗試提取標題
                    title_elem = item.find('h3') or item.find('a')
                    if not title_elem:
                        continue

                    title = title_elem.text.strip()

                    # 嘗試提取連結
                    link_elem = item.find('a')
                    if link_elem and link_elem.get('href'):
                        link = link_elem['href']
                        if not link.startswith('http'):
                            link = 'https://tw.stock.yahoo.com' + link
                    else:
                        link = url

                    # 嘗試提取時間
                    time_elem = item.find('time') or item.find('span', class_='C(#232a31)')
                    if time_elem:
                        date_str = time_elem.text.strip()
                        # 簡化處理，使用今天日期
                        news_date = datetime.now().strftime('%Y-%m-%d')
                    else:
                        news_date = datetime.now().strftime('%Y-%m-%d')

                    news_list.append({
                        'title': title,
                        'date': news_date,
                        'source': 'Yahoo奇摩股市',
                        'url': link
                    })

                except Exception as parse_error:
                    continue

            return news_list

        except Exception as e:
            print(f"從 Yahoo 股市抓取新聞失敗: {str(e)}")
            return news_list

    def _fetch_from_cnyes(self, stock_id, stock_name, limit=5):
        """
        從鉅亨網抓取新聞

        Args:
            stock_id: 股票代號
            stock_name: 股票名稱
            limit: 新聞數量限制

        Returns:
            list: 新聞列表
        """
        news_list = []
        try:
            # 鉅亨網的搜尋頁面
            search_term = stock_name if stock_name else stock_id
            url = f"https://news.cnyes.com/news/cat/tw_stock?q={search_term}"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code != 200:
                return news_list

            soup = BeautifulSoup(response.text, 'html.parser')

            # 鉅亨網新聞結構
            news_items = soup.find_all('div', class_='_2bFl')[:limit]

            if not news_items:
                # 嘗試其他選擇器
                news_items = soup.find_all('a', class_='_1Zdp')[:limit]

            for item in news_items[:limit]:
                try:
                    # 提取標題
                    title_elem = item.find('h3') or item.find('a')
                    if not title_elem:
                        continue

                    title = title_elem.text.strip()

                    # 提取連結
                    link_elem = item.find('a') if item.name != 'a' else item
                    if link_elem and link_elem.get('href'):
                        link = link_elem['href']
                        if not link.startswith('http'):
                            link = 'https://news.cnyes.com' + link
                    else:
                        link = url

                    # 提取時間
                    time_elem = item.find('time') or item.find('span', class_='_3dQ1')
                    if time_elem:
                        date_str = time_elem.text.strip()
                        # 解析時間（簡化處理）
                        news_date = datetime.now().strftime('%Y-%m-%d')
                    else:
                        news_date = datetime.now().strftime('%Y-%m-%d')

                    news_list.append({
                        'title': title,
                        'date': news_date,
                        'source': '鉅亨網',
                        'url': link
                    })

                except Exception as parse_error:
                    continue

            return news_list

        except Exception as e:
            print(f"從鉅亨網抓取新聞失敗: {str(e)}")
            return news_list

    def _fetch_from_google_news(self, query, limit=10):
        """
        從 Google News 抓取新聞 (已棄用，使用其他來源)
        """
        return []


    def analyze_sentiment(self, text):
        """
        分析文本情緒

        Args:
            text: 要分析的文本

        Returns:
            dict: 情緒分析結果
        """
        positive_count = 0
        negative_count = 0

        # 計算正面關鍵字數量
        for keyword in self.positive_keywords:
            positive_count += text.count(keyword)

        # 計算負面關鍵字數量
        for keyword in self.negative_keywords:
            negative_count += text.count(keyword)

        total_count = positive_count + negative_count

        if total_count == 0:
            return {
                'sentiment': 'neutral',
                'score': 0,
                'positive_count': 0,
                'negative_count': 0
            }

        # 計算情緒分數 (-1 到 1)
        score = (positive_count - negative_count) / total_count

        # 判斷情緒
        if score > 0.3:
            sentiment = 'positive'
        elif score < -0.3:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        return {
            'sentiment': sentiment,
            'score': round(score, 2),
            'positive_count': positive_count,
            'negative_count': negative_count
        }

    def analyze_news_sentiment(self, stock_id, stock_name=None):
        """
        分析股票新聞的整體情緒

        Args:
            stock_id: 股票代號
            stock_name: 股票名稱

        Returns:
            dict: 新聞情緒分析結果
        """
        try:
            # 獲取新聞
            news_list = self.fetch_stock_news(stock_id, stock_name)

            if not news_list:
                return None

            # 分析每則新聞的情緒
            sentiments = []
            for news in news_list:
                sentiment = self.analyze_sentiment(news['title'])
                news['sentiment'] = sentiment['sentiment']
                news['sentiment_score'] = sentiment['score']
                sentiments.append(sentiment['score'])

            # 計算平均情緒分數
            avg_sentiment_score = sum(sentiments) / len(sentiments) if sentiments else 0

            # 判斷整體情緒
            positive_news = sum(1 for s in sentiments if s > 0.3)
            negative_news = sum(1 for s in sentiments if s < -0.3)
            neutral_news = len(sentiments) - positive_news - negative_news

            if avg_sentiment_score > 0.3:
                overall_sentiment = 'positive'
                description = '利多消息較多'
            elif avg_sentiment_score < -0.3:
                overall_sentiment = 'negative'
                description = '利空消息較多'
            else:
                overall_sentiment = 'neutral'
                description = '消息面中性'

            return {
                'overall_sentiment': overall_sentiment,
                'avg_sentiment_score': round(avg_sentiment_score, 2),
                'description': description,
                'positive_count': positive_news,
                'negative_count': negative_news,
                'neutral_count': neutral_news,
                'news_list': news_list
            }

        except Exception as e:
            print(f"分析新聞情緒錯誤: {str(e)}")
            return None
