"""
Configuration module — reads Groq API credentials from environment variables.
"""

import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

if not GROQ_API_KEY:
    import warnings
    warnings.warn(
        "Missing GROQ_API_KEY environment variable. "
        "The app will start but LLM calls will fail. "
        "Get your free key at https://console.groq.com/keys"
    )
