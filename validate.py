#!/usr/bin/env python3
"""Validate agent action receipts (JSON or JSON Lines). Standard library only.

Usage:
  python validate.py receipts.jsonl
  python validate.py receipts.jsonl --gate publish,send,post,delete,pay

--gate lists action words that must never carry approval "none". A receipt whose
"what" contains one of those words and whose "approval" is "none" fails.
Exit code 0 when every receipt is valid, 1 otherwise.
"""
import argparse
from datetime import datetime
import json
import re
import sys

FIELDS = ("when", "what", "input", "output", "approval", "result")
RESULTS = ("succeeded", "failed", "unknown")
UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")


def _valid_utc(value):
    if not UTC.match(value):
        return False
    try:
        datetime.strptime(value[:-1].split(".", 1)[0], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return False
    return True


def check(receipt, gate=()):
    errors = []
    if not isinstance(receipt, dict):
        return ["receipt is not a JSON object"]
    for field in FIELDS:
        value = receipt.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append("missing or empty field: " + field)
    if errors:
        return errors
    if not _valid_utc(receipt["when"]):
        errors.append('"when" must be UTC ISO 8601 ending in Z, for example 2026-12-19T09:12:04Z')
    if receipt["result"] not in RESULTS:
        errors.append('"result" must be one of: ' + ", ".join(RESULTS))
    what = receipt["what"].lower()
    if receipt["approval"].strip().lower() == "none":
        for word in gate:
            if re.search(r"\b" + re.escape(word.strip().lower()) + r"\b", what):
                errors.append('gated action "%s" has approval "none"' % word.strip())
                break
    return errors


def load(path):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    stripped = text.lstrip()
    if stripped.startswith("["):
        return json.loads(text)
    rows = []
    for line in text.splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path")
    parser.add_argument("--gate", default="", help="comma separated action words that need a real approval")
    args = parser.parse_args(argv)
    gate = [g for g in args.gate.split(",") if g.strip()]
    try:
        receipts = load(args.path)
    except (OSError, ValueError) as exc:
        print("cannot read receipts: %s" % exc, file=sys.stderr)
        return 2
    bad = 0
    for index, receipt in enumerate(receipts, 1):
        problems = check(receipt, gate)
        if problems:
            bad += 1
            for problem in problems:
                print("receipt %d: %s" % (index, problem))
    print("%d receipts, %d invalid" % (len(receipts), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
