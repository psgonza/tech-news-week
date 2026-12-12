#!/usr/bin/python3
import fcntl
import io
import os
import re
import shutil
import sys
import urllib.request
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if len(sys.argv) != 1:
    raise SystemExit("Arguments are not allowed")
root = Path("/var/www/tech-news-week")
revision = sys.stdin.buffer.readline(14).decode("ascii").removesuffix("\n")
if not re.fullmatch(r"[a-f0-9]{12}", revision):
    raise SystemExit("Invalid Git revision")
max_upload = 16 * 1024 * 1024
payload = sys.stdin.buffer.read(max_upload + 1)
if len(payload) > max_upload:
    raise SystemExit("Site upload exceeds 16 MiB")
os.umask(0o022)
with (root / ".deploy.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    current = root / "current"
    previous = os.readlink(current)
    if not re.fullmatch(r"releases/[a-f0-9]{12}", previous):
        raise SystemExit("Unexpected current release path")
    target = f"releases/{revision}"
    with TemporaryDirectory(prefix=".publish-", dir=root) as work:
        work = Path(work)
        candidate = work / "html"
        candidate.mkdir(mode=0o755)
        with ZipFile(io.BytesIO(payload)) as archive:
            entries = archive.infolist()
            if len(entries) > 4096 or sum(entry.file_size for entry in entries) > 64 * 1024 * 1024:
                raise ValueError("Site archive exceeds the file or size limit")
            for entry in entries:
                name = PurePosixPath(entry.filename)
                if entry.is_dir() or name.is_absolute() or not name.parts or any(
                    part.startswith(".") or "\\" in part for part in name.parts
                ):
                    raise ValueError(f"Unexpected archive entry: {entry.filename}")
                destination = candidate / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(entry) as incoming, destination.open("xb") as outgoing:
                    shutil.copyfileobj(incoming, outgoing)
        pages = ("index.html", "es/index.html")
        expected = [(candidate / page).read_bytes() for page in pages]
        release = root / target
        if release.exists():
            if [(release / page).read_bytes() for page in pages] != expected:
                raise ValueError("Existing release differs from the build")
        else:
            candidate.rename(release)

        def switch(path):
            change = work / "current"
            change.symlink_to(path)
            os.replace(change, current)

        switch(target)
        try:
            for path, body in zip(("/", "/es/"), expected):
                request = urllib.request.Request("https://cdn.bynario.com" + path, headers={"Cache-Control": "no-cache"})
                with urllib.request.urlopen(request, timeout=8) as response:
                    if response.status != 200 or response.read() != body:
                        raise RuntimeError(f"Unexpected response at {path}")
                    print(f"HTTPS 200 {path}")
        except Exception:
            switch(previous)
            raise
print(f"Published {revision}")
