from pathlib import Path

from flask import Blueprint, render_template, request

bp = Blueprint("pathtraversal", __name__, template_folder="templates")

NOTES_DIR = (Path(__file__).resolve().parent.parent.parent / "notes").resolve()


@bp.route("/", methods=["GET"])
def index():
    files = sorted(p.name for p in NOTES_DIR.iterdir() if p.is_file())
    return render_template("pathtraversal.html", files=files)


@bp.route("/read/vuln", methods=["GET"])
def vuln():
    name = request.args.get("name", "")
    # VULNERABLE: user input is concatenated straight onto a base path.
    # `../` segments and absolute paths escape NOTES_DIR.
    target = NOTES_DIR / name
    files = sorted(p.name for p in NOTES_DIR.iterdir() if p.is_file())
    try:
        content = target.read_text(errors="replace")
        return render_template(
            "pathtraversal.html",
            mode="vuln", files=files,
            requested=name, resolved=str(target), content=content,
        )
    except Exception as exc:
        return render_template(
            "pathtraversal.html",
            mode="vuln", files=files,
            requested=name, resolved=str(target),
            error=f"{type(exc).__name__}: {exc}",
        )


@bp.route("/read/safe", methods=["GET"])
def safe():
    name = request.args.get("name", "")
    files = sorted(p.name for p in NOTES_DIR.iterdir() if p.is_file())

    # SAFE: resolve the candidate path and require it stays inside NOTES_DIR.
    candidate = (NOTES_DIR / name).resolve()
    try:
        candidate.relative_to(NOTES_DIR)
    except ValueError:
        return render_template(
            "pathtraversal.html",
            mode="safe", files=files,
            requested=name,
            error="Access denied: path is outside the notes directory.",
        )

    if not candidate.is_file():
        return render_template(
            "pathtraversal.html",
            mode="safe", files=files,
            requested=name,
            error="File not found.",
        )

    return render_template(
        "pathtraversal.html",
        mode="safe", files=files,
        requested=name, resolved=str(candidate),
        content=candidate.read_text(errors="replace"),
    )
