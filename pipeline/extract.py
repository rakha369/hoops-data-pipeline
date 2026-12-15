"""Extract: download the source CSV once, keep it immutable in the raw layer with a checksum."""
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from .config import RAW, SOURCE_NAME, SOURCE_URL


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract(url: str = SOURCE_URL, raw_dir: Path = RAW, force: bool = False) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    target = raw_dir / SOURCE_NAME
    if force or not target.exists():
        tmp = target.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(target)
    manifest = {
        "source": url,
        "file": target.name,
        "bytes": target.stat().st_size,
        "sha256": sha256(target),
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (raw_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return target
