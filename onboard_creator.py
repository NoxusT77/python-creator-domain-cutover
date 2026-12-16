from __future__ import annotations

from dataclasses import dataclass

from content_delivery import DigitalAsset, Subscriber, process_asset, subscriber_update
from infrai_client import InfraiClient


@dataclass(frozen=True)
class OnboardingResult:
    domain: str
    zone_id: str
    verification_status: str
    message_id: str
    asset_digest: str


def onboard_and_notify(domain_name: str, subscriber: Subscriber, asset: DigitalAsset,
                       client: InfraiClient) -> OnboardingResult:
    domain = client.domain(domain_name)
    for record_type, name, content in (
        ("TXT", domain_name, "v=spf1 include:send.infrai.cc ~all"),
        ("CNAME", "selector1._domainkey." + domain_name, "selector1.dkim.infrai.cc"),
        ("TXT", "_dmarc." + domain_name, "v=DMARC1; p=none"),
    ):
        client.put_record(domain.zone_id, record_type, name, content)
    status = client.verify_domain(domain_name)
    processed = process_asset(asset)
    to, subject, body = subscriber_update(subscriber, processed)
    message_id = client.send_update(to, subject, body)
    return OnboardingResult(domain_name, domain.zone_id, status, message_id, processed.digest)
