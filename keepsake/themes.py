"""Read bundled interface themes as data. Only the gallery needs the catalog."""
import json
import logging
import re
from functools import lru_cache
from pathlib import Path

DEFAULT = "classic"
TOKENS = frozenset("""paper ink muted accent line surface field input-line action action-ink
                      action-hover soft hover chip track pin gold""".split())


def validate(theme):
    if not isinstance(theme, dict) or set(theme) != {"version", "name", "layout", "font", "colors"}:
        raise ValueError("Unexpected interface theme fields.")
    if type(theme["version"]) is not int or theme["version"] != 1:
        raise ValueError("Unsupported interface theme version.")
    name = theme["name"]
    if not isinstance(name, str) or not name.isprintable() or not name.strip() or len(name) > 40:
        raise ValueError("Invalid interface theme name.")
    if theme["layout"] not in ("cabinet", "list", "album") or theme["font"] not in ("serif", "sans"):
        raise ValueError("Unknown layout or font.")
    colors = theme["colors"]
    if not isinstance(colors, dict) or colors.keys() != TOKENS:
        raise ValueError("Expected one pair per interface color.")
    for pair in colors.values():
        if (not isinstance(pair, list) or len(pair) != 2
                or any(not isinstance(c, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in pair)):
            raise ValueError("Colors must be light and dark hex pairs.")


@lru_cache(maxsize=1)
def catalog():
    return _load(Path(__file__).with_name("themes"))


def _load(folder):
    result = {}
    for path in sorted(folder.glob("*.json")):
        try:
            if not re.fullmatch(r"[a-z][a-z0-9-]{0,39}", path.stem):
                raise ValueError("Invalid interface theme ID.")
            theme = json.loads(path.read_text(encoding="utf-8"))
            validate(theme)
        except (OSError, ValueError, RecursionError) as exc:
            logging.warning("Ignoring interface theme %r (%s)", path.name, exc)
            continue
        result[path.stem] = theme
    if DEFAULT not in result:
        raise ValueError("Missing default theme.")
    return result
