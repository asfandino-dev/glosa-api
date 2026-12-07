from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import settings

# pool_pre_ping=True evita errores si MySQL cierra conexiones inactivas
engine = create_engine(settings.database_url, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

# Dependencia que inyectaremos en cada endpoint de FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()