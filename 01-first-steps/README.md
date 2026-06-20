# 01 — First Steps

> Official docs: https://fastapi.tiangolo.com/tutorial/first-steps/

## What you'll learn

Create a tiny FastAPI app with two routes, run it, and see live JSON in your
browser. This is the "Hello World" of FastAPI.

---

## What is this — and why does it matter?

### The concept
A **route** is a URL path (like `/`) combined with an HTTP method (`GET`, `POST`)
mapped to a Python function. When a client hits that URL, FastAPI runs your
function and turns whatever you `return` into JSON automatically.

### The problem it solves
Without a framework, exposing Python code to the web means writing a raw HTTP
server, parsing requests, and serializing responses by hand — hundreds of lines
before any real logic. FastAPI does all of that from one decorator (`@app.get`).

### When you'd use it in a real app
- A React/Vue frontend needs to load data from your Python backend.
- A mobile app calls your server to log in and fetch content.
- Another service (or a scheduled job) pulls data from your API.

### Real-world example
A product page needs a list of items. Instead of hand-writing a server, you add
`@app.get("/items")` returning a list of dicts. The frontend does
`fetch("/items")` and gets JSON. One function = one working URL.

---

## Step 1 — Read this first

Open the official **First Steps** page (link above). It walks through the same
smallest example you'll build here.

Plain summary: FastAPI is a Python object you decorate with routes. A **route**
is a URL path (`/`, `/items/5`) combined with an HTTP method (`GET`, `POST`).
When someone visits that URL, FastAPI runs your function and returns its result
as JSON automatically.

---

## Step 2 — Type this

Create a file called `main.py` in your project folder. Type these lines:

```python
from fastapi import FastAPI   # 👈 import the framework

app = FastAPI()               # 👈 create the app object (used by every route)


@app.get("/")                 # 👈 a GET route at the root URL "/"
def read_root():              # 👈 the function FastAPI runs when "/" is hit
    return {"Hello": "World"} # 👈 a dict → FastAPI turns it into JSON automatically


@app.get("/items/{item_id}")  # 👈 a route with a placeholder in the URL
def read_item(item_id: int, q: str | None = None):
    # 👈 item_id must be an int; q is an optional string (defaults to None)
    return {"item_id": item_id, "q": q}
```

Key points while you type:

- `app = FastAPI()` — you create this **once**. All routes hang off it.
- `@app.get("/")` — the `@` is a **decorator**. It attaches your function to
  that URL + method. `@app.get` = HTTP GET. Later you'll see `@app.post`, etc.
- `item_id: int` — the type hint makes FastAPI **validate** the input. If a user
  visits `/items/abc`, they get a clear error instead of a crash.
- `str | None = None` — this means "a string, or `None`, and if omitted use
  `None`". So `q` is **optional**.
- Returning a `dict` → FastAPI converts it to JSON for you. No manual
  `json.dumps` needed.

---

## Step 3 — Run it

In your terminal (with the venv active, in the same folder as `main.py`):

```bash
fastapi dev main.py
```

Expected output (key lines):

```
FastAPI CLI - Development mode
Serving at: http://127.0.0.1:8000
API docs: http://127.0.0.1:8000/docs
Application startup complete.
```

The server is now running. Leave this terminal open. (Press `Ctrl+C` to stop it
later.)

> `fastapi dev` auto-reloads when you edit `main.py`. That's why it's called
> "dev" mode.

---

## Step 4 — Check it

Open these in your browser:

1. **http://127.0.0.1:8000/** — you should see:
   ```json
   {"Hello": "World"}
   ```

2. **http://127.0.0.1:8000/items/5?q=apple** — you should see:
   ```json
   {"item_id": 5, "q": "apple"}
   ```

3. **http://127.0.0.1:8000/items/5** — `q` omitted, so:
   ```json
   {"item_id": 5, "q": null}
   ```

4. **http://127.0.0.1:8000/items/abc** — `abc` is not an `int`, so FastAPI
   returns a `422` error with a helpful message. This is automatic validation.

5. **http://127.0.0.1:8000/docs** — the Swagger UI. Click a route →
   **Try it out** → **Execute** → see the response live. This docs page is
   generated for free from your code.

---

## Step 5 — Tiny challenge

Add a third route:

```python
@app.get("/about")
def about():
    return {"name": "My first API"}
```

Save the file (the dev server reloads on its own), then visit
**http://127.0.0.1:8000/about**. Confirm you see your name string.

---

## Recap

- `app = FastAPI()` creates the application; routes attach to it with decorators
  like `@app.get(...)`.
- Type hints (`item_id: int`) give you **automatic validation** and clear errors.
- Returning a dict becomes JSON automatically.
- `fastapi dev main.py` runs the server with auto-reload.
- `/docs` gives you a free interactive API explorer.

Next: `../02-path-parameters/README.md`
