# SQL Injection — Lesson

SQL injection (SQLi) happens when untrusted input is concatenated directly into a SQL query. The attacker can change the *structure* of the query, not just the values inside it.

## The vulnerable code

```python
query = (
    "SELECT id, username FROM users "
    f"WHERE username = '{username}' AND password = '{password}'"
)
conn.execute(query)
```

If the user submits `username = alice` and `password = rabbit123`, the database sees:

```sql
SELECT id, username FROM users
WHERE username = 'alice' AND password = 'rabbit123'
```

That's fine. But the attacker controls what goes between the quotes.

## The exploit

Submit:

| Field    | Value           |
|----------|-----------------|
| Username | `' OR 1=1 --`   |
| Password | `anything`      |

The server builds:

```sql
SELECT id, username FROM users
WHERE username = '' OR 1=1 --' AND password = 'anything'
```

- `' OR 1=1` makes the `WHERE` clause true for every row.
- `--` is a SQL comment — everything after it (including the password check) is ignored.
- The first row that matches is returned, and the app treats the request as authenticated.

## Why it's dangerous

Once the attacker controls SQL, they can:
- bypass authentication (above),
- read tables they shouldn't (`UNION SELECT password FROM users`),
- destroy data (`; DROP TABLE users --` if the driver allows stacked statements),
- exfiltrate data via blind/time-based attacks even when no result is shown.

## The fix — parameterized queries

```python
conn.execute(
    "SELECT id, username FROM users WHERE username = ? AND password = ?",
    (username, password),
)
```

The `?` placeholders are sent to the database **separately** from the values. The query structure is fixed; user input can never become SQL. This is also called a *prepared statement*.

## Defense checklist

- Always use parameterized queries / ORM methods. Never f-string user input into SQL.
- Treat input from headers, cookies, JSON bodies, and URL params the same as form input.
- Hash passwords with `argon2` or `bcrypt`. The plaintext storage in this lab is a separate vulnerability we'll cover later.
- Apply least-privilege at the database user level — the web app's DB user shouldn't be able to `DROP` tables.
- Add a WAF / input validation as defense-in-depth, but **never rely on it as the primary control**.
