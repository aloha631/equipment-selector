# 台灣元成機械 - 設備選型智慧查詢系統

這是一個使用自然語言查詢設備型號的應用程式，支援三大機型：
- **SMG** - 超級混合造粒機
- **FBD** - 流動床乾燥機
- **SC** - 包衣機（支援可換膜衣鍋功能）

## 功能特色

1. **自然語言查詢** - 使用 Gemini AI 理解各種問法
2. **SC 可換膜衣鍋方案** - 自動計算最多 3 個尺寸的組合
3. **規格總覽** - 查看所有設備的完整規格

## 專案結構

```
equipment-selector/
├── backend/                 # 後端 API (FastAPI + Gemini)
│   ├── main.py             # 主程式
│   ├── data/
│   │   └── equipment_specs.json  # 設備規格資料
│   ├── requirements.txt    # Python 相依套件
│   ├── Dockerfile
│   └── zeabur.json         # Zeabur 部署設定
│
└── frontend/               # 前端應用 (React + Vite)
    ├── src/
    │   ├── App.jsx         # 主要元件
    │   └── App.css         # 樣式
    ├── package.json
    ├── Dockerfile
    ├── nginx.conf
    └── zeabur.json         # Zeabur 部署設定
```

## 本地開發

### 後端

```bash
cd backend
pip install -r requirements.txt

# 設定環境變數
export GEMINI_API_KEY=your_gemini_api_key

# 啟動伺服器
uvicorn main:app --reload
```

後端 API 會在 http://localhost:8000 運行

### 前端

```bash
cd frontend
npm install

# 設定環境變數 (建立 .env 檔案)
echo "VITE_API_URL=http://localhost:8000" > .env

# 啟動開發伺服器
npm run dev
```

前端會在 http://localhost:5173 運行

## 部署到 Zeabur

### 步驟 1: 取得 Gemini API Key

1. 前往 [Google AI Studio](https://aistudio.google.com/)
2. 建立 API Key

### 步驟 2: 部署後端

1. 登入 [Zeabur](https://zeabur.com/)
2. 建立新專案
3. 選擇「Deploy from GitHub」或直接上傳 `backend` 資料夾
4. 在環境變數中設定 `GEMINI_API_KEY`
5. 部署完成後，記下後端網址（例如：`https://your-backend.zeabur.app`）

### 步驟 3: 部署前端

1. 在同一專案中，部署 `frontend` 資料夾
2. 在環境變數中設定 `VITE_API_URL=https://your-backend.zeabur.app`
3. 部署完成

## API 端點

| 端點 | 方法 | 說明 |
|------|------|------|
| `/api/equipment` | GET | 取得所有設備資料 |
| `/api/equipment/{type}` | GET | 取得特定類型設備 (SMG/FBD/SC) |
| `/api/query` | POST | 自然語言查詢 |
| `/api/search` | GET | 結構化查詢 |
| `/api/sc/interchangeable` | GET | SC 可換膜衣鍋方案查詢 |
| `/health` | GET | 健康檢查 |

### 自然語言查詢範例

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "我需要做 50 公斤的錠劑，推薦哪個機型？"}'
```

### SC 可換膜衣鍋查詢範例

```bash
curl "http://localhost:8000/api/sc/interchangeable?min_weight=10&max_weight=100"
```

## 授權

© 台灣元成機械
