from datetime import date
from pydantic import BaseModel

class WordRequest(BaseModel):
    word: str
    book_title: str | None = None
    context_sentence: str | None = None

class WordAnalysis(BaseModel):
    definition: str
    synonyms: list[str]
    antonyms: list[str]
    examples: list[str]

class WordResponse(BaseModel):
    vocab_id: int
    word: str
    definition: str
    synonyms: list[str]
    antonyms: list[str]
    examples: list[str]
    book_title: str | None
    leitner_box: int
    next_review_at: date
    from_cache: bool

class ReviewUpdate(BaseModel):
    remembered: bool