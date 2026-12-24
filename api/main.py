import os
import psycopg
from fastapi import FastAPI

app = FastAPI()
DB_URL = os.environ["DATABASE_URL"]

@app.get("/health")
def health():
    try:
        with psycopg.connect(DB_URL, connect_timeout=2) as conn:
            conn.execute("select 1")
        db = "ok"
    except Exception:
        db = "down"
    return {"status": "ok", "db": db}