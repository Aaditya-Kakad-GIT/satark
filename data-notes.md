# Data notes

## Datasets (public, in ~/data/satark/raw/)

| # | Name | Train rows | Test rows | Duplicates | Labels | Licence |
|---|------|-----------|-----------|------------|--------|---------|
| 1 | scam_ham_india_14_languages | 12,600 (6,300 scam / 6,300 safe) | 1,400 (700 / 700) | 970 train, 54 test | 1 = scam, 0 = safe | MIT |
| 2 | <name> | 1,580 | none | 0 | scam / safe | CC-BY-4.0 |
| 3 | <name> | 10,000 (5,000 / 5,000) | none | 378 | 1 = scam, 0 = safe | Apache-2.0 |
| 4 | <name> (IEEE) | skipped | skipped | skipped | skipped | CC BY 4.0, needs a paid subscription |

## Our own files (in ~/data/satark/real/)

- **train_v3.csv** (63 rows, 37 scam / 26 normal): current training set.
  Built from train_v2.csv. Removed rows 53 and 54 (hoax messages, not scams under the rubric)
  and rows 66 and 67 (CC BY-NC-ND, no derivatives, source dataset unknown).
  Extra columns: `is_synthetic` (True for ids 61 to 65) and `note`
  ("data origin unknown" for ids 55, 56 and 60).
- **train_v2.csv** (67 rows): kept unchanged as the source for v3.
- **test_v0.csv** (50 rows, 30 scam / 20 normal, English only): the only candidate test set so far.
  It shares no exact messages with train_v2, but it shares templates with it
  (electricity cut, KBC lottery), so it is easier than real life. It has no Marathi or Hindi yet.
- **test_real_v0.csv**: all 37 rows are copies of train_v0 rows. Do not use as a test set.
- train_v0.csv and train_v1.csv: superseded. Do not use.

## Sources and licences for train_v3 rows 51 to 65

| Rows | Source | Licence | Note |
|------|--------|---------|------|
| 51, 52, 57, 58, 59 | News and fact-check articles (Jagran, Saam TV, Gomantak, PhonePe blog) | None (copyrighted) | Keep the URL per row. Do not republish the file as a dataset. |
| 55, 56, 60 | Keshav0av/HinSpam-spam-detection | apache-2.0 tag on a model card | Training data unnamed, real or synthetic not stated. Origin unknown. |
| 61 to 63 | snorbyte/indic-audio-natural-conversations-sample | CC BY 4.0, gated | Synthetic, seeded from DailyDialog. DailyDialog's own licence not checked: check before publishing. |
| 64, 65 | Prakhar-Bhartiya/Hinglish-Finetuning-Dataset | Apache-2.0, for research purposes | Synthetic (Gemini-2.5-Pro). |

## Things to watch

- **Duplicates:** `len()` counts duplicates. Dedupe before training.
- **Train/test overlap in dataset 1:** 87 test messages also appear in train.
- **Balanced labels:** datasets 1 and 3 are exactly 50/50, so they were built, not collected. Accuracy on them says little about real traffic.
- **Label codes differ:** dataset 2 uses scam/safe. Datasets 1 and 3 use 1 = scam, 0 = safe.
- **"ham"** means legitimate, not "real". Dataset 1 is synthetic.
- **Dataset 2 labelling:** `label` is final, `original_label` is what the generator was asked to produce.
  A blind LLM judge never saw `original_label`. There are also human/assistant reviewers (Phase 3.5),
  but no human check is confirmed. 35 labels were flipped (33 safe to scam, 2 scam to safe), 74 rows removed,
  and 1,350 of 1,580 rows were not individually reviewed.
- **Dataset 2 scam rubric:** deceives the reader to get money, an OTP/credentials or a risky action.
  Borderline messages are removed.
- **Dataset 3:** <keep your existing notes here>
- **Dataset 4:** skipped (paid subscription).
- **Dataset 1 extra files:** scam_ham_india_14_languages.csv and indic_test_suite_clean.csv are not described in the README and were not checked. Do not load them for training or testing.
- **Template overlap:** test_v0 and train_v2 share no exact messages, but share templates (electricity, KBC lottery). The test is easier than real life.
- **Synthetic caveat:** much of the data is synthetic, so a good score here does not prove it works on real messages.

## Attribution

<keep your existing attribution section here>