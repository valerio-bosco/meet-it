# Meeting Intelligence Platform

Turn meeting recordings into structured, searchable organizational knowledge. Upload audio, get transcripts, summaries, decisions, and action items — all via a REST API.

## Features

- **Audio transcription** — OpenAI Whisper, local Whisper, or AssemblyAI
- **AI-powered extraction** — summaries, decisions, and action items via Ollama (free/local), Claude, or GPT
- **Full-text search** — search across transcripts, summaries, decisions, and action items (PostgreSQL FTS)
- **Background processing** — Celery + Redis pipeline: transcribe → summarize → extract
- **Pluggable providers** — swap transcription, LLM, and storage backends via environment variables
- **JWT authentication** — access + refresh tokens, bcrypt password hashing
- **Dual storage** — local filesystem for development, S3 for production

## Architecture

```
Client
  │
  ▼
API Service (FastAPI)
  │
  ├── PostgreSQL (data + full-text search)
  ├── Redis (task broker)
  └── Celery Workers
        ├── Transcription Provider (Whisper / AssemblyAI)
        ├── LLM Provider (Ollama / Claude / OpenAI)
        └── Storage Provider (Local / S3)
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- (Optional) API keys if using cloud providers — **not needed for the free local setup**

### Setup (100% Free — Local Models)

The default configuration uses **local Whisper** for transcription and **Ollama** for summarization/extraction. No API keys required.

```bash
# Configure
cp .env.example .env

# Start all services (includes Ollama)
docker compose up --build

# Pull the LLM model into Ollama (first time only)
docker compose exec ollama ollama pull llama3
```

### Setup (Cloud Providers)

If you prefer cloud APIs, edit `.env` to set your provider and API keys:

```bash
cp .env.example .env
# Edit .env:
#   TRANSCRIPTION_PROVIDER=openai_whisper
#   LLM_PROVIDER=claude
#   OPENAI_API_KEY=sk-...
#   ANTHROPIC_API_KEY=sk-ant-...

docker compose up --build
```

The API will be available at `http://localhost:8000` with interactive docs at `http://localhost:8000/docs`.

### Local Development (without Docker)

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Start PostgreSQL and Redis (e.g. via brew or docker)
# Then configure .env with connection URLs

# Run migrations
alembic upgrade head

# Start the API
uvicorn app.main:app --reload

# Start the Celery worker (separate terminal)
celery -A app.workers.celery_app worker --loglevel=info
```

## Configuration

All configuration is via environment variables (or `.env` file):

### Provider Selection

| Variable | Options | Default |
|---|---|---|
| `TRANSCRIPTION_PROVIDER` | `local_whisper`, `openai_whisper`, `assemblyai` | `local_whisper` |
| `LLM_PROVIDER` | `ollama`, `claude`, `openai` | `ollama` |
| `STORAGE_BACKEND` | `local`, `s3` | `local` |

### Ollama (Free, Local)

| Variable | Default |
|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` |
| `OLLAMA_MODEL` | `llama3` |

### API Keys (only needed for cloud providers)

| Variable | Required for |
|---|---|
| `OPENAI_API_KEY` | OpenAI Whisper transcription and/or OpenAI LLM |
| `ANTHROPIC_API_KEY` | Claude LLM |
| `ASSEMBLYAI_API_KEY` | AssemblyAI transcription |

### Infrastructure

| Variable | Default |
|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://meetings:meetings@localhost:5432/meetings_db` |
| `REDIS_URL` | `redis://localhost:6379/0` |
| `SECRET_KEY` | `change-me-to-a-real-secret-key` |

### Storage

| Variable | Description |
|---|---|
| `LOCAL_STORAGE_PATH` | Path for local file storage (default: `./storage`) |
| `S3_BUCKET` | S3 bucket name |
| `S3_REGION` | AWS region (default: `us-east-1`) |
| `S3_ENDPOINT_URL` | Custom endpoint (for MinIO, etc.) |
| `AWS_ACCESS_KEY_ID` | AWS credentials |
| `AWS_SECRET_ACCESS_KEY` | AWS credentials |

## API Reference

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Create a new account |
| POST | `/auth/login` | Get access + refresh tokens |
| POST | `/auth/refresh` | Refresh an expired access token |
| GET | `/auth/me` | Get current user info |

### Meetings

| Method | Endpoint | Description |
|---|---|---|
| POST | `/meetings` | Upload a recording (multipart: `file` + `metadata` JSON) |
| GET | `/meetings` | List meetings (paginated, filterable by `status`) |
| GET | `/meetings/{id}` | Full meeting detail with transcript, summary, decisions, actions |
| DELETE | `/meetings/{id}` | Delete a meeting and all associated data |

### Decisions & Action Items

| Method | Endpoint | Description |
|---|---|---|
| GET | `/decisions` | List decisions (filter by `meeting_id`) |
| GET | `/decisions/{id}` | Get a single decision |
| GET | `/actions` | List action items (filter by `meeting_id`, `assignee`, `status`) |
| GET | `/actions/{id}` | Get a single action item |
| PATCH | `/actions/{id}` | Update action item status or deadline |

### Search

| Method | Endpoint | Description |
|---|---|---|
| GET | `/search?q=<query>` | Full-text search across all meeting content |

### Settings

| Method | Endpoint | Description |
|---|---|---|
| GET | `/settings/providers` | View current and available providers |

## Usage Examples

### Register and Login

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "securepass", "full_name": "Alice"}'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "securepass"}'
# Returns: {"access_token": "...", "refresh_token": "...", "token_type": "bearer"}
```

### Upload a Meeting

```bash
curl -X POST http://localhost:8000/meetings \
  -H "Authorization: Bearer <access_token>" \
  -F "file=@meeting.mp3" \
  -F 'metadata={"title": "Product Roadmap", "date": "2026-03-14T10:00:00Z", "participants": ["Alice", "Bob"]}'
```

### Check Processing Status

```bash
curl http://localhost:8000/meetings/<meeting_id> \
  -H "Authorization: Bearer <access_token>"
# status will progress: uploaded → transcribing → summarizing → extracting → completed
```

### Search

```bash
curl "http://localhost:8000/search?q=launch%20date" \
  -H "Authorization: Bearer <access_token>"
```

### Update an Action Item

```bash
curl -X PATCH http://localhost:8000/actions/<action_id> \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

## Processing Pipeline

When a meeting is uploaded, a Celery task runs the following pipeline:

```
Audio Upload
  │
  ▼
Transcription (local Whisper / OpenAI Whisper / AssemblyAI)
  │
  ▼
Summary Generation (Ollama / Claude / GPT)
  │
  ▼
Decision Extraction (Ollama / Claude / GPT)
  │
  ▼
Action Item Extraction (Ollama / Claude / GPT)
  │
  ▼
Status: completed
```

Each step updates the meeting's `status` field. If processing fails, the status is set to `failed` with an error message, and the task retries up to 3 times.

## End-to-End Example

Here's what happens when you upload a real meeting recording and how the extracted knowledge looks.

### 1. Upload

```bash
curl -X POST http://localhost:8000/meetings \
  -H "Authorization: Bearer eyJhb..." \
  -F "file=@sprint-planning-2026-03-10.mp3" \
  -F 'metadata={"title": "Sprint Planning - March 10", "date": "2026-03-10T09:00:00Z", "participants": ["Alice", "Bob", "Carol"], "source": "zoom"}'
```

Response:
```json
{
  "id": "a74005e4-f41f-413a-a0e2-3d73032f6fcb",
  "title": "Sprint Planning - March 10",
  "status": "uploaded",
  "participants": [
    {"name": "Alice"},
    {"name": "Bob"},
    {"name": "Carol"}
  ]
}
```

### 2. Processing completes (~1-5 min)

The background worker runs the full pipeline. Once `status` is `"completed"`, call `GET /meetings/{id}`:

```json
{
  "id": "a74005e4-f41f-413a-a0e2-3d73032f6fcb",
  "title": "Sprint Planning - March 10",
  "date": "2026-03-10T09:00:00Z",
  "status": "completed",
  "participants": [
    {"name": "Alice"},
    {"name": "Bob"},
    {"name": "Carol"}
  ],

  "transcript": {
    "text": "Alice: Alright, let's go over what we're targeting for this sprint. The big priority is getting the checkout flow redesigned before the end of the month. Bob: I've already started on the API changes. I think I can have the payment endpoint refactored by Wednesday. Carol: On my side, the new cart UI components are mostly done. I still need to wire up the discount code validation. Alice: Great. Let's also make sure we address the performance issue on the dashboard — customers have been complaining about slow load times. Bob: I can look into that after the checkout work. Probably a query optimization issue. Alice: Sounds good. One more thing — leadership wants a demo of the new checkout by March 20th. So that's our hard deadline. Carol: Got it. I'll sync with Bob on the integration testing by Friday.",
    "segments": [
      {"start": 0.0, "end": 8.2, "text": "Alright, let's go over what we're targeting for this sprint...", "speaker": "Alice"},
      {"start": 8.2, "end": 18.5, "text": "I've already started on the API changes...", "speaker": "Bob"},
      {"start": 18.5, "end": 30.1, "text": "On my side, the new cart UI components are mostly done...", "speaker": "Carol"}
    ]
  },

  "summary": {
    "text": "The team held a sprint planning meeting to prioritize work for the current sprint. The main focus is redesigning the checkout flow before the end of March, with a leadership demo scheduled for March 20th. Bob is handling API/payment endpoint refactoring, while Carol is finishing the cart UI and discount code validation. A secondary priority is fixing dashboard performance issues reported by customers, which Bob will investigate after the checkout work.",
    "key_points": [
      "Checkout flow redesign is the top priority for this sprint",
      "Leadership demo scheduled for March 20th (hard deadline)",
      "Dashboard performance issues need to be addressed (likely query optimization)",
      "Integration testing sync planned between Bob and Carol by Friday"
    ]
  },

  "decisions": [
    {
      "id": "d1a2b3c4-...",
      "description": "Checkout flow redesign is the top priority for this sprint"
    },
    {
      "id": "e5f6a7b8-...",
      "description": "Dashboard performance fix will be handled after checkout work is complete"
    },
    {
      "id": "c9d0e1f2-...",
      "description": "March 20th set as hard deadline for the checkout demo to leadership"
    }
  ],

  "action_items": [
    {
      "id": "f1e2d3c4-...",
      "assignee": "Bob",
      "description": "Refactor payment endpoint API",
      "deadline": "2026-03-12T00:00:00Z",
      "status": "pending"
    },
    {
      "id": "a5b6c7d8-...",
      "assignee": "Carol",
      "description": "Wire up discount code validation in cart UI",
      "deadline": null,
      "status": "pending"
    },
    {
      "id": "b9c0d1e2-...",
      "assignee": "Bob",
      "description": "Investigate and fix dashboard performance/slow load times",
      "deadline": null,
      "status": "pending"
    },
    {
      "id": "d3e4f5a6-...",
      "assignee": "Carol",
      "description": "Sync with Bob on integration testing",
      "deadline": "2026-03-14T00:00:00Z",
      "status": "pending"
    }
  ]
}
```

### 3. Search across meetings

Later, anyone on the team can search for past context:

```bash
curl "http://localhost:8000/search?q=checkout%20deadline" \
  -H "Authorization: Bearer eyJhb..."
```

```json
{
  "query": "checkout deadline",
  "results": [
    {
      "type": "decision",
      "meeting_id": "a74005e4-...",
      "meeting_title": "Sprint Planning - March 10",
      "excerpt": "March 20th set as hard <b>deadline</b> for the <b>checkout</b> demo to leadership",
      "relevance": 0.85
    },
    {
      "type": "transcript",
      "meeting_id": "a74005e4-...",
      "meeting_title": "Sprint Planning - March 10",
      "excerpt": "leadership wants a demo of the new <b>checkout</b> by March 20th. So that's our hard <b>deadline</b>",
      "relevance": 0.72
    }
  ],
  "total": 2
}
```

### 4. Track action items

```bash
# What's on Bob's plate?
curl "http://localhost:8000/actions?assignee=Bob&status=pending" \
  -H "Authorization: Bearer eyJhb..."

# Mark a task as done
curl -X PATCH http://localhost:8000/actions/f1e2d3c4-... \
  -H "Authorization: Bearer eyJhb..." \
  -H "Content-Type: application/json" \
  -d '{"status": "completed"}'
```

This is how unstructured meeting audio becomes **searchable, structured company knowledge** — transcripts, summaries, decisions, and action items, all queryable via API.

## Data Model

```
┌──────────┐     ┌──────────────┐     ┌──────────────┐
│  Users   │────<│   Meetings   │>────│ Participants │
└──────────┘     └──────┬───────┘     └──────────────┘
                        │
          ┌─────────────┼─────────────┐
          │             │             │
    ┌─────┴─────┐ ┌─────┴─────┐ ┌────┴──────┐
    │Transcripts│ │ Summaries │ │ Decisions │
    └───────────┘ └───────────┘ └───────────┘
          │
    ┌─────┴──────┐
    │ActionItems │
    └────────────┘
```

## Tech Stack

| Component | Technology |
|---|---|
| API | FastAPI (Python 3.12) |
| Database | PostgreSQL 16 |
| Search | PostgreSQL full-text search |
| Task queue | Celery + Redis |
| Auth | JWT (python-jose) + bcrypt |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Containerization | Docker + Docker Compose |

## License

MIT
