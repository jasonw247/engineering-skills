"""Synthetic fixture: renders a page from a packaged template."""

from importlib.resources import files


def render(title: str) -> str:
    template = files(__package__).joinpath("templates/index.html").read_text(encoding="utf-8")
    return template.replace("{{ title }}", title)
