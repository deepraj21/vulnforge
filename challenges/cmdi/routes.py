import re
import shlex
import subprocess

from flask import Blueprint, render_template, request

bp = Blueprint("cmdi", __name__, template_folder="templates")

# Limit blast radius. Even a teaching lab shouldn't run unbounded shells.
TIMEOUT_SECONDS = 4
HOST_ALLOWLIST_RE = re.compile(r"^[A-Za-z0-9.\-]{1,253}$")


@bp.route("/", methods=["GET"])
def index():
    return render_template("cmdi.html")


@bp.route("/vuln", methods=["POST"])
def vuln():
    host = request.form.get("host", "")
    # VULNERABLE: shell=True + string concatenation. Any shell metacharacter
    # in `host` (`;`, `|`, `&&`, backticks, `$()`) escapes the intended command.
    cmd = f"ping -c 1 -W 1 {host}"
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        output = (result.stdout or "") + (result.stderr or "")
    except subprocess.TimeoutExpired:
        output = f"[command timed out after {TIMEOUT_SECONDS}s]"
    return render_template("cmdi.html", mode="vuln", cmd=cmd, output=output)


@bp.route("/safe", methods=["POST"])
def safe():
    host = request.form.get("host", "").strip()

    # SAFE step 1: validate input shape — only chars valid in a hostname.
    if not HOST_ALLOWLIST_RE.match(host):
        return render_template(
            "cmdi.html",
            mode="safe",
            error="Hostname rejected. Allowed chars: letters, digits, dot, hyphen.",
        )

    # SAFE step 2: pass argv as a list, no shell. The OS exec()s `ping`
    # directly with `host` as a literal argument; no shell parsing happens.
    argv = ["ping", "-c", "1", "-W", "1", host]
    try:
        result = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        output = (result.stdout or "") + (result.stderr or "")
    except subprocess.TimeoutExpired:
        output = f"[command timed out after {TIMEOUT_SECONDS}s]"
    return render_template(
        "cmdi.html",
        mode="safe",
        cmd=" ".join(shlex.quote(a) for a in argv),
        output=output,
    )
