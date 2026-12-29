import os
import psycopg
from fastapi import FastAPI
from pydantic import BaseModel, Field
from api.check import check

app = FastAPI()
DB_URL = os.environ.get("DATABASE_URL")

@app.get("/health")
def health():
    try:
        with psycopg.connect(DB_URL, connect_timeout=2) as conn:
            conn.execute("select 1")
        db = "ok"
    except Exception:
        db = "down"
    return {"status": "ok", "db": db}

class Message(BaseModel):                  # the order slip
    text: str = Field(min_length=1, max_length=2000)


@app.post("/v1/check")
def check_message(body: Message):
    return check(body.text)