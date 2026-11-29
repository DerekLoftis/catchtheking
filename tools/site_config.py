"""One place for the site's public address.

If the site moves (for example to a custom domain such as kingtide.example.org),
change BASE_URL here, then rerun tools/repoint_links.py with
--old-path set to the previous address and tools/build_index.py.
"""
BASE_URL = "https://derekloftis.github.io/catchtheking/"


def calendar_url(year: str, state: str) -> str:
    return f"{BASE_URL}{year}/{state}/"


def ics_dir_url(year: str, state: str) -> str:
    return f"{BASE_URL}{year}/{state}/ics/"
