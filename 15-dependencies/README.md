# 15 — Dependencies (overview)

> Official docs: https://fastapi.tiangolo.com/tutorial/dependencies/

## What you'll learn

Understand FastAPI's **dependency injection** system — a way to share setup
logic (common parameters, database connections, auth checks) across many routes
without repeating yourself.

> This is the **overview** chapter. The hands-on details are in the subchapters
> listed at the bottom.

---

## What is this — and why does it matter?

### The concept
**Dependency injection** (DI) is a system where FastAPI calls helper functions
and hands you their results, instead of you calling them yourself. You write a
small **dependency** function that does shared work and returns a value, then
declare `arg = Depends(my_function)` in your route.

### The problem it solves
The same setup — a DB session, the current user, common query params, a rate
limit check — is needed by many routes. Without DI, you copy-paste that setup
into every route (and inevitably forget it in one). With DI, you write it once
and declare "I need this" — FastAPI handles the rest, consistently.

### When you'd use it in a real app
- DB sessions (open before, close after — see 15.5).
- Auth: "who is the current user?" on every protected route (chapter 16).
- Shared query params (pagination, filters) across many list endpoints.
- Cross-cutting checks: rate limiting, feature flags, API keys.

### Real-world example
20 routes all need the DB session and the current user. Without DI, each
route's first 5 lines are boilerplate. With `db = Depends(get_db)` and
`user = Depends(get_current_user)`, those 5 lines become 2 declarations written
once each — and you can never forget the auth check on a new route.

---

## Step 1 — Read this first

Open the official **Dependencies** page (link above).

Plain summary: **dependency injection** means "let the framework give my
function whatever it needs, instead of fetching it myself." In FastAPI you write
a small function (a **dependency**) that does some work and returns a value.
Then in your route you write `commons = Depends(my_function)` and FastAPI:
1. Calls `my_function` (passing any query/path params it declares).
2. Hands you its return value as `commons`.

The same dependency can be reused by many routes — one place to maintain.

---

## Step 2 — Type this (a first dependency)

Replace `main.py`.

```python
from fastapi import Depends, FastAPI   # 👈 import Depends

app = FastAPI()


async def common_parameters(
    q: str | None = None,              # 👈 a dependency can declare params
    skip: int = 0,                     # 👈 ...just like a route does
    limit: int = 100,
):
    # 👈 this is the "dependency": it does shared work and returns a value
    return {"q": q, "skip": skip, "limit": limit}


@app.get("/items/")
async def read_items(commons: dict = Depends(common_parameters)):
    # 👈 Depends(common_parameters) → FastAPI runs it, gives you the dict
    return {"message": "items", "params": commons}


@app.get("/users/")
async def read_users(commons: dict = Depends(common_parameters)):
    # 👈 SAME dependency reused — no duplicated query-param code
    return {"message": "users", "params": commons}
```

What happens on `GET /items/?q=apple&skip=0&limit=10`:
1. FastAPI sees `Depends(common_parameters)`.
2. It runs `common_parameters(q="apple", skip=0, limit=10)` → returns a dict.
3. It passes that dict to `read_items` as `commons`.
4. The same logic is reused for `/users/` with zero copy-paste.

The query params `q`, `skip`, `limit` also show up in `/docs` for **both**
routes — FastAPI pulled them from the dependency.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

| URL                                          | Expected                                                      |
|----------------------------------------------|---------------------------------------------------------------|
| http://127.0.0.1:8000/items/?q=apple&limit=10 | `{"message":"items","params":{"q":"apple","skip":0,"limit":10}}` |
| http://127.0.0.1:8000/users/?limit=5         | `{"message":"users","params":{"q":null,"skip":0,"limit":5}}`  |

In `/docs`, both `/items/` and `/users/` list `q`, `skip`, and `limit` as
parameters — FastAPI extracted them from the shared dependency.

---

## Step 5 — Tiny challenge

Add a third route `/orders/` that also uses `Depends(common_parameters)` and
returns `{"message": "orders", "params": commons}`. Confirm `/orders/?limit=2`
works with no extra parameter code.

---

## Recap

- A **dependency** is a function that does shared work and returns a value.
- `arg = Depends(dependency)` tells FastAPI to run it and pass the result in.
- Dependencies can themselves declare query/path params — those appear in
  `/docs`.
- Reusing one dependency across routes removes duplication.
- This is the foundation for the subchapters below.

---

## Subchapters

| #    | Title                                          | Link                                                          |
|------|------------------------------------------------|---------------------------------------------------------------|
| 15.1 | Classes as Dependencies                        | ../15.1-classes-as-dependencies/README.md                     |
| 15.2 | Sub-dependencies                               | ../15.2-sub-dependencies/README.md                            |
| 15.3 | Deps in path operation decorators              | ../15.3-dependencies-in-path-operation-decorators/README.md   |
| 15.4 | Global Dependencies                            | ../15.4-global-dependencies/README.md                         |
| 15.5 | Dependencies with yield                        | ../15.5-dependencies-with-yield/README.md                     |

Next: `../15.1-classes-as-dependencies/README.md`
