# Review protocol · video-claim/1

## Before rendering

Write down the intended viewer, the question the first frame raises, the answer the viewer should retain, a plausible misunderstanding, a baseline, one intervention and the result that would reverse the decision. Record a time or generation budget. If voice, edit and wording all change, report a combined intervention.

Assign a stable ID to each proposition. Check a primary source, record its date or version in the locator and define the fields that carry the meaning. Separate payment status from purchase value. For an undisclosed payment, the reference is the state of the disclosure. A claim about what actually happened needs other evidence.

## Collect observations

1. Listen without subtitles and write the first interpretation. Record the first uncertain word and its time.
2. Read the exported caption cues separately. State whether a sidecar or a platform track was checked. Keep a separate file hash if the sidecar can change independently.
3. Watch muted. Inspect the first frame, both sides of the cut, the last second and the phone layout. Record numbers, qualifiers, negations and visible actions.
4. Watch the actual export at normal speed. Check the seam and the promise made at the start. Reviewers should first retell the point in their own words. Hide the preferred edit. Use separate sessions and counterbalance order for independent comparisons.
5. Record what was heard or seen, including omissions. Keep unknowns. Record machine evidence separately. Model judgement, independent human recall and measured retention support different conclusions.

## Manifest

Copy [the small demo](../cases/demo.json) outside the repository. The public demo binds to its included MP4. For your own trusted local export, calculate its digest with `python -c "from video_check import digest; print(digest('film.mp4'))"`. Re-observe each channel before adding its hash.

| Key | Meaning |
|---|---|
| schema, media_sha256, duration_ms | Literal video-claim/1, lowercase SHA-256, integer duration in milliseconds |
| claims[].id | Unique name that survives editing |
| source.locator, source.fields | Evidence pointer and approved values. Use integers in explicit units or nonempty canonical strings |
| required | A nonempty list of source fields for each of speech, caption and screen. This edition targets narrated explainers |
| observations | One observation per channel per claim. Omit a channel with no evidence |
| ms | Half-open review interval [start, end) in integer milliseconds. Use a narrow window around a still |
| observer, reviewed, media_sha256 | Role or pseudonym, explicit review flag, and digest of the export examined |
| method | speech uses listen or asr, caption uses read_caption or parse_caption, screen uses view_frame or ocr |
| fields | Canonical observed values. Omit or use null for missing or ambiguous information |

A strict brief can require the amount in every channel. Other briefs can place a time horizon only on screen. Fix this **before** seeing results. A contradicted optional field still matters if asserted. Use separate claims for separate statements. Exact comparison assumes reviewers normalize units, e.g. 2500 亿美元 becomes 250000000000 USD. No free-text number inference is performed.

## Decisions

- **MET · 0**. All required fields match under the declared evidence policy.
- **INSUFFICIENT · 3**. Missing, ambiguous, stale, unreviewed or machine-only speech/frame evidence. A detected difference here is a lead for a reviewer.
- **REJECTED · 4**. A current reviewed channel contradicts a reference field. A valid contradiction outranks uncertainty in another channel.
- **Invalid input · 2**. Correct the manifest or comparison first.

Without `--media`, binding is `replay`. With it, the checker hashes the supplied file. A mismatch invalidates the observations. A digest binds bytes, not honesty, timestamp accuracy, sidecar integrity, source validity or the existence of speech. Keep a separate decode check. For example, run `ffmpeg -v error -xerror -i film.mp4 -f null -` and check stream types with ffprobe.

`--compare` compares decisions, time ranges and issue lists under identical claim IDs, source objects and field lists. It reports neither causal attribution nor viewer preference. A changed source requires a fresh comparison. Never relabel an old observation to pass.

`review.py` accepts trusted local exports. It checks binding, extracts a frame near each screen midpoint and a PCM clip for each speech interval with an audio stream, then writes a local index. It skips stale observations. An audio stream can be silent. Review the real file for exact timing and continuity. Keep the index away from blind reviewers. Missing samples require fresh observations.

## Scope and release

This version trusts the supplied labels and reference. It cannot detect fabricated annotations, measure naturalness or arbitrate factual disputes. No numeric score authorizes publication. Review rights, fact changes, opening clarity, sound, captions, UI occlusion and the ending separately. Retain the previous accepted cut until those checks pass. An experimental version can preserve a rejected cut.
