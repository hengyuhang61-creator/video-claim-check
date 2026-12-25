# Experiment log and prior work

This snapshot separates the production lab's historical results from a new public reproduction. The redacted files are structured reconstructions of observations. Review intervals are seek windows, not phoneme alignments. Only the public demo includes media.

## 1 · Is an earlier example worth a lost referent?

In one Mandarin opening the narrator asks the AI what its boss buys. Cutting the bridge moved the example cue from 6.000 to 4.567 seconds. The next “you” could now refer to the viewer. A shorter bridge moved the cue forward by 0.60 seconds relative to the original. The lab kept the original. These are subtitle timings and an editorial concern. There is no retention measurement.

A separate issue survived the quick cut. In the [Meta announcement](https://about.fb.com/news/2026/01/meta-6-billion-agreement-corning-support-us-manufacturing/) and [Corning announcement](https://www.corning.com/worldwide/en/about-us/news-events/news-releases/2026/01/corning-and-meta-announce-multiyear-up-to-6-billion-agreement-to-accelerate-us-data-center-buildout.html) dated 2026-01-27, the figure is a multiyear ceiling. At 9.307–11.557 seconds the caption had the currency. The inherited listening note did not. [Replay the cap case](../cases/cap.json). Independent screen review was pending. Synthetic regression mutations change the currency, amount, transaction type and period one at a time.

## 2 · Does a purchase imply payment that day?

The [joint announcement dated 2025-10-28](https://openai.com/index/next-chapter-of-microsoft-openai-partnership/) described an additional USD 250 billion Azure purchase. This particular statement does not determine cash paid that day. [Microsoft's copy](https://blogs.microsoft.com/blog/2025/10/28/the-next-chapter-of-the-microsoft-openai-partnership/) is the same disclosure. This is a historical language test, not a statement of current terms.

| Observation | [Cut A](../cases/purchase-a.json) | [Cut B](../cases/purchase-b.json) |
|---|---|---|
| Amount | Visible. Missing from narration | Captions include amount and currency at 11.21–12.72 s |
| Supplier and service | Caption lacks the supplier name | Offline ASR garbled “cloud service” near 10 s |
| Closing | “Undisclosed ≠ 0” risks implying a payment | Caption explicitly leaves both payment and amount open |
| Decision | Insufficient | Insufficient. Recheck the actual sound and final frames |

The ending was flagged in one sequential, two-condition text review. It did not measure the rate of viewer misunderstanding. Multiple words and the end card changed together. An ASR disagreement is a reason to listen, not proof that a human will mishear the phrase. The strict common policy used in this replay was applied retrospectively.

## 3 · Two JPG names

The original Windows run compared a renamed PNG with an actual JPEG export. The public reproduction uses a fresh FFmpeg test pattern and a separate 12-second edit. The same source bytes must survive the rename. The encoded copy must decode as JPEG with identical dimensions. The two inputs, their sizes and digest prefixes drive the graphic. No claim is made about a particular upload service accepting either file.

## What overlaps?

| Reference | Already addresses | Question for this project |
|---|---|---|
| [Google Vids](https://workspace.google.com/blog/product-announcements/introducing-gemini-omni-flash-in-google-vids) and [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | Editing and short-video production | Did the revision preserve a specific claim under a fixed editorial brief? |
| [CaptionQA](https://captionsqa.com/) | Spoken audio and caption comparison | What if both agree but omit the same qualifier from the source? |
| [TRUE / 3MFact](https://github.com/MeiTaylor/TRUE-3MFact) | Evidence and explanations for video fact checking | Where should the editor look or listen again after one cut changes? |
| [VBench](https://github.com/Vchitect/VBench) | Multiple dimensions of generated-video quality | Does a good-looking frame conceal an omission in speech? |
| [Research Decision Engine](https://github.com/hengyuhang61-creator/research-decision-engine) | Decision protocols and falsifiable comparisons | Can a failed edit become a durable production regression test? |

These comparisons describe documented capabilities. They do not establish novelty or superiority. The useful test is whether editors find consequential errors with less effort than a simpler workflow.
