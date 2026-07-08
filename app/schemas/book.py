from pydantic import BaseModel, ConfigDict, Field


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    year: int


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    year: int

    model_config = ConfigDict(from_attributes=True)
