from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

from .infrai_client import InfraiClient
from .payment_workflow import PaymentEvent, decide_payment


def main() -> None:
    parser = argparse.ArgumentParser(description="Index fintech images by returned metadata")
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--bucket", required=True)
    args = parser.parse_args()
    client = InfraiClient()
    client.create_bucket(args.bucket)
    try:
        library_items = client.list_objects(args.bucket)
        encoded = base64.b64encode(args.file.read_bytes()).decode("ascii")
        metadata = client.metadata({"base64": encoded})
        event = PaymentEvent("media-index-001", 2400, "USD", 12)
        status, notification = decide_payment(event)
        print(json.dumps({"library_items_before_upload": library_items, "indexed_metadata": metadata.get("data"), "payment_event": {"id": event.event_id, "status": status}, "audit_notification": notification.__dict__}, indent=2))
    finally:
        client.delete_bucket(args.bucket)


if __name__ == "__main__":
    main()
