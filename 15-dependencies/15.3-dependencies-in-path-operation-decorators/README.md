# 15.3 — Dependencies in path operation decorators

> Official docs: https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-in-path-operation-decorators/

## What you'll learn

Run a dependency for its **side effects** (like checking a header) without using
its return value in your route.

---

## What is this — and why does it matter?

### The concept
A **decorator-only dependency** is a dependency you run for its *side effects*
(a check, a header requirement) without using its return value. You add it to
the route's `dependencies=[Depends(...)]` list instead of as a function
argument.

### The problem it solves
Some dependencies exist to enforce a rule — "must have a valid API key," "must
be an admin" — not to provide data. Adding them as function arguments would
clutter the signature with unused variables (`_: None = Depends(...)`). The
`dependencies=[...]` list runs the check but keeps the function signature clean
and focused on what it actually uses.

### When you'd use it in a real app
- Auth checks: "this route requires a valid `X-Token` header."
- Rate limiting: "count this request against the user's quota."
- Request logging that doesn't need to pass anything to the route.

### Real-world example
Every route in an admin panel must check `X-Admin-Token`. You add
`dependencies=[Depends(verify_admin)]` to each route. The function signatures
stay clean — they take their real arguments (`item_id`, `item`), not a useless
`admin_token` param they'd ignore. The check still runs on every call.

---

## Step 1 — Read this first

Open the official **Dependencies in path operation decorators** page (link
above).

Plain summary: sometimes you run a dependency only to enforce a rule — e.g.
"reject requests without a valid `X-Token` header" — and you don't care about
its return value. Add it to the route's `dependencies=[...]` list instead of as
a function argument. FastAPI still runs it, but doesn't pass anything to your
function.

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI, Header, HTTPException

app = FastAPI()


def verify_token(x_token: str = Header()):
    # 👈 a required header (no default) → missing it is a 422 error
    if x_token != "secrettoken":
        raise HTTPException(status_code=400, detail="X-Token header invalid")


@app.get("/secure/", dependencies=[Depends(verify_token)])
# 👈                       ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
# 👈 run verify_token, but DON'T pass its return value to the function
async def secure_endpoint():
    return {"secure": True}     # 👈 no token argument here — it's enforced, not used
```

What happens:
- `GET /secure/` with header `X-Token: secrettoken` → `{"secure": True}`.
- `GET /secure/` with `X-Token: wrong` → `400` (token invalid).
- `GET /secure/` with no `X-Token` header → `422` (required header missing).

You can list **multiple** dependencies: `dependencies=[Depends(verify_token),
Depends(verify_key)]`. All run; none inject values.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Valid token:**
```bash
curl -i "http://127.0.0.1:8000/secure/" -H "X-Token: secrettoken"
```
Expected: `200` and `{"secure":true}`.

**Wrong token:**
```bash
curl -i "http://127.0.0.1:8000/secure/" -H "X-Token: wrong"
```
Expected: `400` and `{"detail":"X-Token header invalid"}`.

**Missing header:**
```bash
curl -i "http://127.0.0.1:8000/secure/"
```
Expected: `422` (required header `X-Token` missing).

---

## Step 5 — Tiny challenge

Add a second dependency `verify_key(x_key: str = Header())` that requires
`X-Key: key123`, and add it to the `dependencies=[...]` list. Confirm:
- both headers correct → `200`
- either header wrong → `400`
- either header missing → `422`

---

## Recap

- `dependencies=[Depends(...)]` on a decorator runs a dependency for side
  effects only — its return value is **not** injected.
- Great for rules like "must have a valid header" without cluttering your
  function signature.
- List multiple dependencies to enforce several rules at once.

Next: `../15.4-global-dependencies/README.md`
