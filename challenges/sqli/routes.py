from flask import Blueprint, render_template, request

from database import get_db

bp = Blueprint("sqli", __name__, template_folder="templates")


@bp.route("/", methods=["GET"])
def index():
    return render_template("sqli.html")


@bp.route("/vuln", methods=["POST"])
def vuln():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # VULNERABLE: user input is concatenated into the SQL string.
    query = (
        "SELECT id, username FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )

    conn = get_db()
    try:
        row = conn.execute(query).fetchone()
    except Exception as exc:
        return render_template(
            "sqli.html",
            mode="vuln",
            query=query,
            error=f"SQL error: {exc}",
        )
    finally:
        conn.close()

    if row:
        return render_template(
            "sqli.html",
            mode="vuln",
            query=query,
            success=f"Authenticated as '{row['username']}' (id={row['id']})",
        )
    return render_template(
        "sqli.html",
        mode="vuln",
        query=query,
        error="Invalid credentials",
    )


@bp.route("/safe", methods=["POST"])
def safe():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # SAFE: parameterized query — user input cannot change the SQL structure.
    conn = get_db()
    row = conn.execute(
        "SELECT id, username FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    conn.close()

    if row:
        return render_template(
            "sqli.html",
            mode="safe",
            success=f"Authenticated as '{row['username']}' (id={row['id']})",
        )
    return render_template("sqli.html", mode="safe", error="Invalid credentials")
