# Insecure Direct Object Reference (IDOR) — Lesson

IDOR is when an app exposes an internal identifier (database id, filename, S3 key) in a URL or form, and the server does not check that the *current* user is allowed to access *that specific* object.

## The vulnerable code

```python
@bp.route("/note/vuln/<int:note_id>")
def vuln(note_id):
    note = conn.execute(
        "SELECT id, title, body FROM notes WHERE id = ?",
        (note_id,),
    ).fetchone()
    return render(note)
```

The query pulls the note by id. There is **no** check that `notes.owner_id` matches the logged-in user. Anyone who can construct a URL can read any note.

## The exploit

You're logged in as `alice` (id=1). Your notes are id=1. Just visit:

```
/idor/note/vuln/2   # bob's private note
/idor/note/vuln/3   # admin's TODO with an API key
```

In real apps this same flaw shows up as `/orders/47821`, `/files/abc.pdf`, `/api/users/4500/payment-methods` — and lets one customer read another's data.

## The fix — authorize on every access

```python
note = conn.execute(
    "SELECT id, title, body FROM notes WHERE id = ? AND owner_id = ?",
    (note_id, session["user_id"]),
).fetchone()
```

Two things together:
1. **Authentication** — who is the user? (session, JWT, etc.)
2. **Authorization** — is this user allowed to access this resource? (the `owner_id` check)

Most IDOR bugs are missing step 2.

## Common mistakes

- **Hiding the id won't fix it.** Switching from `/notes/47` to `/notes/uuid-xyz` makes guessing harder, not impossible. UUIDs leak via referrer headers, logs, and shared links. Defense, not fix.
- **Checking on the listing page only.** Often `/notes` filters correctly but `/notes/<id>` doesn't.
- **Trusting client-side filtering.** The server has to enforce it.
- **Forgetting writes.** `DELETE /notes/47` and `POST /notes/47/edit` need the same check, not just the GET.

## Defense checklist

- Apply ownership / role checks at the data layer or in a middleware, not scattered in handlers.
- Centralize policy: a single `can_user_access(user, resource)` function called by every endpoint that touches the resource.
- Log access denied events — bursts of 403s on incrementing ids is an attack signature.
- For multi-tenant apps, consider scoping every query by tenant at the ORM level (e.g. row-level security in Postgres, or a base query that always joins the tenant).
