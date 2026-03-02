# 快速開始指南

## 5 分鐘快速啟動

### 方法一：使用啟動腳本 (推薦)

```bash
cd /home/liber/Desktop/stock-monitor
./start.sh
```

啟動腳本會自動:
- 檢查 Python 版本
- 檢查並安裝必要套件
- 啟動應用程式

### 方法二：手動啟動

```bash
cd /home/liber/Desktop/stock-monitor

# 1. 安裝依賴 (首次執行)
python3 -m pip install -r requirements.txt --user

# 2. 啟動應用程式
python3 app.py
```

### 方法三：使用 Docker

```bash
cd /home/liber/Desktop/stock-monitor

# 建立映像
docker build -t stock-monitor .

# 執行容器
docker run -p 5000:5000 stock-monitor
```

## 使用系統

1. 開啟瀏覽器
2. 訪問 http://localhost:5000
3. 輸入股票代號 (例如: 2330)
4. 點擊「分析」按鈕
5. 查看預測結果!

## 測試系統

執行測試腳本確認系統正常運作:

```bash
python3 test_system.py
```

## 支援的股票代號

### 台灣上市股票 (自動加上 .TW)
- 台積電: 2330
- 鴻海: 2317
- 聯發科: 2454
- 台達電: 2308
- 中華電: 2412

### 台灣上櫃股票 (自動加上 .TWO)
- 系統會自動偵測並嘗試

## API 使用範例

### 使用 curl 測試 API

```bash
# 獲取完整分析
curl "http://localhost:5000/api/stock/2330/analysis?stock_name=台積電"

# 獲取預測結果
curl "http://localhost:5000/api/stock/2330/predict"

# 獲取技術分析
curl "http://localhost:5000/api/stock/2330/technical"
```

### 使用 Python 測試 API

```python
import requests

# 獲取完整分析
response = requests.get('http://localhost:5000/api/stock/2330/analysis',
                       params={'stock_name': '台積電'})
data = response.json()

if data['success']:
    prediction = data['data']['prediction']
    print(f"預測: {prediction['prediction_text']}")
    print(f"信心指數: {prediction['confidence']}%")
    print(f"建議: {prediction['recommendation']}")
```

## 常見問題排解

### 問題：無法啟動
**解決方案：**
1. 確認 Python 3.8+ 已安裝
2. 執行測試腳本: `python3 test_system.py`
3. 查看錯誤訊息

### 問題：Port 5000 被佔用
**解決方案：**
編輯 `app.py` 最後一行，改用其他 port:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### 問題：無法抓取股價資料
**解決方案：**
1. 檢查網路連線
2. 確認股票代號正確
3. yfinance API 可能暫時無法使用，稍後再試

### 問題：預測結果不準確
**說明：**
- 股市預測本質上具有不確定性
- 本系統僅供參考，不構成投資建議
- 建議結合其他分析工具和個人判斷

## 進階功能

### 修改預測模型權重

編輯 `models/predictor.py` 中的權重設定:

```python
# 技術面評分 (預設權重: 40%)
weights.append(0.4)

# 營收面評分 (預設權重: 30%)
weights.append(0.3)

# 新聞面評分 (預設權重: 30%)
weights.append(0.3)
```

### 自訂技術指標

編輯 `utils/technical_indicators.py` 添加新的技術指標。

### 整合真實新聞 API

編輯 `utils/news_sentiment.py`，將模擬資料替換為真實 API 呼叫。

## 系統架構

```
使用者
  ↓
網頁介面 (HTML/CSS/JS)
  ↓
Flask API (app.py)
  ↓
┌─────────────┬──────────────┬─────────────┐
│ 股價資料     │  營收資料     │  新聞資料    │
│ stock_data  │ revenue_data │ news_sentiment│
└─────────────┴──────────────┴─────────────┘
              ↓
       技術指標計算
    (technical_indicators)
              ↓
         預測模型
        (predictor)
              ↓
         預測結果
```

## 資料來源

- **股價資料**: Yahoo Finance (透過 yfinance)
- **營收資料**: 模擬資料 (可串接公開資訊觀測站)
- **新聞資料**: 模擬資料 (可串接 Google News 或其他新聞 API)

## 下一步

閱讀完整文件:
- [README.md](README.md) - 系統功能說明
- [INSTALL.md](INSTALL.md) - 詳細安裝指南
- [API 文件](README.md#api-端點) - API 使用說明

## 需要幫助？

如遇問題，請:
1. 執行測試腳本診斷問題
2. 查看 INSTALL.md 中的常見問題
3. 檢查系統需求是否符合
