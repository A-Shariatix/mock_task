
import os
import json
import asyncpg
from fastapi import FastAPI, Response
from pydantic import BaseModel
import redis.asyncio as redis

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@pg-test:5432/app"
)
REDIS_URL = os.getenv("REDIS_URL", "redis://redis-test:6379/0")

CACHE_TTL = 60
USERS_CACHE_KEY = "users:all"

app = FastAPI()

pg: asyncpg.Pool | None = None
cache: redis.Redis | None = None


class UserIn(BaseModel):
    first_name: str
    last_name: str


@app.on_event("startup")
async def startup():
    global pg, cache

    pg = await asyncpg.create_pool(DATABASE_URL)
    cache = redis.from_url(
        REDIS_URL,
        decode_responses=True
    )

    await pg.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            first_name TEXT,
            last_name TEXT
        )
        """
    )


@app.on_event("shutdown")
async def shutdown():
    if pg:
        await pg.close()

    if cache:
        await cache.aclose()


@app.get("/health")
async def health(response: Response):
    try:
        await pg.fetchval("SELECT 1")
        await cache.ping()
        return {"status": "ok"}
    except Exception:
        response.status_code = 503
        return {"status": "down"}


@app.get("/v1/users")
async def list_users():
    # 1. Check Redis cache
    cached_users = await cache.get(USERS_CACHE_KEY)

    if cached_users is not None:
        return json.loads(cached_users)

    # 2. Cache miss: fetch from PostgreSQL
    rows = await pg.fetch(
        """
        SELECT id, first_name, last_name
        FROM users
        ORDER BY id
        """
    )

    users = [dict(row) for row in rows]

    # 3. Populate Redis cache
    await cache.set(
        USERS_CACHE_KEY,
        json.dumps(users),
        ex=CACHE_TTL
    )

    return users


@app.post("/v1/users", status_code=201)
async def create_user(user: UserIn):
    row = await pg.fetchrow(
        """
        INSERT INTO users (first_name, last_name)
        VALUES ($1, $2)
        RETURNING id, first_name, last_name
        """,
        user.first_name,
        user.last_name,
    )

    # 4. Invalidate cached users list
    await cache.delete(USERS_CACHE_KEY)

    return dict(row)
