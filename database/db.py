import os
from config.logging_config import get_logger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

logger = get_logger(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///chat.db")

logger.info(f"[db] Creating SQLAlchemy engine — url='{DATABASE_URL}'")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

logger.info("[db] Engine and SessionLocal ready")