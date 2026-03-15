"""
LLM integration — calls Groq to generate the cold outreach DM.
Groq uses an OpenAI-compatible API, so we use the openai SDK pointed at Groq's endpoint.
"""

import logging
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from .config import GROQ_API_KEY, GROQ_MODEL
from .prompts import SYSTEM_PROMPT, build_user_prompt

logger = logging.getLogger(__name__)

# Groq is OpenAI-compatible — just point the base URL at Groq
client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)


@retry(
    retry=retry_if_exception_type((TimeoutError, ConnectionError)),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
def generate_dm(
    resume_text: str,
    jd_text: str,
    tone: str = "Professional",
    message_type: str = "LinkedIn DM",
    recipient_role: str = "Hiring Manager",
    company_name: str | None = None,
) -> str:
    """
    Generate a cold outreach DM by calling Groq.
    Returns the generated message string.
    """
    user_prompt = build_user_prompt(
        resume_text=resume_text,
        jd_text=jd_text,
        tone=tone,
        message_type=message_type,
        recipient_role=recipient_role,
        company_name=company_name,
    )

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
            max_tokens=500,
        )
        message = response.choices[0].message.content.strip()
        logger.info("DM generated successfully (%d chars)", len(message))
        return message

    except Exception as e:
        logger.error("Groq API error: %s", e)
        raise RuntimeError(f"Failed to generate DM: {e}") from e
