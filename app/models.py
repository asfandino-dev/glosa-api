from datetime import date, datetime
from sqlalchemy import String, Text, JSON, Date, DateTime, ForeignKey, Enum, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

class DictionaryWord(Base):
    __tablename__ = "dictionary_words"

    id: Mapped[int] = mapped_column(primary_key=True)
    word: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    definition: Mapped[str] = mapped_column(Text)
    synonyms: Mapped[list] = mapped_column(JSON)
    antonyms: Mapped[list] = mapped_column(JSON)
    examples: Mapped[list] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

class UserVocabulary(Base):
    __tablename__ = "user_vocabulary"

    id: Mapped[int] = mapped_column(primary_key=True)
    word_id: Mapped[int] = mapped_column(ForeignKey("dictionary_words.id", ondelete="CASCADE"))
    book_title: Mapped[str | None] = mapped_column(String(255), default=None)
    context_sentence: Mapped[str | None] = mapped_column(Text, default=None)
    leitner_box: Mapped[int] = mapped_column(default=1)
    next_review_at: Mapped[date] = mapped_column(Date, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    word_data: Mapped["DictionaryWord"] = relationship()

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    action_type: Mapped[str] = mapped_column(Enum("lookup", "review", name="action_enum"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)