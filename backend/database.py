# backend/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 接続先URL
SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost:5432/tododb"

# エンジンの作成
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 各リクエストで利用するセッションクラス
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# モデル作成用の基底クラス
Base = declarative_base()

# FastAPIで利用するDB接続の依存関数
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()