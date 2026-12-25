"""Build an original silent lab film from a measured PNG vs JPEG experiment."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

from video_check import digest


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


def probe(path):
    raw = run("ffprobe", "-v", "error", "-show_entries",
              "stream=codec_name,width,height,nb_frames", "-of", "json", str(path))
    info = json.loads(raw)["streams"][0]
    run("ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-")
    return dict(info, bytes=path.stat().st_size, sha256=digest(path))


def measure(out):
    source, renamed, converted = (out / x for x in ("source.png", "a.jpg", "b.jpg"))
    run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=360x360:rate=1",
        "-frames:v", "1", "-threads", "1", str(source))
    shutil.copyfile(source, renamed)
    run("ffmpeg", "-v", "error", "-i", str(source), "-frames:v", "1",
        "-c:v", "mjpeg", "-q:v", "3", "-threads", "1", str(converted))
    records = {p.name: probe(p) for p in (source, renamed, converted)}
    if (source.read_bytes() != renamed.read_bytes()
            or converted.read_bytes() == source.read_bytes()
            or [x["codec_name"] for x in records.values()] != ["png", "png", "mjpeg"]
            or any((x["width"], x["height"]) != (360, 360) for x in records.values())):
        raise RuntimeError("Unexpected file contents. Withholding the edit.")
    return records


def render(out, records):
    a, b = records["a.jpg"], records["b.jpg"]
    mint, gold, white, muted = "0x62E3BD", "0xFFD173", "0xF4F6FB", "0xAEC3D8"
    # Editorial text only uses local constants and measured numeric values.
    layers = ["[0:v]scale=288:288[left];[2:v]scale=288:288[right]",
              "[1:v][left]overlay=42:386[tmp]", "[tmp][right]overlay=390:386"]
    fx = []
    def line(words, y, size, color=white, x="(w-text_w)/2", start=0, end=12):
        fx.append(f"drawtext=font=Sans:text='{words}':fontsize={size}:fontcolor={color}:"
                  f"x={x}:y={y}:enable='gte(t,{start})*lt(t,{end})'")
    line("VIDEO CLAIM CHECK    /    FIELD TEST 01", 68, 22, mint)
    line("Both say .jpg", 151, 72)
    line("Which file is a JPEG?", 250, 37, muted, end=3)
    line("Same source.png   /   Two edits", 250, 34, muted, start=3)
    for x, name, action, rec, t, color in [
            (42,"a.jpg","RENAME",a,3,gold),(390,"b.jpg","RE-ENCODE",b,5,mint)]:
        fx.append(f"drawbox=x={x}:y=718:w=288:h=3:color={color}:t=fill")
        line(name, 326, 36, white, x)
        line(action, 750, 24, color, x)
        line("?", 814, 52, muted, x, end=t)
        fmt = {"png":"PNG", "mjpeg":"JPEG"}[rec["codec_name"]]
        line(fmt, 814, 52, white, x, start=t)
        line(f"{rec['bytes']:,} bytes".replace(",", " "), 896, 26, muted, x, start=t)
        line("SHA  "+rec["sha256"][:10], 944, 20, muted, x, start=t)
    line("A keeps every original byte.", 1050, 39, gold, start=3, end=7)
    line("Only B is a JPEG.", 1040, 50, mint, start=7)
    line("Use Export to change the format.", 1120, 32, white, start=7)
    line("MEASURED WITH FFPROBE   /   SILENT TEST", 1210, 21, muted)
    fx.append("drawbox=x=0:y=1270:w=720:h=10:color=0x62E3BD:t=fill")
    # Sweep a dark cover off the progress strip over twelve seconds.
    graph = ";".join(layers) + "," + ",".join(fx)
    graph += "[base];color=c=0x101B2C:s=720x10:r=25:d=12[bar];[base][bar]overlay=x='t*60':y=1270"
    film = out / "comparison.mp4"
    run("ffmpeg", "-v", "error", "-loop", "1", "-i", str(out / "a.jpg"),
        "-f", "lavfi", "-i", "color=c=0x101B2C:s=720x1280:r=25:d=12",
        "-loop", "1", "-i", str(out / "b.jpg"), "-filter_complex", graph,
        "-frames:v", "300", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(film))
    result = probe(film)
    if (result["width"], result["height"], result["nb_frames"]) != (720, 1280, "300"):
        raise RuntimeError("Incomplete export")
    return result


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    records = measure(out)
    proof = {"inputs": records, "render": render(out, records),
             "limits": "Silent technical demo. Screen legibility requires separate review."}
    (out / "proof.json").write_text(json.dumps(proof, indent=2)+"\n", encoding="utf8")
    return proof


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory, must not exist")
    try:
        print(json.dumps(build(parser.parse_args().output), indent=2))
    except subprocess.CalledProcessError as error:
        parser.error(error.stderr)
