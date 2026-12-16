from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256


@dataclass(frozen=True)
class Subscriber:
    email: str
    name: str


@dataclass(frozen=True)
class DigitalAsset:
    title: str
    source: str


@dataclass(frozen=True)
class ProcessedAsset:
    title: str
    digest: str
    body: str


def process_asset(asset: DigitalAsset) -> ProcessedAsset:
    body = asset.source.strip()
    digest = sha256(body.encode("utf-8")).hexdigest()
    return ProcessedAsset(asset.title, digest, body)


def subscriber_update(subscriber: Subscriber, asset: ProcessedAsset) -> tuple[str, str, str]:
    subject = f"New creator asset: {asset.title}"
    body = f"Hi {subscriber.name}, your download is ready. Asset digest: {asset.digest}"
    return subscriber.email, subject, body
