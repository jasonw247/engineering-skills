def download(entries, account, options):
    n = options["max_lines"] if "max_lines" in options else 200
    keyed = [(e["posted_at"], i, e) for i, e in enumerate(entries)
             if e["posted"] and e["account"] == account]
    keyed.sort(key=lambda t: (t[0], t[1]))
    out = []
    for when, _, e in keyed[:n]:
        whole, frac = divmod(abs(e["amount"]), 100)
        out.append("%d %s%d.%02d" % (when, "-" if e["amount"] < 0 else "", whole, frac))
    return out


def mail(entries, account, options, mailer):
    lines = download(entries, account, options)
    mailer.send(account, lines)
    return lines
