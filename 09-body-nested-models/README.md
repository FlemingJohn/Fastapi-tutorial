# 09 — Body - Nested Models

> Official docs: https://fastapi.tiangolo.com/tutorial/body-nested-models/

## What you'll learn

Build JSON shapes that go deep: a model that contains another model, lists of
strings, and even a top-level list of models. FastAPI validates every level.

---

## What is this — and why does it matter?

### The concept
**Nested models** are Pydantic models inside other Pydantic models — an `Item`
contains an `Image`, or a list of `Image`s. You can nest as deep as the data
actually goes.

### The problem it solves
Real data is nested, not flat. A product has images, each image has a URL and
alt text. A flat model can't represent that cleanly. Nesting lets you describe
the real shape and validate the *whole tree* — FastAPI points errors at the
exact nested field that's wrong.

### When you'd use it in a real app
- Orders with line items: `{customer: {...}, items: [{...}, {...}]}`.
- Posts with comments and authors.
- Users with addresses, each address with multiple fields.

### Real-world example
A "create order" body: `{customer: {...}, items: [{...}, {...}], shipping:
{...}}`. Each level is a model. If the client forgets `items[1].price`, FastAPI
returns `422` pointing at `body → items → 1 → price` — not a vague "something's
wrong." You couldn't do that with a flat dict.

---

## Step 1 — Read this first

Open the official **Body - Nested Models** page (link above).

Plain summary: Pydantic fields can be **any type**, including other Pydantic
models, `list[...]`, and `dict[...]`. Nest them as deep as you like — FastAPI
validates the whole tree and gives precise errors pointing to the exact field
that failed.

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 A model inside a model

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class Image(BaseModel):          # 👈 a small model used inside another
    url: str
    name: str


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None
    tags: list[str] = []         # 👈 list of strings, defaults to empty list
    image: Image | None = None   # 👈 a NESTED model (optional)


@app.post("/items/")
async def create_item(item: Item):
    return item
```

Valid body:
```json
{
  "name": "Pen",
  "price": 1.5,
  "tags": ["office", "writing"],
  "image": {"url": "http://x/img.png", "name": "Pen photo"}
}
```

FastAPI checks `image.url` is a str, `image.name` is a str, every entry in
`tags` is a str — all the way down.

### 2.2 A list of models as the whole body

The body doesn't have to be a single object — it can be a list of models:

```python
@app.post("/images/multiple/")
async def create_multiple_images(images: list[Image]):
    # 👈 the function arg type is list[Image] → body is a JSON array
    return images
```

Valid body:
```json
[
  {"url": "http://a", "name": "a"},
  {"url": "http://b", "name": "b"}
]
```

### 2.3 (Optional) Dicts with arbitrary keys

You can also accept a dict with unknown keys:

```python
from pydantic import BaseModel


class WeightEntry(BaseModel):
    weight: float


@app.post("/weights/")
async def create_weights(weights: dict[str, WeightEntry]):
    return weights
```

Body:
```json
{"item1": {"weight": 1.5}, "item2": {"weight": 2.0}}
```

> Skip 2.3 if you want to keep `main.py` short — it's just to show dicts work
> too.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Nested model works:**
```bash
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5,\"tags\":[\"office\",\"writing\"],\"image\":{\"url\":\"http://x\",\"name\":\"img1\"}}"
```
Expected response includes:
```json
"image":{"url":"http://x","name":"img1"},"tags":["office","writing"]
```

**Nested validation catches a missing nested field:**
```bash
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5,\"image\":{\"url\":\"http://x\"}}"
```
Expected: `422` — the error message points to `body -> image -> name` (the exact
nested field that's missing).

**List of models works:**
```bash
curl -X POST "http://127.0.0.1:8000/images/multiple/" \
  -H "Content-Type: application/json" \
  -d "[{\"url\":\"http://a\",\"name\":\"a\"},{\"url\":\"http://b\",\"name\":\"b\"}]"
```
Expected: the same two-element array echoed back.

In `/docs`, open `POST /items/` → the schema shows `Item` with a nested `Image`
object you can expand by clicking it.

---

## Step 5 — Tiny challenge

Add `images: list[Image] = []` to `Item` (a list of nested images, not just one).
Send a body with two images and confirm both come back.

---

## Recap

- Pydantic fields can be other models, `list[...]`, or `dict[...]` — nest freely.
- A function arg of type `list[Model]` makes the **whole body** a JSON array.
- Validation goes all the way down; errors point to the exact nested field.
- `/docs` renders nested schemas as expandable objects.

Next: `../10-handling-errors/README.md`
