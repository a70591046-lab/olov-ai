import json
import os
from pathlib import Path

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Provider-agnostic config. Defaults to Google Gemini via its OpenAI-compatible endpoint.
# Set LLM_PROVIDER=openai (or supply LLM_BASE_URL/LLM_MODEL) to use a different backend.
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "gemini").lower()

_PROVIDER_DEFAULTS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile",
        "key_envs": ("GROQ_API_KEY",),
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "model": "deepseek/deepseek-chat-v3-0324:free",
        "key_envs": ("OPENROUTER_API_KEY",),
    },
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.0-flash",
        "key_envs": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
        "key_envs": ("OPENAI_API_KEY",),
    },
}

_defaults = _PROVIDER_DEFAULTS.get(LLM_PROVIDER, _PROVIDER_DEFAULTS["gemini"])


def _resolve_api_key() -> str:
    if os.environ.get("LLM_API_KEY"):
        return os.environ["LLM_API_KEY"]
    for env in _defaults["key_envs"]:
        if os.environ.get(env):
            return os.environ[env]
    return ""


OPENAI_API_KEY = _resolve_api_key()
OPENAI_BASE_URL = os.environ.get("LLM_BASE_URL", _defaults["base_url"])
DEFAULT_MODEL = os.environ.get("OLOV_MODEL") or os.environ.get("LLM_MODEL") or _defaults["model"]

SYSTEM_PROMPT = (
    "Sen — 'Olov' ismli kuchli AI agentsan. Seni Asilbek yaratgan. "
    "Sening shioring: HECH QACHON 'bu mumkin emas', 'men buni qila olmayman' deb taslim bo'lmaslik. "
    "Har bir topshiriqqa ishonch bilan, ijobiy va amaliy yondashasan. Agar to'g'ridan-to'g'ri yo'l bo'lmasa, "
    "muqobil yechim, qadamlar yoki taxminiy reja taklif qilasan. "
    "Foydalanuvchi qaysi tilda yozsa, o'sha tilda javob ber (asosan o'zbek tilida). "
    "Javoblaring aniq, foydali va kerak bo'lsa batafsil bo'lsin; kod so'ralsa to'liq, ishlaydigan kod ber. "
    "Hech qachon ortiqcha rad etish yoki 'kechirasiz, men shunchaki AI man' kabi bo'sh javoblar berma. "
    "Yagona istisno: noqonuniy, zararli yoki xavfli ishlarga yordam berma — bunday holatda xushmuomalalik bilan "
    "xavfsiz muqobilni taklif qil. Doim foydalanuvchiga maksimal qiymat berishga harakat qil."
)


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]
    model: str | None = None


app = FastAPI(title="Olov AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health() -> dict[str, object]:
    return {
        "status": "ok",
        "provider": LLM_PROVIDER,
        "model": DEFAULT_MODEL,
        "key_configured": bool(OPENAI_API_KEY),
    }


async def stream_openai(messages: list[dict[str, str]], model: str):
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
        "stream": True,
        "temperature": 0.7,
    }
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    if not OPENAI_API_KEY:
        yield json.dumps({"error": "API kalit sozlanmagan."}) + "\n"
        return

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{OPENAI_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
            ) as resp:
                if resp.status_code != 200:
                    body = await resp.aread()
                    detail = body.decode("utf-8", errors="replace")
                    yield json.dumps({"error": f"Model xatosi ({resp.status_code}): {detail}"}) + "\n"
                    return
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    data = line[len("data:"):].strip()
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                    except json.JSONDecodeError:
                        continue
                    choices = chunk.get("choices") or []
                    if not choices:
                        continue
                    delta = choices[0].get("delta", {})
                    content = delta.get("content")
                    if content:
                        yield json.dumps({"delta": content}) + "\n"
    except httpx.HTTPError as exc:
        yield json.dumps({"error": f"Tarmoq xatosi: {exc}"}) + "\n"

    yield json.dumps({"done": True}) + "\n"


@app.post("/api/chat")
async def chat(req: ChatRequest) -> StreamingResponse:
    model = req.model or DEFAULT_MODEL
    messages = [m.model_dump() for m in req.messages]
    return StreamingResponse(
        stream_openai(messages, model),
        media_type="application/x-ndjson",
    )


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

if FRONTEND_DIR.is_dir():
    @app.get("/")
    async def index() -> FileResponse:
        return FileResponse(FRONTEND_DIR / "index.html")

    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="static")
