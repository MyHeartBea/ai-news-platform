import json
from typing import Any

from config.redis_conf import redis_client

# 缓存默认过期时间（秒）
DEFAULT_EXPIRE = 300


def cache_key(prefix: str, *parts: Any) -> str:
    """拼接缓存 key，例如 cache_key('news:list', 1, 1, 10) -> 'news:list:1:1:10'"""
    return ":".join([prefix, *[str(p) for p in parts]])


async def get_cache(key: str) -> Any | None:
    """读取并反序列化缓存；未命中或 Redis 异常时返回 None（自动降级查数据库）"""
    try:
        value = await redis_client.get(key)
        return json.loads(value) if value is not None else None
    except Exception:
        return None


async def set_cache(key: str, value: Any, expire: int = DEFAULT_EXPIRE) -> None:
    """把任意可 JSON 序列化的数据写入缓存；Redis 异常时静默跳过，不影响接口正常返回"""
    try:
        await redis_client.set(key, json.dumps(value, ensure_ascii=False, default=str), ex=expire)
    except Exception:
        pass


async def delete_cache(*keys: str) -> None:
    """删除一个或多个缓存 key"""
    try:
        if keys:
            await redis_client.delete(*keys)
    except Exception:
        pass


async def clear_cache_prefix(prefix: str) -> None:
    """按前缀批量删除缓存（用 scan_iter 避免 keys 命令阻塞 Redis）"""
    try:
        async for key in redis_client.scan_iter(match=f"{prefix}*"):
            await redis_client.delete(key)
    except Exception:
        pass
