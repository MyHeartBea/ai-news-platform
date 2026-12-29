import os

import redis.asyncio as aioredis

# Redis 服务地址，可用环境变量覆盖，默认本机 6379 的 0 号库
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")

# 全局共享的异步 Redis 客户端（连接池由 redis-py 内部管理）
redis_client = aioredis.from_url(
    REDIS_URL,
    encoding="utf-8",
    decode_responses=True,
    protocol=2,
    socket_connect_timeout=3,
    socket_timeout=3,
)
