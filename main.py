import os

import redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

r = redis.Redis.from_url(
    os.environ.get("REDIS_URL", "redis://redis:6379"), decode_responses=True
)


class Value(BaseModel):
    value: str


class KeyValue(BaseModel):
    key: str
    value: str


@app.get("/")
def root():
    return {
        "routes": [
            {"method": "GET", "path": "/kv/{key}", "description": "Get a value by key"},
            {"method": "PUT", "path": "/kv/{key}", "description": "Set a value by key"},
            {
                "method": "DELETE",
                "path": "/kv/{key}",
                "description": "Delete a value by key",
            },
        ]
    }


@app.put("/kv/{key}")
def put_key(key: str, body: Value) -> KeyValue:
    r.set(key, body.value)
    return KeyValue(key=key, value=body.value)


@app.get("/kv/{key}")
def get_key(key: str) -> KeyValue:
    value = r.get(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Key not found")
    return KeyValue(key=key, value=value)


@app.delete("/kv/{key}")
def delete_key(key: str):
    if not r.delete(key):
        raise HTTPException(status_code=404, detail="Key not found")
    return {"deleted": True}
