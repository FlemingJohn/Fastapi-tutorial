# 04 — Request Body

> Official docs: https://fastapi.tiangolo.com/tutorial/body/

## What you'll learn

Receive JSON in a request (not just URL values) using a **Pydantic model**.
FastAPI validates the JSON, converts it to a Python object, and gives you
clear errors when the data is wrong.

---

## What is this — and why does it matter?

### The concept
A **request body** is the JSON a client *sends* to your API (with `POST` or
`PUT`), described by a **Pydantic model** — a class with typed fields. FastAPI
reads the JSON, checks every field's type, and hands you a clean object.

### The problem it solves
Query strings can't carry big or nested data (URLs have length limits, no
nesting). For "create an item with a name, price, description, and a list of
tags," you need a body. Without Pydantic, you'd hand-parse JSON and write
if-checks for every field. With it, one model gives you validation, conversion,
and clear errors for free.

### When you'd use it in a real app
- **Creating** a resource: `POST /items` with the new item's data.
- **Updating** a resource: `PUT /items/5` with the changed fields.
- Any time the client sends more than a few simple values, or nested data.

### Real-world example
A "new product" form sends `{name, price, description, tags: [...], images:
[...]}`. That's nested and too big for a URL. It goes in the body, validated by
a Pydantic model — if `price` is missing or `tags` isn't a list, the client
gets a precise `422` error pointing at the exact field, not a vague crash.

---

## Step 1 — Read this first

Open the official **Request Body** page (link above).

Plain summary: a **request body** is the JSON a client sends (with `POST` or
`PUT`). To receive it, you declare a Pydantic model (a class with typed fields)
and use it as a function argument. FastAPI reads the JSON, checks each field's
type, and hands you a clean object.

> **Pydantic** is the library FastAPI uses for data models. You `from pydantic
> import BaseModel` and make a subclass with type-hinted fields.

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 Define a model

```python
from fastapi import FastAPI
from pydantic import BaseModel   # 👈 import the base class for models

app = FastAPI()


class Item(BaseModel):           # 👈 a Pydantic model = the shape of the JSON
    name: str                    # 👈 required field, must be a string
    description: str | None = None  # 👈 optional (defaults to None)
    price: float                 # 👈 required, must be a number
    tax: float | None = None     # 👈 optional
```

Think of this class as a contract: "any JSON sent here must have `name` and
`price`; it may have `description` and `tax`."

### 2.2 Receive it in a POST route

```python
@app.post("/items/")             # 👈 POST, not GET — bodies come with POST/PUT
async def create_item(item: Item):
    # 👈 item is already a Item object, validated and converted
    return item                  # 👈 returning the model → JSON again automatically
```

If the client sends `{"name": "Pen", "price": 1.5}`, FastAPI:
1. Reads the JSON body.
2. Checks `name` is a str, `price` is a float — both present. ✅
3. Fills `description` and `tax` with `None` (their defaults).
4. Hands you an `Item(name="Pen", price=1.5)` object.

If the client omits `price`, FastAPI returns `422` with a clear message.

### 2.3 Mix body, path, and query params

```python
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item, q: str | None = None):
    # 👈 item_id → path, item → body (it's a Pydantic model), q → query
    result = {"item_id": item_id, **item.model_dump()}
    # 👈 .model_dump() turns the Item back into a dict (Pydantic v2)
    if q:                                   # 👈 only add q if it was sent
        result.update({"q": q})
    return result
```

FastAPI knows where to read each argument from:
- `item_id` appears in `{item_id}` → from the path.
- `item` is a **Pydantic model** → from the JSON body.
- `q` is a scalar with a default → from the query string.

> `model_dump()` is the Pydantic v2 way to turn a model into a dict. (In v1 it
> was `.dict()`.)

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

This is a `POST`/`PUT`, so the browser address bar won't work well. Use `/docs`
or `curl`.

**Via `/docs` (easiest):**
1. Open http://127.0.0.1:8000/docs
2. Click `POST /items/` → **Try it out**
3. Edit the request body:
   ```json
   {
     "name": "Pen",
     "price": 1.5
   }
   ```
4. Click **Execute** → response:
   ```json
   {"name": "Pen", "description": null, "price": 1.5, "tax": null}
   ```

**Via curl:**
```bash
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5}"
```
Expected: `{"name":"Pen","description":null,"price":1.5,"tax":null}`

**Test the validation:** send bad data and watch the error:
```bash
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\"}"
```
Expected: `422` with a message saying `price` is a required field.

**Test the PUT mix:**
```bash
curl -X PUT "http://127.0.0.1:8000/items/3?q=hello" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5}"
```
Expected: `{"item_id":3,"name":"Pen","description":null,"price":1.5,"tax":null,"q":"hello"}`

---

## Step 5 — Tiny challenge

Add a `tax` value in your POST body and compute the price-with-tax in the
response. Edit `create_item`:

```python
async def create_item(item: Item):
    price_with_tax = item.price + (item.tax or 0)   # 👈 treat None tax as 0
    return {"name": item.name, "price_with_tax": price_with_tax}
```

Send `{"name":"Pen","price":1.5,"tax":0.2}` and confirm you get
`{"name":"Pen","price_with_tax":1.7}`.

---

## Recap

- A **Pydantic model** (subclass of `BaseModel`) describes the JSON body's shape.
- A model-typed function argument is read from the **request body**.
- Required fields (no default) must be present or you get a `422` error.
- FastAPI auto-detects whether each argument comes from path, body, or query.
- `model.dump()` converts a model back to a dict (Pydantic v2).

Next: `../05-response-model/README.md`
