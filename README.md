# Mangaka.dev

An AI-powered anime-style storyboard generator that creates consistent manga-style frames from style snippets and story prompts.

## Tech Stack

- **Frontend**: Next.js 14 (App Router) + TypeScript + TailwindCSS
- **Backend**: FastAPI + Python 3.11
- **Database**: PostgreSQL
- **Queue**: Redis + Celery
- **Storage**: S3-compatible object storage (Cloudflare R2 / AWS S3)
- **AI**: Google Gemini (Nano Banana Pro) for image generation
- **Containerization**: Docker + Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Google API key for Gemini
- Object storage credentials (R2 or S3)

### Setup

1. **Configure Environment Variables**

   Copy the required variables to your `.env` file in the root directory:

   ```bash
   # Google Gemini API
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_IMAGE_MODEL=gemini-3-pro-image-preview

   # Database
   DATABASE_URL=postgresql+psycopg://postgres:postgres@postgres:5432/anime

   # Redis & Celery
   REDIS_URL=redis://redis:6379/0
   CELERY_BROKER_URL=redis://redis:6379/0
   CELERY_RESULT_BACKEND=redis://redis:6379/1

   # Object Storage
   STORAGE_ENDPOINT=https://your-account.r2.cloudflarestorage.com
   STORAGE_BUCKET=anime-mvp
   STORAGE_ACCESS_KEY_ID=your_access_key
   STORAGE_SECRET_ACCESS_KEY=your_secret_key
   STORAGE_PUBLIC_BASE_URL=https://your-public-domain.r2.dev

   # App Config
   ENV=dev
   API_BASE_URL=http://localhost:8000
   FRONTEND_ORIGIN=http://localhost:3000
   ```

2. **Start Services**

   ```bash
   docker-compose up -d
   ```

3. **Run Database Migrations**

   ```bash
   docker-compose exec api alembic upgrade head
   ```

4. **Access the Application**

   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

### Running Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── config.py         # Environment configuration
│   │   ├── db.py             # Database setup
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── celery_app.py     # Celery configuration
│   │   ├── tasks/            # Celery tasks
│   │   ├── providers/        # AI provider adapters
│   │   ├── utils/            # Utility functions
│   │   └── migrations/       # Alembic migrations
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js app directory
│   │   ├── components/       # React components
│   │   └── lib/              # Utilities
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── .env
```

## API Endpoints

- `GET /` - Health check
- `GET /health` - Detailed health check
- `GET /docs` - API documentation (Swagger UI)

## Environment Variables

See `.env.example` for a complete list of environment variables.

## License

ISC
