# 13 — Form Data

> Official docs: https://fastapi.tiangolo.com/tutorial/request-forms/

## What you'll learn

Receive data sent as **HTML form fields** (the way a `<form>` submits) instead
of JSON, using `Form(...)`.

---

## What is this — and why does it matter?

### The concept
**Form data** is key=value pairs sent as `application/x-www-form-urlencoded` —
the format an HTML `<form>` submits. You read each field with `Form(...)`
instead of expecting JSON.

### The problem it solves
HTML `<form>` tags submit form-encoded data, not JSON — that's just how browsers
work. If your API serves a traditional web page (not a single-page app) or
implements the OAuth2 login standard, you **must** accept form data. JSON-only
endpoints would break every HTML form and every standard OAuth2 client.

### When you'd use it in a real app
- Login pages: an HTML `<form>` posts username + password.
- OAuth2's standard `/token` endpoint (the spec mandates form fields).
- Traditional server-rendered web apps with `<form>` submissions.

### Real-world example
A login page's `<form method=post>` submits `username=john&password=secret`.
The browser sends it form-encoded, not JSON. Your `/login` uses `Form()` to read
it — the form works without writing any custom JavaScript to convert it to JSON.

---

## Step 1 — Read this first

Open the official **Form Data** page (link above).

Plain summary: when a web page submits a `<form>`, the data is sent as
`application/x-www-form-urlencoded` (key=value pairs, like query params but in
the body), not JSON. Declare each field with `Form(...)` and FastAPI reads them
from the form body. You cannot mix `Form` and JSON-body (`BaseModel`) fields in
the same route.

---

## Step 2 — Type this

Replace `main.py`.

```python
from fastapi import FastAPI, Form   # 👈 import Form

app = FastAPI()


@app.post("/login/")
async def login(
    username: str = Form(),   # 👈 read from a form field, NOT JSON
    password: str = Form(),
):
    return {"username": username}
```

Key points:

- `Form()` works like `Query()` / `Path()` — it tells FastAPI **where** to read
  the value (the form body) and can take rules (`max_length`, etc.).
- A field declared with `Form()` is **required** by default. Add a default
  (`Form(default=None)`) to make it optional.
- Do **not** combine `Form()` fields with a Pydantic body model in the same
  route — a request body is either JSON or form-encoded, not both.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

> `Form` needs `python-multipart`. It's already installed via
> `fastapi[standard]`. If you ever see a warning about it, run
> `pip install python-multipart`.

---

## Step 4 — Check it

Form data is sent with `data=`, not `json=`. With curl, use `-d` (no
`Content-Type: application/json` header):

```bash
curl -X POST "http://127.0.0.1:8000/login/" -d "username=john&password=secret"
```
Expected: `{"username":"john"}`

**Test the required-field validation:**
```bash
curl -X POST "http://127.0.0.1:8000/login/" -d "username=john"
```
Expected: `422` — `password` is a required field.

**In `/docs`:** open `POST /login/` → the body box is now labeled
`application/x-www-form-urlencoded` (not JSON), with text inputs for each field.
"Try it out" still works — just fill the form fields.

---

## Step 5 — Tiny challenge

Make `password` optional and add a `remember: bool = Form(default=False)` field.
Send:
```bash
curl -X POST "http://127.0.0.1:8000/login/" -d "username=john&remember=true"
```
Confirm the response shows `remember: true` and no error about a missing
password.

---

## Recap

- `Form(...)` reads a value from the form-encoded body (how HTML `<form>`s
  submit).
- Use `data=` (not `json=`) when testing with `TestClient` or `curl -d`.
- `Form()` fields are required by default; `Form(default=...)` makes them
  optional.
- Don't mix `Form()` and a JSON `BaseModel` body in the same route.
- `/docs` adapts its UI to form fields automatically.

Next: `../14-request-files/README.md`
