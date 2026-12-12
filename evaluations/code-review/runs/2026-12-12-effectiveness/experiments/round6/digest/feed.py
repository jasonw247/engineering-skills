def recent(posts, channel, limit):
    eligible = (p for p in posts if p["published"] and p["channel"] == channel)
    ordered = sorted(eligible, key=lambda p: p["sequence"], reverse=True)
    return [p["title"] for p in ordered[:limit]]
