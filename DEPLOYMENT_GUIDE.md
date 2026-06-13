# 🚀 Elytix Healthcare Dashboard - Deployment Guide

## 🌐 **Free Hosting Setup: Vercel (Frontend) + Railway (Backend)**

### **Step 1: Deploy Backend to Railway**

1. **Go to [Railway.app](https://railway.app)**
   - Sign up with GitHub
   - Click "New Project"
   - Select "Deploy from GitHub repo"

2. **Connect Your Repository**
   - Select your `elytix_sol` repository
   - Railway will automatically detect it's a Python project

3. **Configure Environment Variables**
   - Go to "Variables" tab
   - Add your API key: `GROQ_API_KEY=your_groq_api_key_here`

4. **Deploy**
   - Railway will automatically build and deploy
   - Note the generated URL (e.g., `https://elytix-backend-production.up.railway.app`)

### **Step 2: Deploy Frontend to Vercel**

1. **Go to [Vercel.com](https://vercel.com)**
   - Sign up with GitHub
   - Click "New Project"
   - Import your `elytix_sol` repository

2. **Configure Project Settings**
   - **Framework Preset**: Next.js
   - **Root Directory**: `elyx-healthcare-dashboard`
   - **Build Command**: `npm run build`
   - **Output Directory**: `.next`

3. **Add Environment Variable**
   - Go to "Environment Variables"
   - Add: `NEXT_PUBLIC_API_URL=https://your-railway-backend-url.railway.app`
   - Replace with your actual Railway backend URL

4. **Deploy**
   - Click "Deploy"
   - Vercel will build and deploy your frontend

### **Step 3: Test Your Deployment**

1. **Frontend URL**: `https://your-project.vercel.app`
2. **Backend URL**: `https://your-project.railway.app`

### **Step 4: Update CORS (if needed)**

If you get CORS errors, update your backend `app.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-url.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🎯 **Quick Deploy Commands**

### **Railway (Backend)**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and deploy
railway login
railway link
railway up
```

### **Vercel (Frontend)**
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd elyx-healthcare-dashboard
vercel --prod
```

## 💰 **Cost Breakdown**
- **Vercel**: Free tier (unlimited deployments)
- **Railway**: Free tier (500 hours/month)
- **Total**: $0/month

## 🔧 **Troubleshooting**

### **Common Issues:**
1. **CORS Errors**: Update backend CORS settings
2. **API Key Issues**: Check environment variables
3. **Build Failures**: Check Python version compatibility

### **Support:**
- Railway: [docs.railway.app](https://docs.railway.app)
- Vercel: [vercel.com/docs](https://vercel.com/docs)

## 🎉 **Your Live URLs**
- **Frontend**: `https://your-project.vercel.app`
- **Backend**: `https://your-project.railway.app`
- **API Health**: `https://your-project.railway.app/health`
