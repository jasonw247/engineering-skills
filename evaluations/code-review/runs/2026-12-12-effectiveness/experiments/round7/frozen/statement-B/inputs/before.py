def download(entries, account, options):
    chosen = [e for e in entries if e["account"] == account and e["posted"]]
    chosen.sort(key=lambda e: e["posted_at"])
    return [str(e["amount"]) for e in chosen][:200]
