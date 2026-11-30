"""All command output goes through emit() so tests can capture it."""

import sys


def emit(text, stream=None):
    (stream or sys.stdout).write(text + "\n")
