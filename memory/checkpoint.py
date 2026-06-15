import sqlite3

from config.logging_config import get_logger
from langgraph.checkpoint.sqlite import SqliteSaver

logger = get_logger(__name__)

DB_PATH = "graph_checkpoints.db"

logger.info(f"[checkpoint] Opening SQLite checkpointer — db='{DB_PATH}'")

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
checkpointer = SqliteSaver(conn)

logger.info("[checkpoint] SqliteSaver checkpointer ready")