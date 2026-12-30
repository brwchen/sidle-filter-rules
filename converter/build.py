#!/usr/bin/env python3
"""Builds Sidle's combined EasyList + EasyPrivacy WebKit rule list.

Usage: build.py --input DIR --output DIR --version YYYYMMDDHHMM [--validate]

Fails (non-zero exit, nothing published) on a truncated download, an empty result or
a rule count above WebKit's limit.
"""
import argparse, base64, collections, hashlib, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT = 145_000
SOURCES = {"easylist.txt": "https://easylist.to/easylist/easylist.txt",
           "easyprivacy.txt": "https://easylist.to/easylist/easyprivacy.txt"}


def load_converter():
    spec = importlib.util.spec_from_file_location("convertir", os.path.join(HERE, "convertir.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_header(path, minimum_bytes):
    """Checks the download looks complete and returns its version header.

    The Adblock Plus checksum header could not be reproduced reliably, so it is
    not used as a gate; integrity relies on HTTPS, a size floor and a version header.
    """
    if os.path.getsize(path) < minimum_bytes:
        raise SystemExit(f"{path}: smaller than expected")
    text = open(path, encoding="utf-8").read()
    version = re.search(r"^! Version: (\S+)$", text, re.M)
    if not version:
        raise SystemExit(f"{path}: no version header")
    return version.group(1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--version", required=True)
    p.add_argument("--validate", action="store_true")
    a = p.parse_args()

    conv = load_converter()
    versions = {name: read_header(os.path.join(a.input, name), 500_000) for name in SOURCES}
    stats = collections.Counter()
    refused = set()
    if a.validate:
        _, selectors = conv.convertir_categorie([(n, None) for n in SOURCES], a.input, collections.Counter(), 250, set())
        refused = conv.verifier_selecteurs(selectors)
    parts, _ = conv.convertir_categorie([(n, None) for n in SOURCES], a.input, stats, 250, refused)
    rules = [rule for part in parts for rule in part]
    if not rules or len(rules) > LIMIT:
        raise SystemExit(f"unexpected rule count: {len(rules)}")

    os.makedirs(a.output, exist_ok=True)
    payload = json.dumps(rules, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    with open(os.path.join(a.output, "rules.json"), "wb") as f:
        f.write(payload)
    manifest = {"version": a.version, "rules": len(rules), "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(), "sources": versions}
    with open(os.path.join(a.output, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
    report = {k: v for k, v in sorted(stats.items())}
    report["refused selectors"] = len(refused)
    with open(os.path.join(a.output, "report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(json.dumps(manifest))


if __name__ == "__main__":
    main()
