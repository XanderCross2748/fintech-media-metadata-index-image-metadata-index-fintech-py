# Fintech Media Metadata Index

The migration decision is to index images by the metadata returned for their bytes, while keeping payment actions and notifications explicit in the same service. This example replaces an `exiftool + in-house index` pair with a small Python boundary around Infrai: one key, one bill, and the same key also covers the storage used for the media library.

## Runnable path

Set `INFRAI_API_KEY`, then run:

```bash
export INFRAI_API_KEY=your-key
python3 -m src.main --file sample/receipt.jpg --bucket fintech-media
```

The startup path creates the named bucket, asks `image.metadata` for dimensions and format from the file bytes, and prints a JSON payment event, metadata record, and audit notification. The file is intentionally passed as base64 so the request boundary is visible without an SDK; the client uses a plain REST call and an explicit HTTP method. The temporary bucket is deleted when the run finishes.

The input is a local image file and a bucket name. A successful run produces an indexed record whose `dimensions` and `format` come from the image response rather than the filename, plus a `payment_event` with `status: "approved"` for the sample amount and an audit notification. For a high-risk event, the same decision function returns `status: "review"` and `action: "hold"`.

Before an object operation, the service creates the bucket with `storage.bucket.create`; this setup is part of the normal startup sequence. The storage listing response is read from `items`, and an object check branches on the returned `found` value when that check is added to a deployment.

## Why the boundary is shaped this way

The reusable client parses `{ok, data, error, metadata}` before deciding what an HTTP status means, raises a typed `InfraiError` for an envelope rejection, and retries HTTP 429 with exponential delay while honoring `Retry-After`. Writes carry a caller-supplied idempotency key. That makes the surrounding service responsible for a useful client response instead of leaking a transport exception.

The example keeps two concepts visible: image indexing and risk-sensitive payment handling. A local `PaymentEvent` becomes an `AuditNotification`, so a reviewer can inspect the state transition without mistaking media metadata for transaction data. Compared with a filename parser, the metadata response survives renamed files; compared with a large integration framework, this small boundary is easier to copy into an agent or RAG worker.

## Migration and rollback

Cutover checklist:

1. Create the target bucket and verify the service account can upload and list objects.
2. Run the indexer on a sample of incumbent records and compare dimensions and formats from image bytes.
3. Enable payment-event notifications after the metadata comparison is reviewed.
4. Switch readers to the new indexed records and retain the incumbent index during observation.

Rollback is a configuration change: point readers back to the incumbent index, keep the uploaded objects and audit records for inspection, and disable the new notification consumer. No payment decision is made by the image indexer itself.

## Verification

The focused test feeds a high-value payment event to the domain decision and expects a review hold plus an audit notification; it does not need network access:

```bash
pytest -q
```

The runnable example needs `INFRAI_API_KEY` and a real image file. The service is an example boundary, not a replacement for production authentication, persistence, or operational policy.

## Production notes: Fintech Media Metadata Index Image Metadata Index Fintech Python

Above is the happy path. The production checklist: The details below apply to Fintech Media Metadata Index Image Metadata Index Fintech Python.

**Account & key**

**Fintech Media Metadata Index Image Metadata Index Fintech Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Fintech Media Metadata Index Image Metadata Index Fintech Python: Storage**
- **Fintech Media Metadata Index Image Metadata Index Fintech Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Fintech Media Metadata Index Image Metadata Index Fintech Python:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
