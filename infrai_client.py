from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


@dataclass(frozen=True)
class Domain:
    domain: str
    zone_id: str


class InfraiClient:
    def __init__(self, base_url: str = "https://api.infrai.cc") -> None:
        self.base_url = base_url.rstrip("/")
        self.key = os.environ["INFRAI_API_KEY"]

    def request(self, method: str, path: str, query: Mapping[str, str] | None = None,
                body: Mapping[str, Any] | None = None) -> Any:
        url = f"{self.base_url}{path}"
        if query:
            url += "?" + urlencode(query)
        payload = None
        headers = {"Authorization": f"Bearer {self.key}", "Accept": "application/json"}
        if body is not None:
            import json
            payload = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        for attempt in range(4):
            try:
                with urlopen(Request(url, data=payload, headers=headers, method=method), timeout=20) as response:
                    status, raw = response.status, response.read()
            except HTTPError as error:
                status, raw = error.code, error.read()
            except URLError as error:
                if attempt == 3:
                    raise RuntimeError(f"transport failed: {error.reason}") from error
                time.sleep(2 ** attempt)
                continue
            import json
            envelope = json.loads(raw)
            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                raise InfraiError(detail.get("code", "REQUEST_REJECTED"), detail, status)
            if status == 429 and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            return envelope.get("data")
        raise RuntimeError("request retry budget exhausted")

    def domain(self, name: str) -> Domain:
        data = self.request("GET", "/v1/dns/domain/get", query={"domain": name})
        return Domain(name, str(data["zone_id"]))

    def put_record(self, zone_id: str, record_type: str, name: str, content: str) -> Any:
        return self.request("PUT", "/v1/dns/record/upsert", body={
            "zone_id": zone_id, "record_type": record_type, "name": name, "content": content,
        })

    def verify_domain(self, name: str) -> str:
        data = self.request("POST", "/v1/email/domain/verify", body={"domain": name})
        return str(data["verification"]["status"])

    def send_update(self, to: str, subject: str, body: str) -> str:
        data = self.request("POST", "/v1/email/send", body={"to": to, "subject": subject, "body": body})
        return str(data["message_id"])
