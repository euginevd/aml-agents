"""A tiny request router shared by the local server, the Lambda adapter and in-process calls from tests."""

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Request:
    method: str
    path: str
    query: dict[str, str] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)
    body: Any = None

    @property
    def analyst(self) -> str | None:
        return {k.lower(): v for k, v in self.headers.items()}.get("x-on-behalf-of")


@dataclass
class Response:
    status: int
    body: Any = None


class HttpError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


Handler = Callable[..., Response]


class Router:
    def __init__(self) -> None:
        self.routes: list[tuple[str, re.Pattern[str], Handler]] = []

    def add(self, method: str, pattern: str, handler: Handler) -> None:
        regex = re.compile("^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", pattern) + "$")
        self.routes.append((method, regex, handler))

    def __call__(self, req: Request) -> Response:
        for method, regex, handler in self.routes:
            m = regex.match(req.path)
            if m and method == req.method:
                try:
                    return handler(req, **m.groupdict())
                except HttpError as e:
                    return Response(e.status, {"error": str(e)})
        return Response(404, {"error": f"no route for {req.method} {req.path}"})
