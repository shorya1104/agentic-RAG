import os
import time

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

from config.logging_config import get_logger
from config.settings import UPLOAD_DIR
from database.db import SessionLocal
from database.models import User
from database.crud import create_user, authenticate_user, get_user_documents, save_document
from pipeline.ingest_pipeline import ingest_document
from graph.workflow import graph

# ── Logger ───────────────────────────────────────────────────────────────────
logger = get_logger(__name__)

# ── Flask app ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "CHANGE_ME_LATER"

logger.info("Flask app created")

# ── Flask-Login ───────────────────────────────────────────────────────────────
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

logger.info("LoginManager initialised")


@login_manager.user_loader
def load_user(user_id):
    logger.debug(f"[user_loader] Loading user id={user_id}")
    db = SessionLocal()
    user = db.query(User).filter(User.id == int(user_id)).first()
    db.close()
    if user:
        logger.debug(f"[user_loader] Found user username='{user.username}'")
    else:
        logger.warning(f"[user_loader] No user found for id={user_id}")
    return user


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        logger.info(f"[register] POST — username='{username}'")
        try:
            create_user(username, request.form["password"])
            logger.info(f"[register] User created successfully — username='{username}'")
            return redirect(url_for("login"))
        except Exception as e:
            logger.error(f"[register] Failed to create user '{username}': {e}")
            return render_template("register.html", error=str(e))

    logger.debug("[register] GET — rendering register page")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        logger.info(f"[login] POST — attempting login for username='{username}'")
        user = authenticate_user(username, request.form["password"])
        if user:
            login_user(user)
            logger.info(f"[login] SUCCESS — user_id={user.id} username='{username}'")
            return redirect(url_for("chat"))
        else:
            logger.warning(f"[login] FAILED — invalid credentials for username='{username}'")

    logger.debug("[login] GET — rendering login page")
    return render_template("login.html")


@app.route("/logout")
def logout():
    logger.info(f"[logout] user_id={current_user.id if not current_user.is_anonymous else 'anonymous'} logged out")
    logout_user()
    return redirect(url_for("login"))


@app.route("/chat")
@login_required
def chat():
    logger.debug(f"[chat] Rendering chat page for user_id={current_user.id}")
    return render_template("chat.html")


@app.route("/upload", methods=["POST"])
@login_required
def upload():
    logger.info(f"[upload] Request received — user_id={current_user.id}")

    file = request.files.get("file")
    if not file or file.filename == "":
        logger.warning("[upload] No file provided in request")
        return jsonify({"status": "error", "message": "No file provided"}), 400

    filename = secure_filename(file.filename)
    save_path = str(UPLOAD_DIR / filename)

    logger.info(f"[upload] Saving file — filename='{filename}' path='{save_path}'")
    file.save(save_path)
    logger.info(f"[upload] File saved successfully — filename='{filename}'")

    save_document(filename, save_path, current_user.id)
    logger.info(f"[upload] Document recorded in DB — filename='{filename}' user_id={current_user.id}")

    logger.info(f"[upload] Starting ingestion pipeline — filename='{filename}'")
    t0 = time.time()
    try:
        chunk_count = ingest_document(save_path, current_user.id)
        elapsed = round(time.time() - t0, 2)
        logger.info(
            f"[upload] Ingestion complete — filename='{filename}' "
            f"chunks={chunk_count} elapsed={elapsed}s"
        )
    except Exception as e:
        logger.error(f"[upload] Ingestion FAILED for '{filename}': {e}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 500

    return jsonify({"status": "success", "chunks": chunk_count})


@app.route("/documents")
@login_required
def documents():
    logger.debug(f"[documents] Fetching docs for user_id={current_user.id}")
    docs = get_user_documents(current_user.id)
    logger.info(f"[documents] Returning {len(docs)} document(s) for user_id={current_user.id}")
    return jsonify([{"id": d.id, "filename": d.filename} for d in docs])


@app.route("/ask", methods=["POST"])
@login_required
def ask():
    data = request.json
    question = data.get("question", "").strip()
    thread_id = data.get("thread_id", "")

    logger.info(
        f"[ask] Question received — user_id={current_user.id} "
        f"thread_id='{thread_id}' question='{question[:80]}...'"
    )

    if not question:
        logger.warning("[ask] Empty question received — rejecting")
        return jsonify({"answer": "Please enter a question."}), 400

    t0 = time.time()
    try:
        result = graph.invoke(
            {
                "thread_id":   thread_id,
                "user_id":     current_user.id,
                "query":       question,
                "retry_count": 0,          # validation retry counter starts at 0
            },
            config={"configurable": {"thread_id": thread_id}},
        )
        elapsed = round(time.time() - t0, 2)
        answer = result.get("answer", "")
        validation = result.get("validation", "N/A")
        logger.info(
            f"[ask] Graph complete — user_id={current_user.id} "
            f"elapsed={elapsed}s validation='{validation.strip()[:20]}' "
            f"answer_len={len(answer)}"
        )
        return jsonify({"answer": answer})

    except Exception as e:
        elapsed = round(time.time() - t0, 2)
        logger.error(
            f"[ask] Graph FAILED — user_id={current_user.id} "
            f"elapsed={elapsed}s error={e}",
            exc_info=True
        )
        return jsonify({"answer": f"Error: {e}"}), 500


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    logger.info("Starting Flask development server on 0.0.0.0:5010")
    app.run(host="0.0.0.0", port=5010, debug=True)
