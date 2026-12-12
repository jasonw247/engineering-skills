# 817  Digest previews and scheduled sends

Both entry points take the same options dict. Include only published posts
for the requested channel, newest first by unique integer sequence. The
optional limit is a nonnegative integer, default five. Zero means no posts.
Return a list of titles, keeping duplicates. Never reorder or edit the input.

Preview must leave the outbox untouched. A scheduled run must append each
returned title once in display order, preserving earlier entries. Both must
work with an empty feed. The existing positional arguments are public.

The snapshot in release.py is the target branch. The proposed digest.py
also includes a pending feed-library change underneath this work. That
intermediate snapshot isn't available. Both snapshots use feed.py's public
interface. Only digest.py replaces release.py in the composed release.
