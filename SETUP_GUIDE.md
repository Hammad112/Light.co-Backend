# LIGHT Health Backend - Setup & Deployment Guide

## Complete Project Structure

```
light-health-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI app + lifespan
│   ├── config.py                   # Pydantic Settings
│   ├── database.py                 # SQLAlchemy async setup
│   ├── models/
│   │   ├── __init__.py
│   │   ├── article.py              # Article ORM model
│   │   ├── keyword.py              # Keyword ORM model
│   │   ├── pipeline.py             # PipelineRun + PipelineLog
│   │   └── brand.py                # BrandSettings ORM model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── article.py              # ArticleResponse, PublishRequest
│   │   ├── keyword.py              # KeywordResponse, etc.
│   │   ├── pipeline.py             # PipelineRunResponse, etc.
│   │   ├── brand.py                # BrandSettingsResponse
│   │   └── generate.py             # GenerateRequest, QualityScore
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── generate.py             # POST /api/generate (SSE)
│   │   ├── articles.py             # CRUD /api/articles
│   │   ├── pipeline.py             # /api/pipeline/* endpoints
│   │   ├── analytics.py            # /api/analytics/* endpoints
│   │   ├── keywords.py             # CRUD /api/keywords
│   │   └── brand.py                # GET/PUT /api/brand
│   ├── services/
│   │   ├── __init__.py
│   │   ├── claude_service.py       # Claude API + streaming
│   │   ├── shopify_service.py      # Shopify Admin API
│   │   ├── quality_service.py      # Quality scoring
│   │   └── pipeline_service.py     # Orchestration logic
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── auth.py                 # API key validation
│   │   └── logging.py              # Request/response logging
│   └── jobs/
│       ├── __init__.py
│       └── daily_article.py        # APScheduler cron job
├── alembic/
│   ├── __init__.py
│   ├── env.py                      # Alembic configuration
│   ├── script.py.mako              # Migration template
│   └── versions/                   # Migration files
├── scripts/
│   └── seed.py                     # Database seeding script
├── tests/
│   ├── conftest.py                 # Pytest fixtures
│   ├── test_generate.py            # Generation tests
│   ├── test_pipeline.py            # Pipeline tests
│   └── test_shopify.py             # Shopify tests
├── .env.example                    # Environment template
├── .gitignore                      # Git ignore rules
├── README.md                       # Main documentation
├── requirements.txt                # Production dependencies
├── requirements-dev.txt            # Development dependencies
├── pyproject.toml                  # Python project config
├── Dockerfile                      # Docker image
├── docker-compose.yml              # Docker Compose config
└── alembic.ini                     # Alembic settings
```

## Quick Start (5 Minutes)

### 1. Prerequisites

```bash
# Install Python 3.12
python --version  # Should be 3.12+

# Ensure PostgreSQL is running
psql --version
```

### 2. Install Dependencies

```bash
cd light-health-backend
python -m venv venv

# Activate venv
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env with your values:
# - API_SECRET_KEY=your-strong-random-key
# - DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/light_health_content
# - ANTHROPIC_API_KEY=sk-ant-...
# - SHOPIFY_STORE_DOMAIN=yourstore.myshopify.com
# - SHOPIFY_ACCESS_TOKEN=shpat_...
# - SHOPIFY_DEFAULT_BLOG_ID=12345678
```

### 4. Initialize Database

```bash
# Create database and tables
python -m alembic upgrade head

# Seed initial data (keywords + brand settings)
python scripts/seed.py
```

### 5. Start Server

```bash
# Development with auto-reload
uvicorn app.main:app --reload --port 3001

# Production (no reload)
uvicorn app.main:app --port 3001 --workers 4
```

Visit: `http://localhost:3001/docs`

## Docker Deployment

### Local Development with Docker

```bash
# Start PostgreSQL
docker-compose up postgres

# In another terminal, initialize DB:
docker-compose run --rm app python scripts/seed.py

# Start app
docker-compose --profile with-app up
```

### Production Docker Build

```bash
# Build image
docker build -t light-health-backend:1.0.0 .

# Run container
docker run -d \
  --name light-backend \
  -p 3001:3001 \
  -e DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/db \
  -e ANTHROPIC_API_KEY=sk-ant-... \
  -e API_SECRET_KEY=strong-key \
  --link postgres \
  light-health-backend:1.0.0

# Or use docker-compose with environment file
docker-compose --profile with-app up -d
```

## Environment Variables

**Required:**

- `DATABASE_URL` - PostgreSQL connection string
- `ANTHROPIC_API_KEY` - Claude API key
- `SHOPIFY_STORE_DOMAIN` - Shopify domain
- `SHOPIFY_ACCESS_TOKEN` - Shopify admin token
- `SHOPIFY_DEFAULT_BLOG_ID` - Target blog ID
- `API_SECRET_KEY` - Strong random key (min 32 chars)

**Optional:**

- `ENVIRONMENT` - "development" or "production" (default: development)
- `PORT` - Server port (default: 3001)
- `PIPELINE_ENABLED` - Enable/disable cron (default: true)
- `QUALITY_GATE_THRESHOLD` - Quality score minimum (default: 80)
- `SLACK_WEBHOOK_URL` - Slack notifications
- `FRONTEND_URL` - CORS allowed origin (default: http://localhost:3000)
- `CLAUDE_MODEL` - Claude model version (default: claude-sonnet-4-20250514)

## Testing

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# With coverage report
pytest --cov=app --cov-report=html

# Specific test file
pytest tests/test_generate.py -v

# Watch mode
pytest-watch tests/
```

## Database Migrations

### Creating Migrations

```bash
# Auto-generate migration from model changes
python -m alembic revision --autogenerate -m "Add new field to articles"

# Manual migration
python -m alembic revision -m "Manual migration"
```

### Applying Migrations

```bash
# Apply all pending
python -m alembic upgrade head

# Apply specific migration
python -m alembic upgrade ae1027a6acf

# Rollback one migration
python -m alembic downgrade -1

# Rollback to specific revision
python -m alembic downgrade ae1027a6acf
```

## API Usage Examples

### Generate Article

```bash
# Request
curl -X POST http://localhost:3001/api/generate \
  -H "x-api-key: your-api-secret-key" \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": ["visceral fat", "body composition"],
    "article_type": "Educational",
    "audience": "health-conscious consumers",
    "word_count": 1200,
    "internal_links": true
  }'

# Response: Server-Sent Events (SSE) stream
event: progress
data: {"step": "Initializing brand voice", "percent": 10}

event: progress
data: {"step": "Writing clinical copy", "percent": 50}

event: article
data: {"title": "...", "slug": "...", "body": "...", ...}

event: quality
data: {"brand_score": 85, "seo_score": 92, "fact_score": 88, "overall": 88, ...}

event: done
data: {"article_id": "uuid-here"}
```

### List Articles

```bash
curl http://localhost:3001/api/articles?page=1&limit=20 \
  -H "x-api-key: your-api-secret-key"
```

### Trigger Pipeline

```bash
curl -X POST http://localhost:3001/api/pipeline/run \
  -H "x-api-key: your-api-secret-key"

# Response
{"message": "Pipeline started", "run_id": "background"}
```

### Get Pipeline Status

```bash
curl http://localhost:3001/api/pipeline/status \
  -H "x-api-key: your-api-secret-key"

# Response
{
  "last_run": {...},
  "next_run": "2026-05-21T06:00:00",
  "cron_enabled": true,
  "stats": {
    "total_runs": 15,
    "success_rate": 93.33,
    "avg_article_score": 87,
    "articles_this_week": 5
  }
}
```

## Production Checklist

- [ ] Set `ENVIRONMENT=production`
- [ ] Generate strong `API_SECRET_KEY` (use `openssl rand -base64 32`)
- [ ] Use managed PostgreSQL (AWS RDS, Azure Database, etc.)
- [ ] Configure database backups
- [ ] Set up HTTPS/SSL (reverse proxy with Nginx/HAProxy)
- [ ] Configure log aggregation (ELK, Datadog, New Relic, etc.)
- [ ] Set up monitoring/alerting
- [ ] Configure Slack webhooks for notifications
- [ ] Set up CI/CD pipeline
- [ ] Implement rate limiting higher than dev defaults
- [ ] Use secrets manager (AWS Secrets Manager, HashiCorp Vault)
- [ ] Set up database connection pooling
- [ ] Configure auto-scaling if using containers
- [ ] Test disaster recovery procedures

## Troubleshooting

### Database Connection Error

```
Error: could not translate host name "postgres" to address
```

**Fix:** Ensure PostgreSQL is running and DATABASE_URL is correct

```bash
psql $DATABASE_URL -c "SELECT 1"  # Test connection
```

### Claude API Error

```
Error: Invalid API key or authentication failed
```

**Fix:** Verify ANTHROPIC_API_KEY

```bash
curl https://api.anthropic.com/v1/models -H "x-api-key: $ANTHROPIC_API_KEY"
```

### Shopify Authentication Error

```
Error: Unauthorized (401)
```

**Fix:** Verify Shopify credentials and token scopes

- Check SHOPIFY_STORE_DOMAIN matches your store
- Verify SHOPIFY_ACCESS_TOKEN is valid
- Token must have: write_articles, read_articles scopes

### Port Already in Use

```
Address already in use: ('0.0.0.0', 3001)
```

**Fix:** Kill existing process or use different port

```bash
# Find process on port 3001
lsof -i :3001
kill -9 <PID>

# Or use different port
uvicorn app.main:app --port 3002
```

## Performance Tuning

### Database Connection Pooling

```python
# In database.py, increase pool size
engine = create_async_engine(
    settings.database_url,
    pool_size=20,          # Max connections
    max_overflow=40,       # Queue size
    pool_pre_ping=True,
)
```

### Uvicorn Workers

```bash
# Production: 2-4 workers per CPU
uvicorn app.main:app --workers 4 --port 3001
```

### Rate Limiting

Adjust in main.py:

```python
@limiter.limit("100/hour")  # Increase as needed
```

## Monitoring

### Health Check

```bash
curl http://localhost:3001/health
# {"status": "ok", "timestamp": "...", "version": "1.0.0", "environment": "development"}
```

### Logs

```bash
# View structured JSON logs
tail -f app.log | jq .

# Filter by level
cat app.log | jq 'select(.level == "ERROR")'
```

### Metrics

Access analytics endpoints:

```bash
curl http://localhost:3001/api/analytics/overview \
  -H "x-api-key: your-api-secret-key"

curl http://localhost:3001/api/analytics/timeline?days=30 \
  -H "x-api-key: your-api-secret-key"
```

## Code Quality

```bash
# Format code (black)
black .

# Lint (ruff)
ruff check .

# Type checking (mypy)
mypy app/

# All at once
black . && ruff check . && mypy app/
```

## Support

For issues:

1. Check logs: `tail -f app.log`
2. Check database: `psql $DATABASE_URL -c "SELECT * FROM articles LIMIT 1"`
3. Test API key: `curl -H "x-api-key: $API_SECRET_KEY" http://localhost:3001/health`
4. Contact: dev@lightinnovation.ai

---

**LIGHT Health — Clinical precision meets human warmth.**
