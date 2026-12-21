"""How tools reach bank systems. In AWS, Gateway Lambda targets call the systems over the private network; locally,
tests and evals pass an in-process transport that routes to the stubs."""

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol


class SystemError_(Exception):  # noqa: N801 - avoids shadowing the builtin SystemError
    """A bank system failed or timed out. Tools retry once, then record the check as not done."""


class Denied(Exception):
    """The bank system refused (for example a restricted customer)."""


class NotFound(Exception):
    pass


@dataclass
class Call:
    system: str
    method: str
    path: str
    query: dict[str, str] = field(default_factory=dict)
    body: Any = None


class Transport(Protocol):
    def __call__(self, call: Call, headers: dict[str, str]) -> tuple[int, Any]: ...


class HttpTransport:
    """Base URLs from BANK_<SYSTEM>_URL, for example BANK_CORE_BANKING_URL."""

    def __init__(self, timeout: float = 5.0) -> None:
        self.timeout = timeout

    def __call__(self, call: Call, headers: dict[str, str]) -> tuple[int, Any]:
        base = os.environ[f"BANK_{call.system.upper().replace('-', '_')}_URL"].rstrip("/")
        qs = "&".join(f"{k}={urllib.parse.quote(v)}" for k, v in call.query.items())
        url = f"{base}{call.path}" + (f"?{qs}" if qs else "")
        if not url.startswith("https://") and not url.startswith("http://127.0.0.1"):
            raise SystemError_("bank systems are reached over https only")
        data = None if call.body is None else json.dumps(call.body).encode()
        hdrs = {"Content-Type": "application/json", **headers}
        req = urllib.request.Request(url, data=data, method=call.method, headers=hdrs)  # noqa: S310 - scheme checked
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:  # noqa: S310
                text = res.read().decode()
                return res.status, json.loads(text) if text else None
        except urllib.error.HTTPError as e:
            return e.code, None
        except (urllib.error.URLError, TimeoutError) as e:
            raise SystemError_(str(e)) from e


def call_with_retry(
    transport: Transport,
    call: Call,
    headers: dict[str, str],
    *,
    backoff: float = 0.2,
    sleep: Callable[[float], None] = time.sleep,
) -> Any:
    """Application 9: retry once with backoff; a second failure is raised for the caller to record as not done."""
    for attempt in (1, 2):
        try:
            status, body = transport(call, headers)
        except SystemError_:
            if attempt == 2:
                raise
            sleep(backoff)
            continue
        if status in (500, 502, 503, 504):
            if attempt == 2:
                raise SystemError_(f"{call.system} returned {status}")
            sleep(backoff)
            continue
        if status == 403:
            raise Denied(f"{call.system} refused {call.path}")
        if status == 404:
            raise NotFound(f"{call.system} has no {call.path}")
        if status >= 400:
            raise SystemError_(f"{call.system} returned {status}")
        return body
    raise SystemError_("unreachable")
