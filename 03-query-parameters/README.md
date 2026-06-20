# 03 — Query Parameters

> Official docs: https://fastapi.tiangolo.com/tutorial/query-params/

## What you'll learn

Read optional values from the part of the URL after `?` (like `?skip=0&limit=10`),
set defaults, mark some as required, and let FastAPI convert types — including
booleans.

---

## What is this — and why does it matter?

### The concept
A **query parameter** is an optional `key=value` pair after the `?` in a URL —
`/items?skip=0&limit=10`. The path says *what*; the query says *how to filter,
sort, or page* it.

### The problem it solves
If you put filters in the path (`/items/skip0/limit10/category-books`), every
new filter needs a new route and URLs get ugly and uncacheable. Query params let
one route (`/items`) handle any combination of filters cleanly, and each
combination gets its own cacheable URL.

### When you'd use it in a real app
- **Pagination:** `?page=2&limit=20` (or `?skip=20`).
- **Search:** `?q=fastapi`.
- **Filtering:** `?category=books&in_stock=true`.
- **Sorting:** `?sort=price&order=desc`.

### Real-world example
An e-commerce product list. The URL is `/products`. The user picks "books,
sorted by price, page 2" → `/products?category=books&sort=price&page=2`. One
route handles every combination without you writing a route per filter.

---

## Step 1 — Read this first

Open the official **Query Parameters** page (link above).

Plain summary: a **query parameter** is a key=value pair after the `?` in a URL,
separated by `&`. Path parameters live *in* the path (`/items/{id}`); query
parameters live *after* the path (`/items/?skip=0&limit=10`). FastAPI tells them
apart by whether the name appears in your route's `{...}`.

---

## Step 2 — Type this

Replace `main.py` with these blocks.

### 2.1 Optional query params with defaults

```python
from fastapi import FastAPI

app = FastAPI()

fake_items_db = [
    {"item_name": "Apple"},
    {"item_name": "Banana"},
    {"item_name": "Cherry"},
]


@app.get("/items/")             # 👈 no {placeholder} → all args are query params
async def read_item(skip: int = 0, limit: int = 10):
    # 👈 both have defaults, so both are OPTIONAL for the caller
    return fake_items_db[skip : skip + limit]   # 👈 slice the list
```

- Visit `/items/` → uses defaults `skip=0, limit=10` → all 3 items.
- Visit `/items/?skip=1&limit=1` → `skip=1, limit=1` → just Banana.
- Visit `/items/?limit=2` → `skip` defaults to 0, `limit=2` → Apple, Banana.

### 2.2 Required query params (no default)

If a parameter has **no default value**, it's required:

```python
@app.get("/items/{item_id}")
async def read_item_id(item_id: str, needy: str):
    # 👈 item_id comes from the path; needy has no default → REQUIRED query param
    return {"item_id": item_id, "needy": needy}
```

- Visit `/items/foo?needy=yes` → works.
- Visit `/items/foo` (no `needy`) → `422` error: "field required".

> Rule: a parameter with `= something` is optional; one without it is required.
> `q: str | None = None` is optional (default `None`). `needy: str` is required.

### 2.3 Mixing path + query params, with a bool

```python
@app.get("/users/{user_id}/items/{item_id}")
async def read_user_item(
    user_id: int,                       # 👈 from path
    item_id: str,                       # 👈 from path
    q: str | None = None,               # 👈 optional query
    short: bool = False,                # 👈 query; bool gets parsed for you
):
    item = {"item_id": item_id, "owner_id": user_id}
    if q:                               # 👈 only add "q" if it was sent
        item.update({"q": q})
    if not short:                       # 👈 if short is False, add a description
        item.update({"description": "A long description"})
    return item
```

Bool accepted values: `true`, `false`, `1`, `0`, `yes`, `no`, `on`, `off`
(case-insensitive). So `?short=true` and `?short=1` both work.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

| URL                                                  | Expected                                          |
|------------------------------------------------------|---------------------------------------------------|
| http://127.0.0.1:8000/items/                         | all 3 items                                       |
| http://127.0.0.1:8000/items/?skip=1&limit=1          | `[{"item_name": "Banana"}]`                       |
| http://127.0.0.1:8000/items/foo?needy=yes            | `{"item_id": "foo", "needy": "yes"}`             |
| http://127.0.0.1:8000/items/foo                      | `422` (needy is required)                         |
| http://127.0.0.1:8000/users/1/items/abc?short=true   | `{"item_id": "abc", "owner_id": 1}`              |
| http://127.0.0.1:8000/users/1/items/abc              | includes `"description": "A long description"`   |

In `/docs`, click `/items/` → "Try it out" → you'll see fill-in boxes for `skip`
and `limit` with their defaults shown.

---

## Step 5 — Tiny challenge

Add an optional `min_price: float = 0.0` query parameter to `/items/` and return
only items whose (imaginary) price is at least that. For now, just return it in
the response so you can confirm it's read:

```python
async def read_item(skip: int = 0, limit: int = 10, min_price: float = 0.0):
    return {"skip": skip, "limit": limit, "min_price": min_price}
```

Visit `/items/?min_price=2.5` and confirm `"min_price": 2.5` appears.

---

## Recap

- Query parameters come after `?`, separated by `&`.
- A parameter **with a default** is optional; **without a default** it's required.
- `str | None = None` is the common pattern for an optional string.
- `bool` parameters accept `true/false/1/0/yes/no/on/off`.
- Path and query params can be mixed freely in the same function.

Next: `../04-request-body/README.md`
