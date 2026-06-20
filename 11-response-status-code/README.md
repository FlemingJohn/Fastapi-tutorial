# 11 — Response Status Code

> Official docs: https://fastapi.tiangolo.com/tutorial/response-status-code/

## What you'll learn

Change the HTTP status code your route returns (e.g. `201 Created` for a POST,
`204 No Content` for a DELETE) instead of the default `200`.

---

## What is this — and why does it matter?

### The concept
The **response status code** is the HTTP number your route returns (`200`,
`201`, `204`, ...). You override the default `200` with `status_code=...` in
the decorator, or use readable constants like `status.HTTP_201_CREATED`.

### The problem it solves
Status codes are how the web tells clients *what happened*, not just that
something happened. `201` says "I created it" (so the client knows it's new and
can redirect to it). `204` says "done, nothing to show" (so the client doesn't
wait for a body). Frontends, mobile apps, and tools all depend on these
distinctions to behave correctly.

### When you'd use it in a real app
- `POST` that creates a resource → `201 Created`.
- `DELETE` → `204 No Content` (nothing to return).
- Any route where the default `200` would be misleading.

### Real-world example
A mobile app calls `POST /items`. If it gets `201`, it knows the item was
created and pops a "Created!" toast, then navigates to the new item. If it got
`200`, it couldn't tell "created" from "just OK" — the code carries meaning the
app depends on.

---

## Step 1 — Read this first

Open the official **Response Status Code** page (link above).

Plain summary: every route returns a status code. The default is `200 OK`. You
override it with `status_code=...` in the route decorator. Use the `status`
helper (imported from `fastapi`) for readable constants instead of raw numbers.

Common codes:
- `200` OK (default, success)
- `201` Created (you made a new resource)
- `204` No Content (success, but nothing to return — common for DELETE)
- `400` Bad Request
- `404` Not Found

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 A fixed status code

```python
from fastapi import FastAPI   # 👈 framework

app = FastAPI()


@app.post("/items/", status_code=201)   # 👈 returns 201 instead of 200
async def create_item(name: str):
    return {"name": name}


@app.delete("/items/{item_id}", status_code=204)
# 👈                               204 = success, empty body (great for DELETE)
async def delete_item(item_id: int):
    return None    # 👈 returning None with 204 → truly empty response body
```

- `POST /items/?name=Pen` → status `201`, body `{"name":"Pen"}`.
- `DELETE /items/3` → status `204`, **empty body**.

### 2.2 Use the `status` constants (readable, no magic numbers)

```python
from fastapi import FastAPI, status   # 👈 import the status helper


@app.get("/items/", status_code=status.HTTP_200_OK)
# 👈                       ^^^^^^^^^^^^^^^^^^^^^^^ same as 200, but readable
async def list_items():
    return [{"item_id": 1}, {"item_id": 2}]
```

Some useful constants in `status`:
- `status.HTTP_200_OK`
- `status.HTTP_201_CREATED`
- `status.HTTP_204_NO_CONTENT`
- `status.HTTP_400_BAD_REQUEST`
- `status.HTTP_404_NOT_FOUND`

> Using `status.HTTP_201_CREATED` instead of `201` makes your code self-
> documenting and avoids typos (your editor autocompletes the names).

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

Use `curl -i` to see the status line.

**POST returns 201:**
```bash
curl -i -X POST "http://127.0.0.1:8000/items/?name=Pen"
```
Expected:
```
HTTP/1.1 201 Created
...
{"name":"Pen"}
```

**DELETE returns 204 with empty body:**
```bash
curl -i -X DELETE "http://127.0.0.1:8000/items/3"
```
Expected:
```
HTTP/1.1 204 No Content
...
(empty — no body)
```

**GET returns 200:**
```bash
curl -i "http://127.0.0.1:8000/items/"
```
Expected: `HTTP/1.1 200 OK` and the JSON list.

In `/docs`, each route now shows its response status code (201, 204, 200) at the
top of its panel.

---

## Step 5 — Tiny challenge

Change `create_item` to use the readable constant:
`status_code=status.HTTP_201_CREATED`. Re-run the curl command and confirm the
status is still `201` (nothing broke — same code, clearer source).

---

## Recap

- Set `status_code=...` in the route decorator to override the default `200`.
- `201` for creates, `204` for deletes (empty body), `200` for normal success.
- `from fastapi import status` gives readable constants like
  `status.HTTP_201_CREATED` — prefer these over raw numbers.
- `/docs` reflects the status code you set.

Next: `../12-bigger-applications/README.md`
