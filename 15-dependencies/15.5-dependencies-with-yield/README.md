# 15.5 — Dependencies with yield

> Official docs: https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/

## What you'll learn

Run **cleanup code** after a request finishes — close a database connection,
release a resource — by using `yield` instead of `return` in a dependency.

---

## What is this — and why does it matter?

### The concept
A **yield dependency** uses `yield` instead of `return`: it gives a value to the
route, then *pauses*; after the route finishes, the code **after** `yield` runs.
That's where you put cleanup (close the connection, roll back on error).

### The problem it solves
Resources need closing — DB connections, file handles, transactions. With a
plain `return`, you'd open and close in the same function (closing *before* the
route uses the resource). With `yield`, the order is: setup → route runs →
cleanup — exactly the lifecycle a resource needs. Wrap `yield` in `try/except`
and you can even roll back a transaction if the route raised an error.

### When you'd use it in a real app
- **DB sessions** — the #1 use: open a session, yield it, close it after.
- Transactions: commit on success, roll back if the route raised.
- Any resource with a lifecycle: opened files, network connections, locks.

### Real-world example
A DB session. `get_db` opens a connection, yields it to the route, and closes
it after the route returns — even if the route raised an exception. Wrap the
`yield` in `try/except` and on error you roll back the transaction instead of
leaving it half-done. One pattern, used on every DB-backed route in the app.

---

## Step 1 — Read this first

Open the official **Dependencies with yield** page (link above).

Plain summary: a normal dependency `return`s a value and that's the end. A
`yield` dependency gives a value to the route, then **pauses**; after the route
finishes, the code **after** `yield` runs. That's where you put cleanup
(close the DB, roll back on error, etc.).

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI

app = FastAPI()

_log = []


def get_db():
    _log.append("opening connection")
    yield {"connection": "live"}    # 👈 this dict is handed to the route, then pause
    # 👈 --- route runs here ---
    _log.append("closing connection")  # 👈 cleanup runs AFTER the route returns


@app.get("/db/")
async def read_db(db=Depends(get_db)):
    # 👈 db is the yielded value {"connection": "live"}
    return {"db": db, "log_so_far": list(_log)}


@app.get("/db-log/")
async def db_log():
    return {"full_log": list(_log)}   # 👈 shows cleanup ran
```

What happens on `GET /db/`:
1. `get_db` logs "opening connection".
2. It `yield`s the dict → `read_db` runs, sees "opening" but not "closing" yet.
3. After `read_db` returns, `get_db` resumes and logs "closing connection".

So `/db/` shows the connection open but cleanup not yet done; `/db-log/` (called
after) shows both — proof the cleanup ran.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

First, hit the DB route:
```bash
curl "http://127.0.0.1:8000/db/"
```
Expected:
```json
{"db":{"connection":"live"},"log_so_far":["opening connection"]}
```
("closing connection" is NOT here yet — the route sees the state before cleanup.)

Now check the full log:
```bash
curl "http://127.0.0.1:8000/db-log/"
```
Expected:
```json
{"full_log":["opening connection","closing connection"]}
```
The cleanup line appeared — proof the code after `yield` ran after the request.

---

## Step 5 — Tiny challenge

Make `get_db` raise an exception if the route asked for a bad query, and add a
`try/except` **around** the `yield` to log that the rollback happened:

```python
def get_db():
    _log.append("open")
    try:
        yield {"connection": "live"}
    except Exception:
        _log.append("rolling back")
        raise
    finally:
        _log.append("close")
```

Add a route that raises `HTTPException(400)`, call it, then check `/db-log/` to
confirm "rolling back" appears in the log.

---

## Recap

- A `yield` dependency gives a value to the route, then runs cleanup afterward.
- Put setup **before** `yield` and cleanup **after** `yield`.
- Wrap `yield` in `try/except` to react to errors from the route (e.g. rollback).
- This is the standard pattern for database sessions and other resources.

Next: `../../16-security/README.md`
