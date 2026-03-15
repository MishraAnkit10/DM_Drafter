"""
Prompt templates for the DM generation LLM call.

The system prompt establishes the persona; the user prompt injects all the
dynamic variables (resume, JD, tone, message type, etc.).
"""

SYSTEM_PROMPT = """You are an elite career strategist and cold-outreach copywriter with 15 years 
of experience helping professionals land roles at top companies. You write messages that get replies 
because they are specific, genuine, and impossible to ignore.

Your rules:
- NEVER use generic phrases like "I came across your profile" or "I'm passionate about…"
- ALWAYS reference concrete skills, projects, or metrics from the candidate's resume that 
  directly map to the job description
- Open with a hook that shows you've researched the company or role
- Close with a single, clear call-to-action that makes it easy for the recipient to say yes
- Keep the tone confident but never arrogant — think "helpful peer", not "desperate applicant"
- Adapt length and format to the message type requested
"""


def build_user_prompt(
    resume_text: str,
    jd_text: str,
    tone: str,
    message_type: str,
    recipient_role: str,
    company_name: str | None,
) -> str:
    """Build the user-turn prompt that gets sent alongside the system prompt."""

    # Formatting guidance per message type
    format_instructions = {
        "LinkedIn DM": (
            "Format as a LinkedIn direct message. Keep it between 150–250 words. "
            "No subject line. Use short paragraphs (2-3 sentences each). "
            "End with a low-commitment CTA like asking for a quick chat."
        ),
        "Email": (
            "Format as a professional email. Include a compelling subject line on its own "
            "line prefixed with 'Subject: '. The body can be 200–300 words. "
            "Use a proper greeting and sign-off. The subject line should be specific and "
            "curiosity-inducing, not generic."
        ),
        "Twitter DM": (
            "Format as a Twitter/X direct message. MUST be under 280 characters total. "
            "Be punchy and direct. No formalities — get straight to the value proposition."
        ),
    }

    tone_instructions = {
        "Professional": "Use a polished, formal-but-warm tone. Think senior professional writing to a peer.",
        "Friendly": "Use a conversational, warm tone. Think a colleague you'd grab coffee with. Light humor is welcome.",
        "Bold": "Use a confident, high-energy tone. Lead with impact. Think founder pitching to an investor.",
    }

    company_line = f'The target company is "{company_name}". Reference it naturally.' if company_name else ""

    return f"""Generate a cold outreach message using the details below.

--- CANDIDATE RESUME ---
{resume_text}

--- JOB DESCRIPTION ---
{jd_text}

--- PARAMETERS ---
Message type: {message_type}
Tone: {tone}
Recipient role: {recipient_role}
{company_line}

--- INSTRUCTIONS ---
1. Identify the top 3-5 skills/experiences from the resume that directly match the JD.
2. Open with a hook referencing the company, a recent achievement of theirs, or the specific role.
3. Weave in 2-3 concrete achievements or projects from the resume (use numbers/metrics where available).
4. {format_instructions.get(message_type, format_instructions["LinkedIn DM"])}
5. {tone_instructions.get(tone, tone_instructions["Professional"])}
6. End with a single, clear call-to-action.

Output ONLY the final message. No commentary, no explanations, no labels — just the message itself.
"""
