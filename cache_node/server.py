"""
=============================================================================
FILE 3: FastAPI Server for a Single Cache Node
=============================================================================

BUILD ORDER: Implement this AFTER cache.py and eviction.py work.

WHAT IS THIS?
    This wraps your Cache class in an HTTP API using FastAPI.
    Now your cache can be accessed over the network, not just in Python code.

    Before this file: cache = Cache(); cache.get("key")   ← only works in same process
    After this file:  curl http://localhost:8000/get/key   ← works from ANYWHERE

WHY HTTP?
    In a distributed system, services run on DIFFERENT machines.
    They can't share Python objects — they communicate over the network.
    HTTP is the simplest protocol for this. (Alternatives: gRPC, TCP sockets)

WHY FastAPI?
    - Auto-generates API docs (visit /docs after running)
    - Built-in request validation with Pydantic
    - Async support (important for I/O-heavy cache operations)
    - Very beginner-friendly

DESIGN PATTERN: This is the "Adapter" pattern —
    Your Cache class speaks "Python". The outside world speaks "HTTP".
    This server ADAPTS between the two. Cache doesn't know about HTTP.
    The server doesn't know about eviction. Each piece has one job.

HOW TO RUN (before Docker):
    uvicorn cache_node.server:app --port 8001
    Then visit http://localhost:8001/docs for interactive API docs.
=============================================================================
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Optional
import os
from cache_node.cache import Cache
from logger import get_logger

logger = get_logger("cache-node")

# --------------------------------------------------------------------------
# Pydantic Models (Request/Response Schemas)
# --------------------------------------------------------------------------
# WHY PYDANTIC?
#   It validates incoming data automatically. If someone sends
#   {"value": 123, "ttl": "not_a_number"}, FastAPI will return a
#   clear 422 error instead of crashing deep in your code.
#
#   WITHOUT Pydantic: You'd write manual if/else validation everywhere.
#   WITH Pydantic: Declare the shape once, validation is automatic.
# --------------------------------------------------------------------------

class SetRequest(BaseModel):
    value: Any
    ttl: Optional[int] = None


class CacheResponse(BaseModel):
    key: str
    value: Optional[Any] = None
    found: bool
    message: str = ""
    pass


# --------------------------------------------------------------------------
# App Setup
# --------------------------------------------------------------------------


NODE_ID = os.getenv("NODE_ID", "node_1")
MAX_SIZE= int(os.getenv("MAX_SIZE", "50"))
DEFAULT_TTL = int(os.getenv("DEFAULT_TTL", "120"))

app = FastAPI(title=f"Cache Node {NODE_ID}")
cache = Cache(max_size=MAX_SIZE, default_ttl=DEFAULT_TTL)

# --------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------


# --- Health Check ---
@app.get("/health")
def health_check():
    return {"status": "healthy", "node_id": NODE_ID}


# --- GET a cached value ---
@app.get("/get/{key}")
def get_value(key: str):
    try:
        logger.info(f"Fetching {key} fron the cache")
        value = cache.get(key)
        if value is None: 
            return CacheResponse(key=key, found=False, message="Key not found or expired")
        
        return CacheResponse(key=key, value=value, found=True, message="Key found successfully")
    except Exception as e:
        logger.error(f"Some error occured while getting {key} from cache :: {e}")


# --- SET a cached value ---
@app.post("/set/{key}")
def set_value(key: str, request: SetRequest):
    try:
        logger.info(f"Storing {key}: {request.value} in cache")
        cache.set(key, request.value, request.ttl)
        return CacheResponse(key=key, value = request.value, found=True, message="Stored successfully")
    except Exception as e:
        logger.error(f"Some error occured while setting {key} :: {e}")
    


# --- DELETE a cached value ---
@app.delete("/delete/{key}")
def delete_value(key: str):
    try:
        logger.info(f"Deleting {key} from cache")
        is_deleted = cache.delete(key)
        if is_deleted:
            return CacheResponse(key=key, found=True, message="Deleted")
        
        return CacheResponse(key=key, found=False, message="Key not found")
    except Exception as e:
        logger.error(f"Some error occured while deleting {key} :: {e}")



# --- Cache Statistics ---
@app.get("/stats")
def get_stats():
    try:
        logger.info("Getting cache statistics")
        result = cache.stats()
        result["node_id"] = NODE_ID
        
        return result
    except Exception as e:
        logger.error(f"Some error occured while fetching stats :: {e}")
        


# --- Clear the cache ---
@app.post("/clear")
def clear_cache():
    try:
        logger.info("Clearing cache")
        cache.clear()
        
        return {"message": "Cache cleared", "node_id": NODE_ID}
    except Exception as e:
        logger.error(f"Some error occured while clearing cache :: {e}")


# --- List all keys ---
@app.get("/keys")
def list_keys():
    try:
        logger.info("Listing all keys in the cache")
        logger.info("Cleaning up dead keys")
        cache.cleanup_expired()
        result = {
            "node_id": NODE_ID,
            "keys": list(cache._store.keys()),
            "count": len(cache._store)
        }
        return result
    except Exception as e:
        logger.error(f"Some error occured while getting keys :: {e}")

