# Zeabur 部署指南 / Deployment Guide

## 方法一：透過 GitHub 部署 (推薦)

### 步驟 1: 建立 GitHub Repository
1. 前往 https://github.com/new
2. 建立新的 repository (例如：`equipment-selector`)
3. 不要初始化 README、.gitignore 或 license

### 步驟 2: 推送程式碼到 GitHub
```bash
cd "/Users/liaosanyi/Library/CloudStorage/Dropbox/YC file/offic-365/22. 自動生產文件/台灣元成簡報/636) 三大機型產量選型表(SC)(SMG)(FBD)/Claude Code 製作選型表單/equipment-selector"

# 加入 GitHub remote (替換成你的 username 和 repo 名稱)
git remote add origin https://github.com/YOUR_USERNAME/equipment-selector.git

# 推送到 GitHub
git push -u origin main
```

### 步驟 3: 在 Zeabur 部署

#### 部署 Backend:
1. 前往 https://zeabur.com
2. 選擇專案 `YC_main_machine_selector`
3. 點擊 "Add Service" → "Git"
4. 選擇你的 GitHub repository
5. 設定服務名稱: `backend`
6. Root Directory: `backend`
7. 在 "Variables" 分頁加入環境變數:
   - `GEMINI_API_KEY` = `AIzaSyCX8qOug35MHJamMuhzsQ5PCUfgG6-EaZg`
8. 點擊 "Deploy"

#### 部署 Frontend:
1. 在同一個專案中，點擊 "Add Service" → "Git"
2. 選擇同一個 GitHub repository
3. 設定服務名稱: `frontend`
4. Root Directory: `frontend`
5. 在 "Variables" 分頁加入環境變數:
   - `VITE_API_URL` = `https://[你的 backend 網址]` (從 backend 服務取得)
6. 點擊 "Deploy"

## 方法二：直接上傳部署

### Backend:
1. 壓縮 `backend` 資料夾
2. 在 Zeabur 專案中選擇 "Add Service" → "Upload"
3. 上傳壓縮檔
4. 設定環境變數 `GEMINI_API_KEY`

### Frontend:
1. 先取得 backend 的網址
2. 修改 `frontend/.env`:
   ```
   VITE_API_URL=https://[你的 backend 網址]
   ```
3. 壓縮 `frontend` 資料夾
4. 在 Zeabur 專案中選擇 "Add Service" → "Upload"
5. 上傳壓縮檔

## 環境變數總覽

### Backend 環境變數:
- `GEMINI_API_KEY`: AIzaSyCX8qOug35MHJamMuhzsQ5PCUfgG6-EaZg

### Frontend 環境變數:
- `VITE_API_URL`: Backend 服務的完整網址 (例如: https://backend-xxx.zeabur.app)

## 測試部署

部署完成後，訪問 frontend 的網址即可使用系統。

---

## Method 1: Deploy via GitHub (Recommended)

### Step 1: Create GitHub Repository
1. Go to https://github.com/new
2. Create a new repository (e.g., `equipment-selector`)
3. Don't initialize with README, .gitignore, or license

### Step 2: Push Code to GitHub
```bash
cd "/Users/liaosanyi/Library/CloudStorage/Dropbox/YC file/offic-365/22. 自動生產文件/台灣元成簡報/636) 三大機型產量選型表(SC)(SMG)(FBD)/Claude Code 製作選型表單/equipment-selector"

# Add GitHub remote (replace with your username and repo name)
git remote add origin https://github.com/YOUR_USERNAME/equipment-selector.git

# Push to GitHub
git push -u origin main
```

### Step 3: Deploy on Zeabur

#### Deploy Backend:
1. Go to https://zeabur.com
2. Select project `YC_main_machine_selector`
3. Click "Add Service" → "Git"
4. Select your GitHub repository
5. Service name: `backend`
6. Root Directory: `backend`
7. Add environment variable in "Variables" tab:
   - `GEMINI_API_KEY` = `AIzaSyCX8qOug35MHJamMuhzsQ5PCUfgG6-EaZg`
8. Click "Deploy"

#### Deploy Frontend:
1. In the same project, click "Add Service" → "Git"
2. Select the same GitHub repository
3. Service name: `frontend`
4. Root Directory: `frontend`
5. Add environment variable in "Variables" tab:
   - `VITE_API_URL` = `https://[your backend URL]` (get from backend service)
6. Click "Deploy"

## Method 2: Direct Upload

### Backend:
1. Compress the `backend` folder
2. In Zeabur project, select "Add Service" → "Upload"
3. Upload the compressed file
4. Set environment variable `GEMINI_API_KEY`

### Frontend:
1. Get the backend URL first
2. Modify `frontend/.env`:
   ```
   VITE_API_URL=https://[your backend URL]
   ```
3. Compress the `frontend` folder
4. In Zeabur project, select "Add Service" → "Upload"
5. Upload the compressed file

## Environment Variables Summary

### Backend Environment Variables:
- `GEMINI_API_KEY`: AIzaSyCX8qOug35MHJamMuhzsQ5PCUfgG6-EaZg

### Frontend Environment Variables:
- `VITE_API_URL`: Full backend service URL (e.g., https://backend-xxx.zeabur.app)

## Testing Deployment

After deployment is complete, visit the frontend URL to use the system.
