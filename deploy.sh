#!/bin/bash

# 台灣元成機械設備選型系統 - Zeabur 部署腳本
echo "🚀 開始部署台灣元成機械設備選型系統到 Zeabur..."

# 檢查 Git 狀態
if [ ! -d ".git" ]; then
    echo "📦 初始化 Git repository..."
    git init
    git add .
    git commit -m "Initial commit: Equipment Selection System"
else
    echo "📝 Git repository 已存在"
fi

# 檢查遠程 repository
if ! git remote get-url origin > /dev/null 2>&1; then
    echo "⚠️  請先設定 GitHub remote repository:"
    echo "   git remote add origin https://github.com/yourusername/equipment-selector.git"
    echo "   然後重新執行此腳本"
    exit 1
fi

# 推送到 GitHub
echo "📤 推送代碼到 GitHub..."
git add .
git commit -m "Deploy to Zeabur - $(date '+%Y-%m-%d %H:%M:%S')"
git push origin main

echo "✅ 代碼已推送到 GitHub!"
echo ""
echo "🎯 接下來的 Zeabur 部署步驟:"
echo ""
echo "1. 登入 Zeabur (https://zeabur.com)"
echo "2. 使用 GitHub 帳號登入"
echo "3. 創建新專案"
echo ""
echo "🔧 後端服務配置:"
echo "   - 服務名稱: equipment-selector-backend"
echo "   - 服務類型: Docker"
echo "   - 連接 GitHub repository"
echo "   - 根目錄: backend/"
echo "   - 環境變數:"
echo "     GEMINI_API_KEY = AIzaSyCX8qOug35MHJamMuhzsQ5PCUfgG6-EaZg"
echo "     PORT = 8000"
echo ""
echo "🎨 前端服務配置:"
echo "   - 服務名稱: equipment-selector-frontend"
echo "   - 服務類型: Static Site"
echo "   - 連接 GitHub repository"
echo "   - 根目錄: frontend/"
echo "   - 構建命令: npm run build"
echo "   - 輸出目錄: dist"
echo "   - 環境變數:"
echo "     VITE_API_URL = https://your-backend-name.zeabur.app"
echo ""
echo "⏳ 預計部署時間: 5-10 分鐘"
echo "🎉 部署完成後，您的系統將上線運營!"
echo ""
echo "📋 部署後驗證清單:"
echo "   [ ] 後端健康檢查: https://your-backend.zeabur.app/health"
echo "   [ ] 前端正常載入: https://your-frontend.zeabur.app"
echo "   [ ] 自然語言查詢功能"
echo "   [ ] SC 可換膜衣鍋功能"
echo "   [ ] 規格總覽顯示"
echo "   [ ] 中英文切換"