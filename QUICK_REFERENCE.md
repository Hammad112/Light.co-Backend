# LIGHT Health Backend - Developer Quick Reference

## Project at a Glance

**Purpose:** Claude-powered automated blog content generation for LIGHT Health
**Language:** Python 3.12
**Framework:** FastAPI + SQLAlchemy async ORM
**Database:** PostgreSQL with asyncpg
**Deployment:** Docker ready, production-ready code

---

## Start Server in 3 Commands

```bash
source venv/bin/activate
python scripts/seed.py  # First time only
uvicorn app.main:app --reload --port 3001
```

Then visit: http://localhost:3001/docs

---

## File Organization Quick Map

| What                            | Where                    |
| ------------------------------- | ------------------------ |
| Database models                 | `app/models/`            |
| Request/response schemas        | `app/schemas/`           |
| Claude, Shopify, Pipeline logic | `app/services/`          |
| HTTP endpoints                  | `app/routers/`           |
| API authentication              | `app/middleware/auth.py` |
| Scheduled jobs                  | `app/jobs/`              |
| Settings from .env              | `app/config.py`          |
| Database setup                  | `app/database.py`        |
| Tests                           | `tests/`                 |
| Migrations                      | `alembic/versions/`      |

---

## Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Format code
black .

# Lint
ruff check .

# Type check
mypy app/

# Run tests
pytest

# Run tests with coverage
pytest --cov=app

# Create database migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback last migration
alembic downgrade -1

# Seed database
python scripts/seed.py

# Start development server
uvicorn app.main:app --reload --port 3001

# Start production server
uvicorn app.main:app --port 3001 --workers 4
```

---

## Environment Setup

1. Copy template:

   ```bash
   cp .env.example .env
   ```

2. Edit .env with:
   - ANTHROPIC_API_KEY (Claude)
   - SHOPIFY_STORE_DOMAIN (e.g., mystore.myshopify.com)
   - SHOPIFY_ACCESS_TOKEN (Shopify admin API token)
   - SHOPIFY_DEFAULT_BLOG_ID (blog ID from Shopify)
   - DATABASE_URL (PostgreSQL connection)
   - API_SECRET_KEY (strong random key for auth)

---

## Key Concepts

### Article Generation Flow

```
Request (keywords)
  ↓
Stream from Claude with system prompt
  ↓
Parse JSON response
  ↓
Score article quality (brand, SEO, facts)
  ↓
If score < threshold: retry with feedback
  ↓
Save to database
  ↓
Return via SSE events
```

### Pipeline Orchestration (Automated)

```
Select keyword (with priority rotation)
  ↓
Generate article
  ↓
Quality gate check
  ↓
Save article
  ↓
Publish to Shopify
  ↓
Update keyword usage
  ↓
Send Slack notification (optional)
  ↓
Log all steps
```

### Database Relations

```
Article
├── pipeline_run_id → PipelineRun
├── keywords (array)
└── status (DRAFT/SCHEDULED/LIVE/FAILED)

PipelineRun
├── articles (many)
└── logs (many)

Keyword
└── Priority (HIGH/MEDIUM/LOW)

BrandSettings
└── system_prompt (for Claude)
```

---

## Key Endpoints for Testing

### Generate Article

```bash
curl -X POST http://localhost:3001/api/generate \
  -H "x-api-key: your-key" \
  -H "Content-Type: application/json" \
  -d '{"keywords": ["visceral fat"], "article_type": "Educational", "word_count": 1200}'
```

### List Articles

```bash
curl http://localhost:3001/api/articles \
  -H "x-api-key: your-key"
```

### Get Pipeline Status

```bash
curl http://localhost:3001/api/pipeline/status \
  -H "x-api-key: your-key"
```

### Trigger Pipeline

```bash
curl -X POST http://localhost:3001/api/pipeline/run \
  -H "x-api-key: your-key"
```

### Health Check (no auth needed)

```bash
curl http://localhost:3001/health
```

---

## Debugging

### Database Issues

```bash
# Test connection
psql $DATABASE_URL -c "SELECT 1"

# Check tables
psql $DATABASE_URL -c "\dt"

# Reset database (development only!)
alembic downgrade base
alembic upgrade head
python scripts/seed.py
```

### Claude API Issues

```bash
# Check API key
curl https://api.anthropic.com/v1/models \
  -H "x-api-key: $ANTHROPIC_API_KEY"

# Check in logs
grep -i claude app.log
```

### Shopify Issues

```bash
# Verify credentials
curl https://$SHOPIFY_STORE_DOMAIN/admin/api/2024-01/blogs.json \
  -H "X-Shopify-Access-Token: $SHOPIFY_ACCESS_TOKEN"

# Check blog ID
curl https://$SHOPIFY_STORE_DOMAIN/admin/api/2024-01/blogs.json \
  -H "X-Shopify-Access-Token: $SHOPIFY_ACCESS_TOKEN" | jq .
```

---

## Docker Quick Reference

```bash
# Build image
docker build -t light-backend:1.0 .

# Run container
docker run -d -p 3001:3001 \
  -e DATABASE_URL=postgresql+asyncpg://... \
  -e ANTHROPIC_API_KEY=sk-ant-... \
  light-backend:1.0

# Docker Compose
docker-compose up postgres          # DB only
docker-compose --profile with-app up  # With app

# View logs
docker logs -f light-backend

# Execute command in container
docker exec light-backend python scripts/seed.py
```

---

## Performance Tips

- Use connection pooling for database
- Enable query caching for frequently accessed data
- Batch Shopify API calls when possible
- Use uvicorn workers: `--workers 4`
- Monitor rate limit usage
- Check structured logs for slow operations

---

## Testing Patterns

```python
# Test generation
async def test_generate(test_client, auth_headers):
    response = await test_client.post(
        "/api/generate",
        json={"keywords": ["test"], "word_count": 1200},
        headers=auth_headers,
    )
    assert response.status_code == 200

# Test database
async def test_article_crud(test_db_session):
    article = Article(title="Test", slug="test", ...)
    test_db_session.add(article)
    await test_db_session.commit()
    assert article.id
```

---

## Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes, commit
git add .
git commit -m "feat: add new feature"

# Format and lint
black . && ruff check .

# Test
pytest

# Push
git push origin feature/new-feature

# Create PR
```

---

## Monitoring Checklist

- [ ] Check health endpoint: `/health`
- [ ] Monitor API response times
- [ ] Track pipeline success rate
- [ ] Watch database connection pool
- [ ] Review structured logs
- [ ] Check Slack notifications
- [ ] Monitor Claude API usage
- [ ] Track Shopify API calls
- [ ] Verify rate limiting
- [ ] Check error rates

---

## Production Deployment

1. Set environment to production
2. Use strong API key
3. Enable HTTPS (reverse proxy)
4. Configure monitoring/alerts
5. Set up log aggregation
6. Configure database backups
7. Set rate limits appropriately
8. Enable all security headers
9. Test disaster recovery
10. Document runbooks

---

## Useful References

- **Docs:** http://localhost:3001/docs (when running)
- **README:** See README.md for full API reference
- **Setup:** See SETUP_GUIDE.md for detailed setup
- **Build Info:** See BUILD_SUMMARY.txt for overview

---

## Common Issues & Fixes

| Issue                     | Fix                                     |
| ------------------------- | --------------------------------------- |
| 401 Unauthorized          | Check `x-api-key` header                |
| Database connection error | Verify `DATABASE_URL` in .env           |
| Claude API error          | Check `ANTHROPIC_API_KEY` validity      |
| Shopify auth fails        | Verify token scopes and credentials     |
| Port 3001 in use          | Kill process or use different port      |
| Tests fail                | Run `alembic upgrade head` and `pytest` |

---

## Code Style Guide

- **Formatting:** Black (100 line length)
- **Linting:** Ruff with strict rules
- **Type Hints:** Required everywhere
- **Docstrings:** Required for all functions
- **Async:** Use `async/await` throughout
- **Pydantic:** v2 with validation everywhere

---

## Support

For questions or issues:

1. Check logs: `tail -f app.log`
2. Check docs: http://localhost:3001/docs
3. Read README.md and SETUP_GUIDE.md
4. Check troubleshooting section in this file

---

**Last Updated:** May 20, 2026
**Version:** 1.0.0
**Status:** Production Ready ✅
