import time
import redis
from fastapi import HTTPException, status
from app.core.config import REDIS_HOST, REDIS_PORT, RATE_LIMIT_GLOBAL_PER_MIN, RATE_LIMIT_AUTH_PER_MIN

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

def rate_limit(key_prefix: str, limit_per_min: int):
    key = f"rl:{key_prefix}:{int(time.time()//60)}"
    current = r.incr(key)
    if current == 1:
        r.expire(key, 60)
    if current > limit_per_min:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="Rate limit exceeded")

def global_limit(ip: str):
    rate_limit(f"ip:{ip}", RATE_LIMIT_GLOBAL_PER_MIN)

def auth_limit(user_id: str):
    rate_limit(f"user:{user_id}", RATE_LIMIT_AUTH_PER_MIN)
