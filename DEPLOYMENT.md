# Deployment Guide

This guide outlines the step-by-step process for deploying the Mango Giraffe Aadhaar eSign application to production. 

We will deploy using the following cloud services:
1. **Neon** — Serverless PostgreSQL Database
2. **Render** — FastAPI Backend (deployed via Docker)
3. **Vercel** — Next.js Frontend (deployed natively)

---

## Recommended Deployment Order
To ensure environment variables are configured correctly at build/runtime, follow this exact order:
1. **Database (Neon)**: Provision the database first to obtain the connection string.
2. **Backend (Render)**: Deploy the backend next. It requires the Neon connection string. Once deployed, Render will provide a public API URL.
3. **Frontend (Vercel)**: Deploy the frontend last. It requires the public Render API URL.

---

## Phase 1: Provision the Neon Database

Neon provides a fully managed, serverless PostgreSQL database.

1. **Sign Up / Log In**: Go to [Neon.tech](https://neon.tech/) and sign up.
2. **Create Project**:
   - Click **Create Project**.
   - Name your project (e.g., `mango-giraffe-esign`).
   - Select **PostgreSQL 16** (matching development).
   - Choose your preferred region.
   - Click **Create Project**.
3. **Get Connection String**:
   - In the project dashboard, locate the **Connection Details** section.
   - Switch the connection string type to **Pooled Connection** (recommended for serverless environments).
   - The connection string will look like:
     ```
     postgresql://postgres:user_pass@ep-cool-pool-123456-pooler.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
     ```
   - **Crucial Updates for the `asyncpg` driver:**
     1. Change the protocol prefix from `postgresql://` to `postgresql+asyncpg://` so that the SQLAlchemy asyncpg driver is used.
     2. Change the query parameter `sslmode=require` to `ssl=require` (`asyncpg` does not recognize `sslmode`).
     3. Remove `channel_binding=require` entirely (`asyncpg` does not accept this keyword argument).
   - Your final connection string should look like this:
     ```
     postgresql+asyncpg://postgres:user_pass@ep-cool-pool-123456-pooler.us-east-2.aws.neon.tech/neondb?ssl=require
     ```

---

## Phase 2: Deploy the Backend on Render

Render will host the FastAPI backend. We will leverage our `backend/Dockerfile` to ensure a consistent environment.

1. **Sign Up / Log In**: Go to [Render.com](https://render.com/).
2. **Create a Web Service**:
   - Click **New +** and select **Web Service**.
   - Select **Build and deploy from a Git repository**.
   - Connect your GitHub repository.
3. **Configure Settings**:
   - **Name**: `mango-giraffe-backend` (or similar).
   - **Region**: Choose the same region as your Neon database for lowest latency.
   - **Branch**: `main`.
   - **Runtime**: Select **Docker** (Render will automatically detect and build from `backend/Dockerfile`).
   - **Docker Context Directory**: `backend`
   - **Dockerfile Path**: `Dockerfile`
4. **Configure Environment Variables**:
   - Scroll down to the **Environment Variables** section. Add the following keys:
     
     | Key | Value | Description |
     |---|---|---|
     | `DATABASE_URL` | `postgresql+asyncpg://...` | The pooled asyncpg connection string from Neon. |
     | `SETU_BASE_URL` | `https://dg-sandbox.setu.co` | Setu sandbox base URL. |
     | `SETU_CLIENT_ID` | *Your Setu Client ID* | Provided in your Setu developer portal. |
     | `SETU_CLIENT_SECRET` | *Your Setu Client Secret* | Provided in your Setu developer portal. |
     | `SETU_PRODUCT_INSTANCE_ID` | *Your Setu Product ID* | Provided in your Setu developer portal. |
     
5. **Deploy**:
   - Click **Deploy Web Service**.
   - Render will build the Docker container and start your FastAPI service.
   - Once successfully started, copy the public URL provided by Render (e.g., `https://mango-giraffe-backend.onrender.com`).

---

## Phase 3: Deploy the Frontend on Vercel

Vercel provides native, optimized hosting for Next.js applications.

1. **Sign Up / Log In**: Go to [Vercel.com](https://vercel.com/).
2. **Import Repository**:
   - Click **Add New** -> **Project**.
   - Select your connected GitHub repository and click **Import**.
3. **Configure Build Settings**:
   - **Framework Preset**: Select **Next.js** (Vercel usually auto-detects this).
   - **Root Directory**: Set this to `frontend`.
4. **Configure Environment Variables**:
   - Expand the **Environment Variables** section.
   - Add the following variable:
     
     | Key | Value | Description |
     |---|---|---|
     | `NEXT_PUBLIC_API_URL` | `https://mango-giraffe-backend.onrender.com` | The public URL of your deployed Render backend (omit trailing slash). |
     
5. **Deploy**:
   - Click **Deploy**.
   - Vercel will install dependencies, build the Next.js static pages, and deploy them.
   - Once finished, you will receive a public Vercel URL (e.g., `https://mango-giraffe-esign.vercel.app`).

---

## Verification & Pre-flight Check
Once all services are deployed:
1. Open the Vercel frontend URL.
2. Verify that the hero section and navbar render correctly.
3. Test the backend connection by appending `/api/health` to your Render API URL (e.g., `https://mango-giraffe-backend.onrender.com/api/health`). It should return `{"status": "ok", "database": "healthy"}`.
4. Try uploading a sample PDF contract on your frontend, input signer details, and ensure it retrieves the signature preview link correctly.
