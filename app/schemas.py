from typing import Literal

from pydantic import BaseModel


class ContributorCreate(BaseModel):
    name: str
    kind: Literal["factor", "random", "cheater"]


class IdeaCreate(BaseModel):
    contributor_id: int
    ticker: str
    direction: Literal[1, -1]
    horizon_days: Literal[1, 5, 20]