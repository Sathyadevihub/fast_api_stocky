import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# The password 'Sathya@12' has been URL-encoded to 'Sathya%4012'
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:Sathya%4012@localhost:5432/stocky')
                         

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()