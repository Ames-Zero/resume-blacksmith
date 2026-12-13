# Deployment Guide

Resume Blacksmith is designed for single-user, self-hosted deployment. This guide covers deployments to Vercel (frontend) and Render (backend) with MongoDB Atlas.

## Architecture Overview

```
┌─────────────────┐
│   Vercel        │ Frontend (React + Vite)
│  (Static Site)  │
└────────┬────────┘
         │ HTTPS
         │
┌────────▼────────┐
│  Render         │ Backend (FastAPI)
│  (Docker)       │
└────────┬────────┘
         │
┌────────▼────────┐
│  MongoDB Atlas  │ Database (512MB free tier)
│  (Cloud)        │
└─────────────────┘
```

- **Single user per deployment:** Each person runs their own independent instance
- **No shared infrastructure:** All data is isolated to that user's MongoDB database
- **Full control:** Users own and manage their own API keys and passwords

---

## Prerequisites

- GitHub account (for source code)
- Vercel account (free tier: vercel.com)
- Render account (free tier: render.com)
- MongoDB Atlas account (free tier: mongodb.com/cloud)

All free tiers offer more than enough resources for single-user resume management.

---

## Step 1: Set Up MongoDB

1. **Create MongoDB Atlas account** at https://www.mongodb.com/cloud/atlas
2. **Create a free cluster:**
   - Choose "Build a Database" → Free tier
   - Select cloud provider (AWS/Google/Azure) and region
   - Wait for cluster to be created (~5-10 minutes)
3. **Create database user:**
   - Click "Database Access" in left menu
   - Click "Add New Database User"
   - Username: `admin` (or preferred name)
   - Password: Generate strong password (save this!)
   - Click "Add User"
4. **Create network access:**
   - Click "Network Access" in left menu
   - Click "Add IP Address"
   - Select "Allow Access from Anywhere" (safe for single-user)
   - Click "Confirm"
5. **Get connection string:**
   - Click "Databases" → "Connect" button
   - Select "Drivers" → "Node.js"
   - Copy connection string (looks like `mongodb+srv://admin:password@cluster0.abc123.mongodb.net/resume-blacksmith?retryWrites=true&w=majority`)
   - Save this for later

---

## Step 2: Deploy Backend to Render

### 2a. Prepare Repository

```bash
# Fork the Resume Blacksmith repository (or use your own)
# OR clone and push to your own GitHub

git clone https://github.com/yourusername/resume-blacksmith.git
cd resume-blacksmith
git push origin main
```

### 2b. Deploy Service

1. **Go to Render** at https://render.com and sign in
2. **Create new Web Service:**
   - Click "New +" → "Web Service"
   - Connect GitHub repository
   - Select resume-blacksmith repo
   - Name: `resume-blacksmith-api`
   - Environment: `Docker`
   - Region: Choose closest region
   - Plan: `Free`
   - Click "Create Web Service"
3. **Configure environment variables:**
   - In Render dashboard, click into the web service
   - Go to "Environment"
   - Add the following variables:
     ```
     ADMIN_PASSWORD_HASH=<argon2-hash-generated-locally>
     MONGODB_URI=<mongodb-connection-string-from-step-1>
     SECRET_KEY=<generate-random-string-of-at-least-32-characters>
     CORS_ORIGINS=https://<your-vercel-domain>.vercel.app
     ```
   - Click "Save"
4. **Build and deploy:**
   - Render will automatically start building
   - Watch the "Logs" tab for build progress
   - Once deployed, note the service URL (e.g., `https://resume-blacksmith-api.onrender.com`)

**Note:** Free tier Render services sleep after 15 minutes of inactivity. First request will take ~30s to wake up. Acceptable for personal use.

### 2c. Verify Backend

```bash
# Open in browser (may take ~30s on first request)
https://<your-render-url>/docs

# You should see Swagger UI with all API endpoints
```

---

## Step 3: Deploy Frontend to Vercel

### 3a. Prepare Frontend

```bash
# Make sure .env.production is set up
cd frontend
echo "VITE_API_URL=https://<your-render-url>" > .env.production
```

### 3b. Deploy Service

1. **Go to Vercel** at https://vercel.com and sign in
2. **Import project:**
   - Click "Add New..." → "Project"
   - Select GitHub repository (resume-blacksmith)
   - Click "Import"
3. **Configure project:**
   - Project Name: `resume-blacksmith`
   - Framework Preset: `Vite`
   - Root Directory: `./frontend`
   - Build Command: `pnpm build`
   - Output Directory: `.vite/dist`
   - Click "Deploy"
4. **Set environment variables (optional):**
   - Go to "Settings" → "Environment Variables"
   - Add `VITE_API_URL` = `https://<your-render-url>`
   - These are baked into the build (require rebuild if changed)
5. **Redeploy if needed:**
   - Go to "Deployments"
   - Click "Redeploy" on the latest deployment

**Note:** Vercel automatically builds on git push to main. Every commit deploys instantly.

### 3c. Verify Frontend

Open the Vercel URL (e.g., `https://resume-blacksmith.vercel.app`) in browser. You should see the login page.

---

## Step 4: Connect Frontend to Backend

1. **Update Render environment variable:**
   - Go to Render dashboard → Web Service
   - Settings → Environment Variables
   - Update `CORS_ORIGINS` to include Vercel URL:
     ```
     CORS_ORIGINS=https://<your-vercel-url>.vercel.app,http://localhost:5173
     ```
   - Render auto-redeploys with new env vars

2. **Test connection:**
   - Go to frontend (Vercel URL)
   - Click "Login"
   - Enter the password used to generate `ADMIN_PASSWORD_HASH`
   - Click "Sign In"
   - If successful, you'll see the Dashboard

---

## Step 5: First Use

1. **Log in** with your password
2. **Import resume or add content manually:**
   - Click "Content Library"
   - Add education, experiences, projects, skills
   - Or click "Upload Resume" to parse existing PDF/LaTeX
3. **Create resume config:**
   - Click "New Resume" from Dashboard
   - Choose which content to include
   - Order bullets and sections
4. **Generate PDF:**
   - Click "Download" to compile LaTeX → PDF
   - PDF downloads to your computer

---

## Customization

### Change Admin Password

1. Run `python backend/scripts/hash_password.py` locally and enter the new password.
2. Go to Render dashboard → Web Service → Environment Variables.
3. Replace `ADMIN_PASSWORD_HASH` with the generated value and redeploy.
4. Existing signed sessions remain valid for at most eight hours; rotate `SECRET_KEY` too if they must be invalidated immediately.

### Use Custom Domain

**For Vercel (Frontend):**
1. Go to Vercel → Project Settings → Domains
2. Add custom domain (requires DNS setup)
3. Vercel provides CNAME records to add to DNS provider

**For Render (Backend):**
1. Go to Render → Web Service → Settings → Custom Domain
2. Add custom domain
3. Vercel provides CNAME records to add to DNS provider

### Enable HTTPS

Both Vercel and Render provide free HTTPS certificates automatically.

---

## Troubleshooting

### "Connection refused" at login

- Check that Render backend is deployed and running: `https://<render-url>/docs`
- Verify `CORS_ORIGINS` in Render environment includes your Vercel URL
- Check browser console (F12) for CORS errors

### "PDF generation failed"

- Verify MongoDB connection works by checking Render logs
- Check that all required fields in resume config are filled
- Try with simple text (no special LaTeX characters)

### Slow first request to backend

- Free tier Render services sleep after 15 minutes
- First request wakes them up (~30s latency)
- Subsequent requests are fast
- Upgrade to paid Render plan to disable sleep

### Build fails on Vercel

- Check "Deployments" → failed build → logs
- Common issue: Missing environment variables
- Verify `VITE_API_URL` is set before build

### Can't upload PDF to import

- Check file size (max 5MB by default)
- Ensure PDF has extractable text (not scanned image)
- Try with simpler PDF structure

---

## Backup & Export

**Built-in export feature:**
- Click "Content Library" → "Export"
- Downloads JSON of all content and resume configs
- Save as backup

**Manual MongoDB backup:**
1. Go to MongoDB Atlas dashboard
2. Clusters → Backup
3. Automated daily backups are enabled by default
4. Can restore from snapshots if needed

---

## Costs

All free tiers provide sufficient resources. Estimated annual costs if you upgrade:

- **Vercel Pro:** $20/month (optional, free tier sufficient)
- **Render Pro:** $7/month (optional, recommended to reduce startup latency)
- **MongoDB Atlas M0 (free):** $0/month (512MB storage sufficient)

Total minimum: **$0/month** (all free tier)
Total recommended: **~$7-10/month** (if upgrading Render only)

---

## Support

For issues with:
- **Vercel deployment:** https://vercel.com/support
- **Render deployment:** https://render.com/docs
- **MongoDB:** https://docs.mongodb.com/

---

## Next Steps

1. Set a custom domain for team sharing (optional)
2. Set up automated backups using MongoDB snapshots
3. Customize LaTeX template for branding (advanced)
4. Create multiple resume configs for different positions
