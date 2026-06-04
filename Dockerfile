FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
RUN pip install --no-cache-dir \
    "fastapi>=0.115.0" "uvicorn[standard]>=0.30.0" "httpx>=0.27.0" "pydantic>=2.8.0"

COPY app ./app
COPY frontend ./frontend

ENV LLM_PROVIDER=groq
EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
