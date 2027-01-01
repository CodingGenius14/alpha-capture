from typing import Literal
from datetime import datetime, timezone

from pydantic import BaseModel, field_validator, AwareDatetime

from config import UNIVERSE


class ContributorCreate(BaseModel):
    name: str
    kind: Literal["factor", "random", "cheater"]


class IdeaCreate(BaseModel):
    contributor_id: int
    ticker: str
    direction: Literal[1, -1]
    horizon_days: Literal[1, 5, 20]

    @field_validator("ticker")
    @classmethod
    def validate_ticker(cls, value):
        if value not in UNIVERSE:
            raise ValueError("Unknown Ticker")
        
        return value


class IdeaBackfill(IdeaCreate):
    submitted_at: AwareDatetime

    @field_validator("submitted_at")
    @classmethod
    def validate_submitted_at(cls, value):
        now_utc = datetime.now(timezone.utc)

        if value > now_utc:
            raise ValueError("Future times are rejected")

        return value
