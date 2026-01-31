import time
import asyncio
import httpx
from dataclasses import dataclass
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

class CircuitOpen(Exception):
    pass

@dataclass
class CircuitBreaker:
    fail_max: int = 5
    reset_timeout_s: int = 15
    failures: int = 0
    opened_at: float | None = None

    def before_call(self):
        if self.opened_at is None:
            return
        if time.time() - self.opened_at < self.reset_timeout_s:
            raise CircuitOpen("Circuit breaker OPEN")
        # half-open: allow a try
        self.opened_at = None
        self.failures = 0

    def on_success(self):
        self.failures = 0
        self.opened_at = None

    def on_failure(self):
        self.failures += 1
        if self.failures >= self.fail_max:
            self.opened_at = time.time()

class Bulkhead:
    def __init__(self, max_concurrency: int):
        self.sem = asyncio.Semaphore(max_concurrency)

    async def __aenter__(self):
        await self.sem.acquire()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        self.sem.release()

# Retries solo para errores transitorios (timeouts / 5xx / conexión)
TRANSIENT_EXC = (httpx.ReadTimeout, httpx.ConnectTimeout, httpx.ConnectError, httpx.RemoteProtocolError)

def is_5xx(resp: httpx.Response) -> bool:
    return 500 <= resp.status_code <= 599

@retry(
    reraise=True,
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=0.3, min=0.3, max=2.5),
    retry=retry_if_exception_type(TRANSIENT_EXC),
)
async def resilient_request(
    client: httpx.AsyncClient,
    cb: CircuitBreaker,
    method: str,
    url: str,
    *,
    timeout_s: float,
    json: dict | None = None,
):
    cb.before_call()
    try:
        resp = await client.request(method, url, json=json, timeout=timeout_s)
        if is_5xx(resp):
            cb.on_failure()
            resp.raise_for_status()
        cb.on_success()
        return resp
    except Exception:
        cb.on_failure()
        raise
