#!/bin/sh
# 啟動腳本，處理 Zeabur 環境變數

# 設定默認端口
PORT=${PORT:-8000}

echo "🚀 Starting equipment selector backend..."
echo "📡 Port: $PORT"
echo "🔧 Gemini API Key: ${GEMINI_API_KEY:+configured}"

# 啟動服務
exec uvicorn main:app --host 0.0.0.0 --port $PORT