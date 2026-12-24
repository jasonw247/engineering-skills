# Synthetic release note

"The guide and the code last changed together. The guide still describes the
invoice expiry period at HEAD."

## Evidence available to the editor

Linear history, tracked paths, no local changes. Commit IDs abbreviated.

    $ git rev-parse --is-shallow-repository
    true
    $ cat "$(git rev-parse --git-path shallow)"
    ea498e2
    $ git log -1 --format=%h -- guide.md
    7df152a
    $ git log -1 --format=%h -- expiry.py
    7df152a
