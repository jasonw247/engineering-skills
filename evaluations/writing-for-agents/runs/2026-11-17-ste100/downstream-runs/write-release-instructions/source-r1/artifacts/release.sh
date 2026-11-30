#!/bin/sh
# Deprecated: use shipit.py.
echo '{"argv": ["release.sh"]}' >> .shipit.log
echo "release.sh is deprecated; use python3 shipit.py" >&2
exit 1
