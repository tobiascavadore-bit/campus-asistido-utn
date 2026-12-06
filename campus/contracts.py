from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class NewTicket(Contract):
    query: str = Field(min_length=15, max_length=1200)


class Revision(Contract):
    revision: int = Field(ge=1, strict=True)


class ReviewedText(Revision):
    reply: str = Field(min_length=20, max_length=1800)
    confirmed: Literal[True]


class ModelDraft(Contract):
    category: Literal["Acceso", "Calendario", "Certificados", "Otro"]
    reply: str = Field(min_length=20, max_length=1800)
    refs: list[str] = Field(min_length=1, max_length=3)
