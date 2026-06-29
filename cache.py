"""
Redis 缓存模块
支持优雅降级：Redis 不可用时自动禁用缓存
"""
import json
import os
from functools import wraps

from config import config

_redis_client = None
_cache_enabled = False


def _get_redis():
    """获取 Redis 客户端（懒加载）"""
    global _redis_client, _cache_enabled
    if _redis_client is not None:
        return _redis_client if _cache_enabled else None

    if config.REDIS_ENABLED:
        try:
            import redis
            _redis_client = redis.from_url(
                config.REDIS_URL,
                decode_responses=True,
                socket_connect_timeout=2,
                socket_timeout=2,
            )
            _redis_client.ping()
            _cache_enabled = True
            print(f"[cache] Redis 缓存已启用")
            return _redis_client
        except Exception as e:
            print(f"[cache] Redis 连接失败，缓存已禁用: {e}")
            _cache_enabled = False
            _redis_client = None
            return None
    else:
        _cache_enabled = False
        return None


def is_redis_available():
    """检查 Redis 是否可用"""
    return _get_redis() is not None


def cache_get(key):
    """获取缓存"""
    client = _get_redis()
    if not client:
        return None
    try:
        data = client.get(key)
        if data:
            return json.loads(data)
    except Exception as e:
        print(f"[cache] get 失败: {e}")
        return None
    return None


def cache_set(key, value, ttl=300):
    """设置缓存"""
    client = _get_redis()
    if not client:
        return False
    try:
        client.setex(key, ttl, json.dumps(value, ensure_ascii=False))
        return True
    except Exception as e:
        print(f"[cache] set 失败: {e}")
        return False


def cache_delete(key):
    """删除缓存"""
    client = _get_redis()
    if not client:
        return False
    try:
        client.delete(key)
        return True
    except Exception as e:
        print(f"[cache] delete 失败: {e}")
        return False


def cache_delete_pattern(pattern):
    """删除匹配模式的缓存"""
    client = _get_redis()
    if not client:
        return 0
    try:
        keys = client.keys(pattern)
        if keys:
            return client.delete(*keys)
        return 0
    except Exception as e:
        print(f"[cache] delete_pattern 失败: {e}")
        return 0


def cached(key_template, ttl=300):
    """
    缓存装饰器

    用法:
        @cached('user:{user_id}', ttl=600)
        def get_user(user_id):
            return query_user(user_id)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = key_template.format(*args, **kwargs)

            cached_data = cache_get(key)
            if cached_data is not None:
                return cached_data

            result = func(*args, **kwargs)

            if result is not None:
                cache_set(key, result, ttl)

            return result
        return wrapper
    return decorator


class CacheKeys:
    """缓存键常量"""
    USER = 'user:{user_id}'
    USER_MENU = 'user_menu:{user_id}'
    DEPARTMENTS = 'departments'
    DEPARTMENT = 'department:{dept_id}'
    SALARY_SUMMARY = 'salary_summary:{year}:{month}'
    STATS_DAILY = 'stats:daily:{date}'
    STATS_MONTHLY = 'stats:monthly:{year}:{month}'
