"""Small Redis cache wrapper.  A Redis outage must never break an API request."""
import json
from flask import current_app
import redis


def _client():
    return redis.from_url(current_app.config["REDIS_URL"], socket_connect_timeout=0.2, socket_timeout=0.2)


def get(key):
    try:
        value = _client().get(key)
        return json.loads(value) if value else None
    except (redis.RedisError, ValueError):
        return None


def set(key, value, ttl=None):
    try:
        _client().setex(key, ttl or current_app.config["CACHE_TTL_SECONDS"], json.dumps(value))
    except (redis.RedisError, TypeError):
        pass


def delete_prefix(prefix):
    try:
        client = _client()
        for key in client.scan_iter(f"{prefix}*"):
            client.delete(key)
    except redis.RedisError:
        pass
