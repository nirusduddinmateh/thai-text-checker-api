from pydantic import BaseModel, Field, field_validator


class TextRequest(BaseModel):
    text: str = Field(..., description="Thai text to analyze")

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("text must not be empty")
        return value


class CheckItem(BaseModel):
    word: str
    suggestions: list[str]
    message: str


class CheckResponse(BaseModel):
    original_text: str
    items: list[CheckItem]


class ChangeItem(BaseModel):
    from_word: str = Field(..., alias="from")
    to: str

    model_config = {"populate_by_name": True}


class CorrectResponse(BaseModel):
    original_text: str
    corrected_text: str
    changes: list[ChangeItem]