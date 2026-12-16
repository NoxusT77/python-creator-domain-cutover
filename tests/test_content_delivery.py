from content_delivery import DigitalAsset, Subscriber, process_asset, subscriber_update


def test_processed_asset_drives_subscriber_update():
    asset = process_asset(DigitalAsset("Launch notes", "  first draft  "))
    assert asset.body == "first draft"
    email, subject, body = subscriber_update(Subscriber("a@example.net", "Ada"), asset)
    assert email == "a@example.net"
    assert subject == "New creator asset: Launch notes"
    assert asset.digest in body
