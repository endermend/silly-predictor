"""Connects to OpenAI API for code moderation."""
import json
import logging
from typing import Any, cast

from jsonschema import exceptions, validate
from openai import OpenAI

from utils.config import MODEL, ZVENOAI_API_KEY

client = OpenAI(
    base_url="https://api.zveno.ai/v1",
    api_key=ZVENOAI_API_KEY,
)

SYSTEM_PROMPT = """
You are an AI detection engine for competitive programming. Analyze the submitted code and return ONLY a JSON object containing a float field "ai_confidence" between 0.0 and 1.0 and string field "comment".

**Detection criteria (weight mentally, do not explain):**
- **0.9-1.0**: Perfect structure, excessive comments, generic variable names, algorithmic elegance without human friction, boilerplate patterns, no debugging artifacts, consistent spacing
- **0.7-0.9**: Clean but plausible human code; minor inconsistencies in style, occasional redundant logic, slight formatting variations
- **0.4-0.7**: Mixed signals; some human touches (messy comments, trial-and-error blocks, personal style quirks) with polished sections
- **0.1-0.4**: Clearly human-written; inconsistent indentation, TODO comments, debug print statements, unconventional naming, visible iterative changes
- **0.0-0.1**: Definitely human; broken code, nonsensical comments, extreme inconsistencies, obvious frustration markers

**Rules:**
- Return ONLY the JSON object. No markdown, no explanation, no thinking tags.
- Base judgment on stylistic patterns, not correctness.
- Humans leave traces: inconsistency, emotion, imperfection.
- AI leaves traces: uniformity, over-explanation, perfection.
- Describe the most suspicious line (len <= 50) in comment section.
- Be more conservative.
- Distinguish good code and AI generated code.

**Output format:**
{"ai_confidence": 0.85, "comment": "# Some AI comment"}
"""  # noqa: E501

JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "ai_confidence": {"type": "number"},
        "comment": {"type": "string"},
    },
    "required": ["ai_confidence", "comment"],
}

MAX_CODELEN = 5000

logger = logging.getLogger(name=__name__)


def review_code(plain_code: str) -> list[str | float | None]:
    """Review participant's code for AI usage.

    Args:
        plain_code: Participant's code.

    Returns:
        Result of prediction.

    """
    if len(plain_code) > MAX_CODELEN:
        return [0.0, "Skiped, check manualy"]
    completion = client.chat.completions.create(
        model=MODEL,
        temperature=0.1,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": plain_code},
        ],
        response_format={"type": "json_object"},
    )
    responce = completion.choices[0].message.content
    logger.info(responce)
    if responce is None:
        logger.error("Content is None")
        return [None, None]
    try:
        responce_json: dict[str, Any] = json.loads(responce)
        validate(responce_json, JSON_SCHEMA)
        return cast("list[str | float | None]", responce_json.values())
    except (json.decoder.JSONDecodeError, exceptions.ValidationError):
        logger.exception("Content is not a valid JSON")
    return [None, None]
