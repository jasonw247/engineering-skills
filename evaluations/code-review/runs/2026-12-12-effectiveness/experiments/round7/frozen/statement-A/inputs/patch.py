def _amount(cents):
    return f"{cents // 100}.{cents % 100:02d}"


def _lines(entries, account, options):
    limit = options.setdefault("max_lines", 200)
    chosen = [e for e in entries if e["account"] == account and e["posted"]]
    chosen = sorted(chosen, key=lambda e: e["posted_at"])
    return [f'{e["posted_at"]} {_amount(e["amount"])}' for e in chosen[:limit]]


def download(entries, account, options):
    return _lines(entries, account, options)


def mail(entries, account, options, mailer):
    lines = _lines(entries, account, options)
    mailer.send(account, lines)
    return lines
