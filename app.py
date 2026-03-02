"""
股價觀測網頁 - Flask 後端應用程式
"""
from flask import Flask, render_template, request, jsonify
from models.predictor import StockPredictor
from utils.stock_data import StockDataFetcher
from utils.revenue_data import RevenueDataFetcher
from utils.news_sentiment import NewsSentimentAnalyzer
from utils.technical_indicators import TechnicalIndicators
from utils.prediction_tracker import PredictionTracker
from utils.industry_analyzer import IndustryAnalyzer
from utils.model_reviewer import ModelReviewer
from utils.daily_verifier import DailyVerifier
import json
from datetime import datetime

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False  # 支援中文

# 初始化預測器
predictor = StockPredictor()
stock_fetcher = StockDataFetcher()
revenue_fetcher = RevenueDataFetcher()
news_analyzer = NewsSentimentAnalyzer()
prediction_tracker = PredictionTracker()
industry_analyzer = IndustryAnalyzer()
model_reviewer = ModelReviewer()
daily_verifier = DailyVerifier()


@app.route('/')
def index():
    """首頁"""
    return render_template('index.html')


@app.route('/api/stock/<stock_id>', methods=['GET'])
def get_stock_info(stock_id):
    """
    獲取股票基本資訊

    Args:
        stock_id: 股票代號

    Returns:
        JSON: 股票資訊
    """
    try:
        info = stock_fetcher.get_stock_info(stock_id)
        latest_price = stock_fetcher.get_latest_price(stock_id)

        return jsonify({
            'success': True,
            'data': {
                'info': info,
                'latest_price': latest_price
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/history', methods=['GET'])
def get_stock_history(stock_id):
    """
    獲取股票歷史資料

    Args:
        stock_id: 股票代號

    Query Parameters:
        period: 時間範圍 (預設: 3mo)

    Returns:
        JSON: 歷史股價資料
    """
    try:
        period = request.args.get('period', '3mo')
        df = stock_fetcher.get_stock_data(stock_id, period)

        if df is None or df.empty:
            return jsonify({
                'success': False,
                'error': '無法獲取股價資料'
            }), 404

        # 將 DataFrame 轉換為 JSON 格式
        data = df.to_dict('records')

        # 轉換日期格式
        for record in data:
            if 'Date' in record:
                record['Date'] = record['Date'].strftime('%Y-%m-%d')

        return jsonify({
            'success': True,
            'data': data
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/technical', methods=['GET'])
def get_technical_analysis(stock_id):
    """
    獲取技術分析結果

    Args:
        stock_id: 股票代號

    Returns:
        JSON: 技術分析結果
    """
    try:
        df = stock_fetcher.get_stock_data(stock_id, period='6mo')

        if df is None or df.empty:
            return jsonify({
                'success': False,
                'error': '無法獲取股價資料'
            }), 404

        analysis = TechnicalIndicators.analyze_technical_signals(df)

        return jsonify({
            'success': True,
            'data': analysis
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/revenue', methods=['GET'])
def get_revenue_analysis(stock_id):
    """
    獲取營收分析結果

    Args:
        stock_id: 股票代號

    Returns:
        JSON: 營收分析結果
    """
    try:
        analysis = revenue_fetcher.analyze_revenue_performance(stock_id)

        return jsonify({
            'success': True,
            'data': analysis
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/news', methods=['GET'])
def get_news_sentiment(stock_id):
    """
    獲取新聞情緒分析

    Args:
        stock_id: 股票代號

    Query Parameters:
        stock_name: 股票名稱 (選填)

    Returns:
        JSON: 新聞情緒分析結果
    """
    try:
        stock_name = request.args.get('stock_name')
        analysis = news_analyzer.analyze_news_sentiment(stock_id, stock_name)

        return jsonify({
            'success': True,
            'data': analysis
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/predict', methods=['GET'])
def predict_stock(stock_id):
    """
    預測股票明日漲跌

    Args:
        stock_id: 股票代號

    Query Parameters:
        stock_name: 股票名稱 (選填)

    Returns:
        JSON: 預測結果
    """
    try:
        stock_name = request.args.get('stock_name')
        result = predictor.predict(stock_id, stock_name)

        return jsonify({
            'success': True,
            'data': result
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/analysis', methods=['GET'])
def get_comprehensive_analysis(stock_id):
    """
    獲取完整分析報告

    Args:
        stock_id: 股票代號

    Query Parameters:
        stock_name: 股票名稱 (選填)

    Returns:
        JSON: 完整分析報告
    """
    try:
        # 自動更新所有待驗證的預測結果
        try:
            prediction_tracker.check_and_update_predictions(stock_fetcher)
        except Exception as update_error:
            print(f"自動更新預測失敗: {str(update_error)}")

        stock_name = request.args.get('stock_name')
        result = predictor.get_comprehensive_analysis(stock_id, stock_name)

        # 儲存預測記錄
        if 'prediction' in result and not result.get('error'):
            try:
                prediction_tracker.save_prediction(
                    stock_id,
                    stock_name or result.get('stock_name'),
                    result['prediction']
                )
            except Exception as save_error:
                print(f"儲存預測記錄失敗: {str(save_error)}")

        # 加入歷史準確度資訊
        accuracy_stats = prediction_tracker.get_accuracy_stats(stock_id)
        if accuracy_stats:
            result['accuracy_stats'] = accuracy_stats

        return jsonify({
            'success': True,
            'data': result,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/predictions/history', methods=['GET'])
def get_prediction_history(stock_id):
    """
    獲取預測歷史記錄

    Args:
        stock_id: 股票代號

    Query Parameters:
        limit: 記錄數量限制 (預設: 10)

    Returns:
        JSON: 預測歷史記錄
    """
    try:
        # 自動更新待驗證的預測結果
        try:
            prediction_tracker.check_and_update_predictions(stock_fetcher)
        except Exception as update_error:
            print(f"自動更新預測失敗: {str(update_error)}")

        limit = int(request.args.get('limit', 10))
        history = prediction_tracker.get_prediction_history(stock_id, limit)

        return jsonify({
            'success': True,
            'data': history
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/accuracy', methods=['GET'])
def get_accuracy_stats(stock_id):
    """
    獲取預測準確度統計

    Args:
        stock_id: 股票代號

    Returns:
        JSON: 準確度統計資料
    """
    try:
        stats = prediction_tracker.get_accuracy_stats(stock_id)

        return jsonify({
            'success': True,
            'data': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/accuracy/overall', methods=['GET'])
def get_overall_accuracy():
    """
    獲取整體準確度統計

    Returns:
        JSON: 整體統計資料
    """
    try:
        stats = prediction_tracker.get_overall_accuracy()

        return jsonify({
            'success': True,
            'data': stats
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/predictions/update', methods=['POST'])
def update_predictions():
    """
    更新預測結果（檢查實際股價並更新準確度）

    Returns:
        JSON: 更新結果
    """
    try:
        # 檢查並更新所有待驗證的預測
        prediction_tracker.check_and_update_predictions(stock_fetcher)

        return jsonify({
            'success': True,
            'message': '預測結果已更新'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/industry', methods=['GET'])
def get_industry_analysis(stock_id):
    """
    獲取產業分析

    Args:
        stock_id: 股票代號

    Returns:
        JSON: 產業分析結果
    """
    try:
        analysis = industry_analyzer.analyze_industry(stock_id)

        return jsonify({
            'success': True,
            'data': analysis
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stock/<stock_id>/model_review', methods=['GET'])
def get_model_review(stock_id):
    """
    獲取模型檢討與改進建議
    """
    try:
        days = request.args.get('days', default=30, type=int)

        # 獲取預測錯誤分析
        review = model_reviewer.analyze_prediction_errors(stock_id, days)

        # 獲取因素表現統計
        performance = model_reviewer.get_factor_performance(stock_id, days)

        return jsonify({
            'success': True,
            'data': {
                'review': review,
                'performance': performance
            },
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/verify/yesterday', methods=['POST'])
def verify_yesterday():
    """
    驗證昨日的所有預測
    """
    try:
        results = daily_verifier.verify_yesterday_predictions()

        return jsonify({
            'success': True,
            'data': results,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/verify/summary', methods=['GET'])
def get_verification_summary():
    """
    獲取驗證摘要
    """
    try:
        days = request.args.get('days', default=7, type=int)
        summary = daily_verifier.get_verification_summary(days)

        return jsonify({
            'success': True,
            'data': summary,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'API endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


if __name__ == '__main__':
    print("=" * 50)
    print("股價觀測系統啟動中...")
    print("訪問 http://localhost:5000 查看網頁介面")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
