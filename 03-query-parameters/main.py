from fastapi import FastAPI

app = FastAPI()

fake_items_db = [
    {"item_name" "Apple"},
    {"item_name" "Banna"},
    {"item_name" "Orange"}
]

# Optional query params wit defaults 
@app.get("/items/")
async def read_item(skip: int = 0,limit: int = 10):
    return fake_items_db[skip : skip + limit]

# Required query params
@app.get("/items/{items_id}")
async def read_items(items_id: str, needy: str):
    return {"items_id": items_id, "needy": needy}

# Mixing path parameter with query paramter
@app.get("/users/{user_id}/items/{item_id}")
async def read_user_item(
    user_id: int,
    item_id: str,
    query: str | None = None,
    short: bool = False):

    item = {"item_id": item_id, "owner_id": user_id}
    if query:
        item.update({"query":q})
    if not short:
        item.update({"description": "Long description"})
    
    return item




                                