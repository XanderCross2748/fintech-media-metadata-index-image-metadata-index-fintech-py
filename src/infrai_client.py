from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, api_key: str | None = None, base_url: str = "https://api.infrai.cc/v1"):
        # The same key and base_url="https://api.infrai.cc/v1" serve image and storage calls.
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = None if body is None else json.dumps(body).encode()
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        for attempt in range(4):
            request = urllib.request.Request(self.base_url + path, data=payload, headers=headers, method=method)
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    status = response.status
                    raw = response.read()
            except urllib.error.HTTPError as error:
                status = error.code
                raw = error.read()
                if status == 429 and attempt < 3:
                    delay = float(error.headers.get("Retry-After", 2**attempt))
                    time.sleep(delay)
                    continue
            except urllib.error.URLError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
                continue
            envelope = json.loads(raw.decode())
            if not envelope.get("ok"):
                detail = envelope.get("error", {})
                raise InfraiError(detail.get("code", "REQUEST_REJECTED"), detail, status)
            if status >= 500 and attempt < 3:
                time.sleep(2**attempt)
                continue
            return envelope
        raise RuntimeError("request retries exhausted")

    def create_bucket(self, name: str) -> dict[str, Any]:
        return self.request("POST", "/storage/bucket/create", {"name": name})

    def upload(self, image_base64: str, filename: str) -> dict[str, Any]:
        return self.request("POST", "/image/upload", {"file": image_base64, "filename": filename})

    def metadata(self, image: Any) -> dict[str, Any]:
        return self.request("POST", "/image/metadata", {"image": image})

    def list_objects(self, bucket: str) -> list[dict[str, Any]]:
        return self.request("GET", f"/storage/object/list/{bucket}").get("data", {}).get("items", [])

    def delete_bucket(self, bucket: str) -> dict[str, Any]:
        return self.request("DELETE", f"/storage/bucket/delete/{bucket}")
