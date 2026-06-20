# 15.4 — Global Dependencies

> Official docs: https://fastapi.tiangolo.com/tutorial/dependencies/global-dependencies/

## What you'll learn

Apply a dependency to **every route** in the app (or in a router) at once,
instead of adding it to each route individually.

---

## What is this — and why does it matter?

### The concept
A **global dependency** is a dependency applied to *every* route in the app (or
in one router) at once, by passing `dependencies=[...]` to `FastAPI(...)` or
`APIRouter(...)` — instead of repeating it on each route.

### The problem it solves
Some rules apply everywhere — every request needs auth, every request gets
logged, every request needs a service token. Adding `Depends(...)` to 50 routes
is repetitive and dangerously easy to forget on a new route (a security hole).
A global dependency enforces it once, on all routes, including ones you add
later.

### When you'd use it in a real app
- A private internal API where *every* route requires a service token.
- App-wide request logging or request-id injection.
- A whole router (e.g. all `/admin/*` routes) that requires admin auth.

### Real-world example
A private internal API where all 50 routes require a service token.
`FastAPI(dependencies=[Depends(verify_service_token)])` enforces it on every
route in one line. When you add route #51 next month, it's automatically
protected too — you can't accidentally ship an unauthenticated endpoint.

---

## Step 1 — Read this first

Open the official **Global Dependencies** page (link above).

Plain summary: pass `dependencies=[...]` to `FastAPI(...)` or `APIRouter(...)`
and that dependency runs for **every** route in that app/router. Useful for
app-wide checks like "every request must have a valid API key."

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI, Header, HTTPException

async def verify_token(x_token: str = Header()):
    if x_token != "secrettoken":
        raise HTTPException(status_code=400, detail="X-Token header invalid")


app = FastAPI(dependencies=[Depends(verify_token)])
# 👈             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
# 👈 runs verify_token for EVERY route in this app — no per-route repetition


@app.get("/")
async def root():
    return {"hello": "world"}      # 👈 no Depends here, but token is still checked


@app.get("/items/")
async def items():
    return [{"item_id": 1}]
```

Now **every** route requires `X-Token: secrettoken`. No route needs to mention
the dependency.

> You can do the same on a single router:
> `APIRouter(dependencies=[Depends(verify_token)])` — applies to that router's
> routes only.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Without the token (every route rejects):**
```bash
curl -i "http://127.0.0.1:8000/"
```
Expected: `422` (required header missing) — even the root route enforces it.

**With the token:**
```bash
curl -i "http://127.0.0.1:8000/" -H "X-Token: secrettoken"
```
Expected: `200` and `{"hello":"world"}`.

```bash
curl -i "http://127.0.0.1:8000/items/" -H "X-Token: secrettoken"
```
Expected: `200` and `[{"item_id":1}]`.

**Wrong token:**
```bash
curl -i "http://127.0.0.1:8000/items/" -H "X-Token: wrong"
```
Expected: `400`.

Notice: both `/` and `/items/` enforced the check with zero duplicated code.

---

## Step 5 — Tiny challenge

Add a second global dependency `verify_key(x_key: str = Header())` (requires
`X-Key: key123`) by adding it to the same `dependencies=[...]` list. Confirm
both headers are now required on every route.

---

## Recap

- `FastAPI(dependencies=[Depends(...)])` runs a dependency for **every** route.
- `APIRouter(dependencies=[...])` does the same for one router's routes.
- Perfect for app-wide or router-wide rules (auth, logging, rate limits).
- No need to repeat `Depends(...)` on each route.

Next: `../15.5-dependencies-with-yield/README.md`
