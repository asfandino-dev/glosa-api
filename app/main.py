from datetime import date, timedelta
from fastapi import FastAPI, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import DictionaryWord, UserVocabulary, ActivityLog
from app.schemas import WordRequest, WordResponse, ReviewUpdate
from app.services.gemini import analyze_word_with_gemini
from app.services.leitner import calculate_next_review

app = FastAPI(title="Glosa API", version="0.1.0")

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != settings.api_secret_key:
        raise HTTPException(status_code=401, detail="API Key inválida")

@app.post("/api/words", response_model=WordResponse, dependencies=[Depends(verify_api_key)])
def lookup_word(payload: WordRequest, db: Session = Depends(get_db)):
    clean_word = payload.word.strip().lower()

    # 1. Buscar en caché (MySQL)
    dict_entry = db.query(DictionaryWord).filter(DictionaryWord.word == clean_word).first()
    from_cache = True

    if not dict_entry:
        from_cache = False
        analysis = analyze_word_with_gemini(clean_word, payload.book_title, payload.context_sentence)
        dict_entry = DictionaryWord(
            word=clean_word,
            definition=analysis.definition,
            synonyms=analysis.synonyms,
            antonyms=analysis.antonyms,
            examples=analysis.examples,
        )
        db.add(dict_entry)
        db.flush()  # Obtiene el ID sin cerrar la transacción

    # 2. Guardar en vocabulario del usuario (o reutilizar si ya la tenía)
    vocab = db.query(UserVocabulary).filter(UserVocabulary.word_id == dict_entry.id).first()
    if not vocab:
        vocab = UserVocabulary(
            word_id=dict_entry.id,
            book_title=payload.book_title,
            context_sentence=payload.context_sentence,
            leitner_box=1,
            next_review_at=date.today() + timedelta(days=1),
        )
        db.add(vocab)

    # 3. Registrar actividad para el futuro heatmap
    db.add(ActivityLog(action_type="lookup"))
    db.commit()
    db.refresh(vocab)

    return WordResponse(
        vocab_id=vocab.id,
        word=dict_entry.word,
        definition=dict_entry.definition,
        synonyms=dict_entry.synonyms,
        antonyms=dict_entry.antonyms,
        examples=dict_entry.examples,
        book_title=vocab.book_title,
        leitner_box=vocab.leitner_box,
        next_review_at=vocab.next_review_at,
        from_cache=from_cache,
    )

@app.get("/api/reviews/due", dependencies=[Depends(verify_api_key)])
def get_due_reviews(db: Session = Depends(get_db)):
    items = (
        db.query(UserVocabulary)
        .filter(UserVocabulary.next_review_at <= date.today())
        .all()
    )
    return [
        {
            "vocab_id": item.id,
            "word": item.word_data.word,
            "definition": item.word_data.definition,
            "synonyms": item.word_data.synonyms,
            "examples": item.word_data.examples,
            "leitner_box": item.leitner_box,
        }
        for item in items
    ]

@app.patch("/api/reviews/{vocab_id}", dependencies=[Depends(verify_api_key)])
def submit_review(vocab_id: int, payload: ReviewUpdate, db: Session = Depends(get_db)):
    vocab = db.query(UserVocabulary).filter(UserVocabulary.id == vocab_id).first()
    if not vocab:
        raise HTTPException(status_code=404, detail="Palabra no encontrada")

    new_box, next_date = calculate_next_review(vocab.leitner_box, payload.remembered)
    vocab.leitner_box = new_box
    vocab.next_review_at = next_date

    db.add(ActivityLog(action_type="review"))
    db.commit()

    return {"vocab_id": vocab.id, "leitner_box": new_box, "next_review_at": next_date}