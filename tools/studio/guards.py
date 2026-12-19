"""Guards for the Studio server (docs/ui-plan.md, section 3). Each one is an endpoint check with a test in
tests/check_studio_guards.py."""
import re
from pathlib import Path

CARD_PREFIXES = ("/run/media", "/media", "/mnt/sdcard")


def on_card(path):
    """True for anything under a removable-media mount (the Tonverk card)."""
    p = str(Path(path).expanduser().resolve())
    return any(p == c or p.startswith(c + "/") for c in CARD_PREFIXES)


def safe_path(value, roots, allow_card=False):
    """Resolve a user-supplied path; it must sit inside one of `roots`. Returns a Path or raises ValueError."""
    p = Path(str(value)).expanduser().resolve()
    if not allow_card and on_card(p):
        raise ValueError("the card is never a target here; work on a local backup")
    if not any(p == Path(r).resolve() or p.is_relative_to(Path(r).resolve()) for r in roots):
        raise ValueError(f"{p} is outside the folders the page may use")
    return p


def host_ok(host_header, port):
    """Only the loopback names with our port (a page elsewhere that rebinds its DNS name to 127.0.0.1 fails this)."""
    return (host_header or "") in (f"127.0.0.1:{port}", f"localhost:{port}")


def post_ok(headers):
    """Only requests from our own page: a page elsewhere cannot set this header without a CORS preflight."""
    return headers.get("X-Tvai") == "1"


STATIC_NAME = re.compile(r"^[A-Za-z0-9_.-]+\.(html|css|js|svg|png)$")


def static_name_ok(name):
    return bool(STATIC_NAME.match(name)) and ".." not in name
