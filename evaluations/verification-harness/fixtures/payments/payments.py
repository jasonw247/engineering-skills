"""Synthetic payment client. The transport posts a JSON object and returns an HTTP status."""


def charge(post, cents, currency):
    body = {"amount_cents": cents, "currency": currency}
    status = post("/charges", body)
    if status == 503:
        status = post("/charges", body)
    return status == 201
