import json

try:
    import redis
    from redis.backoff import NoBackoff
    from redis.retry import Retry
except ImportError:
    redis = None

CACHE_SECONDS = 300

client = None
if redis:
    client = redis.Redis(
        host="127.0.0.1",
        port=6379,
        decode_responses=True,
        socket_connect_timeout=0.5,
        socket_timeout=0.5,
        retry=Retry(NoBackoff(), 0),
    )


def get_cache(key):
    if client is None:
        return None
    try:
        value = client.get(key)
    except redis.RedisError:
        return None
    return json.loads(value) if value else None


def set_cache(key, value):
    if client is None:
        return
    try:
        client.set(key, json.dumps(value), ex=CACHE_SECONDS)
    except redis.RedisError:
        pass


def delete_cache(*keys):
    if client is None:
        return
    try:
        client.delete(*keys)
    except redis.RedisError:
        pass
