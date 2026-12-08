# NOVA — 3D Personal AI Assistant

[![NOVA CI](https://github.com/varnikaaa119-bit/NOVA-3D-Assistant/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/varnikaaa119-bit/NOVA-3D-Assistant/actions/workflows/ci.yml)

A visually immersive 3D personal assistant built with **Python, FastAPI, Three.js and JavaScript**. NOVA combines an interactive energy orb, a conversational interface, an optional OpenAI-compatible LLM connection and local conversation memory.

## Features

- **Interactive 3D orb:** Three.js scene with custom GLSL shaders, particles, bloom and pointer interaction.
- **Configurable AI connection:** Uses the existing OpenAI-compatible Chat Completions integration and environment-based model configuration.
- **Offline fallback:** Built-in responses for greetings, time, date, arithmetic and jokes when no API key is configured or the provider is unavailable.
- **Conversation memory:** Local JSON-backed session history, bounded per session and stored atomically.
- **Voice interaction:** Browser speech recognition and speech synthesis where supported.
- **Responsive chat interface:** Quick prompts, typing state, voice controls and new-chat support.

## Technology

| Area | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn |
| AI API | OpenAI-compatible Chat Completions |
| Frontend | HTML, CSS, JavaScript |
| 3D graphics | Three.js, GLSL shaders |
| Local storage | JSON file |

## Project layout

```text
NOVA-3D-Assistant/
├── .github/workflows/ci.yml
├── static/
│   ├── css/style.css
│   ├── js/app.js
│   ├── js/orb.js
│   └── index.html
├── tests/
│   ├── test_assistant.py
│   ├── test_main.py
│   ├── test_memory_store.py
│   └── test_tools.py
├── .editorconfig
├── .env.example
├── .gitignore
├── assistant.py
├── main.py
├── memory_store.py
├── requirements.txt
├── tools.py
└── README.md
```

The `data/` directory is created at runtime and is intentionally excluded from Git. It contains local conversation history.

## Run locally

### 1. Clone and enter the project

```bash
git clone https://github.com/varnikaaa119-bit/NOVA-3D-Assistant.git
cd NOVA-3D-Assistant
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the optional LLM integration

```powershell
Copy-Item .env.example .env
```

Set the provider credentials and endpoint in `.env`:

```env
LLM_API_KEY=
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

The model name, system prompt, temperature and provider integration are intentionally kept as configured in the existing project. The API key is optional; without it, NOVA uses the offline fallback.

**Never commit your real `.env` file or publish API credentials.**

### 5. Start the server

```bash
python main.py
```

Open http://127.0.0.1:8000.

Optional server settings:

| Variable | Default | Purpose |
|---|---|---|
| `NOVA_HOST` | `127.0.0.1` | Bind address |
| `PORT` | `8000` | HTTP port |
| `NOVA_RELOAD` | `false` | Enable Uvicorn reload when set to `true` |

For local development, keep the default loopback host. Before exposing NOVA publicly, configure HTTPS, authentication, rate limiting, trusted origins and a production database.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Serves the web interface |
| GET | `/api/health` | Lightweight health check |
| POST | `/api/chat` | Sends a message and returns a reply and session ID |
| POST | `/api/new_chat` | Creates a fresh session |

Chat requests accept a non-empty message up to 4,000 characters. Session IDs are validated; newly created IDs use 128 bits of randomness. Existing 12-character hexadecimal IDs remain accepted for local history compatibility.

## Tests and quality checks

Run the Python tests:

```bash
python -m unittest discover -s tests -v
```

Run the optional Python linter locally:

```bash
python -m pip install ruff
ruff check .
```

GitHub Actions validates Python compilation, unit tests and FastAPI import, then checks the syntax of both frontend JavaScript modules with Node.js. These checks run on pushes to `main`, `audit/**` and `quality/**`, and on pull requests targeting `main`. Ruff is currently a manual local check, not a CI job.

## Storage and deployment notes

The JSON memory store uses atomic file replacement and a process-local lock to reduce corruption and lost updates in a single-process deployment. It is **not** a multi-worker or multi-instance database. Use a transactional database before scaling horizontally.

The health endpoint confirms that the API process responds; it does not validate third-party LLM availability.

## Security notes

- Keep credentials in environment variables and out of version control.
- The calculator parses a restricted arithmetic syntax; it does not execute arbitrary Python.
- Request bodies and session identifiers are validated.
- LLM errors are handled with a safe offline fallback and are not logged with credentials or prompt contents.
- Local conversation history may contain personal information. Protect the machine and its data directory.

## Author

**Varnika Srivastava** · [GitHub](https://github.com/varnikaaa119-bit)
