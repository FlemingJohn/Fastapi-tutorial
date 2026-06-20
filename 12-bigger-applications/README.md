# 12 — Bigger Applications - Multiple Files

> Official docs: https://fastapi.tiangolo.com/tutorial/bigger-applications/

## What you'll learn

Split a growing app into multiple files using `APIRouter`. Each router handles
one area (users, items), and your `main.py` just stitches them together.

---

## What is this — and why does it matter?

### The concept
An **APIRouter** is a mini-app — you attach routes to it (`@router.get(...)`)
the same way as `app`, then pull them into the main app with
`app.include_router(router)`. This lets you split one big `main.py` into one
file per feature area.

### The problem it solves
A 500-line `main.py` is unmaintainable: you can't find anything, git merges
conflict constantly, and related routes scatter. Routers group routes by
feature (users, items, orders) in their own files, so `main.py` stays tiny and
each area is self-contained.

### When you'd use it in a real app
- As soon as your app has more than ~5–10 routes.
- Any time more than one person works on the project (separate files = fewer
  merge conflicts).
- When you want to reuse a set of routes across multiple apps.

### Real-world example
Your items API grows to handle users, orders, and auth too. Each lives in
`routers/users.py`, `routers/items.py`, `routers/orders.py`. Three teammates
work on three files without colliding, and `main.py` stays 10 lines of
`include_router` calls.

---

## Step 1 — Read this first

Open the official **Bigger Applications - Multiple Files** page (link above).

Plain summary: an `APIRouter` is a mini version of `app` — you attach routes to
it the same way (`@router.get(...)`). Later, `app.include_router(router)` pulls
those routes into the main app. This keeps `main.py` tiny and groups related
routes in their own files.

---

## Step 2 — Type this

You'll create **four files** in this layout:

```
my-api/
├── main.py
└── routers/
    ├── __init__.py     ← empty, tells Python "this is a package"
    ├── items.py
    └── users.py
```

### 2.1 Make the `routers` package

Create a folder `routers/` next to `main.py`. Inside it, create an empty file
`__init__.py` (this empty file marks the folder as a Python package so imports
work).

### 2.2 `routers/users.py`

```python
from fastapi import APIRouter            # 👈 import APIRouter (a mini-app)

router = APIRouter(prefix="/users", tags=["users"])
# 👈          ^^^^^^^^^^^^^^   ^^^^^^^^^^^^^^^^
# 👈 prefix → all routes start with /users ; tags → groups them in /docs


@router.get("/")
async def read_users():                  # 👈 this becomes GET /users/
    return [{"username": "Alice"}, {"username": "Bob"}]


@router.get("/{username}")
async def read_user(username: str):      # 👈 this becomes GET /users/{username}
    return {"username": username}
```

> **Why a prefix matters:** without `prefix="/users"`, the second route would be
> `/{username}` — and a request to `/users/` would match it with
> `username="users"`, giving the wrong answer. The prefix prevents that
> collision. (This exact bug was caught while verifying this chapter.)

### 2.3 `routers/items.py`

```python
from fastapi import APIRouter

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/")
async def read_items():                  # 👈 becomes GET /items/
    return [{"name": "Apple"}, {"name": "Banana"}]
```

### 2.4 `main.py` — stitch the routers together

```python
from fastapi import FastAPI

from .routers import items, users         # 👈 import your router modules

app = FastAPI()

app.include_router(users.router)          # 👈 pull in /users/* routes
app.include_router(items.router)          # 👈 pull in /items/* routes
```

> The `from .routers import items, users` uses a **relative import** (the leading
> dot). This works because `main.py` is part of a package. If you run with
> `fastapi dev main.py` from inside the folder and hit an import error, the
> simplest fix is to drop the dot: `from routers import items, users` — and run
> `fastapi dev main.py` from the parent folder. Either is fine; pick one and be
> consistent.

---

## Step 3 — Run it

From the folder that contains `main.py` and `routers/`:

```bash
fastapi dev main.py
```

> If you see `ImportError: attempted relative import with no known parent
> package`, change `from .routers import ...` to `from routers import ...` and
> run from the same folder.

---

## Step 4 — Check it

| URL                                  | Expected                                       |
|--------------------------------------|------------------------------------------------|
| http://127.0.0.1:8000/users/         | `[{"username":"Alice"},{"username":"Bob"}]`    |
| http://127.0.0.1:8000/users/Alice    | `{"username":"Alice"}`                         |
| http://127.0.0.1:8000/items/         | `[{"name":"Apple"},{"name":"Banana"}]`         |

Open **http://127.0.0.1:8000/docs** → routes are now grouped under the **tags**
you set (`users`, `items`), with a heading for each group. That's the `tags=`
argument doing its job.

---

## Step 5 — Tiny challenge

Add a third router `routers/orders.py` with `prefix="/orders"` and a single
`GET /` that returns `[{"order_id": 1}]`. Include it in `main.py`, restart, and
confirm `/orders/` works and shows up as its own group in `/docs`.

---

## Recap

- `APIRouter` is a mini-app; you attach routes with `@router.get(...)` etc.
- `app.include_router(router)` pulls a router's routes into the main app.
- Always give each router a `prefix` so its routes don't collide with others.
- `tags=[...]` groups routes in the `/docs` UI by area.
- Keep `main.py` for setup; put route logic in `routers/` files.

Next: `../13-form-data/README.md`
