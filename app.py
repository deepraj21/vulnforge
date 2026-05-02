import os
from pathlib import Path

import markdown
from flask import Flask, render_template

from database import init_db
from challenges.sqli.routes import bp as sqli_bp
from challenges.xss.routes import bp as xss_bp
from challenges.idor.routes import bp as idor_bp
from challenges.cmdi.routes import bp as cmdi_bp
from challenges.pathtraversal.routes import bp as pt_bp


CHALLENGES = [
    {
        "id": "sqli",
        "title": "SQL Injection",
        "subtitle": "Bypass a login form by injecting SQL.",
        "difficulty": "easy",
        "url": "/sqli/",
    },
    {
        "id": "xss",
        "title": "Stored XSS",
        "subtitle": "Inject JavaScript that runs for every visitor.",
        "difficulty": "easy",
        "url": "/xss/",
    },
    {
        "id": "idor",
        "title": "Insecure Direct Object Reference",
        "subtitle": "Read another user's private notes.",
        "difficulty": "easy",
        "url": "/idor/",
    },
    {
        "id": "cmdi",
        "title": "Command Injection",
        "subtitle": "Escape a shell command and run your own.",
        "difficulty": "medium",
        "url": "/cmdi/",
    },
    {
        "id": "pathtraversal",
        "title": "Path Traversal",
        "subtitle": "Read files outside the intended directory.",
        "difficulty": "medium",
        "url": "/pathtraversal/",
    },
]


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = "vulnforge-dev-secret-not-for-production"

    app.register_blueprint(sqli_bp, url_prefix="/sqli")
    app.register_blueprint(xss_bp, url_prefix="/xss")
    app.register_blueprint(idor_bp, url_prefix="/idor")
    app.register_blueprint(cmdi_bp, url_prefix="/cmdi")
    app.register_blueprint(pt_bp, url_prefix="/pathtraversal")

    @app.route("/")
    def index():
        return render_template("index.html", challenges=CHALLENGES)

    @app.route("/lesson/<challenge_id>")
    def lesson(challenge_id):
        valid = {c["id"]: c for c in CHALLENGES}
        if challenge_id not in valid:
            return "Unknown challenge", 404
        md_path = Path(__file__).parent / "challenges" / challenge_id / "lesson.md"
        html = markdown.markdown(
            md_path.read_text(),
            extensions=["fenced_code", "tables"],
        )
        return render_template("lesson.html", challenge=valid[challenge_id], html=html)

    return app


if __name__ == "__main__":
    init_db()
    app = create_app()
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    print(f"\n  VulnForge running at http://{host}:{port}\n")
    app.run(host=host, port=port, debug=debug)
