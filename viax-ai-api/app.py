import os
import time
import hmac
import json
import hashlib
from urllib.parse import parse_qsl
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from groq import AsyncGroq

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
GROQ_KEY = os.getenv("GROQ_API_KEY", "").strip()
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip()
APP_ORIGIN = os.getenv("APP_ORIGIN", "https://viax-arcade.onrender.com").strip()

app = FastAPI(title="VIAX AI Mini App API", docs_url=None, redoc_url=None)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[APP_ORIGIN],
    allow_credentials=False,
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

client = AsyncGroq(api_key=GROQ_KEY) if GROQ_KEY else None
histories = defaultdict(list)
requests_by_user = defaultdict(deque)

class ChatRequest(BaseModel):
    initData: str = Field(min_length=1, max_length=8192)
    message: str = Field(min_length=1, max_length=4000)

def verify_init_data(init_data: str) -> int:
    if not BOT_TOKEN:
        raise HTTPException(503, "На сервере не настроен TELEGRAM_BOT_TOKEN.")
    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = pairs.pop("hash", "")
        if not received_hash:
            raise ValueError("missing hash")
        auth_date = int(pairs.get("auth_date", "0"))
        if auth_date < int(time.time()) - 86400 or auth_date > int(time.time()) + 60:
            raise ValueError("expired initData")
        check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calculated = hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calculated, received_hash):
            raise ValueError("invalid signature")
        user = json.loads(pairs["user"])
        return int(user["id"])
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(401, "Не удалось подтвердить Telegram-пользователя. Открой Mini App из бота.")

@app.get("/")
async def health():
    return {"ok": True, "service": "VIAX AI Mini App API"}

@app.post("/chat")
async def chat(payload: ChatRequest, request: Request):
    user_id = verify_init_data(payload.initData)
    if not GROQ_KEY or client is None:
        raise HTTPException(503, "На сервере не настроен GROQ_API_KEY.")
    now = time.time()
    bucket = requests_by_user[user_id]
    while bucket and now - bucket[0] > 60:
        bucket.popleft()
    if len(bucket) >= 8:
        raise HTTPException(429, "Слишком много сообщений. Подожди минуту.")
    bucket.append(now)

    history = histories[user_id]
    history.append({"role": "user", "content": payload.message.strip()})
    history[:] = history[-12:]
    try:
        completion = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": (
                    "Ты VIAX AI — дружелюбный и полезный ИИ-помощник. "
                    "Отвечай на языке пользователя, по умолчанию на русском. "
                    "Помогай с вопросами, текстами, программированием и идеями. "
                    "Если не уверен в факте, честно скажи об этом."
                )}
            ] + history,
            max_completion_tokens=1200,
        )
        answer = completion.choices[0].message.content
        if not answer or not answer.strip():
            raise RuntimeError("empty AI response")
        history.append({"role": "assistant", "content": answer.strip()})
        history[:] = history[-12:]
        return {"answer": answer.strip()}
    except HTTPException:
        raise
    except Exception:
        history.pop()
        raise HTTPException(502, "VIAX AI временно не смог ответить. Попробуй ещё раз.")
