"""Select a public CompuTwin release and update only its three formula fields."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys

FORMULA = Path("Formula/computwin.rb")
REPO = "CompuTwin/computwin"
BASE = f"https://github.com/{REPO}/releases/download"
NUMBER = r"(0|[1-9][0-9]*)"
VERSION = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-preview\.{NUMBER})?")
FIELDS = re.compile(r'^  url "([^"\n]+)"\n  version "([^"\n]+)"\n  sha256 "([0-9a-f]{64})"$', re.M)


def order(version):
    match = VERSION.fullmatch(version)
    if not match:
        raise ValueError(f"Unsupported version {version!r}")
    major, minor, patch, preview = match.groups()
    return int(major), int(minor), int(patch), preview is None, int(preview or 0)


def archive(version):
    return f"computwin-{version}-aarch64-apple-darwin.tar.gz"


def url(version):
    return f"{BASE}/v{version}/{archive(version)}"


def parse(text):
    [(source, version, digest)] = FIELDS.findall(text)
    order(version)
    if source != url(version):
        raise ValueError("Unexpected download URL in formula")
    return version, digest


def render(text, version, digest):
    current, old_digest = parse(text)
    if order(version) < order(current):
        raise ValueError("Refusing a downgrade")
    if version == current and digest != old_digest:
        raise ValueError("Release bytes changed without a version bump")
    if not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Invalid SHA-256")
    fields = f'  url "{url(version)}"\n  version "{version}"\n  sha256 "{digest}"'
    return FIELDS.sub(fields, text)


def latest(releases):
    candidates = {}
    for release in releases:
        tag = release["tag_name"]
        if release["draft"] or not tag.startswith("v") or not VERSION.fullmatch(tag[1:]):
            continue
        candidates[order(tag[1:])] = release
    if not candidates:
        raise ValueError("No published CLI releases")
    item = candidates[max(candidates)]
    if item["prerelease"] != ("-preview." in item["tag_name"]):
        raise ValueError("Release channel does not match the tag")
    return item


def asset_hash(item, name):
    [asset] = [a for a in item["assets"] if a["name"] == name]
    digest = asset.get("digest") or ""
    if asset["state"] != "uploaded" or not re.fullmatch("sha256:[0-9a-f]{64}", digest):
        raise ValueError(f"Missing or unfinished asset {name}")
    return digest[7:]


def verify(item, binary, sidecar):
    name = archive(item["tag_name"][1:])
    digest = sha256(binary).hexdigest()
    if digest != asset_hash(item, name) or sha256(sidecar).hexdigest() != asset_hash(item, name + ".sha256"):
        raise ValueError("Downloaded asset differs from GitHub's digest")
    if sidecar != f"{digest}  {name}\n".encode():
        raise ValueError("Checksum file does not identify this archive")
    return digest


def already_tested(item, formula):
    # The release build tests the local tarball on its Mac. Only reuse that
    # result if the complete proposed formula matches, including its tests.
    digest = sha256(formula.encode()).hexdigest()
    marker = f"<!-- homebrew-formula-sha256: {digest} -->"
    return (item.get("author", {}).get("login") == "github-actions[bot]"
            and marker in (item.get("body") or "").splitlines())


def fetch(url):
    return subprocess.check_output(["curl", "--fail", "--silent", "--show-error", "--location",
                                    "--proto", "=https", "--retry", "3", "--max-time", "120", url])


def plan():
    # /releases/latest omits previews. Compare all published versions numerically.
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100"]))
    item = latest(entry for page in pages for entry in page)
    version = item["tag_name"][1:]
    text = FORMULA.read_text()
    digest = asset_hash(item, archive(version))
    candidate = render(text, version, digest)
    changed = candidate != text
    tested = already_tested(item, candidate)
    if changed or os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch":
        verify(item, fetch(url(version)), fetch(url(version) + ".sha256"))
    print(f"{parse(text)[0]} -> {version} ({'upgrade' if changed else 'already current'})")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print(f"tested={str(tested).lower()}", file=out)
        print(f"version={version}\ndigest={digest}\nchanged={str(changed).lower()}", file=out)


if __name__ == "__main__":
    if sys.argv[1:] == ["plan"]:
        plan()
    elif sys.argv[1:] == ["render"]:
        FORMULA.write_text(render(FORMULA.read_text(), os.environ["VERSION"], os.environ["DIGEST"]))
    else:
        sys.exit("usage: update.py plan|render")
