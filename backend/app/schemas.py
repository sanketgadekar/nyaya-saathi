from typing import Literal

from pydantic import BaseModel, Field


class RightsRequest(BaseModel):
    situation: str = Field(min_length=5, max_length=1500)
    language: str = "English"


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1500)
    history: list[ChatTurn] = []
    language: str = "auto"


class DocumentRequest(BaseModel):
    situation: str = Field(min_length=10, max_length=4000)
    document_type: str = "auto"
    language: str = "English"
    user_details: dict = {}


class EligibilityRequest(BaseModel):
    sections: list[str] = Field(min_length=1)
    months_in_custody: float = Field(ge=0, le=600)
    is_first_offender: bool = True
    other_pending_cases: bool = False
    date_of_offence: str | None = None
    date_of_fir: str | None = None
    law_override: str | None = None


class LegalAidRequest(BaseModel):
    situation: str = Field(min_length=3, max_length=1500)
    district: str = Field(min_length=2, max_length=80)
    state: str = Field(default="", max_length=80)
    language: str = "English"


class ReminderRequest(BaseModel):
    cnr_number: str
    phone: str
    name: str = Field(min_length=2, max_length=80)
    next_hearing_date: str | None = None
    language: str = "English"
