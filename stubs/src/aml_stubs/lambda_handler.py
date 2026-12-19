"""API Gateway (HTTP API, payload 2.0) adapter: one Lambda per stub, picked by the STUB_SYSTEM variable.

Deployed only when the `stubs` deploy flag is on (dev, test, sandbox), and blocked in prod by a precondition.
"""

import json
import os
from typing import Any

from aml_stubs.app import make_bank
from aml_stubs.http import Request

_bank = None


def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    global _bank
    _bank = _bank or make_bank()
    http = event["requestContext"]["http"]
    body = event.get("body")
    req = Request(
        method=http["method"],
        path=event.get("rawPath", "/"),
        query=event.get("queryStringParameters") or {},
        headers=event.get("headers") or {},
        body=json.loads(body) if body else None,
    )
    res = _bank.route(os.environ["STUB_SYSTEM"], req)
    return {
        "statusCode": res.status,
        "headers": {"Content-Type": "application/json"},
        "body": "" if res.body is None else json.dumps(res.body),
    }
