# 18 — CORS (Cross-Origin Resource Sharing)

> Official docs: https://fastapi.tiangolo.com/tutorial/cors/

## What you'll learn

Let web pages hosted on a **different origin** (domain/port) call your API from
the browser. Without CORS config, browsers block those calls for security.

---

## What is this — and why does it matter?

### The concept
**CORS** (Cross-Origin Resource Sharing) is a browser-security mechanism: a web
page can only call an API on the *same* origin (same protocol + domain + port)
unless the API explicitly allows other origins. You allow them with
`CORSMiddleware` and an `allow_origins` list.

### The problem it solves
Browsers block cross-origin calls by default to stop malicious sites from
hitting your bank's API using your cookies. But legitimate frontends often live
on a different origin than the API (especially in dev). CORS is you, the API,
saying "these specific frontends are allowed" — so your React app works but
`evil.com` still can't call you.

### When you'd use it in a real app
- Frontend and API on different ports in development (`:3000` vs `:8000`).
- Frontend on a different domain in production (`app.example.com` vs
  `api.example.com`).
- Any API a browser-based app will call.

### Real-world example
Your React app runs at `http://localhost:3000`, your FastAPI at
`http://localhost:8000`. Without CORS config, the browser blocks every call
with a red console error. With `allow_origins=["http://localhost:3000"]`, your
app works — and `evil.com` is still blocked because it's not in the list.

---

## Step 1 — Read this first

Open the official **CORS (Cross-Origin Resource Sharing)** page (link above).

Plain summary: a browser will only let JavaScript call an API on the **same**
origin as the page. If your frontend at `http://localhost:8080` calls your API
at `http://localhost:8000`, the browser blocks it unless your API **explicitly
allows** that origin. You allow it by adding the `CORSMiddleware` with a list of
permitted origins.

---

## Step 2 — Type this

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware   # 👈 the built-in CORS middleware

app = FastAPI()

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",     # 👈 your frontend dev server, for example
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,       # 👈 which origins may call this API
    allow_credentials=True,      # 👈 allow cookies / Authorization headers
    allow_methods=["*"],         # 👈 allow all HTTP methods (GET, POST, ...)
    allow_headers=["*"],         # 👈 allow all request headers
)


@app.get("/")
async def main():
    return {"message": "Hello World"}
```

What each option means:
- `allow_origins` — the exact list of frontends allowed to call you. Use
  `["*"]` to allow any (but **not** together with `allow_credentials=True`).
- `allow_credentials=True` — lets the browser send cookies and auth headers
  cross-origin. Needed for logged-in frontends.
- `allow_methods=["*"]` — which HTTP methods are allowed cross-origin.
- `allow_headers=["*"]` — which request headers the frontend may send.

> `add_middleware` (not `@app.middleware`) is how you plug in pre-built
> middleware like this one.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

CORS headers only appear when the request has an `Origin` header (like a browser
sends). Test with curl by adding `-H "Origin: ..."`:

**Allowed origin → CORS header added:**
```bash
curl -i "http://127.0.0.1:8000/" -H "Origin: http://localhost:8080"
```
Expected: response includes
`Access-Control-Allow-Origin: http://localhost:8080`.

**Disallowed origin → no CORS header (browser will block):**
```bash
curl -i "http://127.0.0.1:8000/" -H "Origin: http://evil.com"
```
Expected: **no** `Access-Control-Allow-Origin` header in the response.

**No Origin header → no CORS header** (same-origin requests don't need CORS):
```bash
curl -i "http://127.0.0.1:8000/"
```
Expected: no `Access-Control-Allow-Origin` (and the response still works fine —
curl isn't a browser).

**Preflight (OPTIONS) check** — browsers send this before real cross-origin
requests:
```bash
curl -i -X OPTIONS "http://127.0.0.1:8000/" \
  -H "Origin: http://localhost:8080" \
  -H "Access-Control-Request-Method: GET"
```
Expected: `200` with `Access-Control-Allow-Origin` and `Access-Control-Allow-Methods`
headers (the middleware answered the preflight).

---

## Step 5 — Tiny challenge

Remove `"http://localhost:8080"` from `origins`, restart, and repeat the
"allowed origin" curl — confirm the CORS header is now gone (that origin is no
longer permitted). Add it back.

---

## Recap

- Browsers block cross-origin API calls unless the API allows the origin.
- `CORSMiddleware` + `allow_origins=[...]` is how you allow specific frontends.
- CORS headers only show up when the request has an `Origin` (i.e. from a
  browser).
- Use `allow_credentials=True` to support cookies/auth cross-origin (then you
  can't also use `allow_origins=["*"]`).
- `add_middleware(...)` is how you add pre-built middleware like CORS.

Next: `../19-sql-databases/README.md`
