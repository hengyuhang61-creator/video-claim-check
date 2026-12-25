# Video Claim Check

[中文项目说明与制作计划](docs/PLAN.zh-CN.md) · [Protocol](docs/protocol.md) · [Experiments](docs/experiments.md) · [Run history](https://github.com/hengyuhang61-creator/video-claim-check/actions)

**Can someone who only hears your video recover the same claim as someone who reads it?**

An editor cut an explainer to 18 seconds. The frame showed **$250 billion**. The voice never said the amount or the currency. A later cut added both, but speech recognition mangled the name of the service. What evidence would justify shipping the revision?

This is the public experiment kit from a short-video production lab. It checks a source against **separately recorded** observations of narration, captions and frames. Each observation has a time range and belongs to one render. Change the bytes and the old review stops counting. It runs locally without an account or API key.

## Try a real export

[Watch or download the 12-second silent MP4](https://github.com/hengyuhang61-creator/video-claim-check/raw/refs/heads/main/preview/comparison.mp4) · [Inspect the measurements](preview/proof.json)

![Three moments from a file conversion test. Two JPG names, one PNG and one JPEG.](preview/frames.jpg)

Both files end in `.jpg`. Only one was re-encoded. The film uses decoded files and measured byte counts. **It deliberately fails a narrated-video brief.** That makes it a useful control for a check that might otherwise let pixels stand in for speech.

```bash
git clone https://github.com/hengyuhang61-creator/video-claim-check.git
cd video-claim-check
python video_check.py cases/demo.json --media preview/comparison.mp4
```

Expected result with Python 3.10+ and no packages installed:

| Binding | Frame observations | Speech | Separate captions | Overall | Exit |
|---|---|---|---|---|---|
| matched | MET × 2 | missing | missing | INSUFFICIENT | 3 |

The JSON includes the affected fields and times. The nonzero exit is intentional. The checker uses supplied annotations. It does not listen, read pixels, validate the source's truth, or predict retention.

### Reproduce and inspect

```bash
# Compare redacted observations from two real cuts. Expected exit 3.
python video_check.py cases/purchase-a.json --compare cases/purchase-b.json

# With FFmpeg and ffprobe on PATH, extract the two frames for independent review.
python review.py cases/demo.json preview/comparison.mp4 out/review

# Build a fresh film and proof.json from scratch. Use a new directory each time.
python demo.py out/rebuild
python -m unittest discover -s tests -v
```

The film builder uses FFmpeg with drawtext, fontconfig, a Sans font and libx264. On Ubuntu, install `ffmpeg fonts-dejavu-core`. Encoder builds and fonts can change bytes. Check the PNG/JPEG relationship across builds. Never copy the old review onto a new render.

## What changes after an edit?

| Production fault | What the kit does |
|---|---|
| “Up to $6B” becomes “$6B received” | Flags the changed type of transaction even if the number matches |
| Caption supplies a currency missing in speech | Keeps the speech gap open |
| A clip is re-exported with a new voice | Invalidates observations bound to the earlier file |
| An ASR transcript disagrees with a listener | Leaves machine-only evidence unresolved and lets the editor extract the segment |
| The editor relaxes a requirement for cut B | Refuses a like-for-like comparison |

The first public snapshot includes three redacted annotation manifests from two production experiments and one redistributable visual control. The original commercial cuts, private voices, chats and credentials are excluded. The original media cannot be independently re-audited from annotations alone.

## What to build next

Start with [the production plan in Chinese](docs/PLAN.zh-CN.md) and [the experiment log](docs/experiments.md). The next useful result is a **held-out edit where a viewer recovers the right meaning after the fix**, compared with a simpler check under the same budget. A render that passes every field can still be boring or misleading.

To suggest a counterexample, describe the exact edit, what a listener or reader would infer, and what evidence could change your mind. Use synthetic data or material you can share. Keep private footage and access links out of issues.
