"""Build Catalog.json (contracts/release-catalog.json) from a Binaries folder.

    python scripts/gen_catalog.py <Binaries dir> --tag VB09-01 [--out Catalog.json] [--published ISO]
                                  [--body-file release-body.md]

Reads each SoftRF-nrf52-s140v<N>.zip's manifest.json for softdevice_req and hashes the .zip and
.uf2. With --body-file (the GitHub release body), release.body is that text without its
'### Files' section, and release.notes are the bold leads of its '## Highlights' bullets (else of
every bullet). Without it, notes come from <Binaries>/version.json when present.

Standard library only. The SoftRF-T1000 release workflow runs a byte-identical copy at
.github/scripts/gen_catalog.py (this repo is private, so the workflow can't fetch it); check.py
fails if the two differ. Edit here, then copy.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import zipfile
from datetime import datetime, timezone

BASE_URL = "https://raw.githubusercontent.com/slash-bit/SoftRF-T1000/main/Binaries/"
FWID_TO_SD = {182: "6.1.1", 291: "7.3.0"}
# VB09-01 onwards: one image per SoftDevice. The T-Echo has no S140 7.3.0 bootloader, so it
# only runs the 6.1.1 build.
APP_BOARDS = {"6.1.1": ["T1000E", "X1", "T-Echo", "TN-M3"], "7.3.0": ["T1000E", "X1", "TN-M3"]}
APP = re.compile(r"^SoftRF-nrf52-s140v(\d)\.zip$")
TAG = re.compile(r"^VB0*(\d+)-[a-z]*(\d+)$")


def file_entry(path):
    with open(path, "rb") as f:
        data = f.read()
    return {"file": os.path.basename(path), "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def sd_req(path):
    with zipfile.ZipFile(path) as z:
        m = json.loads(z.read("manifest.json"))
    return m["manifest"]["application"]["init_packet_data"]["softdevice_req"]


BOLD_LEAD = re.compile(r"^\s*[-*]\s*\*\*(.+?)\*\*", re.M)
SECTION = re.compile(r"^#{1,6}\s+(.*)$", re.M)


def body_and_notes(body):
    """The release body without its generated Files section, and its headline notes."""
    body = body.replace("\r\n", "\n")
    cuts = [0] + [m.start() for m in SECTION.finditer(body)] + [len(body)]
    parts = [body[a:b] for a, b in zip(cuts, cuts[1:]) if b > a]

    def heading(part):
        m = SECTION.match(part)
        return m.group(1).strip().lower() if m else None

    kept = [p for p in parts if heading(p) != "files"]
    highlights = [p for p in kept if heading(p) == "highlights"]
    leads = BOLD_LEAD.findall(highlights[0] if highlights else "".join(kept))
    return "".join(kept).strip() + "\n", [re.sub(r"[:.]\s*$", "", n.strip()) for n in leads]


def build(binaries, tag, published=None, body=None):
    m = TAG.match(tag)
    if not m:
        raise SystemExit(f"tag {tag} is not VBnn-NN / VBnnn-xNN")
    major, n = int(m.group(1)), int(m.group(2))
    notes = []
    vj = os.path.join(binaries, "version.json")
    if body is not None:
        body, notes = body_and_notes(body)
    elif os.path.exists(vj):
        with open(vj, encoding="utf-8") as f:
            v = json.load(f)
        if v.get("versionName") == f"SoftRF-{tag}" and v.get("notes"):
            notes = [s.strip() for s in v["notes"].split(";") if s.strip()]
    packages = []
    for name in sorted(os.listdir(binaries)):
        am = APP.match(name)
        if not am:
            continue
        zpath = os.path.join(binaries, name)
        reqs = sd_req(zpath)
        sds = {FWID_TO_SD[r] for r in reqs if r in FWID_TO_SD}
        if len(sds) != 1:
            raise SystemExit(f"{name}: softdevice_req {reqs} does not name exactly one known SoftDevice")
        formats = {"zip": file_entry(zpath)}
        uf2 = zpath[:-4] + ".uf2"
        if os.path.exists(uf2):
            formats["uf2"] = file_entry(uf2)
        sd = sds.pop()
        packages.append({
            "id": f"softrf-nrf52-s140v{am.group(1)}",
            "kind": "application",
            "softdevice": sd,
            "sdReq": [f"0x{r:04X}" for r in reqs],
            "boards": APP_BOARDS[sd],
            "formats": formats,
        })
    if not packages:
        raise SystemExit(f"no SoftRF-nrf52-s140v*.zip in {binaries}")
    release = {"tag": tag, "version": f"{major}.0.{n}", "versionCode": major * 100 + n,
               "name": f"SoftRF-{tag}", "notes": notes,
               "page": f"https://github.com/slash-bit/SoftRF-T1000/releases/tag/{tag}"}
    if published:
        release["publishedAt"] = published
    if body is not None and body.strip():
        release["body"] = body
    return {
        "catalogVersion": 1,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "release": release,
        "baseUrl": BASE_URL,
        "packages": packages,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("binaries")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", default="-")
    ap.add_argument("--published")
    ap.add_argument("--body-file", help="the GitHub release body (Markdown)")
    a = ap.parse_args()
    body = None
    if a.body_file:
        with open(a.body_file, encoding="utf-8") as f:
            body = f.read()
    text = json.dumps(build(a.binaries, a.tag, a.published, body), indent=2, ensure_ascii=False) + "\n"
    if a.out == "-":
        sys.stdout.buffer.write(text.encode("utf-8"))
    else:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
