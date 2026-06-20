from fastapi import FastAPI
from enum import Enum

class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lennet = "lennet"


app = FastAPI()

# Typed path parameter 
@app.get("/items/{item_id}")
async def get_item(item_id: int):
    return {"item_id": item_id}

# Router order
@app.get("/user/me")
async def read_user_me():
    return {"user_id" : "current user"}

@app.get("/user/{user_id}")
async def read_user(user_id: int):
    return {"user_id": user_id}

# Predefined values with enums
@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    return {"model_name": model_name, "message": "Have some residuals"}

