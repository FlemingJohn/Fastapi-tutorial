# 19 — SQL (Relational) Databases

> Official docs: https://fastapi.tiangolo.com/tutorial/sql-databases/

## What you'll learn

Connect your API to a real database (SQLite here, via SQLAlchemy) and do full
CRUD: create, list, and fetch items that persist between requests.

> Install SQLAlchemy (not part of `fastapi[standard]`):
> ```bash
> pip install sqlalchemy
> ```

---

## What is this — and why does it matter?

### The concept
A **SQL database** stores your data permanently in tables. **SQLAlchemy** is an
ORM (Object-Relational Mapper) — it maps Python classes to tables and Python
objects to rows, so you write Python instead of raw SQL. FastAPI uses a
`yield`-based dependency to give each route a DB session and close it after.

### The problem it solves
In-memory lists (the earlier chapters) vanish when the server restarts. Real
apps need data that survives restarts, crashes, and deploys. A database is how
you store items, users, and orders permanently. SQLAlchemy means you don't
hand-write SQL strings — you work with Python objects and let it generate safe
SQL.

### When you'd use it in a real app
- **Any** app with data that must persist — which is almost all of them.
- Storing users, products, orders, posts, anything you create/read/update.
- When you need to query, filter, and relate data (users → their orders).

### Real-world example
Your items API has 100 items. You restart the server to deploy a fix. With a
fake in-memory list, they're gone — users see an empty store. With SQLite +
SQLAlchemy, the 100 items are still there after restart because they live in a
file on disk, not in RAM.

---

## Step 1 — Read this first

Open the official **SQL (Relational) Databases** page (link above).

Plain summary: instead of a fake in-memory list, store items in a database.
**SQLAlchemy** is the ORM (it maps Python classes ↔ database tables). A
**dependency with yield** (chapter 15.5) hands each route a database session and
closes it afterward. SQLite needs no server — it's just a file.

---

## Step 2 — Type this

Replace `main.py`.

### 2.1 Database setup

```python
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
# 👈 sqlite:/// + a file path → a real file on disk (./test.db)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    # 👈 SQLite needs this so FastAPI's threads can share the connection
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()           # 👈 base class all table models inherit
```

### 2.2 A table model + create the table

```python
class DBItem(Base):
    __tablename__ = "items"          # 👈 the SQL table name
    id = Column(Integer, primary_key=True, index=True)   # 👈 auto-incrementing id
    name = Column(String, index=True)
    price = Column(Integer)


Base.metadata.create_all(bind=engine)   # 👈 creates the "items" table if missing
```

### 2.3 The DB session dependency (yields, then closes)

```python
def get_db():
    db = SessionLocal()
    try:
        yield db                     # 👈 give the route a session
    finally:
        db.close()                   # 👈 always close it afterward
```

### 2.4 The Pydantic model for API input/output

```python
class Item(BaseModel):
    name: str
    price: int
    id: int | None = None
    model_config = ConfigDict(from_attributes=True)
    # 👈 from_attributes=True lets Pydantic build an Item FROM a DBItem (ORM object)
```

### 2.5 The routes

```python
app = FastAPI()


@app.post("/items/", response_model=Item)
def create_item(item: Item, db: Session = Depends(get_db)):
    db_item = DBItem(name=item.name, price=item.price)   # 👈 build the ORM object
    db.add(db_item)              # 👈 stage it
    db.commit()                  # 👈 save to the database
    db.refresh(db_item)          # 👈 reload so it has the generated id
    return db_item               # 👈 response_model converts ORM → Item JSON


@app.get("/items/", response_model=list[Item])
def list_items(db: Session = Depends(get_db)):
    return db.query(DBItem).all()    # 👈 SELECT * FROM items


@app.get("/items/{item_id}", response_model=Item)
def read_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(DBItem).filter(DBItem.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return db_item
```

The pattern: route → `Depends(get_db)` gives a session → use the session to
query/commit → return an ORM object → `response_model=Item` converts it to JSON.

---

## Step 3 — Run it

```bash
fastapi dev main.py
```

A file `test.db` appears in your project folder after the first request — that's
your SQLite database.

---

## Step 4 — Check it

**Create an item:**
```bash
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Pen\",\"price\":5}"
```
Expected: `{"name":"Pen","price":5,"id":1}` (the DB assigned `id: 1`).

**Create a second one:**
```bash
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"Book\",\"price\":10}"
```
Expected: `{"name":"Book","price":10,"id":2}`.

**List all (they persist!):**
```bash
curl "http://127.0.0.1:8000/items/"
```
Expected: `[{"name":"Pen","price":5,"id":1},{"name":"Book","price":10,"id":2}]`.

**Get one by id:**
```bash
curl "http://127.0.0.1:8000/items/1"
```
Expected: `{"name":"Pen","price":5,"id":1}`.

**Missing id → 404:**
```bash
curl -i "http://127.0.0.1:8000/items/9999"
```
Expected: `404` and `{"detail":"Item not found"}`.

**Persistence proof:** stop the server (`Ctrl+C`), restart it, hit `/items/`
again — the data is still there (it's saved in `test.db`).

In `/docs`, all three routes work with "Try it out," and you can watch the list
grow as you create items.

---

## Step 5 — Tiny challenge

Add a `DELETE /items/{item_id}` route that removes the item:

```python
@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(DBItem).filter(DBItem.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(db_item)
    db.commit()
    return {"ok": True}
```

Delete item 1, then call `/items/` and confirm only item 2 remains.

---

## Recap

- `create_engine("sqlite:///./test.db")` connects to a SQLite file database.
- A class inheriting `Base` with `__tablename__` + `Column`s defines a table.
- `Base.metadata.create_all(bind=engine)` creates the tables.
- `get_db()` is a `yield` dependency: gives each route a session and closes it.
- `model_config = ConfigDict(from_attributes=True)` lets the response model read
  straight from ORM objects.
- Data persists across restarts because it's stored in `test.db`.

Next: `../20-testing/README.md`
