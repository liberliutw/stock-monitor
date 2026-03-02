#!/bin/bash

echo "======================================"
echo "台股觀測系統啟動腳本"
echo "======================================"
echo ""

# 檢查 Python 是否安裝
if ! command -v python3 &> /dev/null; then
    echo "❌ 錯誤: 找不到 Python 3"
    echo "請先安裝 Python 3.8 或更高版本"
    exit 1
fi

# 顯示 Python 版本
PYTHON_VERSION=$(python3 --version)
echo "✓ 找到 $PYTHON_VERSION"
echo ""

# 檢查是否在虛擬環境中
if [[ "$VIRTUAL_ENV" != "" ]]; then
    echo "✓ 已在虛擬環境中: $VIRTUAL_ENV"
else
    echo "⚠ 未使用虛擬環境"

    # 檢查 venv 資料夾及 activate 腳本是否存在
    if [ -f "venv/bin/activate" ]; then
        echo "  發現 venv 資料夾，自動啟動虛擬環境..."
        source venv/bin/activate
        echo "✓ 虛擬環境已啟動"
    else
        echo "  使用系統 Python 環境"
    fi
fi

echo ""

# 檢查依賴套件是否安裝
echo "檢查必要套件..."

if python3 -c "import flask" 2>/dev/null; then
    echo "✓ Flask 已安裝"
else
    echo "❌ Flask 未安裝"
    echo "正在安裝依賴套件..."
    python3 -m pip install -r requirements.txt
fi

if python3 -c "import yfinance" 2>/dev/null; then
    echo "✓ yfinance 已安裝"
fi

if python3 -c "import pandas" 2>/dev/null; then
    echo "✓ pandas 已安裝"
fi

echo ""
echo "======================================"
echo "正在啟動應用程式..."
echo "======================================"
echo ""
echo "訪問 http://localhost:5000 查看網頁"
echo "按 Ctrl+C 停止伺服器"
echo ""

# 啟動 Flask 應用程式
python3 app.py
