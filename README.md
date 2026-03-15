# DM Drafter — Cold Outreach Message Generator

AI-powered cold outreach DM generator — paste a job description, get a personalized LinkedIn DM, email, or Twitter message tailored to your resume. Built with React, FastAPI, and Groq (Llama 3.3).

## How It Works

1. **Your resume** is pre-loaded as a knowledge file (`resume.txt`)
2. **Paste a job description** or upload a file (.txt, .pdf, .docx)
3. **Choose your options** — tone, message type, recipient role, company name
4. **Get a personalized message** that matches your skills to the JD with a clear call-to-action

## Architecture

```
Frontend (React/Vite)  →  Backend (FastAPI)  →  Groq API (Llama 3.3 70B)
   localhost:5173          localhost:8000          Free tier
```

## Features

- **3 message types:** LinkedIn DM, Email (with subject line), Twitter DM (under 280 chars)
- **3 tone options:** Professional, Friendly, Bold
- **File upload:** Drag-and-drop .txt, .pdf, or .docx job descriptions
- **Copy to clipboard** with one click
- **Regenerate** to get a different version
- **Dark theme** with clean, modern UI
- **Mobile responsive**

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- A free Groq API key from https://console.groq.com/keys

### 1. Clone the repo

```bash
git clone https://github.com/MishraAnkit10/DM_Drafter.git
cd DM_Drafter
```

### 2. Set up the backend

```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

Create your `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add your Groq API key:

```
GROQ_API_KEY=your-groq-api-key-here
GROQ_MODEL=llama-3.3-70b-versatile
ALLOWED_ORIGINS=http://localhost:5173
```

### 3. Add your resume

Replace `backend/app/knowledge/resume.txt` with your own resume in plain text format.

### 4. Start the backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Test it: open http://localhost:8000/api/health — you should see `{"status": "healthy", "resume_loaded": true}`.

### 5. Start the frontend

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

### 6. Use it

Open http://localhost:5173, paste a job description, and generate your DM!

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check — confirms resume is loaded |
| `POST` | `/api/generate-dm` | Generate a DM from JSON body |
| `POST` | `/api/upload-jd` | Upload and parse a JD file |

### Generate DM — Request Body

```json
{
  "jd_text": "We are looking for a Senior Data Analyst...",
  "tone": "Professional",
  "message_type": "LinkedIn DM",
  "recipient_role": "Hiring Manager",
  "company_name": "Google"
}
```

## Project Structure

```
DM_Drafter/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py           # FastAPI app, routes, CORS
│   │   ├── config.py          # Environment variable loader
│   │   ├── llm.py             # Groq API integration (Llama 3.3)
│   │   ├── parser.py          # File upload parser (.txt/.pdf/.docx)
│   │   ├── prompts.py         # System + user prompt templates
│   │   └── knowledge/
│   │       └── resume.txt     # Your resume (replace this!)
│   ├── requirements.txt
│   ├── startup.sh
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── main.jsx
│   │   └── components/
│   │       ├── ChatWindow.jsx
│   │       ├── InputForm.jsx
│   │       ├── MessageCard.jsx
│   │       └── FileUpload.jsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── .gitignore
└── README.md
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite |
| Backend | Python, FastAPI |
| LLM | Groq API (Llama 3.3 70B Versatile) |
| File Parsing | PyPDF2, python-docx |
| Styling | Custom CSS, dark theme |

## Swapping the LLM

The backend uses the OpenAI-compatible SDK pointed at Groq. To switch to another provider, edit `backend/app/llm.py` and `backend/app/config.py`:

- **OpenAI:** Change `base_url` to `https://api.openai.com/v1` and use your OpenAI key
- **Azure OpenAI:** Use the `AzureOpenAI` client from the `openai` SDK
- **Any OpenAI-compatible API:** Just change the `base_url` and API key

## Deployment

The app can be deployed to any cloud provider. For Azure (with student credits):

- **Backend:** Azure App Service (F1 free tier) — `az webapp up`
- **Frontend:** Azure Static Web Apps (free) — build with `npm run build`, deploy the `dist` folder

## Future Enhancements

- Conversation history with database storage
- Multiple resume profiles for different job types
- Authentication for multi-user support
- Analytics to track which JDs produce the best responses

## License

MIT
