# 02 — Path Parameters

> Official docs: https://fastapi.tiangolo.com/tutorial/path-params/

## What you'll learn

Read values out of the URL path (like `5` in `/items/5`), give them types so
they get validated, and accept whole file paths in the URL.

---

## What is this — and why does it matter?

### The concept
A **path parameter** is a value baked into the URL itself — the `5` in
`/items/5`. You write `{item_id}` in the route and FastAPI pulls the value out
of the URL and hands it to your function.

### The problem it solves
The URL is *how the web identifies which thing you want*. If item 5 lives at
`/items/5`, that URL **is** item 5 — bookmarkable, cacheable, and shareable.
Putting the id in the path (not the query string) follows the REST convention
and lets browsers/CDNs cache each item separately.

### When you'd use it in a real app
- Fetching/updating/deleting one specific resource: `/users/john`, `/orders/42`.
- Slugs in blogs: `/posts/how-to-use-fastapi`.
- Anything where the URL points at *a single, specific thing*.

### Real-world example
A user clicks "edit order #42" in your dashboard. The frontend navigates to
`/orders/42` — your route reads `order_id=42` from the path and loads that one
order. The id is part of *which resource the URL identifies*, not a filter.

---

## Step 1 — Read this first

Open the official **Path Parameters** page (link above).

Plain summary: a **path parameter** is a value baked into the URL, written in
curly braces: `{item_id}`. FastAPI grabs it from the URL and passes it to your
function as an argument. Adding a type hint (`item_id: int`) makes FastAPI check
the value and convert it before your function runs.

---

## Step 2 — Type this

Open `main.py` and replace its contents with the snippets below, one block at a
time.

### 2.1 A typed path parameter

```python
from fastapi import FastAPI   # 👈 import the framework

app = FastAPI()               # 👈 create the app


@app.get("/items/{item_id}")  # 👈 {item_id} is a placeholder in the URL
async def get_item(item_id: int):
    # 👈 the placeholder name MUST match the function argument name
    # 👈 int type → FastAPI converts "5" to 5, and rejects "abc"
    return {"item_id": item_id}
```

> Visit `/items/42` → `{"item_id": 42}`. Visit `/items/foo` → a `422` error
> saying `item_id` is not a valid integer. That validation is automatic.

### 2.2 Route order matters

FastAPI matches routes **top to bottom**. Put the more specific one first:

```python
@app.get("/users/me")        # 👈 fixed path — must come BEFORE the {id} route
async def read_user_me():
    return {"user_id": "the current user"}


@app.get("/users/{id}")      # 👈 if this came first, "/users/me" would match it
async def read_user(id: int):
    return {"user_id": id}
```

Why order matters: if `/users/{id}` were first, a request to `/users/me` would
try to turn `"me"` into an `int` and fail. By listing `/users/me` first, that
exact path is matched before the wildcard.

### 2.3 Predefined values with Enum

When a path parameter can only be one of a few values, use an `Enum`:

```python
from enum import Enum         # 👈 Python's built-in enum module


class ModelName(str, Enum):   # 👈 str + Enum lets the values be strings
    alexnet = "alexnet"       # 👈 a fixed set of allowed values
    resnet = "resnet"
    lenet = "lenet"


@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):  # 👈 type is the Enum class
    return {"model_name": model_name, "message": "Have some residuals"}
```

Visit `/models/alexnet` → works. Visit `/models/unknown` → `422` error listing
the allowed values. FastAPI also documents the allowed values in `/docs`.

### 2.4 A whole file path in the URL

Add `:path` to accept slashes inside the value:

```python
@app.get("/files/{file_path:path}")
# 👈                          ^^^^^ :path lets the value contain "/"
async def read_file(file_path: str):
    return {"file_path": file_path}
```

Visit `/files/some/dir/file.txt` → `{"file_path": "some/dir/file.txt"}`.
Without `:path`, the slashes would break the route into segments it can't match.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

The server reloads automatically when you save `main.py`.

---

## Step 4 — Check it

Open these in your browser (or `/docs`):

| URL                                | Expected JSON                                    |
|------------------------------------|--------------------------------------------------|
| http://127.0.0.1:8000/items/42     | `{"item_id": 42}`                                |
| http://127.0.0.1:8000/items/foo    | `422` error (not an integer)                     |
| http://127.0.0.1:8000/users/me     | `{"user_id": "the current user"}`                |
| http://127.0.0.1:8000/users/7      | `{"user_id": 7}`                                 |
| http://127.0.0.1:8000/models/alexnet | `{"model_name": "alexnet", "message": ...}`    |
| http://127.0.0.1:8000/files/a/b.txt | `{"file_path": "a/b.txt"}`                      |

Also open **http://127.0.0.1:8000/docs** — notice the `/models/{model_name}`
route shows the three allowed enum values.

---

## Step 5 — Tiny challenge

Change `get_item` so it also returns the **doubled** id:

```python
return {"item_id": item_id, "doubled": item_id * 2}
```

Visit `/items/21` and confirm you see `{"item_id": 21, "doubled": 42}`.

---

## Recap

- Path parameters use `{name}` in the route and a matching function argument.
- A type hint (`int`, an `Enum`, etc.) gives you free validation and conversion.
- **Route order matters** — list fixed paths (`/users/me`) before wildcard ones
  (`/users/{id}`).
- `{file_path:path}` lets a single parameter contain slashes.

Next: `../03-query-parameters/README.md`
