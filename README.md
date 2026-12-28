# 🖥️ Judge My Setup

**Rate it. Improve it. Visualize it.**

An AI-powered web platform where users upload desk or room setup photos and receive AI-generated analysis with scores, playful commentary, and actionable improvement suggestions.

---

## Architecture

```
judge-my-setup/
├── backend/              # FastAPI (Python)
│   ├── api/              # Route modules
│   │   ├── auth.py       # Authentication (Supabase Auth)
│   │   ├── upload.py     # Image upload (Supabase Storage)
│   │   ├── analysis.py   # Analysis pipeline orchestration
│   │   └── gallery.py    # Public gallery & ratings
│   ├── core/
│   │   └── config.py     # Pydantic Settings (env vars)
│   ├── models/           # Pydantic schemas
│   │   ├── user.py
│   │   ├── setup.py
│   │   └── rating.py
│   ├── services/         # Business logic (decoupled)
│   │   ├── yolo_service.py        # Object detection
│   │   ├── scoring_engine.py      # Configurable scoring
│   │   ├── suggestion_service.py  # Ollama LLM integration
│   │   └── gallery_service.py     # Gallery & ratings DB ops
│   ├── utils/
│   │   ├── image_utils.py
│   │   └── logger.py
│   ├── main.py           # FastAPI entry point
│   └── requirements.txt
├── frontend/             # Next.js + Tailwind CSS
│   └── src/
│       ├── app/          # Pages (App Router)
│       │   ├── page.tsx            # Landing page
│       │   ├── login/page.tsx
│       │   ├── signup/page.tsx
│       │   ├── dashboard/page.tsx  # Upload & results
│       │   ├── gallery/page.tsx    # Public gallery
│       │   └── setup/[id]/page.tsx # Shareable detail
│       ├── components/   # Reusable UI components
│       │   ├── UploadCard.tsx
│       │   ├── ScoreCard.tsx
│       │   ├── SuggestionPanel.tsx
│       │   ├── SetupCard.tsx
│       │   ├── Navbar.tsx
│       │   └── ThemeToggle.tsx
│       └── lib/          # Client libraries
│           ├── api.ts    # Backend API client
│           └── supabase.ts
└── .env                  # Root env (Supabase creds)
```

## Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **Supabase** project (free tier works)
- **Ollama** (optional — fallback suggestions work without it)

## Setup Instructions

### 1. Clone & Install

```bash
# Backend
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

```bash
# Frontend
cd frontend
npm install
```

### 2. Environment Variables

**Backend** — copy `backend/.env.example` to `.env` in the project root and fill in:
- `SUPABASE_URL` — your Supabase project URL
- `SUPABASE_SERVICE_KEY` — your service-role key

**Frontend** — copy `frontend/.env.example` to `frontend/.env.local`:
- `NEXT_PUBLIC_SUPABASE_URL` — same URL
- `NEXT_PUBLIC_SUPABASE_ANON_KEY` — your anon/publishable key

### 3. Supabase Database Setup

Create these tables in your Supabase dashboard (SQL Editor):

```sql
-- Setups table
CREATE TABLE setups (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  user_id UUID REFERENCES auth.users(id) NOT NULL,
  image_url TEXT NOT NULL,
  analysis JSONB,
  is_public BOOLEAN DEFAULT false,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Ratings table
CREATE TABLE ratings (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  setup_id UUID REFERENCES setups(id) ON DELETE CASCADE NOT NULL,
  user_id UUID REFERENCES auth.users(id) NOT NULL,
  cleanliness INT CHECK (cleanliness BETWEEN 1 AND 5),
  vibe INT CHECK (vibe BETWEEN 1 AND 5),
  functionality INT CHECK (functionality BETWEEN 1 AND 5),
  created_at TIMESTAMPTZ DEFAULT now(),
  UNIQUE(setup_id, user_id)
);

-- Enable RLS
ALTER TABLE setups ENABLE ROW LEVEL SECURITY;
ALTER TABLE ratings ENABLE ROW LEVEL SECURITY;

-- Storage bucket
INSERT INTO storage.buckets (id, name, public) VALUES ('setup-images', 'setup-images', true);
```

### 4. Ollama (Optional)

```bash
# Install Ollama: https://ollama.com
ollama pull llama3
ollama serve
```

### 5. YOLO (Optional)

```bash
pip install ultralytics
# Model auto-downloads on first run
```

### 6. Run Development Servers

```bash
# Terminal 1 — Backend
cd backend
uvicorn main:app --reload --port 8000

# Terminal 2 — Frontend
cd frontend
npm run dev
```

- **Frontend**: http://localhost:3000
- **Backend API docs**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/health

## Analysis Pipeline

```
Upload Image → YOLO Detection → Object List
                                    ↓
                           Scoring Engine → Scores (0-10)
                                    ↓
                         Suggestion Engine (Ollama) → Commentary + Improvements
                                    ↓
                            Structured JSON Response
```

## Scoring System

| Category     | Weight | Boosted by               | Penalized by        |
|-------------|--------|--------------------------|---------------------|
| Cleanliness | 30%    | Plants, clean surfaces   | Food, clutter       |
| Aesthetics  | 25%    | Plants, art, lamps       | Clutter             |
| Productivity| 25%    | Monitors, keyboard, books| Distractions        |
| Lighting    | 20%    | Lamps, natural light     | Dark setups         |

Scoring rules are configurable in `services/scoring_engine.py`.

## Future Versions (Planned)

- **v2**: Interior theme engine, AI reference image generation
- **v3**: AR preview with Three.js + WebXR

The codebase is structured so these features can be added without rewriting core modules.

## License

MIT
