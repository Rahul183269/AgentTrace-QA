
import hashlib
import json
import os
import logging

import redis
from redis.exceptions import RedisError


logger = logging.getLogger(__name__)

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0",
)

DEFAULT_TTL = int(os.getenv("CACHE_TTL", "300"))


class RedisCache:

    def __init__(
        self,
        redis_url: str = REDIS_URL,
        default_ttl: int = DEFAULT_TTL,
    ):
        self.default_ttl = default_ttl

        self.client = redis.Redis.from_url(
            redis_url,
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )

    @staticmethod
    def generate_key(
        prompt: str,
        model: str,
        system_prompt: str = "",
    ) -> str:

        raw_key = (
            f"{model}:{system_prompt}:{prompt}"
        )

        digest = hashlib.sha256(
            raw_key.encode("utf-8")
        ).hexdigest()

        return f"agenttrace:llm:{digest}"

    def get(self, key: str):
        try:
            value = self.client.get(key)

            if value is None:
                return None

            return json.loads(value)

        except (RedisError, ValueError, TypeError):
            logger.warning(
                "Redis cache read failed",
                exc_info=True,
            )
            return None

    def set(
        self,
        key: str,
        value,
        ttl: int | None = None,
    ) -> bool:

        try:
            serialized = json.dumps(value)

            self.client.set(
                key,
                serialized,
                ex=ttl or self.default_ttl,
            )

            return True

        except (RedisError, ValueError, TypeError):
            logger.warning(
                "Redis cache write failed",
                exc_info=True,
            )
            return False

    def delete(self, key: str) -> bool:
        try:
            self.client.delete(key)
            return True

        except RedisError:
            logger.warning(
                "Redis cache deletion failed",
                exc_info=True,
            )
            return False

    def clear(self) -> bool:
        try:
            keys = self.client.scan_iter(
                match="agenttrace:llm:*"
            )

            for key in keys:
                self.client.delete(key)

            return True

        except RedisError:
            logger.warning(
                "Redis cache clearing failed",
                exc_info=True,
            )
            return False

    def close(self):
        self.client.close()
