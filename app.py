"""StudyMate AI: the Flask server. Start it with:  python app.py"""

import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from services import ai_service, prompts, validators
from services.ai_service import AIError
from services.file_reader import read_notes_file
from services.validators import InputError

# utf-8-sig also accepts files saved by older versions of Windows Notepad.
load_dotenv(Path(__file__).with_name(".env"), encoding="utf-8-sig")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # uploads up to 5 MB


def success(tool, result):
    return jsonify(ok=True, tool=tool, result=result)


def failure(message, status):
    return jsonify(ok=False, error=message), status


def read_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise InputError("The request must be a JSON object.")
    return data


# ---------- Pages ----------

@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/status")
def status():
    """Tells the page whether a key is set. It never sends the key itself."""
    return jsonify(ok=True, ai_ready=ai_service.is_configured())


# ---------- The five tools ----------

@app.post("/api/chat")
def chat():
    data = validators.check_chat(read_json())
    answer = ai_service.generate_text(
        "chat", prompts.INSTRUCTIONS["chat"], prompts.chat_prompt(data)
    )
    return success("chat", answer)


@app.post("/api/summarize")
def summarize():
    data = validators.check_summarize(read_json())
    answer = ai_service.generate_text(
        "summarize", prompts.INSTRUCTIONS["summarize"], prompts.summarize_prompt(data)
    )
    return success("summarize", answer)


@app.post("/api/explain")
def explain():
    data = validators.check_explain(read_json())
    answer = ai_service.generate_text(
        "explain", prompts.INSTRUCTIONS["explain"], prompts.explain_prompt(data)
    )
    return success("explain", answer)


@app.post("/api/quiz")
def quiz():
    data = validators.check_quiz(read_json())
    result = ai_service.generate_json(
        "quiz",
        prompts.INSTRUCTIONS["quiz"],
        prompts.quiz_prompt(data),
        prompts.QUIZ_SCHEMA,
        lambda output: validators.check_quiz_result(output, data["count"]),
    )
    return success("quiz", result)


@app.post("/api/planner")
def planner():
    data = validators.check_planner(read_json())
    result = ai_service.generate_json(
        "planner",
        prompts.INSTRUCTIONS["planner"],
        prompts.planner_prompt(data),
        prompts.PLAN_SCHEMA,
        lambda output: validators.check_plan_result(output, data),
    )
    return success("planner", result)


@app.post("/api/extract-text")
def extract_text():
    """Reads an uploaded notes file and returns its text to the page."""
    upload = request.files.get("file")
    if upload is None or not upload.filename:
        raise InputError("Choose a file first.")
    text, shortened = read_notes_file(upload.filename, upload.read())
    return success("extract-text", {"text": text, "shortened": shortened})


# ---------- Errors: every API error uses the same JSON shape ----------

@app.errorhandler(InputError)
def input_error(error):
    return failure(str(error), 400)


@app.errorhandler(AIError)
def ai_error(error):
    return failure(error.message, error.status)


@app.errorhandler(HTTPException)
def http_error(error):
    if not request.path.startswith("/api/"):
        return error
    messages = {
        404: "This tool does not exist.",
        405: "This address does not accept that kind of request.",
        413: "This file is too large. The limit is 5 MB.",
    }
    return failure(messages.get(error.code, "The request could not be processed."), error.code)


@app.errorhandler(Exception)
def unexpected_error(error):
    app.logger.exception("Unexpected error")
    return failure("Something went wrong on the server. Please try again.", 500)


@app.after_request
def security_headers(response):
    # The browser may only load scripts, styles and fonts from this app.
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data:; object-src 'none'; "
        "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG", "false").strip().lower() == "true"
    app.run(host="127.0.0.1", port=5000, debug=debug)
