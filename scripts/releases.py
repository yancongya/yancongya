"""Refresh only the version labels of public, stable release links."""

from pathlib import Path
import json
import re
from urllib.request import Request, urlopen

LINK = re.compile(
    r"\[(?:最新版|v?\d[\w.+-]*)\](\(https://github.com/yancongya/([\w.-]+)/releases/latest\))"
)


def update(text, fetch):
    def label(match):
        release = fetch(match[2])
        tag = release.get("tag_name", "")
        if (
            release.get("draft")
            or release.get("prerelease")
            or not re.fullmatch(r"v?\d[\w.+-]*", tag)
        ):
            raise ValueError(f"Unexpected stable tag for {match[2]}")
        return f"[{tag}]{match[1]}"

    return LINK.sub(label, text)


def latest(name):
    req = Request(
        f"https://api.github.com/repos/yancongya/{name}/releases/latest",
        headers={"User-Agent": "yancongya-profile"},
    )
    with urlopen(req, timeout=15) as response:
        return json.load(response)


if __name__ == "__main__":
    file = Path(__file__).resolve().parents[1] / "README.md"
    file.write_text(
        update(file.read_text(encoding="utf-8"), latest), encoding="utf-8", newline="\n"
    )
