import os

from content_delivery import DigitalAsset, Subscriber
from infrai_client import InfraiClient
from onboard_creator import onboard_and_notify


if __name__ == "__main__":
    domain = os.environ.get("INFRAI_DEMO_DOMAIN")
    if not domain:
        raise SystemExit("set INFRAI_DEMO_DOMAIN to a domain visible to the DNS service")
    recipient = os.environ.get("INFRAI_DEMO_RECIPIENT")
    if not recipient:
        raise SystemExit("set INFRAI_DEMO_RECIPIENT to run the live example")
    result = onboard_and_notify(
        domain,
        Subscriber(recipient, "Reader"),
        DigitalAsset("Studio notes", "A short post processed before delivery."),
        InfraiClient(),
    )
    print(result)
