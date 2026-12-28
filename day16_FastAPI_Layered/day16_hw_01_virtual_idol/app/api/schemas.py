from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, StringConstraints, field_validator


class IdolSummary(BaseModel):
    idol_number: int
    name: str
    image_url: str


class IdolProfile(IdolSummary):
    age: int
    personality: str
    speaking_style: str
    world: str
    look: str
    likes: list[str]
    catchphrase: str


class Schedule(BaseModel):
    schedule_number: int
    idol_number: int
    title: str
    kind: str
    starts_at: str


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    login_id: Text
    password: SecretStr

    @field_validator("password")
    @classmethod
    def check_password(cls, value):
        if not value.get_secret_value().strip():
            raise ValueError("비밀번호를 입력하세요.")
        return value


class Signup(Credentials):
    nickname: Text


class Member(BaseModel):
    nickname: str
    role: Literal["fan", "manager"]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class Memory(BaseModel):
    memory_number: int
    idol_number: int
    content: str


class NewSchedule(BaseModel):
    idol_number: int = Field(gt=0, le=2**63-1, strict=True)
    title: Text
    kind: Text
    starts_at: str = Field(pattern=r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}$")

    @field_validator("starts_at")
    @classmethod
    def validate_time(cls, value):
        datetime.strptime(value, "%Y-%m-%dT%H:%M")
        return value
