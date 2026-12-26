from fastapi import FastAPI
from sqlalchemy import text
from pydantic import BaseModel

from app.schemas import ContributorCreate
from engine.prices import get_engine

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

    with engine.begin() as conn:
        new_id = conn.execute(text(sql), contributor.model_dump()).scalar()

    return {
        "id": new_id,
        "name": contributor.name,
        "kind": contributor.kind
    }
