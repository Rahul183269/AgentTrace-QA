
import time

from app.cache import RedisCache


def test_redis_cache_set_and_get():
    cache = RedisCache()

    key = cache.generate_key(
        prompt="Test prompt",
        system_prompt="Test system",
        model="test-model",
    )

    try:
        assert cache.set(key, "Cached response", ttl=30)
        assert cache.get(key) == "Cached response"
    finally:
        cache.delete(key)
        cache.close()


def test_redis_cache_expiration():
    cache = RedisCache()

    key = cache.generate_key(
        prompt="Expiration test",
        system_prompt="Test",
        model="test-model",
    )

    try:
        assert cache.set(key, "Temporary response", ttl=1)
        assert cache.get(key) == "Temporary response"

        time.sleep(1.5)

        assert cache.get(key) is None
    finally:
        cache.delete(key)
        cache.close()


def test_redis_cache_delete():
    cache = RedisCache()

    key = cache.generate_key(
        prompt="Delete test",
        system_prompt="Test",
        model="test-model",
    )

    try:
        cache.set(key, "Temporary response")
        assert cache.get(key) == "Temporary response"

        assert cache.delete(key)
        assert cache.get(key) is None
    finally:
        cache.close()


def test_redis_cache_clear():
    cache = RedisCache()

    keys = [
        cache.generate_key("Clear 1", "test-model"),
        cache.generate_key("Clear 2", "test-model"),
    ]

    try:
        for key in keys:
            cache.set(key, "Temporary response")

        assert cache.clear()

        for key in keys:
            assert cache.get(key) is None
    finally:
        cache.close()
