import uuid
from datetime import datetime, timezone

from flask import Flask, redirect, render_template, request, session, url_for

import config
from services.openrouter import generate_quote
from services.storage import append_entry, get_latest_mood, load_history

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def format_relative_time(iso_string: str) -> str:
    try:
        date = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        diff = now - date.astimezone(timezone.utc)
        diff_sec = int(diff.total_seconds())
        diff_min = diff_sec // 60
        diff_hr = diff_min // 60
        diff_day = diff_hr // 24

        if diff_sec < 60:
            return "just now"
        if diff_min < 60:
            word = "minute" if diff_min == 1 else "minutes"
            return f"{diff_min} {word} ago"
        if diff_hr < 24:
            word = "hour" if diff_hr == 1 else "hours"
            return f"{diff_hr} {word} ago"
        if diff_day < 7:
            word = "day" if diff_day == 1 else "days"
            return f"{diff_day} {word} ago"

        if date.year != now.year:
            return date.strftime("%b %d, %Y")
        return date.strftime("%b %d")
    except (ValueError, TypeError):
        return iso_string


def _validate_submission(data: dict):
    mood = data.get("mood", "").strip()
    activity = data.get("activity", "").strip()
    message = data.get("message", "").strip()

    if mood not in config.MOODS:
        return None, "Please pick a mood."
    if activity not in config.ACTIVITIES:
        return None, "Please pick an activity."
    if not message:
        return None, "Please write a message."
    if len(message) > config.MAX_MESSAGE_LENGTH:
        return None, f"Message is too long (max {config.MAX_MESSAGE_LENGTH} characters)."

    return mood, activity, message


def _index_context(**extra):
    return {
        "moods": config.MOODS,
        "activities": config.ACTIVITIES,
        "latest_mood": get_latest_mood() or "happy",
        **extra,
    }


def _new_form_token() -> str:
    token = str(uuid.uuid4())
    session["form_token"] = token
    return token


def _render_index(**extra):
    if "form_token" not in extra:
        extra["form_token"] = session.get("form_token") or _new_form_token()
    return render_template("index.html", **_index_context(**extra))


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        result = session.pop("last_result", None)
        ctx = {}
        if result:
            ctx["result"] = result
            ctx["latest_mood"] = result["mood"]
        _new_form_token()
        return _render_index(**ctx)

    token = request.form.get("_token", "")
    if token != session.get("form_token"):
        return _render_index(
            error="This form was already sent. Please try again.",
            form_mood=request.form.get("mood", ""),
            form_activity=request.form.get("activity", ""),
            form_message=request.form.get("message", ""),
        )

    if session.get("processing"):
        return redirect(url_for("index"))

    result = _validate_submission(request.form)
    if isinstance(result, tuple) and len(result) == 2:
        return _render_index(
            error=result[1],
            form_mood=request.form.get("mood", ""),
            form_activity=request.form.get("activity", ""),
            form_message=request.form.get("message", ""),
        )

    session.pop("form_token", None)
    session["processing"] = True
    try:
        mood, activity, message = result
        quote = generate_quote(mood, activity, message)

        entry = {
            "id": str(uuid.uuid4()),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "mood": mood,
            "mood_emoji": config.MOODS[mood]["emoji"],
            "activity": activity,
            "activity_emoji": config.ACTIVITIES[activity]["emoji"],
            "message": message,
            "quote": quote,
        }
        append_entry(entry)
        session["last_result"] = entry
    finally:
        session.pop("processing", None)

    return redirect(url_for("index"))


@app.route("/history")
def history_page():
    entries = load_history()
    for entry in entries:
        entry["time_display"] = format_relative_time(entry.get("created_at", ""))

    return render_template(
        "history.html",
        entries=entries,
        latest_mood=get_latest_mood() or "happy",
    )


if __name__ == "__main__":
    app.run(debug=True)
