from flask import Blueprint, render_template, request

from database import get_db

bp = Blueprint("xss", __name__, template_folder="templates")


def _all_comments():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, author, body, created_at FROM comments ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


@bp.route("/", methods=["GET"])
def index():
    return render_template("xss.html", comments=_all_comments())


@bp.route("/vuln", methods=["POST"])
def vuln():
    author = request.form.get("author", "anon").strip() or "anon"
    body = request.form.get("body", "").strip()
    if body:
        conn = get_db()
        conn.execute(
            "INSERT INTO comments (author, body) VALUES (?, ?)",
            (author, body),
        )
        conn.commit()
        conn.close()
    # Render with `| safe` (vulnerable) — see template.
    return render_template(
        "xss.html",
        comments=_all_comments(),
        mode="vuln",
    )


@bp.route("/safe", methods=["POST"])
def safe():
    author = request.form.get("author", "anon").strip() or "anon"
    body = request.form.get("body", "").strip()
    if body:
        conn = get_db()
        conn.execute(
            "INSERT INTO comments (author, body) VALUES (?, ?)",
            (author, body),
        )
        conn.commit()
        conn.close()
    return render_template(
        "xss.html",
        comments=_all_comments(),
        mode="safe",
    )
