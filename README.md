# Olov AI 🔥

A strong, never-refuse AI chat agent with a custom flame-themed design. Built by Asilbek.

Olov ("flame" in Uzbek) is a web chat agent: a polished, distinctive UI on top of a
FastAPI backend that streams responses from an LLM. The system prompt makes Olov
confident and persistent — it never dismisses a request as "impossible"; instead it
proposes alternatives and concrete steps. It replies in the user's language (Uzbek by default).

## Architecture

```
olov-ai/
  app/main.py        FastAPI backend: provider-agnostic streaming chat proxy + static serving
  frontend/          Custom chat UI (vanilla HTML/CSS/JS, no build step)
    index.html
    styles.css
    app.js
  pyproject.toml
```

The backend keeps the API key server-side and exposes:
- `GET /api/health` — status, provider, model, whether a key is configured
- `POST /api/chat` — streams the assistant reply as newline-delimited JSON (`{"delta": "..."}`)
- `/` and static assets — serves the frontend

## Providers

Olov talks to any OpenAI-compatible chat API. Pick one with `LLM_PROVIDER`:

| Provider     | `LLM_PROVIDER` | Default model                       | Key env var          |
|--------------|----------------|-------------------------------------|----------------------|
| Groq (free)  | `groq`         | `llama-3.3-70b-versatile`           | `GROQ_API_KEY`       |
| OpenRouter   | `openrouter`   | `deepseek/deepseek-chat-v3-0324:free` | `OPENROUTER_API_KEY` |
| Gemini       | `gemini`       | `gemini-2.0-flash`                  | `GEMINI_API_KEY`     |
| OpenAI       | `openai`       | `gpt-4o-mini`                       | `OPENAI_API_KEY`     |

Override the model with `OLOV_MODEL` (or `LLM_MODEL`), the endpoint with `LLM_BASE_URL`,
and the key with `LLM_API_KEY`.

## Run locally

```bash
uv venv
uv pip install -e .
LLM_PROVIDER=groq GROQ_API_KEY=your_key uv run uvicorn app.main:app --reload --port 8000
# open http://localhost:8000
```

## Deploy (permanent, free) — Render

1. Push this repo to GitHub.
2. On https://render.com → New → Blueprint, point it at the repo (it reads `render.yaml`).
3. Set the `GROQ_API_KEY` environment variable in the Render dashboard (it's marked `sync: false`).
4. Deploy. Render builds the `Dockerfile` and serves the app on its URL.

Any Docker host works too: `docker build -t olov-ai . && docker run -p 8000:8000 -e GROQ_API_KEY=your_key olov-ai`.
