import os
from functools import wraps
from flask import Flask, render_template, session, redirect, url_for, request, abort
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

secret = os.getenv("SECRET_KEY")
if not secret:
    raise RuntimeError("SECRET_KEY environment variable is not set")
app.secret_key = secret


# ── Access control ────────────────────────────────────────────────────────────

def requires_level(level: int):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if level > 1:
                if not session.get(f"level_{level - 1}_done"):
                    return redirect(url_for("locked", needed=level))
            return f(*args, **kwargs)
        return wrapper
    return decorator

# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/locked")
def locked():
    needed = request.args.get("needed", 2, type=int)
    return render_template("locked.html", needed=needed), 403

@app.route("/level/1", methods=["GET", "POST"])
@requires_level(1)
def level_1():
    error = None
    if request.method == "POST":
        answer = request.form.get("answer", "").strip()
        if answer == "4":
            session["level_1_done"] = True   # unlock level 2
            return redirect(url_for("level_2"))
        error = "incorrect. try again."
    return render_template("level.html", level=1, question="2 + 2 = ?", error=error)

@app.route("/level/2", methods=["GET", "POST"])
@requires_level(2)
def level_2():
    error = None
    if request.method == "POST":
        answer = request.form.get("answer", "").strip()
        if answer == "9":
            session["level_2_done"] = True   # unlock victory
            return redirect(url_for("victory"))
        error = "incorrect. try again."
    return render_template("level.html", level=2, question="3 x 3 = ?", error=error)

@app.route("/victory")
@requires_level(3)
def victory():
    return render_template("victory.html")

# ── Dev reset ─────────────────────────────────────────────────────────────────

@app.route("/_reset")
def reset():
    if app.debug:
        session.clear()
        return redirect(url_for("home"))
    abort(404)

if __name__ == "__main__":
    app.run(debug=True)