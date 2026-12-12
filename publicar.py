#!/usr/bin/env python3
"""Build the committed Hugo site and deploy its static files over SSH."""

import argparse
import shutil
import subprocess
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent
HOST = "cdn.bynario.com"
BASE_URL = f"https://{HOST}/"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hugo", default="hugo")
    args = parser.parse_args()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT)

    revision = git("rev-parse", "--short=12", "HEAD").decode().strip()
    with TemporaryDirectory(prefix="tech-news-week-") as work:
        work = Path(work)
        source = work / "source"
        source.mkdir()
        git_archive = work / "source.tar"
        subprocess.run(["git", "archive", "-o", str(git_archive), "HEAD"], cwd=ROOT, check=True)
        with tarfile.open(git_archive) as archive:
            archive.extractall(source)

        site = work / "site"
        subprocess.run([
            args.hugo, "--source", str(source), "--baseURL", BASE_URL,
            "--destination", str(site), "--noBuildLock",
        ], check=True)
        package = work / "site.zip"
        with ZipFile(package, "w", compression=ZIP_DEFLATED) as archive:
            for path in sorted(site.rglob("*")):
                if path.is_symlink():
                    raise ValueError(f"Unexpected symlink in the build: {path}")
                if path.is_file():
                    archive.write(path, path.relative_to(site).as_posix())

        upload = work / "upload"
        with upload.open("wb") as stream, package.open("rb") as archive:
            stream.write((revision + "\n").encode("ascii"))
            shutil.copyfileobj(archive, stream)
        with upload.open("rb") as payload:
            subprocess.run([
                "ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
                "-o", "ConnectTimeout=8", HOST, "sudo -n -- /usr/local/sbin/tech-news-week-publish",
            ], stdin=payload, check=True)


if __name__ == "__main__":
    main()
