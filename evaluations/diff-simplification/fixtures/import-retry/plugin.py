"""Synthetic fixture: a direct caller that does not go through the HTTP handler."""

from importer import import_rows


def nightly_restock(store, rows, run_date):
    return import_rows(store, rows, "restock-" + run_date)
