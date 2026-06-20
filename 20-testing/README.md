# 20 — Testing

> Official docs: https://fastapi.tiangolo.com/tutorial/testing/

## What you'll learn

Write automated tests for your API using FastAPI's `TestClient` and `pytest` —
no need to start a real server. Tests call your routes directly and check the
responses.

> Install pytest (not part of `fastapi[standard]`):
> ```bash
> pip install pytest
> ```

---

## What is this — and why does it matter?

### The concept
**Testing** means writing automated checks that call your routes (via
`TestClient`, in-memory — no server needed) and verify the responses with plain
`assert` statements, run by `pytest`.

### The problem it solves
Every code change can break something — and "manually click every route after
each change" is slow, boring, and unreliable (you'll skip it). Tests run in
seconds and catch regressions *before* users do. A failing test pinpoints what
broke and when.

### When you'd use it in a real app
- **Always.** Write tests as you build each feature, not afterward.
- Before every commit / pull request — failing tests block the merge.
- In CI (continuous integration) so broken code never reaches production.

### Real-world example
You change the `create_item` route and accidentally drop the `id` field from
the response. Without tests, a user reports "my new item has no id" three days
later. With tests, `pytest` fails in 2 seconds —
`assert "id" in response.json()` — before you even commit, and you fix it
immediately.

---

## Step 1 — Read this first

Open the official **Testing** page (link above).

Plain summary: `TestClient(app)` wraps your app so you can call it like `client.
get("/path")` and get a real response object — all in-memory, no server running.
You write normal `assert` checks and run them with `pytest`.

---

## Step 2 — Type this

You need **two files**: your app and your test.

### 2.1 `main.py` (the app under test)

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def read_main():
    return {"msg": "Hello World"}
```

### 2.2 `test_main.py` (the tests, next to `main.py`)

```python
from fastapi.testclient import TestClient   # 👈 the in-memory client
from .main import app                       # 👈 import your app
# 👈 if the relative import fails in your setup, use:  from main import app

client = TestClient(app)        # 👈 create the client once


def test_read_main():
    response = client.get("/")              # 👈 call the route, no server needed
    assert response.status_code == 200      # 👈 check the status
    assert response.json() == {"msg": "Hello World"}   # 👈 check the body


def test_read_main_not_found():
    response = client.get("/nonexistent")
    assert response.status_code == 404      # 👈 a missing route returns 404
```

Key points:
- `TestClient(app)` — pass your `app` object. It uses `httpx` under the hood to
  make "requests" without a network.
- Test functions are named `test_...` so pytest finds them automatically.
- Use plain `assert` — pytest gives detailed failure messages for free.
- `response.json()` parses the JSON body; `response.status_code` is the HTTP
  status.

> `TestClient` can test `GET`, `POST` (with `json=...`), headers, etc. — the same
> kwargs you'd use with `httpx`. Example: `client.post("/items/",
> json={"name": "Pen", "price": 5})`.

---

## Step 3 — Run it

In the folder containing both files:

```bash
pytest
```

Expected output:
```
============================= test session starts =============================
collected 2 items

test_main.py::test_read_main PASSED                                  [ 50%]
test_main.py::test_read_main_not_found PASSED                        [100%]

========================= 2 passed in 0.16s =========================
```

> Run a single test: `pytest test_main.py::test_read_main -v`
> See all names: `pytest -v`

---

## Step 4 — Check it

The check **is** the run above — `2 passed` means both assertions held.

To see a failure (useful to learn what it looks like), temporarily break the
expected body:
```python
assert response.json() == {"msg": "Goodbye World"}
```
Run `pytest` again — you'll get a red, detailed diff showing expected vs actual.
Revert the change so it's green again.

---

## Step 5 — Tiny challenge

Add a route to `main.py`:
```python
@app.post("/items/")
async def create_item(name: str):
    return {"name": name, "created": True}
```

Add a test for it:
```python
def test_create_item():
    response = client.post("/items/?name=Pen")
    assert response.status_code == 200
    assert response.json() == {"name": "Pen", "created": True}
```

Run `pytest` and confirm all three tests pass.

---

## Recap

- `TestClient(app)` lets you call your routes in-memory — no server needed.
- Test functions are named `test_...`; run them with `pytest`.
- Use `assert response.status_code == ...` and `assert response.json() == ...`.
- `client.post(..., json=...)` sends a JSON body just like a real client.
- Tests catch regressions: change the code, run `pytest`, see what breaks.

---

## You've reached the end of the core + extras

You now know the full path from "Hello World" to a tested, database-backed,
secure, multi-file FastAPI app. Go back to the root `../README.md` to revisit
any chapter, or start building your own project.
