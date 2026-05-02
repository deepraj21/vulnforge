# Path Traversal — Lesson

Path traversal (a.k.a. directory traversal) is when user input is used as a filename or path segment, and the server doesn't ensure the resulting path stays inside the intended directory.

## The vulnerable code

```python
NOTES_DIR = Path(".../notes").resolve()

@bp.route("/read/vuln")
def vuln():
    name = request.args.get("name", "")
    target = NOTES_DIR / name              # <-- naive join
    return target.read_text()
```

`Path / "../app.py"` produces `.../notes/../app.py`, which the OS resolves to `.../app.py` — outside the notes directory.

## The exploit

```
?name=../app.py                      # leak source code
?name=../instance/vulnforge.db       # leak the database file
?name=../../../../etc/hosts          # arbitrary host file
?name=/etc/passwd                    # absolute path, escapes the base entirely
```

In real apps this leaks config files, private keys, customer uploads, or — if combined with a write endpoint — lets the attacker drop a webshell.

## The fix — resolve and verify

```python
candidate = (NOTES_DIR / name).resolve()
candidate.relative_to(NOTES_DIR)        # raises ValueError if outside
candidate.read_text()
```

Two steps:

1. **Resolve** the full path (collapses `..`, follows symlinks, normalizes separators).
2. **Check containment** — `Path.relative_to` raises if `candidate` isn't inside `NOTES_DIR`.

Some frameworks ship helpers: `werkzeug.utils.safe_join`, `flask.send_from_directory`. Use them — they encode the same containment check, plus they reject sneaky inputs like NUL bytes.

## Sneakier variants to know about

- **Encoded separators:** `..%2f`, `..%5c`, double-encoding `%252e%252e%252f`. Decode-then-validate, or validate the resolved absolute path (which is decoded by then).
- **Windows paths:** `..\\` and drive letters like `C:\` if your app ever runs on Windows.
- **Symlink swaps:** the file existed and was inside the dir at check-time, then a symlink got swapped before read-time (TOCTOU). Open by file descriptor or compare inode.
- **NUL injection:** in older runtimes, `safe.txt\0../etc/passwd` was truncated by a C library at the NUL byte. Modern Python is immune, but worth knowing.

## Defense checklist

- Never join user input directly to a base path. Use `safe_join` / `send_from_directory`, or resolve + `relative_to`.
- Even better: don't use the filename. Look up by an internal id and store the real path server-side.
- Run the web process as a user with no read access to anything sensitive. If it can't `read /etc/shadow`, traversal can't either.
- Reject inputs containing `..`, `/`, `\`, or NUL bytes early — defense in depth, not the primary check.
