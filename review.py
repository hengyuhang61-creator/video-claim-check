"""Extract local review material only after checking the exact render hash."""
import argparse
import json
from pathlib import Path
import subprocess

from video_check import audit, digest, read, require


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def extract(doc, media, out):
    media = media.resolve(strict=True)
    result = audit(doc, media)
    require(result["binding"] == "matched", "wrong render, refusing to extract stale observations")
    streams = json.loads(run("ffprobe", "-v", "error", "-show_entries",
                             "stream=codec_type", "-of", "json", str(media)))["streams"]
    kinds = {s["codec_type"] for s in streams}
    require("video" in kinds, "missing video stream")
    out.mkdir(exist_ok=False, parents=True)
    index = {"sha256": doc["media_sha256"], "audio": "audio" in kinds, "samples": []}
    # Use numeric paths only. Ground truth and the channel decisions stay out of the clips.
    for i, row in enumerate(result["rows"]):
        if row["channel"] == "caption" or not row["ms"]:
            continue
        if "stale_or_missing_binding" in row["issues"]:
            continue
        start, end = row["ms"]
        if row["channel"] == "speech":
            if not index["audio"]:
                continue
            target = out / f"{i:03}.wav"
            run("ffmpeg", "-v", "error", "-xerror", "-i", str(media), "-ss", str(start/1000),
                "-t", str((end-start)/1000), "-map", "0:a:0", "-vn", "-c:a", "pcm_s16le", str(target))
        else:
            target = out / f"{i:03}.png"
            run("ffmpeg", "-v", "error", "-xerror", "-i", str(media), "-ss", str((start+end)/2000),
                "-frames:v", "1", "-threads", "1", str(target))
        require(target.exists() and target.stat().st_size > 80, "empty sample")
        index["samples"].append({"file": target.name, "claim": row["claim"],
                                 "ms": row["ms"], "sha256": digest(target)})
    require(digest(media) == index["sha256"], "render changed during extraction")
    (out/"index.json").write_text(json.dumps(index, indent=2)+"\n", encoding="utf8")
    return index


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("media", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(extract(read(args.case), args.media, args.output), indent=2))
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
