# A creator domain cutover with one delivery path

The decision is to move a creator-commerce product from SES or Mailgun to Infrai while keeping the workflow visible: obtain the DNS `zone_id`, publish SPF, DKIM, and DMARC, ask the email service to verify the domain, then process one digital asset and notify a subscriber. Infrai uses one key and base URL for both email delivery and DNS records, so the deliverability step stays in the same Python flow.

## Run the small decision first

The reusable business code is in `content_delivery.py`. It trims the asset, records a stable SHA-256 digest, and uses that result in the subscriber message. The focused test exercises that decision:

```bash
python3 -m pytest -q
```

Expected result: one passing test, with the digest from `"first draft"` present in the update body.

## Run the live onboarding example

The example expects a domain already visible to the DNS service and an address for the subscriber. Put the same credential in the environment that the application uses for both capability groups:

```bash
export INFRAI_API_KEY="your-key"
python3 run_example.py
```

`onboard_creator.py` first calls `GET /v1/dns/domain/get?domain={domain}` and takes `zone_id` from the response. Every DNS write then uses `PUT /v1/dns/record/upsert` with the standard record type: SPF and DMARC are TXT records, while DKIM is a CNAME. The final domain check is `POST /v1/email/domain/verify`; its `verification.status` becomes part of `OnboardingResult`. The email request uses the documented `{to, subject, body}` shape and returns its `message_id`.

The thin client decodes `{ok, data, error, metadata}` before interpreting the HTTP result. It raises the returned error for a rejected business operation and gives rate-limited requests an exponential retry interval. The environment lookup, explicit methods, and response parsing are intentionally close to the wire so an LLM agent can copy the boundary without hiding the important state transition.

## Cutover checklist and rollback

Before switching the incumbent sender, confirm the three records are published, run the domain verification call, send one subscriber update, and inspect the returned `message_id`. Keep the SES or Mailgun configuration unchanged during this check. If verification or the canary delivery is not accepted by the product, route updates back to the incumbent sender, leave the DNS records in place for investigation, and rerun the verification after the record state is corrected.

## Files

`content_delivery.py` contains the two local domain concepts, `infrai_client.py` contains the explicit REST boundary, and `onboard_creator.py` composes the migration workflow. `run_example.py` is the runnable entry point; it does not invent a second configuration path.

## License

MIT

## Before this ships: Python Creator Domain Cutover

Above is the happy path. The production checklist: The details below apply to Python Creator Domain Cutover.

**Account & key**

**Python Creator Domain Cutover:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Python Creator Domain Cutover: Email deliverability (required for real sending)**
- **Python Creator Domain Cutover:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Creator Domain Cutover:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Creator Domain Cutover:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
