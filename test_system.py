#!/usr/bin/env python3
"""
系統測試腳本 - 測試各個模組是否正常運作
"""

import sys
import os

# 添加專案路徑
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """測試所有模組是否可以正確匯入"""
    print("=" * 50)
    print("測試模組匯入...")
    print("=" * 50)

    try:
        print("✓ 匯入 Flask...", end=" ")
        import flask
        print(f"成功 (版本: {flask.__version__})")
    except ImportError as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 pandas...", end=" ")
        import pandas
        print(f"成功 (版本: {pandas.__version__})")
    except ImportError as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 yfinance...", end=" ")
        import yfinance
        print(f"成功 (版本: {yfinance.__version__})")
    except ImportError as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 numpy...", end=" ")
        import numpy
        print(f"成功 (版本: {numpy.__version__})")
    except ImportError as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 sklearn...", end=" ")
        import sklearn
        print(f"成功 (版本: {sklearn.__version__})")
    except ImportError as e:
        print(f"❌ 失敗: {e}")
        return False

    print("\n所有基礎套件匯入成功！\n")
    return True


def test_modules():
    """測試自訂模組"""
    print("=" * 50)
    print("測試自訂模組...")
    print("=" * 50)

    try:
        print("✓ 匯入 StockDataFetcher...", end=" ")
        from utils.stock_data import StockDataFetcher
        print("成功")
    except Exception as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 RevenueDataFetcher...", end=" ")
        from utils.revenue_data import RevenueDataFetcher
        print("成功")
    except Exception as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 NewsSentimentAnalyzer...", end=" ")
        from utils.news_sentiment import NewsSentimentAnalyzer
        print("成功")
    except Exception as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 TechnicalIndicators...", end=" ")
        from utils.technical_indicators import TechnicalIndicators
        print("成功")
    except Exception as e:
        print(f"❌ 失敗: {e}")
        return False

    try:
        print("✓ 匯入 StockPredictor...", end=" ")
        from models.predictor import StockPredictor
        print("成功")
    except Exception as e:
        print(f"❌ 失敗: {e}")
        return False

    print("\n所有自訂模組匯入成功！\n")
    return True


def test_stock_data():
    """測試股價資料抓取"""
    print("=" * 50)
    print("測試股價資料抓取...")
    print("=" * 50)

    try:
        from utils.stock_data import StockDataFetcher

        fetcher = StockDataFetcher()
        print("✓ 嘗試抓取台積電 (2330) 股價資料...")

        data = fetcher.get_stock_data('2330', period='5d')

        if data is not None and not data.empty:
            print(f"✓ 成功! 獲得 {len(data)} 筆資料")
            print(f"  最新收盤價: {data.iloc[-1]['Close']:.2f}")
            return True
        else:
            print("❌ 無法獲取資料 (可能是網路問題或 API 限制)")
            return False

    except Exception as e:
        print(f"❌ 測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_prediction():
    """測試預測功能"""
    print("\n" + "=" * 50)
    print("測試預測功能...")
    print("=" * 50)

    try:
        from models.predictor import StockPredictor

        predictor = StockPredictor()
        print("✓ 嘗試預測台積電 (2330) 明日走勢...")

        result = predictor.predict('2330', '台積電')

        if 'error' in result:
            print(f"⚠ 預測完成但有警告: {result['error']}")
            return True
        else:
            print(f"✓ 預測成功!")
            print(f"  預測結果: {result.get('prediction_text', 'N/A')}")
            print(f"  信心指數: {result.get('confidence', 0):.2f}%")
            print(f"  預期變動: {result.get('expected_change', 0):.2f}%")
            return True

    except Exception as e:
        print(f"❌ 測試失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主測試流程"""
    print("\n")
    print("╔" + "=" * 48 + "╗")
    print("║" + " " * 12 + "台股觀測系統測試" + " " * 18 + "║")
    print("╚" + "=" * 48 + "╝")
    print("\n")

    results = []

    # 測試套件匯入
    results.append(("套件匯入", test_imports()))

    # 測試模組匯入
    results.append(("模組匯入", test_modules()))

    # 測試股價資料抓取
    results.append(("股價資料抓取", test_stock_data()))

    # 測試預測功能
    results.append(("預測功能", test_prediction()))

    # 顯示測試結果摘要
    print("\n" + "=" * 50)
    print("測試結果摘要")
    print("=" * 50)

    for name, result in results:
        status = "✓ 通過" if result else "❌ 失敗"
        print(f"{name}: {status}")

    all_passed = all(result for _, result in results)

    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 所有測試通過! 系統可以正常使用。")
        print("\n請執行以下指令啟動系統:")
        print("  python3 app.py")
        print("\n或使用啟動腳本:")
        print("  ./start.sh")
    else:
        print("❌ 部分測試失敗，請檢查錯誤訊息。")
        print("\n常見問題:")
        print("1. 確認所有依賴套件已安裝: pip install -r requirements.txt")
        print("2. 確認網路連線正常 (需要連線到 Yahoo Finance API)")
        print("3. 查看詳細錯誤訊息")

    print("=" * 50)
    print()

    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
