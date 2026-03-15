# DM Drafter — Cold Outreach Message Generator

A full-stack chatbot that reads your resume and a job description, then generates personalized cold DMs, LinkedIn messages, or emails using Azure OpenAI.

## Architecture

```
Frontend (React/Vite)  →  Backend (FastAPI)  →  Azure OpenAI (GPT-4o-mini)
Azure Static Web Apps      Azure App Service       LLM API
      (free)                  (F1 free)           (~$0.15/1M tokens)
```

---

## Local Development

### 1. Clone and set up the backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create your .env from the template
cp .env.example .env
# Edit .env with your Azure OpenAI credentials
```

### 2. Replace the resume

Open `backend/app/knowledge/resume.txt` and replace the placeholder with your actual resume content.

### 3. Start the backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Test it: `curl http://localhost:8000/api/health`

### 4. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — the Vite dev server proxies `/api` requests to the backend automatically.

---

## Azure Deployment Guide

### Part 1: Prerequisites

1. **Azure account** — Sign up at https://azure.microsoft.com/free/students/ (students get $100 free credits) or https://azure.microsoft.com/free/ ($200 credits for 30 days).

2. **Install Azure CLI:**
   ```bash
   # macOS
   brew install azure-cli

   # Windows (PowerShell)
   winget install Microsoft.AzureCLI

   # Linux
   curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
   ```

3. **Login:**
   ```bash
   az login
   ```

4. **Ensure you have:** Node.js 18+, Python 3.10+, Git.

---

### Part 2: Set Up Azure OpenAI

1. **Create an Azure OpenAI resource:**
   ```bash
   az cognitiveservices account create \
     --name dm-chatbot-openai \
     --resource-group dm-chatbot-rg \
     --kind OpenAI \
     --sku S0 \
     --location eastus \
     --yes
   ```
   > **Tip:** If `eastus` isn't available, try `eastus2`, `swedencentral`, or `canadaeast`.

   > **Note:** You may need to request access first at https://aka.ms/oai/access. Approval is usually instant for students.

2. **Deploy a model:**
   ```bash
   az cognitiveservices account deployment create \
     --name dm-chatbot-openai \
     --resource-group dm-chatbot-rg \
     --deployment-name gpt-4o-mini \
     --model-name gpt-4o-mini \
     --model-version "2024-07-18" \
     --model-format OpenAI \
     --sku-capacity 1 \
     --sku-name Standard
   ```
   > **Cost:** GPT-4o-mini is ~$0.15 per 1M input tokens, ~$0.60 per 1M output tokens. Each DM uses roughly 2K tokens total, so **1,000 DMs ≈ $0.30–$1.20**. Very affordable on free credits.

3. **Get your credentials:**
   ```bash
   # Endpoint
   az cognitiveservices account show \
     --name dm-chatbot-openai \
     --resource-group dm-chatbot-rg \
     --query properties.endpoint -o tsv

   # API Key
   az cognitiveservices account keys list \
     --name dm-chatbot-openai \
     --resource-group dm-chatbot-rg \
     --query key1 -o tsv
   ```

   Save these — you'll need them in Part 3.

---

### Part 3: Deploy Backend to Azure App Service

1. **Create a resource group** (skip if you already created one above):
   ```bash
   az group create --name dm-chatbot-rg --location eastus
   ```

2. **Create the App Service (free tier):**
   ```bash
   cd backend

   az webapp up \
     --name dm-chatbot-api \
     --resource-group dm-chatbot-rg \
     --runtime "PYTHON:3.10" \
     --sku F1 \
     --location eastus
   ```
   > The `--sku F1` flag ensures you're on the **free tier**. The app URL will be `https://dm-chatbot-api.azurewebsites.net`.

3. **Set the startup command:**
   ```bash
   az webapp config set \
     --name dm-chatbot-api \
     --resource-group dm-chatbot-rg \
     --startup-file "startup.sh"
   ```

4. **Configure environment variables:**
   ```bash
   az webapp config appsettings set \
     --name dm-chatbot-api \
     --resource-group dm-chatbot-rg \
     --settings \
       AZURE_OPENAI_ENDPOINT="https://dm-chatbot-openai.openai.azure.com/" \
       AZURE_OPENAI_API_KEY="your-key-here" \
       AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4o-mini" \
       AZURE_OPENAI_API_VERSION="2024-06-01" \
       ALLOWED_ORIGINS="https://your-frontend-url.azurestaticapps.net"
   ```

5. **Test the health endpoint:**
   ```bash
   curl https://dm-chatbot-api.azurewebsites.net/api/health
   ```
   You should see `{"status": "healthy", "resume_loaded": true, ...}`.

---

### Part 4: Deploy Frontend to Azure Static Web Apps

1. **Build the frontend for production:**
   ```bash
   cd frontend

   # Create .env.production with your backend URL
   echo "VITE_API_URL=https://dm-chatbot-api.azurewebsites.net" > .env.production

   npm install
   npm run build
   ```

2. **Install the Static Web Apps CLI:**
   ```bash
   npm install -g @azure/static-web-apps-cli
   ```

3. **Create the Static Web App resource:**
   ```bash
   az staticwebapp create \
     --name dm-chatbot-frontend \
     --resource-group dm-chatbot-rg \
     --location eastus2
   ```

4. **Get the deployment token:**
   ```bash
   az staticwebapp secrets list \
     --name dm-chatbot-frontend \
     --resource-group dm-chatbot-rg \
     --query properties.apiKey -o tsv
   ```

5. **Deploy:**
   ```bash
   cd frontend
   swa deploy ./dist \
     --deployment-token <your-token-here> \
     --env production
   ```

6. **Get your frontend URL:**
   ```bash
   az staticwebapp show \
     --name dm-chatbot-frontend \
     --resource-group dm-chatbot-rg \
     --query defaultHostname -o tsv
   ```

---

### Part 5: Connect Everything

1. **Update backend CORS** with your actual frontend URL:
   ```bash
   az webapp config appsettings set \
     --name dm-chatbot-api \
     --resource-group dm-chatbot-rg \
     --settings ALLOWED_ORIGINS="https://dm-chatbot-frontend.azurestaticapps.net"
   ```

2. **Test end-to-end:** Open your Static Web App URL, paste a job description, and generate a DM.

3. **Update your resume:** Edit `backend/app/knowledge/resume.txt`, then redeploy:
   ```bash
   cd backend
   az webapp up --name dm-chatbot-api --resource-group dm-chatbot-rg
   ```

---

### Part 6: Cost Management

| Service | Cost |
|---------|------|
| App Service (F1) | **Free** |
| Static Web Apps | **Free** |
| Azure OpenAI (GPT-4o-mini) | ~$0.15–$0.60 / 1M tokens |

**To monitor spending:**
```bash
az consumption usage list --query "[].{Service:instanceName, Cost:pretaxCost}" -o table
```

**Set a budget alert:**
1. Go to Azure Portal → Cost Management + Billing → Budgets
2. Create a budget (e.g., $5/month)
3. Set alerts at 50%, 80%, 100%

**Tips to stay within free credits:**
- Use GPT-4o-mini instead of GPT-4o (10x cheaper)
- The F1 App Service tier has 60 min/day compute — plenty for personal use
- Static Web Apps free tier includes 100 GB bandwidth/month
- Delete resources you're not using: `az group delete --name dm-chatbot-rg`

---

## Project Structure

```
dm-chatbot/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py           # FastAPI app, routes, CORS
│   │   ├── config.py          # Environment variable loader
│   │   ├── llm.py             # Azure OpenAI integration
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

---

## Extending Later

- **Conversation history:** Add Azure Cosmos DB (free tier: 1000 RU/s)
- **Authentication:** Azure AD B2C for login
- **Multiple resumes:** Let users switch between resume profiles
- **Analytics:** Track which JDs produce the best DMs
