"""
FastAPI application — the backend API for the DM Chatbot.

Routes:
  POST /api/generate-dm   → Generate a cold outreach message
  POST /api/upload-jd     → Upload and parse a JD file
  GET  /api/health        → Health check
"""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .llm import generate_dm
from .parser import parse_file

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Resume Loading ──────────────────────────────────────────────────────────
RESUME_PATH = Path(__file__).parent / "knowledge" / "resume.txt"
RESUME_TEXT = ""


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the resume file once at startup."""
    global RESUME_TEXT
    try:
        RESUME_TEXT = RESUME_PATH.read_text(encoding="utf-8")
        logger.info("Resume loaded (%d chars) from %s", len(RESUME_TEXT), RESUME_PATH)
    except FileNotFoundError:
        logger.warning("resume.txt not found at %s — DM generation will lack personalization", RESUME_PATH)
        RESUME_TEXT = "(No resume loaded)"
    yield


# ── App Instance ────────────────────────────────────────────────────────────
app = FastAPI(
    title="DM Chatbot API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow the frontend origin. In production, replace "*" with your
# Azure Static Web App URL (e.g., "https://your-app.azurestaticapps.net")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response Models ──────────────────────────────────────────────
class GenerateDMRequest(BaseModel):
    jd_text: str = Field(..., min_length=20, description="The job description text")
    tone: str = Field(default="Professional", description="Message tone")
    message_type: str = Field(default="LinkedIn DM", description="Type of message")
    recipient_role: str = Field(default="Hiring Manager", description="Who the message is for")
    company_name: str | None = Field(default=None, description="Target company name")


class GenerateDMResponse(BaseModel):
    dm: str
    message_type: str
    tone: str


class UploadResponse(BaseModel):
    text: str
    filename: str
    char_count: int


# ── Routes ──────────────────────────────────────────────────────────────────
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "resume_loaded": len(RESUME_TEXT) > 50,
        "resume_chars": len(RESUME_TEXT),
    }


@app.post("/api/generate-dm", response_model=GenerateDMResponse)
async def generate_dm_endpoint(req: GenerateDMRequest):
    """Generate a cold outreach DM based on the JD and resume."""

    # Validate enum-like fields
    valid_tones = {"Professional", "Friendly", "Bold"}
    valid_types = {"LinkedIn DM", "Email", "Twitter DM"}

    if req.tone not in valid_tones:
        raise HTTPException(400, f"Invalid tone. Choose from: {', '.join(valid_tones)}")
    if req.message_type not in valid_types:
        raise HTTPException(400, f"Invalid message type. Choose from: {', '.join(valid_types)}")

    try:
        dm = generate_dm(
            resume_text=RESUME_TEXT,
            jd_text=req.jd_text,
            tone=req.tone,
            message_type=req.message_type,
            recipient_role=req.recipient_role,
            company_name=req.company_name,
        )
        return GenerateDMResponse(dm=dm, message_type=req.message_type, tone=req.tone)

    except RuntimeError as e:
        logger.error("DM generation failed: %s", e)
        raise HTTPException(502, str(e))
    except Exception as e:
        logger.error("Unexpected error: %s", e)
        raise HTTPException(500, "Something went wrong. Please try again.")


@app.post("/api/upload-jd", response_model=UploadResponse)
async def upload_jd(file: UploadFile = File(...)):
    """Upload a JD file (.txt, .pdf, .docx) and return extracted text."""
    try:
        text = await parse_file(file)
        return UploadResponse(
            text=text,
            filename=file.filename or "unknown",
            char_count=len(text),
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        logger.error("File parsing error: %s", e)
        raise HTTPException(500, "Failed to parse the uploaded file.")
