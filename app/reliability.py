
import time
import requests


RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504,
}


def post_with_retry(
    url: str,
    *,
    json: dict,
    timeout: int = 30,
    max_attempts: int = 3,
    backoff_factor: float = 0.5,
):
    """Send an HTTP POST request with bounded retries."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    if timeout <= 0:
        raise ValueError("timeout must be positive")

    if backoff_factor < 0:
        raise ValueError("backoff_factor cannot be negative")

    for attempt in range(max_attempts):
        try:
            response = requests.post(
                url,
                json=json,
                timeout=timeout,
            )

            if response.status_code in RETRYABLE_STATUS_CODES:
                if attempt == max_attempts - 1:
                    response.raise_for_status()

                time.sleep(backoff_factor * (2 ** attempt))
                continue

            response.raise_for_status()
            return response

        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
        ):
            if attempt == max_attempts - 1:
                raise

            time.sleep(backoff_factor * (2 ** attempt))

    raise RuntimeError("HTTP request failed unexpectedly")


def post_stream_with_retry(
    url: str,
    *,
    json: dict,
    timeout: int = 120,
    max_attempts: int = 3,
    backoff_factor: float = 0.5,
):
    """Open a streaming POST request with bounded retries."""

    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    if timeout <= 0:
        raise ValueError("timeout must be positive")

    if backoff_factor < 0:
        raise ValueError("backoff_factor cannot be negative")

    for attempt in range(max_attempts):
        try:
            response = requests.post(
                url,
                json=json,
                timeout=timeout,
                stream=True,
            )

            if response.status_code in RETRYABLE_STATUS_CODES:
                if attempt == max_attempts - 1:
                    response.raise_for_status()

                response.close()
                time.sleep(backoff_factor * (2 ** attempt))
                continue

            response.raise_for_status()
            return response

        except (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
        ):
            if attempt == max_attempts - 1:
                raise

            time.sleep(backoff_factor * (2 ** attempt))

    raise RuntimeError("Streaming HTTP request failed unexpectedly")
