# 06 — Query Parameters and String Validations

> Official docs: https://fastapi.tiangolo.com/tutorial/query-params-str-validations/

## What you'll learn

Add rules to query parameters — maximum length, minimum length, regex matching —
and accept a query param more than once (a list of values).

---

## What is this — and why does it matter?

### The concept
**String validations** are rules on query string values — "at most 50
characters," "must match this regex." You add them with `Query(max_length=50,
pattern=...)`, like server-side form validation.

### The problem it solves
Garbage in → garbage out. If a client sends `?q=` with 10,000 characters, your
search query crawls or your DB index is useless. Validating at the edge rejects
bad input *early* with a clear `422` error, before your code or DB ever sees it.

### When you'd use it in a real app
- Search boxes: cap length, restrict to allowed characters.
- Sort/filter params: only accept known values (`sort` must be `price` or `date`).
- Any user-controlled string that feeds a query.

### Real-world example
A search box accepts `?q=`. Without validation, a malicious user sends a 1MB
string that slows your DB. With `Query(max_length=100)`, FastAPI rejects it
instantly with a message — your server never runs the expensive query.

---

## Step 1 — Read this first

Open the official **Query Parameters and String Validations** page (link above).

Plain summary: plain type hints (`q: str | None = None`) give you a value but no
rules. To add rules, swap the default for `Query(...)`, where you can pass
`max_length`, `min_length`, `pattern` (a regex), and more.

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 Add a max length

```python
from fastapi import FastAPI, Query   # 👈 import Query for extra rules

app = FastAPI()


@app.get("/items/")
async def read_items(
    q: str | None = Query(default=None, max_length=50),
    # 👈                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    # 👈 default=None keeps it optional; max_length=50 rejects > 50 chars
):
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results
```

Now `/items/?q=` + 60 characters returns a `422` error mentioning
`max_length`. `/items/?q=hello` still works.

### 2.2 Multiple rules + a regex (pattern)

```python
@app.get("/items-strict/")
async def read_items_strict(
    q: str | None = Query(
        default=None,
        min_length=3,                 # 👈 at least 3 characters
        max_length=50,                # 👈 at most 50
        pattern="^fixedquery$",       # 👈 must match this regex exactly
    ),
):
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results.update({"q": q})
    return results
```

- `/items-strict/?q=fixedquery` → works (matches the regex and length).
- `/items-strict/?q=other` → `422` (doesn't match `^fixedquery$`).
- `/items-strict/?q=ab` → `422` (shorter than `min_length=3`).

> `pattern` takes a **regex**. `^` means start, `$` means end, so
> `^fixedquery$` means "exactly the word fixedquery, nothing else".

### 2.3 A query parameter that repeats (a list)

```python
@app.get("/items-list/")
async def read_items_list(
    q: list[str] | None = Query(default=None),
    # 👈 list[str] means "this query param can appear many times"
):
    return {"q": q}
```

Visit `/items-list/?q=a&q=b&q=c` → `{"q": ["a", "b", "c"]}`.
Each `q=` adds one entry to the list.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

| URL                                                | Expected                                  |
|----------------------------------------------------|-------------------------------------------|
| http://127.0.0.1:8000/items/                       | `{"items": [...]}` (no q)                |
| http://127.0.0.1:8000/items/?q=hello               | includes `"q": "hello"`                  |
| http://127.0.0.1:8000/items/?q=...(51 chars)       | `422` — max_length exceeded              |
| http://127.0.0.1:8000/items-strict/?q=fixedquery   | works                                    |
| http://127.0.0.1:8000/items-strict/?q=other        | `422` — regex mismatch                   |
| http://127.0.0.1:8000/items-list/?q=a&q=b&q=c      | `{"q": ["a", "b", "c"]}`                 |

In `/docs`, open `/items-strict/` → the `q` box shows the rules
(`minLength: 3`, `maxLength: 50`, `pattern: ^fixedquery$`) right in the UI.

---

## Step 5 — Tiny challenge

Make `q` **required** and bounded: at least 3 chars, at most 10. Hint — drop the
`| None` and the `default=None`:

```python
q: str = Query(min_length=3, max_length=10)
```

Confirm `/items/` with no `q` now returns `422` ("field required"), and
`/items/?q=hi` returns `422` (too short).

---

## Recap

- `Query(...)` replaces the default value when you need validation rules.
- `max_length`, `min_length`, `pattern` (regex) constrain strings.
- `list[str]` lets a query param repeat into a list of values.
- All these rules show up automatically in `/docs`.

Next: `../07-path-numeric-validations/README.md`
