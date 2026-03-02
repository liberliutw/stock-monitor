# 預測準確度統計 Bug 修復報告

**日期:** 2025-11-27
**問題:** 預測準確度統計結果與歷史預測記錄不一致
**狀態:** ✅ 已修復

---

## 🐛 問題描述

使用者發現「預測準確度統計」與「歷史預測記錄」的數據不一致：

- **預測準確度統計 API** (`/api/accuracy/overall`) 顯示數據異常
- **個別股票統計** 數量不符
- **歷史記錄** 與統計資料不匹配

---

## 🔍 根本原因

### 資料庫設計缺陷

**位置:** `utils/prediction_tracker.py:49-60`

```python
# 原始建表語句 (有問題)
CREATE TABLE IF NOT EXISTS accuracy_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_id TEXT,  # ❌ 沒有 UNIQUE 約束
    total_predictions INTEGER DEFAULT 0,
    ...
)
```

**問題:**
- `stock_id` 欄位**缺少 UNIQUE 約束**
- `INSERT OR REPLACE` 無法識別要更新哪一筆記錄
- 每次更新都插入新記錄，而非更新現有記錄

### 實際影響

**修復前的數據:**

| 股票代號 | accuracy_stats 記錄數 | 應有記錄數 |
|---------|---------------------|-----------|
| 3454 | 30 筆（重複） | 1 筆 |
| 2330 | 14 筆（重複） | 1 筆 |
| 2412 | 6 筆（重複） | 1 筆 |
| 2317 | 4 筆（重複） | 1 筆 |
| 2454 | 4 筆（重複） | 1 筆 |
| **總計** | **58 筆** | **5 筆** |

**結果:**
- 統計表有 58 筆記錄，但應該只有 5 筆（每支股票 1 筆）
- 總預測數計算錯誤（611 筆 vs 實際 58 筆）
- 準確率計算錯誤

---

## ✅ 修復方案

### 1. 資料庫結構修正

**修改檔案:** `utils/prediction_tracker.py:53`

```python
# 修正後的建表語句
CREATE TABLE IF NOT EXISTS accuracy_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_id TEXT UNIQUE NOT NULL,  # ✅ 加入 UNIQUE NOT NULL
    total_predictions INTEGER DEFAULT 0,
    ...
)
```

### 2. 資料清理與重建

**執行腳本:** `fix_accuracy_stats.py`

步驟：
1. 刪除舊的 `accuracy_stats` 表
2. 建立新表（含 UNIQUE 約束）
3. 從 `predictions` 表重新計算所有統計數據
4. 驗證資料一致性

### 3. 驗證結果

**修復後的數據:**

| 數據來源 | 總預測數 | 正確預測 | 準確率 |
|---------|---------|---------|--------|
| predictions 表 | 58 筆 | 3 筆 | 5.17% |
| accuracy_stats 表 | 58 筆 | 3 筆 | 一致 ✅ |

**個別股票驗證:**

| 股票代號 | predictions | accuracy_stats | 狀態 |
|---------|-------------|----------------|------|
| 2317 | 4 筆, 25.00% | 4 筆, 25.00% | ✅ 一致 |
| 2330 | 14 筆, 0.00% | 14 筆, 0.00% | ✅ 一致 |
| 2412 | 6 筆, 33.33% | 6 筆, 33.33% | ✅ 一致 |
| 2454 | 4 筆, 0.00% | 4 筆, 0.00% | ✅ 一致 |
| 3454 | 30 筆, 0.00% | 30 筆, 0.00% | ✅ 一致 |

---

## 📝 修改的檔案

1. **utils/prediction_tracker.py**
   - Line 53: 加入 `UNIQUE NOT NULL` 約束

2. **新增檔案**
   - `fix_accuracy_stats.py`: 一次性修復腳本
   - `diagnose_accuracy.py`: 診斷工具

---

## 🚀 部署步驟

### 已完成
- ✅ 資料庫結構修正
- ✅ 資料清理與重建
- ✅ 驗證資料一致性
- ✅ 更新程式碼

### 需要執行
- [ ] 重新啟動 Flask 服務
- [ ] 測試網頁介面的統計顯示

---

## 🔧 測試方法

### 1. API 測試

```bash
# 測試整體準確度
curl http://localhost:5000/api/accuracy/overall

# 測試個別股票準確度
curl http://localhost:5000/api/stock/2330/accuracy

# 測試歷史記錄
curl http://localhost:5000/api/stock/2330/predictions/history
```

### 2. 驗證一致性

```bash
# 執行診斷腳本
python3 diagnose_accuracy.py
```

應該看到：
```
predictions 表: 58 筆, 3 正確
accuracy_stats表: 58 筆, 3 正確
✓ 數據一致!
```

---

## 📊 預期行為

### 正確的運作流程

1. **新增預測時:**
   - 儲存到 `predictions` 表
   - `is_correct` = NULL（尚未驗證）

2. **驗證預測時:**
   - 更新 `predictions.is_correct` = 0 或 1
   - 呼叫 `_update_accuracy_stats()`
   - 使用 `INSERT OR REPLACE` 更新或插入統計

3. **查詢統計時:**
   - `get_accuracy_stats()`: 從 `accuracy_stats` 表讀取
   - `get_overall_accuracy()`: 從 `predictions` 表計算
   - 兩者結果應一致

---

## ⚠️ 注意事項

### 未驗證的預測

系統中可能存在未驗證的預測（`is_correct IS NULL`）：
- 這些預測**不會**計入準確度統計
- 歷史記錄**會**顯示這些預測
- 這是正常行為，非 Bug

### 建議改進

為了避免使用者混淆，建議在前端明確標示：
- ✅ 「已驗證預測: XX 筆」
- ✅ 「未驗證預測: XX 筆」
- ✅ 「準確率（僅計算已驗證）: XX%」

---

## 📚 相關檔案

- `utils/prediction_tracker.py`: 核心追蹤模組
- `app.py`: Flask API 端點
- `predictions.db`: SQLite 資料庫
- `fix_accuracy_stats.py`: 修復腳本
- `diagnose_accuracy.py`: 診斷工具

---

## ✨ 總結

**問題:** 資料庫設計缺陷導致統計資料重複記錄
**原因:** `stock_id` 缺少 UNIQUE 約束
**修復:** 重建表結構並加入約束，清理重複資料
**結果:** 統計資料與歷史記錄完全一致 ✅

**影響範圍:** 僅影響準確度統計顯示，不影響預測功能
**向下相容:** 無，需重新啟動服務
**資料遺失:** 無，所有預測記錄保持完整
