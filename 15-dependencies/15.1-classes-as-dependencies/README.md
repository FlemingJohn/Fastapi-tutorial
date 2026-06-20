# 15.1 — Classes as Dependencies

> Official docs: https://fastapi.tiangolo.com/tutorial/dependencies/classes-as-dependencies/

## What you'll learn

Use a **class** as a dependency instead of a function. FastAPI instantiates the
class using its `__init__` parameters — handy when the shared data has multiple
fields.

---

## What is this — and why does it matter?

### The concept
A **class dependency** is a class used where you'd use a function dependency.
FastAPI looks at the class's `__init__` parameters, fills them from the request,
builds an instance, and passes it to your route — exactly like it calls a
function dependency.

### The problem it solves
When the shared data has several fields, an object with attributes
(`params.q`, `params.limit`) reads cleaner than a dict (`params["q"]`,
`params["limit"]`) and your editor autocompletes the attribute names. A class
also lets you add helper methods to the shared data later.

### When you'd use it in a real app
- A pagination dependency returning skip/limit/sort/filter together.
- Any dependency that bundles several related values you'll access by name.
- When you want the shared object to carry its own helper methods.

### Real-world example
A pagination dependency returns `skip`, `limit`, `sort`, and `filter`. As a
class instance, `commons.skip` is clearer than `commons["skip"]`, and your IDE
autocompletes all four fields — no typos, no `KeyError`s on a misspelled key.

---

## Step 1 — Read this first

Open the official **Classes as Dependencies** page (link above).

Plain summary: a function dependency returns a dict; a **class** dependency
returns an **instance** with attributes. FastAPI treats a class the same way: it
looks at `__init__`'s parameters, fills them from the request, and builds the
object for you.

---

## Step 2 — Type this

```python
from fastapi import Depends, FastAPI

app = FastAPI()


class CommonQueryParams:
    def __init__(self, q: str | None = None, skip: int = 0, limit: int = 100):
        # 👈 __init__ params work exactly like route params (with defaults)
        self.q = q
        self.skip = skip
        self.limit = limit


@app.get("/items/")
async def read_items(commons: CommonQueryParams = Depends(CommonQueryParams)):
    # 👈 Depends(TheClass) → FastAPI builds an instance and passes it in
    return {"q": commons.q, "skip": commons.skip, "limit": commons.limit}
    # 👈 use .q / .skip / .limit attributes (cleaner than a dict)
```

Notes:
- `Depends(CommonQueryParams)` — pass the **class itself**. FastAPI calls it
  like a function (`CommonQueryParams(q=..., skip=..., limit=...)`).
- A common shortcut: `commons: CommonQueryParams = Depends()` (no argument) —
  FastAPI infers the class from the type hint. Both forms work.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

---

## Step 4 — Check it

```bash
curl "http://127.0.0.1:8000/items/?q=apple&limit=10"
```
Expected: `{"q":"apple","skip":0,"limit":10}`

In `/docs`, `/items/` lists `q`, `skip`, `limit` — pulled from the class
`__init__`, exactly like the function dependency in chapter 15.

---

## Step 5 — Tiny challenge

Add a `sort: bool = False` parameter to `__init__` and return it in the
response. Confirm `?sort=true` sets it to `true`.

---

## Recap

- A class works as a dependency: FastAPI builds an instance from `__init__`
  params.
- Use attributes (`.q`, `.skip`) instead of dict keys — cleaner.
- `Depends(TheClass)` or `Depends()` (infers from the type hint) both work.

Next: `../15.2-sub-dependencies/README.md`
