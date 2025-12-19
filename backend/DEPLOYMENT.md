# Deployment Guide

## Option 1: Deploy to Render.com (Recommended - Has Free Tier)

### Steps:

1. **Create Render Account**
   - Go to https://render.com
   - Sign up with GitHub

2. **Deploy Backend**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository (or select "Deploy from Git URL")
   - Select the `backend` folder (or root if uploading backend only)
   - Settings:
     - **Name**: fee-collection-backend
     - **Region**: Choose closest to your users
     - **Branch**: main
     - **Root Directory**: `backend` (if deploying from repo root)
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Click "Advanced" → Add Environment Variables:
     - `API_KEY` = `feemgr-2025`
     - `SPREADSHEET_URL` = `https://docs.google.com/spreadsheets/d/1Q5FTqOPDrlzDGztv1zyIYl-WMIHWONzzbmH_RfyRRvs/edit`
   - Add Disk:
     - Name: `sqlite-data`
     - Mount Path: `/opt/render/project/src`
     - Size: 1 GB
   - Click "Create Web Service"

3. **Copy Your Backend URL**
   - After deployment, you'll get a URL like: `https://fee-collection-backend.onrender.com`
   - Copy this URL

4. **Update Frontend**
   - In your frontend project, create `.env` file:
     ```
     VITE_API_URL=https://fee-collection-backend.onrender.com/api
     VITE_API_KEY=feemgr-2025
     ```

5. **Deploy Frontend to Vercel**
   ```bash
   npm install -g vercel
   vercel login
   vercel
   ```
   - When prompted, set environment variable:
     - `VITE_API_URL` = `https://fee-collection-backend.onrender.com/api`
     - `VITE_API_KEY` = `feemgr-2025`

6. **Import Data to Production**
   - Upload `credentials.json` to Render (via dashboard or deploy hook)
   - Run import script via Render Shell:
     ```bash
     python import_google_sheets.py
     ```

---

## Option 2: Deploy to Railway.app ($5/month credit)

### Steps:

1. **Create Railway Account**
   - Go to https://railway.app
   - Sign up with GitHub

2. **Deploy Backend**
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository
   - Railway auto-detects Python
   - Settings:
     - **Root Directory**: `backend` (if needed)
     - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Add Variables:
     - `API_KEY` = `feemgr-2025`
     - `SPREADSHEET_URL` = `<your-sheet-url>`
   - Add Volume:
     - Mount path: `/app`
     - This persists your SQLite database

3. **Copy Your Backend URL**
   - Railway provides a URL like: `https://your-app.railway.app`

4. **Update Frontend & Deploy**
   - Same as Render steps 4-6 above

---

## Option 3: Deploy Both to Vercel (Requires PostgreSQL)

**Note**: This requires converting from SQLite to PostgreSQL.

1. **Create Vercel Postgres Database**
   - In Vercel dashboard → Storage → Create Database → Postgres

2. **Update Backend Code**
   - Replace SQLite connection string with Postgres
   - Update `database.py`:
     ```python
     DATABASE_URL = os.getenv("POSTGRES_URL")
     ```

3. **Deploy**
   - Backend as Vercel Functions
   - Frontend as Vercel site
   - (This is more complex - only if you need serverless)

---

## Testing Your Deployment

After deployment:

1. **Test Backend API**:
   ```bash
   curl https://your-backend-url.onrender.com/api/students?key=feemgr-2025
   ```

2. **Open Frontend**:
   - Visit your Vercel URL
   - Login with credentials from Google Sheets
   - Try collecting a payment

3. **Sync Data**:
   - To update production database from Google Sheets:
   - SSH into Render dashboard → Shell
   - Run: `python import_google_sheets.py`

---

## Important Notes

- **Free Tier Sleep**: Render free tier sleeps after 15 min inactivity (takes 30 sec to wake)
- **Database Backup**: Download `fee_collection.db` regularly from Render dashboard
- **Credentials**: Upload `credentials.json` to Render (don't commit to Git!)
- **API Key Security**: Change `API_KEY` in production for better security

---

## Costs

- **Render Free Tier**: $0 (750 hrs/month, sleeps when idle)
- **Railway**: $5 credit/month free
- **Vercel**: Free for frontend
