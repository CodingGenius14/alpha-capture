from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel

from app.schemas import ContributorCreate, IdeaCreate
from engine.prices import get_engine
from config import UNIVERSE

app = FastAPI(title="alpha-capture")
engine = get_engine()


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
    if idea.ticker not in UNIVERSE:
        raise HTTPException(status_code=422, detail="Unknown Ticker")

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
