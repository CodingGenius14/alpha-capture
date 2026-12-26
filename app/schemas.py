from typing import Literal

from pydantic import BaseModel


class ContributorCreate(BaseModel):
    name: str
    kind: Literal["factor", "random", "cheater"]

