# Data notes

Raw files live in WSL at `~/data/satark/raw/<dataset>/`. They are never committed to this repo (see `.gitignore`).

Licence and page row counts were read from each dataset page on 3 Dec 2026. The "counted" column is filled in after download by running our own count, not copied from the page.

## Datasets

| # | Dataset | Licence | Rows (page) | Rows (counted) | Synthetic? | Use |
|---|---------|---------|-------------|----------------|------------|-----|
| 1 | [anmolshrivastav/scam_ham_india_14_languages](https://huggingface.co/datasets/anmolshrivastav/scam_ham_india_14_languages) | MIT | 14,000 (train 12,600 / test 1,400) | 12,600 train + 1,400 test | Yes | Training |
| 2 | [Ridham115/indian-scam-sms-synthetic-audited](https://huggingface.co/datasets/Ridham115/indian-scam-sms-synthetic-audited) | CC-BY-4.0 | 1,580 (797 scam / 783 safe) | 1,580 | Yes | Training + validation |
| 3 | [DatasetNewUser/Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset](https://huggingface.co/datasets/DatasetNewUser/Indian_Cyber_Scam_PhoneCall_Hinglish_Dataset) | Apache-2.0 | 10,000 | 10,000 | Not stated | Training (Hinglish) |
| 4 | [Spam SMS in Hindi Language (IEEE DataPort)](https://ieee-dataport.org/documents/spam-sms-hindi-language), DOI 10.21227/5y8x-n678 | CC BY 4.0 | 3,894 | not counted, skipped | Not stated | Training |
| 5 | Satark real test set (hand-labelled) | Ours | `test_v0.csv` 50 (English) + `test_multilingual_v1.csv` 20 (Marathi, Hindi/Hinglish) | 70 | No | **Test only, never trained on** |

## Our own files (in `~/data/satark/real/`)

- **`train_v3.csv`** (63 rows, 37 scam / 26 normal): current real-message training set, built from `train_v2.csv` on 6 Dec. Removed rows 53 and 54 (hoax messages, not scams under the rubric) and rows 66 and 67 (CC BY-NC-ND, no derivatives, source dataset unknown). Extra columns: `is_synthetic` (True for ids 61 to 65) and `note` ("data origin unknown" for ids 55, 56 and 60). Built by `scripts/make_v3.py`.
- **`train_v2.csv`** (67 rows): kept unchanged as the source for v3.
- **`test_v0.csv`** (50 rows, 30 scam / 20 normal, English only): test set. No exact messages shared with `train_v2.csv`, but it shares templates with it (see Things to watch).
- **`test_multilingual_v1.csv`** (20 rows, 10 scam / 10 normal; 10 Marathi, 10 Hindi/Hinglish): real messages received by the author, redacted (`[URL]`, `[PHONE]` and similar). Built from `test_multilingual.csv` by `scripts/check_multilingual.py`, which adds a `language` column. No exact overlap with `train_v3.csv` or `test_v0.csv` (checked 6 Dec). Private messages: never commit this file.
- **`test_real_v0.csv`** (37 rows): all copies of `train_v0` rows. Do not use as a test set.
- `train_v0.csv` and `train_v1.csv`: superseded, do not use.

## Sources and licences for `train_v3.csv` rows 51 to 65

| Rows | Source | Licence | Note |
|------|--------|---------|------|
| 51, 52, 57, 58, 59 | News and fact-check articles (Jagran, Saam TV, Gomantak, PhonePe blog) | None (copyrighted) | Keep the URL per row. Do not republish the file as a dataset. |
| 55, 56, 60 | Keshav0av/HinSpam-spam-detection | apache-2.0 tag on a model card | Training data unnamed, real or synthetic not stated. Origin unknown. |
| 61 to 63 | snorbyte/indic-audio-natural-conversations-sample | CC BY 4.0, gated | Synthetic, seeded from DailyDialog. DailyDialog's own licence not checked: check before publishing. |
| 64, 65 | Prakhar-Bhartiya/Hinglish-Finetuning-Dataset | Apache-2.0, for research purposes | Synthetic (Gemini-2.5-Pro). |

## Columns (datasets 1 to 3 confirmed on the downloaded files; dataset 4 from the page viewer)

1. `text`, `label` (0 safe, 1 scam; checked on the downloaded data, English plus Assamese, Odia and Telugu rows), `language`. 14 languages, about 1,000 rows each, Marathi included.
2. `row_id`, `text`, `label`, `original_label`, `scam_type`, `language`, `generator`, `topic`, `audit_action`. Labels are words (`scam` / `safe`).
3. `text`, `label` (0 safe, 1 scam; checked on the downloaded data), `scam_category`, `caller_type`, `audio_duration`, `urgency_level`, `contains_blackmail`, `language_style`. `language_style` is always `hinglish`, so it carries no information.
4. `Message`, `Label` (`Hindi.csv`).

## Things to watch

- **Duplicates (counted 4 Dec):** dataset 1 train 970, test 54; dataset 3 378; dataset 2 none.
- **Train/test overlap (dataset 1):** 87 test messages also appear in train (checked 5 Dec). Remove them from train before training, or measure on a cleaned test.
- **Labels in datasets 1 and 3 are exactly 50/50** (6,300/6,300, 700/700, 5,000/5,000), so they were built balanced, not collected naturally.
- **Label codes differ:** dataset 2 uses words, datasets 1 and 3 use 0 (safe) and 1 (scam). Map them to one scheme before combining.
- **Dataset 2** asks users to link the repository and the project that produced it, and says the terms of the text-generation providers may restrict some uses.
- **Dataset 2 labels** follow `label_rubric.md`. A blind LLM judge (it never saw `original_label`) and human/assistant reviewers (Phase 3.5) applied it. Scam means the message deceives the reader to get money, an OTP/credentials or a risky action. Borderline messages were removed, not guessed. 1,350 of 1,580 rows were not individually reviewed. It is not clear that any human checked rows.
- **Dataset 3** is phone-call text, not SMS, and does not say whether the text is real or generated. The card mentions `source` and `language` columns that the file does not have. 378 exact duplicates found. The safe calls are everyday family and work talk, so the negatives are easy.
- **Dataset 4** needs an IEEE DataPort subscription to download (checked 4 Dec). Skipped. Satark trains on datasets 1 to 3 only.
- Datasets 1 and 2 are synthetic. Accuracy on them says little about real messages; only dataset 5 measures that.
- **Template overlap (checked 6 Dec):** `test_v0.csv` and `train_v2.csv` share no exact messages, but share templates (electricity cut, KBC lottery). `test_multilingual_v1.csv` also reuses scam templates that appear in `train_v3.csv` and `test_v0.csv` (e-challan, India Post parcel, part-time YouTube jobs, hospital money request, SEBI stock groups, credit-card fee). Scammers reuse templates in real life, so this is expected, but it means the test is easier than a brand-new scam. Its normal rows are mostly family and college chat, which is easy.
- **Dataset 1 extra files:** `scam_ham_india_14_languages.csv` and `indic_test_suite_clean.csv` are not described in the README and were not checked. Do not load them for training or testing.

## Attribution (needed for CC BY datasets 2 and 4)

- Ridham115, *indian-scam-sms-synthetic-audited*, Hugging Face, CC BY 4.0.
- Ponnekanty Y. R. T., Sahoo A., Puthiyaveettil F. S., Elangovan R., Abirami A. M., *Spam SMS in Hindi Language*, IEEE DataPort, doi:10.21227/5y8x-n678, CC BY 4.0.

## Added for model 1 v2 (29 Dec 2026)

About 5,900 real messages plus 1,000 made-up Indian ones, in `real_train_v2.csv` (not in this repo). Anything close to the 1,000 test messages was removed.

| Source | Licence |
|--------|---------|
| [Fishing for Smishing, IMC 2025](https://github.com/reportsmishing/Smishing-Dataset-IMC25) | CC BY 4.0 |
| [India Spam SMS](https://github.com/junioralive/india-spam-sms-classification) | MIT |
| [Kavach](https://github.com/rajeshravi2004/kavach) (includes Mishra & Soni and NCSU messages, and the made-up ones) | CC BY 4.0 |
| [Indian SMS, Yadav et al.](https://github.com/princebari/-SMS-Spam-Classification-on-Indian-Dataset-A-Crowdsourced-Collection-of-Hindi-and-English-Messages) | None stated: do not republish |

- About 700 tricky bank, telecom and loan messages were labelled by Claude, and about 100 wrong "scam" labels in the reported data were corrected.
- The India Spam SMS "ham" rows contain chat from a fake stock-tips group. Those rows were removed.
