# NOVA — 3D Personal AI Assistant

[![NOVA CI](https://github.com/varnikaaa119-bit/NOVA-3D-Assistant/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/varnikaaa119-bit/NOVA-3D-Assistant/actions/workflows/ci.yml)

A visually immersive 3D AI personal assistant built with **Python, FastAPI, Three.js and JavaScript**. NOVA combines an interactive energy orb, a conversational interface, optional LLM integration and local conversation memory.

## 🖥️ Interface Preview

A verified screenshot of the running NOVA interface will be added here. No screenshot is currently tracked in the repository, so this section is intentionally left without a placeholder image.

## ✨ Features

- **Interactive 3D Orb:** A dynamic Three.js experience powered by custom GLSL shaders and visual effects.
- **AI-Powered Conversations:** Connect an OpenAI-compatible chat-completions API using your own configuration.
- **Offline Assistant:** Works without an API key, with built-in responses for greetings, time, date, arithmetic and jokes.
- **Conversation Memory:** Maintains session-based chat history using local JSON storage.
- **Voice Interaction:** Browser-based speech recognition and text-to-speech support.
- **Interactive Chat UI:** Quick prompts, typing indicators, conversation status and new-chat functionality.
- **Configurable AI Model:** Customize the API endpoint and model through environment variables.

## 🛠️ Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI |
| AI Integration | OpenAI-compatible Chat Completions API |
| Frontend | HTML5, CSS3, JavaScript |
| 3D Graphics | Three.js, GLSL Shaders |
| API Server | Uvicorn |
| Data Storage | JSON-based local conversation memory |
| Configuration | Python dotenv |

## 📁 Project Structure

```text
NOVA-3D-Assistant/
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── app.js
│   │   └── orb.js
│   └── index.html
│
├── data/                  # Local memory; excluded from Git
│
├── assistant.py           # AI logic and offline fallback
├── main.py                # FastAPI application
├── memory_store.py        # Conversation memory management
├── tools.py               # Time, date and calculator tools
│
├── .env.example           # Example configuration
├── .gitignore
├── requirements.txt
└── README.md
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/varnikaaa119-bit/NOVA-3D-Assistant.git
cd NOVA-3D-Assistant
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Edit `.env` to configure your AI provider:

```env
LLM_API_KEY=your_api_key_here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

The API key is optional. Without it, NOVA uses its built-in offline assistant.

**Important:** Never commit your actual `.env` file or expose API credentials publicly.

### 5. Start NOVA

```bash
python main.py
```

Open your browser:

```text
http://127.0.0.1:8000
```

## 🧪 Tests

Run the automated unit tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The test suite covers offline assistant responses, arithmetic helpers, and JSON-backed conversation memory. GitHub Actions runs these tests on pushes and pull requests targeting `main`.

## ⚙️ Configuration

| Variable | Description |
|---|---|
| `LLM_API_KEY` | API key for your compatible LLM provider |
| `LLM_BASE_URL` | API base URL |
| `LLM_MODEL` | Model identifier |

The default configuration uses the OpenAI-compatible API endpoint and `gpt-4o-mini`. Other compatible providers can be configured using their supported endpoint, model and credentials.

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serves the NOVA interface |
| POST | `/api/chat` | Sends a message and receives an assistant response |
| POST | `/api/new_chat` | Creates a new conversation session |

## 🔐 Privacy and Security

- API credentials are stored in local environment variables.
- `.env` is excluded from version control.
- Local conversation memory is stored in `data/memory.json`.
- The local `data/` directory is excluded from the public repository.

Avoid storing sensitive personal information in local conversation history.

## 🌱 Future Improvements

- Persistent conversation management and history controls.
- More advanced AI tools and integrations.
- Improved error handling and API observability.
- Additional 3D interaction modes and visual effects.
- Deployment with secure production configuration.

## 👩‍💻 Author

**Varnika Srivastava**

GitHub: [@varnikaaa119-bit](https://github.com/varnikaaa119-bit)

---

*Built as a personal AI assistant project exploring conversational AI, interactive 3D graphics and modern web application development.*