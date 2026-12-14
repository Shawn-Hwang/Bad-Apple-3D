"""Fetch pinned archives into .tools only. Reads from a local cache if present."""
import hashlib
import json
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

td = Path(".tools")
td.mkdir(exist_ok=True)
wheels = {
    "ffmpeg": ("imageio-ffmpeg", "0.8.2", "ffmpeg.whl", "ffmpeg_pkg",
               "4749aa8d7c46c0c194373e97d0dba0b8cee66cd1c4fcea84a91ac37d46f79dc1"),
    "compiler": ("ziglang", "0.13.0", "ziglang-0.13.0-py3-none-manylinux_2_12_x86_64.manylinux2010_x86_64.musllinux_1_1_x86_64.whl", "compiler",
                 "3ce0c9f16547e5d61b32e0d226926e9a2552ef4b91fccf7ab5ea1a623a77824b"),
    "imaging": ("Pillow", "11.3.0", "pillow-11.3.0-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.whl", "lib",
                "91da1d88226663594e3f6b4b8c3c8d85bd504117d043740a8e0ec449087cc494")
}


def check(file, expected):
    with file.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Incorrect SHA-256 for {file}. Move it out of .tools before retrying.")


def fetch(file, url, expected):
    tmp = file.with_suffix(".part")
    urllib.request.urlretrieve(url, tmp)
    check(tmp, expected)
    tmp.replace(file)


def wheel(key):
    name, version, filename, dest, digest = wheels[key]
    file = td / filename
    if not file.exists():
        with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=30) as r:
            files = json.load(r)["urls"]
        url = next((x["url"] for x in files if x["digests"]["sha256"] == digest), None)
        if not url:
            raise RuntimeError(f"Cannot find pinned {name} {version} wheel.")
        fetch(file, url, digest)
    check(file, digest)
    with zipfile.ZipFile(file) as archive:
        archive.extractall(td / dest)
    if key == "compiler":
        (td / "compiler/ziglang/zig").chmod(0o755)
    if key == "ffmpeg":
        binary = next((td / "ffmpeg_pkg/imageio_ffmpeg/binaries").glob("ffmpeg-*"))
        binary.chmod(0o755)
        (td / "ffmpeg").symlink_to(binary.relative_to(td))


def blender():
    path = td / "blender-4.5.17-linux-x64.tar.xz"
    sha = "b7d09d1aa7c346fed1e56390e815dbf1589d47324734fbad9e2007fe75ca0b8d"
    if not path.exists():
        fetch(path, "https://download.blender.org/release/Blender4.5/" + path.name, sha)
    check(path, sha)
    with tarfile.open(path) as archive:
        archive.extractall(td, filter="data")
    (td / "blender").symlink_to("blender-4.5.17-linux-x64/blender")


if __name__ == "__main__":
    for target in sys.argv[1:] or ["blender", "ffmpeg", "imaging", "compiler"]:
        if target == "blender":
            blender()
        else:
            wheel(target)
