"""Claude API service for content generation."""

import json
from typing import AsyncGenerator
from anthropic import AsyncAnthropic
from app.config import settings
import structlog

logger = structlog.get_logger(__name__)

# Async client — must not block FastAPI's event loop during streaming.
client = AsyncAnthropic(api_key=settings.anthropic_api_key)


async def generate_article(
    keywords: list[str],
    brand_voice: str,
    article_type: str = "blog post",
    audience: str = "health professionals",
    word_count: int = 1500,
) -> AsyncGenerator[str, None]:
    """Generate article with streaming."""

    system_prompt = f"""You are an expert health content writer for LIGHT Health.

Brand Voice:
{brand_voice}

Guidelines:
- Write for {audience}
- Create informative, engaging content
- Include biomarker references where relevant
- Optimize for SEO with natural keyword integration
- Use H2 subheadings to structure content
- Target word count: {word_count}"""

    keywords_str = ", ".join(keywords)
    user_prompt = f"""Write a {article_type} article about health topics related to: {keywords_str}

Requirements:
1. Create compelling title
2. Include meta description (max 155 chars)
3. Write HTML body with proper H2 structure
4. Target word count: {word_count}
5. Include keywords naturally (0.5-2% density)

Format your response as JSON with: title, meta_description, body, keywords_used"""

    try:
        async with client.messages.stream(
            model=settings.claude_model,
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        ) as stream:
            async for text in stream.text_stream:
                yield text
    except Exception as e:
        logger.error("claude_generation_failed", error=str(e))
        raise


async def score_article(
    article_text: str,
    brand_voice: str,
    keywords: list[str],
) -> dict:
    """Score article quality."""

    scoring_prompt = f"""Score this article on quality metrics.

Brand Voice Guidelines:
{brand_voice}

Article to score:
{article_text}

Target keywords: {', '.join(keywords)}

Evaluate and return JSON:
{{
    "brand_score": 0-100,
    "seo_score": 0-100,
    "fact_score": 0-100,
    "overall": 0-100,
    "feedback": ["issue1", "issue2"]
}}"""

    message = await client.messages.create(
        model=settings.claude_model,
        max_tokens=1024,
        messages=[{"role": "user", "content": scoring_prompt}],
    )

    try:
        response_text = message.content[0].text
        # Extract JSON from response
        start_idx = response_text.find("{")
        end_idx = response_text.rfind("}") + 1
        if start_idx >= 0 and end_idx > start_idx:
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
    except Exception as e:
        logger.error("claude_scoring_failed", error=str(e))
        return {
            "brand_score": 0,
            "seo_score": 0,
            "fact_score": 0,
            "overall": 0,
            "feedback": ["Scoring failed"],
        }
