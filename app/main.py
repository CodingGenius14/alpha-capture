from datetime import datetime
import os
import secrets

from fastapi import FastAPI, HTTPException, Query, Header
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel

from app.schemas import ContributorCreate, IdeaCreate, IdeaBackfill
from engine.prices import get_engine


app = FastAPI(title="alpha-capture")
engine = get_engine()
ADMIN_KEY = os.environ["ADMIN_KEY"]
MAX_BATCH_LIMIT = 5000

class HealthResponse(BaseModel):
    status: str


@app.get("/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/contributors")
def create_contributor(contributor: ContributorCreate):
    sql = """
    INSERT INTO contributors (name, kind)
    VALUES (:name, :kind)
    RETURNING id
    """
    try:
        with engine.begin() as conn:
            new_id = conn.execute(text(sql), contributor.model_dump()).scalar()
    except IntegrityError:
        raise HTTPException(status_code=409, detail="A contributor with this name already exists")

    return {
        "id": new_id,
        "name": contributor.name,
        "kind": contributor.kind
    }


@app.post("/ideas")
def create_idea(idea: IdeaCreate):
    sql = """
    INSERT INTO ideas (contributor_id, ticker, direction, horizon_days, submitted_at)
    VALUES (:contributor_id, :ticker, :direction, :horizon_days, now())
    RETURNING id, submitted_at
    """

    try:
        with engine.begin() as conn:
            row = conn.execute(text(sql), idea.model_dump()).mappings().one()
    except IntegrityError:
        raise HTTPException(status_code=404, detail="Contributor not found")

    return {
        "id": row["id"],
        "contributor_id": idea.contributor_id,
        "ticker": idea.ticker,
        "direction": idea.direction,
        "horizon_days": idea.horizon_days,
        "submitted_at": row["submitted_at"]
    }


@app.post("/ideas/backfill")
def create_backfill(backfill: list[IdeaBackfill], admin_key: str | None = Header(default=None)):
    if admin_key is None or not secrets.compare_digest(admin_key, ADMIN_KEY):
        raise HTTPException(status_code=401, detail="Invalid admin key")

    if not backfill:
        return {"inserted": 0}

    if len(backfill) > MAX_BATCH_LIMIT:
        raise HTTPException(status_code=422, detail=f"Batch size exceeded max of {MAX_BATCH_LIMIT}")

    sql = """
    INSERT INTO ideas (contributor_id, ticker, direction, horizon_days, submitted_at)
    VALUES (:contributor_id, :ticker, :direction, :horizon_days, :submitted_at)
    """

    try:
        with engine.begin() as conn:
            conn.execute(text(sql), [bf.model_dump() for bf in backfill])
    except IntegrityError:
        raise HTTPException(status_code=422, detail="Contributor doesn't exist, whole batch was rejected")

    return {"Inserted": len(backfill)}


@app.get("/ideas")
def get_ideas(
    contributor_id: int | None = None,
    start: datetime | None = None,
    end: datetime | None = None,
    limit: int = Query(default=100, le=500, ge=1)
):
    conditions = []
    values = {"limit": limit}

    if contributor_id is not None:
        conditions.append("contributor_id = :contributor_id")
        values["contributor_id"] = contributor_id

    if start is not None:
        conditions.append("submitted_at >= :start")
        values["start"] = start

    if end is not None:
        conditions.append("submitted_at < :end")
        values["end"] = end

    sql = """SELECT * FROM ideas"""

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)

    sql += " ORDER BY submitted_at DESC LIMIT :limit"

    with engine.connect() as conn:
        rows = conn.execute(text(sql), values).mappings().all()

    return [dict(row) for row in rows]