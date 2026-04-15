# 🤖 MultiBot Sales Agent

A multi-tenant AI-powered sales agent platform that lets users create and manage Telegram bots backed by RAG (Retrieval-Augmented Generation). Upload your product documents, connect a Telegram bot, and let AI answer customer questions automatically.

## ✨ Features

- **🔐 User Authentication** — Sign up / login with JWT-based auth (Argon2 password hashing)
- **🤖 Multi-Bot Management** — Each user can register and manage multiple Telegram bots
- **📄 Document Knowledge Base** — Upload PDF and DOCX files as your bot's knowledge source
- **🧠 RAG-Powered AI** — Bots intelligently answer questions using your uploaded documents via Retrieval-Augmented Generation
- **⚡ Vector Search** — PostgreSQL + pgvector with HNSW indexing for fast semantic similarity search
- **🏠 Local LLM** — Runs entirely on your machine using [Ollama](https://ollama.com/) — no cloud API costs

## 🏗️ Tech Stack

| Component | Technology |
|---|---|
| **Backend** | FastAPI |
| **Database** | PostgreSQL + pgvector |
| **Bot Framework** | Aiogram 3.x |
| **LLM / Embeddings** | Ollama (Mistral, nomic-embed-text) |
| **Document Parsing** | PyPDF, python-docx |
| **Auth** | JWT + Argon2 |
| **Containerization** | Docker Compose |

## 📋 Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- [Ollama](https://ollama.com/) installed and running locally
- A Telegram Bot token (get one from [@BotFather](https://t.me/BotFather))

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/ravshanovdaler/multibot-sales-agent.git
cd multibot-sales-agent
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string (pre-configured for Docker) |
| `SECRET_KEY` | Random secret for JWT signing |
| `OLLAMA_BASE_URL` | Ollama API URL (`http://host.docker.internal:11434` for Docker) |
| `OLLAMA_MODEL` | LLM model for generating answers (e.g., `mistral`, `qwen:1.8b`) |
| `OLLAMA_EMBEDDING_MODEL` | Embedding model (e.g., `nomic-embed-text`) |

### 3. Pull Ollama models

```bash
ollama pull nomic-embed-text
ollama pull mistral  # or any other model you prefer
```

### 4. Start services

```bash
docker-compose up --build
```

### 5. Initialize the database (first run only)

```bash
docker exec -it salesagent_app python init_db.py
```

The API will be available at `http://localhost:8000`. API docs at `http://localhost:8000/docs`.

## 📖 Usage

### 1. Create an account
```bash
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"username": "myuser", "password": "mypass", "company_name": "My Company"}'
```

### 2. Login and get token
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=myuser&password=mypass"
```

### 3. Register your Telegram bot
```bash
curl -X POST http://localhost:8000/bots/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"token": "YOUR_BOT_TOKEN", "name": "My Sales Bot"}'
```

### 4. Upload knowledge documents
```bash
curl -X POST http://localhost:8000/files/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@product_catalog.pdf"
```

### 5. Chat with your bot
Open your Telegram bot and start asking questions about your products!

## 🗂️ Project Structure

```
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── auth.py          # Authentication endpoints
│   │   │   ├── bots.py          # Bot management endpoints
│   │   │   └── files.py         # File upload endpoints
│   │   └── schemas.py           # Pydantic models
│   ├── bots/
│   │   └── manager.py           # Telegram bot lifecycle manager
│   ├── core/
│   │   ├── config.py            # App configuration
│   │   └── security.py          # JWT & password hashing
│   ├── db/
│   │   ├── base.py              # Database engine setup
│   │   └── models.py            # SQLAlchemy models
│   ├── services/
│   │   ├── ai.py                # Ollama LLM & embedding client
│   │   ├── ingestion.py         # Document parsing & chunking
│   │   └── retrieval.py         # Vector similarity search
│   └── main.py                  # FastAPI app entry point
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── init_db.py                   # Database initialization script
├── reset_db.py                  # Database reset script
└── .env.example                 # Environment template
```

## 🔧 Local Development (without Docker)

If you have PostgreSQL with pgvector installed locally:

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your local PostgreSQL URL and settings

# Initialize database
python init_db.py

# Run the app
uvicorn app.main:app --reload
```

## 📝 License

MIT
