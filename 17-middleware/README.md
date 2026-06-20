# 17 — Middleware

> Official docs: https://fastapi.tiangolo.com/tutorial/middleware/

## What you'll learn

Run code on **every** request — before and after your routes — to do things like
add a header, log activity, or measure timing.

---

## What is this — and why does it matter?

### The concept
**Middleware** is code that runs on *every* request, before and/or after your
routes. You register one with `@app.middleware("http")`. It can inspect or
modify the request on the way in, and the response on the way out.

### The problem it solves
Some concerns cut across *all* routes — timing every request, logging access,
adding security headers, rate limiting. Putting that code in each route is
repetitive and easy to forget. Putting it in one middleware applies it
everywhere, once, with zero per-route changes.

### When you'd use it in a real app
- Request logging (method, path, status, duration) for monitoring.
- Adding headers like `X-Process-Time` or security headers to every response.
- Rate limiting: count requests per IP and reject if over a threshold.
- Request IDs for tracing a single request across services.

### Real-world example
You want every response to carry an `X-Process-Time` header so your monitoring
dashboard can plot slow requests. One middleware adds it to all 50 routes.
Without middleware, you'd paste the timing code into every route and forget it
on the 51st.

---

## Step 1 — Read this first

Open the official **Middleware** page (link above).

Plain summary: a **middleware** is a function that sits between the incoming
request and your routes. It can inspect or modify the request before your route
runs, and inspect or modify the response after. You register one with
`@app.middleware("http")`.

---

## Step 2 — Type this

```python
import time
from fastapi import FastAPI, Request

app = FastAPI()


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    # 👈 request: the incoming request object
    # 👈 call_next: a function that runs the actual route and returns its response
    start = time.time()
    response = await call_next(request)        # 👈 hand off to the route
    duration = time.time() - start
    response.headers["X-Process-Time"] = str(duration)  # 👈 modify the response
    return response


@app.get("/")
async def root():
    return {"hello": "world"}
```

How it works for `GET /`:
1. The request arrives → middleware starts.
2. `await call_next(request)` runs your `root()` route and gets its response.
3. Middleware adds an `X-Process-Time` header (how long the route took).
4. The modified response goes back to the client.

> `call_next` is **awaitable** — always `await` it. Middleware itself is `async`
> so it can handle async I/O (timing, logging, DB lookups) without blocking.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

```bash
curl -i "http://127.0.0.1:8000/"
```
Expected:
```
HTTP/1.1 200 OK
...
X-Process-Time: 0.000123...
{"hello":"world"}
```

The `X-Process-Time` header is present on **every** route (add another route and
confirm it gets the header too) — that's middleware running for all requests.

---

## Step 5 — Tiny challenge

Add a second middleware that logs the request method and path to the console:

```python
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Request: {request.method} {request.url.path}")
    return await call_next(request)
```

Hit a few routes and watch your terminal — each request prints a line. Notice
both middlewares run for every request.

> Middleware runs in **reverse order** of registration: the last-registered runs
> first on the way in. So `log_requests` (registered second) prints before
> `add_process_time_header` measures.

---

## Recap

- `@app.middleware("http")` registers a function that runs for every request.
- Signature: `async def mw(request: Request, call_next)` — `await call_next
  (request)` to run the route and get its response.
- Modify the request before `call_next`, or the response after it.
- Great for logging, timing, adding headers, rate limiting.

Next: `../18-cors/README.md`
