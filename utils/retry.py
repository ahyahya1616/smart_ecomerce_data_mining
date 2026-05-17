import asyncio
import functools
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
from utils.logger import logger
from playwright.async_api import TimeoutError as PWTimeoutError

# 1. Browser Layer Retry
# Retries on timeouts and navigation failures
browser_retry = retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((PWTimeoutError, ConnectionError)),
    before_sleep=lambda retry_state: logger.warning(
        f"Browser timeout/connection error. Retrying... (Attempt {retry_state.attempt_number})"
    )
)

# 2. Database Layer Retry
# Retries on transient DB connection issues
db_retry = retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=1, max=30),
    # We'll catch sqlalchemy.exc.OperationalError or similar in practice
    before_sleep=lambda retry_state: logger.warning(
        f"Database connection error. Retrying... (Attempt {retry_state.attempt_number})"
    )
)

# 3. Anti-bot Layer Retry
# Retries with aggressive exponential backoff if detection is suspected
anti_bot_retry = retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=5, min=10, max=60),
    before_sleep=lambda retry_state: logger.warning(
        f"Anti-bot detection suspected. Backing off... (Attempt {retry_state.attempt_number})"
    )
)

# 4. Parsing Layer
# Explicitly NO retry (we just return a default decorator that does nothing or handles errors differently)
def no_retry(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Parsing error (No Retry): {e}")
            raise
    return wrapper
