# 台股觀測系統 - AI 智能股價預測平台

一個功能完整的股票分析系統，結合技術指標、營收表現和新聞情緒分析來預測股票未來走勢。

## 功能特色

- 📊 **技術指標分析**: MA、EMA、RSI、MACD、布林通道等技術指標
- 💰 **營收表現追蹤**: 自動抓取公司營收資料並分析趨勢
- 📰 **新聞情緒分析**: 收集相關新聞並進行正負面情緒判斷
- 🎯 **AI 混合預測**: 結合多方資訊進行明日股價預測
- 🎨 **現代化介面**: 直覺易用的網頁介面

## 系統架構

```
stock-monitor/
├── app.py                  # Flask 主應用程式
├── requirements.txt        # Python 套件依賴
├── models/
│   └── predictor.py       # 混合預測模型
├── utils/
│   ├── stock_data.py      # 股價資料抓取
│   ├── revenue_data.py    # 營收資料抓取
│   ├── news_sentiment.py  # 新聞情緒分析
│   └── technical_indicators.py  # 技術指標計算
├── templates/
│   └── index.html         # 前端 HTML
└── static/
    ├── css/
    │   └── style.css      # CSS 樣式
    └── js/
        └── main.js        # JavaScript 邏輯
```

## 安裝步驟

### 1. 安裝 Python 依賴套件

```bash
cd stock-monitor
pip install -r requirements.txt
```

### 2. 啟動應用程式

```bash
python app.py
```

### 3. 開啟瀏覽器

訪問 `http://localhost:5000` 即可使用系統

## 使用說明

### 快速開始

1. 在搜尋框輸入股票代號 (例如: 2330)
2. 可選擇性輸入股票名稱以獲得更準確的新聞分析
3. 點擊「分析」按鈕
4. 系統會自動抓取資料並顯示完整分析報告

### 支援的台股代號格式

- 上市股票: 2330 (系統會自動加上 .TW)
- 上櫃股票: 自動偵測並加上 .TWO

### 常用股票快速選擇

系統預設提供以下熱門股票的快速分析:
- 台積電 (2330)
- 鴻海 (2317)
- 聯發科 (2454)
- 中華電 (2412)

## API 端點

### 獲取股票基本資訊
```
GET /api/stock/<stock_id>
```

### 獲取歷史股價
```
GET /api/stock/<stock_id>/history?period=3mo
```

### 獲取技術分析
```
GET /api/stock/<stock_id>/technical
```

### 獲取營收分析
```
GET /api/stock/<stock_id>/revenue
```

### 獲取新聞情緒分析
```
GET /api/stock/<stock_id>/news?stock_name=台積電
```

### 獲取股價預測
```
GET /api/stock/<stock_id>/predict?stock_name=台積電
```

### 獲取完整分析報告
```
GET /api/stock/<stock_id>/analysis?stock_name=台積電
```

## 預測模型說明

系統使用混合預測模型，結合三大面向:

1. **技術面 (權重 40%)**
   - 移動平均線趨勢
   - RSI 超買超賣判斷
   - MACD 金叉死叉
   - 布林通道突破

2. **營收面 (權重 30%)**
   - 月營收年增率
   - 營收成長趨勢
   - 累計營收表現

3. **新聞面 (權重 30%)**
   - 新聞情緒分析
   - 利多利空統計
   - 市場氛圍判斷

最終綜合評分產生預測結果:
- 分數 > 0.2: 預測上漲
- 分數 < -0.2: 預測下跌
- -0.2 ~ 0.2: 預測持平

## 技術指標說明

- **MA (移動平均線)**: 計算 5/10/20/60 日均線
- **RSI (相對強弱指標)**: 判斷超買 (>70) 或超賣 (<30)
- **MACD**: 觀察快慢線交叉訊號
- **布林通道**: 判斷價格是否突破常態範圍

## 注意事項

1. **資料來源**: 系統使用 yfinance 抓取股價資料，可能有延遲
2. **營收資料**: 目前使用模擬資料，實際使用需串接公開資訊觀測站
3. **新聞資料**: 目前使用模擬新聞，實際使用需串接新聞 API
4. **預測準確度**: 本系統僅供參考，不構成投資建議

## 免責聲明

⚠️ 本系統僅供學習和參考使用，不構成任何投資建議。股票投資有風險，請謹慎評估並自負盈虧。

## 系統需求

- Python 3.8+
- 網路連線 (用於抓取股價資料)
- 現代化瀏覽器 (Chrome, Firefox, Safari, Edge)

## 未來改進方向

- [ ] 串接真實營收資料 API
- [ ] 串接新聞 API (如 NewsAPI)
- [ ] 加入更多技術指標
- [ ] 實作 LSTM 深度學習模型
- [ ] 加入多股比較功能
- [ ] 支援美股、港股等其他市場
- [ ] 加入股票追蹤清單功能
- [ ] Email/LINE 通知功能

## 授權

MIT License

## 貢獻

歡迎提交 Issue 或 Pull Request！

---

**Powered by Python Flask + AI/ML**
