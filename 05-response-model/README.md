# 05 — Response Model

> Official docs: https://fastapi.tiangolo.com/tutorial/response-model/

## What you'll learn

Control exactly which fields go out in your JSON response, even when your
function returns more than that. This is how you avoid leaking secrets (like a
password) into responses.

---

## What is this — and why does it matter?

### The concept
A **response model** is a declaration of the *exact shape* of your JSON output,
set with `response_model=SomeModel`. It's separate from what your function
internally returns — FastAPI filters and converts to match it.

### The problem it solves
Your function often holds more than the client should see — a hashed password,
an internal flag, a DB column, a secret. Without a response model, you'd
accidentally return the whole object and leak secrets. With it, only the
declared fields go out, no matter what you return.

### When you'd use it in a real app
- Any route returning user data (strip the password / password hash).
- Any time your internal DB model has fields the API client shouldn't see.
- When you want `/docs` to show a clean, accurate response schema.

### Real-world example
A `/users/me` endpoint loads the full user — including `hashed_password` — from
the DB. `response_model=UserPublic` (which has no `password` field) strips it
automatically. One decorator argument prevents a password leak that would
otherwise be a serious security incident.

---

## Step 1 — Read this first

Open the official **Response Model - Return Type** page (link above).

Plain summary: so far your function returned whatever it returned, and FastAPI
sent it all. With `response_model=SomeModel` you declare **the shape of the
output**. FastAPI then filters everything else out, converts types, and
documents the output in `/docs` — separate from the input model.

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 A simple response_model

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None


@app.post("/items/", response_model=Item)
# 👈                          ^^^^^^^^^^^^ declares the OUTPUT shape
async def create_item(item: Item):
    return item   # 👈 whatever you return is filtered/converted to an Item
```

`response_model=Item` means: "no matter what this function returns, only fields
in `Item` go out, and they must match those types."

### 2.2 Returning a dict is fine too

```python
@app.get("/items/{item_id}", response_model=Item)
async def read_item(item_id: int):
    return {"name": "Pen", "price": item_id, "tax": 0.1}
    # 👈 a plain dict — response_model converts & filters it into Item shape
```

You can return a dict, a model, or anything Pydantic can convert. The
`response_model` is the guarantee about what the client receives.

### 2.3 The classic use case: strip a password

Define an input model that **includes** the password and a public output model
that **excludes** it:

```python
class UserPublic(BaseModel):      # 👈 what we're willing to send back
    username: str
    email: str


class UserInDB(UserPublic):       # 👈 adds a secret field for internal use
    password: str


@app.post("/users/", response_model=UserPublic)
# 👈                          ^^^^^^^^^^^^^^ output is UserPublic (no password)
async def create_user(user: UserInDB):
    # 👈 we receive the full user WITH password, but...
    return user
    # 👈 ...response_model=UserPublic strips "password" from the response
```

Even though `user` has a `.password`, the client only sees `username` and
`email`. This is the safe pattern for any sensitive field.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Test the password gets stripped (the key demo):**

Via curl:
```bash
curl -X POST "http://127.0.0.1:8000/users/" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"john\",\"email\":\"john@example.com\",\"password\":\"secret\"}"
```
Expected:
```json
{"username":"john","email":"john@example.com"}
```
Notice: **no `password`** in the output, even though you sent one and the
function received it.

**Test the items route:**
```bash
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":1.5,\"tax\":0.1}"
```
Expected: `{"name":"Pen","description":null,"price":1.5,"tax":0.1}`

**In `/docs`:** open http://127.0.0.1:8000/docs → each route now shows **two**
schemas: the request body and the response. The `/users/` response schema lists
only `username` and `email`.

---

## Step 5 — Tiny challenge

Add an extra field to your returned object that is **not** in the response model,
and confirm it gets dropped. Edit `read_item`:

```python
async def read_item(item_id: int):
    return {"name": "Pen", "price": item_id, "tax": 0.1, "secret": "shh"}
```

Visit `/items/5` and confirm the JSON has **no** `"secret"` key —
`response_model=Item` removed it.

---

## Recap

- `response_model=SomeModel` declares the **output** shape, separate from input.
- FastAPI filters out any field not in the response model (great for secrets).
- You can return a dict, a model, or any convertible object — it's still filtered.
- `/docs` shows separate request and response schemas when you use
  `response_model`.

Next: `../06-query-string-validations/README.md`
