# Command Injection — Lesson

Command injection happens when user input is passed to a shell, and shell metacharacters in the input let the attacker run their own commands.

## The vulnerable code

```python
cmd = f"ping -c 1 -W 1 {host}"
subprocess.run(cmd, shell=True, ...)
```

`shell=True` tells Python to run the command **through** `/bin/sh`. The shell parses the whole string, including the user's `host`, looking for operators like `;`, `&&`, `|`, `` ` ``, and `$()`.

## The exploit

Any of these in the `host` field breaks out of the intended command:

| Payload                | Why it works                                     |
|------------------------|--------------------------------------------------|
| `127.0.0.1; whoami`    | `;` ends one command and starts the next.        |
| `127.0.0.1 && id`      | `&&` runs `id` if `ping` succeeds.               |
| `127.0.0.1 | id`       | `|` pipes ping's output into `id`.               |
| `$(uname -a)`          | Command substitution runs *before* ping is invoked. |
| `` `cat /etc/passwd` `` | Backticks are an older command-substitution syntax. |

In a real app this is full RCE — the attacker can read files, install backdoors, pivot to other services on the network.

## The fix — don't invoke a shell

```python
argv = ["ping", "-c", "1", "-W", "1", host]
subprocess.run(argv, ...)   # no shell=True
```

When you pass a *list* and omit `shell=True`, Python calls `execvp("ping", argv)` directly. The OS hands `host` to `ping` as a single literal argument. There is no shell to parse it, so `;` and `|` are just bytes inside an argument — `ping` will simply fail to resolve a hostname containing those characters.

## Layered defense

Even with argv-list, the lesson lab adds an **allowlist regex** for hostnames:

```python
HOST_ALLOWLIST_RE = re.compile(r"^[A-Za-z0-9.\-]{1,253}$")
```

That guards against:
- Argument injection if the binary you call has its own flag parsing (e.g. `--option`).
- Dangerous binaries called with `-`-prefixed inputs.
- Resource abuse — bound the input size.

## Defense checklist

- Default to argv-list `subprocess.run([...])`. Reach for `shell=True` only when you genuinely need shell features, and then sanitize.
- Use `shlex.quote()` if you absolutely must build a shell string.
- Validate input with an **allowlist** (what's permitted), not a denylist (what's forbidden) — denylists always miss something.
- For "ping the server" style features, prefer a library (`socket.gethostbyname`, ICMP via raw sockets, an HTTP HEAD) over shelling out.
- Run the web process as a low-privilege user with no access to sensitive paths. Containerize.
