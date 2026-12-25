"""Compare time-coded, structured observations of a rendered video. Python 3.10+."""
import argparse
import hashlib
import json
import re
from pathlib import Path

CHANNELS = ("speech", "caption", "screen")
LEVELS = ("MET", "INSUFFICIENT", "REJECTED")
METHODS = {
    "speech": {"listen", "asr"},
    "caption": {"read_caption", "parse_caption"},
    "screen": {"view_frame", "ocr"},
}
PROVISIONAL = {"asr", "ocr"}


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(items):
    result = {}
    for key, value in items:
        require(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def label(x):
    return isinstance(x, str) and bool(x.strip())


def scalar(x):
    return label(x) or type(x) is int


def valid_hash(x):
    return label(x) and re.fullmatch("[0-9a-f]{64}", x) is not None


def worst(states):
    return max(states, key=LEVELS.index)


def audit(case, media=None):
    """Replay a manifest, optionally checking the actual file. No automatic transcription."""
    require(isinstance(case, dict) and case.get("schema") == "video-claim/1", "bad schema")
    expected_hash = case["media_sha256"]
    require(valid_hash(expected_hash), "invalid media hash")
    length = case["duration_ms"]
    require(type(length) is int and length > 0, "bad duration")
    claims = case["claims"]
    require(isinstance(claims, list) and claims, "at least one claim required")
    actual = digest(media) if media is not None else None
    binding = "replay" if actual is None else ("matched" if actual == expected_hash else "mismatch")
    rows, seen = [], set()
    for claim in claims:
        require(isinstance(claim, dict), "bad claim")
        key = claim["id"]
        require(label(key) and key not in seen, "invalid or duplicate claim id")
        seen.add(key)
        source = claim["source"]
        require(isinstance(source, dict) and label(source.get("locator")), "source locator required")
        fields = source["fields"]
        require(isinstance(fields, dict) and fields and
                all(label(k) and scalar(v) for k, v in fields.items()), "bad source fields")
        wanted = claim["required"]
        require(isinstance(wanted, dict) and set(wanted) == set(CHANNELS), "declare all three channels")
        observations = claim["observations"]
        require(isinstance(observations, dict) and set(observations) <= set(CHANNELS), "bad channel")
        for channel in CHANNELS:
            needs = wanted[channel]
            require(isinstance(needs, list) and needs and all(label(k) for k in needs)
                    and len(set(needs)) == len(needs) and set(needs) <= fields.keys(), "bad required fields")
            obs = observations.get(channel, {})
            require(isinstance(obs, dict), "bad observation")
            values = obs.get("fields", {})
            require(isinstance(values, dict) and set(values) <= fields.keys() and
                    all(v is None or scalar(v) for v in values.values()), "bad observed fields")
            span = obs.get("ms")
            valid_span = (isinstance(span, list) and len(span) == 2 and
                          all(type(t) is int for t in span) and 0 <= span[0] < span[1] <= length)
            gaps = []
            if binding == "mismatch" or obs.get("media_sha256") != expected_hash:
                gaps.append("stale_or_missing_binding")
            if not valid_span:
                gaps.append("missing_or_invalid_time")
            if not label(obs.get("observer")):
                gaps.append("missing_observer")
            method = obs.get("method")
            if not label(method) or method not in METHODS[channel]:
                gaps.append("wrong_or_missing_method")
            elif method in PROVISIONAL:
                gaps.append("recognizer_only")
            if obs.get("reviewed") is not True:
                gaps.append("unreviewed")
            # A stale, unverified or machine-only conflict cannot reject a new cut.
            wrong = [k for k, v in values.items() if v is not None and v != fields[k]]
            missing = [k for k in needs if values.get(k) is None]
            if gaps:
                status = "INSUFFICIENT"
            elif wrong:
                status = "REJECTED"
            elif missing:
                status = "INSUFFICIENT"
            else:
                status = "MET"
            issues = gaps + ["mismatch:" + k for k in wrong] + ["missing:" + k for k in missing]
            rows.append(dict(claim=key, channel=channel, ms=span if valid_span else None,
                             status=status, issues=issues))
    return dict(status=worst(r["status"] for r in rows), binding=binding, rows=rows)


def compare(before, after):
    """Allow only like-for-like comparisons. Report every changed channel, never a winner."""
    def policy(doc):
        return {c["id"]: (c["source"], c["required"]) for c in doc["claims"]}
    old, new = audit(before), audit(after)
    require(policy(before) == policy(after), "claim/source/policy changed: start a new comparison")
    old_rows = {(r["claim"], r["channel"]): r for r in old["rows"]}
    changes = []
    for row in new["rows"]:
        past = old_rows[row["claim"], row["channel"]]
        if row != past:
            changes.append({"before": past, "after": row})
    return dict(binding="replay", before=old["status"], after=new["status"], changes=changes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    opts = parser.add_mutually_exclusive_group()
    opts.add_argument("--media", help="Bind to actual file bytes")
    opts.add_argument("--compare", help="Compare with a second manifest under the same policy")
    args = parser.parse_args()
    try:
        first = read(args.case)
        if args.compare:
            report = compare(first, read(args.compare))
            status = report["after"]
        else:
            report = audit(first, args.media)
            status = report["status"]
    except (KeyError, ValueError, OSError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return {"MET": 0, "INSUFFICIENT": 3, "REJECTED": 4}[status]


if __name__ == "__main__":
    raise SystemExit(main())
