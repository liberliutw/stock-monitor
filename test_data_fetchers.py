"""
測試營收和新聞資料抓取功能
"""
import sys
from utils.revenue_data import RevenueDataFetcher
from utils.news_sentiment import NewsSentimentAnalyzer

def test_revenue_fetcher():
    """測試營收資料抓取"""
    print("=" * 60)
    print("測試營收資料抓取功能")
    print("=" * 60)

    fetcher = RevenueDataFetcher()

    # 測試台積電 (2330)
    test_stocks = [
        ('2330', '台積電'),
        ('2412', '中華電信'),
        ('3454', '晶睿')
    ]

    for stock_id, stock_name in test_stocks:
        print(f"\n測試股票: {stock_name} ({stock_id})")
        print("-" * 60)

        # 獲取最新月營收
        revenue_data = fetcher.get_monthly_revenue(stock_id)

        if revenue_data:
            print(f"✓ 成功獲取營收資料")
            print(f"  資料來源: {revenue_data.get('data_source', '未知')}")
            print(f"  年月: {revenue_data['year']}/{revenue_data['month']}")
            print(f"  當月營收: {revenue_data['revenue']:,.0f} 元")
            print(f"  月增率: {revenue_data['mom_change']:.2f}%")
            print(f"  年增率: {revenue_data['yoy_change']:.2f}%")
            print(f"  累計營收: {revenue_data['cumulative_revenue']:,.0f} 元")
            print(f"  累計年增率: {revenue_data['cumulative_yoy_change']:.2f}%")
        else:
            print(f"✗ 無法獲取營收資料")

        # 測試營收分析
        analysis = fetcher.analyze_revenue_performance(stock_id)
        if analysis:
            print(f"\n營收分析:")
            print(f"  趨勢: {analysis['trend']}")
            print(f"  平均年增率: {analysis['average_yoy']:.2f}%")
            print(f"  情緒: {analysis['sentiment']}")

        print()

def test_news_fetcher():
    """測試新聞抓取"""
    print("=" * 60)
    print("測試新聞抓取功能")
    print("=" * 60)

    analyzer = NewsSentimentAnalyzer()

    # 測試台積電 (2330)
    test_stocks = [
        ('2330', '台積電'),
        ('2412', '中華電信')
    ]

    for stock_id, stock_name in test_stocks:
        print(f"\n測試股票: {stock_name} ({stock_id})")
        print("-" * 60)

        # 獲取新聞
        news_list = analyzer.fetch_stock_news(stock_id, stock_name, limit=5)

        if news_list:
            print(f"✓ 成功獲取 {len(news_list)} 則新聞")
            for i, news in enumerate(news_list, 1):
                print(f"\n新聞 {i}:")
                print(f"  標題: {news['title'][:60]}...")
                print(f"  來源: {news['source']}")
                print(f"  日期: {news['date']}")
                print(f"  連結: {news['url'][:80]}...")
        else:
            print(f"✗ 無法獲取新聞")

        # 測試情緒分析
        sentiment_analysis = analyzer.analyze_news_sentiment(stock_id, stock_name)
        if sentiment_analysis:
            print(f"\n新聞情緒分析:")
            print(f"  整體情緒: {sentiment_analysis['overall_sentiment']}")
            print(f"  平均分數: {sentiment_analysis['avg_sentiment_score']:.2f}")
            print(f"  描述: {sentiment_analysis['description']}")
            print(f"  正面新聞: {sentiment_analysis['positive_count']} 則")
            print(f"  負面新聞: {sentiment_analysis['negative_count']} 則")
            print(f"  中性新聞: {sentiment_analysis['neutral_count']} 則")

        print()

if __name__ == '__main__':
    print("\n🧪 開始測試資料抓取功能\n")

    # 測試營收抓取
    test_revenue_fetcher()

    # 測試新聞抓取
    test_news_fetcher()

    print("\n✅ 測試完成!")
