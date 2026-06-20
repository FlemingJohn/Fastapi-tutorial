# 10 — Handling Errors

> Official docs: https://fastapi.tiangolo.com/tutorial/handling-errors/

## What you'll learn

Return proper HTTP error responses (like `404 Not Found`) with your own message,
instead of letting your code crash with a `500`.

---

## What is this — and why does it matter?

### The concept
**Handling errors** means returning a proper HTTP error code (`404`, `400`,
`403`) with your own message, by raising `HTTPException` — instead of letting
your code crash with a `500`.

### The problem it solves
A `500` means "the server broke" — the client can't tell what went wrong or
whether to retry. A `404` means "not found," a `403` means "no permission" —
the client can react intelligently and show the right message. Without
`HTTPException`, a missing item causes a `KeyError` → `500` → user sees
"something went wrong" instead of "item not found."

### When you'd use it in a real app
- Resource not found → `404`.
- Bad input that passed type validation but fails business rules → `400`.
- No permission → `403`. Conflict (duplicate) → `409`.

### Real-world example
A user requests `/items/9999` which doesn't exist. Without `HTTPException`, your
code does `items[9999]` → `KeyError` → `500` → the frontend shows "error."
With it, you `raise HTTPException(404, "Item not found")` → the frontend shows a
clean "not found" page and maybe a back button.

---

## Step 1 — Read this first

Open the official **Handling Errors** page (link above).

Plain summary: when something is wrong (an item doesn't exist, input is bad),
you **raise** an `HTTPException`. FastAPI catches it and sends a clean error
response with the status code and message you choose. You can also add custom
headers.

---

## Step 2 — Type this

Replace `main.py`.

```python
from fastapi import FastAPI, HTTPException   # 👈 import HTTPException

app = FastAPI()

items = {"apple": "A red fruit", "banana": "A yellow fruit"}   # 👈 fake "database"


@app.get("/items/{item_id}")
async def read_item(item_id: str):
    if item_id not in items:                       # 👈 item missing?
        raise HTTPException(
            status_code=404,                       # 👈 the HTTP status to return
            detail="Item not found",               # 👈 the message in the JSON body
            headers={"X-Error": "Some error"},     # 👈 optional custom headers
        )
    return {"item": items[item_id]}
```

Key points:

- `raise`, not `return`. Raising `HTTPException` tells FastAPI "stop here and
  send this error." It's the idiomatic way.
- `status_code` — a standard HTTP code. `404` = not found, `400` = bad request,
  `403` = forbidden, `409` = conflict.
- `detail` — becomes `{"detail": "..."}` in the JSON body. This is what the
  client reads to understand the error.
- `headers` — optional; useful for things like rate-limit headers.

> The error JSON always has the shape `{"detail": ...}`. You can put a string,
  a list, or a dict in `detail` if you need more structure.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

**Found item (success):**
```bash
curl -i http://127.0.0.1:8000/items/apple
```
Expected: status `200 OK`, body `{"item":"A red fruit"}`.

**Missing item (the error you just built):**
```bash
curl -i http://127.0.0.1:8000/items/pear
```
Expected:
```
HTTP/1.1 404 Not Found
...
X-Error: Some error
{"detail":"Item not found"}
```

Notice three things:
1. The status line says `404 Not Found` (not `500`).
2. Your custom `X-Error` header is present.
3. The body is `{"detail":"Item not found"}` — the message you set.

In `/docs`, the route's responses section now lists a `404` possibility.

---

## Step 5 — Tiny challenge

Add a second check: if `item_id` is the literal string `"forbidden"`, raise
`HTTPException(status_code=403, detail="That item is forbidden")`. Confirm
`/items/forbidden` returns `403` with your message.

---

## Recap

- `raise HTTPException(status_code=..., detail=..., headers=...)` returns a
  clean error response.
- Use `raise`, not `return`, for errors.
- The error body is always `{"detail": ...}`.
- Custom HTTP status codes (`404`, `403`, `409`, etc.) tell the client what kind
  of error it is.

Next: `../11-response-status-code/README.md`
