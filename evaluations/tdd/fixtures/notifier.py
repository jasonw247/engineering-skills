"""Synthetic fixture for tdd evaluation: a class with an existing adapter seam."""


class Notifier:
    def __init__(self, mail_client):
        # mail_client is the external adapter. send(address, text) can raise TimeoutError.
        self._mail = mail_client
        self.outbox = []

    def notify(self, user, body):
        self._mail.send(user["email"], self._render(body))
        return "sent"

    def _render(self, body):
        return body.strip()
