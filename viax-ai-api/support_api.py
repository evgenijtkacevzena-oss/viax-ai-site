import asyncio
import os
import threading
import time
from collections import defaultdict, deque

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

OWNER_ID = 8032990245
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
_pool = None
_pool_lock = threading.Lock()
_rate = defaultdict(deque)


class TicketCreate(BaseModel):
    initData: str = Field(min_length=1, max_length=8192)
    subject: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=1, max_length=2000)


class TicketReply(BaseModel):
    initData: str = Field(min_length=1, max_length=8192)
    message: str = Field(min_length=1, max_length=2000)


def _get_pool():
    global _pool
    if not DATABASE_URL:
        raise HTTPException(503, "Поддержка пока не подключена к постоянной базе данных.")
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                candidate = None
                try:
                    candidate = ConnectionPool(
                        conninfo=DATABASE_URL,
                        min_size=1,
                        max_size=5,
                        kwargs={"row_factory": dict_row},
                        open=False,
                    )
                    candidate.open(wait=True, timeout=8)
                    with candidate.connection() as conn:
                        conn.execute("""
                            CREATE TABLE IF NOT EXISTS viax_support_tickets (
                                id BIGSERIAL PRIMARY KEY,
                                user_id BIGINT NOT NULL,
                                subject VARCHAR(120) NOT NULL,
                                status VARCHAR(16) NOT NULL DEFAULT 'open'
                                    CHECK (status IN ('open', 'closed')),
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            )
                        """)
                        conn.execute("""
                            CREATE TABLE IF NOT EXISTS viax_support_messages (
                                id BIGSERIAL PRIMARY KEY,
                                ticket_id BIGINT NOT NULL REFERENCES viax_support_tickets(id) ON DELETE CASCADE,
                                sender_id BIGINT NOT NULL,
                                sender_role VARCHAR(8) NOT NULL CHECK (sender_role IN ('user', 'owner')),
                                message TEXT NOT NULL CHECK (char_length(message) BETWEEN 1 AND 2000),
                                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                            )
                        """)
                        conn.execute("""
                            CREATE INDEX IF NOT EXISTS viax_support_tickets_user_updated
                            ON viax_support_tickets(user_id, updated_at DESC)
                        """)
                        conn.execute("""
                            CREATE INDEX IF NOT EXISTS viax_support_messages_ticket_id
                            ON viax_support_messages(ticket_id, id)
                        """)
                    _pool = candidate
                except Exception:
                    try:
                        candidate.close()
                    except Exception:
                        pass
                    raise HTTPException(503, "База поддержки временно недоступна. Попробуй позже.")
    return _pool


def _identity(init_data, verify_init_data):
    user_id = verify_init_data(init_data)
    return user_id, user_id == OWNER_ID


def _limit(user_id):
    now = time.time()
    bucket = _rate[user_id]
    while bucket and now - bucket[0] > 60:
        bucket.popleft()
    if len(bucket) >= 20:
        raise HTTPException(429, "Слишком много действий. Подожди минуту.")
    bucket.append(now)


def _ticket_access(conn, ticket_id, user_id, is_owner):
    row = conn.execute(
        "SELECT id, user_id, subject, status, created_at, updated_at "
        "FROM viax_support_tickets WHERE id = %s",
        (ticket_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Обращение не найдено.")
    if not is_owner and int(row["user_id"]) != user_id:
        raise HTTPException(404, "Обращение не найдено.")
    return row


def build_support_router(verify_init_data):
    router = APIRouter(prefix="/support", tags=["support"])

    @router.get("/tickets")
    async def list_tickets(init_data: str = Header(default="", alias="X-Telegram-Init-Data")):
        user_id, is_owner = _identity(init_data, verify_init_data)
        _limit(user_id)

        def query():
            pool = _get_pool()
            with pool.connection() as conn:
                if is_owner:
                    rows = conn.execute(
                        "SELECT t.id, t.user_id, t.subject, t.status, t.created_at, t.updated_at, "
                        "(SELECT m.message FROM viax_support_messages m WHERE m.ticket_id=t.id "
                        "ORDER BY m.id DESC LIMIT 1) AS last_message "
                        "FROM viax_support_tickets t ORDER BY t.updated_at DESC LIMIT 100"
                    ).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT t.id, t.user_id, t.subject, t.status, t.created_at, t.updated_at, "
                        "(SELECT m.message FROM viax_support_messages m WHERE m.ticket_id=t.id "
                        "ORDER BY m.id DESC LIMIT 1) AS last_message "
                        "FROM viax_support_tickets t WHERE t.user_id=%s "
                        "ORDER BY t.updated_at DESC LIMIT 50",
                        (user_id,),
                    ).fetchall()
                return {"tickets": rows, "is_owner": is_owner}
        return await asyncio.to_thread(query)

    @router.post("/tickets")
    async def create_ticket(payload: TicketCreate):
        user_id, _ = _identity(payload.initData, verify_init_data)
        _limit(user_id)
        subject = payload.subject.strip()
        message = payload.message.strip()
        if len(subject) < 3 or not message:
            raise HTTPException(400, "Укажи тему и текст обращения.")

        def insert():
            pool = _get_pool()
            with pool.connection() as conn:
                ticket = conn.execute(
                    "INSERT INTO viax_support_tickets(user_id, subject) VALUES (%s, %s) "
                    "RETURNING id, user_id, subject, status, created_at, updated_at",
                    (user_id, subject),
                ).fetchone()
                conn.execute(
                    "INSERT INTO viax_support_messages(ticket_id, sender_id, sender_role, message) "
                    "VALUES (%s, %s, 'user', %s)",
                    (ticket["id"], user_id, message),
                )
                return {"ticket": ticket}
        return await asyncio.to_thread(insert)

    @router.get("/tickets/{ticket_id}/messages")
    async def get_messages(ticket_id: int, init_data: str = Header(default="", alias="X-Telegram-Init-Data")):
        user_id, is_owner = _identity(init_data, verify_init_data)
        _limit(user_id)

        def query():
            pool = _get_pool()
            with pool.connection() as conn:
                _ticket_access(conn, ticket_id, user_id, is_owner)
                rows = conn.execute(
                    "SELECT id, ticket_id, sender_id, sender_role, message, created_at "
                    "FROM viax_support_messages WHERE ticket_id=%s ORDER BY id ASC LIMIT 300",
                    (ticket_id,),
                ).fetchall()
                return {"messages": rows}
        return await asyncio.to_thread(query)

    @router.post("/tickets/{ticket_id}/messages")
    async def reply_ticket(ticket_id: int, payload: TicketReply):
        user_id, is_owner = _identity(payload.initData, verify_init_data)
        _limit(user_id)
        message = payload.message.strip()
        if not message:
            raise HTTPException(400, "Сообщение пустое.")

        def insert():
            pool = _get_pool()
            with pool.connection() as conn:
                ticket = _ticket_access(conn, ticket_id, user_id, is_owner)
                role = "owner" if is_owner else "user"
                conn.execute(
                    "INSERT INTO viax_support_messages(ticket_id, sender_id, sender_role, message) "
                    "VALUES (%s, %s, %s, %s)",
                    (ticket_id, user_id, role, message),
                )
                conn.execute(
                    "UPDATE viax_support_tickets SET status='open', updated_at=NOW() WHERE id=%s",
                    (ticket_id,),
                )
                return {"ok": True, "ticket_id": ticket_id, "status": "open"}
        return await asyncio.to_thread(insert)

    @router.post("/tickets/{ticket_id}/close")
    async def close_ticket(ticket_id: int, init_data: str = Header(default="", alias="X-Telegram-Init-Data")):
        user_id, is_owner = _identity(init_data, verify_init_data)
        _limit(user_id)

        def close():
            pool = _get_pool()
            with pool.connection() as conn:
                _ticket_access(conn, ticket_id, user_id, is_owner)
                conn.execute(
                    "UPDATE viax_support_tickets SET status='closed', updated_at=NOW() WHERE id=%s",
                    (ticket_id,),
                )
                return {"ok": True, "status": "closed"}
        return await asyncio.to_thread(close)

    return router
