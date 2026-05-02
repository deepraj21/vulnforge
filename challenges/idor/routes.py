from flask import Blueprint, render_template, request, session

from database import get_db

bp = Blueprint("idor", __name__, template_folder="templates")


# In a real app this would be set on login. We hardcode "alice" (id=1) so
# every visitor "is alice" for the purposes of this challenge.
ALICE_ID = 1


def _ensure_logged_in():
    if "user_id" not in session:
        session["user_id"] = ALICE_ID
        session["username"] = "alice"


@bp.route("/", methods=["GET"])
def index():
    _ensure_logged_in()
    conn = get_db()
    my_notes = conn.execute(
        "SELECT id, title, body FROM notes WHERE owner_id = ?",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    return render_template(
        "idor.html",
        my_notes=my_notes,
        username=session["username"],
        user_id=session["user_id"],
    )


@bp.route("/note/vuln/<int:note_id>", methods=["GET"])
def vuln(note_id: int):
    """VULNERABLE: returns any note by id, with no ownership check."""
    _ensure_logged_in()
    conn = get_db()
    note = conn.execute(
        "SELECT n.id, n.title, n.body, n.owner_id, u.username "
        "FROM notes n JOIN users u ON u.id = n.owner_id "
        "WHERE n.id = ?",
        (note_id,),
    ).fetchone()
    conn.close()
    if not note:
        return render_template("idor.html",
            mode="vuln", error=f"No note with id={note_id}",
            username=session["username"], user_id=session["user_id"],
            my_notes=[])
    return render_template("idor.html",
        mode="vuln", viewed=note,
        username=session["username"], user_id=session["user_id"],
        my_notes=_my_notes())


@bp.route("/note/safe/<int:note_id>", methods=["GET"])
def safe(note_id: int):
    """SAFE: only returns a note if it belongs to the logged-in user."""
    _ensure_logged_in()
    conn = get_db()
    note = conn.execute(
        "SELECT id, title, body, owner_id FROM notes "
        "WHERE id = ? AND owner_id = ?",
        (note_id, session["user_id"]),
    ).fetchone()
    conn.close()
    if not note:
        return render_template("idor.html",
            mode="safe",
            error=f"Note id={note_id} either doesn't exist or isn't yours.",
            username=session["username"], user_id=session["user_id"],
            my_notes=_my_notes())
    return render_template("idor.html",
        mode="safe", viewed=note,
        username=session["username"], user_id=session["user_id"],
        my_notes=_my_notes())


def _my_notes():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, title, body FROM notes WHERE owner_id = ?",
        (session["user_id"],),
    ).fetchall()
    conn.close()
    return rows
