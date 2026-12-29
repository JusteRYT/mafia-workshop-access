"""Publish only the workshop schema. Do not copy upstream metadata or log names."""
import json
from pathlib import Path
import time
import unicodedata
import urllib.request

SOURCE = "https://gm.justyconnect.ru/mafia-patrons.json"


def validate(snapshot, now):
    if not isinstance(snapshot, dict) or set(snapshot) != {"version", "checkedAt", "validUntil", "tiers"}:
        raise ValueError("unexpected fields")
    if type(snapshot["version"]) is not int or snapshot["version"] != 1:
        raise ValueError("unsupported schema")
    checked, until = snapshot["checkedAt"], snapshot["validUntil"]
    if (type(checked) is not int or type(until) is not int or checked > now + 30
            or until != checked + 7200 or now >= until):
        raise ValueError("invalid or expired snapshot")
    tiers = snapshot["tiers"]
    if not isinstance(tiers, list) or len(tiers) != 3:
        raise ValueError("invalid tiers")
    seen = set()
    for tier in tiers:
        if not isinstance(tier, list):
            raise ValueError("invalid list")
        for name in tier:
            if (not isinstance(name, str) or not 1 <= len(name) <= 64 or name.strip() != name
                    or any(unicodedata.category(c) in {"Cc", "Cf", "Cs", "Zp", "Zl"} for c in name)
                    or name.casefold() in seen):
                raise ValueError("invalid or duplicate recipient")
            seen.add(name.casefold())
    body = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")) + "\n"
    if len(seen) > 4096 or len(body.encode("utf-16-le")) > 2 * 262144:
        raise ValueError("snapshot exceeds client limits")
    return body


def main():
    with urllib.request.urlopen(SOURCE, timeout=30) as response:
        if response.geturl() != SOURCE or response.headers.get_content_type() != "application/json":
            raise ValueError("unexpected origin")
        raw = response.read(1048577)
    if len(raw) > 1048576:
        raise ValueError("oversize response")
    body = validate(json.loads(raw.decode("utf-8")), int(time.time()))
    target = Path("site")
    target.mkdir()
    (target / "mafia-patrons.json").write_text(body, encoding="utf-8")


if __name__ == "__main__":
    main()
