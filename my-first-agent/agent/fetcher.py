import logging
import time
import httpx

logger = logging.getLogger("agent")

# Only retry temporary problems (rate limits & server errors)
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def fetch_json(
    url: str,
    params: dict | None = None,
    headers: dict | None = None,
    timeout: float = 10.0,
    max_retries: int = 3,
) -> dict:
    """Fetch JSON from an API with timeouts, status checks, and safe retries."""
    request_headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "DevWatcherAgent/0.1",
    }
    if headers:
        request_headers.update(headers)

    for attempt in range(1, max_retries + 1):
        try:
            logger.info("Requesting %s (attempt %d/%d)", url, attempt, max_retries)
            with httpx.Client(timeout=timeout) as client:
                response = client.get(url, params=params, headers=request_headers)

            # 1. Success (200-299) -> return parsed JSON
            if 200 <= response.status_code < 300:
                return response.json()

            # 2. Temporary failure (429 / 5xx) -> wait and retry
            if response.status_code in RETRYABLE_STATUS_CODES:
                wait_seconds = 2 ** (attempt - 1)  # 1s, then 2s, then 4s
                logger.warning(
                    "Temporary HTTP %d from %s. Retrying in %ds...",
                    response.status_code,
                    url,
                    wait_seconds,
                )
                if attempt < max_retries:
                    time.sleep(wait_seconds)
                    continue

            # 3. Permanent error (400, 401, 403, 404) or retries exhausted -> stop immediately
            response.raise_for_status()

        except httpx.TimeoutException:
            wait_seconds = 2 ** (attempt - 1)
            logger.warning(
                "Timed out after %.1fs (attempt %d/%d)", timeout, attempt, max_retries
            )
            if attempt < max_retries:
                time.sleep(wait_seconds)
                continue
            raise

        except httpx.RequestError as err:
            wait_seconds = 2 ** (attempt - 1)
            logger.warning("Network error: %s (attempt %d/%d)", err, attempt, max_retries)
            if attempt < max_retries:
                time.sleep(wait_seconds)
                continue
            raise

    raise RuntimeError(f"Failed to fetch {url} after {max_retries} attempts")
