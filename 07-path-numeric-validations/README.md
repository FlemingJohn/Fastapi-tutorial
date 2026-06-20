# 07 — Path Parameters and Numeric Validations

> Official docs: https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/

## What you'll learn

Add numeric rules to **path** parameters — greater than, less than, etc. — using
`Path(...)`. This is the path-parameter version of the previous chapter's
`Query(...)`.

---

## What is this — and why does it matter?

### The concept
**Numeric validations** are rules on path parameters that are numbers — "must be
greater than 0," "must be ≤ 1000." You add them with `Path(gt=0, le=1000)`.

### The problem it solves
A negative or zero id is meaningless and can trigger weird DB behavior (returning
the wrong row, or all rows). Catching it at the URL level gives a clean `422`
instead of a confusing `500` or — worse — silently wrong data.

### When you'd use it in a real app
- Resource ids: `gt=0` (no negative or zero ids).
- Page numbers: `ge=1` (page 0 makes no sense).
- Years, quantities, prices in the path.

### Real-world example
`/items/-1` should never be a valid request. Without `gt=0`, your code runs
`SELECT * FROM items WHERE id = -1` and returns nothing (or worse, something
unexpected). With `gt=0`, FastAPI rejects it before your code runs.

---

## Step 1 — Read this first

Open the official **Path Parameters and Numeric Validations** page (link above).

Plain summary: just like `Query(...)` adds rules to query params, `Path(...)`
adds rules to path params. The useful ones for numbers are:
`gt` (greater than), `ge` (greater than or equal), `lt` (less than),
`le` (less than or equal).

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 Numeric constraints on a path param

```python
from fastapi import FastAPI, Path   # 👈 import Path for path-param rules

app = FastAPI()


@app.get("/items/{item_id}")
async def read_items(
    item_id: int = Path(title="The ID of the item to get", gt=0, le=1000),
    # 👈          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    # 👈 gt=0  → must be > 0 ;  le=1000 → must be <= 1000
    q: str | None = None,            # 👈 a normal optional query param
):
    results = {"item_id": item_id}
    if q:
        results.update({"q": q})
    return results
```

- `/items/5` → works (`5 > 0` and `5 <= 1000`).
- `/items/0` → `422` (not `> 0`).
- `/items/1001` → `422` (not `<= 1000`).
- `/items/-3` → `422`.

> Why `item_id: int = Path(...)` and not just `item_id: int`? Because once you
> want to add rules, you must use `Path(...)`. A bare type hint can't carry
> constraints.

### 2.2 Mixing a constrained path param with a constrained query param

```python
from fastapi import FastAPI, Path, Query   # 👈 need both


@app.get("/items/{item_id}/price")
async def read_price(
    item_id: int = Path(gt=0),            # 👈 path param, must be > 0
    size: float = Query(gt=0, lt=10.5),   # 👈 query param, 0 < size < 10.5
):
    return {"item_id": item_id, "size": size}
```

- `/items/3/price?size=10.4` → works.
- `/items/3/price?size=10.6` → `422` (size not `< 10.5`).
- `/items/0/price?size=1` → `422` (item_id not `> 0`).

> Use `Path(...)` **only** for parameters that appear in `{...}` in the route.
> For query params use `Query(...)`. Mixing them up is a common mistake — the
> verification for this chapter caught exactly that bug before this file was
> written.

### 2.3 A note on argument order (Python rule)

Python requires arguments **with defaults** to come **after** arguments without
defaults. Both `Path(...)` and `Query(...)` count as defaults, so this order is
fine:

```python
async def f(item_id: int = Path(gt=0), q: str | None = None):
    ...
```

But if you ever want a **required** query param next to a `Path()`, give it
`Query(...)` explicitly (no default) — and put it after the `Path()` ones.
`Query(...)` (three dots) means "required, no default."

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

| URL                                          | Expected                          |
|----------------------------------------------|-----------------------------------|
| http://127.0.0.1:8000/items/5                | `{"item_id": 5}`                 |
| http://127.0.0.1:8000/items/5?q=foo          | `{"item_id": 5, "q": "foo"}`     |
| http://127.0.0.1:8000/items/0                | `422` (gt=0 failed)              |
| http://127.0.0.1:8000/items/1001             | `422` (le=1000 failed)           |
| http://127.0.0.1:8000/items/3/price?size=10.4 | `{"item_id": 3, "size": 10.4}`  |
| http://127.0.0.1:8000/items/3/price?size=10.6 | `422` (lt=10.5 failed)          |

In `/docs`, open `/items/{item_id}` → the `item_id` box shows the numeric limits
(`maximum: 1000`, `exclusiveMinimum: 0`).

---

## Step 5 — Tiny challenge

Make `item_id` accept only values **between 1 and 100 inclusive** by changing
the constraints to `ge=1, le=100`. Confirm `/items/100` works and `/items/101`
returns `422`.

---

## Recap

- `Path(...)` adds rules to path parameters (the `{...}` parts of the route).
- Numeric constraints: `gt`, `ge`, `lt`, `le`.
- Use `Path(...)` for path params and `Query(...)` for query params — don't
  swap them.
- Constraints show up in `/docs` and in validation errors automatically.

Next: `../08-body-fields/README.md`
