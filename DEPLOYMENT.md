# Cloud Deployment Guide (Vercel + Microsoft Azure + Supabase)

This repository is structured for **3-part varsity/production deployment**:
- **Frontend (`frontend/`)** → Vercel (`$0` Free)
- **Backend + YOLOv5n AI Inference (`backend/`)** → Microsoft Azure App Service (`$13–$26/mo` using your `$100` Azure credit)
- **Cloud PostgreSQL Database** → Supabase (`$0` Free Tier)

---

## Step 1: Supabase PostgreSQL (`$0`)
1. Open your Supabase project (`zzczgiveiwpsajbrtood`) → **Project Settings → Database → Connection String (URI)**.
2. Copy the PostgreSQL connection string (`postgresql://postgres...:5432/postgres`).
3. On first startup, the backend (`database/sql_models.py`) automatically creates all 7 PostgreSQL tables (`vehicles`, `driving_licenses`, `registered_faces`, `violations`, `challans`, `video_tasks`, `audit_logs`) and seeds Bangladesh BRTA sample vehicles and smart cards.

---

## Step 2: Microsoft Azure Backend (`$100` Student Credit)
Deploy the root repo using the included `Dockerfile` (single container on 1 port running FastAPI + OpenCV YOLOv5n):
1. Create an **Azure App Service (Web App for Containers — Linux)** on plan **B1 (`1.75 GB RAM`)** or **B2 (`3.5 GB RAM`)**. *(Do not use Free F1 because OpenCV + video uploads need >=1.5 GB RAM).*
2. Set these **Application Settings (Environment Variables)** in Azure Portal:
   - `PORT` = `8000`
   - `WEBSITES_PORT` = `8000`
   - `WEBSITES_ENABLE_APP_SERVICE_STORAGE` = `true` *(keeps generated evidence photos, PDFs & processed videos persistent across container restarts)*
   - `DATABASE_URL` = `<your-supabase-postgresql-uri>`
   - `CORS_ORIGINS` = `https://<your-vercel-app>.vercel.app`
3. Verify `/api/health` returns `{"status": "ok", "database": "PostgreSQL (Supabase)"}` and `/docs` loads Swagger UI.

---

## Step 3: Vercel Frontend (`$0`)
1. Open `frontend/js/config.js` and set `AZURE_BACKEND_URL` to your Azure HTTPS URL (for example, `"https://bd-traffic-api.azurewebsites.net"`).
2. In Vercel: **New Project → Import GitHub Repo**.
3. Set **Root Directory** to `frontend` and leave Build Command empty (Framework Preset: **Other**).
4. Deploy — `frontend/vercel.json` handles `/static/*` assets and `/dashboard`, `/citizen`, `/backend` routing automatically.
