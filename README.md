# VulnForge

A hands-on lab for learning common web vulnerabilities. Each challenge has a
**vulnerable** endpoint and a **patched** endpoint side-by-side, plus a written
lesson explaining the bug, the exploit, and the fix.

> ⚠️ This app is intentionally insecure. Run it on **localhost only**. Do not
> expose it to the internet, a shared network, or production hosts.

## Challenges in v1

| Slug             | Title                          | What you exploit                              |
|------------------|--------------------------------|-----------------------------------------------|
| `sqli`           | SQL Injection                  | Bypass a login form                           |
| `xss`            | Stored XSS                     | Inject JS into a comment wall                 |
| `idor`           | Insecure Direct Object Reference | Read another user's notes                   |
| `cmdi`           | Command Injection              | Escape a `ping` shell command                 |
| `pathtraversal`  | Path Traversal                 | Read files outside the notes directory        |

Every challenge page has graduated hints (nudge → direction → payload) and
links to a lesson covering defense in depth.

## Run

### Option A — local Python

```bash
./run.sh
# then open http://127.0.0.1:5000
```

Or manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Environment variables (all optional): `HOST` (default `127.0.0.1`),
`PORT` (default `5000`), `FLASK_DEBUG` (`1` to enable the reloader).

### Option B — Docker

```bash
docker build -t vulnforge .
docker run --rm -p 127.0.0.1:5000:5000 vulnforge
# then open http://127.0.0.1:5000
```

Notes:
- Bind explicitly to `127.0.0.1:5000` on the host. The image is intentionally
  vulnerable; never publish it on `0.0.0.0` or expose port 5000 to a network.
- The container runs as the non-root user `forge` and includes `iputils-ping`
  so the command-injection challenge has a real binary to invoke.
- Each `docker run` starts with a fresh seeded database. To persist the DB
  across runs, mount a volume on `/app/instance`:
  ```bash
  docker run --rm -p 127.0.0.1:5000:5000 -v vulnforge-db:/app/instance vulnforge
  ```

The first run creates `instance/vulnforge.db` and seeds it with three demo
users (`alice`, `bob`, `admin`) and some notes/comments.

## Layout

```
.
├── app.py                 # Flask app + blueprints + lesson renderer
├── database.py            # SQLite schema + seed
├── requirements.txt
├── Dockerfile             # container image (non-root, iputils-ping included)
├── .dockerignore
├── run.sh                 # one-command launcher
├── notes/                 # files exposed to the path-traversal challenge
├── static/style.css
├── templates/             # base layout, index, lesson view
└── challenges/
    ├── sqli/   {routes.py, lesson.md, templates/sqli.html}
    ├── xss/    {...}
    ├── idor/   {...}
    ├── cmdi/   {...}
    └── pathtraversal/ {...}
```

Each challenge is a self-contained Flask blueprint. Adding a new one is:
1. Make a new folder under `challenges/`.
2. Drop in `routes.py`, `lesson.md`, `templates/<slug>.html`.
3. Register the blueprint in `app.py` and append to `CHALLENGES`.

## Roadmap (good next challenges)

- CSRF (anti-pattern: state-changing GET / no token)
- SSRF (server fetches a user-supplied URL)
- Open redirect
- JWT pitfalls (alg=none, weak secret, missing signature check)
- Insecure deserialization (`pickle.loads` on user data)
- XXE in XML parsing
- Auth flaws: rate limiting, predictable reset tokens, session fixation
