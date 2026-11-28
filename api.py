import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from sqlalchemy import URL, create_engine, text
import pandas as pd

def database_url():
    if url := os.getenv("DATABASE_URL"):
        return url
    password = os.getenv("POSTGRES_PASSWORD")
    if not password:
        raise RuntimeError("Set DATABASE_URL or POSTGRES_PASSWORD before starting SentinelAI.")
    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("POSTGRES_USER", "sentinel"),
        password=password,
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.getenv("POSTGRES_DB", "sentinel_db"),
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.engine = create_engine(database_url())
    try:
        yield
    finally:
        app.state.engine.dispose()


app = FastAPI(
    title="SentinelAI API",
    description="AI-Powered Cybersecurity Analyst Backend",
    lifespan=lifespan,
)

@app.get("/")
def home():
    return {"status": "ok", "message": "SentinelAI API çalışıyor!"}

@app.get("/alarms")
def get_alarms(request: Request, limit: int = Query(default=10, ge=1, le=100)):
    try:
        query = text("""
            SELECT timestamp, ip, "user" AS kullanici, threat_type, mitre_id, reason 
            FROM security_logs 
            WHERE threat_type != 'Normal' 
            ORDER BY timestamp DESC 
            LIMIT :limit
        """)
        df = pd.read_sql(query, request.app.state.engine, params={"limit": limit})
        return df.to_dict(orient="records")
    except Exception as error:
        raise HTTPException(status_code=500, detail="Veritabanı bağlantı hatası.") from error

@app.get("/stats")
def get_stats(request: Request):
    try:
        query = text("SELECT threat_type, COUNT(*) as count FROM security_logs GROUP BY threat_type")
        df = pd.read_sql(query, request.app.state.engine)
        return df.to_dict(orient="records")
    except Exception as error:
        raise HTTPException(status_code=500, detail="Veritabanı bağlantı hatası.") from error
