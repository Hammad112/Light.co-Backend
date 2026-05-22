# README for LIGHT Health AI Content OS Backend

## LIGHT Health AI Content OS - Backend

Claude-powered automated blog content system for LIGHT Health that generates SEO-optimized articles and publishes them to Shopify.

### Features

- **AI-Powered Content Generation**: Uses Claude Sonnet with streaming for real-time article generation
- **SEO Optimization**: Automated keyword insertion, meta tag generation, and quality scoring
- **Shopify Integration**: Direct publishing to Shopify blog with metadata sync
- **Quality Gates**: Multi-criteria scoring (brand voice, SEO, factuality) with automatic retries
- **Scheduled Pipeline**: Daily automated content generation at 06:00 UTC
- **Keyword Rotation**: Intelligent keyword selection with priority levels and usage tracking
- **Real-time Streaming**: Server-Sent Events (SSE) for live progress updates
- **Comprehensive Logging**: Structured JSON logging with detailed pipeline execution logs
- **Rate Limiting**: API rate limiting with slowapi
- **Production-Ready**: Async/await throughout, proper error handling, Pydantic v2 validation

### Tech Stack

- **Python 3.12**
- **FastAPI** with async support
- **SQLAlchemy 2.0** async ORM
- **PostgreSQL** with asyncpg
- **Anthropic Claude API** (v0.30+)
- **APScheduler** for cron jobs
- **Uvicorn** ASGI server

### Quick Start

#### Prerequisites

- Python 3.12+
- PostgreSQL 14+
- Docker & Docker Compose (optional)

#### Setup

1. **Clone and install dependencies:**

```bash
cd light-health-backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment:**

```bash
cp .env.example .env
# Edit .env with your credentials:
# - ANTHROPIC_API_KEY
# - SHOPIFY_STORE_DOMAIN, SHOPIFY_ACCESS_TOKEN, SHOPIFY_DEFAULT_BLOG_ID
# - DATABASE_URL (PostgreSQL)
# - API_SECRET_KEY (strong random key)
```

3. **Initialize database:**

```bash
python -m alembic upgrade head
python scripts/seed.py
```

4. **Start the server:**

```bash
uvicorn app.main:app --reload --port 3001
```

Server runs at `http://localhost:3001`

### Docker Setup

```bash
# Start PostgreSQL only
docker-compose up postgres

# Or start with app
docker-compose --profile with-app up
```

### API Documentation

Available at `http://localhost:3001/docs` (Swagger UI)

### Key Endpoints

#### Content Generation

- `POST /api/generate` - Generate article with SSE streaming (requires API key)
  - Stream events: progress, article, quality, done, error

#### Article Management

- `GET /api/articles` - List articles (paginated)
- `GET /api/articles/{id}` - Get article details
- `PATCH /api/articles/{id}` - Update article
- `DELETE /api/articles/{id}` - Soft delete (mark failed)
- `POST /api/articles/{id}/publish` - Publish to Shopify

#### Pipeline Control

- `GET /api/pipeline/status` - Pipeline status and stats
- `POST /api/pipeline/run` - Manually trigger pipeline
- `GET /api/pipeline/runs` - List recent runs
- `GET /api/pipeline/runs/{id}/logs` - Get logs for a run

#### Keywords

- `GET /api/keywords` - List keywords
- `POST /api/keywords` - Create keyword
- `GET /api/keywords/{id}` - Get keyword
- `PATCH /api/keywords/{id}` - Update keyword
- `DELETE /api/keywords/{id}` - Delete keyword

#### Brand Settings

- `GET /api/brand` - Get brand settings
- `PUT /api/brand` - Update brand settings

#### Analytics

- `GET /api/analytics/overview` - Overview statistics
- `GET /api/analytics/timeline` - Publication timeline

#### Health

- `GET /health` - Health check (no auth required)
- `GET /` - Root info (no auth required)

### Authentication

All endpoints except `/health` and `/` require API key in header:

```bash
curl -H "x-api-key: your-api-secret-key" http://localhost:3001/api/articles
```

### Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=app

# Specific test file
pytest tests/test_generate.py -v
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Seeding Data

```bash
python scripts/seed.py
```

This creates:

- 30 health keywords with priority levels
- Default brand settings with system prompt

### Configuration

All settings from `.env` are validated by Pydantic at startup. Required:

- `DATABASE_URL`: PostgreSQL connection string
- `ANTHROPIC_API_KEY`: Claude API key
- `SHOPIFY_STORE_DOMAIN`: Shopify domain
- `SHOPIFY_ACCESS_TOKEN`: Shopify admin token
- `SHOPIFY_DEFAULT_BLOG_ID`: Target blog ID
- `API_SECRET_KEY`: Strong random key for API authentication

### Logging

Structured JSON logging with structlog. Logs include:

- Request/response details
- Pipeline execution steps
- API call details
- Errors with full tracebacks

### Production Deployment

1. Set `ENVIRONMENT=production`
2. Use strong `API_SECRET_KEY`
3. Enable HTTPS (reverse proxy)
4. Configure PostgreSQL connection pooling
5. Set up log aggregation (ELK, Datadog, etc.)
6. Configure Slack webhooks for notifications
7. Set up database backups
8. Use managed PostgreSQL service

### Rate Limiting

- `/api/generate`: 10 requests/hour
- `/api/pipeline/run`: 5 requests/hour
- Other endpoints: 100 requests/15 minutes

### Architecture

```
app/
├── main.py              - FastAPI app setup
├── config.py            - Settings/environment
├── database.py          - SQLAlchemy async setup
├── models/              - SQLAlchemy ORM models
├── schemas/             - Pydantic request/response models
├── services/            - Business logic (Claude, Shopify, Pipeline)
├── routers/             - API endpoint handlers
├── middleware/          - Auth and logging
└── jobs/                - Scheduled tasks
```

### Development

```bash
# Format code
black .

# Lint
ruff check .

# Type checking
mypy app/

# All checks
black . && ruff check . && mypy app/
```

### Troubleshooting

**Database connection error:**

- Check `DATABASE_URL` in `.env`
- Ensure PostgreSQL is running
- Verify credentials

**Claude API error:**

- Verify `ANTHROPIC_API_KEY` is valid
- Check API usage/limits
- Monitor anthropic dashboard

**Shopify publishing fails:**

- Verify `SHOPIFY_STORE_DOMAIN`, `SHOPIFY_ACCESS_TOKEN`
- Check blog ID exists
- Verify token has correct scopes

### Support & Contributing

For issues or questions, contact dev@lightinnovation.ai

---

**LIGHT Health - Clinical precision meets human warmth.**
