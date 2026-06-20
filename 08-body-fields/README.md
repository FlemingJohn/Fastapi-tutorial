# 08 — Body - Fields

> Official docs: https://fastapi.tiangolo.com/tutorial/body-fields/

## What you'll learn

Put validation rules **inside** a Pydantic model (on its fields) using
`Field(...)`. This is the body version of `Query(...)` / `Path(...)`.

---

## What is this — and why does it matter?

### The concept
**Body fields** are validation rules *inside* a Pydantic model — "price must be
> 0," "name max 30 chars." You add them with `Field(gt=0, max_length=30)` on
each field, the body version of `Query(...)` / `Path(...)`.

### The problem it solves
The body can be big and nested — you need rules *per field*, not just on the
whole thing. Without `Field`, you'd hand-write `if item.price <= 0:` checks
everywhere, easy to forget and inconsistent. With it, the rule lives on the
model itself and can never be skipped.

### When you'd use it in a real app
- Prices, quantities, stock: must be positive.
- Names, titles: max length, can't be empty.
- Emails, usernames: format constraints.

### Real-world example
A "create product" body. Price must be positive, name can't be empty, stock
can't be negative. All enforced by `Field(...)` rules on the model — no
hand-written if-checks, and the rules show up in `/docs` so the client knows
them before sending.

---

## Step 1 — Read this first

Open the official **Body - Fields** page (link above).

Plain summary: your request body is a Pydantic model. Each field can have rules
too — just like `Query(max_length=50)`, but inside the model you use
`Field(max_length=50)`. You can also attach a `title` and `description` that
show up in `/docs`.

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 Add Field rules to a model

```python
from fastapi import FastAPI, Path
from pydantic import BaseModel, Field   # 👈 import Field for model-field rules

app = FastAPI()


class Item(BaseModel):
    name: str
    description: str | None = Field(
        default=None,                   # 👈 keep it optional
        title="The description",        # 👈 shows in /docs
        max_length=300,                 # 👈 at most 300 characters
    )
    price: float = Field(
        gt=0,                           # 👈 must be greater than 0
        description="The price must be greater than zero",
    )
    tax: float | None = None
```

What changed vs. chapter 04:
- `description` now has `max_length=300` — longer text is rejected.
- `price` now must be `> 0` — a negative or zero price is rejected.
- `title` and `description` strings appear in the docs UI.

### 2.2 Use the model with a path param

```python
@app.put("/items/{item_id}")
async def update_item(
    item_id: int = Path(gt=0),   # 👈 path param must be > 0
    item: Item = ...,            # 👈 the body model (required — no default)
):
    results = {"item_id": item_id, "item": item}
    return results
```

`item: Item = ...` means "this argument is the body, and it's required." The
`...` (Ellipsis) is Pydantic's way of saying "no default — must be supplied."
(You can also just write `item: Item` — FastAPI treats a model-typed arg as the
body automatically.)

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

```bash
curl -X PUT "http://127.0.0.1:8000/items/3" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5}"
```
Expected: `{"item_id":3,"item":{"name":"Pen","description":null,"price":1.5,"tax":null}}`

**Test the field rules fail correctly:**

Negative price → `422`:
```bash
curl -X PUT "http://127.0.0.1:8000/items/3" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":-1}"
```

Description too long (301 chars) → `422`:
```bash
curl -X PUT "http://127.0.0.1:8000/items/3" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5,\"description\":\"$(python -c 'print("x"*301)')\"}"
```

item_id not > 0 → `422`:
```bash
curl -X PUT "http://127.0.0.1:8000/items/0" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5}"
```

In `/docs`, open the `PUT` route → the `price` field shows
`exclusiveMinimum: 0` and your description text; `description` shows
`maxLength: 300`.

---

## Step 5 — Tiny challenge

Add a `tax: float | None = Field(default=None, ge=0)` so a negative tax is
rejected. Send a body with `"tax": -0.5` and confirm you get `422`.

---

## Recap

- `Field(...)` adds validation rules and docs metadata to a Pydantic model field.
- Same constraints as `Query`/`Path`: `gt`, `ge`, `lt`, `le`, `max_length`, etc.
- `title` and `description` appear in the `/docs` UI.
- `item: Item = ...` marks a required body argument (a bare `item: Item` works
  too).

Next: `../09-body-nested-models/README.md`
