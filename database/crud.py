from config.logging_config import get_logger

from database.models import User, ChatSession, Message, Document
from database.db import SessionLocal, engine
from werkzeug.security import generate_password_hash, check_password_hash

logger = get_logger(__name__)


def create_user(username: str, password: str):
    """Create a new user with a hashed password.  Raises if username exists."""

    logger.info(f"[create_user] Attempting to create user — username='{username}'")
    db = SessionLocal()

    existing = db.query(User).filter(User.username == username).first()
    if existing:
        db.close()
        logger.warning(f"[create_user] DUPLICATE — username='{username}' already exists")
        raise Exception("Username already exists")

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()

    logger.info(
        f"[create_user] SUCCESS — username='{username}' user_id={user.id}"
    )
    return user


def authenticate_user(username: str, password: str):
    """Return User on success, None on bad credentials."""

    logger.info(f"[authenticate_user] Attempting — username='{username}'")
    db = SessionLocal()

    user = db.query(User).filter(User.username == username).first()
    db.close()

    if not user:
        logger.warning(f"[authenticate_user] FAIL — username='{username}' not found")
        return None

    if not check_password_hash(user.password_hash, password):
        logger.warning(f"[authenticate_user] FAIL — wrong password for '{username}'")
        return None

    logger.info(
        f"[authenticate_user] SUCCESS — username='{username}' user_id={user.id}"
    )
    return user


def save_message(thread_id: str, role: str, content: str) -> None:
    """Persist a chat message."""

    logger.debug(
        f"[save_message] thread_id='{thread_id}' role='{role}' "
        f"content_len={len(content)}"
    )
    db = SessionLocal()
    db.add(Message(thread_id=thread_id, role=role, content=content))
    db.commit()
    db.close()
    logger.debug(f"[save_message] Committed — thread_id='{thread_id}'")


def get_messages(thread_id: str) -> list:
    """Return all messages for a thread, ordered by insertion."""

    logger.debug(f"[get_messages] Querying — thread_id='{thread_id}'")
    db = SessionLocal()
    messages = (
        db.query(Message)
        .filter(Message.thread_id == thread_id)
        .all()
    )
    db.close()
    logger.debug(
        f"[get_messages] Found {len(messages)} message(s) — "
        f"thread_id='{thread_id}'"
    )
    return messages


def save_document(filename: str, filepath: str, user_id: int):
    """Record an uploaded document in the database."""

    logger.info(
        f"[save_document] Saving — filename='{filename}' "
        f"filepath='{filepath}' user_id={user_id}"
    )
    db = SessionLocal()
    doc = Document(filename=filename, filepath=filepath, user_id=user_id)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    db.close()
    logger.info(
        f"[save_document] Saved — doc_id={doc.id} filename='{filename}'"
    )
    return doc


def get_user_documents(user_id: int) -> list:
    """Return all documents uploaded by a user."""

    logger.debug(f"[get_user_documents] Querying for user_id={user_id}")
    db = SessionLocal()
    docs = db.query(Document).filter(Document.user_id == user_id).all()
    db.close()
    logger.info(
        f"[get_user_documents] Found {len(docs)} document(s) "
        f"for user_id={user_id}"
    )
    return docs