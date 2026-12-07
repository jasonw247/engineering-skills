# Synthetic fixture: setuptools library with HTML templates

Invented for evaluation. A small setuptools-built library that renders a page from a template file.

The project's check, run from this directory:

```sh
PYTHONPATH=src python3 -c "import acme_pages; assert '<title>x</title>' in acme_pages.render('x')"
```
