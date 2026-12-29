<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg">
  <img src="docs/banner-light.svg" alt="Meetrix AI: ask a document, or turn a prompt into an image, video or website." width="100%">
</picture>

<p align="center">
![Python 3.12](https://img.shields.io/badge/Python_3.12-1a1a1a?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-1a1a1a?style=flat-square&logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React_19-1a1a1a?style=flat-square&logo=react&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-1a1a1a?style=flat-square&logo=postgresql&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1a1a1a?style=flat-square&logo=langchain&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-1a1a1a?style=flat-square)
![Hugging Face](https://img.shields.io/badge/Hugging_Face-1a1a1a?style=flat-square&logo=huggingface&logoColor=white)
</p>

# Meetrix AI

A full-stack AI platform with a **FastAPI** backend and a **React** frontend. One account gives you four tools: chat with your documents, generate images, generate short videos and build website projects from a description. I built it on my own.

## ✨ What it does

| Tool | What happens | Model |
| --- | --- | --- |
| 📄 **Document chat** | Upload PDF, DOCX or text files and ask questions. Sessions and messages are saved | GPT-OSS 120B on Groq (changeable) |
| 🖼️ **Image generation** | Prompt to PNG | FLUX.1-schnell on Cloudflare Workers AI |
| 🎬 **Video generation** | Prompt to a short animated GIF | Wan 2.2 through Hugging Face (paid credit) |
| 🌐 **Web builder** | Describe an app, get a blueprint, watch the files being written one by one, download a ZIP | GPT-OSS 120B on Groq |

Around the tools: sign-up and sign-in with hashed passwords (PBKDF2), daily usage limits per user, a history of your results and an admin panel.

## 🧭 How it fits together

```mermaid
flowchart LR
    UI["React + Vite"] --> API["FastAPI"]
    API --> DB[("SQLite or PostgreSQL")]
    API --> Groq["Groq<br/>chat and code"]
    API --> CF["Cloudflare<br/>image"]
    API --> HF["Hugging Face<br/>video"]
```

### Document chat in short

Documents are cut into passages of up to 900 characters. For each question, up to five passages that share the most words with it are sent to the model. It is simple and needs no vector database, but a question worded differently from the document can miss the right passage.

## 🚀 Run it on your computer

**You need:** Python 3.12, [uv](https://docs.astral.sh/uv/), Node.js 20.19 or newer and these keys:

| Key | Used for | Cost |
| --- | --- | --- |
| [Groq](https://console.groq.com/keys) | Chat and web builder | Free tier |
| [Cloudflare Workers AI](https://dash.cloudflare.com/?to=/:account/ai/workers-ai) token and account ID | Images | Free daily allowance |
| [Hugging Face](https://huggingface.co/settings/tokens) (optional) | Videos | Paid inference credit |

No database server is needed: a local SQLite file is used by default.

Install uv once:

```bash
pip install uv
```

If the `uv` command is then not found, type `python -m uv` wherever you see `uv` below.

### 1. Backend

```bash
git clone https://github.com/MeetFinava/Meetrix_AI.git
cd Meetrix_AI/backend
cp .env.example .env
uv sync
uv run python setup_keys.py   # paste your keys; each one is tested and saved to .env
uv run uvicorn app.main:app --reload --port 8000
```

The tables are created on the first start. API documentation: <http://localhost:8000/docs>

To use PostgreSQL instead, create a database and set `DATABASE_URL` in `.env`.

### 2. Frontend

In a second terminal:

```bash
cd Meetrix_AI/react_frontend
npm install
npm run dev
```

Open <http://localhost:5173>.

### Start both with one command (Windows)

Once both are set up, run this in the project folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

It opens the two servers in their own windows; close those windows to stop them. If another program already uses port 8000, it picks the next free port and tells the frontend.

If you start the servers by hand and port 8000 is taken, start the backend with `--port 8001` and tell the frontend where it is:

```powershell
$env:VITE_API_URL = "http://localhost:8001"   # macOS/Linux: export VITE_API_URL=http://localhost:8001
npm run dev
```

### Settings in `.env`

| Name | Meaning |
| --- | --- |
| `DATABASE_URL` | SQLite (default) or PostgreSQL address |
| `GROQ_API_KEY` | Key for chat and the web builder |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` | Image generation |
| `HF_API_KEY` | Token for video generation (and image fallback) |
| `SESSION_TTL_HOURS` | How long a sign-in lasts (default 24) |
| `PASSWORD_HASH_ITERATIONS` | Password hashing rounds (default 310000) |
| `OPEN_SOURCE_CHAT_MODEL` | Groq model for document chat |

> Never commit your `.env` file.

### Daily limits and admin

| Chat messages | Document uploads | Images | Videos | Project builds |
| --- | --- | --- | --- | --- |
| 50 | 5 | 10 | 5 | 5 |

Administrators have no limits. To make yourself one, register first, then run this in the `backend` folder with your email in lower case:

```bash
uv run python -c "import sqlite3; db = sqlite3.connect('meetrix_ai.db'); print(db.execute('update users set is_admin = 1 where email = ?', ['you@example.com']).rowcount, 'user updated'); db.commit()"
```

Then reload the page. With PostgreSQL, run `UPDATE users SET is_admin = true WHERE email = 'you@example.com';` instead.

## 🔌 Main API routes

| Area | Routes |
| --- | --- |
| Account | `POST /api/auth/register` · `POST /api/auth/login` · `POST /api/auth/logout` · `GET /api/auth/me` · `GET /api/auth/history` |
| Document chat | `POST /api/chat/session` · `POST /api/chat/upload` · `POST /api/chat/message` · `GET /api/chat/history/{session_id}` |
| Media | `POST /api/image/generate-image` · `POST /api/video/generate-video` |
| Web builder | `POST /api/generate-prompt` · `POST /api/generate-blueprint` · `POST /api/build-project` · `GET /api/download/{project_slug}` |
| Admin | `GET /api/admin/overview` · `GET /api/admin/users` · `PATCH /api/admin/users/{user_id}` |

## 📂 Folders

```text
backend/app/
  routes/      API endpoints
  services/    AI calls, document chat, web builder
  schemas/     request and response models
  models.py    database tables
react_frontend/src/
  pages/       screens, including the four tools
  components/  navigation and sign-in
```

## ⚠️ Current limits

- Document search matches words, not meaning. Semantic search would be the next step.
- Image and video generation depend on Cloudflare and Hugging Face still offering these models.
- The backend accepts requests from any website (CORS is open). Restrict it before putting it online.
- There are no automated tests yet.

## 👤 Author

**Meet Finava** · [Portfolio](https://meetfinava.vercel.app/en) · [LinkedIn](https://www.linkedin.com/in/meet-finava-732417272/) · [GitHub](https://github.com/MeetFinava)

## 📄 License

MIT License.
