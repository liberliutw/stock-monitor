# 安裝指南

## 系統需求

- Python 3.8 或更高版本
- pip (Python 套件管理工具)
- 網路連線

## 安裝步驟

### 1. 檢查 Python 版本

```bash
python3 --version
```

應該顯示 Python 3.8 或更高版本。

### 2. 安裝 pip (如果尚未安裝)

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3-pip
```

**CentOS/RHEL:**
```bash
sudo yum install python3-pip
```

**macOS:**
```bash
# 使用 Homebrew
brew install python3

# 或下載安裝腳本
curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
python3 get-pip.py
```

**Windows:**
- 從 https://www.python.org/downloads/ 下載並安裝 Python
- 安裝時勾選 "Add Python to PATH"

### 3. 建立虛擬環境 (建議)

```bash
cd /home/liber/Desktop/stock-monitor

# 建立虛擬環境
python3 -m venv venv

# 啟動虛擬環境
# Linux/macOS:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 4. 安裝依賴套件

```bash
# 如果使用虛擬環境
pip install -r requirements.txt

# 如果沒有虛擬環境，使用 --user 參數
pip install --user -r requirements.txt

# 或者使用 python3 -m pip
python3 -m pip install -r requirements.txt
```

### 5. 驗證安裝

```bash
python3 -c "import flask; import pandas; import yfinance; print('安裝成功！')"
```

如果顯示「安裝成功！」，表示所有套件都已正確安裝。

### 6. 啟動應用程式

```bash
cd /home/liber/Desktop/stock-monitor
python3 app.py
```

### 7. 開啟瀏覽器

訪問 http://localhost:5000

## 常見問題

### Q1: 遇到權限錯誤

如果看到權限錯誤，可以：
1. 使用虛擬環境
2. 使用 `--user` 參數安裝套件
3. 使用 `sudo` (不建議)

### Q2: 找不到某個套件

確保網路連線正常，然後重新執行安裝指令。

### Q3: Python 版本過舊

請升級到 Python 3.8 或更高版本。

### Q4: 無法連接到 localhost:5000

1. 檢查是否有其他程式佔用 5000 port
2. 嘗試使用其他 port: 在 app.py 最後一行修改 `port=5000` 為其他數字

### Q5: yfinance 無法抓取資料

1. 檢查網路連線
2. 確認股票代號格式正確 (台股需加 .TW 或 .TWO)
3. yfinance 可能有使用限制，請稍後再試

## 手動安裝個別套件

如果批次安裝失敗，可以逐一安裝：

```bash
pip install Flask==3.0.0
pip install pandas==2.1.4
pip install numpy==1.26.2
pip install yfinance==0.2.33
pip install requests==2.31.0
pip install beautifulsoup4==4.12.2
pip install scikit-learn==1.3.2
pip install ta==0.11.0
pip install lxml==4.9.3
pip install python-dotenv==1.0.0
```

## Docker 安裝 (進階)

如果熟悉 Docker，可以使用容器化部署：

1. 建立 Dockerfile (已提供)
2. 執行: `docker build -t stock-monitor .`
3. 執行: `docker run -p 5000:5000 stock-monitor`

## 技術支援

如果遇到問題，請檢查:
1. Python 版本是否符合需求
2. 網路連線是否正常
3. 是否有防火牆阻擋
4. 錯誤訊息的詳細內容

## 升級套件

如需升級到最新版本：

```bash
pip install --upgrade -r requirements.txt
```
