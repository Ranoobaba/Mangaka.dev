# Project: Anime-Style Storyboard Generator (MVP)
Goal: A web app where a user uploads a STYLE SNIPPET image + writes a short story prompt. The system generates:
1) a structured StyleProfile (JSON)
2) a storyboard (6–12 shot prompts)
3) one image frame per shot using Nano Banana Pro (Gemini image model)
4) optional export: zip of frames + MP4 slideshow

IMPORTANT: MVP is storyboard frames (images). True video animation is out of scope for v1.

---

## 1) Core Tech Stack (choose these, no debate)

### Frontend
- Next.js (App Router) + TypeScript
- TailwindCSS + shadcn/ui (fast UI)
- TanStack Query (polling jobs + caching)
- Zod (client-side validation)
- Upload flow:
  - Direct-to-object-storage uploads via presigned URL (recommended)
  - OR FastAPI upload endpoint for quick local dev

### Backend (API)
- Python 3.11
- FastAPI + Pydantic v2
- SQLAlchemy 2.0 + Alembic migrations
- Postgres (Neon/Supabase in prod; docker postgres in dev)
- Redis for job queue + status store
- Celery (worker) for image generation and export tasks
- FFmpeg (for MP4 slideshow export)

### Storage
- Object storage (Cloudflare R2 or AWS S3)
  - Store user uploads (style snippets)
  - Store generated frames
  - Store exports

### AI Providers (Adapters)
- Google GenAI SDK for Nano Banana Pro:
  - Model env: GOOGLE_IMAGE_MODEL="gemini-3-pro-image-preview"
  - Auth: GOOGLE_API_KEY (AI Studio key) for fastest MVP
- Optional: Meta Llama API for storyboard planning (text) if desired (LLAMA_API_KEY)
- IMPORTANT: Implement an adapter pattern so we can swap providers without rewriting the app

### Auth (MVP optional)
- Phase 1: no auth (simple demo)
- Phase 2: Clerk or Auth.js for accounts + per-user projects

### Observability (minimum)
- Sentry (frontend + backend errors)
- Structured logs (JSON logs in backend)
- Basic metrics (Celery task duration, failures, queue depth)

---

## 2) Repo Structure
repo/
  docker-compose.yml
  .env.example
  frontend/
    package.json
    next.config.js
    src/
      app/
        projects/
          new/page.tsx
          [projectId]/page.tsx
      components/
      lib/api.ts
      lib/zod.ts
  backend/
    Dockerfile
    requirements.txt
    app/
      main.py
      db.py
      models.py
      schemas.py
      crud.py
      celery_app.py
      tasks/
        style.py
        storyboard.py
        render.py
        export.py
      providers/
        google_genai.py
        llama.py
      utils/
        storage.py
        prompts.py
        ffmpeg.py
      migrations/ (alembic)

---

## 3) Environment Variables (Dev + Prod)

### Google (Gemini API route)
GOOGLE_API_KEY="YOUR_AI_STUDIO_KEY"
GOOGLE_IMAGE_MODEL="gemini-3-pro-image-preview"

### Redis / Celery
REDIS_URL="redis://redis:6379/0"
CELERY_BROKER_URL="redis://redis:6379/0"
CELERY_RESULT_BACKEND="redis://redis:6379/1"

### Database
DATABASE_URL="postgresql+psycopg://postgres:postgres@postgres:5432/anime"

### Object Storage (S3-compatible; works for R2/S3)
STORAGE_ENDPOINT="https://<account>.r2.cloudflarestorage.com"   # for R2
STORAGE_BUCKET="anime-mvp"
STORAGE_ACCESS_KEY_ID="..."
STORAGE_SECRET_ACCESS_KEY="..."
STORAGE_PUBLIC_BASE_URL="https://<public-cdn-or-r2-domain>"     # for serving images

### App config
FRONTEND_ORIGIN="http://localhost:3000"
API_BASE_URL="http://localhost:8000"
ENV="dev"

### Optional Llama
LLAMA_API_KEY="..."

---

## 4) Local Dev: Docker Compose
Services: postgres, redis, api, worker, frontend.

- postgres: official postgres image
- redis: redis:7-alpine
- api: FastAPI with uvicorn --reload
- worker: Celery worker
- frontend: Next dev server

Also install ffmpeg in worker container (or mount it locally).

---

## 5) Database Schema (Postgres)
Use SQLAlchemy models + Alembic migrations.

### projects
- id (uuid pk)
- title (text)
- created_at (timestamptz)

### assets
- id (uuid pk)
- project_id (uuid fk)
- kind (enum: STYLE_SNIPPET, FRAME, EXPORT)
- storage_key (text)  # object storage path/key
- mime_type (text)
- width (int nullable)
- height (int nullable)
- created_at (timestamptz)

### style_profiles
- id (uuid pk)
- project_id (uuid fk)
- model (text)  # e.g. gemini-3-pro-image-preview
- style_json (jsonb)  # see contract below
- created_at (timestamptz)

### shots
- id (uuid pk)
- project_id (uuid fk)
- idx (int)
- description (text)
- prompt (text)
- negative_prompt (text)
- frame_asset_id (uuid fk assets.id nullable)
- status (enum: PENDING, RENDERING, DONE, FAILED)
- error (text nullable)

### jobs
- id (uuid pk)
- project_id (uuid fk)
- type (enum: ANALYZE_STYLE, GENERATE_STORYBOARD, RENDER_FRAMES, EXPORT)
- status (enum: QUEUED, RUNNING, SUCCEEDED, FAILED)
- progress (int 0..100)
- payload (jsonb)   # request params
- result (jsonb)    # outputs e.g. ids
- error (text nullable)
- created_at/started_at/finished_at (timestamptz)

---

## 6) Contracts (JSON outputs must be stable)

### StyleProfile JSON contract
{
  "style_prompt": "anime, clean line art, cel shading, ...",
  "negative_prompt": "photorealistic, 3d render, blurry, text, watermark artifacts...",
  "palette": ["#RRGGBB", "..."],
  "linework": "thin|medium|bold",
  "shading": "cel|soft|mixed",
  "notes": "any extra constraints"
}

### Storyboard JSON contract
{
  "num_shots": 8,
  "shots": [
    {
      "idx": 0,
      "description": "Opening wide shot of...",
      "prompt": "Shot-specific prompt text",
      "negative_prompt": "Shot-specific negatives"
    }
  ]
}

---

## 7) API Endpoints (FastAPI)

### Projects
POST /v1/projects
  body: { "title": "My Anime" }
  -> { "projectId": "uuid" }

GET /v1/projects/{projectId}
  -> { project, styleProfile?, shots[], assets[] }

### Uploads (presigned flow recommended)
POST /v1/projects/{projectId}/assets/presign
  body: { "kind":"STYLE_SNIPPET", "filename":"x.png", "contentType":"image/png" }
  -> { "assetId":"uuid", "uploadUrl":"...", "storageKey":"..." }

POST /v1/assets/{assetId}/complete
  -> { ok: true }

### Style Analysis (async job)
POST /v1/projects/{projectId}/style-profile
  body: { "styleAssetId":"uuid" }
  -> { "jobId":"uuid" }

### Storyboard Generation (async job)
POST /v1/projects/{projectId}/storyboard
  body: { "storyPrompt":"...", "numShots": 8 }
  -> { "jobId":"uuid" }

### Render Frames (async job)
POST /v1/projects/{projectId}/render
  body: { "styleProfileId":"uuid", "styleAssetId":"uuid", "shotIds":[...], "size":"1024x1024" }
  -> { "jobId":"uuid" }

### Export (async job)
POST /v1/projects/{projectId}/export
  body: { "format":"mp4", "fps": 6 }
  -> { "jobId":"uuid" }

### Jobs (poll)
GET /v1/jobs/{jobId}
  -> { jobId, status, progress, error?, result? }

---

## 8) Job Execution (Celery Tasks)

### Task: ANALYZE_STYLE
Input: projectId, styleAssetId
Steps:
1) Download style snippet (or read from storage)
2) Call an LLM vision model (Gemini or Llama vision) to produce StyleProfile JSON
3) Save style_profiles row
4) Update jobs row progress/status/result

### Task: GENERATE_STORYBOARD
Input: projectId, storyPrompt, numShots, styleProfileId(optional)
Steps:
1) Call LLM to produce Storyboard JSON (shots list)
2) Insert shots rows (PENDING)
3) Update job result with shotIds

### Task: RENDER_FRAMES
Input: projectId, styleProfileId, styleAssetId, shotIds, size
Steps:
For each shot:
1) Build final prompt = style_prompt + shot.prompt + "consistent anime look" + optional constraints
2) Call Google image generation (Nano Banana Pro) with text + reference image (style snippet)
3) Store image in object storage; create assets row kind=FRAME
4) Update shot.frame_asset_id and shot.status=DONE
Update job progress across shots

### Task: EXPORT
Input: projectId, format, fps
Steps:
1) Collect frame asset URLs ordered by shot.idx
2) Use ffmpeg to generate mp4 slideshow
3) Upload export file to storage; create assets row kind=EXPORT
4) Update job result with export assetId

---

## 9) Provider Adapters (must implement)
Create a provider interface:

interface ImageGenProvider:
  generate_image(prompt: str, negative: str, reference_images: list[bytes|url], size: str) -> bytes

Implement:
- GoogleGenAIProvider (google-genai SDK; uses GOOGLE_API_KEY + GOOGLE_IMAGE_MODEL)

Also create TextPlannerProvider (LLM):
- generate_style_profile(image_bytes) -> dict
- generate_storyboard(story_prompt, num_shots, style_profile) -> dict

---

## 10) Frontend UI Pages

### /projects/new
- Title input -> POST /v1/projects -> navigate to /projects/{id}

### /projects/[id]
Sections:
1) Upload style snippet (shows thumbnail)
2) Button: "Analyze Style" -> POST style-profile -> poll job -> render palette + style summary
3) Story prompt textarea + numShots slider -> POST storyboard -> poll -> show shot cards
4) Button: "Render Frames" -> POST render -> poll -> show generated images
5) Button: "Export MP4" -> POST export -> poll -> show download link

Use TanStack Query:
- useMutation for POST calls
- useQuery with refetchInterval for job polling until done

---

## 11) Production Deployment (simple + reliable)

Frontend:
- Vercel deployment for Next.js

Backend + Worker:
- Fly.io OR Render OR Railway
- Deploy API and Worker as separate services, same image, different command:
  - api: uvicorn
  - worker: celery worker

Redis:
- Upstash Redis or managed Redis on provider

Postgres:
- Neon or Supabase

Storage:
- Cloudflare R2 + public CDN URL

---

## 12) Security + Reliability (minimum for “success”)
- CORS locked to FRONTEND_ORIGIN
- Rate limit endpoints (basic per-IP) esp. /render
- Validate uploads: allow only image/png/jpeg/webp, max size ~5–10MB
- Store API keys only on server (never in Next public env)
- Celery retries:
  - retry on transient provider errors (HTTP 429/503) with exponential backoff
- Cost guardrails:
  - Max shots per project in MVP (e.g., 12)
  - Max renders per day per user (if auth added)
  - Cache StyleProfile; don’t recompute unless snippet changed

---

## 13) Testing (fast but meaningful)
Backend:
- pytest + httpx for API tests
- unit test prompt-building + JSON schema validation
- integration test: job creation -> mocked provider -> asset stored

Frontend:
- Playwright smoke test for main flow

---

## 14) Milestones (do in this order)
M1: DB + Projects CRUD + UI shell (no AI)
M2: Upload style snippet (presigned) + show thumbnail
M3: StyleProfile job (returns JSON; render it in UI)
M4: Storyboard job (creates shot cards)
M5: Render frames job (one image per shot)
M6: Export MP4 + download link
M7: Polish: better errors, progress bars, retries, basic limits

Deliverable for MVP success:
- User can generate an 8-shot storyboard with consistent anime style from their snippet and export it.

END.
